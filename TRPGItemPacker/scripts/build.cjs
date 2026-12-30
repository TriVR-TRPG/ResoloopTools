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
assert.equal(modules.length,fixture ? 11 : 9);
const images=Object.entries(definition.assets).map(([key,asset])=>{
  const file=path.join(content,asset.source);
  assert.ok(fs.statSync(file).size>0,file);
  const group=key.startsWith('pe-ui-icon-')?'Sidebar icons':'Icons';
  return {file,group,name:key.replace(/^pe-(?:ui-)?icon-/,'')};
});
for (let i=1;i<=8;i++) assert.ok(JSON.stringify(definition).includes('PC '+i+' ON'));
const strict = process.argv.includes('--strict');
const checked = run('validate',scene,'--brief',...(strict?['--strict']:[]));
console.log(mode,checked.slots,'slots,',checked.components,'components,',checked.issueCount,'issues');
if (checked.issueCount) console.warn([...new Set(checked.issues.map(x=>x.code))].join(', '));
run('flux','validate-manifest',manifest,'--brief');
if (!process.argv.includes('--validate-only')) {
  fs.mkdirSync('build',{recursive:true});
  for (const m of modules) {
    const output = 'build/'+m.module+'.brson';
    run('flux','build',flux+'/'+m.source,'--project',flux,'--out',output);
    assert.ok(fs.statSync(output).size>0,output);
    console.log(output,fs.statSync(output).size,'bytes');
  }
  const baseline=read('base/modules.json');
  const production=read(flux+'/live.json').modules.map(m=>{
    const pg=fs.readFileSync(flux+'/'+m.source,'utf8').replaceAll('\r\n','\n');
    assert.ok(baseline[m.module],m.module);
    return {name:m.module,modified:crypto.createHash('sha256').update(pg).digest('hex')!==baseline[m.module]};
  });
  const rows=[];
  function capture(n,parents,index=0,layoutChild=false) {
    const name=n.slot.name;
    const location=[...parents,name];
    const fields=type=>n.components.find(c=>c.type.endsWith('.UIX.'+type))?.fields;
    const rect=fields('RectTransform');
    const layoutType=['VerticalLayout','HorizontalLayout','GridLayout'].find(type=>fields(type));
    if(rect?.OffsetMin && name!=='trivrLogo') {
      const metrics=fields('LayoutElement');
      rows.push({location,rect,metrics,index,layoutChild,layoutType,layout:layoutType&&fields(layoutType)});
    }
    n.children?.forEach((child,i)=>capture(child,location,i,!!layoutType));
  }
  const ui=read(content+'/live.json').children.find(n=>n.slot.name==='UI');
  for(const n of ui.children.filter(n=>['操作パネル','公開範囲','配置編集','Color panel rear cover'].includes(n.slot.name))) capture(n,[]);
  const help=require('../content/packer-editor/color-help-node.cjs').components[1].fields.Content;
  const {itemName,templateName,version,logo,grabIcon}=require('../content/packer-editor/target.cjs');
  assert.match(grabIcon,/^resdb:\/\/\//,'Missing icons.grab in shared/images.json');
  fs.writeFileSync('build/plan.json',JSON.stringify({production,rows,help,images,itemName,templateName,version,logo,grabIcon},null,2));
}
console.log('OK',manifest,modules.length,'modules');
