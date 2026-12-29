// Generate a self-contained ResoLoop item and its ProtoGraph bindings.
import { writeFileSync, mkdirSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

process.chdir(fileURLToPath(new URL('.', import.meta.url)))
const fe = '[FrooxEngine]FrooxEngine.'
const provider = fe + 'IAssetProvider<' + fe + 'AudioClip>'
const comp = (key, type, fields, initialFields) => ({ key, type: fe + type, fields, initialFields })
const slot = (key, name, components = [], children = [], props = {}) =>
  ({ slot: { key, name, ...props }, components, children })
const ref = key => '$component:' + key
const field = key => '$member:' + key
const box = (x, y, w, h) => ({
  AnchorMin: [0, 1], AnchorMax: [0, 1], OffsetMin: [x, -y-h], OffsetMax: [x+w, -y]
})
const fill = { AnchorMin: [0, 0], AnchorMax: [1, 1], OffsetMin: [0, 0], OffsetMax: [0, 0] }
const ui = (key, name, rect, components, children) =>
  slot(key, name, [comp(key+'-rect', 'UIX.RectTransform', rect), ...components], children)
const white = [0.94, 0.97, 1, 1], dim = [0.66, 0.74, 0.82, 1]
const base = [0.06, 0.09, 0.13, 1], surface = [0.11, 0.16, 0.21, 1]
const mint = [0.45, 0.95, 0.78, 1], blue = [0.56, 0.8, 1, 1]
const greenBg = [0.09, 0.29, 0.26, 1], blueBg = [0.13, 0.24, 0.4, 1]
const image = (key, color, hit = false) =>
  comp(key+'-image', 'UIX.Image', { Tint: color, InteractionTarget: hit })
function label(key, rect, text, size = 21, color = white, align = 'Left', mutable = false) {
  return ui(key+'-label', key+' label', rect, [comp(key+'-text', 'UIX.Text', {
    Size: size, Color: color, ParseRichText: false, InteractionTarget: false,
    HorizontalAlign: align, VerticalAlign: 'Middle', VerticalAutoSize: true, AutoSizeMin: 0,
    Content: mutable ? undefined : text
  }, mutable ? { Content: text } : undefined)])
}
function button(action, rect, text, bg, fg, row = false) {
  const key = 'btn-' + action
  const event = { Target: '$slot:logic', ExcludeDisabled: true }
  const tag = 'Deck/' + action
  const trigger = row
    ? comp(key+'-send', 'ButtonDynamicImpulseTriggerWithReference<'+fe+'Slot>', {
        ...event, PressedData: { Tag: tag, Reference: '$slot:template' }
      })
    : comp(key+'-send', 'ButtonDynamicImpulseTrigger', { ...event, PressedTag: tag })
  return ui(key, action, rect, [
    comp(key+'-image', 'UIX.Image', { InteractionTarget: true }, { Tint: bg }),
    comp(key+'-button', 'UIX.Button', { SendSlotEvents: true, ColorDrivers: [{
      ColorDrive: field(key+'-image.Tint'), TintColorMode: 'Explicit',
      NormalColor: bg, HighlightColor: [0.22,0.38,0.46,1],
      PressColor: [0.08,0.12,0.17,1], DisabledColor: base
    }] }), trigger
  ], [label(key, fill, text, 21, fg, 'Center', action === 'Kind')])
}

const space = name => comp(name+'-space', 'DynamicVariableSpace', { SpaceName: name, OnlyDirectBinding: true })
function variable(scope, name, type, fields = {}) {
  const key = scope + '-' + name.replace('.', '-')
  return slot(key, name, [comp(key+'-var', type, { VariableName: scope+'/'+name, ...fields })])
}
const trackText = (name, key) => variable('Track', name, 'DynamicField<string>', {
  TargetField: field(key+'-text.Content'), OverrideOnLink: false
})
const template = ui('template', 'Track', fill, [
  space('Track'), image('row', surface, true),
  comp('row-size', 'UIX.LayoutElement', {
    MinWidth: -1, MinHeight: -1, FlexibleWidth: -1, FlexibleHeight: -1,
    PreferredWidth: -1, PreferredHeight: 58
  })
], [
  slot('row-dv', 'DV', [], [
    trackText('Title', 'title'), trackText('Kind', 'btn-Kind'),
    variable('Track', 'Url', 'DynamicValueVariable<Uri>'),
    variable('Track', 'Clip', 'DynamicReferenceVariable<'+provider+'>')
  ]),
  button('Kind', box(8,6,92,46), 'BGM', base, blue, true),
  label('title', box(116,4,424,50), '', 22, white, 'Left', true),
  button('Play', box(552,6,114,46), '再生', greenBg, mint, true),
  button('Remove', box(676,6,84,46), '削除', [0.29,0.14,0.19,1], [1,0.72,0.74,1], true)
])
const rows = ui('rows', 'Tracks', { AnchorMin: [0,1], AnchorMax: [1,1], Pivot: [0.5,1] }, [
  comp('layout', 'UIX.VerticalLayout', {
    HorizontalAlign: 'Left', VerticalAlign: 'Top', ForceExpandWidth: true, ForceExpandHeight: false, Spacing: 6
  }),
  comp('fit', 'UIX.ContentSizeFitter', { HorizontalFit: 'Disabled', VerticalFit: 'PreferredSize' }),
  comp('scroll', 'UIX.ScrollRect', {
    ViewportOverride: ref('viewport-rect'), VerticalAlign: 'Top', HorizontalAlign: 'Left'
  }, { NormalizedPosition: [0,0] })
])
const viewport = ui('viewport', 'Viewport', box(26,312,768,314), [
  image('viewport', [0.045,0.07,0.1,1], true), comp('mask','UIX.Mask',{ ShowMaskGraphic: true })
], [rows])

const channels = ['Music', 'Effect']
function player(key) {
  // A single output for each channel. The inactive player has no source.
  return slot(key, key === 'Music' ? 'BGM' : 'SE', [
    comp(key+'-video', 'VideoTextureProvider', { PreferAudioOnly: true, Stream: false, Volume: 1 }),
    comp(key+'-clip', 'AudioClipPlayer'),
    comp(key+'-out', 'AudioOutput', {
      SpatialBlend: 0, Spatialize: false, AudioTypeGroup: 'Multimedia'
    }, { Volume: 0.25 }),
    comp(key+'-switch', 'BooleanReferenceDriver<'+fe+'IWorldAudioDataSource>', {
      TargetReference: field(key+'-out.Source'), FalseTarget: ref(key+'-video'), TrueTarget: ref(key+'-clip')
    }, { State: false })
  ])
}
function channel(key, x, kind, repeat, bg, fg) {
  return ui(key+'-panel', kind, box(x,74,376,106), [image(key, surface)], [
    label(key+'-kind', box(16,8,66,36), kind, 25, fg),
    label(key+'-mode', box(87,10,132,32), repeat, 17, dim),
    label(key+'-now', box(16,46,342,50), '停止中', 22, white, 'Left', true),
    button('Stop'+kind, box(266,8,100,38), '停止', bg, fg)
  ])
}
const panel = ui('panel', 'Panel', fill, [image('panel', base, true)], [
  label('brand', box(26,10,230,52), 'SoundDeck', 34),
  label('status', box(242,12,552,48), '動画・音声プレイヤーを手に持って追加', 19, mint, 'Right', true),
  channel('Music', 26, 'BGM', 'ループ', greenBg, mint),
  channel('Effect', 418, 'SE', '1 回', blueBg, blue),
  button('AddBGM', box(26,194,376,56), '＋  BGM に追加', greenBg, mint),
  button('AddSE', box(418,194,376,56), '＋  SE に追加', blueBg, blue),
  label('list', box(28,260,160,44), '登録リスト', 21),
  label('help', box(198,260,595,44), '左の種別を押して変更   /   同じ種別は再生時に切替', 17, dim, 'Right'),
  viewport
])
const canvas = slot('canvas', 'Canvas', [
  comp('canvas-ui', 'UIX.Canvas', {
    Size: [820,652], AcceptRemoteTouch: true, AcceptPhysicalTouch: true, IgnoreTouchesFromBehind: true
  })
], [panel], { scale: [0.001,0.001,0.001] })
const logic = slot('logic', 'System', [], ['Left','Right'].map(side =>
  slot(side+'-node', side, [
    comp(side+'-hand', 'ValueField<[Renderite.Shared]Renderite.Shared.BodyNode>', { Value: side+'Hand' })
  ])))
const item = slot('item', 'SoundDeck', [
  comp('root', 'ObjectRoot'),
  comp('off', 'ValueField<bool>', { Value: false }),
  comp('hide', 'ValueCopy<bool>', { Source: field('off.Value'), Target: '$slot-member:templates.IsActive', WriteBack: false }),
  comp('grab','Grabbable',{Scalable: true}), space('SoundDeck')
], [
  slot('dv', 'DV', [], channels.map(key => variable('SoundDeck', key+'.Clip', 'DynamicReference<'+provider+'>', {
    TargetReference: field(key+'-clip.Clip'), OverrideOnLink: false
  }))),
  slot('players', 'Players', [], channels.map(player)),
  logic, canvas, slot('templates', 'Templates', [], [template])
], { parent: 'Root', position: [2.0,1.78,1.4], scale: [1,1,1], managedFields: [] })

const source = target => ({ mode:'source', target })
const bindings = {
  Root: source('$slot:item'), Rows: source('$slot:rows'), Template: source('$slot:template'),
  LeftHand: source(field('Left-hand.Value')), RightHand: source(field('Right-hand.Value')),
  Status: source(field('status-text.Content'))
}
for (const key of channels) {
  bindings[key] = source(ref(key+'-video'))
  bindings[key+'Clip'] = source(ref(key+'-clip'))
  bindings[key+'Url'] = source(field(key+'-video.URL'))
  bindings[key+'UseClip'] = source(field(key+'-switch.State'))
  bindings[key+'Title'] = { mode:'drive', target: field(key+'-now-text.Content') }
}
mkdirSync('content', { recursive:true })
const save = (file, obj) => writeFileSync(file, JSON.stringify(obj, null, 2)+'\n')
save('content/sounddeck.json', { schemaVersion:'1', ownership:{key:'sounddeck'}, ...item })
save('flux/modules.json', {
  schemaVersion:'1', projectDirectory:'.', parent:'$slot:logic',
  worldState:'../.resoloop/state/sounddeck.json', deployState:'../.resoloop/flux-state/sounddeck.json',
  modules:[{ name:'Deck', module:'Deck', source:'Deck.pg', bindings }]
})
