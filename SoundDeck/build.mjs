// Generate a self-contained ResoLoop item and its ProtoGraph bindings.
import { writeFileSync, mkdirSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

process.chdir(fileURLToPath(new URL('.', import.meta.url)))
const toolName = 'SoundDeck'
const version = '1.1'
const displayName = toolName + ' V' + version
const logo = 'resdb:///57bd1e174e8560b3a6660eeca8ee30b801048687851057bf081266ef9b65c8e2.png'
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
  const trigger = action === 'Edit'
    ? comp('edit-check', 'UIX.Checkbox', {
        TargetState: field('SoundDeck-Edit-var.Value'), CheckVisual: field('edit-color.State')
      })
    : row
    ? comp(key+'-send', 'ButtonDynamicImpulseTriggerWithReference<'+fe+'Slot>', {
        ...event, PressedData: { Tag: tag, Reference: '$slot:template' }
      })
    : comp(key+'-send', 'ButtonDynamicImpulseTrigger', { ...event, PressedTag: tag })
  const toggle = action === 'Edit'
  return ui(key, action, rect, [
    comp(key+'-image', 'UIX.Image', { InteractionTarget: true }, { Tint: bg }),
    comp(key+'-button', 'UIX.Button', { SendSlotEvents: true, ColorDrivers: [{
      ColorDrive: field(key+'-image.Tint'), TintColorMode: 'Explicit',
      NormalColor: toggle ? [0.84,0.84,0.84,1] : bg,
      HighlightColor: toggle ? white : [0.22,0.38,0.46,1],
      PressColor: toggle ? dim : [0.08,0.12,0.17,1], DisabledColor: base
    }] }), trigger,
    ...(toggle ? [comp('edit-color', 'BooleanValueDriver<colorX>', {
      TargetField: field(key+'-button.BaseColor'), FalseValue: bg, TrueValue: [0.08,0.51,0.36,1]
    })] : [])
  ], [label(key, fill, text, 21, fg, 'Center', action === 'Kind')])
}

const space = name => comp(name+'-space', 'DynamicVariableSpace', { SpaceName: name, OnlyDirectBinding: true })
function variable(scope, name, type, fields = {}, initial) {
  const key = scope + '-' + name.replace('.', '-')
  return slot(key, name, [comp(key+'-var', type, { VariableName: scope+'/'+name, ...fields }, initial)])
}
const trackText = (name, key) => variable('Track', name, 'DynamicField<string>', {
  TargetField: field(key+'-text.Content'), OverrideOnLink: false
})
const template = ui('template', 'Track', fill, [
  space('Track'), image('row', surface, true),
  // Keep play and stop in place when editing. Delete takes the end of the title area.
  comp('edit-visible', 'DynamicValueVariableDriver<bool>', {
    VariableName: 'SoundDeck/Edit', Target: field('edit-targets.Value'), DefaultValue: false
  }),
  comp('edit-targets', 'ValueMultiDriver<bool>', {
    Drives: ['$slot-member:btn-Remove.IsActive', field('title-width.State')]
  }),
  comp('title-width', 'BooleanValueDriver<float2>', {
    TargetField: field('title-label-rect.OffsetMax'), FalseValue: [552,-4], TrueValue: [454,-4]
  }),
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
  label('title', { ...box(116,4,436,50), OffsetMax: undefined }, '', 22, white, 'Left', true),
  button('Play', box(566,6,94,46), '再生', greenBg, mint, true),
  button('Stop', box(668,6,92,46), '停止', blueBg, blue, true),
  button('Remove', box(466,6,88,46), '削除', [0.29,0.14,0.19,1], [1,0.72,0.74,1], true)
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
    // AudioOutput.Source does not keep a VideoTexture loaded. Hold it only on the two shared providers.
    comp(key+'-loader', 'AssetLoader<'+fe+'VideoTexture>', { Asset: ref(key+'-video') }),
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
// Write the panel depth on both faces so other transparent canvases are occluded.
function cover(side) {
  return comp(side+'-material', 'UI_UnlitMaterial', {
    Sidedness: side, ZWrite: 'On', ZTest: 'LessOrEqual', AlphaClip: true, AlphaCutoff: 0.01,
    OffsetFactor: 1, OffsetUnits: 100
  })
}
const assets = slot('assets', 'Assets', [], [
  slot('front', 'Front', [cover('Front')]),
  slot('back', 'Back', [cover('Back')]),
  slot('logo', 'Logo', [
    comp('logo-texture', 'StaticTexture2D', { URL: logo }),
    comp('logo-sprite', 'SpriteProvider', { Texture: ref('logo-texture') }),
    comp('logo-material', 'UI_UnlitMaterial', {
      Sidedness: 'Back', ZWrite: 'Auto', ZTest: 'LessOrEqual', AlphaClip: true,
      AlphaCutoff: 0.01, OffsetFactor: -1, OffsetUnits: 0
    })
  ])
])
const rear = ui('rear', 'Rear cover', fill, [
  comp('rear-image', 'UIX.Image', { Material: ref('Back-material'), Tint: base, InteractionTarget: false })
], [
  ui('rear-logo', 'Logo', box(255,171,310,310), [
    comp('logo-image', 'UIX.Image', {
      Sprite: ref('logo-sprite'), Material: ref('logo-material'), PreserveAspect: true,
      FlipHorizontally: true, InteractionTarget: false, Tint: white
    })
  ])
])
const panel = ui('panel', 'Panel', fill, [
  comp('panel-image', 'UIX.Image', { Material: ref('Front-material'), Tint: base, InteractionTarget: true })
], [
  rear,
  label('brand', box(26,10,236,52), displayName, 28, white, 'Left', true),
  label('status', box(270,12,524,48), '動画・音声プレイヤーを手に持って追加', 19, mint, 'Right', true),
  channel('Music', 26, 'BGM', 'ループ', greenBg, mint),
  channel('Effect', 418, 'SE', '1 回', blueBg, blue),
  button('Add', box(26,194,572,56), '＋  リストに追加', greenBg, mint),
  button('Edit', box(610,194,184,56), '編集モード', blueBg, white),
  label('list', box(28,260,160,44), '登録リスト', 21),
  label('help', box(198,260,595,44), '追加時は BGM   /   左の種別を押すと BGM・SE を切替', 17, dim, 'Right'),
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
const item = slot('item', displayName, [
  comp('name-copy', 'ValueMultiDriver<string>', {
    Drives: ['$slot-member:item.Name', field('brand-text.Content')]
  }, { Value: displayName }),
  comp('root', 'ObjectRoot'),
  comp('off', 'ValueField<bool>', { Value: false }),
  comp('hide', 'ValueCopy<bool>', { Source: field('off.Value'), Target: '$slot-member:templates.IsActive', WriteBack: false }),
  comp('grab','Grabbable',{Scalable: true}), space('SoundDeck')
], [
  slot('dv', 'DV', [], [
    variable('SoundDeck', 'ToolName', 'DynamicValueVariable<string>', { Value: toolName }),
    variable('SoundDeck', 'Version', 'DynamicValueVariable<string>', { Value: version }),
    variable('SoundDeck', 'Edit', 'DynamicValueVariable<bool>', {}, { Value: false }),
    ...channels.flatMap(key => [
      variable('SoundDeck', key+'.Row', 'DynamicReferenceVariable<'+fe+'Slot>'),
      variable('SoundDeck', key+'.Clip', 'DynamicReference<'+provider+'>', {
        TargetReference: field(key+'-clip.Clip'), OverrideOnLink: false
      })
    ])
  ]),
  assets,
  slot('players', 'Players', [], channels.map(player)),
  logic, canvas, slot('templates', 'Templates', [], [template])
], { parent: 'Root', position: [2.0,1.78,1.4], scale: [1,1,1], managedFields: [] })

const source = target => ({ mode:'source', target })
const bindings = {
  Root: source('$slot:item'), Rows: source('$slot:rows'), Template: source('$slot:template'),
  LeftHand: source(field('Left-hand.Value')), RightHand: source(field('Right-hand.Value')),
  Status: source(field('status-text.Content')),
  DisplayName: { mode: 'drive', target: field('name-copy.Value') }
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
