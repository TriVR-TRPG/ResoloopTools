// Generate a self-contained ResoLoop item and its ProtoGraph bindings.
import { existsSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

process.chdir(fileURLToPath(new URL('.', import.meta.url)))
const toolName = 'SoundDeck'
const version = readFileSync('VERSION', 'utf8').trim()
if (!/^(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}(?:-dev)?$/.test(version)) {
  throw Error('Expected MAJOR.MINOR.PATCH or MAJOR.MINOR.PATCH-dev in VERSION')
}
const displayName = toolName + ' V' + version
// Standalone releases and deployment copies carry their own catalog.
const catalog = existsSync('shared/images.json') ? 'shared/images.json' : '../shared/images.json'
const { trivrLogo, icons: images } = JSON.parse(readFileSync(catalog, 'utf8'))
const channels = ['Music', 'Effect']
const icons = {
  Remove: images.delete, Edit: images.settings,
  Play: images.play, Pause: images.pause, Stop: images.stop
}
if (!trivrLogo?.rect || !trivrLogo.image || ![trivrLogo.url, ...Object.values(icons)].every(url => url?.startsWith('resdb:///'))) {
  throw Error('Missing SoundDeck images or logo settings in ' + catalog)
}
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
const identity = { position:[0,0,0], rotation:[0,0,0,1], scale:[1,1,1] }
const ui = (key, name, rect, components, children) =>
  slot(key, name, [comp(key+'-rect', 'UIX.RectTransform', rect), ...components], children, identity)
const amber = [1,0.79,0.4,1]
const purple = [0.82,0.69,1,1], purpleBg = [0.25,0.16,0.4,1]
const white = [0.94, 0.97, 1, 1], dim = [0.66, 0.74, 0.82, 1]
const base = [0.06, 0.09, 0.13, 1], surface = [0.11, 0.16, 0.21, 1]
const mint = [0.45, 0.95, 0.78, 1], blue = [0.56, 0.8, 1, 1]
const greenBg = [0.09, 0.29, 0.26, 1], blueBg = [0.13, 0.24, 0.4, 1]
const image = (key, color, hit = false) =>
  comp(key+'-image', 'UIX.Image', { Tint: color, InteractionTarget: hit })
function label(key, rect, text, size = 21, color = white, align = 'Left', mutable = false) {
  return ui(key+'-label', key+' label', rect, [comp(key+'-text', 'UIX.Text', {
    Size: size, Color: color ?? undefined, ParseRichText: false, InteractionTarget: false,
    HorizontalAlign: align, VerticalAlign: 'Middle', VerticalAutoSize: true, AutoSizeMin: 0,
    HorizontalAutoSize: key === 'btn-Protect' ? true : undefined,
    Content: mutable ? undefined : text
  }, mutable ? { Content: text } : undefined)])
}
function icon(key, name, rect, color = white) {
  return ui(key, name+' icon', rect, [
    comp(key+'-image', 'UIX.Image', {
      Sprite: ref(name+'-sprite'), Tint: color, PreserveAspect: true, InteractionTarget: false
    })
  ])
}
// A bar followed by the native play sprite distinguishes resume from restart.
function resumeIcon(key) {
  const centered = {
    AnchorMin:[0.5,0.5], AnchorMax:[0.5,0.5], OffsetMin:[-13,-11], OffsetMax:[13,11]
  }
  return ui(key+'-resume', 'Resume icon', centered, [], [
    ui(key+'-bar', 'Bar', box(0,1,4,20), [image(key+'-bar', white)]),
    icon(key+'-triangle', 'Play', box(6,0,21,22))
  ])
}

const deckEvent = { Target: '$slot:logic', ExcludeDisabled: true }
const sendPress = (key, tag) =>
  comp(key+'-send', 'ButtonDynamicImpulseTrigger', { ...deckEvent, PressedTag: tag })
function pressArea(key, normal, highlight, pressed) {
  return comp(key+'-button', 'UIX.Button', { SendSlotEvents: true, ColorDrivers: [{
    ColorDrive: field(key+'-image.Tint'), TintColorMode: 'Explicit',
    NormalColor: normal, HighlightColor: highlight, PressColor: pressed, DisabledColor: base
  }] })
}

function button(action, rect, text, bg, fg, row = false) {
  const key = 'btn-' + action
  // Keep the existing header slot keys across upgrades.
  const tag = 'Deck/' + action.replace(/^Resume/, 'Play')
  const trigger = action === 'Distance'
    ? comp('distance-check', 'UIX.Checkbox', {
        TargetState: field('distance.Value'), CheckVisual: field('distance-targets.Value')
      })
    : action === 'Edit'
    ? comp('edit-check', 'UIX.Checkbox', {
        TargetState: field('SoundDeck-Edit-var.Value'), CheckVisual: field('edit-color.State')
      })
    : row
    ? comp(key+'-send', 'ButtonDynamicImpulseTriggerWithReference<'+fe+'Slot>', {
        ...deckEvent, PressedData: { Tag: tag, Reference: '$slot:template' },
        HoverLeaveData: action === 'Remove' ? { Tag: 'Deck/CancelRemove', Reference: '$slot:template' } : undefined
      })
    : sendPress(key, tag)
  const toggle = action === 'Edit'
  const hit = action === 'Toggle'
  const symbol = action.startsWith('Resume') ? 'Play' : Object.keys(icons).find(name => action.startsWith(name))
  const all = action === 'StopAll' || action === 'PauseAll'
  const pause = symbol === 'Pause' && !all
  const children = hit ? [] : [label(key, all ? { ...fill, OffsetMin:[46,0], OffsetMax:[-4,0] } : fill,
    symbol && !all ? '' : text, pause ? 18 : 21, action === 'Kind' ? null : fg, all ? 'Left' : 'Center', ['Kind','Distance','Protect'].includes(action))]
  if (symbol) children.push(icon(key+'-icon', symbol, all ? box(14,17,22,22) : {
    AnchorMin:[0.5,0.5], AnchorMax:[0.5,0.5], OffsetMin:[-12,-12], OffsetMax:[12,12]
  }))
  if (pause) children.push(resumeIcon(key))
  return ui(key, action, rect, [
    comp(key+'-image', 'UIX.Image', { InteractionTarget: ['Kind','Protect'].includes(action) ? undefined : true }, { Tint: bg }),
    pressArea(key,
      toggle ? [0.84,0.84,0.84,1] : bg,
      toggle ? white : hit ? [0.34,0.7,0.96,0.16] : [0.22,0.38,0.46,1],
      toggle ? dim : hit ? [0.34,0.7,0.96,0.3] : [0.08,0.12,0.17,1]),
    trigger,
    ...(action === 'Kind' ? [
      comp('kind-is-bgm', 'ValueEqualityDriver<string>', {
        TargetValue: field('btn-Kind-text.Content'), Reference: 'BGM', Target: field('kind-color.State')
      }),
      comp('kind-color', 'BooleanValueDriver<colorX>', {
        TargetField: field('btn-Kind-text.Color'), TrueValue: mint, FalseValue: blue
      })
    ] : []),
    ...(pause ? [
      comp(key+'-paused', 'ValueMultiDriver<bool>', {
        Drives: [field(key+'-hide.State'), '$slot-member:'+key+'-resume.IsActive']
      }),
      comp(key+'-hide', 'BooleanValueDriver<bool>', {
        TargetField: field(key+'-icon-image.Enabled'), FalseValue: true, TrueValue: false
      })
    ] : []),
    ...(toggle ? [comp('edit-color', 'BooleanValueDriver<colorX>', {
      TargetField: field(key+'-button.BaseColor'), FalseValue: bg, TrueValue: [0.08,0.51,0.36,1]
    })] : [])
  ], children)
}

const space = name => comp(name+'-space', 'DynamicVariableSpace', { SpaceName: name, OnlyDirectBinding: true })
function variable(scope, name, type, fields = {}, initial, key = scope + '-' + name.replace('.', '-')) {
  return slot(key, name, [comp(key+'-var', type, { VariableName: scope+'/'+name, ...fields }, initial)])
}
const trackText = (name, key) => variable('Track', name, 'DynamicField<string>', {
  TargetField: field(key+'-text.Content'), OverrideOnLink: false
})
// Slider.Value is a normal shared field for tracks. The master intercepts writes
// on the local client, so it never changes another listener's multiplier.
function volume(key, x, y, width, personal = false) {
  const accent = personal ? purple : blue
  const control = key+'-slider'
  const rail = { AnchorMin: [0,0.5], AnchorMax: [1,0.5], OffsetMin: [0,-3], OffsetMax: [0,3] }
  const parts = [
    image(key+'-hit', [0,0,0,0], true),
    comp(control, 'UIX.Slider<float>', {
      Min: 0, Max: personal ? 1 : 2, Clamp: true, SlideDirection: 'Horizontal',
      AnchorOffset: [0,0.5], FillLineDrive: field(key+'-fill-rect.AnchorMax'),
      HandleAnchorMinDrive: field(key+'-handle-rect.AnchorMin'),
      HandleAnchorMaxDrive: field(key+'-handle-rect.AnchorMax'),
      ColorDrivers: [{
        ColorDrive: field(key+'-handle-image.Tint'), TintColorMode: 'Explicit',
        NormalColor: accent, HighlightColor: white, PressColor: [0.3,0.66,0.99,1]
      }]
    }, { Value: personal ? 0.25 : 1 }),
    comp(key+'-format', 'ValueTextFormatDriver<float>', {
      Source: field(control+'.Value'), Text: field(key+'-number-text.Content'), Format: '{0:0%}'
    })
  ]
  if (personal) parts.push(comp('listener', 'ValueUserOverride<float>', {
    Default: 0.25, CreateOverrideOnWrite: true, PersistentOverrides: false, ClearOnUserLeave: true,
    Target: field(control+'.Value')
  }))
  const number = label(key+'-number', personal ? fill : box(width+12,0,64,44), '',
    19, personal ? purple : white, 'Right', true)
  const slider = ui(key, key, personal ? fill : box(x,y,width,44), parts, [
    ui(key+'-rail', 'Rail', rail, [image(key+'-rail',[0.24,0.31,0.39,1])]),
    ui(key+'-fill', 'Fill', { ...rail, AnchorMax: undefined }, [image(key+'-fill',accent)]),
    ui(key+'-handle', 'Handle', { OffsetMin: [-7,-14], OffsetMax: [7,14] }, [
      comp(key+'-handle-image', 'UIX.Image', { InteractionTarget: true }, { Tint: accent })
    ]),
    ...(personal ? [] : [number])
  ])
  return personal ? [cell('master-slider',width,[slider],44), cell('master-value',64,[number],56)] : slider
}

const rowPadding = 8, rowSpacing = 8, kindWidth = 84, markerWidth = 28
const title = label('title', { ...fill, OffsetMin:[markerWidth,0] }, '', 21, white, 'Left', true)
Object.assign(title.components[1].fields, { Size: undefined, ParseRichText: true, NullContent: '名前を入力' })
// In view mode the kind is the first cell. Extend the title button to the row edges.
const titleStart = rowPadding + kindWidth + rowSpacing + markerWidth
title.children.push(button('Toggle', {
  ...fill, OffsetMin: [-titleStart,-rowPadding], OffsetMax: [0,rowPadding]
}, '', [0,0,0,0], white, true))
// Only the title itself accepts paste and text input in edit mode.
title.children.push(ui('rename', 'Rename', fill, [
  comp('rename-image', 'UIX.Image', { InteractionTarget: true }, { Tint: [0,0,0,0] }),
  comp('rename-button', 'UIX.Button', {
    ClearFocusOnPress: false, SendSlotEvents: true, ColorDrivers: [{
      ColorDrive: field('rename-image.Tint'), TintColorMode: 'Explicit',
      NormalColor: [0.34,0.7,0.96,0.08], HighlightColor: [0.34,0.7,0.96,0.2],
      PressColor: [0.34,0.7,0.96,0.32]
    }]
  }),
  comp('rename-editor', 'TextEditor', { Text: ref('title-text'), Undo: true, FinishHandling: 'NullOnWhitespace' }),
  comp('rename-field', 'UIX.TextField', { Editor: ref('rename-editor') })
]))

function marker(key, symbol, tint) {
  const paused = symbol === 'Pause'
  const id = key+(paused ? '-paused' : '-marker')
  const node = icon(id, symbol, box(0,13,20,20), tint)
  node.slot.name = key+(paused ? ' paused' : ' playing')
  node.components.push(comp(key+(paused ? '-paused-match' : '-match'),'ReferenceEqualityDriver<'+fe+'Slot>', {
    TargetReference: field(key+(paused ? '-paused-row' : '-active')+'.Reference'),
    Reference: '$slot:template', Target: field(id+'-image.Enabled')
  }))
  return node
}

// Explicit UIX defaults also clear old overrides on existing slots.
function layoutElement(key, metrics) {
  return comp(key, 'UIX.LayoutElement', {
    MinWidth: -1, PreferredWidth: -1, FlexibleWidth: -1,
    MinHeight: -1, PreferredHeight: -1, FlexibleHeight: -1,
    ...metrics
  })
}
const autoWidth = -1
function cell(key, width, children, height = 46) {
  return ui(key+'-cell', key+' cell', fill, [
    layoutElement(key+'-size', {
      ...(width === autoWidth ? { FlexibleWidth: 1 } : { MinWidth: width, PreferredWidth: width }),
      MinHeight: height, PreferredHeight: height
    })
  ], children)
}
function layout(key, direction, spacing) {
  return comp(key, 'UIX.'+direction+'Layout', {
    HorizontalAlign: 'Left', VerticalAlign: direction === 'Vertical' ? 'Top' : 'Middle',
    Spacing: spacing, ForceExpandWidth: direction === 'Vertical', ForceExpandHeight: false
  })
}
function band(key, height, spacing, children) {
  return ui(key, key, fill, [
    layout(key+'-layout', 'Horizontal', spacing),
    layoutElement(key+'-height', {
      MinHeight: height, PreferredHeight: height,
      FlexibleWidth: 1
    })
  ], children)
}
const line = ui('line', 'Controls', {
  ...fill, OffsetMin: [rowPadding,rowPadding], OffsetMax: [-rowPadding,-rowPadding]
}, [
  layout('row-layout', 'Horizontal', rowSpacing)
], [
  cell('remove', 44, [button('Remove', fill, '', [0.29,0.14,0.19,1], white, true)]),
  cell('up', 44, [button('Up', fill, '↑', blueBg, white, true)]),
  cell('down', 44, [button('Down', fill, '↓', blueBg, white, true)]),
  cell('kind', kindWidth, [button('Kind', fill, 'BGM', base, blue, true)]),
  cell('title', autoWidth, [
    ...channels.map((key,i) => marker(key, 'Play', i ? blue : mint)),
    ...channels.map(key => marker(key, 'Pause', amber)),
    title
  ]),
  cell('gain', 244, [volume('level', 10,1,146)]),
  cell('play', 62, [button('Play', fill, '', greenBg, mint, true)]),
  cell('pause', 62, [button('Pause', fill, '', blueBg, blue, true)]),
  cell('stop', 62, [button('Stop', fill, '', base, white, true)])
])

const template = ui('template', 'Track', fill, [
  space('Track'), image('row', surface, true),
  // The two title hit surfaces are mutually exclusive.
  comp('edit-visible', 'DynamicValueVariableDriver<bool>', {
    VariableName: 'SoundDeck/Edit', Target: field('edit-targets.Value'), DefaultValue: false
  }),
  comp('edit-targets', 'ValueMultiDriver<bool>', {
    Drives: ['$slot-member:remove-cell.IsActive', field('title-font.State'),
             '$slot-member:rename.IsActive', field('btn-Kind-button.Enabled'),
             field('btn-Kind-image.InteractionTarget'), field('toggle-visible.State'),
             '$slot-member:up-cell.IsActive', '$slot-member:down-cell.IsActive']
  }),
  comp('toggle-visible', 'BooleanValueDriver<bool>', {
    TargetField: '$slot-member:btn-Toggle.IsActive', FalseValue: true, TrueValue: false
  }),
  comp('title-font', 'BooleanValueDriver<float>', {
    TargetField: field('title-text.Size'), FalseValue: 21, TrueValue: 18
  }),
  comp('row-paused', 'MultiBoolConditionDriver', {
    Mode: 'None', Target: field('btn-Pause-paused.Value'),
    Conditions: channels.map(key => ({ Field: field(key+'-marker-image.Enabled'), Invert: false }))
  }),
  layoutElement('row-size', { PreferredHeight: 62 })
], [
  slot('row-dv', 'DV', [], [
    trackText('Title', 'title'), trackText('Kind', 'btn-Kind'),
    variable('Track', 'Level', 'DynamicField<float>', {
      TargetField: field('level-slider.Value'), OverrideOnLink: false
    }),
    variable('Track', 'Url', 'DynamicValueVariable<Uri>'),
    variable('Track', 'Clip', 'DynamicReferenceVariable<'+provider+'>')
  ]),
  line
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
const viewport = ui('viewport', 'Viewport', fill, [
  layoutElement('viewport-size', {
    MinHeight: 62, PreferredHeight: 334, FlexibleHeight: 1,
    FlexibleWidth: 1
  }),
  image('viewport', [0.045,0.07,0.1,1], true), comp('mask','UIX.Mask',{ ShowMaskGraphic: true })
], [rows])

function player(key) {
  // A single output for each channel. The inactive player has no source.
  return slot(key, key === 'Music' ? 'BGM' : 'SE', [
    comp(key+'-video', 'VideoTextureProvider', { PreferAudioOnly: true, Stream: false, Volume: 1 }),
    // AudioOutput.Source does not keep a VideoTexture loaded. Hold it only on the two shared providers.
    comp(key+'-loader', 'AssetLoader<'+fe+'VideoTexture>', { Asset: ref(key+'-video') }),
    comp(key+'-clip', 'AudioClipPlayer'),
    comp(key+'-out', 'AudioOutput', {
      AudioTypeGroup: 'Multimedia', DistanceSpace: 'Global', RolloffMode: 'Linear',
      MinDistance: 2, MaxDistance: 20, DopplerLevel: 0
    }, { Volume: 0.25 }),
    comp(key+'-active', 'ReferenceField<'+fe+'Slot>'),
    comp(key+'-live', 'BooleanReferenceDriver<'+fe+'Slot>', {
      TargetReference: field(key+'-active.Reference')
    }),
    comp(key+'-selection', 'ReferenceCopy<'+fe+'Slot>', {
      Source: field('SoundDeck-'+key+'-Row-var.Reference'), Target: field(key+'-live.TrueTarget'), WriteBack: false
    }),
    comp(key+'-switch', 'BooleanReferenceDriver<'+fe+'IWorldAudioDataSource>', {
      TargetReference: field(key+'-out.Source'), FalseTarget: ref(key+'-video'), TrueTarget: ref(key+'-clip')
    }, { State: false })
  ], [slot(key+'-paused-data','Paused',[
    comp(key+'-paused-row', 'ReferenceField<'+fe+'Slot>'),
    comp(key+'-paused-ref', 'BooleanReferenceDriver<'+fe+'Slot>', {
      TargetReference: field(key+'-paused-row.Reference')
    }),
    comp(key+'-paused-selection', 'ReferenceCopy<'+fe+'Slot>', {
      Source: field('SoundDeck-'+key+'-Row-var.Reference'), Target: field(key+'-paused-ref.TrueTarget'), WriteBack: false
    }),
    comp(key+'-paused-state', 'ValueMultiDriver<bool>', {
      Drives: [field(key+'-paused-ref.State'), field(key+'-paused-tint.State'), field(key+'-state-Pause-image.Enabled')]
    })
  ])])
}
function channel(key, kind, repeat, bg, fg) {
  const controls = band(key+'-controls', 40, 8, [
    cell(key+'-tag', 62, [label(key+'-kind', fill, kind, 25, fg)], 40),
    cell(key+'-repeat', autoWidth, [label(key+'-mode', fill, repeat, 17, dim)], 40),
    cell(key+'-start', 58, [button('Resume'+kind, fill, '', bg, fg)], 40),
    cell(key+'-toggle', 58, [button('Pause'+kind, fill, '', bg, fg)], 40),
    cell(key+'-end', 58, [button('Stop'+kind, fill, '', bg, fg)], 40)
  ])
  // The three mutually exclusive symbols share one fixed-width column.
  const track = band(key+'-track', 44, 10, [
    cell(key+'-symbol', 20, [
      icon(key+'-state-Play', 'Play', fill, fg),
      icon(key+'-state-Pause', 'Pause', fill, amber),
      icon(key+'-state-Stop', 'Stop', fill, dim)
    ], 20),
    cell(key+'-song', autoWidth, [label(key+'-now', fill, '未選択', 21, white, 'Left', true)], 44),
    cell(key+'-clock', 84, [label(key+'-time', fill, '', 18, null, 'Right', true)], 44)
  ])
  return cell(key+'-channel', autoWidth, [ui(key+'-panel', kind, fill, [
    // Native child buttons take priority over the card's background.
    comp(key+'-image', 'UIX.Image', { InteractionTarget: true }, { Tint: surface }),
    pressArea(key, surface, bg, base),
    sendPress(key, 'Deck/Pause'+kind),
    comp(key+'-paused-tint', 'BooleanValueDriver<colorX>', {
      TargetField: field(key+'-time-text.Color'), FalseValue: dim, TrueValue: amber
    }),
    comp(key+'-show-play', 'ValueCopy<bool>', {
      Source: field(key+'-live.State'), Target: field(key+'-state-Play-image.Enabled'), WriteBack: false
    }),
    comp(key+'-idle', 'MultiBoolConditionDriver', {
      Mode: 'None', Target: field('btn-Pause'+kind+'-paused.Value'),
      Conditions: [{ Field: field(key+'-live.State'), Invert: false }]
    })
  ], [
    ui(key+'-stack', 'Channel layout', { ...fill, OffsetMin:[14,10], OffsetMax:[-14,-10] },
      [layout(key+'-stack-layout', 'Vertical', 8)], [controls, track])
  ])], 112)
}
// Write the panel depth on both faces so other transparent canvases are occluded.
function cover(side) {
  return comp(side+'-material', 'UI_UnlitMaterial', {
    Sidedness: side, ZWrite: 'On', ZTest: 'LessOrEqual', AlphaClip: true, AlphaCutoff: 0.01,
    OffsetFactor: 1, OffsetUnits: 100
  })
}
const assets = slot('assets', 'Assets', [], [
  ...Object.entries(icons).map(([key, url]) => slot(key+'-asset', key, [
    comp(key+'-texture', 'StaticTexture2D', { URL: url }),
    comp(key+'-sprite', 'SpriteProvider', { Texture: ref(key+'-texture') })
  ])),
  slot('front', 'Front', [cover('Front')]),
  slot('back', 'Back', [cover('Back')]),
  slot('logo', 'trivrLogo', [
    comp('logo-texture', 'StaticTexture2D', { URL: trivrLogo.url }),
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
  ui('rear-logo', 'trivrLogo', trivrLogo.rect, [
    comp('logo-image', 'UIX.Image', {
      Sprite: ref('logo-sprite'), Material: ref('logo-material'), ...trivrLogo.image, Tint: white
    })
  ])
])
// Both channels follow this listener's local override. Zero blend gives global audio.
const distance = button('Distance', fill, '', purpleBg, purple)
distance.components.push(
  comp('distance', 'ValueField<bool>'),
  comp('distance-local', 'ValueUserOverride<bool>', {
    Default: false, CreateOverrideOnWrite: true, PersistentOverrides: false, ClearOnUserLeave: true,
    Target: field('distance.Value')
  }),
  comp('distance-targets', 'ValueMultiDriver<bool>', {
    Drives: [field('distance-label.State'), field('distance-blend.State'),
             ...channels.map(key => field(key+'-out.Spatialize'))]
  }),
  comp('distance-label', 'BooleanValueDriver<string>', {
    TargetField: field('btn-Distance-text.Content'), FalseValue: '距離減衰なし', TrueValue: '距離減衰あり'
  }),
  comp('distance-blend', 'BooleanValueDriver<float>', {
    TargetField: field('blend.Value'), FalseValue: 0, TrueValue: 1
  }),
  comp('blend', 'ValueMultiDriver<float>', {
    Drives: channels.map(key => field(key+'-out.SpatialBlend'))
  })
)
const panel = ui('panel', 'Panel', fill, [
  comp('show-add', 'DynamicValueVariableDriver<bool>', {
    VariableName: 'SoundDeck/Edit', Target: '$slot-member:btn-Add.IsActive', DefaultValue: false
  }),
  comp('panel-image', 'UIX.Image', { Material: ref('Front-material'), Tint: base, InteractionTarget: true })
], [
  rear,
  ui('content', 'Content', { ...fill, OffsetMin:[26,26], OffsetMax:[-26,-10] }, [
    layout('content-layout','Vertical',10)
  ], [
    band('heading', 48, 0, [
      cell('brand', autoWidth, [label('brand', fill, displayName, 28, white, 'Left', true)], 48)
    ]),
    band('channels', 112, 16, [
      channel('Music', 'BGM', 'ループ', greenBg, mint),
      channel('Effect', 'SE', '1 回', blueBg, blue)
    ]),
    band('mixer', 56, 14, [
      cell('listener-label', autoWidth, [label('master-heading', fill, '音量（ローカル）', 20, purple)], 56),
      ...volume('master', 0, 0, 146, true),
      cell('distance', 166, [distance], 56),
      cell('pause-all', 202, [button('PauseAll', fill, 'すべて一時停止', blueBg, blue)], 56),
      cell('stop-all', 172, [button('StopAll', fill, 'すべて停止', [0.29,0.14,0.19,1], [1,0.72,0.74,1])], 56)
    ]),
    band('toolbar', 46, 10, [
      cell('edit', 54, [button('Edit', fill, '', blueBg, white)]),
      cell('add', 190, [button('Add', fill, '＋ リストに追加', greenBg, mint)]),
      cell('protect', 190, [button('Protect', fill, '保存を保護', [0.34,0.24,0.12,1], amber)]),
      cell('gap', autoWidth, []),
      cell('volume-heading', 244, [label('level-heading', fill, '音源の音量（グローバル）', 18, dim, 'Center')]),
      cell('actions-heading', 218, [label('transport-heading', fill, '再生   一時停止/再開   停止', 16, dim, 'Center')])
    ]),
    viewport
  ])
])
const canvas = slot('canvas', 'Canvas', [
  comp('canvas-ui', 'UIX.Canvas', {
    Size: [1040,672], AcceptRemoteTouch: true, AcceptPhysicalTouch: true, IgnoreTouchesFromBehind: true
  })
], [panel], { scale: [0.001,0.001,0.001] })
// The native method has one fixed type argument. Deck supplies the target only during the press.
const sap = fe+'CommonAvatar.SimpleAvatarProtection'
const protoNode = (key, type, fields) => ({ key, type, fields })
const pf = '[ProtoFluxBindings]FrooxEngine.ProtoFlux.Runtimes.Execution.Nodes.'
const guard = slot('guard','Save protection', [
  comp('show-protect', 'DynamicValueVariableDriver<bool>', {
    VariableName: 'SoundDeck/Edit', Target: field('btn-Protect-image.InteractionTarget'), DefaultValue: false
  }),
  comp('protection-visible', 'MultiBoolConditionDriver', {
    Mode: 'Any', Target: '$slot-member:protect-cell.IsActive',
    Conditions: ['SoundDeck-Edit-var','SoundDeck-Protection-Applied-var'].map(key =>
      ({ Field: field(key+'.Value'), Invert: false }))
  }),
  protoNode('protect-type',pf+'ValueObjectInput<string>', { Value:sap }),
  protoNode('protect-tag',fe+'ProtoFlux.GlobalValue<string>', { Value:'SoundDeck/AttachProtection' }),
  protoNode('protect-event',pf+'Actions.DynamicImpulseReceiver', { Tag:ref('protect-tag') }),
  protoNode('protect-listener','[ProtoFlux.Nodes.FrooxEngine]ProtoFlux.Runtimes.Execution.Nodes.Actions.DynamicImpulseReceiver+Proxy', {
    Node:ref('protect-event')
  }),
  comp('guard-ready','ValueField<bool>',{}, { Value:false })
], [slot('bridge','Binding')])
const logic = slot('logic', 'System', [], [guard, ...['Left','Right'].map(side =>
  slot(side+'-node', side, [
    comp(side+'-hand', 'ValueField<[Renderite.Shared]Renderite.Shared.BodyNode>', { Value: side+'Hand' })
  ]))])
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
    variable('SoundDeck', 'Static.ToolName', 'DynamicValueVariable<string>', { Value: toolName }, undefined, 'SoundDeck-ToolName'),
    variable('SoundDeck', 'Static.Version', 'DynamicValueVariable<string>', { Value: version }, undefined, 'SoundDeck-Version'),
    variable('SoundDeck', 'Static.PublishedAt', 'DynamicValueVariable<string>', {}, { Value: '' }),
    variable('SoundDeck', 'Edit', 'DynamicValueVariable<bool>', {}, { Value: false }),
    variable('SoundDeck', 'Protection.Applied', 'DynamicValueVariable<bool>', {}, { Value:false }),
    variable('SoundDeck', 'Protection.Username', 'DynamicValueVariable<string>'),
    variable('SoundDeck', 'Protection.Target', 'DynamicReference<'+fe+'Slot>', { OverrideOnLink:false }),
    ...channels.flatMap(key => [
      variable('SoundDeck', key+'.Row', 'DynamicReferenceVariable<'+fe+'Slot>'),
      variable('SoundDeck', key+'.Clip', 'DynamicReference<'+provider+'>', {
        TargetReference: field(key+'-clip.Clip'), OverrideOnLink: false
      })
    ])
  ]),
  assets,
  slot('players', 'Players', [], channels.map(player)),
  logic, canvas, slot('templates', 'Templates', [], [template,
    slot('staging', 'Protection setup', [comp('copy-bridge','ValueField<bool>',{}, { Value:false })])
  ])
], { parent: 'Root', position: [2.0,1.78,1.4], scale: [1,1,1], managedFields: [] })

const source = target => ({ mode:'source', target })
const bindings = {
  Root: source('$slot:item'), Rows: source('$slot:rows'), Template: source('$slot:template'),
  Guard: source('$slot:guard'),
  GuardReady: source(field('guard-ready.Value')),
  CanProtect: { mode:'drive', target:field('btn-Protect-button.Enabled') },
  ProtectLabel: { mode:'drive', target:field('btn-Protect-text.Content') },
  LeftHand: source(field('Left-hand.Value')), RightHand: source(field('Right-hand.Value')),
  Master: source(field('master-slider.Value')),
  DisplayName: { mode: 'drive', target: field('name-copy.Value') }
}
for (const key of channels) {
  bindings[key] = source(ref(key+'-video'))
  bindings[key+'Clip'] = source(ref(key+'-clip'))
  bindings[key+'Url'] = source(field(key+'-video.URL'))
  bindings[key+'UseClip'] = source(field(key+'-switch.State'))
  bindings[key+'Gain'] = { mode:'drive', target: field(key+'-out.Volume') }
  bindings[key+'Paused'] = { mode:'drive', target: field(key+'-paused-state.Value') }
  bindings[key+'Playing'] = { mode:'drive', target: field(key+'-live.State') }
  bindings[key+'Stopped'] = { mode:'drive', target: field(key+'-state-Stop-image.Enabled') }
  bindings[key+'Time'] = { mode:'drive', target: field(key+'-time-text.Content') }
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
