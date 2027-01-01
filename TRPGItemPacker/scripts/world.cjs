const assert = require('node:assert/strict');
const {randomUUID} = require('node:crypto');

const F = '[FrooxEngine]FrooxEngine.';
const one = (items, name) => {
  assert.equal(items.length,1,'Expected one '+name);
  return items[0];
};
const child = (slot,name) => one(slot.Children.filter(c=>c.Name.Data===name),name);

// The item can leave its original parent while grabbed or after reparenting.
// A failed deployment can also leave a checkpoint without a matching receipt.
function verifyDeploymentAbsent(receipt,checkpoint,inspect) {
  for (const id of new Set([receipt?.id,checkpoint?.slots?.packer?.id])) {
    if (!id) continue;
    try {
      inspect(id);
    } catch (error) {
      if (error.code==='SLOT_NOT_FOUND') continue;
      throw error;
    }
    throw Error('配置記録の本体 '+id+' が残っています。Grab を解除し、親スロットを確認してください。');
  }
}

function* descendants(slot) {
  yield slot;
  for (const c of slot.Children) yield* descendants(c);
}

// Only the new root and its immediate sections are managed by apply. The
// remaining components and Slots form a single graph with cyclic references.
function layout(tree,plan,assets,parent,position) {
  const item = child(tree.Object,plan.itemName);
  const managed = item.Children;
  const sections = new Map([[item,'packer'], ...managed.map((s,i)=>[s,'section-'+i])]);
  const controlled = new Map();
  // ResoLoop supplies the generated-content marker on the item root during apply.
  const components = ['ObjectRoot','DestroyRoot','DynamicVariableSpace','AI_GeneratedContent'].map(key=>{
    const type = F+key;
    const source = one(item.Components.Data.filter(c=>tree.Types[c.Type]===type),type);
    controlled.set(source,key);
    const fields = key==='DynamicVariableSpace' ? {SpaceName:source.Data.SpaceName.Data,
      OnlyDirectBinding:source.Data.OnlyDirectBinding.Data} : {};
    return {type,key,fields};
  });
  const scene = {
    schemaVersion:'1',ownership:{key:'trpg-item-packer'},assets,
    slot:{key:'packer',name:plan.itemName,parent,position},components,
    children:managed.map(s=>({slot:{key:sections.get(s),name:s.Name.Data,
      position:s.Position.Data,rotation:s.Rotation.Data,scale:s.Scale.Data}}))
  };
  const slots = [...descendants(item)];
  assert.equal(tree.Assets.length,0,'All asset providers must be local to the item');
  const all = slots.flatMap(s=>s.Components.Data);
  const types = [...new Set(all.map(c=>tree.Types[c.Type]))];
  return {scene,item,sections,controlled,types};
}

function vector(data,keys='xyzw') {
  return Object.fromEntries(data.map((v,i)=>[keys[i],v]));
}
function field(def,data,types,urls) {
  const nullable = def.type==='Nullable<>';
  const type = nullable ? def.genericArguments[0].type : def.type;
  if (type==='Type') {
    assert(types[data],'Unknown record type index '+data);
    return {$type:'type',type:types[data]};
  }
  const kind = type.startsWith('[') ? 'enum' : type;
  const $type = kind+(nullable?'?':'');
  let value = data;
  if (data!=null) {
    if (kind==='Uri') {
      value = data.replace(/^@/,'');
      if (value.startsWith('packdb:///')) {
        const hash = value.slice('packdb:///'.length);
        assert(urls[hash],'Missing icon '+hash);
        value = urls[hash];
      }
    } else if (kind==='colorX') {
      value = {...vector(data.slice(0,4),'rgba'),profile:data[4]};
    } else if (kind==='Rect') {
      value = {position:{x:data.X,y:data.Y},size:{x:data.Width,y:data.Height}};
    } else if (kind==='BoundingBox') {
      value = {min:vector(data.Min),max:vector(data.Max)};
    } else if (Array.isArray(data)) {
      assert.match(kind,/^(bool|int|float)[234Q]$/);
      value = vector(data);
    }
  }
  return {$type,value};
}

// ResoniteLink permits forward references inside a dataModelOperationBatch.
// Assign fresh IDs, including IDs for fields, node outputs and list elements.
function compile(tree,layout,defs,root,urls) {
  const {item,sections,controlled} = layout;
  const prefix = 'packer-'+randomUUID()+'-';
  const ids = new Map();
  const id = key => {
    assert(key,'Missing serialized ID');
    if (!ids.has(key)) ids.set(key,prefix+ids.size);
    return ids.get(key);
  };
  const operations = [];
  const slots = new Map();
  const append = (containerSlotId,componentType,data) =>
    operations.push({$type:'addComponent',containerSlotId,data:{componentType,...data}});
  function member(def,source) {
    const key = id(source.ID);
    const data = source.Data;
    switch (def.$type) {
      case 'field': return {...field(def.valueType,data,tree.Types,urls),id:key};
      case 'reference': return {$type:'reference',id:key,targetId:data==null?null:id(data)};
      case 'empty': return {$type:'empty',id:key};
      case 'list': return {$type:'list',id:key,elements:data.map(e=>member(def.elementDefinition,e))};
      case 'syncObject': return {$type:'syncObject',id:key,members:members(def.type.type,source)};
      default: throw Error('Unexpected member kind '+def.$type);
    }
  }
  function members(type,source) {
    const output = {};
    for (const [key,v] of Object.entries(source)) {
      if (key==='ID' || key.endsWith('-ID')) continue;
      // The BRSON decoder represents the engine's automatic margin (NaN) as null.
      if (key==='ActualSpeculativeMargin' && v.Data===null) continue;
      // An unspecified SDK value store uses the engine's typed default.
      if (key==='Value' && v.Data===null && type.includes('.DataModelValueFieldStore<') && type.endsWith('+Store')) continue;
      // Flux-SDK serializes object store defaults as Value. The live store
      // exposes the corresponding SyncRef as Target.
      const name = key==='Value' && type.includes('.DataModelObjectRefStore<') && type.endsWith('+Store')
        ? 'Target' : key;
      const def = defs.get(type)[name];
      if (!def) {
        // Empty callbacks and the elapsed-time clock are initialized by the engine.
        if (v.Data?.Target===null || (key==='StartTime' && v.Data?.CurrentTime!=null)) continue;
        throw Error('Unsupported member '+type+'.'+key);
      }
      output[name] = member(def,v);
    }
    return output;
  }
  function addSlot(s,parent) {
    const props = {name:'Name',tag:'Tag',position:'Position',rotation:'Rotation',scale:'Scale',
      isActive:'Active',orderOffset:'OrderOffset'};
    if (sections.has(s)) {
      // The preview uses symbolic IDs until apply has created the sections.
      if (root) {
        const actual = s===item ? root : one(root.children.filter(x=>x.name.value===s.Name.Data),s.Name.Data);
        assert.equal(actual.name.value,s.Name.Data);
        ids.set(s.ID,actual.id);
        ids.set(s.ParentReference,actual.parent.id);
        for (const [key,k] of Object.entries(props)) ids.set(s[k].ID,actual[key].id);
      }
      if (s.OrderOffset.Data || s.Tag.Data || !s.Active.Data) {
        operations.push({$type:'updateSlot',data:{id:id(s.ID),orderOffset:{value:s.OrderOffset.Data},
          tag:{value:s.Tag.Data},isActive:{value:s.Active.Data}}});
      }
    } else {
      const data = {id:id(s.ID),parent:{id:id(s.ParentReference),targetId:id(parent.ID)}};
      for (const [key,k] of Object.entries(props)) {
        const {ID,Data} = s[k];
        data[key] = {id:id(ID),value:Array.isArray(Data)?vector(Data):Data};
      }
      operations.push({$type:'addSlot',data});
    }
    slots.set(s,id(s.ID));
    for (const c of s.Children) addSlot(c,s);
  }
  addSlot(item);
  // The saved Holder is a transport wrapper. Slider._holdSlot points back to it.
  ids.set(tree.Object.ID,null);
  if (root) for (const [c,key] of controlled) {
    const actual = one(root.components.filter(x=>x.componentType===F+key),key);
    ids.set(c.Data.ID,actual.id);
    for (const [name,v] of Object.entries(c.Data)) if (v?.ID) ids.set(v.ID,actual.members[name].id);
  }
  function attached(s) {
    let list = s.Components.Data;
    const is = (c,type)=>tree.Types[c.Type]===F+type;
    if (list.some(c=>is(c,'UIX.Canvas'))) {
      // Canvas creates its own root rect, collider and size/offset drives.
      list = list.filter(c=>!is(c,'BoxCollider') && !is(c,'UIX.RectTransform'));
    }
    // Button attaches a default color driver if Image already exists. Create
    // it first so only the authored hover and press drivers own the tints.
    if (list.some(c=>is(c,'UIX.Button'))) {
      list = list.toSorted((a,b)=>Number(is(a,'UIX.Image'))-Number(is(b,'UIX.Image')));
    }
    return list;
  }
  for (const [s,slot] of slots) for (const c of attached(s)) {
    if (controlled.has(c)) continue;
    const type = tree.Types[c.Type];
    const fields = members(type,c.Data);
    if (type===F+'UIX.Canvas') {
      for (const k of ['_rootRect','Collider','_colliderSize','_colliderOffset']) delete fields[k];
    }
    append(slot,type,{id:id(c.Data.ID),members:fields});
  }
  return operations;
}

// Compare the authored targets, including nested lists and SyncObjects. Allow
// engine-added references such as shader handles and UIX canvas colliders.
function references(data,targets=new Map()) {
  if (!data || typeof data!=='object') return targets;
  if (data.$type==='reference' && data.targetId) {
    assert(data.id,'Reference without ID');
    targets.set(data.id,data.targetId);
  }
  for (const value of Object.values(data)) references(value,targets);
  return targets;
}
function verifyReferences(operations,root) {
  const actual = references(root);
  const expected = references(operations);
  for (const [id,target] of expected) assert.equal(actual.get(id),target,'Wrong reference '+id);
  return expected.size;
}
function* worldSlots(s) {
  yield s;
  for (const child of s.children || []) yield* worldSlots(child);
}
function verifyVariableOrder(dv,types) {
  const variables=types?dv.Children:dv.children;
  const names=variables.map(v=>types?v.Name.Data:v.name.value);
  const expected=['Config.','Static.','State.'].flatMap(prefix=>names.filter(n=>n.startsWith(prefix)).sort());
  assert.deepEqual(names,expected,'DV order');
  variables.forEach((v,i)=>assert.equal(types?v.OrderOffset.Data:v.orderOffset.value,i,names[i]+' OrderOffset'));
}
// DV names are inline on native components and connected strings on Flux nodes.
// Resolve these references after record conversion and again on the new item.
function verifyDynamicBindings(root,types) {
  const members=c=>types?c.Data:c.members;
  const value=f=>types?f.Data:f.value;
  const typeOf=c=>types?types[c.Type]:c.componentType;
  const byId=new Map(),owners=new Map();
  function index(slot,space) {
    const parts=types?slot.Components.Data:slot.components||[];
    const binding=parts.find(c=>typeOf(c)===F+'DynamicVariableSpace');
    if(binding) {
      const data=members(binding);
      space=value(data.SpaceName);
      assert.equal(value(data.OnlyDirectBinding),true,'OnlyDirectBinding on '+space);
      if(space==='RedprintPack') {
        const children=types?slot.Children:slot.children||[];
        assert(!children.some(s=>(types?s.Name.Data:s.name.value)==='DV'),'Unexpected DV directory on RedprintPack');
        const metadata=parts.map(members).filter(m=>m.VariableName).map(m=>value(m.VariableName));
        assert.deepEqual(metadata.sort(),['Color','Name','PackTitle','ParentRedprint'].map(k=>'RedprintPack/'+k),
          'RedprintPack metadata must be on the space slot');
      }
    }
    for(const c of parts) {
      byId.set(types?c.Data.ID:c.id,c);
      owners.set(c,space);
    }
    for(const child of (types?slot.Children:slot.children)||[]) index(child,space);
  }
  index(root);
  const declared=new Set(),used=new Set();
  for (const [c,space] of owners) {
    const type=typeOf(c);
    const data=members(c);
    let name;
    if (type.startsWith(F+'Dynamic') && data.VariableName) {
      name=value(data.VariableName);
    } else if (type.startsWith('[ProtoFluxBindings]') && /\.Variables\.(?:DynamicVariable|ReadDynamic|WriteDynamic)/.test(type)) {
      const input=data.VariableName??data.Path;
      const source=byId.get(types?input.Data:input.targetId);
      assert(source,'Missing DV name input on '+type);
      name=value(members(source).Value);
      if(type.includes('.Variables.WriteDynamic')) {
        const target=types?data.Target.Data:data.Target?.targetId;
        if(name.startsWith('TRPGItemPacker/')) assert(!target,'Unexpected local write target for '+name);
        if(name==='PackerFollow/State.Anchor') assert(target,'Missing proxy write target for '+name);
      }
    } else continue;
    assert.match(name,/^[^/]+\/[^/]+$/,'Expected Space/Name on '+type+': '+name);
    if (/^(TRPGItemPacker|PackerFollow)\//.test(name))
      assert.match(name,/\/(State|Static|Config)\..+$/,'Missing DV prefix on '+name);
    if (type.startsWith(F+'Dynamic') && !type.includes('Driver<')) {
      assert.equal(name.split('/')[0],space,'Wrong DV space for '+name);
      declared.add(name);
    }
    used.add(name);
  }
  for (const name of used) {
    const role=/^World\/TRPG\.(IsGM(\.Any)?|IsPL\.[1-8])$/.test(name);
    assert(role || declared.has(name),'Unknown DV path '+name);
  }
}
// The reader and provider must point at the same list in this copy, including
// the two float3 offsets and the move snapshot, which all have identical types.
function verifyEditorLists(dv,editor,types) {
  const find=(slot,key)=>types?child(slot,key):one(slot.children.filter(s=>s.name.value===key),key);
  const part=(slot,type)=>{
    const parts=types?slot.Components.Data:slot.components;
    return one(parts.filter(c=>(types?types[c.Type]:c.componentType).endsWith('.'+type)),type);
  };
  const data=(slot,type)=>types?part(slot,type).Data:part(slot,type).members;
  const id=field=>types?field.ID:field.id;
  const ref=field=>types?field.Data:field.targetId;
  const value=field=>types?field.Data:field.value;
  for(const [input,key,refs] of [
    ['Selected','Selection',true],['SelectedMinOffsets','Selection.MinOffsets',false],
    ['SelectedMaxOffsets','Selection.MaxOffsets',false],['UndoItems','MoveSnapshot.Items',true],
    ['UndoPositions','MoveSnapshot.Positions',false]
  ]){
    const name='State.'+key,slot=find(dv,name);
    const collection=refs?F+'SyncRefList<'+F+'Slot>':F+'SyncFieldList<float3>';
    const list=refs?data(slot,'ReferenceList<'+F+'Slot>').References:data(slot,'ValueList<float3>').Values;
    const provider=data(slot,'DynamicReferenceVariable<'+collection+'>');
    assert.equal(ref(provider.Reference),id(list),key);
    assert.equal(value(provider.VariableName),'TRPGItemPacker/'+name);
    const reader=find(editor,input),path=data(reader,'GlobalValue<string>');
    assert.equal(value(path.Value),value(provider.VariableName),input);
    const pathId=types?path.ID:part(reader,'GlobalValue<string>').id;
    assert.equal(ref(data(reader,'DynamicVariableObjectInput<'+collection+'>').VariableName),pathId,input);
  }
}
function verifyCanvases(root) {
  let count = 0;
  for (const slot of worldSlots(root)) {
    const parts = slot.components || [];
    const canvas = parts.find(c=>c.componentType===F+'UIX.Canvas');
    if (canvas) {
      const collider = one(parts.filter(c=>c.componentType===F+'BoxCollider'),'BoxCollider');
      const rect = one(parts.filter(c=>c.componentType===F+'UIX.RectTransform'),'RectTransform');
      assert.equal(canvas.members.Collider.targetId,collider.id);
      assert.equal(canvas.members._rootRect.targetId,rect.id);
      count++;
    }
  }
  return count;
}
// Use the same expected bindings for the prepared record and the live item.
// Dynamic IDs differ, so identify each field by its slot, component and name.
function verifyCheckboxBindings(root,types) {
  const fields=new Map(), checks=[], roles=new Map(), gates=new Map();
  const target=v=>types?v.Data:v.targetId;
  const value=v=>types?v.Data:v.value;
  const displays=new Map(), labels=new Map(), copies=new Set();
  let receiver,snapGate,gm,visibility,selected;
  function visit(s,path) {
    const name=types?s.Name.Data:s.name?.value;
    fields.set(types?s.Active.ID:s.isActive?.id,path+'.Active');
    for (const c of (types?s.Components.Data:s.components||[])) {
      const type=(types?types[c.Type]:c.componentType).replace(F,'');
      const members=types?c.Data:c.members;
      if (path==='/Panel/OpenPanel/Surface/Quad') {
        if (type==='GrabbableReceiverSurface') receiver=members.Enabled;
        if (type==='MultiBoolConditionDriver') snapGate=members;
      }
      if (path==='/System/WorldDVControl') {
        if (type==='DynamicValueVariableDriver<bool>') gm=members;
        if (type==='MultiBoolConditionDriver') visibility=members;
      }
      if (path==='/DV/State.HasSelectedPL' && type==='MultiBoolConditionDriver') selected=members;
      if (type==='ValueCopy<bool>') copies.add(target(members.Target));
      if (type==='BooleanValueDriver<string>') labels.set(path,target(members.TargetField));
      if (type==='ValueMultiDriver<bool>') {
        const drives=types?members.Drives.Data:members.Drives.elements;
        displays.set(types?members.Value.ID:members.Value.id,drives.map(target));
      }
      if (/^\/System\/WorldDVControl\/[1-8]$/.test(path)) {
        if (type==='DynamicValueVariableDriver<bool>') roles.set(path,members);
        if (type==='MultiBoolConditionDriver') gates.set(path,members);
      }
      if (!['ValueField<bool>','DynamicValueVariable<bool>','BooleanValueDriver<colorX>','BooleanValueDriver<string>',
        'ValueMultiDriver<bool>','Grabbable','UIX.Checkbox','UIX.Text'].includes(type)) continue;
      for (const [k,v] of Object.entries(members)) {
        const id=types?v?.ID:v?.id;
        if (id) fields.set(id,path+'/'+type+'.'+k);
      }
      if (type==='UIX.Checkbox') {
        checks.push({name,path,state:target(members.TargetState),visual:target(members.CheckVisual)});
      }
    }
    for (const n of (types?s.Children:s.children||[])) visit(n,path+'/'+(types?n.Name.Data:n.name.value));
  }
  visit(root,'');
  const direct={
    camera:'/DV/State.IsHiddenFromCamera/DynamicValueVariable<bool>.Value',
    grab:'/Grabbable.Enabled',receivable:'/Grabbable.Receivable',
    placement:'/DV/State.ResetPlacement/DynamicValueVariable<bool>.Value'
  };
  for (const {name,path,state,visual} of checks) {
    const sidebar=/^uix-button--pe-(camera|grab|receivable|snap|placement|pl[1-8])$/.exec(name)?.[1];
    const pl=/^uix-button--pe-pl([1-8])$/.exec(name)?.[1];
    let setting=direct[sidebar];
    if (pl) {
      const control='/System/WorldDVControl/'+pl;
      setting='/DV/State.Show.PL.'+pl+'/ValueField<bool>.Value';
      const role=roles.get(control),gate=gates.get(control);
      assert(role && gate,name+' missing visibility controls');
      const member=target(role.Target);
      assert.notEqual(state,member,name+' must not modify player membership');
      assert.equal(fields.get(member),control+'/ValueField<bool>.Value',name+' membership field');
      assert.equal(value(role.VariableName),'World/TRPG.IsPL.'+pl,name+' membership variable');
      assert.equal(value(gate.Mode),'All',name+' visibility mode');
      const conditions=types?gate.Conditions.Data:gate.Conditions.elements.map(e=>e.members);
      assert.deepEqual(conditions.map(c=>[target(c.Field),value(c.Invert)]),
        [[state,false],[member,false]],name+' TargetState and membership conditions');
      assert.equal(fields.get(target(gate.Target)),'/DV/State.Show.PL.'+pl+'/DynamicValueVariable<bool>.Value',name+' visibility output');
    } else if (sidebar==='snap') {
      setting=path+'/ValueField<bool>.Value';
      assert(receiver && snapGate,'Missing Snap wiring');
      assert.equal(target(snapGate.Target),types?receiver.ID:receiver.id,'Snap receiver');
      const first=types?snapGate.Conditions.Data[0]:snapGate.Conditions.elements[0].members;
      assert.equal(target(first.Field),state,'Snap condition');
    }
    assert(setting,'Unknown Checkbox '+name);
    assert.equal(fields.get(state),setting,name+' TargetState');
    assert.equal(fields.get(visual),path+'/ValueMultiDriver<bool>.Value',name+' CheckVisual');
    const label=path+'/pe-'+sidebar+'-label';
    const expected=[path,label].map(p=>p+'/BooleanValueDriver<colorX>.State');
    if (sidebar!=='placement') {
      assert.equal(fields.get(labels.get(label)),label+'/UIX.Text.Content',name+' label TargetField');
      expected.push(label+'/BooleanValueDriver<string>.State');
    }
    const outputs=displays.get(visual);
    assert.deepEqual(outputs.map(id=>fields.get(id)).sort(),expected.sort(),name+' visual targets');
    assert(![visual,...outputs].some(id=>copies.has(id)),name+' competing visual drive');
  }
  if (roles.size) {
    const players=Array.from({length:8},(_,i)=>'/DV/State.Show.PL.'+(i+1)+'/');
    function checkAny(gate,output,expected) {
      assert.equal(value(gate.Mode),'Any',output);
      assert.equal(fields.get(target(gate.Target)),output);
      const conditions=types?gate.Conditions.Data:gate.Conditions.elements.map(e=>e.members);
      assert.deepEqual(conditions.map(c=>[fields.get(target(c.Field)),value(c.Invert)]),expected,output+' conditions');
    }
    assert.equal(value(gm.VariableName),'World/TRPG.IsGM');
    const member='/System/WorldDVControl/ValueField<bool>.Value';
    assert.equal(fields.get(target(gm.Target)),member);
    checkAny(visibility,'/Panel.Active',[
      [member,false],...players.map(path=>[path+'DynamicValueVariable<bool>.Value',false]),
      ['/DV/State.CanViewOnlyGM/DynamicValueVariable<bool>.Value',true]
    ]);
    checkAny(selected,'/DV/State.HasSelectedPL/DynamicValueVariable<bool>.Value',
      players.map(path=>[path+'ValueField<bool>.Value',false]));
  }
  return checks.length;
}
// Compare the packed record and the live object using their own field IDs.
// A single text color needs no relay. Other labels share ink with the
// individual button's icons and optional help text.
function verifyButtonPresentation(ui,types) {
  const name=s=>types?s.Name.Data:s.name.value;
  const children=s=>(types?s.Children:s.children)||[];
  const members=(s,type)=>(types?s.Components.Data:s.components||[])
    .filter(c=>(types?types[c.Type]:c.componentType)===F+type).map(c=>types?c.Data:c.members);
  const part=(s,type)=>one(members(s,type),name(s)+' '+type);
  const id=f=>types?f.ID:f.id;
  const target=f=>types?f.Data:f.targetId;
  function checkInk(s,field,key) {
    const driver=one(members(s,'DynamicValueVariableDriver<colorX>').filter(d=>target(d.Target)===id(field)),name(s)+' '+key);
    assert.equal(types?driver.VariableName.Data:driver.VariableName.value,'TRPGItemPacker/Config.PanelColor.'+key,name(s));
  }
  function checkForeground(s,key) {
    for (const child of children(s)) {
      if (name(child)==='Icon') checkInk(child,part(child,'UIX.Image').Tint,key);
      if (members(child,'UIX.Text').length) checkInk(child,part(child,'UIX.Text').Color,key);
    }
  }
  const buttons=new Map();
  let actions=0;
  for (const s of types?descendants(ui):worldSlots(ui)) {
    if (name(s)==='pe-public-fixed') {
      checkInk(s,part(s,'UIX.Image').Tint,'DarkInk');
      checkForeground(s,'LightInk');
    }
    if (!members(s,'UIX.Button').length || !members(s,'UIX.Image').length) continue;
    assert(!children(s).some(n=>name(n)==='Visual'),name(s)+' redundant Visual');
    const base=part(s,'UIX.Button').BaseColor;
    if (!members(s,'BooleanValueDriver<colorX>').length) {
      checkInk(s,base,'LightInk');
      checkForeground(s,'DarkInk');
      actions++;
      continue;
    }
    const key=name(s).slice('uix-button--pe-'.length);
    assert(!buttons.has(key),key);
    buttons.set(key,s);
    const face=part(s,'BooleanValueDriver<colorX>');
    assert.equal(target(face.TargetField),id(base),key+' background');
    checkInk(s,face.FalseValue,'LightInk');
    checkInk(s,face.TrueValue,'DarkInk');
    const label=one(children(s).filter(n=>name(n)==='pe-'+key+'-label'),key+' label');
    const ink=part(label,'BooleanValueDriver<colorX>');
    checkInk(label,ink.FalseValue,'DarkInk');
    checkInk(label,ink.TrueValue,'LightInk');
    const expected=[id(part(label,'UIX.Text').Color)];
    for (const child of children(s)) {
      if (['Icon','Submenu arrow'].includes(name(child))) expected.push(id(part(child,'UIX.Image').Tint));
      if (name(child)==='pe-placement-help') expected.push(id(part(child,'UIX.Text').Color));
    }
    if (expected.length===1) {
      assert.equal(target(ink.TargetField),expected[0],key+' text color');
    } else {
      const multi=part(label,'ValueMultiDriver<colorX>');
      assert.equal(target(ink.TargetField),id(multi.Value),key+' shared ink');
      const drives=types?multi.Drives.Data:multi.Drives.elements;
      assert.deepEqual(drives.map(target).sort(),expected.sort(),key+' ink targets');
    }
  }
  assert.equal(buttons.size,19);
  assert.equal(actions,6);
  return buttons;
}
// An impulse can have a valid local target but invoke a different action.
function verifyButtonImpulses(ui,systemId,types) {
  const expected=new Map(Object.entries({
    color:'Color',public:'Public',follow:'Follow','reset-scale':'ResetScale','edit-open':'EditPanel',
    'radial-horizontal':'Horizontal','radial-grid':'Grid','radial-vertical':'Vertical',
    'public-all':'PublicAll','public-gm':'PublicRestricted',all:'All',clear:'Clear'
  }).map(([key,action])=>['uix-button--pe-'+key,'Packer/'+action]));
  const value=v=>types?v.Data:v.value;
  for (const s of types?descendants(ui):worldSlots(ui)) {
    const name=types?s.Name.Data:s.name.value;
    const parts=type=>(types?s.Components.Data:s.components||[])
      .filter(c=>(types?types[c.Type]:c.componentType)===F+type).map(c=>types?c.Data:c.members);
    const triggers=parts('ButtonDynamicImpulseTrigger');
    if (!expected.has(name)) {
      assert.equal(triggers.length,0,'Unexpected impulse on '+name);
      continue;
    }
    const trigger=one(triggers,'impulse on '+name);
    assert.equal(value(one(parts('UIX.Button'),'button on '+name).SendSlotEvents),true,name+' SendSlotEvents');
    assert.equal(value(trigger.Enabled),true,name+' impulse disabled');
    assert.equal(value(trigger.ExcludeDisabled),true,name+' ExcludeDisabled');
    assert.equal(value(trigger.PressedTag),expected.get(name),name+' PressedTag');
    assert.equal(types?trigger.Target.Data:trigger.Target.targetId,systemId,name+' impulse target');
    expected.delete(name);
  }
  assert.equal(expected.size,0,'Missing impulse buttons: '+[...expected.keys()]);
}
// Check ownership as well as presence. A valid reference can still point to
// the original instance after duplication, or to an adjacent button.
function verifyControls(root) {
  const checkboxes=verifyCheckboxBindings(root);
  const slots=[...worldSlots(root)];
  const driven=new Set();
  for (const s of slots) {
    const parts=s.components||[];
    const button=parts.find(c=>c.componentType===F+'UIX.Button')?.members;
    const checkbox=parts.find(c=>c.componentType===F+'UIX.Checkbox')?.members;
    if (checkbox) {
      assert(button?.SendSlotEvents.value,'Invalid Checkbox '+s.name.value);
    }
    if (!button) continue;
    const style=one(button.ColorDrivers.elements,'ColorDriver on '+s.name.value).members;
    const id=style.ColorDrive.targetId;
    const local=[s,...(s.children||[])].some(n=>(n.components||[]).some(c=>
      c.componentType===F+'UIX.Image' && c.members.Tint.id===id ||
      c.componentType===F+'UIX.OutlinedArc' && c.members.FillColor.id===id));
    assert(local && !driven.has(id),'Wrong background on '+s.name.value);
    driven.add(id);
  }
  return {buttons:driven.size,checkboxes};
}
module.exports = {layout,compile,field,one,worldSlots,verifyDeploymentAbsent,verifyReferences,verifyCanvases,verifyControls,verifyButtonPresentation,verifyButtonImpulses,verifyCheckboxBindings,verifyDynamicBindings,verifyEditorLists,verifyVariableOrder};
