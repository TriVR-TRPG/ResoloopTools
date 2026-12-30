// Sidebar presentation and compact editing submenu. Shared control keys stay stable.
module.exports=function({astra,toolbar,node,comp,text,button,ref,F,assets,iconAssets}){
 const names=['pipette','camera-off','hand','reset','footsteps','magnet','scale','select','users','globe','shield','check-all','close','chevron-left','round-fill','round-border'];
 for(const id of names)iconAssets['pe-ui-icon-'+id]=require('./target.cjs').mask('ui-'+id);
 assets.children.push(node('pe-ui-text-provider','Sidebar text without outline',[comp('pe-ui-text-material','UI_TextUnlitMaterial',{TintColor:[1,1,1,1],OutlineColor:[0,0,0,0],OutlineThickness:0})]));
 assets.children.push(node('pe-ui-icons','Sidebar icons',[],names.map(id=>node('pe-ui-icon-'+id,id,[comp('pe-ui-icon-'+id+'-texture','StaticTexture2D',{URL:'$asset:pe-ui-icon-'+id}),comp('pe-ui-icon-'+id+'-sprite','SpriteProvider',{Texture:ref('pe-ui-icon-'+id+'-texture'),FixedSize:id.startsWith('round-')?24:8,...(id.startsWith('round-')?{Borders:[0.25,0.25,0.25,0.25]}:{})})]))));
 const system=astra.children.find(n=>n.slot.key==='pe-logic');
 const visuals=node('pe-ui-visuals','Driver.Sidebar',[],[]);system.children.push(visuals);
 const dark=[0.045,0.045,0.045,1],light=[0.98,0.98,0.98,1],off=[0.94,0.94,0.94,1],on=[0.15,0.15,0.15,1];
 const offTargets=[],onTargets=[];
 const rect=(x,y,w,h)=>({AnchorMin:[0,0],AnchorMax:[0,0],OffsetMin:[x,y],OffsetMax:[x+w,y+h]});
 const key=n=>n.slot?.key??n.$with?.key;
 const get=(p,k)=>p.children.find(n=>key(n)===k);
 const setRect=(n,x,y,w,h)=>{if(n.$with)n.$with.rect=rect(x,y,w,h);else n.components.find(c=>c.type===F+'UIX.RectTransform').fields=rect(x,y,w,h);return n;};
 const label=(k,s,x,y,w,h,size=22)=>{const n=text(k,s,size);setRect(n,x,y,w,h);return n;};
 const addButton=(id,s,tag,x,y,w,h)=>button([id,s,tag,x,y,w,h]);
 const spriteFields={Sprite:ref('pe-ui-icon-round-fill-sprite'),PreserveAspect:false,NineSliceSizing:'FixedSize'};
 const bodyTargets=[],lineTargets=[];
 function icon(k,id,x,y,w,h){return node(k,k.endsWith('-chevron')?'Submenu arrow':'Icon',[comp(k+'-rect','UIX.RectTransform',rect(x,y,w,h)),comp(k+'-image','UIX.Image',{Sprite:ref('pe-ui-icon-'+id+'-sprite'),Material:null,PreserveAspect:true,InteractionTarget:false,Tint:dark})]);}
 function line(parent,k,y){parent.children.push(node(k,'Divider '+y,[comp(k+'-rect','UIX.RectTransform',rect(16,y,288,1)),comp(k+'-image','UIX.Image',{InteractionTarget:false,Tint:[0.1,0.15,0.12,0.2],Material:null})]));lineTargets.push('$member:'+k+'-image.Tint');}
 function surface(parent,k){parent.children.unshift(node(k,'Backdrop',[comp(k+'-rect','UIX.RectTransform'),comp(k+'-image','UIX.Image',{...spriteFields,Material:ref('pe-front'),InteractionTarget:false}),comp(k+'-color','DynamicValueVariableDriver<colorX>',{VariableName:'TRPGItemPacker/PanelColor.BG',Target:'$member:'+k+'-image.Tint',DefaultValue:[0.67,0.68,0.65,1]})],[node(k+'-rear','Rear cover',[comp(k+'-rear-rect','UIX.RectTransform'),comp(k+'-rear-image','UIX.Image',{...spriteFields,Material:ref('pe-rear'),InteractionTarget:false}),comp(k+'-rear-color','DynamicValueVariableDriver<colorX>',{VariableName:'TRPGItemPacker/PanelColor.BG',Target:'$member:'+k+'-rear-image.Tint',DefaultValue:[0.67,0.68,0.65,1]})])]));}
 // All sidebar text has its own plain material; radial labels retain their outline.
 function plain(n,inButton=false){const isButton=!!n.$recipe;
  for(const c of n.components||[])if(c.type===F+'UIX.Text'){c.fields.Materials=[ref('pe-ui-text-material')];c.fields.Color=dark;c.fields.ParseRichText=true;if(!inButton&&!isButton)bodyTargets.push('$member:'+c.key+'.Color');}
  for(const child of n.children||[])plain(child,inButton||isButton);
 }
 function styleButton(n,id,{tile=false,source=null,labelSize=22,iconId=null}={}){
  const k=key(n),w=n.$with.rect.OffsetMax[0]-n.$with.rect.OffsetMin[0],h=n.$with.rect.OffsetMax[1]-n.$with.rect.OffsetMin[1];
  const face=n.components.find(c=>c.key===k+'-face');Object.assign(face.fields,spriteFields,{Tint:off});
  const textNode=n.children.find(c=>key(c)===k+'-label');if(textNode){textNode.components[1].fields.Size=labelSize;textNode.components[1].fields.HorizontalAlign=tile?'Center':'Left';setRect(textNode,tile?8:54,tile?7:4,tile?w-16:w-66,tile?44:h-8);}
  const inkTargets=textNode?['$member:'+k+'-label-text.Color']:[];
  if(iconId){const ico=icon(k+'-glyph',iconId,tile?(w-44)/2:14,tile?57:(h-30)/2,tile?44:30,tile?44:30);n.children.push(ico);inkTargets.push('$member:'+k+'-glyph-image.Tint');}
  if(['color','public','edit-open'].includes(id)){n.children.push(icon(k+'-chevron','chevron-left',tile?8:w-24,tile?h-24:(h-16)/2,14,16));inkTargets.push('$member:'+k+'-chevron-image.Tint');if(textNode&&!tile)textNode.components[0].fields.OffsetMax[0]-=18;}
  if(id==='placement'){inkTargets.push('$member:pe-placement-help-text.Color');if(textNode)setRect(textNode,54,40,w-66,40);}
  if(source){
   offTargets.push('$member:'+k+'-visual-face.FalseValue');onTargets.push('$member:'+k+'-visual-face.TrueValue');
   visuals.children.push(node(k+'-visual',id+' visual',[
    comp(k+'-visual-state','ValueMultiDriver<bool>',{Drives:['$member:'+k+'-visual-face.State','$member:'+k+'-visual-ink-driver.State']}),
    comp(k+'-visual-source','ValueCopy<bool>',{Source:source,Target:'$member:'+k+'-visual-state.Value',WriteBack:false})
   ],[
    node(k+'-visual-face-slot','Face',[comp(k+'-visual-face','BooleanValueDriver<colorX>',{TargetField:'$member:'+k+'-face.Tint'})]),
    node(k+'-visual-ink-slot','Ink',[comp(k+'-visual-ink','ValueMultiDriver<colorX>',{Drives:inkTargets}),comp(k+'-visual-ink-driver','BooleanValueDriver<colorX>',{TargetField:'$member:'+k+'-visual-ink.Value',FalseValue:dark,TrueValue:light})])
   ]));
   delete face.fields.Tint;
   for(const child of n.children||[])for(const c of child.components||[])if(inkTargets.includes('$member:'+c.key+'.Color'))delete c.fields.Color;else if(inkTargets.includes('$member:'+c.key+'.Tint'))delete c.fields.Tint;
  }
  if(!source){offTargets.push('$member:'+k+'-face.Tint');delete face.fields.Tint;}
  // Hover is an independent translucent layer, so it does not compete with state tint.
  n.children.unshift(node(k+'-hover','Hover',[comp(k+'-hover-rect','UIX.RectTransform'),comp(k+'-hover-image','UIX.Image',{...spriteFields,Material:null,InteractionTarget:false}),comp(k+'-hover-driver','BooleanValueDriver<colorX>',{TargetField:'$member:'+k+'-hover-image.Tint',FalseValue:[1,1,1,0],TrueValue:[1,1,1,0.16]}),comp(k+'-hover-copy','ValueCopy<bool>',{Source:'$member:uix-button--'+k+'-button.IsHovering',Target:'$member:'+k+'-hover-driver.State',WriteBack:false})]));
  n.children.unshift(node(k+'-border','Border',[comp(k+'-border-rect','UIX.RectTransform'),comp(k+'-border-image','UIX.Image',{Sprite:ref('pe-ui-icon-round-border-sprite'),NineSliceSizing:'FixedSize',PreserveAspect:false,Material:null,InteractionTarget:false,Tint:[0.05,0.05,0.05,0.26]})]));
 }
 const all=get(toolbar,'pe-all'),clear=get(toolbar,'pe-clear'),count=get(toolbar,'pe-count-label'),status=get(toolbar,'pe-status-label');
 for(const n of [all,clear,count,status])n.slot={...n.slot,position:[0,0,0],rotation:[0,0,0,1],scale:[1,1,1]};
 toolbar.children=toolbar.children.filter(n=>![all,clear,count,status].includes(n));
 toolbar.components[0].fields.Size=[320,856];toolbar.slot.position=[-0.125,0.3052,-0.03];
 const placements={
  'pe-appearance-heading':[18,821,284,24],'pe-color':[16,694,140,112],'pe-camera':[164,694,140,112],
  'pe-visibility-heading':[18,649,284,24],'pe-public':[16,568,288,70],'pe-panel-heading':[18,522,284,24],'pe-grab':[16,395,140,112],'pe-reset-scale':[164,395,140,112],
  'pe-follow':[16,323,288,60],'pe-items-heading':[18,278,284,24],'pe-snap':[16,208,288,60],'pe-placement':[16,106,288,92]
 };
 for(const [k,r]of Object.entries(placements))setRect(get(toolbar,k),...r);
 const helper=get(toolbar,'pe-placement-help');toolbar.children=toolbar.children.filter(n=>n!==helper);helper.slot.position=[0,0,0];helper.slot.rotation=[0,0,0,1];helper.slot.scale=[1,1,1];get(toolbar,'pe-placement').children.push(setRect(helper,14,8,260,28));helper.components[1].fields.Size=18;
 get(toolbar,'pe-reset-scale').children[0].components[1].fields.Content='Reset\nScale';
 for(const n of toolbar.children)for(const c of n.components||[])if(c.type===F+'UIX.Text'){c.fields.Size=19;c.fields.HorizontalAlign='Left';}
 const editOpen=addButton('edit-open','配置編集','EditPanel',16,24,288,70);toolbar.children.push(editOpen);
 const publicPanel=astra.children[0].children.find(n=>key(n)==='pe-public-panel');publicPanel.slot.position=[-0.35,0.41895,-0.03];
 const editor=node('pe-edit-panel','配置編集',[comp('pe-edit-canvas','UIX.Canvas',{Size:[320,88]})],[
  setRect(all,16,16,140,56),setRect(clear,164,16,140,56)
 ],{position:[-0.35,0.06535,-0.03],scale:[0.00065,0.00065,0.00065]});
 // Preserve count/status outputs as diagnostics outside any visible Canvas.
 astra.children.find(n=>key(n)==='pe-state').children.push(node('pe-editor-diagnostics','Editor diagnostics',[],[count,status]));
 surface(editor,'pe-edit-backdrop');
 // Existing controls keep their creation order after reparenting. Draw the backdrop first.
 editor.children[0].components.push(comp('pe-edit-backdrop-order','ValueMultiDriver<long>',{Value:-1000000000000,Drives:['$slot-member:pe-edit-backdrop.OrderOffset']}));astra.children[0].children.push(editor);
 system.children.find(n=>key(n)==='pe-ui-state').children.push(node('pe-ui-edit-visible','Edit panel visibility',[{key:'pe-edit-visible',type:F+'ValueField<bool>',initialFields:{Value:false}},comp('pe-edit-visible-copy','ValueCopy<bool>',{Source:'$member:pe-edit-visible.Value',Target:'$slot-member:pe-edit-panel.IsActive',WriteBack:false})]));
 for(const panel of [toolbar,publicPanel,editor]){
  for(const child of panel.children||[])if(key(child)?.includes('backdrop')){for(const c of child.components||[])if(c.type===F+'UIX.Image')Object.assign(c.fields,spriteFields);for(const rear of child.children||[])for(const c of rear.components||[])if(c.type===F+'UIX.Image')Object.assign(c.fields,spriteFields);}
  plain(panel);
 }
 for(const y of [685,558,312])line(toolbar,'pe-divider-'+y,y);
 const controls=[
  [get(toolbar,'pe-color'),'color',{tile:true,iconId:'pipette',source:'$member:pe-color-visible.Value'}],
  [get(toolbar,'pe-camera'),'camera',{tile:true,iconId:'camera-off',source:'$member:pe-camera-state.Value',labelSize:20}],
  [get(toolbar,'pe-grab'),'grab',{tile:true,iconId:'hand',source:'$member:pe-grab-state.Value'}],
  [get(toolbar,'pe-reset-scale'),'reset-scale',{tile:true,iconId:'reset',labelSize:20}],
  [get(toolbar,'pe-public'),'public',{iconId:'users',source:'$member:pe-public-visible.Value',labelSize:20}],
  [get(toolbar,'pe-follow'),'follow',{iconId:'footsteps',source:'$member:pe-style-follow.Value'}],
  [get(toolbar,'pe-snap'),'snap',{iconId:'magnet',source:'$member:pe-snap-state.Value'}],
  [get(toolbar,'pe-placement'),'placement',{iconId:'scale',source:'$member:pe-placement-enabled.Value'}],
  [editOpen,'edit-open',{iconId:'select',source:'$member:pe-out-Active.Value'}],
  [all,'all',{iconId:'check-all',labelSize:20}],[clear,'clear',{iconId:'close',labelSize:20}],
  [get(publicPanel,'pe-public-close'),'public-close',{}],
  [get(publicPanel,'pe-public-all'),'public-all',{iconId:'globe',source:'$member:pe-style-public-all.Value'}],
  [get(publicPanel,'pe-public-gm'),'public-gm',{iconId:'shield',source:'$member:pe-style-public-gm.Value'}],
  [get(publicPanel,'pe-public-pl'),'public-pl',{iconId:'shield',source:'$member:pe-style-public-pl.Value'}]
 ];
 for(let i=1;i<=8;i++)controls.push([get(publicPanel,'pe-pl'+i),'pl'+i,{source:'$member:pe-display-pl'+i+'.Value',labelSize:21}]);
 for(const [n,id,config]of controls){styleButton(n,id,config);if(!config.iconId){const t=n.children.find(c=>key(c)===key(n)+'-label');if(t){setRect(t,6,4,n.$with.rect.OffsetMax[0]-n.$with.rect.OffsetMin[0]-12,n.$with.rect.OffsetMax[1]-n.$with.rect.OffsetMin[1]-8);t.components[1].fields.HorizontalAlign='Center';}}}
 // Short links meet the source button and the centered submenu across the gap.
 for(const [id,y,source] of [['color',750,'pe-color-visible'],['public',603,'pe-public-visible'],['edit',59,'pe-edit-visible']]){
  const k='pe-submenu-link-'+id;
  toolbar.children.push(node(k,'Link to '+id,[comp(k+'-rect','UIX.RectTransform',rect(-27,y-1.5,43,3)),comp(k+'-image','UIX.Image',{Material:null,InteractionTarget:false}),comp(k+'-visible','ValueCopy<bool>',{Source:'$member:'+source+'.Value',Target:'$slot-member:'+k+'.IsActive',WriteBack:false})]));
  bodyTargets.push('$member:'+k+'-image.Tint');
 }
 visuals.children.push(node('pe-theme-off','Normal button theme',[comp('pe-theme-off-color','ValueMultiDriver<colorX>',{Drives:offTargets})]));
 visuals.children.push(node('pe-theme-on','Active button theme',[comp('pe-theme-on-color','ValueMultiDriver<colorX>',{Drives:onTargets})]));
 // Render this background before native controls on the separate color Canvas.
 assets.children.push(node('pe-color-depth-provider','Color panel background material',[comp('pe-color-depth-material','UI_UnlitMaterial',{Sidedness:'Front',ZWrite:'On',ZTest:'LessOrEqual',OffsetFactor:1,OffsetUnits:100,RenderQueue:2990,AlphaClip:true,AlphaCutoff:0.01})]));
 // A back-facing cover for the retained color Canvas; additions stay under Astra.
 astra.children[0].children.push(node('pe-color-rear-cover','Color panel rear cover',[
  comp('pe-color-rear-canvas','UIX.Canvas',{}),
  comp('pe-color-rear-image','UIX.Image',{...spriteFields,Material:ref('pe-rear'),InteractionTarget:false}),
  comp('pe-color-rear-bg','DynamicValueVariableDriver<colorX>',{VariableName:'TRPGItemPacker/PanelColor.BG',Target:'$member:pe-color-rear-image.Tint'}),
  comp('pe-color-rear-visible','ValueCopy<bool>',{Source:'$member:pe-color-visible.Value',Target:'$slot-member:pe-color-rear-cover.IsActive',WriteBack:false})
 ],[node('pe-color-front-backdrop','Color panel background',[comp('pe-color-front-backdrop-rect','UIX.RectTransform'),comp('pe-color-front-backdrop-image','UIX.Image',{...spriteFields,Material:ref('pe-color-depth-material'),InteractionTarget:false}),comp('pe-color-front-backdrop-tint','ValueCopy<colorX>',{Source:'$member:pe-color-rear-image.Tint',Target:'$member:pe-color-front-backdrop-image.Tint',WriteBack:false})])],{position:[-0.35,0.5145,-0.028],scale:[0.00065,0.00065,0.00065]}));
 astra.children[0].children.find(n=>key(n)==='pe-color-rear-cover').children.push(require('./color-help-node.cjs'));
 delete astra.children[0].children.find(n=>key(n)==='pe-color-rear-cover').slot.position;
 // The retained native Canvas.Size target is added by the observed-session migration.
 astra.children.find(n=>key(n)==='pe-state').children.push(node('pe-color-layout-state','Color panel layout',[
  {key:'pe-color-layout-size',type:F+'ValueMultiDriver<float2>',initialFields:{Value:require('./color-layout.json').size},fields:{Drives:['$member:pe-color-rear-canvas.Size']}}
 ],[
  node('pe-color-layout-native-anchor','Native color anchor',[{key:'pe-color-layout-native-position',type:F+'ValueMultiDriver<float3>',initialFields:{Value:[-0.43929350375,0.64313885808,-0.038534736625]},fields:{}}]),
  node('pe-color-layout-background-anchor','Background anchor',[{key:'pe-color-layout-background-position',type:F+'ValueMultiDriver<float3>',initialFields:{Value:[-0.35,0.5145,-0.028]},fields:{Drives:['$slot-member:pe-color-rear-cover.Position']}}])
 ]));
 // Bridges style the retained native color editor without replacing its events.
 for(const [id,source,value] of [['normal','pe-theme-off-color',null],['title','pe-style-body-ink',null],['hover',null,[1.07,1.07,1.07,1]],['press',null,[0.88,0.88,0.88,1]]]){
  visuals.children.push(node('pe-color-skin-'+id,id+' for native color panel',[
   comp('pe-color-skin-'+id+'-driver','ValueMultiDriver<colorX>',value?{Value:value}:{}),
   ...(source?[comp('pe-color-skin-'+id+'-copy','ValueCopy<colorX>',{Source:'$member:'+source+'.Value',Target:'$member:pe-color-skin-'+id+'-driver.Value',WriteBack:false})]:[])
  ]));
 }
 visuals.children.push(node('pe-style-body','Text contrast',[comp('pe-style-body-ink','ValueMultiDriver<colorX>',{Drives:bodyTargets})]));
 visuals.children.push(node('pe-style-lines','Dividers',[comp('pe-style-line-ink','ValueMultiDriver<colorX>',{Drives:lineTargets})]));
 visuals.children.push(node('pe-style-dark','Dark text',[comp('pe-style-dark-ink','ValueField<colorX>',{Value:dark})]));
 visuals.children.push(node('pe-style-light','Light text',[comp('pe-style-light-ink','ValueField<colorX>',{Value:light})]));
 for(const id of ['follow','public-all','public-gm','public-pl'])visuals.children.push(node('pe-style-'+id+'-slot',id,[{key:'pe-style-'+id,type:F+'ValueField<bool>',initialFields:{Value:false}}]));
 // Derived audience display preserves the stored PL subset when everyone is public.
 const audienceTargets=[];for(let i=1;i<=8;i++)audienceTargets.push('$member:uix-button--pe-pl'+i+'-button.Enabled','$member:pe-pl'+i+'-action.Enabled');
 for(const id of ['pe-public-help','uix-button--pe-public-pl',...Array.from({length:8},(_,i)=>'uix-button--pe-pl'+(i+1))])audienceTargets.push('$slot-member:'+id+'.IsActive');
 // Mode controls stay fixed at the top; audience controls appear only when restricted.
 for(const n of publicPanel.children){if(key(n)==='pe-public-backdrop')continue;const r=n.$with?.rect??n.components?.find(c=>c.type===F+'UIX.RectTransform')?.fields;if(!r)continue;r.AnchorMin=[0,1];r.AnchorMax=[0,1];r.OffsetMin[1]-=640;r.OffsetMax[1]-=640;}
 delete publicPanel.components.find(c=>c.key==='pe-public-canvas').fields.Size;
 delete publicPanel.slot.position;
 astra.children.find(n=>key(n)==='pe-state').children.push(node('pe-public-display-state','Public audience display',[
  comp('pe-public-position','ValueMultiDriver<float3>',{Drives:['$slot-member:pe-public-panel.Position']}),
  comp('pe-public-editable','ValueMultiDriver<bool>',{Drives:audienceTargets}),
  comp('pe-public-editable-source','ValueCopy<bool>',{Source:'$member:pe-gm-state.Value',Target:'$member:pe-public-editable.Value',WriteBack:false}),
  comp('pe-color-button-theme','ValueCopy<colorX>',{Source:'$member:pe-theme-off-color.Value',WriteBack:false})
 ],Array.from({length:8},(_,i)=>node('pe-display-pl'+(i+1)+'-slot','PL '+(i+1),[{key:'pe-display-pl'+(i+1),type:F+'ValueField<bool>',initialFields:{Value:false}}]))));
 // Drive owns these colors; apply must not rewrite them when the user changes theme.
 function stripBody(n){for(const c of n.components||[]){if(bodyTargets.includes('$member:'+c.key+'.Color'))delete c.fields.Color;if(lineTargets.includes('$member:'+c.key+'.Tint'))delete c.fields.Tint;}for(const child of n.children||[])stripBody(child);}
 for(const panel of [toolbar,publicPanel,editor])stripBody(panel);
};
module.exports.bindings=function(manifest,src,drive){
 manifest.modules.find(m=>m.name==='ui').bindings.EditVisible=drive('$member:pe-edit-visible.Value');
 const bindings={Root:src('$slot:pe-root'),DarkInk:src('$member:pe-style-dark-ink.Value'),LightInk:src('$member:pe-style-light-ink.Value'),GM:src('$member:pe-gm-state.Value'),OffFace:drive('$member:pe-theme-off-color.Value'),OnFace:drive('$member:pe-theme-on-color.Value'),BodyInk:drive('$member:pe-style-body-ink.Value'),LineInk:drive('$member:pe-style-line-ink.Value'),PublicAll:drive('$member:pe-style-public-all.Value'),PublicGM:drive('$member:pe-style-public-gm.Value'),PublicPL:drive('$member:pe-style-public-pl.Value')};
 for(let i=1;i<=8;i++)bindings['PL'+i]=src('$member:pe-pl'+i+'-state.Value');
 for(let i=1;i<=8;i++)bindings['DisplayPL'+i]=drive('$member:pe-display-pl'+i+'.Value');
 bindings.PublicSize=drive('$member:pe-public-canvas.Size');
 bindings.PublicPosition=drive('$member:pe-public-position.Value');
 manifest.modules.push({name:'ui-style',source:'PackerUIStyle.pg',module:'PackerUIStyle',bindings});
 manifest.modules.push({name:'color-layout',source:'PackerColorLayout.pg',module:'PackerColorLayout',bindings:{Size:src('$member:pe-color-layout-size.Value'),NativePosition:drive('$member:pe-color-layout-native-position.Value'),BackgroundPosition:drive('$member:pe-color-layout-background-position.Value')}});
 require('./subpanel-responsive.cjs').bindings(manifest);
};
