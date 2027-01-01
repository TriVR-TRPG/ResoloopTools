// Generate owned UI/data declarations and matching Flux bindings.
const fs = require('node:fs');
const path = require('node:path');
const targetConfig = require('./target.cjs');
const controls = require('./controls.cjs');
const project = path.resolve(__dirname, '../..');
const F = '[FrooxEngine]FrooxEngine.';
const comp = (key,type,fields={})=>({key,type:F+type,fields});
const node = (key,name,components=[],children=[],extra={})=>({slot:{key,name,...extra},components,children});
const ref = key=>`$component:${key}`;
const text = (key,content,size=23)=>node(key,key,[comp(key+'-rect','UIX.RectTransform'),comp(key+'-text','UIX.Text',{Content:content,Size:size,HorizontalAlign:'Center',VerticalAlign:'Middle',Color:[0.94,0.97,1,1],InteractionTarget:false})]);
const iconNames=['horizontal','vertical','grid','move'];
const iconAssets=Object.fromEntries(iconNames.map(id=>['pe-icon-'+id,targetConfig.mask('packer-'+id)]));
function icon(key,id,rectFields={}){return node(key,'Icon',[comp(key+'-rect','UIX.RectTransform',rectFields),comp(key+'-image','UIX.Image',{Sprite:ref('pe-icon-'+id+'-sprite'),Material:null,Tint:[0.94,0.97,1,1],PreserveAspect:true,InteractionTarget:false})]);}
function button([id,label,tag]) {
 const k='pe-'+id;
 const face=comp(k+'-face','UIX.Image',{Tint:[0.16,0.2,0.25,1],Material:ref('pe-face-material'),InteractionTarget:true});
 return {$recipe:'button',$with:{key:k,rect:{}},components:[face,comp(k+'-action','ButtonDynamicImpulseTrigger',{Target:'$slot:pe-logic',PressedTag:'Packer/'+tag,ExcludeDisabled:true})],children:[text(k+'-label',label,23)]};
}
function sortVariables(directory){
 const groups=['Config','Static','State'];
 const group=name=>groups.indexOf(name.split('.')[0]);
 directory.children.sort(({slot:a},{slot:b})=>group(a.name)-group(b.name)||
  (a.name<b.name?-1:a.name>b.name?1:0));
}
function list(key,name,refs){
 const type=refs?'ReferenceList<'+F+'Slot>':'ValueList<float3>';
 const collection=refs?F+'SyncRefList<'+F+'Slot>':F+'SyncFieldList<float3>';
 return node(key+'-slot',name,[comp(key,type),comp(key+'-source','DynamicReferenceVariable<'+collection+'>',{
  VariableName:'TRPGItemPacker/'+name,Reference:'$member:'+key+(refs?'.References':'.Values')
 })]);
}
const assets=node('pe-assets','Assets',[],[
 node('pe-radial-text-provider','Radial label text',[comp('pe-radial-text-material','UI_TextUnlitMaterial',{TintColor:[1,1,1,1],OutlineColor:[0.025,0.035,0.03,1],OutlineThickness:0.18})]),
 node('pe-icons','Icons',[],iconNames.map(id=>node('pe-icon-'+id,id,[comp('pe-icon-'+id+'-texture','StaticTexture2D',{URL:'$asset:pe-icon-'+id}),comp('pe-icon-'+id+'-sprite','SpriteProvider',{Texture:ref('pe-icon-'+id+'-texture'),FixedSize:8})]))),
 node('pe-arc-provider','Radial arcs',[comp('pe-arc-material','UI_CircleSegment',{ZWrite:'On',ZTest:'LessOrEqual',OffsetFactor:1,OffsetUnits:100,Sidedness:'Double'})]),
 node('pe-face-provider','Button faces',[comp('pe-face-material','UI_UnlitMaterial',{ZWrite:'Off',ZTest:'LessOrEqual'})]),
 node('pe-divider-provider','Dividers',[comp('pe-divider-material','UI_UnlitMaterial',{Tint:[1,1,1,0.22],ZWrite:'Off',ZTest:'LessOrEqual'})]),
 node('pe-front-material','Toolbar front',[comp('pe-front','UI_UnlitMaterial',{ZWrite:'On',ZTest:'LessOrEqual',OffsetFactor:1,OffsetUnits:100,Sidedness:'Front'})]),
 node('pe-rear-material','Toolbar back',[comp('pe-rear','UI_UnlitMaterial',{ZWrite:'On',ZTest:'LessOrEqual',OffsetFactor:1,OffsetUnits:100,Sidedness:'Back'})]),
 node('pe-line-material','Selection outline',[comp('pe-line','UnlitMaterial',{TintColor:[0.25,0.85,1,1],Sidedness:'Double'})])]);
const toolbar=node('pe-toolbar','操作パネル',[comp('pe-canvas','UIX.Canvas',{Size:[320,856]})],[],
 {position:[-0.125,0.3054,-0.03]});
// Match the inspected fixed ContextMenu visuals: ArcLayout + OutlinedArc.
// No live summoner/owner ContextMenu controller, and no reference-source actions.
const radialOptions=[['horizontal','横整列','Horizontal',[0.25,0.8,1,1]],['grid','Grid','Grid',[0.75,0.45,1,1]],['vertical','縦整列','Vertical',[0.25,0.95,0.65,1]]];
function radialButton([id,label,tag,color]){
 const k='pe-radial-'+id;
 const outerLabel=text(k+'-label','<b>'+label+'</b>',48);
 outerLabel.components[1].fields.ParseRichText=true;
 outerLabel.components[1].fields.Color=[1,1,1,1];
 outerLabel.components[1].fields.Materials=[ref('pe-radial-text-material')];
 // ArcSegmentLayout owns the label alignment and placement around the ring.
 delete outerLabel.components[1].fields.HorizontalAlign;
 delete outerLabel.components[1].fields.VerticalAlign;
 return {$recipe:'button',$with:{key:k,rect:{}},components:[
 comp(k+'-arc','UIX.OutlinedArc',{Arc:1,OuterRadiusRatio:1,InnerRadiusRatio:0.45,RoundedCornerRadius:12,FillColor:[0.06,0.09,0.13,1],OutlineColor:color,OutlineThickness:4,Material:ref('pe-arc-material')}),
 comp(k+'-layout','UIX.ArcSegmentLayout',{Nested:ref(k+'-icon-rect'),NestedSizeRatio:0.65,Label:ref(k+'-label-text'),LabelSize:[400,120],LabelDistance:1.1}),
 comp(k+'-action','ButtonDynamicImpulseTrigger',{Target:'$slot:pe-logic',PressedTag:'Packer/'+tag,ExcludeDisabled:true})
 ],children:[icon(k+'-icon',id),outerLabel]};
}
const radial=node('pe-radial','Selection radial menu',[
 {key:'pe-slider',type:F+'Slider',fields:{DontDrive:true,Rotatable:false,Scalable:false,Range:[10000,10000,0],AllowSteal:false,DropOnDisable:true,AllowOnlyPhysicalGrab:false,EditModeOnly:false,GrabPriority:10},initialFields:{Enabled:false,Origin:[0,0,-0.04]}}
],[node('pe-radial-canvas','Radial menu visuals',[comp('pe-radial-canvas-component','UIX.Canvas',{Size:[512,512],AcceptRemoteTouch:true,AcceptPhysicalTouch:true,BlockAllInteractions:false})],[
 node('pe-radial-ring','ArcLayout',[comp('pe-radial-ring-rect','UIX.RectTransform'),comp('pe-radial-layout','UIX.ArcLayout',{Arc:360,Offset:0,Separation:6,CenterAtSeparation:true,ProportionalSize:true,ItemDirection:'Clockwise'}),comp('pe-radial-grab-block','GrabBlock')],radialOptions.map(radialButton)),
 node('pe-radial-center','Move handle',[comp('pe-radial-center-rect','UIX.RectTransform',{AnchorMin:[0.31,0.31],AnchorMax:[0.69,0.69]}),comp('pe-radial-center-arc','UIX.OutlinedArc',{Arc:360,OuterRadiusRatio:1,InnerRadiusRatio:-0.1,FillColor:[0.09,0.2,0.27,1],OutlineColor:[0.5,0.9,1,1],OutlineThickness:4,Material:ref('pe-arc-material')})],[icon('pe-radial-center-icon','move',{AnchorMin:[0.2,0.2],AnchorMax:[0.8,0.8]})])
 ],{scale:[0.0004,0.0004,0.0004]})]);
const frame=node('pe-frame','Selection rectangle',[],[
 ['top',[0,0.5,0],[1,0.004]],['bottom',[0,-0.5,0],[1,0.004]],['left',[-0.5,0,0],[0.004,1]],['right',[0.5,0,0],[0.004,1]]
].map(([k,p,size])=>node('pe-frame-'+k,k,[comp('pe-frame-'+k+'-mesh','QuadMesh',{Size:size,DualSided:true}),comp('pe-frame-'+k+'-render','MeshRenderer',{Mesh:ref('pe-frame-'+k+'-mesh'),Materials:[ref('pe-line')]})],[],{position:p})));
// The full record binds this input to the existing receiver mesh. The
// standalone test fixture provides its own receiver in the same position.
const touch=comp('pe-touch','TouchButton',{AcceptPhysicalTouch:true,AcceptRemoteTouch:true,AcceptOutOfSightTouch:false,EditModeOnly:false});
touch.initialFields={Enabled:false};
// Panel, Nodes and UI share the item origin in both the fixture and the full item.
const workspace=node('pe-work','UI',[],[toolbar,frame,radial]);
const dv=node('pe-dv','DV',[],[
 list('pe-selected','State.Selection',true),
 list('pe-selected-min-offsets','State.Selection.MinOffsets',false),
 list('pe-selected-max-offsets','State.Selection.MaxOffsets',false),
 list('pe-undo-items','State.MoveSnapshot.Items',true),
 list('pe-undo-positions','State.MoveSnapshot.Positions',false)
]);
const drivers=node('pe-layout-drivers','Driver.Layout');
const placement=node('pe-placement-settings','Placement',[
 comp('pe-placement-source','ReferenceField<'+F+'GrabbableReceiverSurface>')
]);
const system=node('pe-logic','System',[],[placement,drivers,node('pe-input','Receiver input',[touch])]);
const root=node('pe-root',targetConfig.itemName,[comp('pe-object-root','ObjectRoot'),
 comp('pe-space','DynamicVariableSpace',{SpaceName:'TRPGItemPacker',OnlyDirectBinding:true})],[workspace,dv,system,assets]);
// Each temporary proxy has its own scope and follows its OverrideParent.
const follow=node('pe-follow-template','Follow template',[
 comp('pe-follow-space','DynamicVariableSpace',{SpaceName:'PackerFollow',OnlyDirectBinding:true}),
 comp('pe-follow-empty','DestroyWithoutChildren'),
 comp('pe-virtual-parent','VirtualParent',{
  _targetPos:'$slot-member:pe-follow-template.Position',_targetRot:'$slot-member:pe-follow-template.Rotation',
  _targetScl:'$slot-member:pe-follow-template.Scale',LocalPosition:[0,0,0],LocalRotation:[0,0,0,1],LocalScale:[1,1,1]})
],[node('pe-follow-dv','DV',[comp('pe-follow-stop','DestroyProxy',{DestroyTarget:ref('pe-virtual-parent')})],[
 node('pe-follow-anchor','State.Anchor',[comp('pe-follow-binding','DynamicReference<'+F+'Slot>',{
  VariableName:'PackerFollow/State.Anchor',TargetReference:'$member:pe-virtual-parent.OverrideParent'})]),
 node('pe-follow-owner','Static.Owner',[comp('pe-follow-owner-ref','DynamicReferenceVariable<'+F+'Slot>',{
  VariableName:'PackerFollow/Static.Owner',Reference:'$slot:pe-logic'})]),
 node('pe-follow-cleanup-slot','Static.Cleanup',[comp('pe-follow-cleanup-ref','DynamicReferenceVariable<'+F+'Slot>',{
  VariableName:'PackerFollow/Static.Cleanup',Reference:'$slot:pe-follow-dv'})])
])]);
// The packed record disables this parent. The standalone probe does so on start.
system.children.push(node('pe-templates','Templates',[],[follow]));
system.components.push(comp('pe-body-grab','ReferenceField<'+F+'Grabbable>'));
system.components.push(comp('pe-follow-cleanup','DestroyProxy'));
function preserveDriven(n){
 for(const c of n.components||[]){const property=['pe-edit-open-label-text','pe-placement-label-text'].includes(c.key)?'Content':null;if(property){c.initialFields={...(c.initialFields||{}),[property]:c.fields[property]};delete c.fields[property];}}
 for(const child of n.children||[])preserveDriven(child);
}
require('./ui.cjs')({workspace,toolbar,node,comp,text,button,ref,F,assets});
require('./refine-ui.cjs')({workspace,toolbar,node,comp,button,ref,F,assets,iconAssets});
dv.children.push(
 setting('pe-style-dark-ink','Config.PanelColor.DarkInk','colorX',controls.ink.DarkInk),
 setting('pe-style-light-ink','Config.PanelColor.LightInk','colorX',controls.ink.LightInk),
 setting('pe-theme-TextMain','State.PanelColor.TextMain','colorX',controls.ink.DarkInk)
);
controls.configure({root,assets,node,comp,ref,logo:targetConfig.logo});
require('./subpanel-responsive.cjs').configure({ui:workspace,assets,node,comp});
const slotOutputs={
 Visible:['bool','pe-toolbar.IsActive'],
 NoGMAlert:['bool','pe-no-gm.IsActive'],
 FrameVisible:['bool','pe-frame.IsActive'],FramePosition:['float3','pe-frame.Position'],
 FrameScale:['float3','pe-frame.Scale'],MenuVisible:['bool','pe-radial.IsActive']
};
workspace.children.push(node('pe-no-gm','NoGMAlert'));
drivers.children.push(node('pe-slot-outputs','Slot outputs',[],Object.entries(slotOutputs).map(([key,[type,target]])=>
 node('pe-out-'+key+'-slot',key,controls.slotOutput(comp,'pe-out-'+key,type,target)))));
// Own the exact current font chain inside the saved item's asset boundary.
const fonts=require('./fonts.json').fonts;
assets.children.push(node('pe-fonts','Fonts',[],[
 ...fonts.map(f=>node('pe-font-'+f.key+'-provider',f.key,[comp('pe-font-'+f.key,'StaticFont',f.fields)])),
 node('pe-font-chain-provider','UI font chain',[comp('pe-font-chain','FontChain',{MainFont:ref('pe-font-main'),FallbackFonts:fonts.slice(1).map(f=>ref('pe-font-'+f.key))})])
]));
(function bindFonts(n){for(const c of n.components||[])if(c.type===F+'UIX.Text')c.fields.Font=ref('pe-font-chain');for(const child of n.children||[])bindFonts(child);})(root);
preserveDriven(root);
sortVariables(dv);
sortVariables(follow.children.find(n=>n.slot.key==='pe-follow-dv'));
const live={schemaVersion:'1',ownership:{key:'packer-editor-v1'},assets:iconAssets,...root};
live.slot.parent='Root';
fs.writeFileSync(path.join(__dirname,'live.json'),JSON.stringify(live,null,2));
const fixture={schemaVersion:'1',ownership:{key:'packer-editor-fixture-v1'},assets:iconAssets,...node('pe-test','ResoLoop_Test_PackerLayout',[comp('pe-test-object','ObjectRoot')],[
 node('pe-test-panel','Panel',[],[node('pe-test-items','Nodes',[],Array.from({length:19},(_,i)=>node('pe-test-item-'+i,'Item '+i,[comp('pe-test-object-'+i,'ObjectRoot')],[node('pe-test-visual-'+i,'Visual',[comp('pe-test-mesh-'+i,'QuadMesh',{Size:[0.07+i%3*0.01,0.05+i%2*0.01],DualSided:true}),comp('pe-test-render-'+i,'MeshRenderer',{Mesh:ref('pe-test-mesh-'+i),Materials:[ref('pe-line')]})],[],{position:[i%2*0.01,0,0]})],{position:[0.1+(i%5)*0.14,0.5-Math.floor(i/5)*0.13,-0.02]}))),node('pe-test-open','OpenPanel')]),
 ...structuredClone(root.children),node('pe-test-input','Test inputs',[comp('pe-test-request','ValueField<int>',{Value:0}),comp('pe-test-tag','ValueField<string>',{Value:''}),comp('pe-test-point','ValueField<float3>',{Value:[0,0,0]})],[node('pe-test-ack-slot','Acknowledgement',[comp('pe-test-ack','ValueField<int>',{Value:0})])])
 ],{parent:'Root',position:[0,-10,0]})};
const fixtureInput=fixture.children.find(n=>n.slot.key==='pe-test-input');
for(const n of [fixtureInput,...fixtureInput.children])for(const c of n.components){c.initialFields=c.fields;delete c.fields;}
function fixtureAdapters(n){
 for(const c of n.components||[]){
  if(c.key==='pe-grab-action')c.fields.TargetState='$member:pe-test-grab.Enabled';
  if(c.key==='pe-receivable-action')c.fields.TargetState='$member:pe-test-grab.Receivable';
  if(c.key==='pe-camera-action')c.fields.TargetState='$member:pe-test-camera.Enabled';
  if(c.key==='pe-snap-action')c.fields.TargetState='$member:pe-test-receiver.Enabled';
  if(c.key==='pe-placement-action')c.fields.TargetState='$member:pe-placement-enabled.Value';
  const pl=/^pe-pl([1-8])-action$/.exec(c.key);
  if(pl)c.fields.TargetState='$member:pe-pl'+pl[1]+'-state.Value';
  if(c.key==='pe-placement-source')c.fields.Reference=ref('pe-test-receiver');
  if(c.type===F+'UIX.Checkbox'&&!c.fields.TargetState)throw Error('Unbound fixture checkbox '+c.key);
 }
 for(const child of n.children||[])fixtureAdapters(child);
}
fixtureAdapters(fixture);
const fixtureSystem=fixture.children.find(n=>n.slot.key==='pe-logic');
fixture.components.push(comp('pe-test-grab','Grabbable',{ReparentOnRelease:true,Scalable:true}));
fixture.components.push({...comp('pe-test-camera','RenderTransformOverride',{
 Context:'RenderToAsset',PositionOverride:[0,-1000,0]
}),initialFields:{Enabled:false}});
fixture.components.push(comp('pe-test-space','DynamicVariableSpace',{SpaceName:'TRPGItemPacker',OnlyDirectBinding:true}));
function setting(key,name,type,value){
 return node(key+'-slot',name,[{key,type:F+'DynamicValueVariable<'+type+'>',
  fields:{VariableName:'TRPGItemPacker/'+name},initialFields:{Value:value}}]);
}
const fixtureDV=fixture.children.find(n=>n.slot.key==='pe-dv');
fixtureDV.children.push(
 node('pe-test-nodes-slot','Static.NodesSlot',[comp('pe-test-nodes','DynamicReferenceVariable<'+F+'Slot>',{
  VariableName:'TRPGItemPacker/Static.NodesSlot',Reference:'$slot:pe-test-items'})]),
 setting('pe-test-gm','State.CanViewOnlyGM','bool',false),
 setting('pe-placement-enabled','State.ResetPlacement','bool',false),
 setting('pe-test-main-color','Config.PanelColor.Main','colorX',[0.4,0.43,0.4,1]),
 setting('pe-any-pc','State.HasSelectedPL','bool',false)
);
sortVariables(fixtureDV);
const audienceFields=Array.from({length:8},(_,i)=>node('pe-pc-'+(i+1),'State.Show.PL.'+(i+1),[
 {key:'pe-pl'+(i+1)+'-state',type:F+'ValueField<bool>',initialFields:{Value:false}}
]));
fixtureSystem.children.push(node('pe-test-audience','PL settings',[
 comp('pe-test-any-pc','MultiBoolConditionDriver',{Mode:'Any',Target:'$member:pe-any-pc.Value',
  Conditions:audienceFields.map((_,i)=>({Field:'$member:pe-pl'+(i+1)+'-state.Value',Invert:false}))})
],audienceFields)
);
fixtureSystem.components.find(c=>c.key==='pe-body-grab').fields.Reference=ref('pe-test-grab');
fixtureSystem.children=fixtureSystem.children.filter(n=>n.slot.key!=='pe-input');
fixture.children[0].children[1].children.push(node('pe-test-surface','Surface',[],[
 node('pe-test-quad','Quad',[
  comp('pe-test-receiver','GrabbableReceiverSurface',{ParentPlaced:true,OverrideParent:'$slot:pe-test-items'}),
  comp('pe-test-mesh','QuadMesh',{Size:[0.87,0.60]}),
  comp('pe-test-collider','MeshCollider',{Mesh:ref('pe-test-mesh')}),touch
 ],[],{position:[0.435,0.30,0]})
]));
fixtureInput.children.push(node('pe-test-resize-probe','Panel resize probe',[
 {key:'pe-test-resize-count',type:F+'ValueField<int>',initialFields:{Value:0}},
 {key:'pe-test-resize-size',type:F+'ValueField<float3>',initialFields:{Value:[0.87,1,0.0001]}}
]));
fs.writeFileSync(path.join(__dirname,'fixture.json'),JSON.stringify(fixture,null,2));
const src=target=>({mode:'source',target});const drive=target=>({mode:'drive',target});
const bindings={Root:src('$slot:pe-logic'),EditText:drive('$member:pe-edit-open-label-text.Content')};
Object.assign(bindings,{MenuRoot:src('$slot:pe-radial'),HandleEnabled:drive('$member:pe-slider.Enabled'),SliderOrigin:drive('$member:pe-slider.Origin')});
for(const k of Object.keys(slotOutputs))bindings[k]=drive('$member:pe-out-'+k+'.Value');
bindings.Active=drive('$member:pe-edit-open-visual-state.Value');
for(const mode of ['live','fixture']){
 const manifest={schemaVersion:'1',projectDirectory:'.',worldState:`../../.resoloop/state/packer-editor-${mode}-${targetConfig.suffix}.json`,deployState:`../../.resoloop/flux-state/packer-editor-${mode}-${targetConfig.suffix}.json`,parent:'$slot:pe-logic',modules:[
 {name:'core',source:'PackerEditor.pg',module:'PackerEditor',bindings},
 {name:'pointer',source:'PackerPointer.pg',module:'PackerPointer',dependsOn:['core'],bindings:{Root:src('$slot:pe-logic'),Surface:src('$component:pe-touch')}},
 {name:'handle',source:'PackerHandle.pg',module:'PackerHandle',dependsOn:['core'],bindings:{Root:src('$slot:pe-logic'),Handle:src('$slot:pe-radial'),Slider:src('$component:pe-slider'),Allowed:src('$member:pe-slider.Enabled')}},
 {name:'initialize',source:'PackerInitialize.pg',module:'PackerInitialize',dependsOn:['core'],bindings:{Root:src('$slot:pe-logic')}},
 {name:'placement',source:'PackerPlacementScale.pg',module:'PackerPlacementScale',bindings:{Root:src('$slot:pe-logic'),Surface:src('$member:pe-placement-source.Reference'),Label:drive('$member:pe-placement-label-text.Content')}}]};
 require('./ui.cjs').bindings(manifest,src,drive);
 require('./refine-ui.cjs').bindings(manifest,src,drive);
 if(mode==='live')manifest.modules.push({name:'panel-refresh',source:'PackerPanelRefresh.pg',module:'PackerPanelRefresh',bindings:{}});
 if(mode==='fixture'){
  // Keep the probe's one-step rollback out of the native Undo history and the shipped graph.
  const flux=path.join(project,'flux/packer-editor');
  const core=manifest.modules.find(m=>m.name==='core');
  const editor=fs.readFileSync(path.join(flux,core.source),'utf8');
  const undo=fs.readFileSync(path.join(flux,'PackerUndoFixture.pginc'),'utf8');
  const sections=editor.split(/    \/\/ BEGIN native undo[\s\S]*?    \/\/ END native undo/);
  if(sections.length!==2)throw Error('Expected one native undo block in '+core.source);
  // ResoLoop builds the source file, then Flux-SDK resolves the module from the project root.
  const fixtureName='PackerEditorFixture';
  core.module='build/'+fixtureName;
  core.source=core.module+'.pg';
  fs.mkdirSync(path.join(flux,'build'),{recursive:true});
  fs.writeFileSync(path.join(flux,core.source),sections.join(undo).replace('module PackerEditor','module '+fixtureName));
  manifest.modules.push({name:'probe',source:'PackerProbe.pg',module:'PackerProbe',dependsOn:['core'],bindings:{Root:src('$slot:pe-logic'),Request:src('$member:pe-test-request.Value'),Tag:src('$member:pe-test-tag.Value'),Point:src('$member:pe-test-point.Value'),Ack:drive('$member:pe-test-ack.Value')}});
  manifest.modules.push({name:'resize-probe',source:'PackerPanelRefreshFixture.pg',module:'PackerPanelRefreshFixture',bindings:{Root:src('$slot:pe-test'),Size:drive('$member:pe-test-resize-size.Value'),Calls:drive('$member:pe-test-resize-count.Value')}});
 }
 fs.writeFileSync(path.join(project,'flux/packer-editor',mode+'.json'),JSON.stringify(manifest,null,2));
}
