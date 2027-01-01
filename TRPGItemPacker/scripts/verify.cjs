const assert = require('node:assert/strict');
const fs = require('node:fs');
const crypto = require('node:crypto');
const path = require('node:path');
const {prepare,variable} = require('./prepare.cjs');
const {layout,verifyButtonPresentation,verifyCheckboxBindings,verifyButtonImpulses,verifyDynamicBindings,verifyEditorLists} = require('./world.cjs');
const plan = require('../build/plan.json');
const tree = require('../build/tree.json');
const manifest = require('../flux/packer-editor/live.json');
const ids = new Set(), references = [], icons = new Set();
const uuid = /^[a-f\d]{8}-(?:[a-f\d]{4}-){3}[a-f\d]{12}$/i;
function check(node) {
  if (!node || typeof node !== 'object') return;
  for (const [key,value] of Object.entries(node)) {
    if (typeof value !== 'string') { check(value); continue; }
    if (value.startsWith('@packdb:///')) icons.add(value.slice(11));
    if (!uuid.test(value)) continue;
    if (key==='ID' || key.endsWith('-ID') || key==='ParentReference') {
      assert(!ids.has(value),'Duplicate ID '+value);
      ids.add(value);
    } else references.push(value);
  }
}
check(tree);
for (const ref of references) assert(ids.has(ref),'Unresolved ID '+ref);
for(const asset of Object.values(require('../content/packer-editor/live.json').assets)){
  const data=fs.readFileSync('content/packer-editor/'+asset.source);
  assert(icons.has(crypto.createHash('sha256').update(data).digest('hex')),asset.source);
}
function child(slot,name) {
  const hits=slot.Children.filter(n=>n.Name.Data===name);
  assert.equal(hits.length,1,name);
  return hits[0];
}
const item=child(tree.Object,plan.itemName);
assert(!item.Children.some(s=>['Astra','State','SettingUI','CV','Flux','NameDriver','NoGMAlert - Parent'].includes(s.Name.Data)));
for(const type of ['ObjectRoot','AI_GeneratedContent'])
  assert.equal(item.Components.Data.filter(c=>tree.Types[c.Type].endsWith('.'+type)).length,1,type);
verifyDynamicBindings(item,tree.Types);
const component=(slot,type)=>slot.Components.Data.find(c=>tree.Types[c.Type].endsWith('.'+type)).Data;
function verifyTitleEditor() {
  const dv=child(item,'DV');
  const fullName=child(dv,'State.NameFullText');
  const format=component(fullName,'MultiValueTextFormatDriver');
  assert.equal(format.Text.Data,component(fullName,'DynamicValueVariable<string>').Value.ID);
  assert.deepEqual(format.Sources.Data.map(v=>v.Data),
    ['Static.ToolName','Static.Version'].map(n=>component(child(dv,n),'DynamicValueVariable<string>').Value.ID));
  const title=child(child(child(item,'Panel'),'OpenPanel'),'Title');
  const editor=component(title,'TextEditor');
  assert.equal(component(title,'TouchableTextField').TextEditor.Data,editor.ID);
  assert.equal(editor.Text.Data,component(title,'TextRenderer').ID);
  assert.equal(editor.Undo.Data,true);
}
verifyTitleEditor();
const dv=child(item,'DV');
for(const slot of dv.Children){
  const providers=slot.Components.Data.filter(c=>variable.test(tree.Types[c.Type].replace('[FrooxEngine]FrooxEngine.','')));
  assert.equal(providers.length,1,slot.Name.Data);
  assert.equal(providers[0].Data.VariableName.Data,'TRPGItemPacker/'+slot.Name.Data);
}
if(plan.version.endsWith('-dev')) assert.equal(plan.publishedAt,'');
else assert.equal(new Date(plan.publishedAt).toISOString(),plan.publishedAt);
for(const [key,value] of Object.entries({ToolName:'TRPGItemPacker',Version:plan.version,PublishedAt:plan.publishedAt})){
  const field=component(child(dv,'Static.'+key),'DynamicValueVariable<string>');
  assert.equal(field.VariableName.Data,'TRPGItemPacker/Static.'+key);
  assert.equal(field.Value.Data,value);
}
const ui=child(item,'UI');
const back=child(child(child(ui,'操作パネル'),'Backdrop'),'Rear cover');
const logo=child(back,'trivrLogo'), image=component(logo,'UIX.Image');
const provider=child(child(item,'Assets'),'trivrLogo');
assert.equal(component(provider,'StaticTexture2D').URL.Data,'@'+plan.logo.url);
assert.equal(image.Sprite.Data,component(provider,'SpriteProvider').ID);
const logoMaterial=component(child(child(item,'Assets'),'trivrLogo material'),'UI_UnlitMaterial');
assert.equal(image.Material.Data,logoMaterial.ID);
assert.equal(logoMaterial.Sidedness.Data,'Back');
assert.equal(logoMaterial.ZWrite.Data,'Off');
assert.equal(logoMaterial.ZTest.Data,'LessOrEqual');
assert(logoMaterial.OffsetUnits.Data<0 && logoMaterial.RenderQueue.Data>3000);
assert(!item.Children.some(s=>s.Name.Data==='TRPGItemPacker by hamadori V0.1 - Child'));
assert(!ui.Children.some(s=>s.Name.Data==='Selection input'));
const quad=child(child(child(child(item,'Panel'),'OpenPanel'),'Surface'),'Quad');
const touch=component(quad,'TouchButton');
assert(component(quad,'MeshCollider') && component(quad,'GrabbableReceiverSurface'));
assert.equal(touch.Enabled.Data,false);
for(const [k,v] of Object.entries(plan.logo.image)) assert.equal(image[k].Data,v);
for(const [k,v] of Object.entries(plan.logo.rect)) assert.deepEqual(component(logo,'UIX.RectTransform')[k].Data,v);
const system=child(item,'System');
const publicControls=child(child(ui,'公開範囲'),'Controls');
const audience=child(publicControls,'Audience');
const plGrid=child(audience,'PL grid');
for(let i=1;i<=8;i++) {
  const label=child(child(plGrid,'uix-button--pe-pl'+i),'pe-pl'+i+'-label');
  const toggle=component(label,'BooleanValueDriver<string>');
  assert.equal(toggle.TrueValue.Data,'PL '+i+' ON');
  assert.equal(toggle.FalseValue.Data,'PL '+i+' OFF');
  assert.equal(component(label,'UIX.Text').Content.Data,toggle.State.Data?toggle.TrueValue.Data:toggle.FalseValue.Data);
}
assert(!system.Children.some(s=>['Driver.Sidebar','PackerUIStyle','PackerColorLayout'].includes(s.Name.Data)));
assert.deepEqual(publicControls.Children.map(s=>s.Name.Data),
  ['uix-button--pe-public-all','uix-button--pe-public-gm','Audience']);
const display=child(publicControls,'uix-button--pe-public-gm');
assert.equal(plan.canvases.length,4);
for(const {name,scale,size} of plan.canvases){
  const panel=child(ui,name);
  assert.deepEqual(scale,[0.001,0.001,0.001]);
  assert.deepEqual(panel.Scale.Data,scale,name);
  assert.deepEqual(component(panel,'UIX.Canvas').Size.Data,size,name);
}
for(const row of plan.rows) {
  const slot=row.location.reduce(child,ui);
  if(row.textSize)assert.equal(component(slot,'UIX.Text').Size.Data,row.textSize,row.location.join('/'));
  const expected='UIX.'+row.layoutType;
  for(const [type,fields] of [[expected,row.layout],['UIX.LayoutElement',row.metrics],['UIX.RectTransform',row.rect]]) {
    if(!fields) continue;
    const actual=component(slot,type);
    for(const [key,value] of Object.entries(fields)) {
      assert.deepEqual(actual[key].Data,value,row.location.join('/')+' '+key);
    }
  }
}
assert.equal(child(child(ui,'配置編集'),'Backdrop').OrderOffset.Data,-1000000000000);
const nativeColor=child(ui,'ColorSubMenu');
function partsIn(s,type) {
  const parts=s.Components.Data.filter(c=>tree.Types[c.Type].endsWith('.'+type)).map(c=>c.Data);
  return parts.concat(s.Children.flatMap(n=>partsIn(n,type)));
}
const assetsRoot=child(item,'Assets');
const fonts=child(assetsRoot,'Fonts');
assert.deepEqual(tree.Assets,[]);
const fontIds=partsIn(item,'StaticFont');
assert.equal(fontIds.length,6);
assert.equal(new Set(fontIds.map(f=>f.URL.Data)).size,6);
assert.equal(partsIn(item,'FontChain').length,1);
const uiFont=component(child(fonts,'UI font chain'),'FontChain');
const fontOrder=c=>[c.MainFont.Data,...c.FallbackFonts.Data.map(f=>f.Data)];
assert.deepEqual(fontOrder(uiFont),['main','fallback-1','fallback-2','fallback-3','fallback-4','fallback-5']
  .map(n=>component(child(fonts,n),'StaticFont').ID));
for(const text of partsIn(ui,'UIX.Text')) assert.equal(text.Font.Data,uiFont.ID);
for(const text of partsIn(item,'TextRenderer')) assert.equal(text.Font.Data,uiFont.ID);
for(const name of ['QuadCrossMaterial','CollapseToggle','SliderMaterial']) {
  const material=child(assetsRoot,name);
  assert.equal(component(material,'UnlitMaterial').Texture.Data,component(material,'StaticTexture2D').ID);
}
assert.equal(partsIn(ui,'UIX.Canvas').length,5);
assert.equal(partsIn(nativeColor,'UIX.Canvas').length,1);
assert.equal(partsIn(nativeColor,'BoxCollider').length,1);
assert.equal(partsIn(ui,'UIX.Button').length,28);
assert(!child(child(item,'GRSSystem'),'Visual').Children.some(s=>s.Name.Data==='TargetQuad'));
assert.equal(verifyCheckboxBindings(item,tree.Types),13);
assert(!ui.Children.some(s=>['ActiveControlSlot','ActiveDrive','Color panel rear cover'].includes(s.Name.Data)));
const sprites=child(child(item,'Assets'),'Sidebar icons');
const sprite=name=>component(child(sprites,name),'SpriteProvider');
for(const name of ['round-fill','round-border'])assert.equal(sprite(name).FixedSize.Data,15.6);
assert.equal(component(child(nativeColor,'Backdrop'),'UIX.Image').Sprite.Data,sprite('round-fill').ID);
function checkColorTransform(s) {
  assert.deepEqual(s.Rotation.Data,[0,0,0,1],s.Name.Data);
  if(s!==nativeColor) {
    assert.deepEqual(s.Position.Data,[0,0,0],s.Name.Data);
    assert.deepEqual(s.Scale.Data,[1,1,1],s.Name.Data);
    assert.equal(s.Active.Data,true,s.Name.Data);
  }
  s.Children.forEach(checkColorTransform);
}
checkColorTransform(nativeColor);
const colorControls=child(nativeColor,'Controls');
assert.deepEqual(colorControls.Children.map(s=>s.Name.Data),['ColorPicker','Color actions','Color setting help']);
assert.equal(component(colorControls,'UIX.VerticalLayout').VerticalAlign.Data,'Top');
const picker=child(colorControls,'ColorPicker');
assert.equal(partsIn(nativeColor,'ButtonEditColorX').length,1);
assert.equal(component(picker,'ButtonEditColorX').Target.Data,component(child(dv,'Config.PanelColor.Main'),'DynamicValueVariable<colorX>').Value.ID);
assert.equal(component(picker,'UIX.Button').SendSlotEvents.Data,true);
assert.equal(component(child(picker,'Text'),'UIX.Text').InteractionTarget.Data,false);
const colorActions=child(colorControls,'Color actions');
const colorEvents=system.Children.find(s=>s.Name.Data.includes('Func.CV_userUIColorReadWrite'));
// Both load paths use the local user's cloud variable and publish the result to this item.
const loadColors=system.Children.find(s=>s.Name.Data.includes('OnLoaded.WriteuserUIColor'));
function checkCloudColors(graph,prepared=false) {
  const [user]=partsIn(graph,'LocalUser');
  const [owner]=partsIn(graph,'UserUserID');
  assert.equal(owner.User.Data,user.ID);
  const paths=new Map(partsIn(graph,'ValueObjectInput<string>').map(c=>[c.ID,c.Value.Data]));
  const [read]=partsIn(graph,'ReadValueCloudVariable<colorX>');
  const [apply]=partsIn(graph,'WriteDynamicValueVariable<colorX>');
  assert.equal(read.OnDone.Data,apply.ID);
  assert.equal(apply.Value.Data,read.Value.ID);
  assert.equal(paths.get(apply.Path.Data),'TRPGItemPacker/Config.PanelColor.Main');
  const writes=partsIn(graph,'WriteValueCloudVariable<colorX>');
  assert.equal(writes.length,graph===colorEvents?1:0);
  if(graph===colorEvents){
    // The package reads a path. ResoLoop converts it to a direct DV input.
    const [current]=partsIn(graph,prepared?'DynamicVariableValueInput<colorX>':'ReadDynamicValueVariable<colorX>');
    const source=prepared
      ? partsIn(graph,'GlobalValue<string>').find(c=>c.ID===current.VariableName.Data).Value.Data
      : paths.get(current.Path.Data);
    assert.equal(source,'TRPGItemPacker/Config.PanelColor.Main');
    assert.equal(writes[0].Value.Data,current.Value.ID);
  }
  for(const node of [read,...writes]){
    assert.equal(node.VariableOwnerId.Data,owner.ID);
    assert.equal(paths.get(node.Path.Data),'G-1Nc5BgekFJQ.userUIColor');
  }
}
checkCloudColors(colorEvents);
checkCloudColors(loadColors);
const connectedButtons=partsIn(colorEvents,'GlobalReference<[FrooxEngine]FrooxEngine.IButton>');
assert.deepEqual(connectedButtons.map(b=>b.Reference.Data).sort(),
  ['CVRead','CVWrite'].map(name=>component(child(colorActions,name),'UIX.Button').ID).sort());
for(const button of colorActions.Children) {
  const m=component(button,'UIX.LayoutElement');
  assert.equal(m.FlexibleWidth.Data,1);
  assert.equal(m.FlexibleHeight.Data,-1,'Color actions must leave room for help text');
}
const gmRow=child(audience,'pe-public-fixed');
const shield=component(child(gmRow,'Icon'),'UIX.Image');
const gmLabel=component(child(gmRow,'pe-public-fixed-label'),'UIX.Text');
const gmFace=component(gmRow,'UIX.Image');
assert.equal(gmRow.Components.Data.length,4);
assert(component(gmRow,'UIX.LayoutElement'));
assert(component(gmRow,'UIX.RectTransform'));
assert.equal(gmFace.InteractionTarget.Data,false);
assert.deepEqual(gmLabel.Color.Data,shield.Tint.Data);
assert.equal(gmFace.Sprite.Data,component(child(child(child(item,'Assets'),'Sidebar icons'),'round-fill'),'SpriteProvider').ID);
assert.equal(gmFace.NineSliceSizing.Data,'FixedSize');
assert.equal(gmRow.Children.length,2);
assert.equal(shield.InteractionTarget.Data,false);
assert.equal(gmLabel.InteractionTarget.Data,false);
assert.equal(shield.Sprite.Data,component(child(child(child(item,'Assets'),'Sidebar icons'),'shield'),'SpriteProvider').ID);
assert.equal(gmLabel.Content.Data,'GM    ON（固定）');
assert(!ui.Children.some(s=>s.Name.Data==='Theme'));
const themeTargets=new Map();
function checkTheme(slot) {
  const parts=slot.Components.Data;
  for(const c of parts.filter(c=>tree.Types[c.Type].endsWith('.DynamicValueVariableDriver<colorX>'))) {
    const path=c.Data.VariableName.Data;
    if(!/^TRPGItemPacker\/(Config|State)\.PanelColor\./.test(path))continue;
    const target=c.Data.Target.Data;
    assert(parts.some(p=>Object.values(p.Data).some(f=>f?.ID===target)),'Non-local color drive on '+slot.Name.Data);
    assert(!themeTargets.has(target),'Duplicate color drive on '+slot.Name.Data);
    themeTargets.set(target,path);
  }
  slot.Children.forEach(checkTheme);
}
checkTheme(ui);
for(const {name} of plan.canvases) {
  const front=child(child(ui,name),'Backdrop');
  for(const side of [front,child(front,'Rear cover')]) {
    assert.equal(themeTargets.get(component(side,'UIX.Image').Tint.ID),'TRPGItemPacker/Config.PanelColor.Main',name);
  }
}
assert.deepEqual(gmFace.Tint.Data,[...plan.ink.DarkInk,'sRGB']);
assert.deepEqual(gmLabel.Color.Data,component(child(display,'pe-public-gm-label'),'BooleanValueDriver<colorX>').TrueValue.Data);
const hand=child(child(child(item,'Assets'),'Sidebar icons'),'hand');
const grabTexture=component(hand,'StaticTexture2D');
const grabSprite=component(hand,'SpriteProvider');
assert.equal(grabTexture.URL.Data,'@'+require('../../shared/images.json').icons.grab);
assert.equal(grabSprite.Texture.Data,grabTexture.ID);
const controls=child(child(ui,'操作パネル'),'Controls');
const grabButton=child(child(controls,'Panel actions'),'uix-button--pe-grab');
assert.equal(component(child(grabButton,'Icon'),'UIX.Image').Sprite.Data,grabSprite.ID);
const pin=child(sprites,'pin');
const pinTexture=component(pin,'StaticTexture2D');
assert.equal(pinTexture.URL.Data,'@'+require('../../shared/images.json').icons.pin);
assert.equal(sprite('pin').Texture.Data,pinTexture.ID);
const followButton=child(child(controls,'Panel actions'),'uix-button--pe-follow');
assert.equal(component(child(followButton,'Icon'),'UIX.Image').Sprite.Data,sprite('pin').ID);
const receive=child(child(child(item,'Assets'),'Sidebar icons'),'receive');
const receiveButton=child(child(controls,'Panel actions'),'uix-button--pe-receivable');
assert.equal(component(child(receiveButton,'Icon'),'UIX.Image').Sprite.Data,component(receive,'SpriteProvider').ID);
for(const target of [shield.Tint.ID,gmLabel.Color.ID])assert(!themeTargets.has(target));
verifyButtonImpulses(ui,system.ID,tree.Types);
assert(!system.Children.some(s=>s.Name.Data==='UI settings'));
const receiveLabel=child(receiveButton,'pe-receivable-label');
const receiveDriver=component(receiveLabel,'BooleanValueDriver<string>');
assert.equal(receiveDriver.TrueValue.Data,'Receive ON');
assert.equal(receiveDriver.FalseValue.Data,'Receive OFF');
assert.equal(component(receiveLabel,'UIX.Text').Content.Data,'Receive ON');
assert.equal(ui.Active.Data,true);
assert(!references.includes(ui.Active.ID),'The controls must not disable the warning parent');
const visuals=verifyButtonPresentation(ui,tree.Types);
function visualStates(key) {
  const button=visuals.get(key);
  return [button,child(button,'pe-'+key+'-label')].map(s=>component(s,'BooleanValueDriver<colorX>').State.ID);
}
function directDisplay(module,port,slot,targets) {
  const driver=component(slot,'ValueMultiDriver<bool>');
  const output=child(child(module==='PackerUIStyle'?ui:system,module),'Output:'+port);
  assert.equal(output.Components.Data[1].Data.Drive.Data,driver.Value.ID,port);
  assert.deepEqual(driver.Drives.Data.map(e=>e.Data).sort(),targets.sort(),port);
}
const colorButton=child(child(controls,'Appearance'),'uix-button--pe-color');
const publicButton=child(controls,'uix-button--pe-public');
const editButton=child(controls,'uix-button--pe-edit-open');
directDisplay('PackerUI','ColorVisible',colorButton,[
  nativeColor.Active.ID,child(colorButton,'Link to color').Active.ID,...visualStates('color')]);
directDisplay('PackerUI','PublicVisible',publicButton,[
  child(ui,'公開範囲').Active.ID,child(publicButton,'Link to public').Active.ID,...visualStates('public')]);
directDisplay('PackerUI','EditVisible',child(editButton,'Submenu arrow'),[child(ui,'配置編集').Active.ID,child(editButton,'Link to edit').Active.ID]);
directDisplay('PackerUI','FollowActive',visuals.get('follow'),visualStates('follow'));
directDisplay('PackerUIStyle','PublicAll',visuals.get('public-all'),visualStates('public-all'));
directDisplay('PackerUIStyle','PublicGM',display,[...visualStates('public-gm'),audience.Active.ID,
  ...plGrid.Children.flatMap(s=>['UIX.Button','UIX.Checkbox'].map(t=>component(s,t).Enabled.ID))]);
const styleGraph=child(ui,'PackerUIStyle');
function settingInput(graph,slot,key,type){
  const input=child(graph,slot),path=component(input,'GlobalValue<string>');
  const variable=component(child(dv,key),'DynamicValueVariable<'+type+'>');
  const node=component(input,'DynamicVariableValueInput<'+type+'>');
  assert.equal(node.VariableName.Data,path.ID,slot);
  assert.equal(path.Value.Data,'TRPGItemPacker/'+key,slot);
  assert.equal(variable.VariableName.Data,path.Value.Data,key);
  return node.Value.ID;
}
assert.deepEqual(dv.Children.map(s=>s.Name.Data).filter(n=>n.startsWith('Config.')).sort(),
  ['Config.PanelColor.Main','Config.UI.DarkInk','Config.UI.LightInk']);
for(const key of ['DarkInk','LightInk']){
  settingInput(styleGraph,key,'Config.UI.'+key,'colorX');
  const ink=component(child(dv,'Config.UI.'+key),'DynamicValueVariable<colorX>');
  assert.deepEqual(ink.Value.Data,[...plan.ink[key],'sRGB'],key);
}
settingInput(styleGraph,'Main','Config.PanelColor.Main','colorX');
assert(!dv.Children.some(s=>/^State\.PanelColor\.(Main|BG|BodyInk|LineInk|OnlyChroma|OffFace|OnFace)$/.test(s.Name.Data)||s.Name.Data.startsWith('State.UI.')));
const themePaths=new Map(partsIn(styleGraph,'ValueObjectInput<string>').map(c=>[c.ID,c.Value.Data]));
const writes=partsIn(styleGraph,'WriteDynamicValueVariable<colorX>').map(c=>themePaths.get(c.Path.Data));
const foreground='TRPGItemPacker/State.PanelColor.TextMain';
const textVariable=component(child(dv,'State.PanelColor.TextMain'),'DynamicValueVariable<colorX>');
assert.equal(textVariable.VariableName.Data,foreground);
assert.deepEqual(writes,[foreground]);
assert.equal([...themeTargets.values()].filter(p=>p===foreground).length,12);
assert.equal(partsIn(styleGraph,'FireOnValueChange<colorX>').length,3);
const textValue=textVariable.Value;
assert(!partsIn(item,'FieldDriveBase<colorX>+Proxy').some(d=>d.Drive.Data===textValue.ID),'Competing text color drive');
const textColor=child(assetsRoot,'TextColor');
const textMaterial=component(textColor,'TextUnlitMaterial');
assert.equal(textMaterial.BlendMode.Data,'Alpha');
const textDrives=partsIn(textColor,'DynamicValueVariableDriver<colorX>');
assert.equal(textDrives.find(d=>d.Target.Data===textMaterial.TintColor.ID).VariableName.Data,foreground);
assert.equal(textDrives.find(d=>d.Target.Data===textMaterial.OutlineColor.ID).VariableName.Data,'TRPGItemPacker/State.PanelColor.TextOutline');
assert.equal(component(child(ui,'NoGMAlert'),'TextRenderer').Materials.Data[0].Data,textMaterial.ID);
const titleColor=child(assetsRoot,'TitleColor');
const titleMaterial=component(titleColor,'TextUnlitMaterial');
assert.equal(titleMaterial.BlendMode.Data,'Additive');
assert.deepEqual(partsIn(titleColor,'DynamicValueVariableDriver<colorX>').map(d=>[d.Target.Data,d.VariableName.Data]),
  [[titleMaterial.OutlineColor.ID,'TRPGItemPacker/State.PanelColor.TextOutline']]);
for(const mode of ['OpenPanel','ClosePanel']){
  const title=component(child(child(child(item,'Panel'),mode),'Title'),'TextRenderer');
  assert.equal(title.NullText.Data,plan.itemName);
  assert.equal(title.Materials.Data[0].Data,titleMaterial.ID);
}
const colorGraph=child(system,'UIColorList').Children.find(s=>s.Name.Data.includes('>Drive.UIColors<'));
function tintSource(material,type) {
  const drives=colorGraph.Children.filter(s=>
    partsIn(s,'FieldDriveBase<colorX>+Proxy').some(p=>p.Drive.Data===material.TintColor.ID));
  assert.equal(drives.length,1,type+' material tint drive');
  const source=component(drives[0],'ValueFieldDrive<colorX>').Value.Data;
  const node=partsIn(colorGraph,type).find(c=>c.ID===source);
  assert(node,'Missing '+type+' for material tint');
  return node;
}
const titleTint=tintSource(titleMaterial,'Mul_ColorX_Float');
assert(partsIn(colorGraph,'HSV_ToColorX').some(c=>c.ID===titleTint.A.Data));
assert.equal(partsIn(colorGraph,'ValueInput<float>').find(c=>c.ID===titleTint.B.Data).Value.Data,0.5);
const gridSlot=child(assetsRoot,'QuadCrossMaterial');
assert.equal(partsIn(gridSlot,'DynamicValueVariableDriver<colorX>').length,0);
const gridTint=tintSource(component(gridSlot,'UnlitMaterial'),'ColorXSetAlpha');
assert.equal(gridTint.Color.Data,titleTint.A.Data);
assert.equal(partsIn(colorGraph,'ValueInput<float>').find(c=>c.ID===gridTint.Value.Data).Value.Data,Math.fround(0.26));
const dividerMaterial=component(child(assetsRoot,'Dividers'),'UI_UnlitMaterial');
assert.deepEqual(dividerMaterial.Tint.Data,[1,1,1,Math.fround(0.22),'sRGB']);
const dividers=controls.Children.filter(s=>s.Name.Data.startsWith('Divider '));
assert.equal(dividers.length,3);
for(const line of dividers){
  const image=component(line,'UIX.Image');
  assert.equal(image.Material.Data,dividerMaterial.ID);
  assert.equal(themeTargets.get(image.Tint.ID),foreground);
}
assert(!ui.Children.some(s=>s.Name.Data==='PackerColorLayout'));
function checkFixedPanels() {
  for(const {name,size,position} of plan.canvases.filter(c=>['ColorSubMenu','配置編集'].includes(c.name))) {
    const panel=child(ui,name);
    const field=component(panel,'UIX.Canvas').Size;
    assert.deepEqual(field.Data,size,name);
    assert.deepEqual(panel.Position.Data,position,name);
    assert(!references.includes(field.ID),'Unexpected reference to '+name+' Canvas.Size');
    assert(!references.includes(panel.Position.ID),'Unexpected reference to '+name+'.Position');
  }
}
checkFixedPanels();
const publicPanel=child(ui,'公開範囲');
assert.equal(child(styleGraph,'Output:PublicSize').Components.Data[1].Data.Drive.Data,component(publicPanel,'UIX.Canvas').Size.ID);
assert.equal(child(styleGraph,'Output:PublicPosition').Components.Data[1].Data.Drive.Data,publicPanel.Position.ID);
const styleNodes=new Map(styleGraph.Children.flatMap(s=>s.Components.Data.map(c=>[c.Data.ID,c.Data])));
const publicSize=component(child(styleGraph,'PublicSize'),'Pack_Float2');
const publicPosition=component(child(styleGraph,'PublicPosition'),'Pack_Float3');
assert.equal(styleNodes.get(publicSize.X.Data).Value.Data,component(publicPanel,'UIX.Canvas').Size.Data[0]);
assert.equal(styleNodes.get(publicPosition.X.Data).Value.Data,Math.fround(-0.35));
for(const [field,expanded,collapsed] of [[publicSize.Y,370,104],[publicPosition.Y,0.28595,0.41895]]) {
  const choice=styleNodes.get(field.Data);
  assert.equal(choice.Condition.Data,component(child(styleGraph,'PublicGM'),'DynamicVariableValueInput<bool>').Value.ID);
  assert.equal(styleNodes.get(choice.OnTrue.Data).Value.Data,Math.fround(expanded));
  assert.equal(styleNodes.get(choice.OnFalse.Data).Value.Data,Math.fround(collapsed));
}
const help=child(colorControls,'Color setting help');
assert.equal(themeTargets.get(component(help,'UIX.Text').Color.ID),foreground);
settingInput(child(system,'PackerUI'),'AnyPL','State.HasSelectedPL','bool');
settingInput(child(system,'PackerPlacementScale'),'ResetScale','State.ResetPlacement','bool');
settingInput(child(system,'PackerUI'),'ResetPlacement','State.ResetPlacement','bool');
const grab=component(item,'Grabbable');
for(const [button,field] of [[grabButton,grab.Enabled],[receiveButton,grab.Receivable]]) {
  assert.equal(component(button,'UIX.Checkbox').TargetState.Data,field.ID);
  const key=button.Name.Data.slice('uix-button--pe-'.length);
  const face=component(button,'BooleanValueDriver<colorX>');
  const control=component(button,'UIX.Button');
  assert.equal(face.TargetField.Data,control.BaseColor.ID,key+' theme');
  assert.equal(control.ColorDrivers.Data[0].ColorDrive.Data,component(button,'UIX.Image').Tint.ID,key+' background');
}
assert.equal(grab.ReparentOnRelease.Data,true);
const bodyGrab=component(system,'ReferenceField<[FrooxEngine]FrooxEngine.Grabbable>').Reference;
assert.equal(bodyGrab.Data,grab.ID);
assert(!system.Children.some(s=>s.Name.Data==='Driver.UI'));
for(const s of visuals.values()){
  assert(!s.Components.Data.some(c=>tree.Types[c.Type].includes('.ValueCopy<')),s.Name.Data);
}
const editActive=component(editButton,'ValueMultiDriver<bool>');
assert.deepEqual(editActive.Drives.Data.map(f=>f.Data).sort(),[...visualStates('edit-open'),touch.Enabled.ID].sort());
// A freshly compiled GlobalDriver fills its reference only when the graph runs.
const pointer=child(system,'PackerPointer');
const [source,reference]=child(pointer,'Input:[Elem]Surface').Components.Data.map(c=>c.Data);
assert.equal(reference.Reference.Data,touch.ID);
assert.equal(source.Source.Data,reference.ID);
const buttonInput=child(pointer,'Button').Components.Data[0].Data;
assert.equal(buttonInput.Input.Data,source.ID);
const [driver,proxy,buttonRef]=child(pointer,'GlobalDriver').Components.Data.map(c=>c.Data);
assert.equal(driver.Target.Data,buttonInput.ID);
assert.equal(proxy.Node.Data,driver.ID);
assert.equal(proxy.Drive.Data,buttonRef.Reference.ID);
assert.equal(component(child(pointer,'ButtonEvents'),'ButtonEvents').Button.Data,buttonRef.ID);
const panel=child(item,'Panel');
assert.equal(component(child(dv,'Static.NodesSlot'),'DynamicReferenceVariable<[FrooxEngine]FrooxEngine.Slot>').Reference.Data,child(panel,'Nodes').ID);
for(const name of ['PackerEditor','PackerHandle','PackerPointer','PackerPlacementScale']){
  const graph=child(system,name);
  assert.equal(component(child(graph,'Items'),'GlobalValue<string>').Value.Data,'TRPGItemPacker/Static.NodesSlot');
  assert.equal(partsIn(graph,'FindChildByName').length,name==='PackerEditor'?1:0,name);
}
const uiGraph=child(system,'PackerUI');
assert.equal(child(uiGraph,'Input:EditingActive').Components.Data[1].Data.Reference.Data,editActive.Value.ID);
assert.equal(child(uiGraph,'Input:BodyGrab').Components.Data[1].Data.Reference.Data,bodyGrab.ID);
const held=component(child(uiGraph,'Held'),'IsGrabbableGrabbed');
assert(!uiGraph.Children.some(s=>s.Components.Data.some(c=>/\.Actions\.(Local)?Update$/.test(tree.Types[c.Type]))));
const templates=child(system,'Templates');
const template=child(templates,'Follow template'),vp=component(template,'VirtualParent');
assert.equal(templates.Active.Data,false);
assert.equal(template.Active.Data,true);
assert(component(template,'DestroyWithoutChildren'));
const cleanup=component(system,'DestroyProxy');
assert.equal(cleanup.DestroyTarget.Data,null);
assert.equal(child(uiGraph,'Output:FollowCleanup').Components.Data[1].Data.Drive.Data,cleanup.DestroyTarget.ID);
for (const [target,k] of [['_targetPos','Position'],['_targetRot','Rotation'],['_targetScl','Scale']]) {
  assert.equal(vp[target].Data,template[k].ID);
}
const followDV=child(template,'DV');
assert.equal(component(followDV,'DestroyProxy').DestroyTarget.Data,vp.ID);
assert.equal(child(followDV,'State.Anchor').Components.Data[0].Data.TargetReference.Data,vp.OverrideParent.ID);
assert.equal(child(followDV,'Static.Owner').Components.Data[0].Data.Reference.Data,system.ID);
assert.equal(child(followDV,'Static.Cleanup').Components.Data[0].Data.Reference.Data,followDV.ID);
// Shared editing must work without a user reference between gestures.
const editor=child(system,'PackerEditor');
verifyEditorLists(dv,editor,tree.Types);
const frame=child(ui,'Selection rectangle');
const warning=child(ui,'NoGMAlert');
assert(!ui.Children.some(s=>s.Name.Data==='NoConfigAlert'));
assert.match(component(warning,'TextRenderer').Text.Data,/PlayerConfigでGMを設定してください$/);
assert.deepEqual(warning.Position.Data,[0,-0.0765,0]);
for(const [port,field] of Object.entries({
  Visible:child(ui,'操作パネル').Active,Active:editActive.Value,
  NoGMAlert:warning.Active,
  FrameVisible:frame.Active,FramePosition:frame.Position,FrameScale:frame.Scale,MenuVisible:child(ui,'Selection radial menu').Active
}))assert.equal(child(editor,'Output:'+port).Components.Data[1].Data.Drive.Data,field.ID,port);
const editorParts=editor.Children.flatMap(s=>s.Components.Data);
const nodes=new Map(editorParts.map(c=>[c.Data.ID,c.Data]));
const editorTypes=new Map(editorParts.map(c=>[c.Data.ID,tree.Types[c.Type]]));
const node=name=>child(editor,name).Components.Data[0].Data;
// The only frame update is the held grip. Selection tracking runs on a
// separate, gated timer. Neither one should tick without an assigned user.
const handleGraph=child(system,'PackerHandle');
for (const [graph,kind] of [[handleGraph,'Update'],[editor,'SecondsTimer']]){
  const tick=component(child(graph,kind),kind);
  assert.deepEqual(partsIn(system,kind).map(c=>c.ID),[tick.ID]);
  const skip=component(child(graph,kind),'GlobalValue<bool>');
  assert.equal(tick.SkipIfNull.Data,skip.ID);
  assert.equal(skip.Value.Data,true);
}
assert.equal(partsIn(system,'LocalUpdate').length,0);
const timer=node('SecondsTimer');
assert.equal(nodes.get(timer.Interval.Data).Value.Data,Math.fround(0.2));
assert.equal(nodes.get(timer.OnUpdate.Data).Condition.Data,node('Dragging').ID);
assert.equal(partsIn(editor,'ComputeBoundingBox').length,1);
const recordPositions=component(child(editor,'RecordPositions'),'CreateUndoBatch');
assert.equal([...nodes.values()].filter(n=>n.Calls?.Data[0]?.Data===recordPositions.ID).length,2,
  'Move and align must both start by recording native Undo');
const undoStep=component(child(editor,'CreateTransformUndoStep'),'CreateTransformUndoStep');
assert.equal(undoStep.Target.Data,node('TargetItem').ID);
for(const key of ['SaveParent','SavePosition','SaveRotation','SaveScale'])
  assert.equal(nodes.get(undoStep[key].Data).Value.Data,key==='SavePosition',key);
// A missing GM may show the alert, but cannot enable the toolbar or settings.
const visible=component(child(editor,'Visible'),'Operators.AND_Bool');
assert.equal(component(child(editor,'Output:Visible'),'ValueFieldDrive<bool>').Value.Data,visible.ID);
const panelOpen=nodes.get(visible.B.Data);
assert(editorTypes.get(panelOpen.ID).endsWith('.AND_Bool'));
for(const [input,slot] of [[panelOpen.A,'Panel'],[panelOpen.B,'OpenPanel']]) {
  assert(editorTypes.get(input.Data).endsWith('.GetSlotActive'));
  assert.equal(nodes.get(input.Data).Instance.Data,node(slot).ID);
}
const alert=component(child(editor,'NoGMAlert'),'Operators.AND_Bool');
assert.equal(component(child(editor,'Output:NoGMAlert'),'ValueFieldDrive<bool>').Value.Data,alert.ID);
assert.equal(alert.A.Data,settingInput(editor,'Restricted','State.CanViewOnlyGM','bool'));
const gmStatus=component(child(editor,'GMStatus'),'DynamicVariableValueInput<bool>');
const gmPath=component(child(editor,'GMStatus'),'GlobalValue<string>');
assert.equal(gmStatus.VariableName.Data,gmPath.ID);
assert.equal(gmPath.Value.Data,'World/TRPG.IsGM.Any');
const noAudience=nodes.get(alert.B.Data);
assert(editorTypes.get(noAudience.ID).endsWith('.AND_Bool'));
function checkNegation(input,source) {
  const equals=nodes.get(input.Data);
  assert(editorTypes.get(equals.ID).endsWith('.ValueEquals<bool>'));
  assert.equal(equals.A.Data,source);
  assert.equal(nodes.get(equals.B.Data).Value.Data,false);
}
checkNegation(noAudience.A,settingInput(editor,'AnyPL','State.HasSelectedPL','bool'));
checkNegation(noAudience.B,gmStatus.Value.ID);
const canEdit=node('CanEdit');
assert.equal(canEdit.A.Data,node('Editing').ID);
assert.equal(canEdit.B.Data,visible.ID);
assert.equal(node('HandleEnabled').A.Data,canEdit.ID);
// Move and align must refresh the operator's selection before using bounds.
const refresh=node('RefreshSelection');
assert.equal(node('Align').Calls.Data[0].Data,refresh.ID);
assert.equal([...nodes.values()].filter(n=>n.Calls?.Data[0]?.Data===refresh.ID).length,2);
const activeChecks=editorParts
  .filter(c=>tree.Types[c.Type].endsWith('.GetSlotActive')).map(c=>c.Data.Instance.Data);
for (const name of ['Candidate','TargetItem','Moved']) {
  assert(activeChecks.includes(node(name).ID),'Missing active check for '+name);
}
// A stationary sample still prunes the move snapshot. Only the position
// write on the valid branch may depend on a change in the pointer position.
const moveIf=[...nodes.values()].find(n=>n.Condition?.Data===node('Changed').ID &&
  nodes.get(n.OnTrue?.Data)?.Instance?.Data===node('Moved').ID);
assert(moveIf && [...nodes.values()].some(n=>n.OnTrue?.Data===moveIf.ID && n.OnFalse?.Data),
  'Check drag membership before filtering stationary samples');
const actions=new Set(['All','Clear','Move','Horizontal','Vertical','Grid'].map(k=>'Packer/'+k));
for (const receiver of nodes.values()) {
  const tag=nodes.get(receiver.Tag?.Data)?.Value?.Data;
  assert.notEqual(tag,'Packer/Undo','Test rollback should not ship');
  if (!actions.delete(tag)) continue;
  const condition=nodes.get(nodes.get(receiver.OnTriggered.Data).Condition.Data);
  assert(condition===canEdit || condition.A.Data===canEdit.ID,tag);
}
assert.equal(actions.size,0,'Missing shared controls: '+[...actions]);
const uiNodes=new Map(uiGraph.Children.flatMap(s=>s.Components.Data.map(c=>[c.Data.ID,c.Data])));
assert([...uiNodes.values()].some(n=>n.Value?.Data==='公開範囲\nGM＋指定PL'));
const systemInput=child(uiGraph,'Input:[Elem]Root').Components.Data[0].Data.ID;
const templateInput=child(uiGraph,'Input:[Elem]Template');
assert.equal(templateInput.Components.Data[1].Data.Reference.Data,template.ID);
assert.equal(component(child(uiGraph,'Copy'),'DuplicateSlot').Template.Data,templateInput.Components.Data[0].Data.ID);
const anchorWrites=partsIn(uiGraph,'WriteDynamicObjectVariable<[FrooxEngine]FrooxEngine.Slot>');
assert.deepEqual(anchorWrites.map(n=>n.Target.Data).sort(),
  ['Pending','FollowProxy'].map(name=>child(uiGraph,name).Components.Data[0].Data.ID).sort());
for(const write of anchorWrites) assert.equal(uiNodes.get(write.Path.Data).Value.Data,'PackerFollow/State.Anchor');
assert.equal(component(child(uiGraph,'Item'),'GetParentSlot').Instance.Data,systemInput);
// Both cleanup paths must target the DV reference remapped by DuplicateSlot.
const proxyDV=child(uiGraph,'ProxyDV').Components.Data[0].Data;
assert.equal(uiNodes.get(proxyDV.Path.Data).Value.Data,'PackerFollow/Static.Cleanup');
assert.equal(proxyDV.Source.Data,child(uiGraph,'FollowProxy').Components.Data[0].Data.ID);
const cleanupChoice=uiNodes.get(child(uiGraph,'FollowCleanup').Components.Data[0].Data.Input.Data);
const ownDV=component(child(uiGraph,'OwnDV'),'AND_Bool');
assert.equal(cleanupChoice.Condition.Data,ownDV.ID);
assert.equal(cleanupChoice.OnTrue.Data,proxyDV.Value.ID);
const destroy=component(child(uiGraph,'DestroySlot'),'DestroySlot');
assert.equal(destroy.Instance.Data,proxyDV.Value.ID);
assert([...uiNodes.values()].some(n=>n.Condition?.Data===ownDV.ID && n.OnTrue?.Data===destroy.ID));
const release=component(child(uiGraph,'ReleaseProxy'),'Sequence');
assert.equal(uiNodes.get(release.Calls.Data[0].Data).Condition.Data,component(child(uiGraph,'OwnProxy'),'AND_Bool').ID,
  'A nested item must still release its own VirtualParent');
const inCleanup=component(child(uiGraph,'InCleanup'),'AND_Bool');
assert.equal(inCleanup.A.Data,ownDV.ID);
assert.equal(uiNodes.get(inCleanup.B.Data).Other.Data,proxyDV.Value.ID);
const finish=component(child(uiGraph,'FinishStop'),'If');
assert.equal(uiNodes.get(finish.Condition.Data).B.Data,inCleanup.ID,'Move the item out before removing its DV');
const connected=component(child(uiGraph,'Connected'),'AND_Bool');
const keep=uiNodes.get(connected.B.Data);
const attachedAndActive=uiNodes.get(keep.A.Data);
assert.equal(attachedAndActive.A.Data,component(child(uiGraph,'Attached'),'AND_Bool').ID);
const active=component(child(uiGraph,'FollowActive'),'AND_Bool');
assert.equal(attachedAndActive.B.Data,active.ID);
assert.equal(keep.B.Data,held.ID,'Grab must keep the follow proxy alive');
assert.equal(component(child(uiGraph,'FireOnValueChange'),'FireOnValueChange<bool>').Value.Data,connected.ID);
// While held, OFF must change the requested state without deleting the return parent.
const stop=component(child(uiGraph,'StopFollow'),'If');
assert.equal(uiNodes.get(stop.Condition.Data).B.Data,held.ID);
const request=uiNodes.get(stop.OnTrue.Data);
assert.equal(request.Variable.Data,component(child(uiGraph,'StopRequested'),'DataModelValueFieldStore<bool>').ID);
assert.equal(uiNodes.get(request.Value.Data).Value.Data,true);
assert.equal(uiNodes.get(active.B.Data).A.Data,request.Variable.Data);
// A same-parent copy must leave the original proxy with its world pose intact.
const reset=component(child(uiGraph,'ResetFollow'),'If');
assert.equal(reset.Condition.Data,component(child(uiGraph,'ForeignProxy'),'AND_Bool').ID);
assert.equal(reset.OnFalse.Data,stop.ID);
const detach=uiNodes.get(reset.OnTrue.Data);
assert.equal(detach.Instance.Data,component(child(uiGraph,'Item'),'GetParentSlot').ID);
assert.equal(uiNodes.get(detach.NewParent.Data).Instance.Data,component(child(uiGraph,'Parent'),'GetParentSlot').ID);
assert.equal(uiNodes.get(detach.PreserveGlobalPosition.Data).Value.Data,true);
const editMenu=uiNodes.get(component(child(uiGraph,'EditVisible'),'Operators.AND_Bool').B.Data);
const menuSlot=child(uiGraph,'SubMenu');
const sharedMenu=component(menuSlot,'DataModelValueFieldStore<int>');
assert.equal(component(menuSlot,'DataModelValueFieldStore<int>+Store').Node.Data,sharedMenu.ID);
for(const [output,choice] of [['EditVisible',0],['ColorVisible',1],['PublicVisible',2]]) {
  const gate=component(child(uiGraph,output),'Operators.AND_Bool');
  assert.equal(gate.A.Data,component(child(uiGraph,'Valid'),'GetSlotActive').ID,output);
  const menuChoice=uiNodes.get((choice===0?editMenu:gate).B.Data);
  assert.equal(menuChoice.A.Data,sharedMenu.ID,output);
  assert.equal(uiNodes.get(menuChoice.B.Data).Value.Data,choice,output);
}
// All menu openers use the same synchronized choice. Switching away from
// editing must also take the normal Stop branch, including selection cleanup.
function onImpulse(graph,tag) {
  const receivers=[...graph.values()].filter(n=>n.OnTriggered && graph.get(n.Tag?.Data)?.Value?.Data===tag);
  assert.equal(receivers.length,1,tag);
  return graph.get(receivers[0].OnTriggered.Data);
}
const endEdit=onImpulse(nodes,'Packer/StopEdit');
assert.equal(endEdit.Condition.Data,node('Editing').ID);
assert.equal(endEdit.OnTrue.Data,onImpulse(nodes,'Packer/Edit').OnTrue.Data);
assert.equal(endEdit.OnFalse.Data,null);
assert(![...uiNodes.values()].some(n=>n.Value?.Data==='Packer/CloseSub'));
for(const [tag,choice] of [['EditPanel',0],['Color',1],['Public',2]]) {
  const write=onImpulse(uiNodes,'Packer/'+tag);
  assert.equal(write.Variable.Data,sharedMenu.ID,tag);
  const next=uiNodes.get(write.Value.Data);
  if(choice===0) assert.equal(next.Value.Data,0);
  else {
    const current=uiNodes.get(next.Condition.Data);
    assert.equal(current.A.Data,sharedMenu.ID);
    assert.equal(uiNodes.get(current.B.Data).Value.Data,choice);
    assert.equal(uiNodes.get(next.OnTrue.Data).Value.Data,0);
    assert.equal(uiNodes.get(next.OnFalse.Data).Value.Data,choice);
  }
  const trigger=uiNodes.get(write.OnWritten.Data);
  assert.equal(trigger.TargetHierarchy.Data,child(uiGraph,'Input:[Elem]Root').Components.Data[0].Data.ID);
  assert.equal(uiNodes.get(trigger.Tag.Data).Value.Data,choice===0?'Packer/Edit':'Packer/StopEdit');
}
const gmKey='TRPGItemPacker/State.CanViewOnlyGM';
for(const input of [child(uiGraph,'GM'),child(child(ui,'PackerUIStyle'),'PublicGM')]) {
  const name=component(input,'GlobalValue<string>');
  assert.equal(component(input,'DynamicVariableValueInput<bool>').VariableName.Data,name.ID);
  assert.equal(name.Value.Data,gmKey);
}
for(const [tag,value] of [['Packer/PublicAll',false],['Packer/PublicRestricted',true]]) {
  const write=onImpulse(uiNodes,tag);
  assert.equal(write.Target.Data,null);
  assert.equal(uiNodes.get(write.Path.Data).Value.Data,gmKey);
  assert.equal(uiNodes.get(write.Value.Data).Value.Data,value,tag);
}
assert(!system.Children.some(s=>s.Name.Data==='canView'));
assert(!dv.Children.some(s=>s.Name.Data.includes('Audience.PL.')));
assert.equal(component(child(uiGraph,'Valid'),'GetSlotActive').Instance.Data,
  child(uiGraph,'Input:[Elem]Sidebar').Components.Data[0].Data.ID);
const inputs=new Set();
for(const m of manifest.modules){
  const mod=child(m.module==='PackerUIStyle'?ui:system,m.module);
  const bound=[];
  for (const n of mod.Children){
    const match=/^(Input|Output):(?:\[.*?\])?(.+)$/.exec(n.Name.Data);
    if(!match) continue;
    const field=n.Components.Data[1].Data[match[1]==='Input'?'Reference':'Drive'];
    assert(ids.has(field.Data),'Unbound '+m.module+' '+match[2]);
    if(match[2]==='Root') assert.equal(field.Data,system.ID,m.module+' Root');
    bound.push(match[2]);
    inputs.add(m.module+'.'+match[2]);
  }
  assert.deepEqual(bound.sort(),Object.keys(m.bindings).sort(),m.module);
}
const bridge=child(child(system,'PackerPanelRefresh'),'DynamicImpulseReceiver');
const grip=system.Children.find(s=>s.Name.Data.includes('>GripSnap<'));
const resize=component(child(grip,'If'),'If');
const guard=component(child(grip,'Skip empty bounds'),'If');
assert.equal(bridge.Components.Data[0].Data.OnTriggered.Data,resize.ID);
assert.equal(component(child(grip,'Sequence'),'Sequence').Calls.Data[0].Data,resize.ID);
assert.equal(resize.OnTrue.Data,guard.ID);
assert.equal(guard.Condition.Data,component(child(grip,'BoundingBoxProperties'),'BoundingBoxProperties').Empty.ID);
assert.equal(guard.OnTrue.Data,null);
const writer=component(child(grip,'WriteDynamicValueVariable`1'),'WriteDynamicValueVariable<float3>');
const expand=component(child(grip,'Expand only'),'Mask_Float3');
const less=component(child(grip,'LessThan_Float3'),'LessThan_Float3');
const any=component(child(grip,'Any_Bool3'),'Any_Bool3');
assert.equal(guard.OnFalse.Data,writer.ID);
assert.equal(resize.Condition.Data,any.ID);
assert.equal(any.V.Data,less.ID);
assert.equal(less.A.Data,component(child(grip,'DynamicVariableValueInput`1'),'DynamicVariableValueInput<float3>').Value.ID);
assert.equal(less.B.Data,component(child(grip,'Mask_Float3'),'Mask_Float3').ID);
assert.equal(writer.Value.Data,expand.ID);
assert.equal(expand.Mask.Data,less.ID);
assert.equal(expand.OnTrue.Data,less.B.Data);
assert.equal(expand.OnFalse.Data,less.A.Data);
console.log('Verified',ids.size,'IDs,',references.length,'references,',inputs.size,'ports,',icons.size,'icons');

// The package record is only the input to the ResoLoop build. Check the
// actual graph again after replacing the native controls and variable nodes.
prepare(tree,require('../content/packer-editor/live.json'));
checkCloudColors(colorEvents,true);
checkCloudColors(loadColors);
verifyTitleEditor();
verifyButtonImpulses(ui,system.ID,tree.Types);
verifyDynamicBindings(item,tree.Types);
verifyEditorLists(dv,editor,tree.Types);
assert(!dv.Children.some(s=>s.Name.Data==='Autor'));
const open=child(child(item,'Panel'),'OpenPanel');
const position=child(open,'ScaleSlider').Position.ID;
const size=child(dv,'State.PanelSize');
assert.equal(size.Components.Data.length,1);
assert.equal(component(size,'DynamicField<float3>').TargetField.Data,position);
for(const s of [quad,child(open,'Border')]) {
  for(const c of s.Components.Data.filter(c=>tree.Types[c.Type].endsWith('.Float3ToFloat2SwizzleDriver'))) {
    assert.equal(c.Data.Source.Data,position);
    assert(c.Data.Target.Data);
  }
}
ids.clear();
references.length=0;
check(tree);
for (const ref of references) assert(ids.has(ref),'Unresolved ResoLoop ID '+ref);
for (const s of [...item.Children,open,child(open,'Surface'),child(open,'CollapseToggle')]) {
  assert.deepEqual(s.Position.Data,[0,0,0],s.Name.Data+' origin');
}
assert.deepEqual(quad.Position.Data,child(open,'Border').Position.Data,'Receiver and border centers');
checkFixedPanels();
checkColorTransform(nativeColor);
for (const [key,identity] of Object.entries({Position:[0,0,0],Rotation:[0,0,0,1],Scale:[1,1,1]})) {
  for(const section of [system,dv,child(item,'Assets')])
    assert.deepEqual(section[key].Data,identity,section.Name.Data+'.'+key);
  assert.deepEqual(child(panel,'Nodes')[key].Data,identity,'Panel/Nodes.'+key);
  assert.deepEqual(ui[key].Data,panel[key].Data,'UI.'+key);
  assert(!references.includes(ui[key].ID),'Unexpected reference to UI.'+key);
}
const type=c=>tree.Types[c.Type].replace('[FrooxEngine]FrooxEngine.','');
const backgrounds=new Set(),values=new Set(),fluxTargets=new Set();
const storedFields=new Map(),publishedFields=new Set(),drivenFields=new Set();
const rootDefinitions={};
let buttons=0,checks=0,logos=0,definitions=0;
function inspect(s,space,spaceName) {
  assert.equal(s.Tag.Data,null,'Unexpected slot tag: '+s.Name.Data);
  const parts=s.Components.Data;
  const get=name=>parts.find(c=>type(c)===name)?.Data;
  if(get('UIX.Canvas'))assert(get('UIX.Canvas').Size.Data.every(Number.isInteger),s.Name.Data+' canvas size');
  const binding=get('DynamicVariableSpace');
  if (binding) {
    spaceName=binding.SpaceName.Data;
    space=spaceName==='RedprintPack'?s:child(s,'DV');
  }
  if (get('ObjectRoot')) assert.deepEqual(s.Scale.Data,[1,1,1]);
  if (get('Grabbable')) assert.equal(get('Grabbable').Scalable.Data,true);
  if (get('UIX.Image')) backgrounds.add(get('UIX.Image').Tint.ID);
  if (get('UIX.OutlinedArc')) backgrounds.add(get('UIX.OutlinedArc').FillColor.ID);
  for (const c of parts) {
    const name=type(c);
    if (name.includes('.ReadDynamic')) {
      const path=uiNodes.get(c.Data.Path.Data);
      assert(['PackerFollow/Static.Owner','PackerFollow/Static.Cleanup'].includes(path?.Value.Data));
    }
    assert.notEqual(name,'ButtonToggle');
    if(name.startsWith('ValueMultiDriver<')) assert(c.Data.Drives.Data.length>1,'Single target on '+s.Name.Data);
    if(name.startsWith('ValueField<'))storedFields.set(c.Data.Value.ID,s.Name.Data);
    if(name.startsWith('DynamicField<'))publishedFields.add(c.Data.TargetField.Data);
    if(name.includes('.FieldDriveBase<'))drivenFields.add(c.Data.Drive.Data);
    if (variable.test(name)) {
      const [prefix,key]=c.Data.VariableName.Data.split('/');
      assert.equal(prefix,spaceName,'DV space for '+key);
      assert.equal(spaceName==='RedprintPack'?space.ID:child(space,key).ID,s.ID,key);
      if (space===dv) rootDefinitions[prefix]=(rootDefinitions[prefix]||0)+1;
      if (c.Data.Value) values.add(c.Data.Value.ID);
      definitions++;
    }
    if (name.includes('ProtoFlux')) {
      for (const v of Object.values(c.Data)) if (typeof v?.Data==='string') fluxTargets.add(v.Data);
    }
  }
  if (s.Name.Data==='Rear cover') {
    const brand=child(s,'trivrLogo');
    const mark=component(brand,'UIX.Image');
    assert.equal(mark.Material.Data,logoMaterial.ID);
    assert.notEqual(mark.Material.Data,get('UIX.Image').Material.Data);
    assert.equal(mark.Sprite.Data,image.Sprite.Data);
    for (const [k,v] of Object.entries(plan.logo.image)) assert.equal(mark[k].Data,v);
    for (const [k,v] of Object.entries(plan.logo.rect)) assert.deepEqual(component(brand,'UIX.RectTransform')[k].Data,v);
    logos++;
  }
  for (const n of s.Children) inspect(n,space,spaceName);
}
inspect(item);
assert.deepEqual(rootDefinitions,{TRPGItemPacker:35},'Check root DV list in DEVELOPMENT.md');
for (const value of values) assert(!fluxTargets.has(value),'Direct Flux variable connection '+value);
for(const [field,slot] of storedFields) {
  if(!fluxTargets.has(field))continue;
  assert(drivenFields.has(field) && publishedFields.has(field),'Unpublished Flux ValueField in '+slot);
}
function inspectControls(s) {
  const get=name=>s.Components.Data.find(c=>type(c)===name)?.Data;
  const b=get('UIX.Button'),check=get('UIX.Checkbox');
  if (b) {
    const [style]=b.ColorDrivers.Data;
    assert(backgrounds.has(style.ColorDrive.Data),s.Name.Data);
    assert.equal(new Set(['NormalColor','HighlightColor','PressColor'].map(k=>String(style[k].Data))).size,3,s.Name.Data);
    buttons++;
  }
  if (check) {
    assert(b.SendSlotEvents.Data && check.TargetState.Data && check.CheckVisual.Data,s.Name.Data);
    checks++;
  }
  for (const n of s.Children) inspectControls(n);
}
inspectControls(item);
assert.equal(verifyCheckboxBindings(item,tree.Types),13);
assert.equal(logos,4);
assert.equal(buttons,28);
const assets={};
for (const {file} of plan.images) {
  const hash=crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
  assets[hash]={kind:'texture',source:path.relative('content',file).split(path.sep).join('/')};
}
const {scene}=layout(tree,plan,assets,'Root',[-0.55,0.9,1.5]);
fs.writeFileSync('content/packer.json',JSON.stringify(scene,null,2)+'\n');
fs.writeFileSync('build/world-tree.json',JSON.stringify(tree));
console.log('ResoLoop:',definitions,'variables,',buttons,'buttons,',checks,'checkboxes,',logos,'logos');
