// Adapt the original record in memory for ResoLoop. Keep serialized field IDs
// when moving providers so references (including SyncLists) stay item-local.
const assert = require('node:assert/strict');
const {driver} = require('../content/packer-editor/controls.cjs');
const F='[FrooxEngine]FrooxEngine.';
const PF='[ProtoFluxBindings]FrooxEngine.ProtoFlux.Runtimes.Execution.Nodes.FrooxEngine.Variables.';
const variable=/^Dynamic(?:ValueVariable<|ReferenceVariable<|Reference<|Field<|TypeVariable$)/;

function prepare(tree,definition) {
  const item=tree.Object.Children[0];
  let next=0;
  const id=()=> 'face0000-0000-0000-0000-'+String(++next).padStart(12,'0');
  const field=Data=>({ID:id(),Data});
  const data=values=>Object.fromEntries(Object.entries(values).map(([k,v])=>[k,field(v)]));
  const type=c=>tree.Types[c.Type].replaceAll(F,'');
  function index(name) {
    const full=name.startsWith('[')?name:F+name;
    if (!tree.Types.includes(full)) tree.Types.push(full);
    return tree.Types.indexOf(full);
  }
  const get=(s,name)=>s.Components.Data.find(c=>type(c)===name);
  function add(s,name,values) {
    const c={Type:index(name),Data:{ID:id(),...data(values)}};
    s.Components.Data.push(c);
    return c.Data;
  }
  function child(s,name) {
    let slot=s.Children.find(n=>n.Name.Data===name);
    if (!slot) {
      slot={ID:id(),ParentReference:id(),...data({Name:name,Tag:null,Active:true,OrderOffset:0,
        Position:[0,0,0],Rotation:[0,0,0,1],Scale:[1,1,1],Components:[]}),Children:[]};
      s.Children.push(slot);
    }
    return slot;
  }

  const components=[],slots=[],owner=new Map(),parent=new Map(),byId=new Map();
  function scan(s,p,path,canvas) {
    slots.push(s);
    parent.set(s,p);
    // Keep Canvas transforms, physical parts and the layout of Flux nodes.
    const ui=canvas && get(s,'UIX.RectTransform') && !get(s,'UIX.Canvas');
    const metadata=/^\/(CV|Assets|NameDriver|DV|Astra\/(Assets|State|System))(\/|$)/.test(path)
      && !path.includes('<color') && !path.includes('/TitleDrive/') && !path.includes('/System/Packer');
    const near=(v,expected)=>v.Data.every((x,i)=>Math.abs(x-expected[i])<1e-6);
    const identity=near(s.Position,[0,0,0]) && near(s.Rotation,[0,0,0,1]) && near(s.Scale,[1,1,1]);
    if (ui || metadata || identity || path==='/Astra' || path==='/Flux' || path.startsWith('/GRSSystem/System/DV')) {
      s.Position.Data=[0,0,0];
      s.Rotation.Data=[0,0,0,1];
      s.Scale.Data=[1,1,1];
    }
    if (get(s,'ObjectRoot')) s.Scale.Data=[1,1,1];
    for (const c of s.Components.Data) {
      if (type(c)==='Grabbable') c.Data.Scalable.Data=true;
      components.push(c);
      owner.set(c,s);
      byId.set(c.Data.ID,c);
    }
    for (const n of s.Children) scan(n,s,path+'/'+n.Name.Data,canvas||get(s,'UIX.Canvas'));
  }
  scan(item,null,'',false);
  const drop=s=>{const p=parent.get(s);p.Children=p.Children.filter(n=>n!==s);};
  function remove(c) {
    const list=owner.get(c).Components.Data;
    const i=list.indexOf(c);
    assert(i>=0,'Detached component '+type(c));
    list.splice(i,1);
  }
  // Follow nested SyncObjects such as Conditions[i].Field inside lists.
  function references(target,fn) {
    function visit(v,c) {
      if (!v || typeof v!=='object') return;
      if (v.Data===target) fn(v,c);
      else for (const child of Object.values(v)) visit(child,c);
    }
    for (const c of components) visit(c.Data,c);
  }

  // These three native readers have constant paths. The SDK graphs use the
  // same input nodes. Their Value output (not the node ID) feeds consumers.
  function input(c,kind,name) {
    const global=add(owner.get(c),'ProtoFlux.GlobalValue<string>',{Value:name});
    const d=c.Data;
    c.Type=index(PF+'DynamicVariable'+kind);
    owner.get(c).Name.Data='DynamicVariable'+kind.split('<')[0]+'\u00601';
    d.VariableName=field(global.ID);
    d.HasValue=d.FoundValue||field(null);
    d.Value??=field(null);
    delete d.Source;
    delete d.Path;
    delete d.FoundValue;
    return d.Value.ID;
  }
  for (const c of components.filter(c=>type(c).startsWith(PF+'ReadDynamic'))) {
    const path=byId.get(c.Data.Path.Data),source=byId.get(c.Data.Source.Data);
    const name=path.Data.Value.Data;
    // The proxy and its cleanup target are created at runtime.
    if (name==='PackerFollow/Owner' || name==='PackerFollow/Cleanup') continue;
    assert(['TRPGItemPacker/NameFullText','TRPGItemPacker/PanelColor.Main'].includes(name),name);
    input(c,name==='TRPGItemPacker/NameFullText'?'ObjectInput<string>':'ValueInput<colorX>',name);
    drop(owner.get(path));
    drop(owner.get(source));
  }
  const main=components.find(c=>c.Data.VariableName?.Data==='TRPGItemPacker/PanelColor.Main'&&type(c)==='DynamicValueVariable<colorX>');
  references(main.Data.Value.ID,(v,c)=>{
    if (type(c)!=='ProtoFlux.GlobalReference<IValue<colorX>>') return;
    const source=owner.get(c).Components.Data.find(n=>n.Data.Source?.Data===c.Data.ID);
    const output=input(source,'ValueInput<colorX>',main.Data.VariableName.Data);
    references(source.Data.ID,ref=>ref.Data=output);
    remove(c);
  });

  // Continuous Flux drives publish computed fields via DynamicField. Stored
  // variables remain editable. Module, port and packed-node scopes repeat
  // names, so they must each keep their own DV directory.
  const computed=new Set(components.filter(c=>type(c).includes('FieldDriveBase<')&&c.Data.Drive)
    .map(c=>c.Data.Drive.Data));
  for (const c of components) {
    if (type(c)==='DynamicVariableSpace' && ['NameDriver','wiptool'].includes(c.Data.SpaceName.Data)) remove(c);
  }
  for (const s of slots) if (get(s,'DynamicVariableSpace')) child(s,'DV');
  for (const c of components.filter(c=>variable.test(type(c)))) {
    const name=c.Data.VariableName.Data;
    let root=owner.get(c);
    while (!get(root,'DynamicVariableSpace')) root=parent.get(root);
    const dest=child(child(root,'DV'),name.split('/').at(-1));
    if (dest!==owner.get(c)) {
      remove(c);
      dest.Components.Data.push(c);
    }
    if (computed.has(c.Data.Value?.ID)) {
      const suffix=type(c).slice('DynamicValueVariable'.length);
      const value=add(dest,'ValueField'+suffix,{});
      value.Value=c.Data.Value;
      c.Type=index('DynamicField'+suffix);
      c.Data.TargetField=field(value.Value.ID);
      delete c.Data.Value;
    }
  }

  // The template's static references and GRS state now live at the root.
  function prune(s,names) {
    const n=s.Children.find(x=>x.Name.Data===names[0]);
    if (!n) return;
    if (names.length>1) prune(n,names.slice(1));
    if (!n.Children.length && !n.Components.Data.length && !get(s,'DynamicVariableSpace')) drop(n);
  }
  prune(item,['DV','Static']);
  prune(item,['GRSSystem','System','DV','State','IsShow']);

  const controls=new Map();
  function collect(n) {
    const button=n.components?.find(c=>c.type===F+'UIX.Button');
    if (button) controls.set(n.slot.name,button.fields);
    for (const ch of n.children||[]) collect(ch);
  }
  collect(definition);
  const logo=slots.find(s=>s.Name.Data==='trivrLogo'&&get(s,'UIX.Image'));
  for (const s of slots) {
    if (['Rear cover','Color panel rear cover'].includes(s.Name.Data) && !s.Children.includes(logo)) {
      const n=child(s,'trivrLogo');
      for (const name of ['UIX.RectTransform','UIX.Image']) {
        const values=Object.entries(get(logo,name).Data).filter(([,v])=>v?.ID).map(([k,v])=>[k,v.Data]);
        add(n,name,Object.fromEntries(values));
      }
    }
    const b=get(s,'UIX.Button')?.Data;
    if (!b) continue;
    const authored=controls.get(s.Name.Data);
    const tint=get(s,'UIX.Image')?.Data.Tint||get(s,'UIX.OutlinedArc')?.Data.FillColor;
    const toggle=get(s,'ButtonToggle');
    let visual;
    if (authored) {
      // Never repair the package's authored buttons only for ResoLoop.
      const name=s.Name.Data;
      assert.equal(b.ColorDrivers.Data.length,1,name);
      const style=b.ColorDrivers.Data[0];
      assert.equal(style.ColorDrive.Data,tint.ID,name);
      assert(!s.Children.some(n=>n.Name.Data==='Hover'),name);
      const {ColorDrive,...colors}=authored.ColorDrivers[0];
      for (const [key,v] of Object.entries(colors))
        assert.deepEqual(style[key].Data,Array.isArray(v)?[...v,'sRGB']:v,name+' '+key);
      if (authored.BaseColor)
        assert.deepEqual(b.BaseColor.Data.slice(0,4).map(Math.fround),authored.BaseColor.map(Math.fround),name);
      controls.delete(name);
    } else if (!b.ColorDrivers.Data[0]?.ColorDrive.Data) {
      const {ColorDrive,...colors}=driver(null);
      for (const [key,v] of Object.entries(colors)) if (Array.isArray(v)) colors[key]=[...v,'sRGB'];
      b.ColorDrivers.Data=[{ID:id(),ColorDrive:field(tint.ID),...data(colors)}];
      b.BaseColor.Data=tint.Data;
      references(tint.ID,(v,c)=>{
        if (type(c)==='BooleanValueDriver<colorX>') visual=c.Data;
        if (['BooleanValueDriver<colorX>','ValueMultiDriver<colorX>','ColorXMemberEditor','ValueCopy<colorX>'].includes(type(c)))
          v.Data=b.BaseColor.ID;
      });
      s.Children=s.Children.filter(n=>n.Name.Data!=='Hover');
    }
    if (toggle) {
      visual??=get(s,'BooleanValueDriver<colorX>')?.Data;
      if (!visual) {
        visual=add(s,'BooleanValueDriver<colorX>',{State:false,TargetField:b.BaseColor.ID,
          FalseValue:[0.16,0.20,0.25,1,'sRGB'],TrueValue:b.BaseColor.Data});
        references(b.BaseColor.ID,(v,c)=>{
          if (type(c)==='ValueMultiDriver<colorX>') v.Data=visual.TrueValue.ID;
        });
      }
      // The native camera button only drives its own face. Sidebar checkboxes
      // already own their multi-output display drivers in the typed record.
      const copy=s.Components.Data.find(c=>type(c)==='ValueCopy<bool>'&&c.Data.Target.Data===visual.State.ID);
      if (copy) remove(copy);
      toggle.Type=index('UIX.Checkbox');
      toggle.Data.TargetState=toggle.Data.TargetValue;
      delete toggle.Data.TargetValue;
      toggle.Data.CheckVisual=field(visual.State.ID);
    }
    const check=get(s,'UIX.Checkbox')?.Data;
    if (check) {
      b.SendSlotEvents.Data=true;
      if (!check.TargetState.Data) {
        const value=add(s,'ValueField<bool>',{Value:check.State.Data});
        references(check.State.ID,v=>v.Data=value.Value.ID);
        check.TargetState.Data=value.Value.ID;
      }
    }
  }
  assert.equal(controls.size,0,'Button absent from record: '+[...controls.keys()]);
  return tree;
}
module.exports={prepare,variable};
