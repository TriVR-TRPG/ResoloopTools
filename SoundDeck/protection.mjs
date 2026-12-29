// ResoniteLink exposes delegate targets but cannot author their method bindings.
// Copy the linked native components together so Resonite remaps both delegates.
import { copyFileSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs'

const sampleName = 'Recursive Avatar Protector by <color=#5bf>esnya</color> v0.1.1'
const bindingPath = /(?:^|\/)SoundDeck V[^/]+\/System\/Save protection\/Binding$/
const missingDeck = '警告: 保存保護の接続を移植できる旧版の SoundDeck がワールドに見つかりません。'
const sampleFallback = '代わりに Recursive Avatar Protector v0.1.1 の接続を確認します。'
const read = file => JSON.parse(readFileSync(file, 'utf8'))
const one = (list, description) => {
  if (list.length !== 1) throw Error('Expected exactly one ' + description)
  return list[0]
}
const child = (n, name) => one(n.children.filter(x => x.name === name), name)
const part = (n, type) => one(n.components.filter(c => c.type.includes('.'+type)), type)
function connections(root) {
  const sample = root.name === sampleName
  const tools = sample ? child(root,'Inspector') : root
  const inspectorSlot = child(tools,'Inspector')
  const selectorSlot = child(tools,'Component Selector')
  const nodeSlot = child(sample ? child(root,'Flux') : root,'SyncMethodProxy_0007`3')
  const inspector = part(inspectorSlot,'SceneInspector')
  const selector = part(selectorSlot,'ComponentSelector')
  const method = part(nodeSlot,'SyncMethodProxy_0007')
  const action = part(nodeSlot,'GlobalDelegate')
  if (method.members.Method.targetId !== action.id ||
      action.members.Delegate.targetId !== selector.id ||
      selector.members.ComponentSelected.targetId !== inspector.id ||
      nodeSlot.components.length !== 2 || nodeSlot.children.length) {
    throw Error('Unexpected ComponentSelector wiring')
  }
  return {inspectorSlot, selectorSlot, inspector, selector, method}
}

function validateSource(source, id) {
  if (source.id !== id || (source.name !== sampleName && source.name !== 'Binding')) {
    throw Error('Expected a protection source slot ID for Binding or the reference tool')
  }
  const wiring = connections(source)
  const hidden = source.name === sampleName ? !child(source,'Inspector').isActive
    : !wiring.inspectorSlot.isActive && !wiring.selectorSlot.isActive
  if (!hidden || wiring.inspector.members.ComponentView.targetId) throw Error('Use an idle protection source')
  return source
}

function inspectSource(run, id) {
  return validateSource(run('inspect', id, '--depth', '3', '--members'), id)
}

// Match only SoundDeck's own Binding, never an unrelated slot with the same name.
function previousBindings(run, bridgeId, warn) {
  const candidates = run('find', '--name', 'Binding', '--exact')
    .filter(slot => slot.id !== bridgeId && bindingPath.test(slot.path))
  return candidates.filter(({ id }) => {
    const source = run('inspect', id, '--depth', '3', '--members')
    try {
      validateSource(source, id)
      return true
    } catch (error) {
      warn(`警告: 旧版の Binding (${id}) は使用できません。 ${error.message}`)
      return false
    }
  })
}

// Resolve dependencies before creating the panel. An installed item is self-contained.
export function preflightProtection(run, bridgeId, sourceId = process.env.SOUNDDECK_PROTECTION_SOURCE, warn = console.warn) {
  if (bridgeId) {
    const bridge = run('inspect', bridgeId, '--depth', '2', '--members')
    if (bridge.children.length) {
      connections(bridge)
      return null
    }
  }
  if (sourceId) {
    const source = inspectSource(run, sourceId)
    if (source.name === sampleName && !previousBindings(run, bridgeId, warn).length) warn(missingDeck + sampleFallback)
    return source.id
  }
  const decks = previousBindings(run, bridgeId, warn)
  if (decks.length === 1) return decks[0].id
  if (decks.length > 1) {
    const choices = decks.map(slot => `${slot.id} (${slot.path})`).join(', ')
    throw Error('移植元が複数あります。SOUNDDECK_PROTECTION_SOURCE に使用する Binding の ID を指定してください。 ' + choices)
  }
  const samples = run('find','--name',sampleName,'--exact')
  if (samples.length !== 1) {
    warn(missingDeck + '保存保護ボタン付きの旧版を1台取り出してから再実行してください。')
    throw Error('Recursive Avatar Protector v0.1.1 も1台に特定できません。配置を中止します。')
  }
  warn(missingDeck + sampleFallback)
  return inspectSource(run, samples[0].id).id
}

export function installProtection(run, state, sourceId) {
  const { slots, components: ids } = read(state)
  const inspect = (id, depth=0) => run('inspect', id, '--depth', String(depth), '--members')
  const set = (component, field, value) => run('component','set',component,field,String(value))
  const storage = slots.bridge.id
  const stage = slots.staging.id
  let dest = inspect(storage,2)
  if (dest.parentId !== slots.guard.id || inspect(stage).parentId !== slots.templates.id || inspect(slots.templates.id).isActive) {
    throw Error('Unexpected protection setup hierarchy')
  }
  const installing = dest.children.length === 0
  if (installing) {
    if (!sourceId) throw Error('Protection binding disappeared after preflight. Check the deployment target.')
    const source = inspectSource(run, sourceId)
    if (inspect(stage,1).children.length) throw Error('Check existing staging contents before retrying')
    const dir = mkdtempSync('build/binding-')
    const save = (name, data) => writeFileSync(dir+'/'+name,JSON.stringify(data))
    const inputs = read(state)
    inputs.slots.sample = {id:sourceId, path:source.name, pathSegments:[source.name], runtimeRelocatable:false}
    save('inputs.json', inputs)
    copyFileSync('CopyBridge.pg',dir+'/CopyBridge.pg')
    const src = target => ({mode:'source', target})
    save('copy.json',{schemaVersion:'1', projectDirectory:'.',parent:'$slot:logic',
      worldState:'inputs.json',deployState:'copy-state.json',modules:[{
        name:'CopyBridge',module:'CopyBridge',source:'CopyBridge.pg',bindings:{
          Source:src('$slot:sample'), Staging:src('$slot:staging'),
          Storage:src('$slot:bridge'), Run:src('$member:copy-bridge.Value')
        }
      }]})
    const spec = dir+'/copy.json'
    if (!run('flux','validate-manifest',spec).valid) throw Error('Invalid protection installer')
    const result = run('flux','deploy-manifest',spec,'--state',dir+'/inputs.json')
    if (!result.success) throw Error('Could not prepare protection binding')
    const helper = inspect(read(dir+'/copy-state.json').modules.CopyBridge.slotId)
    if (helper.name !== 'CopyBridge.pg' || helper.parentId !== slots.logic.id) throw Error('Unexpected installer slot')
    try {
      set(ids['copy-bridge'].id,'Value',true)
      dest = inspect(storage,2)
      connections(dest)
    } finally {
      set(ids['copy-bridge'].id,'Value',false)
      run('slot','delete',helper.id,'--yes')
    }
  }
  const {inspectorSlot,selectorSlot,inspector,selector,method} = connections(dest)
  if (dest.children.length !== 3 || inspectorSlot.isActive || selectorSlot.isActive) throw Error('Unexpected binding slots')
  const point = (component, field, id) => {
    if (component.members[field].targetId !== id) set(component.id,field,id)
  }
  point(inspector,'Root',storage)
  point(method,'Arg2',ids['protect-type'].id)
  const discard = inspect(stage,1).children
  if (discard.length) {
    const copy = one(discard,'staged copy')
    if (!installing || copy.parentId !== stage || ![sampleName,'Binding'].includes(copy.name) || copy.id === storage) {
      throw Error('Unexpected staged slot')
    }
    run('slot','delete',copy.id,'--yes')
  }
  // Only strip the copied UI at installation. Leave later user edits intact.
  for (const [slot, keep] of [[inspectorSlot,inspector],[selectorSlot,selector]]) {
    if (slot.parentId !== storage) throw Error('Not a local copy')
    if (!installing) continue
    for (const c of slot.children) run('slot','delete',c.id,'--yes')
    for (const c of slot.components.filter(c=>c.id!==keep.id).sort((a,b)=>
      Number(a.type.endsWith('.RectTransform'))-Number(b.type.endsWith('.RectTransform')))) {
      run('component','remove',c.id,'--yes')
    }
  }
  const target = () => part(inspect(slots['SoundDeck-Protection-Target'].id),'DynamicReference<')
  const event = () => one(inspect(slots.guard.id).components.filter(c => c.id === ids['protect-event'].id),'protection event')
  point(target(),'TargetReference',inspector.members.ComponentView.id)
  point(event(),'OnTriggered',method.id)
  const checked = connections(inspect(storage,2))
  if (checked.method.members.Next.targetId || checked.method.members.Arg2.targetId !== ids['protect-type'].id ||
      checked.inspector.members.ComponentView.targetId || checked.inspector.members.Root.targetId !== storage ||
      target().members.TargetReference.targetId !== inspector.members.ComponentView.id || event().members.OnTriggered.targetId !== method.id) {
    throw Error('Invalid protection binding')
  }
  if (!part(inspect(slots.guard.id),'ValueField<bool>').members.Value.value) set(ids['guard-ready'].id,'Value',true)
  console.log('Verified local SimpleAvatarProtection binding')
}
