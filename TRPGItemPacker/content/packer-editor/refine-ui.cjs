// Sidebar presentation and compact editing submenu. Shared control keys stay stable.
const {slotOutput}=require('./controls.cjs');
module.exports=function({workspace,toolbar,node,comp,button,ref,F,assets,iconAssets}){
 const names=['pipette','camera-off','hand','receive','reset','pin','magnet','scale','select','users','globe','shield','check-all','close','chevron-left','round-fill','round-border'];
 const {mask,grabIcon,pinIcon}=require('./target.cjs');
 function texture(id){
  if(id==='hand')return grabIcon;
  if(id==='pin')return pinIcon;
  iconAssets['pe-ui-icon-'+id]=mask(id==='receive'?'receive-icon':'packer-ui-'+id);
  return '$asset:pe-ui-icon-'+id;
 }
 assets.children.push(node('pe-ui-text-provider','Sidebar text without outline',[comp('pe-ui-text-material','UI_TextUnlitMaterial',{TintColor:[1,1,1,1],OutlineColor:[0,0,0,0],OutlineThickness:0})]));
 assets.children.push(node('pe-ui-icons','Sidebar icons',[],names.map(id=>node('pe-ui-icon-'+id,id,[comp('pe-ui-icon-'+id+'-texture','StaticTexture2D',{URL:texture(id)}),comp('pe-ui-icon-'+id+'-sprite','SpriteProvider',{Texture:ref('pe-ui-icon-'+id+'-texture'),FixedSize:id.startsWith('round-')?24:8,...(id.startsWith('round-')?{Borders:[0.25,0.25,0.25,0.25]}:{})})]))));
 function theme(n,name,member,space='State.PanelColor'){
  n.components.push({...comp(key(n)+'-theme-'+name,'DynamicValueVariableDriver<colorX>',{
   VariableName:'TRPGItemPacker/'+space+'.'+name,Target:'$member:'+member
  }),identityFields:['VariableName']});
 }
 function ink(n,name,member){theme(n,name,member,'Config.PanelColor');}
 function fixedInk(n,name){
  for(const child of n.children)for(const c of child.components){
   if(c.type===F+'UIX.Text')ink(child,name,c.key+'.Color');
   if(child.slot.name==='Icon'&&c.type===F+'UIX.Image')ink(child,name,c.key+'.Tint');
  }
 }
 const key=n=>n.slot?.key??n.$with?.key;
 const get=(p,k)=>p.children.find(n=>key(n)===k);
 const spriteFields={Sprite:ref('pe-ui-icon-round-fill-sprite'),PreserveAspect:false,NineSliceSizing:'FixedSize'};
 function icon(k,id){return node(k,k.endsWith('-chevron')?'Submenu arrow':'Icon',[comp(k+'-rect','UIX.RectTransform'),comp(k+'-image','UIX.Image',{Sprite:ref('pe-ui-icon-'+id+'-sprite'),Material:ref('pe-face-material'),PreserveAspect:true,InteractionTarget:false})]);}
 function line(parent,k,y){
  const divider=node(k,'Divider '+y,[comp(k+'-rect','UIX.RectTransform'),comp(k+'-image','UIX.Image',{InteractionTarget:false,Material:ref('pe-divider-material')})]);
  theme(divider,'TextMain',k+'-image.Tint');
  parent.children.push(divider);
 }
 function surface(parent,k){parent.children.unshift(node(k,'Backdrop',[comp(k+'-rect','UIX.RectTransform'),comp(k+'-image','UIX.Image',{...spriteFields,Material:ref('pe-front'),InteractionTarget:false}),comp(k+'-color','DynamicValueVariableDriver<colorX>',{VariableName:'TRPGItemPacker/Config.PanelColor.Main',Target:'$member:'+k+'-image.Tint',DefaultValue:[0.67,0.68,0.65,1]})],[node(k+'-rear','Rear cover',[comp(k+'-rear-rect','UIX.RectTransform'),comp(k+'-rear-image','UIX.Image',{...spriteFields,Material:ref('pe-rear'),InteractionTarget:false}),comp(k+'-rear-color','DynamicValueVariableDriver<colorX>',{VariableName:'TRPGItemPacker/Config.PanelColor.Main',Target:'$member:'+k+'-rear-image.Tint',DefaultValue:[0.67,0.68,0.65,1]})])]));}
 // All sidebar text has its own plain material; radial labels retain their outline.
 function plain(n,inButton=false){const isButton=!!n.$recipe;
  for(const c of n.components||[])if(c.type===F+'UIX.Text'){
   const fixed=c.key==='pe-public-fixed-label-text';
   c.fields.Materials=[ref('pe-ui-text-material')];delete c.fields.Color;c.fields.ParseRichText=true;
   if(!fixed&&!inButton&&!isButton){
    theme(n,'TextMain',c.key+'.Color');
   }
  }
  for(const child of n.children||[])plain(child,inButton||isButton);
 }
 function styleButton(n,id,{tile=false,drives=null,direct=false,labelSize=22,iconId=null}={}){
  const k=key(n);
  const face=n.components.find(c=>c.key===k+'-face');Object.assign(face.fields,spriteFields);
  const textNode=n.children.find(c=>key(c)===k+'-label');if(textNode){textNode.components[1].fields.Size=labelSize;textNode.components[1].fields.HorizontalAlign=tile||!iconId?'Center':'Left';}
  const inkTargets=textNode?['$member:'+k+'-label-text.Color']:[];
  if(iconId){const ico=icon(k+'-glyph',iconId);n.children.push(ico);inkTargets.push('$member:'+k+'-glyph-image.Tint');}
  if(['color','public','edit-open'].includes(id)){n.children.push(icon(k+'-chevron','chevron-left'));inkTargets.push('$member:'+k+'-chevron-image.Tint');}
  if(id==='placement')inkTargets.push('$member:pe-placement-help-text.Color');
  const check=n.components.some(c=>c.type===F+'UIX.Checkbox');
  delete face.fields.Tint;
  const base='uix-button--'+k+'-button.BaseColor';
  if(check||drives||direct){
   const states=drives||[];
   states.push('$member:'+k+'-visual-face.State','$member:'+k+'-visual-ink-driver.State');
   if(check&&id!=='placement')states.push('$member:'+k+'-label-driver.State');
   if(id==='edit-open')states.push('$member:pe-touch.Enabled');
   if(!drives)n.components.push(comp(k+'-visual-state','ValueMultiDriver<bool>',{Drives:states}));
   n.components.push(comp(k+'-visual-face','BooleanValueDriver<colorX>',{
    TargetField:'$member:'+base
   }));
   ink(n,'LightInk',k+'-visual-face.FalseValue');
   ink(n,'DarkInk',k+'-visual-face.TrueValue');
   // Drive a text-only label directly. Share its color when icons or hints
   // must follow the same state.
   const shared=inkTargets.length>1;
   if(shared)textNode.components.push(comp(k+'-visual-ink','ValueMultiDriver<colorX>',{Drives:inkTargets}));
   textNode.components.push(comp(k+'-visual-ink-driver','BooleanValueDriver<colorX>',{
    TargetField:shared?'$member:'+k+'-visual-ink.Value':inkTargets[0]
   }));
   ink(textNode,'DarkInk',k+'-visual-ink-driver.FalseValue');
   ink(textNode,'LightInk',k+'-visual-ink-driver.TrueValue');
  }else{
   ink(n,'LightInk',base);
   fixedInk(n,'DarkInk');
  }
  n.children.unshift(node(k+'-border','Border',[comp(k+'-border-rect','UIX.RectTransform'),comp(k+'-border-image','UIX.Image',{Sprite:ref('pe-ui-icon-round-border-sprite'),NineSliceSizing:'FixedSize',PreserveAspect:false,Material:null,InteractionTarget:false,Tint:[0.05,0.05,0.05,0.26]})]));
 }
 const all=get(toolbar,'pe-all'),clear=get(toolbar,'pe-clear');
 for(const n of [all,clear])n.slot={...n.slot,position:[0,0,0],rotation:[0,0,0,1],scale:[1,1,1]};
 toolbar.children=toolbar.children.filter(n=>![all,clear].includes(n));
 const helper=get(toolbar,'pe-placement-help');
 toolbar.children=toolbar.children.filter(n=>n!==helper);
 get(toolbar,'pe-placement').children.push(helper);
 get(toolbar,'pe-reset-scale').children[0].components[1].fields.Content='Reset\nScale';
 for(const n of toolbar.children)for(const c of n.components||[])if(c.type===F+'UIX.Text'){c.fields.Size=19;c.fields.HorizontalAlign='Left';}
 const editOpen=button(['edit-open','配置編集','EditPanel']);toolbar.children.push(editOpen);
 const publicPanel=workspace.children.find(n=>key(n)==='pe-public-panel');
 const {editSize,editPosition}=require('./subpanel-layout.json');
 const editor=node('pe-edit-panel','配置編集',[comp('pe-edit-canvas','UIX.Canvas',{Size:editSize})],[all,clear],{position:editPosition});
 // The fixed GM row always looks selected.
 const fixedGM=get(publicPanel,'pe-public-fixed');
 fixedGM.components.push(comp('pe-public-fixed-face','UIX.Image',{
  ...spriteFields,Material:ref('pe-face-material'),InteractionTarget:false
 }));
 fixedGM.children.push(icon('pe-public-fixed-glyph','shield'));
 ink(fixedGM,'DarkInk','pe-public-fixed-face.Tint');
 fixedInk(fixedGM,'LightInk');
 surface(editor,'pe-edit-backdrop');
 workspace.children.push(editor);
 // The native color Canvas is added to the color driver when packing the item.
 const panels={
  color:{opener:get(toolbar,'pe-color'),targets:['$slot-member:pe-color-panel.IsActive']},
  public:{opener:get(toolbar,'pe-public'),targets:['$slot-member:pe-public-panel.IsActive']},
  edit:{opener:editOpen,targets:['$slot-member:pe-edit-panel.IsActive']}
 };
 const audienceTargets=['$slot-member:pe-audience.IsActive'];
 for(const panel of [toolbar,publicPanel,editor]){
  for(const child of panel.children||[])if(key(child)?.includes('backdrop')){for(const c of child.components||[])if(c.type===F+'UIX.Image')Object.assign(c.fields,spriteFields);for(const rear of child.children||[])for(const c of rear.components||[])if(c.type===F+'UIX.Image')Object.assign(c.fields,spriteFields);}
  plain(panel);
 }
 for(const y of [685,558,312])line(toolbar,'pe-divider-'+y,y);
 const controls=[
  [panels.color.opener,'color',{tile:true,iconId:'pipette',drives:panels.color.targets}],
  [get(toolbar,'pe-camera'),'camera',{tile:true,iconId:'camera-off',labelSize:20}],
  [get(toolbar,'pe-grab'),'grab',{tile:true,iconId:'hand'}],
  [get(toolbar,'pe-receivable'),'receivable',{tile:true,iconId:'receive',labelSize:19}],
  [get(toolbar,'pe-reset-scale'),'reset-scale',{tile:true,iconId:'reset',labelSize:20}],
  [panels.public.opener,'public',{iconId:'users',drives:panels.public.targets,labelSize:20}],
  [get(toolbar,'pe-follow'),'follow',{tile:true,iconId:'pin',direct:true}],
  [get(toolbar,'pe-snap'),'snap',{iconId:'magnet'}],
  [get(toolbar,'pe-placement'),'placement',{iconId:'scale'}],
  [editOpen,'edit-open',{iconId:'select',direct:true}],
  [all,'all',{iconId:'check-all',labelSize:20}],[clear,'clear',{iconId:'close',labelSize:20}],
  [get(publicPanel,'pe-public-all'),'public-all',{iconId:'globe',direct:true}],
  [get(publicPanel,'pe-public-gm'),'public-gm',{iconId:'shield',labelSize:21,drives:audienceTargets}]
 ];
 for(let i=1;i<=8;i++)controls.push([get(publicPanel,'pe-pl'+i),'pl'+i,{labelSize:21}]);
 for(const [n,id,config]of controls)styleButton(n,id,config);
 // Short links meet the source button and the centered submenu across the gap.
 for(const [id,{opener,targets}] of Object.entries(panels)){
  const k='pe-submenu-link-'+id;
  toolbar.children.push(node(k,'Link to '+id,[comp(k+'-rect','UIX.RectTransform',{AnchorMin:[0,0.5],AnchorMax:[0,0.5],OffsetMin:[-43,-1.5],OffsetMax:[0,1.5]}),comp(k+'-image','UIX.Image',{Material:null,InteractionTarget:false})]));
  targets.push('$slot-member:'+k+'.IsActive');
  // The edit button itself already carries the editing state for the
  // receiver and highlight. Keep the menu visibility with its arrow.
  const owner=id==='edit'?get(opener,'pe-edit-open-chevron'):opener;
  owner.components.push(comp('pe-'+id+'-visible','ValueMultiDriver<bool>',{Drives:targets}));
  theme(get(toolbar,k),'TextMain',k+'-image.Tint');
 }
 // The native picker and read/write controls join this Canvas when packing.
 const color=require('./color-layout.json');
 const colorPanel=node('pe-color-panel','ColorSubMenu',[
  comp('pe-color-canvas','UIX.Canvas',{Size:color.size})
 ],[],{position:color.position});
 surface(colorPanel,'pe-color-backdrop');
 workspace.children.push(colorPanel);
 // Only restricted mode shows the stored PL selection.
 for(let i=1;i<=8;i++)audienceTargets.push('$member:uix-button--pe-pl'+i+'-button.Enabled','$member:pe-pl'+i+'-action.Enabled');
 publicPanel.components.push(...slotOutput(comp,'pe-public-position','float3','pe-public-panel.Position'));
 get(publicPanel,'pe-public-gm').components.push(
  comp('pe-public-editable','ValueMultiDriver<bool>',{Drives:audienceTargets})
 );
};
module.exports.bindings=function(manifest,src,drive){
 manifest.modules.find(m=>m.name==='ui').bindings.EditVisible=drive('$member:pe-edit-visible.Value');
 const bindings={PublicAll:drive('$member:pe-public-all-visual-state.Value'),PublicGM:drive('$member:pe-public-editable.Value')};
 bindings.PublicSize=drive('$member:pe-public-canvas.Size');
 bindings.PublicPosition=drive('$member:pe-public-position.Value');
 manifest.modules.push({name:'ui-style',source:'PackerUIStyle.pg',module:'PackerUIStyle',bindings});
};
