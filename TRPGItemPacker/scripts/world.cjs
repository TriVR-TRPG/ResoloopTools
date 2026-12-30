const assert = require('node:assert/strict');
const {randomUUID} = require('node:crypto');

const F = '[FrooxEngine]FrooxEngine.';
const picker = F+'ButtonEditColorX';
const one = (items, name) => {
  assert.equal(items.length,1,'Expected one '+name);
  return items[0];
};
const child = (slot,name) => one(slot.Children.filter(c=>c.Name.Data===name),name);
function* descendants(slot) {
  yield slot;
  for (const c of slot.Children) yield* descendants(c);
}

// Only the new root and its immediate sections are managed by apply. The
// remaining components and Slots form a single graph with cyclic references.
function layout(tree,plan,assets,parent,position) {
  const item = child(tree.Object,plan.itemName);
  // The original GripSnap child is transient and can disappear at runtime.
  const managed = item.Children.filter(s=>!s.Name.Data.endsWith(' - Child'));
  const sections = new Map([[item,'packer'], ...managed.map((s,i)=>[s,'section-'+i])]);
  const controlled = new Map();
  const components = ['ObjectRoot','DestroyRoot','DynamicVariableSpace'].map(key=>{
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
  const all = [...tree.Assets,...slots.flatMap(s=>s.Components.Data)];
  const types = [...new Set([picker,...all.map(c=>tree.Types[c.Type])])];
  return {scene,item,sections,controlled,all,types};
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
  const {item,sections,controlled,all} = layout;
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
        if (type===F+'UIX.Button' && key==='Pressed' && v.Data?.Method==='OpenColorPicker') continue;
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
  const providers = id('providers');
  operations.push({$type:'addSlot',data:{id:providers,name:{value:'Record assets'},
    parent:{targetId:id(child(item,'Assets').ID)}}});
  for (const c of tree.Assets) {
    const type = tree.Types[c.Type];
    const fields = members(type,c.Data);
    // Keep all shared providers inside the saved item.
    fields.persistent = {$type:'bool',value:true};
    append(providers,type,{id:id(c.Data.ID),members:fields});
  }
  let buttons = 0;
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
    const callback = c.Data.Pressed?.Data;
    if (callback?.Method==='OpenColorPicker') {
      // SyncMethod bindings cannot be written over ResoniteLink. This built-in
      // receiver opens the same color dialog for the editor's target field.
      const editor = one(all.filter(x=>x.Data.ID===callback.Target),'color editor');
      assert.equal(tree.Types[editor.Type],F+'ColorXMemberEditor');
      assert.equal(fields.SendSlotEvents.value,true);
      const targetId = id(editor.Data._target.Data);
      const key = 'picker'+buttons++;
      append(slot,picker,{id:id(key),members:{Target:{$type:'reference',id:id(key+'.Target'),targetId},
        Continuous:{$type:'bool',value:editor.Data.Continuous.Data},
        Alpha:{$type:'bool',value:true},HDR:{$type:'bool',value:true}}});
    }
  }
  assert.equal(buttons,2);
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
// Check ownership as well as presence. A valid reference can still point to
// the original instance after duplication, or to an adjacent button.
function verifyControls(root) {
  const slots=[...worldSlots(root)];
  const fields=new Set(),states=new Set(),driven=new Set();
  for (const s of slots) {
    fields.add(s.isActive?.id);
    for (const c of s.components||[]) {
      for (const v of Object.values(c.members)) fields.add(v.id);
      if (c.componentType===F+'BooleanValueDriver<colorX>') states.add(c.members.State.id);
    }
  }
  let checkboxes=0;
  for (const s of slots) {
    const parts=s.components||[];
    const button=parts.find(c=>c.componentType===F+'UIX.Button')?.members;
    const checkbox=parts.find(c=>c.componentType===F+'UIX.Checkbox')?.members;
    if (checkbox) {
      const target=checkbox.TargetState.targetId,visual=checkbox.CheckVisual.targetId;
      assert(button?.SendSlotEvents.value && target && fields.has(target) && visual && states.has(visual),
        'Invalid Checkbox '+s.name.value);
      checkboxes++;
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
module.exports = {layout,compile,field,one,worldSlots,verifyReferences,verifyCanvases,verifyControls};
