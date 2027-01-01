const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const {spawnSync} = require('node:child_process');
process.chdir(path.resolve(__dirname,'..'));
const fixture = process.argv.includes('--fixture');
const mode = fixture ? 'fixture' : 'live';
const flux = 'flux/packer-editor', content = 'content/packer-editor';
const read = file => JSON.parse(fs.readFileSync(file,'utf8'));
function run(...args) {
  const r = spawnSync('resoloop',[...args,'--json'],{encoding:'utf8',maxBuffer:64*1024*1024});
  if (r.error) throw r.error;
  const result = JSON.parse(r.stdout || '{}');
  if (r.status || !result.ok || result.data?.success===false || result.data?.valid===false) {
    throw Error(JSON.stringify(result.error || result.data || r.stderr,null,2));
  }
  return result.data;
}
require('../content/packer-editor/build.cjs');
const scene = content+'/'+mode+'.json', manifest = flux+'/'+mode+'.json';
const definition = read(scene), modules = read(manifest).modules;
assert.equal(modules.length,fixture ? 9 : 8);
for (const m of modules) {
  assert.equal(m.source,m.module+'.pg','Deployment path differs from the compiled source for '+m.name);
}
const images=Object.entries(definition.assets).map(([key,asset])=>{
  const file=path.join(content,asset.source);
  assert.ok(fs.statSync(file).size>0,file);
  const group=key.startsWith('pe-ui-icon-')?'Sidebar icons':'Icons';
  return {file,group,name:key.replace(/^pe-(?:ui-)?icon-/,'')};
});
for (let i=1;i<=8;i++) assert.ok(JSON.stringify(definition).includes('PL '+i+' ON'));
const strict = process.argv.includes('--strict');
const checked = run('validate',scene,'--brief',...(strict?['--strict']:[]));
console.log(mode,checked.slots,'slots,',checked.components,'components,',checked.issueCount,'issues');
if (checked.issueCount) console.warn([...new Set(checked.issues.map(x=>x.code))].join(', '));
run('flux','validate-manifest',manifest,'--brief');
if (!process.argv.includes('--validate-only')) {
  fs.mkdirSync('build',{recursive:true});
  // A fixture build also packages the production record. Compile both editor variants.
  const liveModules=read(flux+'/live.json').modules;
  const extra=modules.filter(m=>!liveModules.some(live=>live.module===m.module));
  for (const m of [...liveModules,...extra]) {
    const output = 'build/'+path.basename(m.module)+'.brson';
    run('flux','build',flux+'/'+m.source,'--project',flux,'--out',output);
    assert.ok(fs.statSync(output).size>0,output);
    console.log(output,fs.statSync(output).size,'bytes');
  }
  const baseline=read('base/modules.json');
  const production=liveModules.map(m=>{
    const pg=fs.readFileSync(flux+'/'+m.source,'utf8').replaceAll('\r\n','\n');
    assert.ok(baseline[m.module],m.module);
    return {name:m.module,modified:crypto.createHash('sha256').update(pg).digest('hex')!==baseline[m.module]};
  });
  const rows=[],canvases=[];
  function capture(n,parents,index=0,layoutChild=false) {
    const name=n.slot.name;
    const location=[...parents,name];
    const fields=type=>n.components.find(c=>c.type.endsWith('.UIX.'+type))?.fields;
    const rect=fields('RectTransform');
    const layoutType=['VerticalLayout','HorizontalLayout','GridLayout'].find(type=>fields(type));
    const textSize=fields('Text')?.Size;
    if((rect?.OffsetMin || textSize) && name!=='trivrLogo') {
      const metrics=fields('LayoutElement');
      rows.push({location,rect,textSize,metrics,index,layoutChild,layoutType,layout:layoutType&&fields(layoutType)});
    }
    n.children?.forEach((child,i)=>capture(child,location,i,!!layoutType));
  }
  const live=read(content+'/live.json');
  const ui=live.children.find(n=>n.slot.name==='UI');
  for(const n of ui.children){
    const canvas=n.components.find(c=>c.type.endsWith('.UIX.Canvas'));
    if(!canvas)continue;
    canvases.push({name:n.slot.name,scale:n.slot.scale,size:canvas.fields.Size||canvas.initialFields.Size,position:n.slot.position});
    capture(n,[]);
  }
  const icons=live.children.find(n=>n.slot.key==='pe-assets').children.find(n=>n.slot.key==='pe-ui-icons');
  const roundSize=icons.children.find(n=>n.slot.name==='round-fill').components.find(c=>c.type.endsWith('.SpriteProvider')).fields.FixedSize;
  const help=require('../content/packer-editor/color-help-node.cjs').components.find(c=>c.key==='pe-color-help-text').fields.Content;
  const {itemName,templateName,version,logo,grabIcon,pinIcon}=require('../content/packer-editor/target.cjs');
  assert.match(pinIcon,/^resdb:\/\/\//,'Missing icons.pin in shared/images.json');
  assert.match(grabIcon,/^resdb:\/\/\//,'Missing icons.grab in shared/images.json');
  const {driver,ink}=require('../content/packer-editor/controls.cjs');
  const buttonStyle=driver(null);
  const publishedAt=version.endsWith('-dev') ? '' : new Date().toISOString();
  fs.writeFileSync('build/plan.json',JSON.stringify({production,rows,canvases,roundSize,help,images,itemName,templateName,version,publishedAt,logo,grabIcon,pinIcon,buttonStyle,ink},null,2));
}
console.log('OK',manifest,modules.length,'modules');
