// PlatformColorPalette.Neutrals, sRGB. Only seed the editable Config values.
const ink={
  DarkInk:[0x11/255,0x15/255,0x1d/255,1],
  LightInk:[0xe1/255,0xe1/255,0xe0/255,1]
};

// The button applies hover and press feedback to its own BaseColor.
function driver(ColorDrive) {
  return {ColorDrive,TintColorMode:'Additive',NormalColor:[0,0,0,0],
    HighlightColor:[-0.08,0.08,0.22,0],PressColor:[-0.24,0.01,0.12,0],
    DisabledColor:[0.45,0.45,0.45,0.65]};
}

function checkbox(comp,key,TargetState) {
  return comp(key+'-action','UIX.Checkbox',{TargetState,CheckVisual:'$member:'+key+'-visual-state.Value'});
}

// Standalone Flux manifests can only drive component members. The full
// record connects these outputs directly to their destination slot fields.
function slotOutput(comp,key,type,target) {
  return [
    comp(key,'ValueField<'+type+'>'),
    comp(key+'-driver','ValueDriver<'+type+'>',{
      ValueSource:'$member:'+key+'.Value',DriveTarget:'$slot-member:'+target
    })
  ];
}

function configure({root,assets,node,comp,ref,logo}) {
  assets.children.push(node('pe-logo-material-slot','trivrLogo material',[
    comp('pe-logo-material','UI_UnlitMaterial',{Sidedness:'Back',ZWrite:'Off',ZTest:'LessOrEqual',
      AlphaClip:true,AlphaCutoff:0.01,OffsetFactor:-1,OffsetUnits:-16,RenderQueue:3010})
  ]));
  assets.children.push(node('pe-logo','trivrLogo',[
    comp('pe-logo-texture','StaticTexture2D',{URL:logo.url}),
    comp('pe-logo-sprite','SpriteProvider',{Texture:ref('pe-logo-texture')})
  ]));
  function visit(n) {
    if (n.$recipe==='button') {
      const {key,rect}=n.$with;
      const id='uix-button--'+key;
      const face=n.components.find(c=>c.key===key+'-face'||c.key===key+'-arc');
      const color=face.key.endsWith('-arc')?'FillColor':'Tint';
      const fields={SendSlotEvents:true,ColorDrivers:[driver('$member:'+face.key+'.'+color)]};
      if (face.fields[color]) {
        fields.BaseColor=face.fields[color];
        delete face.fields[color];
      }
      n.slot={...n.slot,key:id,name:id};
      n.components.unshift(comp(id+'-rect','UIX.RectTransform',rect),comp(id+'-button','UIX.Button',fields));
      delete n.$recipe;
      delete n.$with;
    }
    if (n.slot.name==='Rear cover') {
      const key=n.slot.key+'-logo';
      n.children.push(node(key,'trivrLogo',[
        comp(key+'-rect','UIX.RectTransform',logo.rect),
        comp(key+'-image','UIX.Image',{Sprite:ref('pe-logo-sprite'),Material:ref('pe-logo-material'),...logo.image})
      ]));
    }
    for (const child of n.children||[]) visit(child);
  }
  visit(root);
}
module.exports={configure,driver,checkbox,slotOutput,ink};
