const test = require('node:test');
const assert = require('node:assert/strict');
const {field,verifyReferences,verifyCanvases,verifyControls} = require('./world.cjs');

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
  const root={children:[s]};
  assert.deepEqual(verifyControls(root),{buttons:1,checkboxes:1});
  drive.targetId='other-tint';
  assert.throws(()=>verifyControls(root),/Wrong background/);
  drive.targetId='tint';
  visual.targetId='other-state';
  assert.throws(()=>verifyControls(root),/CheckVisual/);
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
