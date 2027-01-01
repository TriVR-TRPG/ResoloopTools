const test = require('node:test');
const assert = require('node:assert/strict');
const {field,verifyReferences,verifyCanvases,verifyControls,verifyButtonImpulses,verifyCheckboxBindings,verifyDynamicBindings} = require('./world.cjs');
const {prepare} = require('./prepare.cjs');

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

test('sidebar canvas sizes round to the nearest whole unit at 0.001 scale',()=>{
  const ui=require('../content/packer-editor/live.json').children.find(s=>s.slot.name==='UI');
  for(const [key,width,height] of [
    ['pe-toolbar',320,856],['pe-public-panel',320,220],['pe-edit-panel',320,72],['pe-color-rear-cover',320,200]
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
  const audience=get(modes,'pe-audience');
  sameLength(measure(modes,modes.children.filter(c=>c!==audience)).height,143);
  assert(measure(modes).height<=416);
  sameLength(measure(audience).height,fields(audience,'LayoutElement').PreferredHeight);
  const row=get(get(ui,'pe-edit-panel'),'pe-edit-controls');
  assert.equal(fields(row,'HorizontalLayout').ForceExpandHeight,true);
  assert.deepEqual(row.children.map(c=>fields(c,'LayoutElement').FlexibleWidth),[1,1]);
});

test('one grid places PL 1 through 8 in reading order with four equal-height rows',()=>{
  const ui=require('../content/packer-editor/live.json').children.find(s=>s.slot.name==='UI');
  const cfg=require('../content/packer-editor/subpanel-layout.json');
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
  for(const width of [cfg.minimumWidth,cfg.publicWidth]) {
    const available=width*0.65-PaddingLeft-PaddingRight;
    assert.equal(Math.floor(Math.fround((available+dx)/(w+dx))),2);
  }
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

test('Snap conversion rewrites the receiver condition inside its SyncObject list',()=>{
  const Types=[];
  const part=(type,Data)=>({Type:Types.push('[FrooxEngine]FrooxEngine.'+type)-1,Data});
  const slot=(name,Children=[],parts=[])=>({
    Name:{Data:name},Active:{ID:name},Children,Components:{Data:parts},
    Position:{Data:[0,0,0]},Rotation:{Data:[0,0,0,1]},Scale:{Data:[1,1,1]}
  });
  const check={State:{ID:'internal',Data:true},TargetState:{Data:null},CheckVisual:{Data:'visual'}};
  const toggle=slot('ToggleSnap',[],[
    part('UIX.Button',{SendSlotEvents:{},ColorDrivers:{Data:[{ColorDrive:{Data:'tint'}}]}}),
    part('UIX.Checkbox',check),part('BooleanValueDriver<colorX>',{State:{ID:'visual'}})
  ]);
  const receiver={Field:{Data:'internal'},Invert:{Data:false}};
  const quad=slot('Quad',[],[
    part('GrabbableReceiverSurface',{Enabled:{ID:'receiver'}}),
    part('MultiBoolConditionDriver',{Target:{Data:'receiver'},Conditions:{Data:[receiver]}})
  ]);
  const item=slot('Packer',[toggle,slot('Panel',[slot('OpenPanel',[slot('Surface',[quad])])])],[
    part('DynamicVariableSpace',{SpaceName:{Data:'TRPGItemPacker'},OnlyDirectBinding:{Data:true}}),
    part('DynamicValueVariable<colorX>',{VariableName:{Data:'TRPGItemPacker/State.PanelColor.Main'},Value:{ID:'main'}})
  ]);
  prepare({Types,Object:{Children:[item]}},{});
  assert.notEqual(check.TargetState.Data,'internal');
  assert.equal(receiver.Field.Data,check.TargetState.Data);
  assert.equal(verifyCheckboxBindings(item,Types),1);
});

test('editor scene uses prefixed DV paths before packing into the template',()=>{
  function visit(slot) {
    for (const {fields} of slot.components || []) {
      const name=fields?.VariableName;
      if (name && /^(TRPGItemPacker|PackerFollow)\//.test(name))
        assert.match(name,/\/(State|Static|Config)\..+$/,slot.slot.name);
    }
    slot.children?.forEach(visit);
  }
  visit(require('../content/packer-editor/live.json'));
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
  const owner=child(child(child(system,'Follow template'),'DV'),'Static.Owner');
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
  const part=(type,members)=>({componentType:'[FrooxEngine]FrooxEngine.'+type,members});
  const drive={targetId:'tint'},visual={targetId:'state'};
  const s={name:{value:'ToggleSnap'},components:[
    part('UIX.Button',{SendSlotEvents:{value:true},ColorDrivers:{elements:[{members:{ColorDrive:drive}}]}}),
    part('UIX.Image',{Tint:{id:'tint'}}),
    part('UIX.Checkbox',{TargetState:{targetId:'value'},CheckVisual:visual})
  ]};
  s.components.push(part('ValueField<bool>',{Value:{id:'value'}}),
    part('BooleanValueDriver<colorX>',{State:{id:'state'}}));
  const slot=(value,children=[],components=[])=>({name:{value},children,components});
  const condition={targetId:'value'};
  const quad=slot('Quad',[],[
    part('GrabbableReceiverSurface',{Enabled:{id:'receiver'}}),
    part('MultiBoolConditionDriver',{Target:{targetId:'receiver'},Conditions:{elements:[{members:{Field:condition}}]}})
  ]);
  const root={children:[s,slot('Panel',[slot('OpenPanel',[slot('Surface',[quad])])])]};
  assert.deepEqual(verifyControls(root),{buttons:1,checkboxes:1});
  const events=s.components[0].members.SendSlotEvents;
  events.value=false;
  assert.throws(()=>verifyControls(root),/Invalid Checkbox ToggleSnap/);
  events.value=true;
  condition.targetId='old-checkbox-state';
  assert.throws(()=>verifyControls(root),/Snap condition/);
  condition.targetId='value';
  drive.targetId='other-tint';
  assert.throws(()=>verifyControls(root),/Wrong background/);
  drive.targetId='tint';
  visual.targetId='other-state';
  assert.throws(()=>verifyControls(root),/CheckVisual/);
});

function sidebarFixture() {
  const part=(type,members)=>({componentType:'[FrooxEngine]FrooxEngine.'+type,members});
  const slot=(value,children=[],components=[])=>({name:{value},children,components});
  const numbers=Array.from({length:8},(_,i)=>i+1);
  const keys=['grab','receivable',...numbers.map(i=>'pl'+i)];
  const checks={},drives={},labels={};
  const buttons=keys.map(k=>{
    checks[k]={TargetState:{targetId:k},CheckVisual:{targetId:k+'-display'}};
    labels[k]=slot('pe-'+k+'-label',[],[
      part('UIX.Text',{Content:{id:k+'-text'}}),
      part('BooleanValueDriver<string>',{State:{id:k+'-label'},TargetField:{targetId:k+'-text'}})
    ]);
    return slot('uix-button--pe-'+k,[labels[k]],[part('UIX.Checkbox',checks[k])]);
  });
  const visuals=keys.map(k=>{
    drives[k]=['Face','Ink','label'].map(field=>({targetId:k+'-'+field}));
    const colors=['Face','Ink'].map(name=>slot(name,[],[
      part('BooleanValueDriver<colorX>',{State:{id:k+'-'+name}})
    ]));
    return slot(k+' visual',colors,[
      part('ValueMultiDriver<bool>',{Value:{id:k+'-display'},Drives:{elements:drives[k]}})
    ]);
  });
  const system=slot('System',[slot('Driver.Sidebar',visuals)]);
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
  const panel=slot('Panel');
  panel.isActive={id:'panel'};
  const dv=slot('DV',[
    slot('State.HasSelectedPL',[],[part('DynamicValueVariable<bool>',{Value:{id:'any'}}),part('MultiBoolConditionDriver',selected)]),
    slot('State.CanViewOnlyGM',[],[part('DynamicValueVariable<bool>',{Value:{id:'restricted'}})]),...outputs
  ]);
  const root=slot('Packer',[system,panel,slot('UI',buttons),dv],[
    part('Grabbable',{Enabled:{id:'grab'},Receivable:{id:'receivable'}})
  ]);
  return {root,checks,drives,labels,players,visibility,selected};
}

test('each label driver lives with the UIX.Text whose content it changes',()=>{
  const {root,labels}=sidebarFixture();
  const driver=labels.receivable.components[1];
  driver.members.TargetField.targetId='grab-text';
  assert.throws(()=>verifyCheckboxBindings(root),/receivable label TargetField/);
  driver.members.TargetField.targetId='receivable-text';
  root.components.push(labels.receivable.components.pop());
  assert.throws(()=>verifyCheckboxBindings(root),/receivable label TargetField/);
});

test('Grab and Receivable target the local Grabbable and share no display fields',()=>{
  const {root,checks,drives}=sidebarFixture();
  assert.equal(verifyCheckboxBindings(root),10);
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
