import assert from 'node:assert/strict'
import test from 'node:test'
import { preflightProtection } from '../protection.mjs'

function binding() {
  const target = targetId => ({ targetId })
  const slot = (name, ...components) => ({ name, isActive: false, children: [], components })
  return {
    id: 'local', name: 'Binding', children: [
      slot('Inspector', { id: 'inspector', type: 'FrooxEngine.SceneInspector',
        members: { ComponentView: target(null) } }),
      slot('Component Selector', { id: 'selector', type: 'FrooxEngine.ComponentSelector',
        members: { ComponentSelected: target('inspector') } }),
      slot('SyncMethodProxy_0007`3',
        { type: 'Nodes.SyncMethodProxy_0007', members: { Method: target('delegate') } },
        { id: 'delegate', type: 'Nodes.GlobalDelegate', members: { Delegate: target('selector') } })
    ]
  }
}

const oldDeck = { id: 'local', path: 'Root/SoundDeck V1.0.0/System/Save protection/Binding' }
const unexpectedWarning = message => assert.fail(message)

test('an earlier SoundDeck is found before looking for the sample', () => {
  const run = (cmd, id, name, exact) => {
    if (cmd === 'find') {
      assert.deepEqual([id, name, exact], ['--name', 'Binding', '--exact'])
      return [oldDeck, { id: 'other', path: 'Root/Other/System/Save protection/Binding' }]
    }
    assert.deepEqual([cmd, id], ['inspect', 'local'])
    return binding()
  }
  assert.equal(preflightProtection(run, null, '', unexpectedWarning), oldDeck.id)
})

test('multiple usable decks require an explicit choice', () => {
  const run = (cmd, id) => cmd === 'find'
    ? [oldDeck, { id: 'dev', path: 'Root/Folder/SoundDeck V1.0.0-dev/System/Save protection/Binding' }]
    : { ...binding(), id }
  assert.throws(() => preflightProtection(run, null, '', unexpectedWarning), /SOUNDDECK_PROTECTION_SOURCE.*local.*dev/)
  assert.equal(preflightProtection(run, null, 'dev', unexpectedWarning), 'dev')
})

test('a missing deck warns before a missing or ambiguous sample stops deployment', () => {
  for (const matches of [[], [{ id: 'a' }, { id: 'b' }]]) {
    const warnings = []
    assert.throws(() => preflightProtection((cmd, flag, name) => {
      assert.equal(cmd, 'find')
      if (name === 'Binding') return []
      return matches
    }, null, '', message => warnings.push(message)), /Recursive Avatar Protector/)
    assert.equal(warnings.length, 1)
    assert.match(warnings[0], /警告.*旧版.*SoundDeck.*取り出し/)
  }
})

test('the empty destination and an unwired older item are not sources', () => {
  const warnings = []
  const run = (cmd, id, name) => {
    if (cmd === 'find') return name === 'Binding' ? [oldDeck, { ...oldDeck, id: 'empty' }] : []
    return { id, name: 'Binding', children: [] }
  }
  assert.throws(() => preflightProtection(run, 'empty', '', message => warnings.push(message)), /Recursive Avatar Protector/)
  assert.match(warnings[0], /local/)
  assert.match(warnings[1], /旧版.*SoundDeck/)
  assert.equal(warnings.length, 2)
})

test('an installed deck needs no external source', () => {
  const run = (cmd, id) => {
    assert.deepEqual([cmd, id], ['inspect', 'local'])
    return binding()
  }
  assert.equal(preflightProtection(run, 'local', 'stale', unexpectedWarning), null)
})

test('an empty destination can use a verified, idle Binding', () => {
  const source = binding()
  const run = (cmd, id) => {
    assert.equal(cmd, 'inspect')
    return id === 'empty' ? { children: [] } : source
  }
  const check = () => preflightProtection(run, 'empty', source.id)
  assert.equal(check(), source.id)
  source.children[0].components[0].members.ComponentView.targetId = 'busy'
  assert.throws(check, /idle/)
  source.children[1].components[0].members.ComponentSelected.targetId = 'other'
  assert.throws(check, /wiring/)
})

test('a valid reference tool still works with a missing-deck warning', () => {
  const [inspector, selector, proxy] = binding().children
  const warnings = []
  let sample
  const run = (cmd, value, name, exact) => {
    if (cmd === 'find') {
      assert.deepEqual([value, exact], ['--name', '--exact'])
      if (name === 'Binding') return []
      sample = { id: 'sample', name, children: [
        { name: 'Inspector', isActive: false, children: [inspector, selector] },
        { name: 'Flux', children: [proxy] }
      ] }
      return [sample]
    }
    assert.deepEqual([cmd, value], ['inspect', 'sample'])
    return sample
  }
  assert.equal(preflightProtection(run, null, '', message => warnings.push(message)), 'sample')
  assert.match(warnings[0], /警告.*旧版.*SoundDeck.*Recursive Avatar Protector/)
  assert.equal(warnings.length, 1)
})
