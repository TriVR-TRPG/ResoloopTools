// Shared anchor recipe for both the source builder and observed live migration.
const cfg=require('./subpanel-layout.json'),F='[FrooxEngine]FrooxEngine.';
const rect=(a,b,lo,hi)=>({AnchorMin:a,AnchorMax:b,OffsetMin:lo,OffsetMax:hi});
function parentRect(kind,name,old){
 const p=cfg.padding,g=cfg.gap;
 if(kind==='edit'&&/uix-button--pe-(all|clear)$/.test(name)){
  const right=name.endsWith('clear');
  return rect([right?.5:0,0],[right?1:.5,1],[right?g/2:p,p],[right?-p:-g/2,-p]);
 }
 if(kind!=='public'||name==='pe-public-backdrop')return null;
 const lo=[...old.OffsetMin],hi=[...old.OffsetMax];
 if(name==='pe-public-title')return rect([0,1],[1,1],[p,lo[1]],[-(p+50+g),hi[1]]);
 if(name==='uix-button--pe-public-close')return rect([1,1],[1,1],[-p-50,lo[1]],[-p,hi[1]]);
 const match=name.match(/^uix-button--pe-pl([1-8])$/);
 if(match){const right=Number(match[1])%2===0;return rect([right?.5:0,1],[right?1:.5,1],[right?g/2:p,lo[1]],[right?-p:-g/2,hi[1]]);}
 if(['uix-button--pe-public-all','uix-button--pe-public-gm','uix-button--pe-public-pl','pe-public-help'].includes(name))return rect([0,1],[1,1],[p,lo[1]],[-p,hi[1]]);
 return null;
}
const childRect=(name,hasIcon)=>name==='Icon'?rect([0,.5],[0,.5],[cfg.iconInset,-cfg.iconSize/2],[cfg.iconInset+cfg.iconSize,cfg.iconSize/2]):name.endsWith('-label')?rect([0,0],[1,1],[hasIcon?cfg.labelInset:6,4],[-(hasIcon?cfg.labelEnd:6),-4]):null;
function configure(astra){
 const walk=(n,fn)=>{fn(n);for(const ch of n.children||[])walk(ch,fn);};
 let state;walk(astra,n=>{if(n.slot?.key==='pe-state')state=n;});
 for(const kind of ['public','edit'])walk(astra,panel=>{
  if(panel.slot?.key!=='pe-'+kind+'-panel')return;
  for(const n of panel.children||[]){
   const name=n.slot?.key||(n.$with?.key?'uix-button--'+n.$with.key:'');
   const c=n.components?.find(c=>c.type===F+'UIX.RectTransform');
   const old=n.$with?.rect||c?.fields;if(!old)continue;
   const r=parentRect(kind,name,old);if(!r)continue;
   if(n.$with)n.$with.rect=r;else c.fields=r;
   const icon=n.children?.some(ch=>ch.slot?.name==='Icon');
   for(const ch of n.children||[]){const r=childRect(ch.slot?.name==='Icon'?'Icon':ch.slot?.key||'',icon),c=ch.components?.find(c=>c.type===F+'UIX.RectTransform');if(r&&c)c.fields=r;}
  }
  if(kind==='edit'){delete panel.slot.position;const c=panel.components.find(c=>c.key==='pe-edit-canvas');delete c.fields.Size;}
 });
 if(!state.children.some(n=>n.slot.key==='pe-subpanel-layout'))state.children.push(stateNode());
 walk(astra,n=>{if(n.slot?.key==='pe-color-layout-state'&&!n.children.some(ch=>ch.slot.key==='pe-color-request-state'))n.children.push(...colorStateNodes());});
}
function colorStateNodes(){return [
 {slot:{key:'pe-color-request-state',name:'Requested size'},components:[{key:'pe-color-request-size',type:F+'ValueField<float2>',initialFields:{Value:require('./color-layout.json').size}}]},
 {slot:{key:'pe-color-minimum-state',name:'Minimum heights'},components:[{key:'pe-color-minimum-heights',type:F+'ValueField<float3>',initialFields:{Value:require('./color-layout.json').minimumHeightRules}}]}
 ];}
function stateNode(){return {slot:{key:'pe-subpanel-layout',name:'Subpanel layout'},children:[
 {slot:{key:'pe-public-width-state',name:'Public panel width'},components:[{key:'pe-public-width',type:F+'ValueField<float>',initialFields:{Value:cfg.publicWidth}}]},
 {slot:{key:'pe-edit-size-state',name:'Edit panel size'},components:[{key:'pe-edit-size',type:F+'ValueMultiDriver<float2>',initialFields:{Value:cfg.editSize},fields:{Drives:['$member:pe-edit-canvas.Size']}}]},
 {slot:{key:'pe-edit-position-state',name:'Edit panel anchor'},components:[{key:'pe-edit-position',type:F+'ValueMultiDriver<float3>',fields:{Drives:['$slot-member:pe-edit-panel.Position']}}]}
 ]};}
function bindings(manifest){
 const style=manifest.modules.find(m=>m.name==='ui-style');if(style)style.bindings.PublicWidth={mode:'source',target:'$member:pe-public-width.Value'};
 const layout=manifest.modules.find(m=>m.name==='color-layout');if(layout)Object.assign(layout.bindings,{Size:{mode:'source',target:'$member:pe-color-request-size.Value'},MinimumHeightRules:{mode:'source',target:'$member:pe-color-minimum-heights.Value'},EffectiveSize:{mode:'drive',target:'$member:pe-color-layout-size.Value'},EditSize:{mode:'source',target:'$member:pe-edit-size.Value'},EditPosition:{mode:'drive',target:'$member:pe-edit-position.Value'}});
}
module.exports={parentRect,childRect,configure,stateNode,colorStateNodes,bindings};
