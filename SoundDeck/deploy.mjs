// Run from any directory. build.mjs switches to this project before writing files.
import './build.mjs'
import { installProtection, preflightProtection } from './protection.mjs'
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'

const mode = process.argv[2] ?? 'diff'
if (!['build', 'diff', 'apply'].includes(mode)) throw Error('Usage: node deploy.mjs [build|diff|apply]')
const ui = 'build/sounddeck-deploy.json'
const flux = 'flux/modules.json'
const state = '.resoloop/state/sounddeck.json'
const read = file => JSON.parse(readFileSync(file, 'utf8'))
const document = read('content/sounddeck.json')
const name = document.slot.name
process.env.DOTNET_ROLL_FORWARD = 'LatestMajor'

function run(...args) {
  const result = spawnSync('resoloop', [...args, '--json'], {
    encoding: 'utf8', windowsHide: true, maxBuffer: 16 * 1024 * 1024
  })
  if (result.error) throw result.error
  const lines = (result.stdout + '\n' + result.stderr).split(/\r?\n/)
  const line = lines.findLast(l => l.startsWith('{"ok":'))
  if (!line) throw Error(lines.join('\n'))
  const { ok, data, error } = JSON.parse(line)
  if (!ok || result.status !== 0) throw Error(JSON.stringify(error ?? lines, null, 2))
  return data
}

// UIX.TextField.OnAttach creates its own TextEditor before the declared binding is set.
// Check the complete chain before removing an unused, unbound editor on the template.
function checkTitleEditor() {
  const { components } = read(state)
  const face = run('inspect', '$slot:rename', '--depth', '0', '--members', '--state', state)
  const editors = face.components.filter(c => c.type === '[FrooxEngine]FrooxEngine.TextEditor')
  const field = face.components.find(c => c.id === components['rename-field'].id)
  const active = editors.find(c => c.id === field?.members.Editor.targetId)
  if (active?.id !== components['rename-editor'].id ||
      active.members.Text.targetId !== components['title-text'].id) {
    throw Error('Unexpected title input binding')
  }
  if (active.members.Undo.value !== true) throw Error('Title editor undo is disabled')
  const unused = editors.filter(c => c !== active)
  if (unused.length === 0) return
  if (unused.length !== 1 || Object.values(unused[0].members).some(m => m.targetId)) {
    throw Error('Unexpected extra title editor')
  }
  run('component', 'remove', unused[0].id, '--yes')
}

// A world-space reparent can leave sub-epsilon differences that diff ignores.
// Reset generated data slots and row copies. Preserve placement, canvas scale,
// audio emitter positions and the compiler's spatial layout of ProtoFlux nodes.
function normalizeLayout() {
  const { slots } = read(state)
  const managed = new Set(Object.values(slots).map(slot => slot.id))
  const spatial = new Set(['item','canvas','players','Music','Effect'].map(key => slots[key].id))
  const deckId = read('.resoloop/flux-state/sounddeck.json').modules.Deck.slotId

  function* changed(node, rows = false, fluxAssets = false) {
    if (node.isReferenceOnly) return
    const { position: p, rotation: q, scale: s } = node
    const track = rows && (node.name === 'DV' || node.components.some(c =>
      c.type.endsWith('.UIX.RectTransform') || c.type.includes('.Dynamic')))
    const data = managed.has(node.id) || track || node.id === deckId || fluxAssets
    if (data && !spatial.has(node.id) &&
        (p.x !== 0 || p.y !== 0 || p.z !== 0 || q.x !== 0 || q.y !== 0 || q.z !== 0 ||
         q.w !== 1 || s.x !== 1 || s.y !== 1 || s.z !== 1)) yield node.id
    for (const child of node.children) {
      const assets = node.id === deckId && ['Assets: Heap','Assets: Templates'].includes(child.name)
      yield* changed(child, rows || node.id === slots.rows.id, fluxAssets || assets)
    }
  }
  const inspect = () => run('inspect', slots.item.id, '--depth', '16')
  const pending = [...changed(inspect())]
  if (!pending.length) return
  console.log('Resetting', pending.length, 'local transforms')
  for (const id of pending) {
    run('slot', 'set', id, '--position', '0,0,0', '--rotation', '0,0,0,1', '--scale', '1,1,1')
  }
  if ([...changed(inspect())].length) throw Error('Unexpected local transform')
}

function check() {
  const connected = mode !== 'build'
  if (connected && !process.env.RESONITE_LINK_URL) throw Error('Set RESONITE_LINK_URL to the development world.')
  const dv = document.children.find(n => n.slot.key === 'dv')
  const metadata = key => dv.children.find(n => n.slot.name === 'Static.'+key).components[0]
  const isRelease = !metadata('Version').fields.Value.endsWith('-dev')
  if (isRelease) {
    metadata('PublishedAt').initialFields.Value = new Date().toISOString()
  }
  mkdirSync('build', { recursive: true })
  writeFileSync(ui, JSON.stringify(document))
  const validated = run('validate', ui, '--brief', ...(connected ? ['--strict'] : []))
  if (!validated.valid || !run('flux', 'validate-manifest', flux).valid) throw Error('Invalid manifest')
  console.log('Validated', validated.slots, 'slots and', validated.components, 'components')
  run('flux', 'build', 'flux/Deck.pg', '--project', 'flux', '--out', 'build/Deck.brson')
  run('flux', 'build', 'CopyBridge.pg', '--project', '.', '--out', 'build/CopyBridge.brson')
  console.log('Built build/Deck.brson and build/CopyBridge.brson')
  if (!connected) return

  const matches = run('find', '--name', name, '--exact')
  if (existsSync(state)) {
    const item = run('inspect', '$slot:item', '--state', state, '--depth', '0')
    const recorded = read(state).slots.item
    const previousName = recorded.pathSegments.at(-1)
    if (item.id !== recorded.id || item.name !== previousName || item.parentId !== 'Root' ||
        matches.some(m => m.id !== item.id)) {
      throw Error('The checkpoint does not identify the expected development item.')
    }
    // PublishedAt is initialized only when creating the item.
    if (previousName !== name && (isRelease || !previousName.endsWith('-dev'))) {
      throw Error('Use a separate working copy and checkpoint for each release.')
    }
  } else if (matches.length) {
    throw Error('SoundDeck already exists. Check the deployment state and world.')
  }
  const plan = () => run('diff', ui, '--state', state, '--brief')
  const changes = plan()
  const { creates, updates, renames, deletes } = changes
  console.log(process.env.RESONITE_LINK_URL, name, { creates, updates, renames, deletes })
  const renameOps = changes.operations.filter(op => op.action === 'rename')
  const allowedRename = op => {
    if (op.key === 'item') return op.path === 'Root/'+name
    if (op.key === 'SoundDeck-ToolName' || op.key === 'SoundDeck-Version') {
      const key = op.key.slice('SoundDeck-'.length)
      return op.path === `Root/${name}/DV/Static.${key}` &&
        run('inspect', '$slot:'+op.key, '--state', state, '--depth', '0').name === key
    }
    const parent = op.key === 'logo' ? 'Assets' : op.key === 'rear-logo' ? 'Canvas/Panel/Rear cover' : null
    if (!parent || op.path !== `Root/${name}/${parent}/trivrLogo`) return false
    return run('inspect', '$slot:'+op.key, '--state', state, '--depth', '0').name === 'Logo'
  }
  if (!changes.valid || deletes || renameOps.length !== renames || !renameOps.every(allowedRename)) {
    throw Error('Review the plan before changing the world.')
  }
  const newBridge = changes.operations.some(op => op.action === 'create' && op.key === 'bridge')
  const bridgeId = !newBridge && existsSync(state) ? read(state).slots.bridge?.id : null
  const sourceId = preflightProtection(run, bridgeId)
  if (sourceId) console.log('保存保護の移植元:', sourceId)
  if (mode !== 'apply') return

  run('apply', ui, '--state', state, '--brief')
  checkTitleEditor()
  installProtection(run, state, sourceId)
  const deployment = run('flux', 'deploy-manifest', flux, '--state', state)
  if (!deployment.success) throw Error('Flux deployment failed')
  console.log('Deck', deployment.modules[0].action)
  normalizeLayout()
  const after = plan()
  if (!after.valid || after.creates || after.updates || after.deletes || after.renames) {
    throw Error('Unexpected changes after deployment')
  }
  const players = run('inspect', '$slot:players', '--depth', '1', '--members', '--state', state)
  const { components, slots } = read(state)
  for (const key of ['Music', 'Effect']) {
    const channel = players.children.find(slot => slot.id === slots[key].id)
    const part = suffix => channel.components.find(c => c.id === components[key+suffix].id)
    const output = part('-out')
    if (part('-loader')?.members.Asset.targetId !== part('-video').id) {
      throw Error('Missing video asset reference for '+key)
    }
    const sources = ['-clip', '-video'].map(suffix => components[key+suffix].id)
    if (!sources.includes(output?.members.Source.targetId)) throw Error('Unexpected output source for '+key)
  }
  console.log('Verified both outputs and zero pending changes')
}
check()
