const test = require('node:test');
const assert = require('node:assert/strict');
const {field,verifyReferences,verifyCanvases,verifyControls,verifyCheckboxBindings,verifyDynamicBindings} = require('./world.cjs');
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
  assert.equal(height,fields(toolbar,'Canvas').Size[1]);
  assert.equal(height-centers['pe-appearance-row'],750);
  assert.equal(height-centers['uix-button--pe-public'],603);
  assert.equal(height-centers['uix-button--pe-edit-open'],59);
  const actions=get(layout,'pe-panel-row'),grid=fields(actions,'GridLayout');
  assert.deepEqual(actions.children.map(c=>c.slot.key),
    ['grab','receivable','follow','reset-scale'].map(id=>'uix-button--pe-'+id));
  const {PaddingLeft,PaddingRight}=fields(layout,'VerticalLayout');
  assert.equal(2*grid.CellSize[0]+grid.Spacing[0],fields(toolbar,'Canvas').Size[0]-PaddingLeft-PaddingRight);
  assert.equal(2*grid.CellSize[1]+grid.Spacing[1],fields(actions,'LayoutElement').PreferredHeight);
  const modes=get(get(ui,'pe-public-panel'),'pe-public-controls');
  const audience=get(modes,'pe-audience');
  assert.equal(measure(modes,modes.children.filter(c=>c!==audience)).height,220);
  assert(measure(modes).height<=640);
  assert.equal(measure(audience).height,fields(audience,'LayoutElement').PreferredHeight);
  const row=get(get(ui,'pe-edit-panel'),'pe-edit-controls');
  assert.equal(fields(row,'HorizontalLayout').ForceExpandHeight,true);
  assert.deepEqual(row.children.map(c=>fields(c,'LayoutElement').FlexibleWidth),[1,1]);
});

test('one grid places PC 1 through 8 in reading order with four equal-height rows',()=>{
  const ui=require('../content/packer-editor/live.json').children.find(s=>s.slot.name==='UI');
  const cfg=require('../content/packer-editor/subpanel-layout.json');
  const grid=['pe-public-panel','pe-public-controls','pe-audience','pe-pc-grid']
    .reduce((s,key)=>s.children.find(c=>c.slot.key===key),ui);
  const fields=type=>grid.components.find(c=>c.type.endsWith('.UIX.'+type)).fields;
  const layout=fields('GridLayout'),[w,h]=layout.CellSize,[dx,dy]=layout.Spacing;
  assert.deepEqual(grid.children.map(s=>s.slot.key),Array.from({length:8},(_,i)=>'uix-button--pe-pl'+(i+1)));
  assert(grid.children.every(s=>!s.components.some(c=>c.type.endsWith('.UIX.LayoutElement'))));
  assert.equal(layout.ExpandWidthToFit,true);
  assert.equal(layout.PreserveAspectOnExpand,false);
  for(const width of [cfg.minimumWidth,cfg.publicWidth]) {
    assert.equal(Math.floor((width-2*cfg.padding+dx)/(w+dx)),2);
  }
  assert.equal(fields('LayoutElement').PreferredHeight,4*h+3*dy);
});

test('direct binding requires qualified DV names on drivers and connected Flux strings',()=>{
  const native='[FrooxEngine]FrooxEngine.';
  const flux='[ProtoFluxBindings]FrooxEngine.ProtoFlux.Runtimes.Execution.Nodes.FrooxEngine.Variables.';
  const direct={value:true},name={value:'TRPGItemPacker/isPanelOpen'};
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
    field.value='TRPGItemPacker/isPanelOpen';
  }
  path.value='Other/isPanelOpen';
  assert.throws(()=>verifyDynamicBindings(root),/Unknown DV path/);
  path.value=name.value;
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
  const copy={WriteBack:{Data:true},Source:{Data:'internal'},Target:{Data:'sidebar'}};
  const snap=slot('snap',[],[part('ValueField<bool>',{Value:{ID:'sidebar'}}),part('ValueCopy<bool>',copy)]);
  const item=slot('Packer',[toggle,slot('Panel',[slot('OpenPanel',[slot('Surface',[quad])])]),
    slot('Astra',[slot('System',[slot('UI settings',[snap])])])],[
    part('DynamicVariableSpace',{SpaceName:{Data:'TRPGItemPacker'},OnlyDirectBinding:{Data:true}}),
    part('DynamicValueVariable<colorX>',{VariableName:{Data:'TRPGItemPacker/PanelColor.Main'},Value:{ID:'main'}})
  ]);
  prepare({Types,Object:{Children:[item]}},{});
  assert.notEqual(check.TargetState.Data,'internal');
  assert.equal(copy.Source.Data,check.TargetState.Data);
  assert.equal(receiver.Field.Data,check.TargetState.Data);
  assert.equal(verifyCheckboxBindings(item,Types),1);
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
  const snap=slot('snap',[],[
    part('ValueField<bool>',{Value:{id:'sidebar'}}),
    part('ValueCopy<bool>',{WriteBack:{value:true},Source:{targetId:'value'},Target:{targetId:'sidebar'}})
  ]);
  const root={children:[s,slot('Panel',[slot('OpenPanel',[slot('Surface',[quad])])]),
    slot('Astra',[slot('System',[slot('UI settings',[snap])])])]};
  assert.deepEqual(verifyControls(root),{buttons:1,checkboxes:1});
  condition.targetId='old-checkbox-state';
  assert.throws(()=>verifyControls(root),/Snap condition/);
  condition.targetId='value';
  drive.targetId='other-tint';
  assert.throws(()=>verifyControls(root),/Wrong background/);
  drive.targetId='tint';
  visual.targetId='other-state';
  assert.throws(()=>verifyControls(root),/CheckVisual/);
});

test('Receivable writes back only to the local body Grabbable.Receivable',()=>{
  const part=(type,members)=>({componentType:'[FrooxEngine]FrooxEngine.'+type,members});
  const slot=(value,children=[],components=[])=>({name:{value},children,components});
  const adapter={WriteBack:{value:true},Source:{targetId:'receive'},Target:{targetId:'state'}};
  const setting=slot('receivable',[],[
    part('ValueField<bool>',{Value:{id:'state'}}),part('ValueCopy<bool>',adapter)
  ]);
  const face=slot('Face',[],[part('BooleanValueDriver<colorX>',{State:{id:'face'}})]);
  const system=slot('System',[slot('UI settings',[setting]),
    slot('Driver.Sidebar',[slot('receivable visual',[face])])]);
  const button=slot('uix-button--pe-receivable',[],[
    part('UIX.Checkbox',{TargetState:{targetId:'state'},CheckVisual:{targetId:'face'}})
  ]);
  const root=slot('Packer',[slot('Astra',[system,button])],[
    part('Grabbable',{Enabled:{id:'grab'},Receivable:{id:'receive'}})
  ]);
  assert.equal(verifyCheckboxBindings(root),1);
  for(const other of ['grab','original-receivable']) {
    adapter.Source.targetId=other;
    assert.throws(()=>verifyCheckboxBindings(root),/Receivable source/);
  }
  adapter.Source.targetId='receive';
  adapter.Target.targetId='snap';
  assert.throws(()=>verifyCheckboxBindings(root),/Receivable write-back/);
  adapter.WriteBack.value=false;
  assert.throws(()=>verifyCheckboxBindings(root),/Missing Receivable write-back/);
});

test('PC1 cannot toggle or highlight PC2 even inside the same packer',()=>{
  const part=(type,members)=>({componentType:'[FrooxEngine]FrooxEngine.'+type,members});
  const slot=(value,children=[],components=[])=>({name:{value},children,components});
  const pcs=[1,2];
  const system=slot('System',[
    slot('UI settings',pcs.map(i=>slot('pl'+i,[],[part('ValueField<bool>',{Value:{id:'pc'+i}})]))),
    slot('Driver.Sidebar',pcs.map(i=>slot('pl'+i+' visual',[
      slot('Face',[],[part('BooleanValueDriver<colorX>',{State:{id:'face'+i}})])
    ])))
  ]);
  const buttons=pcs.map(i=>slot('uix-button--pe-pl'+i,[],[
    part('UIX.Button',{SendSlotEvents:{value:true},ColorDrivers:{elements:[{members:{ColorDrive:{targetId:'tint'+i}}}]}}),
    part('UIX.Image',{Tint:{id:'tint'+i}}),
    part('UIX.Checkbox',{TargetState:{targetId:'pc'+i},CheckVisual:{targetId:'face'+i}})
  ]));
  const root=slot('Packer',[slot('Astra',[system,...buttons])]);
  assert.equal(verifyControls(root).checkboxes,2);
  const check=buttons[0].components[2].members;
  check.TargetState.targetId='pc2';
  assert.throws(()=>verifyControls(root),/pl1 TargetState/);
  check.TargetState.targetId='pc1';
  check.CheckVisual.targetId='face2';
  assert.throws(()=>verifyControls(root),/pl1 CheckVisual/);
});
