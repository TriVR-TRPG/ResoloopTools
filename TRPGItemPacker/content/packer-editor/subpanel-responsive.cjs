const cfg=require('./subpanel-layout.json'),F='[FrooxEngine]FrooxEngine.';
const rect=(AnchorMin,AnchorMax,OffsetMin,OffsetMax)=>({AnchorMin,AnchorMax,OffsetMin,OffsetMax});
const fill=rect([0,0],[1,1],[0,0],[0,0]);
const setRect=(n,fields)=>n.components.find(c=>c.type===F+'UIX.RectTransform').fields=fields;

// Keep settings in the original design units. Only lengths measured in the
// sidebar canvases change. Anchors, flex weights and world positions do not.
const canvasUnits=v=>Array.isArray(v)?v.map(canvasUnits):Number((v*0.65).toFixed(6));
function sizeCanvas(panel,initialSize) {
 panel.slot.scale=[0.001,0.001,0.001];
 const canvas=panel.components.find(c=>c.type===F+'UIX.Canvas');
 if(initialSize)canvas.initialFields={Size:canvasUnits(initialSize)};
 else canvas.fields.Size=canvasUnits(canvas.fields.Size);
 function convert(n) {
  for(const c of n.components||[]){
   if(!c.type.startsWith(F+'UIX.'))continue;
   const f=c.fields;
   switch(c.type.slice((F+'UIX.').length)){
    case 'Text': f.Size=canvasUnits(f.Size); break;
    case 'RectTransform':
     for(const k of ['OffsetMin','OffsetMax'])if(f[k])f[k]=canvasUnits(f[k]);
     break;
    case 'VerticalLayout': case 'HorizontalLayout':
     for(const k of ['PaddingTop','PaddingBottom','PaddingLeft','PaddingRight','Spacing'])f[k]=canvasUnits(f[k]);
     break;
    case 'GridLayout':
     f.CellSize=canvasUnits(f.CellSize);f.Spacing=canvasUnits(f.Spacing);
     break;
    case 'LayoutElement':
     for(const k of ['MinWidth','MinHeight','PreferredWidth','PreferredHeight'])if(f[k]>0)f[k]=canvasUnits(f[k]);
   }
  }
  for(const child of n.children||[])convert(child);
 }
 convert(panel);
}

// Decorations are local to the button. Keep the border, label and image out
// of the parent's layout so they never take space away from adjacent buttons.
function decorate(n,compact) {
 const id=n.slot.key.replace(/^uix-button--pe-/,'');
 const icon=n.children.find(c=>c.slot.name==='Icon');
 const arrow=n.children.find(c=>c.slot.name==='Submenu arrow');
 const label=n.children.find(c=>c.slot.name.endsWith('-label'));
 if (!label) return;
 if (['grab','receivable','follow','reset-scale'].includes(id)) {
  setRect(icon,rect([.5,1],[.5,1],[-16,-39],[16,-7]));
  setRect(label,rect([0,0],[1,1],[8,4],[-8,-43]));
  return;
 }
 if (['color','camera'].includes(id)) {
  setRect(icon,rect([.5,1],[.5,1],[-22,-55],[22,-11]));
  setRect(label,rect([0,0],[1,1],[8,7],[-8,-61]));
  if (arrow) setRect(arrow,rect([0,1],[0,1],[8,-24],[22,-8]));
  return;
 }
 const inset=compact?cfg.iconInset:14, half=compact?cfg.iconSize/2:15;
 if (icon) setRect(icon,rect([0,.5],[0,.5],[inset,-half],[inset+2*half,half]));
 if (arrow) setRect(arrow,rect([1,.5],[1,.5],[-24,-8],[-10,8]));
 const start=icon?(compact?cfg.labelInset:54):6;
 const end=arrow?30:icon?(compact?cfg.labelEnd:12):6;
 setRect(label,rect([0,0],[1,1],[start,4],[-end,-4]));
 if (id==='placement') {
  setRect(label,rect([0,0],[1,1],[start,40],[-end,-12]));
  setRect(n.children.find(c=>c.slot.key==='pe-placement-help'),rect([0,0],[1,0],[14,8],[-14,36]));
 }
}

function configure({astra,node,comp}) {
 const {padding,gap}=cfg;
 const get=(n,k)=>n.children.find(c=>c.slot.key===k);
 const ui=astra.children[0], toolbar=get(ui,'pe-toolbar'), panel=get(ui,'pe-public-panel'), editor=get(ui,'pe-edit-panel');
 const button=(p,id)=>get(p,'uix-button--pe-'+id);
 const metrics=(n,values)=>{
  n.components.push(comp(n.slot.key+'-metrics','UIX.LayoutElement',{
   MinWidth:-1,PreferredWidth:-1,FlexibleWidth:-1,MinHeight:-1,PreferredHeight:-1,FlexibleHeight:-1,
   UseZeroMetrics:false,...values
  }));
  return n;
 };
 const height=(n,h)=>metrics(n,{MinHeight:h,PreferredHeight:h});
 function group(id,name,vertical,children,spacing,x=0,top=0,bottom=top) {
  const key='pe-'+id;
  const layout=comp(key+'-layout',vertical?'UIX.VerticalLayout':'UIX.HorizontalLayout',{
   PaddingLeft:x,PaddingRight:x,PaddingTop:top,PaddingBottom:bottom,Spacing:spacing,
   HorizontalAlign:'Center',VerticalAlign:vertical?'Top':'Middle',
   ForceExpandWidth:vertical,ForceExpandHeight:!vertical
  });
  return node(key,name,[comp(key+'-rect','UIX.RectTransform',fill),layout],children);
 }
 const pair=(id,name,a,b,spacing=gap,pad=0)=>group(id,name,false,
  [a,b].map(n=>metrics(n,{FlexibleWidth:1})),spacing,pad,pad);
 function grid(id,name,children,cellSize,spacing) {
  const key='pe-'+id;
  return node(key,name,[
   comp(key+'-rect','UIX.RectTransform',fill),
   comp(key+'-layout','UIX.GridLayout',{
    CellSize:cellSize,Spacing:spacing,HorizontalAlign:'Center',VerticalAlign:'Top',
    ExpandWidthToFit:true,PreserveAspectOnExpand:false
   })
  ],children);
 }
 for(const p of [toolbar,panel,editor])for(const n of p.children){
  if(n.slot.name==='Backdrop')continue;
  if(!n.slot.name.startsWith('Link to '))setRect(n,fill);
  decorate(n,p!==toolbar);
 }
 const main=id=>button(toolbar,id);
 for(const [key,id] of [['color','color'],['public','public'],['edit','edit-open']]){
  main(id).children.push(get(toolbar,'pe-submenu-link-'+key));
 }
 // Keep the three submenu links aligned to their controls at 320 x 856.
 const heading=id=>height(get(toolbar,'pe-'+id+'-heading'),24);
 const rule=id=>height(get(toolbar,'pe-divider-'+id),1);
 toolbar.children=[get(toolbar,'pe-backdrop'),group('controls','Controls',true,[
  heading('appearance'),height(pair('appearance-row','Appearance',main('color'),main('camera'),8),112),
  rule(685),heading('visibility'),height(main('public'),66),
  rule(558),heading('panel'),
  height(grid('panel-row','Panel actions',['grab','receivable','follow','reset-scale'].map(main),[140,87],[8,9]),183),
  rule(312),heading('items'),height(main('snap'),60),
  height(main('placement'),95),height(main('edit-open'),70)
 ],11,16,15,24)];

 const title=group('public-header','Header',false,[
  metrics(get(panel,'pe-public-title'),{FlexibleWidth:1}),
  metrics(button(panel,'public-close'),{MinWidth:50,PreferredWidth:50})
 ],gap);
 // Size two cells for the narrow panel. Only the width expands at 320.
 const players=Array.from({length:8},(_,i)=>button(panel,'pl'+(i+1)));
 const cellWidth=(cfg.minimumWidth-2*padding-gap)/2, cellHeight=64;
 const gridHeight=4*cellHeight+3*gap;
 const pcGrid=grid('pc-grid','PC grid',players,[cellWidth,cellHeight],[gap,gap]);
 const audience=group('audience','Audience',true,[
  height(get(panel,'pe-public-help'),32),height(get(panel,'pe-public-fixed'),48),height(pcGrid,gridHeight)
 ],gap);
 panel.children=[get(panel,'pe-public-backdrop'),group('public-controls','Controls',true,[
  height(title,52),height(button(panel,'public-all'),54),height(button(panel,'public-gm'),54),
  height(audience,32+48+gridHeight+2*gap)
 ],gap,padding,18)];
 editor.children=[get(editor,'pe-edit-backdrop'),pair('edit-controls','Selection actions',
  button(editor,'all'),button(editor,'clear'),gap,padding)];

 const state=get(astra,'pe-state');
 state.children.push(stateNode());
 get(state,'pe-color-layout-state').children.push(...colorStateNodes());
 sizeCanvas(toolbar);
 sizeCanvas(panel,[cfg.publicWidth,220]);
 sizeCanvas(editor,cfg.editSize);
 sizeCanvas(get(ui,'pe-color-rear-cover'),require('./color-layout.json').size);
 const icons=get(get(astra,'pe-assets'),'pe-ui-icons');
 for(const key of ['round-fill','round-border']){
  const sprite=get(icons,'pe-ui-icon-'+key).components.find(c=>c.type===F+'SpriteProvider');
  sprite.fields.FixedSize=canvasUnits(sprite.fields.FixedSize);
 }
}
function colorStateNodes(){return [
 {slot:{key:'pe-color-request-state',name:'Requested size'},components:[{key:'pe-color-request-size',type:F+'ValueField<float2>',initialFields:{Value:require('./color-layout.json').size}}]},
 {slot:{key:'pe-color-minimum-state',name:'Minimum heights'},components:[{key:'pe-color-minimum-heights',type:F+'ValueField<float3>',initialFields:{Value:require('./color-layout.json').minimumHeightRules}}]}
 ];}
function stateNode(){return {slot:{key:'pe-subpanel-layout',name:'Subpanel layout'},children:[
 {slot:{key:'pe-public-width-state',name:'Public panel width'},components:[{key:'pe-public-width',type:F+'ValueField<float>',initialFields:{Value:cfg.publicWidth}}]},
 {slot:{key:'pe-edit-size-state',name:'Edit panel size'},components:[{key:'pe-edit-size',type:F+'ValueField<float2>',initialFields:{Value:cfg.editSize}}]},
 {slot:{key:'pe-edit-position-state',name:'Edit panel anchor'},components:[{key:'pe-edit-position',type:F+'ValueMultiDriver<float3>',fields:{Drives:['$slot-member:pe-edit-panel.Position']}}]}
 ]};}
function bindings(manifest){
 const style=manifest.modules.find(m=>m.name==='ui-style');if(style)style.bindings.PublicWidth={mode:'source',target:'$member:pe-public-width.Value'};
 const layout=manifest.modules.find(m=>m.name==='color-layout');
 Object.assign(layout.bindings,{
  Size:{mode:'source',target:'$member:pe-color-request-size.Value'},
  MinimumHeightRules:{mode:'source',target:'$member:pe-color-minimum-heights.Value'},
  EffectiveSize:{mode:'drive',target:'$member:pe-color-layout-size.Value'},
  BackgroundSize:{mode:'drive',target:'$member:pe-color-rear-canvas.Size'},
  EditSize:{mode:'source',target:'$member:pe-edit-size.Value'},
  EditPosition:{mode:'drive',target:'$member:pe-edit-position.Value'},
  EditCanvasSize:{mode:'drive',target:'$member:pe-edit-canvas.Size'}
 });
}
module.exports={configure,bindings};
