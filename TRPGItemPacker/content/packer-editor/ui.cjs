// Shared sidebar. Runtime inputs and native setting adapters live in System/UI.
const {checkbox}=require('./controls.cjs');
module.exports=function({astra,toolbar,node,comp,text,button,ref,F}){
 const system=astra.children.find(n=>n.slot.key==='pe-logic');
 const state=node('pe-ui-state','UI settings',[],[]);system.children.push(state);
 const rect=(x,y,w,h)=>({AnchorMin:[0,0],AnchorMax:[0,0],OffsetMin:[x,y],OffsetMax:[x+w,y+h]});
 function label(id,value,x,y,w,h,size=23){const n=text('pe-'+id,value,size);n.components[0].fields=rect(x,y,w,h);return n;}
 function action(id,value,tag,x,y,w=288,h=54){return button([id,value,tag,x,y,w,h]);}
 function input(id,labelText,external=true){
  // Omit adapters for directly owned settings. Even a disabled ValueCopy
  // retains its target drive and can pin a local toggle to false.
  state.children.push(node('pe-ui-'+id,id,[
   {key:'pe-'+id+'-state',type:F+'ValueField<bool>',initialFields:{Value:false}},
   comp('pe-'+id+'-label-driver','BooleanValueDriver<string>',{TargetField:'$member:pe-'+id+'-label-text.Content',FalseValue:labelText+(id==='camera'?'\n':' ')+'OFF',TrueValue:labelText+(id==='camera'?'\n':' ')+'ON'}),
   {...comp('pe-'+id+'-label-copy','ValueCopy<bool>',{Source:/^pl[1-8]$/.test(id)?'$member:pe-display-'+id+'.Value':'$member:pe-'+id+'-state.Value',Target:'$member:pe-'+id+'-label-driver.State',WriteBack:false}),identityFields:['WriteBack']}
  ],external?[node('pe-ui-'+id+'-source','Native setting',[
    comp('pe-'+id+'-adapter','ValueCopy<bool>',{Target:'$member:pe-'+id+'-state.Value',WriteBack:true})
  ])]:[]));
 }
 function toggle(id,labelText,x,y,w=288){
  input(id,labelText,!/^pl[5-8]$/.test(id));
  const n=action(id,labelText+' OFF','',x,y,w);
  n.components[1]=checkbox(comp,'pe-'+id,'$member:pe-'+id+'-state.Value');
  return n;
 }
 function backdrop(prefix){return node(prefix,'Backdrop',[comp(prefix+'-rect','UIX.RectTransform'),comp(prefix+'-image','UIX.Image',{Material:ref('pe-front'),InteractionTarget:false}),comp(prefix+'-color','DynamicValueVariableDriver<colorX>',{VariableName:'TRPGItemPacker/PanelColor.BG',Target:'$member:'+prefix+'-image.Tint',DefaultValue:[0.4,0.43,0.4,1]})],[node(prefix+'-rear','Rear cover',[comp(prefix+'-rear-rect','UIX.RectTransform'),comp(prefix+'-rear-image','UIX.Image',{Material:ref('pe-rear'),InteractionTarget:false}),comp(prefix+'-rear-color','DynamicValueVariableDriver<colorX>',{VariableName:'TRPGItemPacker/PanelColor.BG',Target:'$member:'+prefix+'-rear-image.Tint',DefaultValue:[0.4,0.43,0.4,1]})])]);}
 toolbar.slot.name='操作パネル';toolbar.slot.position=[-0.125,0.30,-0.03];toolbar.slot.scale=[0.00065,0.00065,0.00065];toolbar.components[0].fields.Size=[320,1000];
 const placement=action('placement','配置時等倍 OFF','',16,330);
 placement.components[1]=checkbox(comp,'pe-placement','$member:pe-placement-enabled.Value');
 toolbar.children=[backdrop('pe-backdrop'),
  label('appearance-heading','見た目',16,901,288,34,22),action('color','色設定','Color',16,837,140),toggle('camera','撮影除外',164,837,140),
  label('visibility-heading','公開',16,784,288,34,22),action('public','公開範囲：全員','Public',16,720),
  label('panel-heading','パネル操作',16,666,288,34,22),toggle('grab','Grab',16,601,140),action('reset-scale','ResetScale','ResetScale',164,601,140),action('follow','追従 OFF','Follow',16,539),
  label('items-heading','アイテム操作',16,469,288,34,22),toggle('snap','Snap',16,404),placement,
  label('placement-help','置いたサイズを維持',16,296,288,28,20),
  label('count-label','0 個選択',16,176,288,34),
  action('all','全選択','All',16,108,140),action('clear','解除','Clear',164,108,140),
  label('status-label','配置編集で範囲を選択',16,12,288,82,19)
 ];
 // Keep the established output keys when replacing the old bottom bar.
 toolbar.children.find(n=>n.slot?.key==='pe-count-label').components[1].key='pe-count-label-text';
 toolbar.children.find(n=>n.slot?.key==='pe-status-label').components[1].key='pe-status-label-text';
 const publicPanel=node('pe-public-panel','公開範囲',[comp('pe-public-canvas','UIX.Canvas',{Size:[320,640]})],[backdrop('pe-public-backdrop'),label('public-title','<b>公開範囲</b>',16,579,220,40,26),action('public-close','×','CloseSub',254,574,50,48),
  action('public-all','全員に公開','PublicAll',16,500),action('public-gm','公開範囲を制限する','PublicRestricted',16,438),action('public-pl','GM    ON（固定）','',16,320,288,48),label('public-help','公開範囲',16,382,288,32,21)
 ],{position:[-0.35,0.4,-0.03],scale:[0.00065,0.00065,0.00065]});
 for(let i=1;i<=8;i++)publicPanel.children.push(toggle('pl'+i,'PC '+i,16+((i-1)%2)*148,250-Math.floor((i-1)/2)*62,140));
 publicPanel.children.find(n=>n.$with?.key==='pe-public-pl').components[1].fields.Enabled=false;
 astra.children[0].children.push(publicPanel);
 // GM state is driven by the original variable; UI mode actions write through its adapter.
 state.children.push(node('pe-ui-gm','GM restriction',[{key:'pe-gm-state',type:F+'ValueField<bool>',initialFields:{Value:false}},comp('pe-gm-adapter','ValueCopy<bool>',{Target:'$member:pe-gm-state.Value',WriteBack:true})]));
 state.children.push(node('pe-ui-color','Original color panel',[{key:'pe-color-visible',type:F+'ValueField<bool>',initialFields:{Value:false}},comp('pe-color-visible-copy','ValueCopy<bool>',{Source:'$member:pe-color-visible.Value',WriteBack:false})]));
 state.children.push(node('pe-ui-visible','Sidebar visibility',[comp('pe-ui-visible-copy','ValueCopy<bool>',{Target:'$slot-member:pe-toolbar.IsActive',WriteBack:false})]));
 state.children.push(node('pe-ui-public-visible','Public panel visibility',[{key:'pe-public-visible',type:F+'ValueField<bool>',initialFields:{Value:false}},comp('pe-public-visible-copy','ValueCopy<bool>',{Source:'$member:pe-public-visible.Value',Target:'$slot-member:pe-public-panel.IsActive',WriteBack:false})]));
 function decorate(n){for(const c of n.components||[]){if(c.type===F+'UIX.Text'){c.fields.Materials=[ref('pe-radial-text-material')];c.fields.Color=[1,1,1,1];c.fields.ParseRichText=true;if(c.fields.Content&&!c.fields.Content.includes('<b>'))c.fields.Content='<b>'+c.fields.Content+'</b>';}
  if(c.type===F+'UIX.Image'&&c.key.endsWith('-face'))c.fields.Tint=[0.13,0.17,0.16,1];
  if(c.type===F+'UIX.Text'&&(/(camera|grab|snap|pl[1-8]|follow|public)-label-text$/.test(c.key)||c.key==='pe-placement-help-text')){c.initialFields={Content:c.fields.Content};delete c.fields.Content;}
 }for(const child of n.children||[])decorate(child);}
 decorate(toolbar);decorate(publicPanel);
};
module.exports.bindings=function(manifest,src,drive){
 const b={EditingActive:src('$member:pe-out-Active.Value'),Root:src('$slot:pe-root'),Sidebar:src('$slot:pe-toolbar'),ColorVisible:drive('$member:pe-color-visible.Value'),PublicVisible:drive('$member:pe-public-visible.Value'),FollowLabel:drive('$member:pe-follow-label-text.Content'),FollowActive:drive('$member:pe-style-follow.Value'),PublicLabel:drive('$member:pe-public-label-text.Content'),PlacementHelp:drive('$member:pe-placement-help-text.Content'),ResetPlacement:src('$member:pe-placement-enabled.Value'),GM:src('$member:pe-gm-state.Value')};
 b.FollowCleanup=drive('$member:pe-follow-cleanup.DestroyTarget');
 b.BodyGrab=src('$member:pe-body-grab.Reference');
 for(let i=1;i<=8;i++)b['PL'+i]=src('$member:pe-pl'+i+'-state.Value');
 manifest.modules.push({name:'ui',dependsOn:['ui-style','core'],source:'PackerUI.pg',module:'PackerUI',bindings:b});
};
