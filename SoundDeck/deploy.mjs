// Run from any directory. build.mjs switches to this project before writing files.
import './build.mjs'
import { existsSync, mkdirSync, readFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'

const mode = process.argv[2] ?? 'diff'
if (!['build', 'diff', 'apply'].includes(mode)) throw Error('Usage: node deploy.mjs [build|diff|apply]')
const ui = 'content/sounddeck.json'
const flux = 'flux/modules.json'
const state = '.resoloop/state/sounddeck.json'
const read = file => JSON.parse(readFileSync(file, 'utf8'))
const name = read(ui).slot.name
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
  const unused = editors.filter(c => c !== active)
  if (unused.length === 0) return
  if (unused.length !== 1 || Object.values(unused[0].members).some(m => m.targetId)) {
    throw Error('Unexpected extra title editor')
  }
  run('component', 'remove', unused[0].id, '--yes')
}

function check() {
  const connected = mode !== 'build'
  if (connected && !process.env.RESONITE_LINK_URL) throw Error('Set RESONITE_LINK_URL to the development world.')
  const validated = run('validate', ui, '--brief', ...(connected ? ['--strict'] : []))
  if (!validated.valid || !run('flux', 'validate-manifest', flux).valid) throw Error('Invalid manifest')
  console.log('Validated', validated.slots, 'slots and', validated.components, 'components')
  mkdirSync('build', { recursive: true })
  run('flux', 'build', 'flux/Deck.pg', '--project', 'flux', '--out', 'build/Deck.brson')
  console.log('Built build/Deck.brson')
  if (!connected) return

  const matches = run('find', '--name', name, '--exact')
  if (existsSync(state)) {
    const item = run('inspect', '$slot:item', '--state', state, '--depth', '0')
    const previousName = read(state).slots.item.pathSegments.at(-1)
    if (![name, previousName].includes(item.name) || item.parentId !== 'Root' ||
        matches.some(m => m.id !== item.id)) {
      throw Error('The checkpoint does not identify the expected development item.')
    }
  } else if (matches.length) {
    throw Error('SoundDeck already exists. Check the deployment state and world.')
  }
  const plan = () => run('diff', ui, '--state', state, '--brief')
  const changes = plan()
  const { creates, updates, renames, deletes } = changes
  console.log(process.env.RESONITE_LINK_URL, name, { creates, updates, renames, deletes })
  const safeRename = renames === 1 && changes.operations.some(op =>
    op.action === 'rename' && op.key === 'item' && op.path === 'Root/'+name)
  if (!changes.valid || deletes || (renames && !safeRename)) throw Error('Review the plan before changing the world.')
  if (mode !== 'apply') return

  run('apply', ui, '--state', state, '--brief')
  checkTitleEditor()
  const deployment = run('flux', 'deploy-manifest', flux, '--state', state)
  if (!deployment.success) throw Error('Flux deployment failed')
  console.log('Deck', deployment.modules[0].action)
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
