const test = require('node:test');
const assert = require('node:assert/strict');
const {field,verifyDeploymentAbsent,verifyReferences,verifyCanvases,verifyControls,verifyButtonImpulses,verifyCheckboxBindings,verifyDynamicBindings,verifyVariableOrder} = require('./world.cjs');

test('a moved item or an unfinished deployment blocks a second creation',()=>{
  const checkpoint={slots:{packer:{id:'Reso_2'}}};
  const moved=id=>({id,parentId:'hand'});
  assert.throws(()=>verifyDeploymentAbsent({id:'Reso_1'},undefined,moved),/Reso_1/);
  assert.throws(()=>verifyDeploymentAbsent(undefined,checkpoint,moved),/Reso_2/);
  const missing=Object.assign(Error('missing'),{code:'SLOT_NOT_FOUND'});
  assert.throws(()=>verifyDeploymentAbsent({id:'Reso_1'},checkpoint,id=>{
    if(id==='Reso_1') throw missing;
    return moved(id);
  }),/Reso_2/);
});

test('creation requires confirmed absence and propagates inspection errors',()=>{
  const saved={id:'Reso_1'},checkpoint={slots:{packer:saved}};
  const calls=[];
  const missing=id=>{
    calls.push(id);
    throw Object.assign(Error('missing'),{code:'SLOT_NOT_FOUND'});
  };
  verifyDeploymentAbsent(undefined,undefined,missing);
  verifyDeploymentAbsent(saved,checkpoint,missing);
  assert.deepEqual(calls,[saved.id]);
  assert.throws(()=>verifyDeploymentAbsent(saved,checkpoint,()=>{throw Error('disconnected')}),/disconnected/);
});

test('record icons must resolve to imported textures, public assets keep their URL',()=>{
  const uri = data=>field({type:'Uri'},data,[],{abc:'local:///texture'}).value;
  assert.equal(uri('@packdb:///abc'),'local:///texture');
  assert.equal(uri('@resdb:///font'),'resdb:///font');
  assert.throws(()=>uri('@packdb:///unknown'),/Missing icon/);
});

test('convert BRSON values using reflected field types',()=>{
  const nullable = type=>({type:'Nullable<>',genericArguments:[{type}]});
  assert.deepEqual(field(nullable('floatQ'),null),{$type:'floatQ?',value:null});
  assert.deepEqual(field(nullable('[Renderite.Shared]Renderite.Shared.ColorProfile'),'sRGB'),
    {$type:'enum?',value:'sRGB'});
  assert.deepEqual(field({type:'colorX'},[2,0,0,0.5,'sRGBAlpha']),
    {$type:'colorX',value:{r:2,g:0,b:0,a:0.5,profile:'sRGBAlpha'}});
  assert.deepEqual(field({type:'Rect'},{X:1,Y:2,Width:3,Height:4}).value,
    {position:{x:1,y:2},size:{x:3,y:4}});
  assert.deepEqual(field({type:'Type'},1,['int','bool']),{$type:'type',type:'bool'});
  assert.throws(()=>field({type:'Type'},2,['int','bool']),/Unknown record type/);
});

test('readback detects a missing or misdirected nested drive',()=>{
  const color = targetId=>({$type:'reference',id:'drive',targetId});
  const expected = [{data:{members:{ColorDrivers:{elements:[{members:{ColorDrive:color('tint')}}]}}}}];
  assert.equal(verifyReferences(expected,{members:{Tint:color('tint')}}),1);
  assert.throws(()=>verifyReferences(expected,{}),/Wrong reference/);
  assert.throws(()=>verifyReferences(expected,color('other')),/Wrong reference/);
});

test('each canvas has just one root rect and one bound collider',()=>{
  const component = (id,type)=>({id,componentType:'[FrooxEngine]FrooxEngine.'+type});
  const canvas = component('canvas','UIX.Canvas');
  canvas.members = {Collider:{targetId:'box'},_rootRect:{targetId:'rect'}};
  const components = [canvas,component('box','BoxCollider'),component('rect','UIX.RectTransform')];
  assert.equal(verifyCanvases({children:[{components}]}),1);
  assert.throws(()=>verifyCanvases({components:[...components,component('extra','BoxCollider')]}),/BoxCollider/);
});

const sameLength=(actual,expected)=>assert.equal(Math.fround(actual),Math.fround(expected));

test('toolbar and all submenu canvas sizes round to whole units at 0.001 scale',()=>{
  const ui=require('../content/packer-editor/live.json').children.find(s=>s.slot.name==='UI');
  for(const [key,width,height] of [
    ['pe-toolbar',320,856],['pe-public-panel',320,160],['pe-edit-panel',320,72],['pe-color-panel',320,200]
  ]){
    const panel=ui.children.find(n=>n.slot.key===key);
    assert.deepEqual(panel.slot.scale,[0.001,0.001,0.001]);
    const canvas=panel.components.find(c=>c.type.endsWith('.UIX.Canvas'));
    const [w,h]=canvas.fields.Size||canvas.initialFields.Size;
    assert.deepEqual([w,h],[Math.round(width*0.65),Math.round(height*0.65)]);
  }
});

test('sidebar rows fit the canvas and links stay centered on each submenu',()=>{
  const ui=require('../content/packer-editor/live.json').children.find(s=>s.slot.name==='UI');
  const get=(s,k)=>s.children.find(c=>c.slot.key===k);
  const fields=(s,k)=>s.components.find(c=>c.type.endsWith('.UIX.'+k)).fields;
  function measure(group,rows=group.children) {
    const layout=fields(group,'VerticalLayout');
    let y=layout.PaddingTop;
    const centers={};
    for (const row of rows) {
      const metrics=fields(row,'LayoutElement');
      assert.equal(metrics.FlexibleHeight,-1);
      assert.equal(metrics.MinHeight,metrics.PreferredHeight);
      centers[row.slot.key]=y+metrics.PreferredHeight/2;
      y+=metrics.PreferredHeight+layout.Spacing;
    }
    return {height:y-layout.Spacing+layout.PaddingBottom,centers};
  }
  const toolbar=get(ui,'pe-toolbar'),layout=get(toolbar,'pe-controls');
  const {height,centers}=measure(layout);
  sameLength(height,fields(toolbar,'Canvas').Size[1]);
  const centerY=key=>toolbar.slot.position[1]+(height/2-centers[key])*toolbar.slot.scale[1];
  sameLength(centerY('pe-appearance-row'),0.5145);
  sameLength(centerY('uix-button--pe-public'),0.41895);
  sameLength(centerY('uix-button--pe-edit-open'),0.06535);
  const actions=get(layout,'pe-panel-row'),grid=fields(actions,'GridLayout');
  assert.deepEqual(actions.children.map(c=>c.slot.key),
    ['grab','receivable','follow','reset-scale'].map(id=>'uix-button--pe-'+id));
  const {PaddingLeft,PaddingRight}=fields(layout,'VerticalLayout');
  sameLength(2*grid.CellSize[0]+grid.Spacing[0],fields(toolbar,'Canvas').Size[0]-PaddingLeft-PaddingRight);
  sameLength(2*grid.CellSize[1]+grid.Spacing[1],fields(actions,'LayoutElement').PreferredHeight);
  const modes=get(get(ui,'pe-public-panel'),'pe-public-controls');
  assert.deepEqual(modes.children.map(n=>n.slot.key),
    ['uix-button--pe-public-all','uix-button--pe-public-gm','pe-audience']);
  const audience=get(modes,'pe-audience');
  sameLength(measure(modes,modes.children.filter(c=>c!==audience)).height,104);
  assert.equal(Math.ceil(measure(modes).height),370);
  sameLength(measure(audience).height,fields(audience,'LayoutElement').PreferredHeight);
  const row=get(get(ui,'pe-edit-panel'),'pe-edit-controls');
  assert.equal(fields(row,'HorizontalLayout').ForceExpandHeight,true);
  assert.deepEqual(row.children.map(c=>fields(c,'LayoutElement').FlexibleWidth),[1,1]);
});

test('one grid places PL 1 through 8 in reading order with four equal-height rows',()=>{
  const ui=require('../content/packer-editor/live.json').children.find(s=>s.slot.name==='UI');
  const grid=['pe-public-panel','pe-public-controls','pe-audience','pe-pc-grid']
    .reduce((s,key)=>s.children.find(c=>c.slot.key===key),ui);
  const fields=type=>grid.components.find(c=>c.type.endsWith('.UIX.'+type)).fields;
  const layout=fields('GridLayout'),[w,h]=layout.CellSize,[dx,dy]=layout.Spacing;
  assert.deepEqual(grid.children.map(s=>s.slot.key),Array.from({length:8},(_,i)=>'uix-button--pe-pl'+(i+1)));
  assert.equal(grid.slot.name,'PL grid');
  for(const [index,button] of grid.children.entries()) {
    const label=button.children.find(s=>s.slot.key==='pe-pl'+(index+1)+'-label');
    const driver=label.components.find(c=>c.type.endsWith('.BooleanValueDriver<string>')).fields;
    assert.equal(driver.TrueValue,'PL '+(index+1)+' ON');
    assert.equal(driver.FalseValue,'PL '+(index+1)+' OFF');
  }
  assert(grid.children.every(s=>!s.components.some(c=>c.type.endsWith('.UIX.LayoutElement'))));
  assert.equal(layout.ExpandWidthToFit,true);
  assert.equal(layout.PreserveAspectOnExpand,false);
  const panel=ui.children.find(n=>n.slot.key==='pe-public-panel');
  const controls=panel.children.find(n=>n.slot.key==='pe-public-controls');
  const {PaddingLeft,PaddingRight}=controls.components.find(c=>c.type.endsWith('.UIX.VerticalLayout')).fields;
  const width=panel.components.find(c=>c.type.endsWith('.UIX.Canvas')).initialFields.Size[0];
  sameLength(2*w+dx,width-PaddingLeft-PaddingRight);
  sameLength(fields('LayoutElement').PreferredHeight,4*h+3*dy);
});

test('direct binding requires qualified DV names on drivers and connected Flux strings',()=>{
  const native='[FrooxEngine]FrooxEngine.';
  const flux='[ProtoFluxBindings]FrooxEngine.ProtoFlux.Runtimes.Execution.Nodes.FrooxEngine.Variables.';
  const direct={value:true},name={value:'TRPGItemPacker/State.IsPanelOpen'};
  const input={value:name.value},path={value:name.value},driver={value:name.value};
  const root={components:[
    {componentType:native+'DynamicVariableSpace',members:{OnlyDirectBinding:direct,SpaceName:{value:'TRPGItemPacker'}}},
    {componentType:native+'DynamicValueVariable<bool>',members:{VariableName:name}},
    {componentType:native+'DynamicValueVariableDriver<bool>',members:{VariableName:driver}},
    {componentType:native+'DynamicValueVariableDriver<bool>',members:{VariableName:{value:'World/TRPG.IsGM'}}},
    {componentType:flux+'DynamicVariableValueInput<bool>',members:{VariableName:{targetId:'input'}}},
    {componentType:flux+'WriteDynamicValueVariable<bool>',members:{Path:{targetId:'path'}}},
    {id:'input',componentType:native+'ProtoFlux.GlobalValue<string>',members:{Value:input}},
    {id:'path',componentType:'ValueObjectInput<string>',members:{Value:path}}
  ]};
  verifyDynamicBindings(root);
  const write=root.components.find(c=>c.componentType.includes('WriteDynamic'));
  write.members.Target={targetId:'redundant'};
  assert.throws(()=>verifyDynamicBindings(root),/Unexpected local write target/);
  write.members.Target.targetId=null;
  for (const field of [name,driver,input,path]) {
    field.value='isPanelOpen';
    assert.throws(()=>verifyDynamicBindings(root),/Space\/Name/);
    field.value='TRPGItemPacker/State.IsPanelOpen';
  }
  path.value='TRPGItemPacker/isPanelOpen';
  assert.throws(()=>verifyDynamicBindings(root),/Missing DV prefix/);
  path.value='Other/isPanelOpen';
  assert.throws(()=>verifyDynamicBindings(root),/Unknown DV path/);
  path.value='World/TRPG.IsPL.9';
  assert.throws(()=>verifyDynamicBindings(root),/Unknown DV path/);
  path.value=name.value;
  name.value='Handout/Show.PL.1';
  assert.throws(()=>verifyDynamicBindings(root),/Wrong DV space/);
  name.value=path.value;
  direct.value=false;
  assert.throws(()=>verifyDynamicBindings(root),/OnlyDirectBinding/);
});

test('RedprintPack metadata stays on the scope slot without a DV directory',()=>{
  const f='[FrooxEngine]FrooxEngine.';
  const binding={componentType:f+'DynamicVariableSpace',members:{SpaceName:{value:'RedprintPack'},OnlyDirectBinding:{value:true}}};
  const variables=['Name','Color','ParentRedprint','PackTitle'].map(k=>({
    componentType:f+'DynamicValueVariable<string>',members:{VariableName:{value:'RedprintPack/'+k}}
  }));
  const root={components:[binding,...variables],children:[]};
  verifyDynamicBindings(root);
  root.children.push({name:{value:'DV'}});
  assert.throws(()=>verifyDynamicBindings(root),/Unexpected DV directory/);
  root.children[0]={name:{value:'Other'},components:[root.components.pop()]};
  assert.throws(()=>verifyDynamicBindings(root),/metadata must be on the space slot/);
});

test('color menu keeps the picker, help and cover on one fixed Canvas',()=>{
  const ui=require('../content/packer-editor/live.json').children.find(s=>s.slot.name==='UI');
  const panel=ui.children.find(s=>s.slot.name==='ColorSubMenu');
  const color=require('../content/packer-editor/color-layout.json');
  const parts=s=>[...s.components,...(s.children||[]).flatMap(parts)];
  const canvases=parts(panel).filter(c=>c.type.endsWith('.UIX.Canvas'));
  assert.equal(canvases.length,1);
  assert.deepEqual(canvases[0].fields.Size,[208,130]);
  assert.deepEqual(panel.slot.position,color.position);
  assert.deepEqual(panel.slot.scale,[0.001,0.001,0.001]);
  assert(!require('../flux/packer-editor/live.json').modules.some(m=>m.name==='color-layout'));
  assert.doesNotMatch(JSON.stringify(ui),/\$slot-member:pe-color-panel\.Position|\$member:pe-color-canvas\.Size/);
  const controls=panel.children.find(s=>s.slot.name==='Controls');
  const fields=(s,t)=>s.components.find(c=>c.type.endsWith('.UIX.'+t)).fields;
  const column=fields(controls,'VerticalLayout');
  assert.deepEqual(controls.children.map(n=>n.slot.name),['ColorPicker','Color actions','Color setting help']);
  const [picker,actions,help]=controls.children;
  assert.equal(column.ForceExpandHeight,false);
  sameLength(column.PaddingTop,color.padding*0.65);
  sameLength(column.Spacing,color.gap*0.65);
  sameLength(fields(picker,'LayoutElement').PreferredHeight,color.colorButtonHeight*0.65);
  sameLength(fields(actions,'LayoutElement').PreferredHeight,color.actionRowHeight*0.65);
  assert.equal(fields(help,'LayoutElement').FlexibleHeight,1);
  assert.equal(fields(actions,'HorizontalLayout').ForceExpandWidth,false);
  assert.deepEqual(actions.children.map(n=>n.slot.name),['CVRead','CVWrite']);
  for(const button of actions.children){
    const m=fields(button,'LayoutElement');
    assert.deepEqual([m.PreferredWidth,m.FlexibleWidth,m.FlexibleHeight],[0,1,-1]);
  }
  for(const row of [...controls.children,...actions.children]){
    const rect=fields(row,'RectTransform');
    assert.deepEqual(rect.OffsetMin,[0,0]);
    assert.deepEqual(rect.OffsetMax,[0,0]);
  }
  const back=panel.children.find(s=>s.slot.name==='Backdrop').children[0];
  assert(back.children.some(s=>s.slot.name==='trivrLogo'));
});

test('follow uses the shared Pin texture through its local sprite',()=>{
  const {icons}=require('../../shared/images.json');
  const scene=require('../content/packer-editor/live.json');
  const get=(s,k)=>s.children.find(n=>n.slot.key===k);
  const buttons=get(get(get(get(scene,'pe-work'),'pe-toolbar'),'pe-controls'),'pe-panel-row');
  const icon=get(buttons,'uix-button--pe-follow').children.find(s=>s.slot.name==='Icon');
  const pin=get(get(get(scene,'pe-assets'),'pe-ui-icons'),'pe-ui-icon-pin');
  const [texture,sprite]=pin.components;
  assert.equal(texture.fields.URL,icons.pin);
  assert.equal(sprite.fields.Texture,'$component:'+texture.key);
  assert.equal(icon.components.find(c=>c.type.endsWith('.UIX.Image')).fields.Sprite,'$component:'+sprite.key);
});

test('edit menu uses the original fixed dimensions and anchor without a driver',()=>{
  const scene=require('../content/packer-editor/live.json');
  const ui=scene.children.find(n=>n.slot.name==='UI');
  const panel=ui.children.find(n=>n.slot.key==='pe-edit-panel');
  assert.deepEqual(panel.components.find(c=>c.type.endsWith('.UIX.Canvas')).fields.Size,[208,47]);
  assert.deepEqual(panel.slot.position,[-0.35,0.06535,-0.03]);
  assert.doesNotMatch(JSON.stringify(scene),/\$slot-member:pe-edit-panel\.Position|\$member:pe-edit-canvas\.Size/);
  assert.doesNotMatch(JSON.stringify(require('../flux/packer-editor/live.json')),/pe-edit-position|pe-edit-canvas\.Size/);
});

test('editor scene uses prefixed DV paths before packing into the template',()=>{
  function visit(slot) {
    if (slot.slot.name==='DV') {
      const names=slot.children.map(n=>n.slot.name);
      assert.deepEqual(names,['Config.','Static.','State.'].flatMap(prefix=>names.filter(n=>n.startsWith(prefix)).sort()));
    }
    for (const {fields} of slot.components || []) {
      const name=fields?.VariableName;
      if (name && /^(TRPGItemPacker|PackerFollow)\//.test(name))
        assert.match(name,/\/(State|Static|Config)\..+$/,slot.slot.name);
    }
    slot.children?.forEach(visit);
  }
  visit(require('../content/packer-editor/live.json'));
});

test('DV groups keep static references before state, including in the inspector',()=>{
  const slot=(name,index)=>({name:{value:name},orderOffset:{value:index}});
  const root={name:{value:'DV'},children:['Config.PanelColor.Main','Static.RootSlot','State.NameFullText'].map(slot)};
  verifyVariableOrder(root);
  root.children[2].orderOffset.value=1000;
  assert.throws(()=>verifyVariableOrder(root),/OrderOffset/);
  root.children.reverse();
  assert.throws(()=>verifyVariableOrder(root),/DV order/);
});

test('editor modules and follow cleanup share the System slot directly under the item',()=>{
  const scene=require('../content/packer-editor/live.json');
  const manifest=require('../flux/packer-editor/live.json');
  const child=(parent,name)=>parent.children.find(s=>s.slot.name===name);
  assert.deepEqual(scene.children.map(n=>n.slot.name).sort(),['Assets','DV','System','UI']);
  const system=child(scene,'System');
  const target='$slot:'+system.slot.key;
  assert.equal(manifest.parent,target);
  for(const m of manifest.modules){
    if(m.bindings.Root) assert.equal(m.bindings.Root.target,target,m.module);
  }
  const template=child(child(system,'Templates'),'Follow template');
  assert.equal(manifest.modules.find(m=>m.module==='PackerUI').bindings.Template.target,'$slot:'+template.slot.key);
  const owner=child(child(template,'DV'),'Static.Owner');
  assert.equal(owner.components[0].fields.Reference,target);
  assert(system.components.some(c=>c.type.endsWith('.DestroyProxy')));
});

test('impulse buttons reject swapped actions, foreign targets and missing event delivery',()=>{
  const ui={name:{value:'UI'},children:[]};
  const part=(type,members)=>({componentType:'[FrooxEngine]FrooxEngine.'+type,members});
  function collect(n) {
    const trigger=n.components?.find(c=>c.type.endsWith('.ButtonDynamicImpulseTrigger'));
    if (trigger) {
      assert.equal(trigger.fields.Target,'$slot:pe-logic');
      ui.children.push({name:{value:n.slot.name},components:[
        part('UIX.Button',{SendSlotEvents:{value:true}}),
        part('ButtonDynamicImpulseTrigger',{Enabled:{value:true},ExcludeDisabled:{value:true},
          Target:{targetId:'system'},PressedTag:{value:trigger.fields.PressedTag}})
      ]});
    }
    n.children?.forEach(collect);
  }
  collect(require('../content/packer-editor/live.json'));
  const verify=()=>verifyButtonImpulses(ui,'system');
  verify();
  const button=ui.children.find(s=>s.name.value==='uix-button--pe-public-all');
  const [control,trigger]=button.components.map(c=>c.members);
  trigger.PressedTag.value='Packer/PublicRestricted';
  assert.throws(verify,/public-all PressedTag/);
  trigger.PressedTag.value='Packer/PublicAll';
  trigger.Target.targetId='other-system';
  assert.throws(verify,/public-all impulse target/);
  trigger.Target.targetId='system';
  control.SendSlotEvents.value=false;
  assert.throws(verify,/public-all SendSlotEvents/);
  control.SendSlotEvents.value=true;
  trigger.Enabled.value=false;
  assert.throws(verify,/public-all impulse disabled/);
  button.components.pop();
  assert.throws(verify,/Expected one impulse/);
  ui.children.splice(ui.children.indexOf(button),1);
  assert.throws(verify,/Missing impulse buttons/);
});

test('button and checkbox references must stay local after duplication',()=>{
  const {root,checks,condition,buttons}=sidebarFixture();
  const s=buttons.find(b=>b.name.value==='uix-button--pe-snap');
  const drive=s.components[0].members.ColorDrivers.elements[0].members.ColorDrive;
  const visual=checks.snap.CheckVisual;
  assert.deepEqual(verifyControls(root),{buttons:11,checkboxes:11});
  const events=s.components[0].members.SendSlotEvents;
  events.value=false;
  assert.throws(()=>verifyControls(root),/Invalid Checkbox uix-button--pe-snap/);
  events.value=true;
  condition.targetId='old-checkbox-state';
  assert.throws(()=>verifyControls(root),/Snap condition/);
  condition.targetId='snap';
  drive.targetId='other-tint';
  assert.throws(()=>verifyControls(root),/Wrong background/);
  drive.targetId='snap-tint';
  visual.targetId='other-state';
  assert.throws(()=>verifyControls(root),/CheckVisual/);
});

function sidebarFixture() {
  const part=(type,members)=>({componentType:'[FrooxEngine]FrooxEngine.'+type,members});
  const slot=(value,children=[],components=[])=>({name:{value},children,components});
  const numbers=Array.from({length:8},(_,i)=>i+1);
  const keys=['grab','receivable','snap',...numbers.map(i=>'pl'+i)];
  const checks={},drives={},labels={};
  const buttons=keys.map(k=>{
    checks[k]={TargetState:{targetId:k},CheckVisual:{targetId:k+'-display'}};
    drives[k]=['Face','Ink','label'].map(field=>({targetId:k+'-'+field}));
    labels[k]=slot('pe-'+k+'-label',[],[
      part('UIX.Text',{Content:{id:k+'-text'}}),
      part('BooleanValueDriver<colorX>',{State:{id:k+'-Ink'}}),
      part('BooleanValueDriver<string>',{State:{id:k+'-label'},TargetField:{targetId:k+'-text'}})
    ]);
    const parts=[
      part('UIX.Button',{SendSlotEvents:{value:true},ColorDrivers:{elements:[{members:{ColorDrive:{targetId:k+'-tint'}}}]}}),
      part('UIX.Image',{Tint:{id:k+'-tint'}}),part('UIX.Checkbox',checks[k]),
      part('BooleanValueDriver<colorX>',{State:{id:k+'-Face'}}),
      part('ValueMultiDriver<bool>',{Value:{id:k+'-display'},Drives:{elements:drives[k]}})
    ];
    if(k==='snap')parts.push(part('ValueField<bool>',{Value:{id:k}}));
    return slot('uix-button--pe-'+k,[labels[k]],parts);
  });
  const system=slot('System',[]);
  const players=numbers.map(i=>slot(String(i),[],[
    part('ValueField<bool>',{Value:{id:'member'+i}}),
    part('DynamicValueVariableDriver<bool>',{Target:{targetId:'member'+i},VariableName:{value:'World/TRPG.IsPL.'+i}}),
    part('MultiBoolConditionDriver',{Mode:{value:'All'},Target:{targetId:'show'+i},Conditions:{
      elements:['pl'+i,'member'+i].map(targetId=>({members:{Field:{targetId},Invert:{value:false}}}))
    }})
  ]));
  const outputs=numbers.map(i=>slot('State.Show.PL.'+i,[],[
    part('DynamicValueVariable<bool>',{Value:{id:'show'+i}}),part('ValueField<bool>',{Value:{id:'pl'+i}})
  ]));
  const any=(id,inputs)=>({Mode:{value:'Any'},Target:{targetId:id},Conditions:{
    elements:inputs.map(targetId=>({members:{Field:{targetId},Invert:{value:targetId==='restricted'}}}))
  }});
  const visibility=any('panel',['gm',...numbers.map(i=>'show'+i),'restricted']);
  const selected=any('any',numbers.map(i=>'pl'+i));
  system.children.push(slot('WorldDVControl',players,[
    part('ValueField<bool>',{Value:{id:'gm'}}),
    part('DynamicValueVariableDriver<bool>',{Target:{targetId:'gm'},VariableName:{value:'World/TRPG.IsGM'}}),
    part('MultiBoolConditionDriver',visibility)
  ]));
  const condition={targetId:'snap'};
  const quad=slot('Quad',[],[
    part('GrabbableReceiverSurface',{Enabled:{id:'receiver'}}),
    part('MultiBoolConditionDriver',{Target:{targetId:'receiver'},Conditions:{elements:[{members:{Field:condition}}]}})
  ]);
  const panel=slot('Panel',[slot('OpenPanel',[slot('Surface',[quad])])]);
  panel.isActive={id:'panel'};
  const dv=slot('DV',[
    slot('State.HasSelectedPL',[],[part('DynamicValueVariable<bool>',{Value:{id:'any'}}),part('MultiBoolConditionDriver',selected)]),
    slot('State.CanViewOnlyGM',[],[part('DynamicValueVariable<bool>',{Value:{id:'restricted'}})]),...outputs
  ]);
  const root=slot('Packer',[system,panel,slot('UI',buttons),dv],[
    part('Grabbable',{Enabled:{id:'grab'},Receivable:{id:'receivable'}})
  ]);
  return {root,checks,drives,labels,players,visibility,selected,buttons,condition};
}

test('all four UI canvases use the same main color on both sides',()=>{
  const scene=require('../content/packer-editor/live.json');
  const child=(s,name)=>s.children.find(n=>n.slot.name===name);
  const canvases=child(scene,'UI').children.filter(n=>n.components.some(c=>c.type.endsWith('.UIX.Canvas')));
  assert.equal(canvases.length,4);
  for(const canvas of canvases){
    const front=child(canvas,'Backdrop');
    for(const side of [front,child(front,'Rear cover')]){
      const image=side.components.find(c=>c.type.endsWith('.UIX.Image'));
      const driver=side.components.find(c=>c.type.endsWith('.DynamicValueVariableDriver<colorX>'));
      assert.equal(driver.fields.VariableName,'TRPGItemPacker/Config.PanelColor.Main');
      assert.equal(driver.fields.Target,'$member:'+image.key+'.Tint');
    }
  }
});

test('headings, help, menu links and dividers share TextMain with separate divider opacity',()=>{
  const scene=require('../content/packer-editor/live.json');
  const child=(s,name)=>s.children.find(n=>n.slot.name===name);
  const material=child(child(scene,'Assets'),'Dividers').components[0];
  assert.deepEqual(material.fields.Tint,[1,1,1,0.22]);
  const name='State.PanelColor.TextMain';
  const path='TRPGItemPacker/'+name;
  assert.equal(child(child(scene,'DV'),name).components[0].fields.VariableName,path);
  let count=0,lines=0;
  function visit(n){
    for(const c of n.components||[]){
      if(c.fields?.VariableName!==path)continue;
      const target=n.components.find(t=>c.fields.Target==='$member:'+t.key+
        (t.type.endsWith('.UIX.Image')?'.Tint':'.Color'));
      assert(target,n.slot.name);
      if(n.slot.name.startsWith('Divider ')){
        assert.equal(target.fields.Material,'$component:'+material.key);
        lines++;
      }
      count++;
    }
    for(const sub of n.children||[])visit(sub);
  }
  visit(child(scene,'UI'));
  assert.equal(count,12);
  assert.equal(lines,3);
});

test('button backgrounds and labels use opposite Config inks seeded from PlatformColorPalette',()=>{
  const scene=require('../content/packer-editor/live.json');
  const ui=scene.children.find(n=>n.slot.name==='UI');
  const dv=scene.children.find(n=>n.slot.name==='DV');
  for(const [name,rgb] of [['DarkInk',[17,21,29]],['LightInk',[225,225,224]]]){
    const [ink]=dv.children.find(n=>n.slot.name==='Config.PanelColor.'+name).components;
    assert.equal(ink.fields.VariableName,'TRPGItemPacker/Config.PanelColor.'+name);
    assert.deepEqual(ink.initialFields.Value,[...rgb.map(v=>v/255),1]);
  }
  assert(!ui.children.some(n=>n.slot.name==='Theme'));
  assert.doesNotMatch(JSON.stringify(scene),/State\.PanelColor\.(OffFace|OnFace)/);
  const part=(n,type)=>n.components.find(c=>c.type.endsWith('.'+type));
  let buttons=0, direct=0, actions=0;
  function visit(n) {
    assert.notEqual(n.slot.name,'Visual');
    function checkInk(owner,field,key){
      const drivers=owner.components.filter(c=>c.type.endsWith('.DynamicValueVariableDriver<colorX>')&&c.fields.Target==='$member:'+field);
      assert.deepEqual(drivers.map(c=>c.fields.VariableName),['TRPGItemPacker/Config.PanelColor.'+key],field);
    }
    if(n.slot.name==='pe-public-fixed')checkInk(n,part(n,'UIX.Image').key+'.Tint','DarkInk');
    if(n.slot.name.startsWith('uix-button--') && part(n,'UIX.Image') && !part(n,'BooleanValueDriver<colorX>')) {
      checkInk(n,part(n,'UIX.Button').key+'.BaseColor','LightInk');
      actions++;
    }
    if(n.slot.name.startsWith('uix-button--') && part(n,'BooleanValueDriver<colorX>')) {
      buttons++;
      const key=n.slot.key.slice('uix-button--'.length);
      const label=n.children.find(c=>c.slot.key===key+'-label');
      const face=part(n,'BooleanValueDriver<colorX>');
      checkInk(n,face.key+'.FalseValue','LightInk');
      checkInk(n,face.key+'.TrueValue','DarkInk');
      const ink=part(label,'BooleanValueDriver<colorX>');
      checkInk(label,ink.key+'.FalseValue','DarkInk');
      checkInk(label,ink.key+'.TrueValue','LightInk');
      const driver=part(n,'ValueMultiDriver<bool>');
      assert.equal(face.fields.TargetField,'$member:'+n.slot.key+'-button.BaseColor');
      for(const target of [face,ink])assert(driver.fields.Drives.includes('$member:'+target.key+'.State'));
      const multi=part(label,'ValueMultiDriver<colorX>');
      if(/^pe-pl[1-8]$/.test(key)) {
        assert(!multi);
        assert.equal(ink.fields.TargetField,'$member:'+key+'-label-text.Color');
        direct++;
      } else {
        assert.equal(ink.fields.TargetField,'$member:'+multi.key+'.Value');
        assert(multi.fields.Drives.includes('$member:'+key+'-label-text.Color'));
      }
    }
    for(const c of n.children||[])visit(c);
  }
  visit(ui);
  assert.equal(buttons,19);
  assert.equal(actions,3); // The three native color controls are added by the packer.
  assert.equal(direct,8);
});

test('standalone scene only uses ValueMultiDriver for multiple targets',()=>{
  function visit(n) {
    for(const c of n.components||[]) {
      if(c.type.includes('.ValueMultiDriver<')) assert(c.fields.Drives?.length>1,c.key);
      if(c.type.includes('.ValueDriver<')) {
        const source=n.components.find(f=>'$member:'+f.key+'.Value'===c.fields.ValueSource);
        assert.equal(source.type,c.type.replace('ValueDriver','ValueField'));
        assert(c.fields.DriveTarget.startsWith('$slot-member:'));
      }
    }
    for(const child of n.children||[])visit(child);
  }
  visit(require('../content/packer-editor/live.json'));
});

test('each label driver lives with the UIX.Text whose content it changes',()=>{
  const {root,labels}=sidebarFixture();
  const driver=labels.receivable.components.find(c=>c.componentType.endsWith('.BooleanValueDriver<string>'));
  driver.members.TargetField.targetId='grab-text';
  assert.throws(()=>verifyCheckboxBindings(root),/receivable label TargetField/);
  driver.members.TargetField.targetId='receivable-text';
  root.components.push(labels.receivable.components.pop());
  assert.throws(()=>verifyCheckboxBindings(root),/receivable label TargetField/);
});

test('Receive uses the same single-line toggle format as Grab and Snap',()=>{
  const ui=require('../content/packer-editor/live.json').children.find(s=>s.slot.name==='UI');
  const controls=ui.children.find(s=>s.slot.key==='pe-toolbar').children.find(s=>s.slot.key==='pe-controls');
  const panel=controls.children.find(s=>s.slot.key==='pe-panel-row');
  for(const [parent,key,text] of [[panel,'grab','Grab'],[panel,'receivable','Receive'],[controls,'snap','Snap']]){
    const button=parent.children.find(s=>s.slot.key==='uix-button--pe-'+key);
    const label=button.children.find(s=>s.slot.key==='pe-'+key+'-label');
    const driver=label.components.find(c=>c.type.endsWith('.BooleanValueDriver<string>')).fields;
    assert.equal(driver.TrueValue,text+' ON');
    assert.equal(driver.FalseValue,text+' OFF');
  }
});

test('Grab and Receive target the local Grabbable and share no display fields',()=>{
  const {root,checks,drives}=sidebarFixture();
  assert.equal(verifyCheckboxBindings(root),11);
  checks.receivable.TargetState.targetId='grab';
  assert.throws(()=>verifyCheckboxBindings(root),/receivable TargetState/);
  checks.receivable.TargetState.targetId='receivable';
  checks.grab.TargetState.targetId='intermediate';
  assert.throws(()=>verifyCheckboxBindings(root),/grab TargetState/);
  checks.grab.TargetState.targetId='grab';
  drives.receivable[2].targetId='grab-label';
  assert.throws(()=>verifyCheckboxBindings(root),/receivable visual targets/);
  drives.receivable.pop();
  assert.throws(()=>verifyCheckboxBindings(root),/receivable visual targets/);
});

test('panel uses viewer results and the GM warning uses saved PL choices even for a non-member',()=>{
  const {root,visibility,selected}=sidebarFixture();
  verifyCheckboxBindings(root);
  const first=selected.Conditions.elements[0].members.Field;
  first.targetId='show1';
  assert.throws(()=>verifyCheckboxBindings(root),/HasSelectedPL/);
  first.targetId='pl1';
  visibility.Conditions.elements[1].members.Field.targetId='pl1';
  assert.throws(()=>verifyCheckboxBindings(root),/Panel.Active/);
  visibility.Conditions.elements[1].members.Field.targetId='show1';
  visibility.Conditions.elements.at(-1).members.Invert.value=false;
  assert.throws(()=>verifyCheckboxBindings(root),/Panel.Active/);
});

test('PL1 cannot toggle or highlight PL2 even inside the same packer',()=>{
  const {root,checks}=sidebarFixture();
  checks.pl1.TargetState.targetId='pl2';
  assert.throws(()=>verifyCheckboxBindings(root),/pl1 TargetState/);
  checks.pl1.TargetState.targetId='pl1';
  checks.pl1.CheckVisual.targetId='pl2-display';
  assert.throws(()=>verifyCheckboxBindings(root),/pl1 CheckVisual/);
});

test('all eight PL controls distinguish the stored setting from viewer membership',()=>{
  for(let i=1;i<=8;i++) {
    const {root,checks,players}=sidebarFixture();
    const state=checks['pl'+i].TargetState;
    state.targetId='member'+i;
    assert.throws(()=>verifyCheckboxBindings(root),/must not modify player membership/);
    state.targetId='pl'+i;
    const gate=players[i-1].components.find(c=>c.members.Conditions).members;
    gate.Conditions.elements[0].members.Field.targetId='pl'+(i%8+1);
    assert.throws(()=>verifyCheckboxBindings(root),/TargetState and membership/);
  }
});

test('CheckVisual owns the display driver and its outputs without competing copies',()=>{
  const {root}=sidebarFixture();
  const target={targetId:'grab-display'};
  root.components.push({componentType:'[FrooxEngine]FrooxEngine.ValueCopy<bool>',members:{Target:target}});
  for(const id of ['grab-display','grab-Face','grab-Ink','grab-label']) {
    target.targetId=id;
    assert.throws(()=>verifyCheckboxBindings(root),/grab competing visual drive/);
  }
});
