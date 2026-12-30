const c=require('./color-layout.json');
module.exports={slot:{key:'pe-color-help',name:'Color setting help'},components:[
 {key:'pe-color-help-rect',type:'[FrooxEngine]FrooxEngine.UIX.RectTransform',fields:{AnchorMin:[0,0],AnchorMax:[1,1],OffsetMin:[c.padding,c.padding],OffsetMax:[-c.padding,-(c.padding+c.colorButtonHeight+c.actionRowHeight+2*c.gap)]}},
 {key:'pe-color-help-text',type:'[FrooxEngine]FrooxEngine.UIX.Text',fields:{Content:'保存すると、次に取り出したときに保存した色が自動で適用されます。\n読込を押すと、保存した色に変更できます。',Size:c.helpFontSize,LineHeight:c.helpLineHeight,HorizontalAlign:'Left',VerticalAlign:'Top',InteractionTarget:false,Font:'$component:pe-font-chain',Materials:['$component:pe-ui-text-material']}},
 {key:'pe-color-help-color',type:'[FrooxEngine]FrooxEngine.ValueCopy<colorX>',fields:{Source:'$member:pe-style-body-ink.Value',Target:'$member:pe-color-help-text.Color',WriteBack:false}}
]};
