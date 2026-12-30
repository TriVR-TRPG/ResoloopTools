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
const rect = fields=>comp(fields.key,'UIX.RectTransform',fields.rect||{});
const text = (key,content,size=23)=>node(key,key,[comp(key+'-rect','UIX.RectTransform'),comp(key+'-text','UIX.Text',{Content:content,Size:size,HorizontalAlign:'Center',VerticalAlign:'Middle',Color:[0.94,0.97,1,1],InteractionTarget:false})]);
const image = (key,tint,material,interaction=false)=>comp(key,'UIX.Image',{Tint:tint,Material:ref(material),InteractionTarget:interaction});
const iconNames=['horizontal','vertical','grid','move'];
const iconAssets=Object.fromEntries(iconNames.map(id=>['pe-icon-'+id,targetConfig.mask(id)]));
function icon(key,id,rectFields={}){return node(key,'Icon',[comp(key+'-rect','UIX.RectTransform',rectFields),comp(key+'-image','UIX.Image',{Sprite:ref('pe-icon-'+id+'-sprite'),Material:null,Tint:[0.94,0.97,1,1],PreserveAspect:true,InteractionTarget:false})]);}
const buttons=[['edit','配置編集','Edit',8,42,200,42],['all','全選択','All',220,42,160,42]];
function button([id,label,tag,x,y,w,h]) {
 const k='pe-'+id;
 const face=comp(k+'-face','UIX.Image',{Tint:id==='edit'?[0.12,0.35,0.43,1]:[0.16,0.2,0.25,1],Material:ref('pe-face-material'),InteractionTarget:true});
 return {$recipe:'button',$with:{key:k,rect:{AnchorMin:[0,0],AnchorMax:[0,0],OffsetMin:[x,y],OffsetMax:[x+w,y+h]}},components:[face,comp(k+'-action','ButtonDynamicImpulseTrigger',{Target:'$slot:pe-root',PressedTag:'Packer/'+tag,ExcludeDisabled:true})],children:[text(k+'-label',label,23)]};
}
function list(k,kind){let obj=kind==='ref',type=obj?'ReferenceList<'+F+'Slot>':'ValueList<float3>',member=obj?'References':'Values',collection=obj?F+'SyncRefList<'+F+'Slot>':F+'SyncFieldList<float3>';
 return node(k+'-slot',k,[comp(k,type),comp(k+'-source','ReferenceField<'+collection+'>',{Reference:`$member:${k}.${member}`})]);
}
const placementButton=button(['placement','配置時等倍 OFF','',394,42,216,42]);
placementButton.components[1]=controls.checkbox(comp,'pe-placement','$member:pe-placement-enabled.Value');
placementButton.children[0].components[1].fields.Size=21;
const assets=node('pe-assets','Assets',[],[
 node('pe-radial-text-provider','Radial label text',[comp('pe-radial-text-material','UI_TextUnlitMaterial',{TintColor:[1,1,1,1],OutlineColor:[0.025,0.035,0.03,1],OutlineThickness:0.18})]),
 node('pe-icons','Icons',[],iconNames.map(id=>node('pe-icon-'+id,id,[comp('pe-icon-'+id+'-texture','StaticTexture2D',{URL:'$asset:pe-icon-'+id}),comp('pe-icon-'+id+'-sprite','SpriteProvider',{Texture:ref('pe-icon-'+id+'-texture'),FixedSize:8})]))),
 node('pe-arc-provider','Radial arcs',[comp('pe-arc-material','UI_CircleSegment',{ZWrite:'On',ZTest:'LessOrEqual',OffsetFactor:1,OffsetUnits:100,Sidedness:'Double'})]),
 node('pe-face-provider','Button faces',[comp('pe-face-material','UI_UnlitMaterial',{ZWrite:'Off',ZTest:'LessOrEqual'})]),
 node('pe-front-material','Toolbar front',[comp('pe-front','UI_UnlitMaterial',{ZWrite:'On',ZTest:'LessOrEqual',OffsetFactor:1,OffsetUnits:100,Sidedness:'Front'})]),
 node('pe-rear-material','Toolbar back',[comp('pe-rear','UI_UnlitMaterial',{ZWrite:'On',ZTest:'LessOrEqual',OffsetFactor:1,OffsetUnits:100,Sidedness:'Back'})]),
 node('pe-line-material','Selection outline',[comp('pe-line','UnlitMaterial',{TintColor:[0.25,0.85,1,1],Sidedness:'Double'})])]);
const toolbar=node('pe-toolbar','Layout controls',[comp('pe-canvas','UIX.Canvas',{Size:[870,90]})],[
 node('pe-backdrop','Backdrop',[comp('pe-backdrop-rect','UIX.RectTransform'),image('pe-backdrop-image',[0.04,0.055,0.075,1],'pe-front')],[node('pe-back','Rear cover',[comp('pe-back-rect','UIX.RectTransform'),image('pe-back-image',[0.04,0.055,0.075,1],'pe-rear')])]),
 ...buttons.map(button),
 placementButton,
 node('pe-count','Selection count',[comp('pe-count-rect','UIX.RectTransform',{AnchorMin:[0,0],AnchorMax:[0,0],OffsetMin:[620,42],OffsetMax:[860,84]})],[text('pe-count-label','0 個選択')]),
 node('pe-status','Instructions',[comp('pe-status-rect','UIX.RectTransform',{AnchorMin:[0,0],AnchorMax:[0,0],OffsetMin:[8,3],OffsetMax:[862,38]})],[text('pe-status-label','配置編集で範囲を選択',21)])
],{position:[0.435,-0.115,-0.025],scale:[0.001,0.001,0.001]});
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
 comp(k+'-action','ButtonDynamicImpulseTrigger',{Target:'$slot:pe-root',PressedTag:'Packer/'+tag,ExcludeDisabled:true})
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
const workspace=node('pe-work','Panel coordinates',[],[toolbar,frame,radial]);
const slotOutputs={Visible:['bool','pe-work.IsActive',true],Active:['bool','pe-touch.Enabled',false],WorkPosition:['float3','pe-work.Position',[0,0,0]],WorkRotation:['floatQ','pe-work.Rotation',[0,0,0,1]],WorkScale:['float3','pe-work.Scale',[1,1,1]],FrameVisible:['bool','pe-frame.IsActive',false],FramePosition:['float3','pe-frame.Position',[0,0,0]],FrameScale:['float3','pe-frame.Scale',[1,1,1]]};
slotOutputs.MenuVisible=['bool','pe-radial.IsActive',false];
const drivers=Object.entries(slotOutputs).map(([k,[type,target,initial]])=>node('pe-out-'+k+'-slot',k,[{key:'pe-out-'+k,type:F+'ValueField<'+type+'>',initialFields:{Value:initial}},comp('pe-copy-'+k,'ValueCopy<'+type+'>',{Source:'$member:pe-out-'+k+'.Value',Target:(k==='Active'?'$member:':'$slot-member:')+target,WriteBack:false})]));
// Keep the existing state-bearing components and provider identities intact.
// Same-type value providers retain distinct Slots for stable reconnection identity.
const selected=list('pe-selected','ref');selected.slot.name='Selection';
const minOffsets=list('pe-selected-min-offsets','val');minOffsets.slot.name='Bounds min offsets';
const maxOffsets=list('pe-selected-max-offsets','val');maxOffsets.slot.name='Bounds max offsets';
selected.children.push(minOffsets,maxOffsets);
const moveItems=list('pe-undo-items','ref');moveItems.slot.name='Items';
const movePositions=list('pe-undo-positions','val');movePositions.slot.name='Positions';
workspace.slot.name='UI'; // This existing transform is the Nodes coordinate adapter.
const state=node('pe-state','State',[],[selected,node('pe-move-snapshot','MoveSnapshot',[],[moveItems,movePositions])]);
const placement=node('pe-placement-settings','Placement',[
 {key:'pe-placement-enabled',type:F+'ValueField<bool>',initialFields:{Value:false}},
 comp('pe-placement-source','ReferenceField<'+F+'GrabbableReceiverSurface>')
]);
const astra=node('pe-root','Astra',[comp('pe-object-root','ObjectRoot')],[workspace,state,node('pe-logic','System',[{key:'pe-native-undo',type:F+'ValueField<bool>',initialFields:{Value:true}}],[node('pe-drivers','Driver.UI',[],drivers),placement,node('pe-input','Receiver input',[touch])]),assets]);
// Each temporary proxy has its own scope and follows its OverrideParent.
const follow=node('pe-follow-template','Follow template',[
 comp('pe-follow-space','DynamicVariableSpace',{SpaceName:'PackerFollow',OnlyDirectBinding:true}),
 comp('pe-follow-empty','DestroyWithoutChildren'),
 comp('pe-virtual-parent','VirtualParent',{
  _targetPos:'$slot-member:pe-follow-template.Position',_targetRot:'$slot-member:pe-follow-template.Rotation',
  _targetScl:'$slot-member:pe-follow-template.Scale',LocalPosition:[0,0,0],LocalRotation:[0,0,0,1],LocalScale:[1,1,1]})
],[node('pe-follow-dv','DV',[comp('pe-follow-stop','DestroyProxy',{DestroyTarget:ref('pe-virtual-parent')})],[
 node('pe-follow-anchor','Anchor',[comp('pe-follow-binding','DynamicReference<'+F+'Slot>',{
  VariableName:'PackerFollow/Anchor',TargetReference:'$member:pe-virtual-parent.OverrideParent'})]),
 node('pe-follow-owner','Owner',[comp('pe-follow-owner-ref','DynamicReferenceVariable<'+F+'Slot>',{
  VariableName:'PackerFollow/Owner',Reference:'$slot:pe-root'})]),
 node('pe-follow-cleanup-slot','Cleanup',[comp('pe-follow-cleanup-ref','DynamicReferenceVariable<'+F+'Slot>',{
  VariableName:'PackerFollow/Cleanup',Reference:'$slot:pe-follow-dv'})])
])]);
const system=astra.children.find(n=>n.slot.key==='pe-logic');
system.children.push(follow);
system.components.push(comp('pe-body-grab','ReferenceField<'+F+'Grabbable>'));
astra.components.push(comp('pe-follow-cleanup','DestroyProxy'));
function preserveDriven(n){
 for(const c of n.components||[]){const property=['pe-edit-open-label-text','pe-count-label-text','pe-status-label-text','pe-placement-label-text'].includes(c.key)?'Content':null;if(property){c.initialFields={...(c.initialFields||{}),[property]:c.fields[property]};delete c.fields[property];}}
 for(const child of n.children||[])preserveDriven(child);
}
require('./ui.cjs')({astra,toolbar,node,comp,text,button,ref,F,assets});
require('./refine-ui.cjs')({astra,toolbar,node,comp,text,button,ref,F,assets,iconAssets});
require('./subpanel-responsive.cjs').configure(astra);
controls.configure({astra,assets,node,comp,ref,logo:targetConfig.logo});
// Own the exact current font chain inside the saved item's asset boundary.
const fonts=require('./fonts.json').fonts;
assets.children.push(node('pe-fonts','Fonts',[],[
 ...fonts.map(f=>node('pe-font-'+f.key+'-provider',f.key,[comp('pe-font-'+f.key,'StaticFont',f.fields)])),
 node('pe-font-chain-provider','UI font chain',[comp('pe-font-chain','FontChain',{MainFont:ref('pe-font-main'),FallbackFonts:fonts.slice(1).map(f=>ref('pe-font-'+f.key))})])
]));
(function bindFonts(n){for(const c of n.components||[])if(c.type===F+'UIX.Text')c.fields.Font=ref('pe-font-chain');for(const child of n.children||[])bindFonts(child);})(astra);
preserveDriven(astra);
const live={schemaVersion:'1',ownership:{key:'packer-editor-astra-v1'},assets:iconAssets,...astra};
live.slot.parent='Root/'+targetConfig.itemName;
fs.writeFileSync(path.join(__dirname,'live.json'),JSON.stringify(live,null,2));
const fixture={schemaVersion:'1',ownership:{key:'packer-editor-fixture-v1'},assets:iconAssets,...node('pe-test','ResoLoop_Test_PackerLayout',[comp('pe-test-object','ObjectRoot')],[
 node('pe-test-panel','Panel',[],[node('pe-test-items','Nodes',[],Array.from({length:19},(_,i)=>node('pe-test-item-'+i,'Item '+i,[comp('pe-test-object-'+i,'ObjectRoot')],[node('pe-test-visual-'+i,'Visual',[comp('pe-test-mesh-'+i,'QuadMesh',{Size:[0.07+i%3*0.01,0.05+i%2*0.01],DualSided:true}),comp('pe-test-render-'+i,'MeshRenderer',{Mesh:ref('pe-test-mesh-'+i),Materials:[ref('pe-line')]})],[],{position:[i%2*0.01,0,0]})],{position:[0.1+(i%5)*0.14,0.5-Math.floor(i/5)*0.13,-0.02]}))),node('pe-test-open','OpenPanel')]),
 structuredClone(astra),node('pe-test-input','Test inputs',[comp('pe-test-request','ValueField<int>',{Value:0}),comp('pe-test-tag','ValueField<string>',{Value:''}),comp('pe-test-point','ValueField<float3>',{Value:[0,0,0]})],[node('pe-test-ack-slot','Acknowledgement',[comp('pe-test-ack','ValueField<int>',{Value:0})])])
 ],{parent:'Root',position:[0,-10,0]})};
for(const n of [fixture.children[2],...fixture.children[2].children])for(const c of n.components){c.initialFields=c.fields;delete c.fields;}
fixture.children[1].children.find(n=>n.slot.key==='pe-logic').components.find(c=>c.key==='pe-native-undo').initialFields.Value=false;
function fixtureAdapters(n){for(const c of n.components||[]){if(c.key?.endsWith('-adapter')){c.fields.Enabled=false;c.fields.Target=null;}if(c.key==='pe-ui-visible-copy')c.fields.Source='$member:pe-out-Visible.Value';}for(const child of n.children||[])fixtureAdapters(child);}
fixtureAdapters(fixture.children[1]);
const fixtureSystem=fixture.children[1].children.find(n=>n.slot.key==='pe-logic');
fixture.components.push(comp('pe-test-grab','Grabbable',{ReparentOnRelease:true,Scalable:true}));
fixtureSystem.components.find(c=>c.key==='pe-body-grab').fields.Reference=ref('pe-test-grab');
fixtureSystem.children=fixtureSystem.children.filter(n=>n.slot.key!=='pe-input');
fixture.children[0].children[1].children.push(node('pe-test-surface','Surface',[],[
 node('pe-test-quad','Quad',[
  comp('pe-test-receiver','GrabbableReceiverSurface',{ParentPlaced:true,OverrideParent:'$slot:pe-test-items'}),
  comp('pe-test-mesh','QuadMesh',{Size:[0.87,0.60]}),
  comp('pe-test-collider','MeshCollider',{Mesh:ref('pe-test-mesh')}),touch
 ],[],{position:[0.435,0.30,0]})
]));
fixture.children[2].children.push(node('pe-test-resize-probe','Panel resize probe',[
 {key:'pe-test-resize-count',type:F+'ValueField<int>',initialFields:{Value:0}},
 {key:'pe-test-resize-size',type:F+'ValueField<float3>',initialFields:{Value:[0.87,1,0.0001]}}
]));
fs.writeFileSync(path.join(__dirname,'fixture.json'),JSON.stringify(fixture,null,2));
const src=target=>({mode:'source',target});const drive=target=>({mode:'drive',target});
const bindings={Root:src('$slot:pe-root'),Selected:src('$member:pe-selected-source.Reference'),UndoItems:src('$member:pe-undo-items-source.Reference'),UndoPositions:src('$member:pe-undo-positions-source.Reference'),Status:drive('$member:pe-status-label-text.Content'),CountText:drive('$member:pe-count-label-text.Content'),EditText:drive('$member:pe-edit-open-label-text.Content'),WorkPosition:drive('$slot-member:pe-work.Position'),WorkRotation:drive('$slot-member:pe-work.Rotation'),WorkScale:drive('$slot-member:pe-work.Scale'),FrameVisible:drive('$slot-member:pe-frame.IsActive'),FramePosition:drive('$slot-member:pe-frame.Position'),FrameScale:drive('$slot-member:pe-frame.Scale')};
Object.assign(bindings,{MenuRoot:src('$slot:pe-radial'),RecordNativeUndo:src('$member:pe-native-undo.Value'),HandleEnabled:drive('$member:pe-slider.Enabled'),SliderOrigin:drive('$member:pe-slider.Origin')});
Object.assign(bindings,{SelectedMinOffsets:src('$member:pe-selected-min-offsets-source.Reference'),SelectedMaxOffsets:src('$member:pe-selected-max-offsets-source.Reference')});
for(const k of Object.keys(slotOutputs))bindings[k]=drive('$member:pe-out-'+k+'.Value');
for(const mode of ['live','fixture']){
 const manifest={schemaVersion:'1',projectDirectory:'.',worldState:`../../.resoloop/state/packer-editor-${mode}-${targetConfig.suffix}.json`,deployState:`../../.resoloop/flux-state/packer-editor-${mode}-${targetConfig.suffix}.json`,parent:'$slot:pe-logic',modules:[
 {name:'core',source:'PackerEditor.pg',module:'PackerEditor',bindings},
 {name:'pointer',source:'PackerPointer.pg',module:'PackerPointer',dependsOn:['core'],bindings:{Root:src('$slot:pe-root'),Surface:src('$component:pe-touch')}},
 {name:'handle',source:'PackerHandle.pg',module:'PackerHandle',dependsOn:['core'],bindings:{Root:src('$slot:pe-root'),Handle:src('$slot:pe-radial'),Slider:src('$component:pe-slider'),Allowed:src('$member:pe-slider.Enabled')}},
 {name:'initialize',source:'PackerInitialize.pg',module:'PackerInitialize',dependsOn:['core'],bindings:{Root:src('$slot:pe-root')}},
 {name:'placement',source:'PackerPlacementScale.pg',module:'PackerPlacementScale',bindings:{Root:src('$slot:pe-root'),Surface:src('$member:pe-placement-source.Reference'),ResetScale:src('$member:pe-placement-enabled.Value'),Label:drive('$member:pe-placement-label-text.Content')}}]};
 require('./ui.cjs').bindings(manifest,src,drive);
 require('./refine-ui.cjs').bindings(manifest,src,drive);
 manifest.modules.push({name:'panel-refresh',source:'PackerPanelRefresh.pg',module:'PackerPanelRefresh',bindings:{}});
 if(mode==='fixture'){
  manifest.modules.push({name:'probe',source:'PackerProbe.pg',module:'PackerProbe',dependsOn:['core'],bindings:{Root:src('$slot:pe-root'),Request:src('$member:pe-test-request.Value'),Tag:src('$member:pe-test-tag.Value'),Point:src('$member:pe-test-point.Value'),Ack:drive('$member:pe-test-ack.Value')}});
  manifest.modules.push({name:'resize-probe',source:'PackerPanelRefreshFixture.pg',module:'PackerPanelRefreshFixture',bindings:{Root:src('$slot:pe-test'),Size:drive('$member:pe-test-resize-size.Value'),Calls:drive('$member:pe-test-resize-count.Value')}});
 }
 fs.writeFileSync(path.join(project,'flux/packer-editor',mode+'.json'),JSON.stringify(manifest,null,2));
}
