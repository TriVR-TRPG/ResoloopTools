const c=require('./color-layout.json');
module.exports={slot:{key:'pe-color-help',name:'Color setting help'},components:[
 {key:'pe-color-help-theme',type:'[FrooxEngine]FrooxEngine.DynamicValueVariableDriver<colorX>',fields:{
  VariableName:'TRPGItemPacker/State.PanelColor.TextMain',Target:'$member:pe-color-help-text.Color'}},
 {key:'pe-color-help-rect',type:'[FrooxEngine]FrooxEngine.UIX.RectTransform',fields:{AnchorMin:[0,0],AnchorMax:[1,1],OffsetMin:[0,0],OffsetMax:[0,0]}},
 {key:'pe-color-help-text',type:'[FrooxEngine]FrooxEngine.UIX.Text',fields:{Content:'保存すると、次に取り出したときに保存した色が自動で適用されます。\n読込を押すと、保存した色に変更できます。',Size:c.helpFontSize,LineHeight:c.helpLineHeight,HorizontalAlign:'Left',VerticalAlign:'Top',InteractionTarget:false,Font:'$component:pe-font-chain',Materials:['$component:pe-ui-text-material']}}
]};
