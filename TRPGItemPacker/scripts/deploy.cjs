const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {spawnSync} = require('node:child_process');
const {createHash} = require('node:crypto');
const {connect} = require('./link.cjs');
const {layout,compile,one,worldSlots,verifyDeploymentAbsent,verifyReferences,verifyCanvases,verifyControls,verifyButtonPresentation,verifyButtonImpulses,verifyDynamicBindings,verifyEditorLists,verifyVariableOrder} = require('./world.cjs');

process.chdir(path.resolve(__dirname,'..'));
const read = file=>JSON.parse(fs.readFileSync(file,'utf8'));
const hash = data=>createHash('sha256').update(data).digest('hex');
const plan = read('build/plan.json');
const tree = read('build/world-tree.json');
const portable = read('content/packer.json');
const manifest = read('flux/packer-editor/live.json');
const url = process.env.RESONITE_LINK_URL;
const [parent,xyz,mode] = process.argv.slice(2);
assert(/^ws:\/\/localhost:\d+\/$/.test(url) && parent && ['apply','diff'].includes(mode));
const position = xyz.split(',').map(Number);
assert(position.length===3 && position.every(Number.isFinite),'Expected x,y,z');
const key = hash(url+'|'+parent).slice(0,16);
const work = '../.work/TRPGItemPacker';
const scene = work+'/packer-world-'+key+'.json';
const state = '.resoloop/packer-'+key+'.json';
const receipt = '.resoloop/packer-'+key+'-record.json';
// A rebuild for the same deployment must not replace the original publication time.
const fingerprint = hash(JSON.stringify([tree,portable],function(key,value) {
  if (key==='Value' && this.VariableName?.Data==='TRPGItemPacker/Static.PublishedAt') return {...value,Data:''};
  return value;
}));

function run(...args) {
  const r = spawnSync('resoloop',[...args,'--json'],{encoding:'utf8',maxBuffer:64*1024*1024});
  if (r.error) throw r.error;
  // ResoLoop reports structured failures (including SLOT_NOT_FOUND) on stderr.
  const line = (r.stdout+'\n'+r.stderr).split(/\r?\n/).findLast(s=>s.startsWith('{"ok":'));
  if (!line) throw Error(r.stderr || r.stdout || 'Missing ResoLoop result');
  const result = JSON.parse(line);
  if (r.status || !result.ok || result.data?.valid===false) {
    const error = Error(JSON.stringify(result.error || result.data || r.stderr,null,2));
    error.code = result.error?.code;
    throw error;
  }
  return result.data;
}
const find = (s,name)=>one(s.children.filter(c=>c.name.value===name),name);
const part = (s,type)=>one(s.components.filter(c=>c.componentType.endsWith('.'+type)),type);
async function check(link,id,urls,checkpoint,publishedAt,operations) {
  const root = await link.get(id,operations?24:2,true);
  assert.equal(root.id,checkpoint.slots.packer.id);
  for (const {slot:{key}} of portable.children) {
    const slot=checkpoint.slots[key];
    assert(slot && root.children.some(s=>s.id===slot.id),'Section changed: '+key);
  }
  assert.equal(root.parent.targetId,parent);
  const space=part(root,'DynamicVariableSpace').members;
  assert.equal(space.SpaceName.value,'TRPGItemPacker');
  assert.equal(space.OnlyDirectBinding.value,true);
  if (operations) {
    verifyDynamicBindings(root);
    assert.equal(root.name.value,plan.itemName);
    for (const slot of worldSlots(root)) assert.equal(slot.tag.value,null,'Unexpected slot tag: '+slot.name.value);
    const canvases = verifyCanvases(root);
    assert.equal(canvases,operations.filter(op=>op.data.componentType?.endsWith('.UIX.Canvas')).length);
    console.log('Verified',verifyReferences(operations,root),'internal references,',canvases,'canvases');
    assert.deepEqual(root.scale.value,{x:1,y:1,z:1});
  }
  assert(part(root,'Grabbable').members.Scalable.value);
  const dv = find(root,'DV');
  verifyVariableOrder(dv);
  for (const [name,value] of [['Version',plan.version],['ToolName','TRPGItemPacker'],['PublishedAt',publishedAt]]) {
    const variable=part(find(dv,'Static.'+name),'DynamicValueVariable<string>').members;
    assert.equal(variable.VariableName.value,'TRPGItemPacker/Static.'+name);
    assert.equal(variable.Value.value,value);
  }
  assert(!root.children.some(s=>['Astra','State','NameDriver','NoGMAlert - Parent'].includes(s.name.value)));
  const fullName=find(dv,'State.NameFullText');
  const format=part(fullName,'MultiValueTextFormatDriver').members;
  assert.equal(format.Text.targetId,part(fullName,'DynamicValueVariable<string>').members.Value.id);
  assert.deepEqual(format.Sources.elements.map(s=>s.targetId),['Static.ToolName','Static.Version']
    .map(n=>part(find(dv,n),'DynamicValueVariable<string>').members.Value.id));
  for (let i=1;i<=8;i++) {
    const key='State.Show.PL.'+i;
    assert.equal(part(find(dv,key),'DynamicValueVariable<bool>').members.VariableName.value,'TRPGItemPacker/'+key);
  }
  part(root,'AI_GeneratedContent');
  const section = async (slot,depth)=>operations ? slot : link.get(slot.id,depth,true);
  assert(!root.children.some(s=>s.name.value==='TRPGItemPacker by hamadori V0.1 - Child'));
  const panel = await section(find(root,'Panel'),3);
  const size = find(dv,'State.PanelSize');
  assert(!dv.children.some(s=>s.name.value==='Autor'));
  assert.deepEqual(dv.children.map(s=>s.name.value).filter(n=>n.startsWith('Config.')),
    ['Config.PanelColor.DarkInk','Config.PanelColor.LightInk','Config.PanelColor.Main']);
  assert.equal(size.components.length,1);
  assert.equal(part(size,'DynamicField<float3>').members.TargetField.targetId,
    find(find(panel,'OpenPanel'),'ScaleSlider').position.id);
  assert(!root.children.some(s=>['SettingUI','CV'].includes(s.name.value)));
  const ui=await section(find(root,'UI'),9);
  // ResoniteLink serializes single-precision layout values as short decimals.
  const checkLayoutValue=(actual,expected,key)=>{
    if (Array.isArray(expected)) {
      assert.equal(Math.fround(actual.x),Math.fround(expected[0]),key+' X');
      assert.equal(Math.fround(actual.y),Math.fround(expected[1]),key+' Y');
    } else if(typeof expected==='number') assert.equal(Math.fround(actual),Math.fround(expected),key);
    else assert.equal(actual,expected,key);
  };
  for(const {name,scale,size,position} of plan.canvases){
    const canvas=find(ui,name);
    const front=find(canvas,'Backdrop');
    for(const side of [front,find(front,'Rear cover')]) {
      const driver=part(side,'DynamicValueVariableDriver<colorX>').members;
      assert.equal(driver.VariableName.value,'TRPGItemPacker/Config.PanelColor.Main',name);
      assert.equal(driver.Target.targetId,part(side,'UIX.Image').members.Tint.id,name);
    }
    assert.deepEqual(canvas.scale.value,{x:scale[0],y:scale[1],z:scale[2]},name);
    const actualSize=part(canvas,'UIX.Canvas').members.Size.value;
    if(name==='公開範囲'){
      assert.equal(actualSize.x,size[0],name);
      assert([104,370].includes(actualSize.y),name);
    } else {
      checkLayoutValue(actualSize,size,name);
      assert.deepEqual(canvas.position.value,{x:position[0],y:position[1],z:position[2]},name);
    }
  }
  for (const row of plan.rows) {
    if(row.textSize)checkLayoutValue(part(row.location.reduce(find,ui),'UIX.Text').members.Size.value,row.textSize,row.location.join('/'));
    if (!row.layout) continue;
    const group=row.location.reduce(find,ui);
    const layout=part(group,'UIX.'+row.layoutType);
    assert(layout.members.Enabled.value);
    if (row.layoutType==='GridLayout') {
      for (const [key,v] of Object.entries(row.layout)) {
        checkLayoutValue(layout.members[key].value,v,key);
      }
    }
    const children=plan.rows.filter(r=>r.layoutChild && r.location.slice(0,-1).join('/')===row.location.join('/'));
    assert.deepEqual(group.children.map(c=>c.name.value),children.map(r=>r.location.at(-1)),row.location.join('/'));
    for (const [i,slot] of group.children.entries()) {
      if (!children[i].metrics) continue;
      const m=part(slot,'UIX.LayoutElement').members;
      for (const [k,v] of Object.entries(children[i].metrics)) checkLayoutValue(m[k].value,v,slot.name.value+' '+k);
    }
  }
  const publicControls=find(find(ui,'公開範囲'),'Controls');
  const fixed=find(find(publicControls,'Audience'),'pe-public-fixed');
  assert.equal(fixed.children.length,2);
  assert.equal(fixed.components.length,4);
  part(fixed,'UIX.LayoutElement');
  part(fixed,'UIX.RectTransform');
  const face=part(fixed,'UIX.Image').members;
  const shield=part(find(fixed,'Icon'),'UIX.Image').members;
  const label=part(find(fixed,'pe-public-fixed-label'),'UIX.Text').members;
  for (const element of [face,shield,label]) assert.equal(element.InteractionTarget.value,false);
  assert.deepEqual(shield.Tint.value,label.Color.value);
  const open=find(panel,'OpenPanel');
  const title=find(open,'Title');
  const titleEditor=part(title,'TextEditor');
  assert.equal(part(title,'TouchableTextField').members.TextEditor.targetId,titleEditor.id);
  assert.equal(titleEditor.members.Text.targetId,part(title,'TextRenderer').id);
  assert.equal(titleEditor.members.Undo.value,true);
  const surface=find(open,'Surface');
  const quad=find(surface,'Quad');
  const touch = part(quad,'TouchButton');
  part(quad,'MeshCollider');
  part(quad,'GrabbableReceiverSurface');
  const assets = await section(find(root,'Assets'),2);
  assert(!root.children.some(s=>s.name.value==='Flux'));
  assert(!assets.children.some(s=>s.name.value==='Record assets'));
  const fonts=find(assets,'Fonts');
  const font=part(find(fonts,'UI font chain'),'FontChain');
  assert.equal([...worldSlots(assets)].flatMap(s=>s.components||[]).filter(c=>c.componentType.endsWith('.FontChain')).length,1);
  assert.equal(part(title,'TextRenderer').members.Font.targetId,font.id);
  assert.equal(label.Font.targetId,font.id);
  const order=c=>[c.members.MainFont.targetId,...c.members.FallbackFonts.elements.map(f=>f.targetId)];
  assert.deepEqual(order(font),['main','fallback-1','fallback-2','fallback-3','fallback-4','fallback-5']
    .map(n=>part(find(fonts,n),'StaticFont').id));
  assert.equal(part(find(ui,'NoGMAlert'),'TextRenderer').members.Font.targetId,font.id);
  for(const name of ['QuadCrossMaterial','CollapseToggle','SliderMaterial']) {
    const material=find(assets,name);
    assert.equal(part(material,'UnlitMaterial').members.Texture.targetId,part(material,'StaticTexture2D').id);
  }
  const iconMaterial=part(find(assets,'Button faces'),'UI_UnlitMaterial');
  for(const title of ['操作パネル','公開範囲','配置編集']) {
    for(const slot of worldSlots(find(ui,title))) {
      if(['Icon','Submenu arrow'].includes(slot.name.value))
        assert.equal(part(slot,'UIX.Image').members.Material.targetId,iconMaterial.id,title+' icon material');
    }
  }
  const controls=find(find(ui,'操作パネル'),'Controls');
  const foreground='TRPGItemPacker/State.PanelColor.TextMain';
  assert(!assets.children.some(s=>s.name.value==='TextColor'));
  const titleColor=find(assets,'TitleColor');
  const titleMaterial=part(titleColor,'TextUnlitMaterial');
  assert.equal(titleMaterial.members.BlendMode.value,'Additive');
  assert.equal(part(find(ui,'NoGMAlert'),'TextRenderer').members.Materials.elements[0].targetId,titleMaterial.id);
  const outline=part(titleColor,'DynamicValueVariableDriver<colorX>').members;
  assert.equal(outline.VariableName.value,'TRPGItemPacker/State.PanelColor.TextOutline');
  assert.equal(outline.Target.targetId,titleMaterial.members.OutlineColor.id);
  for(const mode of ['OpenPanel','ClosePanel']){
    const renderer=part(find(find(panel,mode),'Title'),'TextRenderer');
    assert.equal(renderer.members.Materials.elements[0].targetId,titleMaterial.id);
  }
  const divider=part(find(assets,'Dividers'),'UI_UnlitMaterial');
  assert.equal(Math.fround(divider.members.Tint.value.a),Math.fround(0.22));
  const lines=controls.children.filter(s=>s.name.value.startsWith('Divider '));
  assert.equal(lines.length,3);
  for(const line of lines){
    assert.equal(part(line,'UIX.Image').members.Material.targetId,divider.id);
    assert.equal(part(line,'DynamicValueVariableDriver<colorX>').members.VariableName.value,foreground);
  }
  for(const [name,button,url] of [['hand','grab',plan.grabIcon],['pin','follow',plan.pinIcon]]){
    const asset=find(find(assets,'Sidebar icons'),name);
    const texture=part(asset,'StaticTexture2D');
    const sprite=part(asset,'SpriteProvider');
    assert.equal(texture.members.URL.value,url);
    assert.equal(sprite.members.Texture.targetId,texture.id);
    const icon=find(find(find(controls,'Panel actions'),'uix-button--pe-'+button),'Icon');
    assert.equal(part(icon,'UIX.Image').members.Sprite.targetId,sprite.id);
  }
  const receiveIcon=find(find(find(controls,'Panel actions'),'uix-button--pe-receivable'),'Icon');
  assert.equal(part(receiveIcon,'UIX.Image').members.Sprite.targetId,part(find(find(assets,'Sidebar icons'),'receive'),'SpriteProvider').id);
  assert.equal(face.Sprite.targetId,part(find(find(assets,'Sidebar icons'),'round-fill'),'SpriteProvider').id);
  for (const {group,name,file} of plan.images) {
    const icon = find(find(assets,group),name);
    const texture = part(icon,'StaticTexture2D');
    assert.equal(texture.members.URL.value,urls[hash(fs.readFileSync(file))]);
    assert.equal(part(icon,'SpriteProvider').members.Texture.targetId,texture.id);
  }
  assert.equal(part(find(assets,'trivrLogo'),'StaticTexture2D').members.URL.value,plan.logo.url);
  const system = await section(find(root,'System'),2);
  assert(!dv.children.some(s=>/^State\.PanelColor\.(Main|OnlyChroma|OffFace|OnFace)$/.test(s.name.value)));
  const grid=find(assets,'QuadCrossMaterial');
  assert(!grid.components.some(c=>c.componentType.endsWith('.DynamicValueVariableDriver<colorX>')));
  const gridTint=part(grid,'UnlitMaterial').members.TintColor;
  const colorGraphs=find(system,'UIColorList').children.filter(s=>s.name.value.includes('>Drive.UIColors<'));
  const colorGraph=await section(one(colorGraphs,'Drive.UIColors'),1);
  const gridDrive=one(colorGraph.children.filter(s=>s.components.some(c=>
    c.componentType.endsWith('.FieldDriveBase<colorX>+Proxy') && c.members.Drive.targetId===gridTint.id)),'grid tint drive');
  const gridSource=part(gridDrive,'ValueFieldDrive<colorX>').members.Value.targetId;
  assert(colorGraph.children.some(s=>s.components.some(c=>c.id===gridSource && c.componentType.endsWith('.ColorXSetAlpha'))));
  assert.equal(Math.fround(gridTint.value.a),Math.fround(0.26));
  const menu=find(find(system,'PackerUI'),'SubMenu');
  assert.equal(part(menu,'DataModelValueFieldStore<int>+Store').members.Node.targetId,
    part(menu,'DataModelValueFieldStore<int>').id);
  for(const [port,opener] of [
    ['ColorVisible',find(find(controls,'Appearance'),'uix-button--pe-color')],
    ['PublicVisible',find(controls,'uix-button--pe-public')],
    ['EditVisible',find(find(controls,'uix-button--pe-edit-open'),'Submenu arrow')]
  ]) {
    const output=find(find(system,'PackerUI'),'Output:'+port);
    assert.equal(output.components[1].members.Drive.targetId,part(opener,'ValueMultiDriver<bool>').members.Value.id,port);
  }
  verifyEditorLists(dv,find(system,'PackerEditor'));
  for(const graph of ['PackerUI','PackerEditor']){
    const input=find(find(system,graph),'AnyPL');
    assert.equal(part(input,'GlobalValue<string>').members.Value.value,'TRPGItemPacker/State.HasSelectedPL');
  }
  assert(!system.children.some(s=>s.name.value==='Driver.Sidebar'));
  assert(!ui.children.some(n=>n.name.value==='Theme'));
  const restricted=find(publicControls,'uix-button--pe-public-gm');
  assert.deepEqual(face.Tint.value,part(find(dv,'Config.PanelColor.DarkInk'),'DynamicValueVariable<colorX>').members.Value.value);
  assert.deepEqual(label.Color.value,part(find(restricted,'pe-public-gm-label'),'BooleanValueDriver<colorX>').members.TrueValue.value);
  const grab=part(root,'Grabbable');
  assert(grab.members.ReparentOnRelease.value);
  const bodyGrab=part(system,'ReferenceField<[FrooxEngine]FrooxEngine.Grabbable>').members.Reference;
  assert.equal(bodyGrab.targetId,grab.id);
  const grabPort=find(find(system,'PackerUI'),'Input:BodyGrab');
  assert.equal(grabPort.components[1].members.Reference.targetId,bodyGrab.id);
  const templates=find(system,'Templates');
  assert.equal(templates.isActive.value,false);
  const template = await section(find(templates,'Follow template'),2);
  assert.equal(template.isActive.value,true);
  const templatePort=find(find(system,'PackerUI'),'Input:[Elem]Template');
  assert.equal(templatePort.components[1].members.Reference.targetId,template.id);
  const vp = part(template,'VirtualParent').members;
  part(template,'DestroyWithoutChildren');
  const cleanup=part(system,'DestroyProxy').members.DestroyTarget;
  const cleanupPort=find(find(system,'PackerUI'),'Output:FollowCleanup');
  assert.equal(cleanupPort.components[1].members.Drive.targetId,cleanup.id);
  assert(!cleanup.targetId,'Unexpected follow cleanup target on idle packer');
  for (const [target,key] of [['_targetPos','position'],['_targetRot','rotation'],['_targetScl','scale']]) {
    assert.equal(vp[target].targetId,template[key].id);
  }
  const variables = find(template,'DV');
  verifyVariableOrder(variables);
  assert.equal(part(variables,'DestroyProxy').members.DestroyTarget.targetId,part(template,'VirtualParent').id);
  const provider = name=>one(find(variables,name).components.filter(c=>c.members.VariableName?.value==='PackerFollow/'+name),name);
  assert.equal(provider('State.Anchor').members.TargetReference.targetId,vp.OverrideParent.id);
  assert.equal(provider('Static.Owner').members.Reference.targetId,system.id);
  assert.equal(provider('Static.Cleanup').members.Reference.targetId,variables.id);
  assert(!system.children.some(n=>n.name.value==='Driver.UI'));
  const active=part(find(controls,'uix-button--pe-edit-open'),'ValueMultiDriver<bool>').members;
  assert(active.Drives.elements.some(e=>e.targetId===touch.members.Enabled.id));
  assert.equal(find(find(system,'PackerUI'),'Input:EditingActive').components[1].members.Reference.targetId,active.Value.id);
  const frame=find(ui,'Selection rectangle');
  if (operations) {
    for (const s of [...root.children,open,surface,find(open,'CollapseToggle'),find(panel,'Nodes')]) {
      assert.deepEqual(s.position.value,{x:0,y:0,z:0},s.name.value+' origin');
    }
    assert.deepEqual(quad.position.value,find(open,'Border').position.value,'Receiver and border centers');
    for (const key of ['position','rotation','scale']) {
      assert.deepEqual(ui[key].value,panel[key].value,'UI.'+key);
    }
  }
  const warning=find(ui,'NoGMAlert');
  assert.match(part(warning,'TextRenderer').members.Text.value,/PlayerConfigでGMを設定してください$/);
  for(const [key,field] of Object.entries({
    Active:active.Value,
    NoGMAlert:warning.isActive,
    FrameVisible:frame.isActive,FramePosition:frame.position,FrameScale:frame.scale,MenuVisible:find(ui,'Selection radial menu').isActive
  }))assert.equal(find(find(system,'PackerEditor'),'Output:'+key).components[1].members.Drive.targetId,field.id,key);
  const pointer=find(system,'PackerPointer');
  const buttonType='GlobalReference<[FrooxEngine]FrooxEngine.IButton>';
  assert.equal(find(pointer,'Input:[Elem]Surface').components[1].members.Reference.targetId,touch.id);
  // The first post-batch snapshot can precede the first GlobalDriver update.
  let source=find(pointer,'GlobalDriver');
  for(let i=0;i<10 && !part(source,buttonType).members.Reference.targetId;i++){
    await new Promise(resolve=>setTimeout(resolve,100));
    source=await link.get(source.id,0,true);
  }
  assert.equal(part(source,buttonType).members.Reference.targetId,touch.id,'Pointer event source');
  let ports = 0;
  for (const m of manifest.modules) {
    const mod = find(m.module==='PackerUIStyle'?ui:system,m.module);
    const bound = [];
    for (const slot of mod.children) {
      const match = /^(Input|Output):(?:\[.*?\])?(.+)$/.exec(slot.name.value);
      if (!match) continue;
      const ref = slot.components[1].members[match[1]==='Input'?'Reference':'Drive'];
      assert(ref?.targetId,'Unbound '+m.module+' '+match[2]);
      if (match[2]==='Root') assert.equal(ref.targetId,system.id,m.module+' Root');
      bound.push(match[2]);
    }
    assert.deepEqual(bound.sort(),Object.keys(m.bindings).sort(),m.module);
    ports += bound.length;
  }
  const receiver = find(find(system,'PackerPanelRefresh'),'DynamicImpulseReceiver');
  const grip=await section(one(system.children.filter(n=>n.name.value.includes('>GripSnap<')),'GripSnap'),1);
  const resize=part(find(grip,'If'),'If');
  const less=part(find(grip,'LessThan_Float3'),'LessThan_Float3');
  const expand=part(find(grip,'Expand only'),'Mask_Float3');
  const writer=part(find(grip,'WriteDynamicValueVariable`1'),'WriteDynamicValueVariable<float3>');
  assert.equal(receiver.components[0].members.OnTriggered.targetId,resize.id);
  assert.equal(writer.members.Value.targetId,expand.id);
  assert.equal(expand.members.Mask.targetId,less.id);
  assert.equal(expand.members.OnTrue.targetId,less.members.B.targetId);
  assert.equal(expand.members.OnFalse.targetId,less.members.A.targetId);
  const colors=find(ui,'ColorSubMenu');
  assert(!system.children.some(s=>s.name.value==='UI settings'));
  const sidebarOutput=find(find(system,'PackerEditor'),'Output:Visible');
  assert.equal(part(sidebarOutput,'FieldDriveBase<bool>+Proxy').members.Drive.targetId,find(ui,'操作パネル').isActive.id);
  assert.equal(ui.isActive.value,true,'UI must allow the warning to appear without the toolbar');
  assert(!ui.children.some(s=>['ActiveControlSlot','ActiveDrive','Color panel rear cover'].includes(s.name.value)));
  const countType=(root,type)=>[...worldSlots(root)].flatMap(s=>s.components||[]).filter(c=>c.componentType.endsWith('.'+type)).length;
  assert.equal(countType(ui,'UIX.Canvas'),5);
  assert.equal(countType(colors,'UIX.Canvas'),1);
  assert.equal(countType(colors,'BoxCollider'),1);
  // Check button events and backgrounds on reinspection too. Exclude user items under Panel/Nodes.
  const authored=operations?root:{...root,children:[await section(dv,4),
    {...panel,children:[{...open,children:[surface]}]},
    ui,{...system,children:[find(system,'Placement'),find(system,'WorldDVControl')]}]};
  for(const slot of worldSlots(authored)){
    const canvas=slot.components?.find(c=>c.componentType.endsWith('.UIX.Canvas'));
    if(canvas)assert(Object.values(canvas.members.Size.value).every(Number.isInteger),slot.name.value+' canvas size');
  }
  verifyButtonPresentation(ui);
  assert.equal(find(find(ui,'配置編集'),'Backdrop').orderOffset.value,-1000000000000);
  verifyButtonImpulses(ui,system.id);
  const checked=verifyControls(authored);
  assert.deepEqual(checked,{buttons:28,checkboxes:13},'Missing controls on deployed packer');
  console.log('Verified',checked.buttons,'button backgrounds,',checked.checkboxes,'checkboxes');
  const colorPicker=find(find(colors,'Controls'),'ColorPicker');
  const colorValue=part(find(dv,'Config.PanelColor.Main'),'DynamicValueVariable<colorX>').members.Value;
  assert.equal(countType(colors,'ButtonEditColorX'),1);
  assert.equal(part(colorPicker,'ButtonEditColorX').members.Target.targetId,colorValue.id);
  for(const slot of worldSlots(colors)){
    assert.deepEqual(slot.rotation.value,{x:0,y:0,z:0,w:1},slot.name.value);
    if(slot===colors)continue;
    assert.deepEqual(slot.position.value,{x:0,y:0,z:0},slot.name.value);
    assert.deepEqual(slot.scale.value,{x:1,y:1,z:1},slot.name.value);
  }
  console.log('Verified',id,manifest.modules.length,'modules,',ports,'ports,',plan.images.length,'icons, 1 color picker');
}

async function main() {
  const status = run('status');
  console.log(status.url,'Resonite',status.resoniteVersion);
  const link = await connect(url);
  try {
    const {assets,slot}=portable;
    const model = layout(tree,plan,assets,slot.parent,slot.position);
    assert.deepEqual(model.scene,portable,'Rebuild content/packer.json before deployment');
    model.scene=structuredClone(portable);
    Object.assign(model.scene.slot,{parent,position});
    for (const asset of Object.values(model.scene.assets)) {
      asset.source=path.relative(work,path.resolve('content',asset.source)).split(path.sep).join('/');
    }
    fs.mkdirSync(work,{recursive:true});
    const container = await link.get(parent,1);
    const children = container.children || [];
    const matches = children.filter(s=>s.name.value===plan.itemName);
    const saved = fs.existsSync(receipt) && read(receipt);
    const previous = fs.existsSync(state) && read(state);
    const current = children.find(s=>s.id===saved?.id);
    if (!current && children.some(s=>s.name.value==='Follow template')) {
      for (const candidate of children.filter(s=>s.name.value==='Follow template')) {
        const proxy=await link.get(candidate.id,1,true);
        if (proxy.components?.some(c=>c.componentType.endsWith('.VirtualParent')) &&
            proxy.children?.some(s=>s.id===saved?.id || s.name.value===plan.itemName)) {
          throw Error('追従中の本体があります。追従をOFFにしてから再実行してください。');
        }
      }
    }
    const urls = s=>Object.fromEntries(Object.entries(s.assets).map(([k,v])=>[k,v.url]));
    if (current || matches.length) {
      if (!current || current.id!==previous?.slots?.packer?.id || saved.fingerprint!==fingerprint) {
        throw Error('同名または別のビルドの本体があります。別の親スロットを指定してください。');
      }
      await check(link,current.id,urls(previous),previous,saved.publishedAt);
      delete model.scene.slot.position; // Position is only for new instances.
      // A duplicate name or custom title prevents path-based reconciliation.
      // Inspect the checkpoint by ID only. Never adopt or rename another item.
      if (matches.length!==1 || matches[0].id!==current.id) {
        console.log('Name changed or shared. Verified by ID only. No changes.');
        return;
      }
    } else {
      verifyDeploymentAbsent(saved,previous,id=>run('inspect',id,'--depth','0'));
    }
    fs.writeFileSync(scene,JSON.stringify(model.scene,null,2));
    run('validate',scene,'--strict','--brief');
    const defs = await link.definitions(model.types);
    const diff = run('diff',scene,'--state',state,'--brief');
    console.log(container.name.value,parent,plan.itemName,'ResoLoop',diff.creates,'creates,',diff.updates,'updates,',diff.deletes,'deletes');
    if (current) {
      assert(!diff.creates && !diff.updates && !diff.deletes && !diff.renames,'Unexpected ResoLoop diff');
      console.log('Already deployed. No changes.');
      return;
    }
    const creates = diff.operations.filter(op=>op.kind==='slot' && op.action==='create');
    if (diff.updates || diff.deletes || diff.renames || creates.length!==model.sections.size) {
      throw Error('New deployment must contain only creates. Check the parent and state file.');
    }
    const preview = compile(tree,model,defs,null,Object.fromEntries(Object.keys(assets).map(k=>[k,'$asset:'+k])));
    console.log('Full item:',preview.length,'ResoniteLink operations,',plan.images.length,'icons');
    if (mode!=='apply') return;
    const result = run('apply',scene,'--state',state,'--brief');
    const root = await link.get(result.slotId,1,true);
    assert(result.created && root.parent.targetId===parent && root.children.length===model.sections.size-1);
    assert(root.children.every(c=>!c.children?.length && !c.components?.length));
    const checkpoint = read(state);
    const images = urls(checkpoint);
    const operations = compile(tree,model,defs,root,images);
    assert.equal(operations.length,preview.length);
    console.log('ResoniteLink:',operations.length,'operations under',root.id);
    await link.batch(operations);
    await check(link,root.id,images,checkpoint,plan.publishedAt,operations);
    // A create-only apply can retain obsolete section keys from an older
    // layout. Their paths can match a new section under a different key.
    const keys=new Set(model.sections.values());
    const stale=Object.keys(checkpoint.slots).filter(k=>/^section-\d+$/.test(k) && !keys.has(k));
    if (stale.length) {
      for (const k of stale) delete checkpoint.slots[k];
      fs.writeFileSync(state,JSON.stringify(checkpoint,null,2));
    }
    fs.writeFileSync(receipt,JSON.stringify({id:root.id,fingerprint,publishedAt:plan.publishedAt},null,2));
    const after = run('diff',scene,'--state',state,'--brief');
    assert(!after.creates && !after.updates && !after.deletes && !after.renames,'Unexpected changes after deployment');
    console.log('OK',plan.itemName,root.id,'No pending changes.');
  } finally { link.close(); }
}
main().catch(error=>{console.error(error);process.exitCode=1;});
