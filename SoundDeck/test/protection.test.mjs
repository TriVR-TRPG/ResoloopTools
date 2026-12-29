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

test('a missing or ambiguous sample prevents a fresh deployment', () => {
  for (const matches of [[], [{ id: 'a' }, { id: 'b' }]]) {
    assert.throws(() => preflightProtection(cmd => {
      assert.equal(cmd, 'find')
      return matches
    }, null, ''), /Recursive Avatar Protector/)
  }
})

test('an installed deck needs no external source', () => {
  const run = (cmd, id) => {
    assert.deepEqual([cmd, id], ['inspect', 'local'])
    return binding()
  }
  assert.equal(preflightProtection(run, 'local', 'stale'), null)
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

test('the reference tool wraps the inspector pair and proxy separately', () => {
  const [inspector, selector, proxy] = binding().children
  let sample
  const run = (cmd, value, name, exact) => {
    if (cmd === 'find') {
      assert.deepEqual([value, exact], ['--name', '--exact'])
      sample = { id: 'sample', name, children: [
        { name: 'Inspector', isActive: false, children: [inspector, selector] },
        { name: 'Flux', children: [proxy] }
      ] }
      return [sample]
    }
    assert.deepEqual([cmd, value], ['inspect', 'sample'])
    return sample
  }
  assert.equal(preflightProtection(run, null, ''), 'sample')
})
