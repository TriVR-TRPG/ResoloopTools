"""Build the declarative UIX and the binding manifest for the spreadsheet item."""
import json
import struct
import zlib
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
MODULES = Path(__file__).parent
STATE = "../../.resoloop/state/spreadsheet.json"
TOOL_NAME = "FlexTable"
VERSION = "2.4"
DEFAULT_TITLE = f"{TOOL_NAME} V{VERSION}"
INK = [0.91, 0.96, 0.96, 1]
MUTED = [0.66, 0.77, 0.78, 1]
PANEL = [0.09, 0.12, 0.14, 1]
SURFACE = [0.127, 0.162, 0.178, 1]
CELL = [0.072, 0.115, 0.14, 1]
CELL_HOVER = [0.097, 0.142, 0.17, 1]
CELL_PRESS = [0.11, 0.17, 0.20, 1]
EDIT_CELL_HOVER = [0.27, 0.84, 0.61, 0.26]
EDIT_CELL_PRESS = [0.33, 0.92, 0.67, 0.38]
EDIT_OUTLINE = [0.31, 0.80, 0.57, 1]
HEADER = [0.151, 0.194, 0.217, 1]
TEAL = [0.6, 0.94, 0.83, 1]
GREEN = [0.09, 0.25, 0.23, 1]
BLUE = [0.56, 0.78, 1, 1]
BLUE_BG = [0.11, 0.24, 0.39, 1]
RED = [1, 0.62, 0.65, 1]
RED_BG = [0.26, 0.10, 0.13, 1]

def comp(key, type_name, fields=None, initial=None):
    result = {"key": key, "type": "[FrooxEngine]FrooxEngine." + type_name}
    if fields is not None:
        result["fields"] = fields
    if initial is not None:
        result["initialFields"] = initial
    return result

def node(key, name, components=(), children=(), **slot):
    return {"slot": {"key": key, "name": name, **slot}, "components": list(components), "children": list(children)}

def table_scope(owner, space="Table"):
    # Bind after all fields have been added. Drivers stay with their active UI.
    key = owner["slot"]["key"]
    parts = owner["components"]
    variable_types = {"DynamicField", "DynamicValueVariable", "DynamicReference", "DynamicReferenceVariable"}
    definitions = [p for p in parts if p["type"].partition("<")[0].rsplit(".", 1)[-1] in variable_types]
    parts.insert(0, comp(key + "-space", "DynamicVariableSpace",
                         {"SpaceName": space, "OnlyDirectBinding": True}))
    dv = node(key + "-dv", "DV")
    owner["children"].append(dv)
    for part in definitions:
        parts.remove(part)
        name = part["fields"]["VariableName"].removeprefix(space + "/")
        dv["children"].append(node(part["key"] + "-slot", name, [part]))
    return owner

def rect_fields(left, bottom, right, top, anch_min=(0, 1), anch_max=(0, 1)):
    return {"AnchorMin": list(anch_min), "AnchorMax": list(anch_max),
            "OffsetMin": [left, bottom], "OffsetMax": [right, top]}

def rect(key, fields, dynamic=False):
    fields = fields.copy()
    initial = {name: fields.pop(name) for name in ("OffsetMin", "OffsetMax")} if dynamic else None
    return comp(key + "-rect", "UIX.RectTransform", fields, initial)

def dynamic_field(key, type_name, field, target, *, space="Table"):
    result = comp(key + "-binding-" + field.lower(), "DynamicField<" + type_name + ">",
                  {"VariableName": space + "/" + field, "TargetField": "$member:" + target,
                   "OverrideOnLink": False})
    result["identityFields"] = ["VariableName"]
    return result

def variable(key, field, type_name, initial):
    return comp(key + "-" + field.lower(), "DynamicValueVariable<" + type_name + ">",
                {"VariableName": "Table/" + field}, {"Value": initial})

def mode_variable(key, name, initial=False):
    part = comp(key, "DynamicValueVariable<bool>", {"VariableName": "FlexTable/" + name}, {"Value": initial})
    part["identityFields"] = ["VariableName"]
    return part

def mode_drivers(key, mode, *targets):
    # Keep the driver on an active ancestor, outside any slot it switches off.
    drivers = []
    if len(targets) > 1:
        drivers.append(comp(key + "-targets", "ValueMultiDriver<bool>", {"Drives": list(targets)}))
        target = "$member:" + key + "-targets.Value"
    else:
        target, = targets
    drivers.append(comp(key + "-driver", "DynamicValueVariableDriver<bool>", {
        "VariableName": "FlexTable/" + mode, "Target": target, "DefaultValue": mode == "Viewing",
    }))
    drivers[-1]["identityFields"] = ["VariableName"]
    return drivers

def anchored(key, name, shape, components=(), children=(), dynamic=False):
    # Keep the Canvas centered on the item. UIX children use rects for layout.
    transform = {
        "position": [0, 0, 0], "rotation": [0, 0, 0, 1], "scale": [1, 1, 1],
    }
    return node(key, name, [rect(key, shape, dynamic), *components], children, **transform)

FILL = rect_fields(0, 0, 0, 0, (0, 0), (1, 1))
CELL_FACE = rect_fields(1, 1, -1, -1, (0, 0), (1, 1))
DYNAMIC = rect_fields(0, -10, 10, 0)
COLUMN_WIDTH = 130
MIN_COLUMN_WIDTH = 90
ROW_HEIGHT = 48
MIN_ROW_HEIGHT = 42

def stack(key, vertical, **fields):
    return comp(key + "-layout", "UIX.VerticalLayout" if vertical else "UIX.HorizontalLayout", {
        "HorizontalAlign": "Left", "VerticalAlign": "Top", "Spacing": 0,
        "ForceExpandWidth": vertical, "ForceExpandHeight": not vertical, **fields,
    })

def layout_element(key, *, initial=None, **metrics):
    # -1 lets UIX use the other layout providers on this slot. A zero is an explicit override.
    fields = {kind + axis: -1 for kind in ("Min", "Preferred", "Flexible") for axis in ("Width", "Height")}
    fields.update(metrics)
    for field in initial or {}:
        del fields[field]
    fields["UseZeroMetrics"] = 0 in fields.values()
    return comp(key, "UIX.LayoutElement", fields, initial)

def layout_item(child, **metrics):
    child["components"].append(layout_element(child["slot"]["key"] + "-element", **metrics))
    return child

def overlay(key, children):
    # The full-size parent preserves the children's anchors and excludes the whole group from sizing.
    return anchored(key, "Overlay", FILL, [comp(key + "-ignore", "UIX.IgnoreLayout")], children)

def overlap(key):
    return comp(key + "-layout", "UIX.OverlappingLayout", {
        "HorizontalAlign": "Left", "VerticalAlign": "Top", "ForceExpandWidth": True, "ForceExpandHeight": True,
    })

def size_reader(key):
    # Read back the fitted rectangle for pointer hit testing without driving Canvas.Size.
    return [
        comp(key + "-size", "ValueField<float2>"),
        comp(key + "-size-reader", "UIX.RectSizeDriver", {"TargetSize": "$member:" + key + "-size.Value"}),
    ]

def image(key, color, hit=False, material=None, initial_enabled=None, driven=False, sprite=None):
    fields = {"InteractionTarget": hit}
    initial = {}
    (initial if driven else fields)["Tint"] = color
    if material:
        fields["Material"] = "$component:" + material
    if sprite:
        fields["Sprite"] = "$component:" + sprite
        fields["PreserveAspect"] = False
        if sprite != "insert-disc":
            fields["NineSliceSizing"] = "FixedSize"
    if initial_enabled is not None:
        initial["Enabled"] = initial_enabled
    return comp(key + "-image", "UIX.Image", fields, initial or None)

def button(key, image_key, color, keeps_focus=False):
    colors = {"ColorDrive": "$member:" + image_key + "-image.Tint", "TintColorMode": "Explicit",
              "NormalColor": color, "HighlightColor": [0.16, 0.30, 0.31, 1],
              "PressColor": [0.16, 0.39, 0.35, 1], "DisabledColor": color}
    return comp(key + "-button", "UIX.Button",
                {"ColorDrivers": [colors], "ClearFocusOnPress": not keeps_focus})

def check_button_colors(node):
    for part in node["components"]:
        if part["type"] != "[FrooxEngine]FrooxEngine.UIX.Button":
            continue
        drivers = part.get("fields", {}).get("ColorDrivers", [])
        states = ("NormalColor", "HighlightColor", "PressColor")
        if not any(d.get("ColorDrive") and all(d.get(s) for s in states)
                   and len({tuple(d[s]) for s in states}) == 3 for d in drivers):
            raise ValueError(f"{part['key']} needs distinct normal, hover and press colors on a ColorDrive")
    for child in node["children"]:
        check_button_colors(child)

def label(key, value, color=INK, size=20, shape=FILL, align="Center", mutable=False, name="Text"):
    fields = {"Size": size, "Color": color, "HorizontalAlign": align,
              "VerticalAlign": "Middle", "InteractionTarget": False, "ParseRichText": False}
    initial = {"Content": value} if mutable and value is not None else None
    if not mutable:
        fields["Content"] = value
    return anchored(key, name, shape, [comp(key + "-text", "UIX.Text", fields, initial)])

def tile(key, name, shape, value, bg=HEADER, fg=INK, size=20, control=False, dynamic=False,
         mutable=False, sprite=None, material=None, enabled=None,
         driven_bg=False, driven_fg=False):
    components = [image(key, bg, control, material=material, initial_enabled=enabled,
                        driven=control or driven_bg, sprite=sprite)]
    if control:
        components.append(button(key, key, bg))
    text = label(key + "-label", value, fg, size, mutable=mutable)
    if driven_fg:
        appearance = text["components"][-1]
        appearance.setdefault("initialFields", {})["Color"] = appearance["fields"].pop("Color")
    return anchored(key, name, shape, components, [text], dynamic)

def editable_text(key, value, size, shape=FILL, align="Center", *, parse_rich_text=True):
    text = label(key + "-label", value, size=size, shape=shape, align=align, mutable=True)
    text["components"][-1]["fields"].update(ParseRichText=parse_rich_text, AutoSizeMin=0, VerticalAutoSize=True)
    return text

def input_tile(key, name, shape, value, size=20, align="Center", dynamic=False, edit_gate=False,
               multiline=False, cell=False):
    text_key = key + "-label-text"
    target = "$component:" + text_key
    input_key = key + "-input-face"
    face = anchored(input_key, "Input", CELL_FACE if cell else FILL, [
        image(key, CELL, True, driven=True),
        button(input_key, key, CELL, keeps_focus=True),
        comp(input_key + "-editor", "TextEditor", {"Text": target, **({"FinishHandling": "NullOnEmpty"} if value is None else {})}),
        comp(input_key + "-input", "UIX.TextField", {
            "Editor": "$component:" + input_key + "-editor", "__text": target,
        }),
    ], [
        editable_text(key, value, size, rect_fields(7, 2, -7, -2, (0, 0), (1, 1)), align)
    ])
    if multiline:
        # Let the wrapped text determine the scroll range, while keeping empty space clickable.
        text = face["children"][0]
        text["components"][-1]["fields"].update(VerticalAlign="Top", VerticalAutoSize=False,
                                                HorizontalAutoSize=False)
        text["components"].extend(size_reader(key + "-label"))
        layout_item(text, MinWidth=0, PreferredWidth=0)
        face["components"].append(stack(input_key, vertical=True, PaddingLeft=7, PaddingRight=7,
                                        PaddingTop=2, PaddingBottom=2))
        layout_item(face, initial={"MinHeight": 0})
    if cell:
        hover_key = input_key + "-edit-hover"
        clear = [0, 0, 0, 0]
        face["children"].insert(0, anchored(hover_key, "Edit hover", FILL, [
            image(hover_key, clear, initial_enabled=False, driven=True),
        ]))
        control = next(part for part in face["components"] if part["key"] == input_key + "-button")
        control["fields"]["SendSlotEvents"] = True
        colors = control["fields"]["ColorDrivers"]
        colors[0].update(HighlightColor=CELL_HOVER, PressColor=CELL_PRESS)
        colors.append({
            "ColorDrive": "$member:" + hover_key + "-image.Tint", "TintColorMode": "Explicit",
            "NormalColor": clear, "HighlightColor": EDIT_CELL_HOVER,
            "PressColor": EDIT_CELL_PRESS, "DisabledColor": clear,
        })
    result = anchored(key, name, shape, children=[face], dynamic=dynamic)
    if edit_gate:
        for part in face["components"]:
            if part["key"] == input_key + "-input":
                part["initialFields"] = {"Enabled": False}
            elif not cell and part["key"] == key + "-image":
                part["fields"].pop("InteractionTarget")
                part["initialFields"]["InteractionTarget"] = False
            elif not cell and part["key"] == input_key + "-button":
                part["initialFields"] = {"Enabled": False}
        if cell:
            face["components"] += mode_drivers(key + "-edit", "Edit",
                "$member:" + input_key + "-input.Enabled", "$member:" + hover_key + "-image.Enabled")
            result["children"].append(read_only_cell(text_key))
            result["components"] += mode_drivers(key + "-view", "Viewing", "$slot-member:read-only.IsActive")
        else:
            result["components"] += mode_drivers(key, "Settings", "$member:" + input_key + "-input.Enabled",
                "$member:" + input_key + "-button.Enabled", "$member:" + key + "-image.InteractionTarget")
    if cell:
        result["components"].append(dynamic_field(key, "string", "Text", text_key + ".Content", space="Cell"))
    return result

def attach_text_binding(parent, target_key, field):
    parent["components"].append(dynamic_field(parent["slot"]["key"], "string", field,
                                               target_key + "-label-text.Content"))

def total_button(axis, shape, enabled):
    # The placeholder belongs to Setup tools. A visible sum always offers Grab, never Paste.
    key = axis + ("-total" if enabled else "-enable-total")
    control = tile(key, "Total" if enabled else "Enable total", shape, "" if enabled else "Σ",
                   GREEN if enabled else HEADER, TEAL, control=True, mutable=enabled)
    action = next(part for part in control["components"] if part["key"] == key + "-button")
    action["fields"]["SendSlotEvents"] = True
    control["components"].append(comp(key + "-press",
        "ButtonDynamicImpulseTriggerWithReference<[FrooxEngine]FrooxEngine.Slot>", {
            "Target": "$slot:logic",
            "PressedData": {"Tag": "Table/TotalPressed", "Reference": "$slot:" + axis},
        }))
    if enabled:
        control["components"].append(comp(key + "-source", "ValueFieldProxySource<string>",
                                          {"Field": "$member:" + key + "-label-text.Content"}))
    return control

def set_grab_colors(control):
    control["fields"]["ColorDrivers"][0].update(
        HighlightColor=[0.6, 0.94, 0.83, 0.07], PressColor=[0.6, 0.94, 0.83, 0.13])

def read_only_cell(text_key):
    # A sibling of Input intercepts drops even where the text is empty. Only the
    # inner button can supply a value, and only when Content is neither null nor "".
    clear = [0, 0, 0, 0]
    source = "$member:" + text_key + ".Content"
    blank = button("read-only", "read-only", clear)
    grab = button("grab-cell", "grab-cell", clear)
    set_grab_colors(blank)
    set_grab_colors(grab)
    hit = image("grab-cell", clear, driven=True)
    hit["initialFields"]["InteractionTarget"] = hit["fields"].pop("InteractionTarget")
    return anchored("read-only", "Read only", CELL_FACE, [
        image("read-only", clear, True, driven=True), blank,
        # Leave Reference at its native null. An explicit JSON null becomes the literal string "null".
        comp("grab-non-null", "ValueEqualityDriver<string>", {
            "TargetValue": source, "Invert": True, "Target": "$slot-member:grab-cell.IsActive",
        }),
    ], [anchored("grab-cell", "Grab cell", FILL, [
        hit, grab,
        comp("grab-non-empty", "ValueEqualityDriver<string>", {
            "TargetValue": source, "Reference": "", "Invert": True, "Target": "$member:grab-cell-image.InteractionTarget",
        }),
        comp("grab-cell-source", "ValueFieldProxySource<string>", {"Field": source}),
    ])])

def header_input(key, size):
    text = editable_text(key, None, size)
    text["components"][-1]["fields"].update(HorizontalAutoSize=True, AutoSizeMax=size)
    target = "$component:" + key + "-label-text"
    face = image(key, HEADER, driven=True)
    face["initialFields"]["InteractionTarget"] = face["fields"].pop("InteractionTarget")
    control = button(key, key, CELL, keeps_focus=True)
    control["initialFields"] = {"Enabled": False}
    control["fields"]["ColorDrivers"][0].update(DisabledColor=HEADER)
    return anchored(key, "Header", FILL, [
        face, control,
        comp(key + "-editor", "TextEditor", {"Text": target, "FinishHandling": "NullOnWhitespace"}),
        comp(key + "-input", "UIX.TextField", {
            "Editor": "$component:" + key + "-editor", "__text": target,
        }, {"Enabled": False}),
        *mode_drivers(key, "Settings", "$member:" + key + "-input.Enabled", "$member:" + key + "-button.Enabled",
                      "$member:" + key + "-image.InteractionTarget", "$slot-member:" + key + "-underline.IsActive"),
    ], [text, anchored(key + "-underline", "Header underline",
                       rect_fields(0, 0, 0, 2, (0, 0), (1, 0)), [image(key + "-underline", EDIT_OUTLINE)])])

def structure_button(key, name, shape, target, *, delete=False):
    # The target is the axis item for insert/delete, or the list for append.
    if delete:
        glyph, bg, fg, sprite_key = "×", RED_BG, RED, "control-round"
        hover, press = [0.49, 0.16, 0.21, 1], [0.66, 0.20, 0.24, 1]
    else:
        glyph, bg, fg, sprite_key = "+", [0.68, 0.76, 0.76, 1], TEAL, "insert-disc"
        hover, press = [1, 1, 1, 1], [0.4, 0.52, 0.5, 1]
    result = tile(key, name, shape, glyph, bg, fg, 22, control=True, sprite=sprite_key)
    control = next(part for part in result["components"] if part["key"] == key + "-button")
    control["fields"]["SendSlotEvents"] = True
    if not delete:
        control["fields"]["BaseColor"] = TEAL
    control["fields"]["ColorDrivers"][0].update(HighlightColor=hover, PressColor=press)
    events = {
        "Target": "$slot:logic",
        "PressedData": {"Tag": "Table/Delete" if delete else "Table/Insert", "Reference": "$slot:" + target},
    }
    if delete:
        events["HoverLeaveData"] = {"Tag": "Table/CancelDelete", "Reference": "$slot:" + target}
    result["components"].append(comp(key + "-press",
                                     "ButtonDynamicImpulseTriggerWithReference<[FrooxEngine]FrooxEngine.Slot>", events))
    return result

def drag_handle(axis, shape, glyph, size, *, resize=False):
    key = axis + ("-resize" if resize else "-move")
    name = "Resize handle" if resize else "Move handle"
    bg, fg = (BLUE_BG, BLUE) if resize else (HEADER, INK)
    handle = tile(key, name, shape, glyph, bg, fg, size, control=True)
    control = next(part for part in handle["components"] if part["key"] == key + "-button")
    # Keep the original button pressed when dragging beyond its rectangle.
    control["fields"].update(SendSlotEvents=True, PassThroughHorizontalMovement=False, PassThroughVerticalMovement=False)
    def event(tag):
        return {"Tag": "Table/" + tag, "Reference": "$slot:" + axis}

    events = {
        "Target": "$slot:logic",
        "PressedData": event("ResizeBegin" if resize else "MoveBegin"),
        "ReleasedData": event("ResizeEnd" if resize else "MoveEnd"),
    }
    if resize:
        events.update(HoverEnterData=event("ResizeHover"), HoverLeaveData=event("ResizeLeave"))
        control["fields"]["ColorDrivers"][0].update(
            HighlightColor=[0.15, 0.36, 0.58, 1], PressColor=[0.19, 0.46, 0.72, 1])
    handle["components"].append(comp(key + "-events",
        "ButtonDynamicImpulseTriggerWithReference<[FrooxEngine]FrooxEngine.Slot>", events))
    return handle

def axis_template(axis):
    col = axis == "column"
    key = axis + "-template"
    header_shape = (rect_fields(1, 1, -1, 41, (0, 1), (1, 1)) if col
                    else rect_fields(-43, 1, -1, -1, (0, 0), (0, 1)))
    # Inactive grips leave the entire heading available to its persistent editor.
    header = header_input(key + "-header", 20 if col else 18)
    grip = drag_handle(key, FILL, "↔" if col else "↕", 16 if col else 13, resize=True)
    heading = anchored(key + "-heading", "Heading", header_shape,
                       [stack(key + "-heading", vertical=not col, Spacing=2)], [
        layout_item(header, **({"FlexibleWidth": 1} if col else {"FlexibleHeight": 1})),
        layout_item(grip, **({"PreferredWidth": 24} if col else {"PreferredHeight": 14})),
    ])
    add_shape = rect_fields(-15, 48, 15, 78) if col else rect_fields(-97, -15, -67, 15)
    delete_shape = (rect_fields(-15, -77, 15, -47, (.5, 0), (.5, 0)) if col
                    else rect_fields(78, -15, 108, 15, (1, .5), (1, .5)))
    sum_shape = (rect_fields(1, -41, -1, -1, (0, 0), (1, 0)) if col
                 else rect_fields(1, 1, 70, -1, (1, 0), (1, 1)))
    total = total_button(key, sum_shape, True)
    setup = anchored(key + "-setup", "Setup tools", FILL, children=[
        structure_button(key + "-insert", "Insert before", add_shape, key),
        structure_button(key + "-delete", "Delete", delete_shape, key, delete=True),
        total_button(key, sum_shape, False),
    ])
    children = [heading, total, setup]
    sum_field = "$member:" + key + "-sum.Value"
    tools = ["$slot-member:" + key + suffix + ".IsActive" for suffix in ("-setup", "-resize")]
    if col:
        tools.append("$slot-member:" + key + "-move.IsActive")
    components = [
        variable(key, "Sum", "bool", False),
        *mode_drivers(key + "-tools", "Settings", *tools),
        comp(key + "-show-sum", "ValueCopy<bool>", {
            "Source": sum_field, "Target": "$slot-member:" + key + "-total.IsActive", "WriteBack": False,
        }),
        comp(key + "-show-enable", "ValueEqualityDriver<bool>", {
            "TargetValue": sum_field, "Reference": False, "Target": "$slot-member:" + key + "-enable-total.IsActive",
        }),
    ]
    if col:
        move = drag_handle(key, FILL, "⋮", 20)
        heading["children"].insert(0, layout_item(move, PreferredWidth=18))
        # Use the space between adjacent insert buttons, even at minimum width.
        selector = tile(key + "-type", "Column type",
                        rect_fields(17, 48, -17, 78, (0, 1), (1, 1)),
                        "string", GREEN, TEAL, 16, control=True, mutable=True, sprite="control-round")
        selector["components"][-1]["fields"]["SendSlotEvents"] = True
        selector["components"].append(comp(key + "-type-press",
            "ButtonDynamicImpulseTriggerWithReference<[FrooxEngine]FrooxEngine.Slot>", {
                "Target": "$slot:logic",
                "PressedData": {"Tag": "Table/NextType", "Reference": "$slot:" + key},
            }))
        setup["children"].append(selector)
        components += [
            dynamic_field(key, "string", "ColumnType", key + "-type-label-text.Content"),
            variable(key, "Size", "float", COLUMN_WIDTH),
            layout_element(key + "-layout", MinWidth=MIN_COLUMN_WIDTH, initial={"PreferredWidth": COLUMN_WIDTH}),
            comp(key + "-width-drive", "ValueCopy<float>", {
                "Source": "$member:" + key + "-size.Value",
                "Target": "$member:" + key + "-layout.PreferredWidth", "WriteBack": False,
            }),
            comp(key + "-size-field", "DynamicReferenceVariable<[FrooxEngine]FrooxEngine.IField<float>>", {
                "VariableName": "Table/SizeField", "Reference": "$member:" + key + "-size.Value",
            }),
        ]
    else:
        move_shape = rect_fields(-63, 1, -45, -1, (0, 0), (0, 1))
        setup["children"].append(drag_handle(key, move_shape, "⋮", 20))
        # Tab navigation follows the slot tree, starting with the row heading.
        children.insert(1, anchored(key + "-cells", "Cells", FILL, [stack(key + "-cells", vertical=False)]))
        components += [
            layout_element(key + "-layout", MinHeight=MIN_ROW_HEIGHT, initial={"PreferredHeight": ROW_HEIGHT}),
            dynamic_field(key, "float", "Size", key + "-layout.PreferredHeight"),
        ]
    result = anchored(key, "Column" if col else "Row", FILL, components, children)
    attach_text_binding(result, key + "-header", "Header")
    result["components"].append(dynamic_field(key, "string", "HeaderPlaceholder",
                                              key + "-header-label-text.NullContent"))
    attach_text_binding(result, key + "-total", "Total")
    return table_scope(result)

def material(key, side):
    return node(key + "-slot", side + " material", [
        comp(key, "UI_UnlitMaterial", {"Sidedness": side, "ZWrite": "On", "AlphaClip": True,
                                      "AlphaCutoff": 0.01, "ZTest": "LessOrEqual",
                                      "OffsetFactor": 1, "OffsetUnits": 100})
    ])

def marker(key, label_text, color, shape=DYNAMIC):
    return tile(key, "Resize guide" if key == "resize-guide" else "Insertion guide",
                shape, label_text, color, PANEL, 16, dynamic=True, mutable=True,
                material="guide-material", enabled=False)

def sprite(key, name, texture_key, fixed_size=None):
    fields = {"Texture": "$component:" + texture_key}
    if fixed_size is not None:
        fields.update({"FixedSize": fixed_size, "Borders": [0.25] * 4})
    return node(key + "-slot", name, [comp(key, "SpriteProvider", fields)])

def write_insert_disc(path):
    size = 64

    def coverage(x, y):
        # One tint for the solid rim and translucent center. The plus is UIX text.
        radius = ((x - size / 2) ** 2 + (y - size / 2) ** 2) ** 0.5
        rim = min(1, max(0, radius - 28.3))
        return min(1, 31.5 - radius) * (0.10 + 0.90 * rim)

    write_white_mask(path, size, coverage)

def write_receive_icon(path):
    # White strokes on transparency, with the same 128 px canvas as the world icons.
    # The arrow and tray remain distinct at the toolbar's 24 px display size.
    strokes = [
        (64, 14, 64, 76), (37, 49, 64, 76), (91, 49, 64, 76),
        (14, 79, 14, 110), (14, 110, 114, 110), (114, 110, 114, 79),
    ]

    def distance(x, y, x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1
        t = ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)
        t = max(0, min(1, t))
        return ((x - x1 - t * dx) ** 2 + (y - y1 - t * dy) ** 2) ** 0.5

    def coverage(x, y):
        return 8.5 - min(distance(x, y, *line) for line in strokes)

    write_white_mask(path, 128, coverage)

def write_rounded_mask(path, size, radius, inset=0, stroke=None):
    corner = size / 2 - inset - radius

    def coverage(x, y):
        edge_x = abs(x - size / 2) - corner
        edge_y = abs(y - size / 2) - corner
        distance = (max(edge_x, 0) ** 2 + max(edge_y, 0) ** 2) ** 0.5
        distance += min(max(edge_x, edge_y), 0) - radius
        outer = 0.5 - distance
        return outer if stroke is None else min(outer, 0.5 + distance + stroke)

    write_white_mask(path, size, coverage)

def write_white_mask(path, size, coverage):
    rows = bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size):
            alpha = round(255 * min(1, max(0, coverage(x + 0.5, y + 0.5))))
            rows.extend((255, 255, 255, alpha))

    def chunk(kind, payload):
        checksum = zlib.crc32(kind + payload)
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", checksum)

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" +
                     chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)) +
                     chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))

# ResDB URLs from the Logo, Edit, Setting and Grab images in the world.
# Keep the texture providers in the item so no reference to the source slots is needed.
LOGO_URL = "resdb:///57bd1e174e8560b3a6660eeca8ee30b801048687851057bf081266ef9b65c8e2.png"
TOOLBAR_ICONS = {
    "edit": "resdb:///f7f679cc164a915222876ac6f192a1ac1373c20bd77e036699701d35c82df203.png",
    "setup": "resdb:///88938bed9583843f2fb88fb866db67532bf9d93e4717d8fdbc18bc225e6fa4c3.webp",
    "grabbable": "resdb:///8b1484c4b51318ce2e870ecf849be0eb8858386c9b6ba99d53ffa4a6250cbe8d.png",
    "receivable": "$asset:receive-icon",
}

def icon_provider(key, url):
    texture = key + "-icon-texture"
    return node(key + "-icon-provider", key.capitalize() + " icon", [
        comp(texture, "StaticTexture2D", {"URL": url}),
        comp(key + "-sprite", "SpriteProvider", {"Texture": "$component:" + texture}),
    ])

def attach_checkbox(control, target, visual):
    action = next(part for part in control["components"] if part["type"].endswith(".UIX.Button"))
    action["fields"]["SendSlotEvents"] = True
    control["components"].append(comp(control["slot"]["key"] + "-checkbox", "UIX.Checkbox", {
        "TargetState": "$member:" + target, "CheckVisual": "$member:" + visual,
    }))

def color_toggle(key, name, target, content):
    # Button multiplies each interaction color by BaseColor, which follows the actual target.
    off = [0.23, 0.31, 0.35, 1]
    on = [0.10, 0.56, 0.40, 1]
    action = button(key, key, [0.84, 0.84, 0.84, 1])
    action["fields"]["ColorDrivers"][0].update(
        HighlightColor=[1, 1, 1, 1], PressColor=[0.65, 0.65, 0.65, 1], DisabledColor=HEADER)
    result = anchored(key, name, FILL, [
        image(key, off, True, driven=True, sprite="control-round"), action,
        comp(key + "-base-color", "BooleanValueDriver<colorX>", {
            "TargetField": "$member:" + key + "-button.BaseColor", "FalseValue": off, "TrueValue": on,
        }),
    ], [content])
    attach_checkbox(result, target, key + "-base-color.State")
    return result

def icon_toggle(key, name, target):
    icon = image(key + "-icon", INK)
    icon["fields"].update(Sprite="$component:" + key + "-sprite", PreserveAspect=True)
    content = anchored(key + "-icon", "Icon", rect_fields(6, 6, -6, -6, (0, 0), (1, 1)), [icon])
    return color_toggle(key, name, target, content)

def toolbar():
    buttons = anchored("modes", "Modes", FILL, [
        comp("modes-layout", "UIX.GridLayout", {
            "CellSize": [36, 36], "Spacing": [8, 0], "HorizontalAlign": "Left", "VerticalAlign": "Middle",
            "ExpandWidthToFit": False, "PreserveAspectOnExpand": False,
        }),
    ], [
        icon_toggle("grabbable", "Grabbable", "grab.Enabled"),
        icon_toggle("receivable", "Receivable", "grab.Receivable"),
        icon_toggle("setup", "Settings", "setup-mode.Value"),
        icon_toggle("edit", "Edit", "edit-mode.Value"),
    ])
    title = input_tile("title", "Title", FILL, None, 23, "Left", edit_gate=True)
    title["components"] += [
        comp("display-name", "ValueField<string>", initial={"Value": DEFAULT_TITLE}),
        comp("title-drive", "ValueCopy<string>", {
            "Source": "$member:display-name.Value", "Target": "$slot-member:item.Name", "WriteBack": False,
        }),
    ]
    return anchored("toolbar", "Toolbar", FILL, [
        stack("toolbar", vertical=False, Spacing=14, PaddingLeft=12, PaddingRight=12, PaddingTop=10, PaddingBottom=6),
    ], [layout_item(title, FlexibleWidth=1), layout_item(buttons, PreferredWidth=168)])

def table_body():
    # Overlap the two axes. Columns supply the preferred width, rows the preferred height.
    data = anchored("data", "Data area", FILL, [*size_reader("data"), overlap("data")], [
        anchored("columns", "Columns", FILL, [stack("columns", vertical=False)]),
        anchored("rows", "Rows", FILL, [stack("rows", vertical=True)]),
        overlay("data-overlay", [
            tile("col-caption", "Row totals heading", rect_fields(1, 1, 70, 41, (1, 1), (1, 1)),
                 "合計", HEADER, MUTED, 16),
            tile("row-caption", "Column totals heading", rect_fields(-43, -41, -1, -1, (0, 0), (0, 0)),
                 "合計", HEADER, MUTED, 16),
            structure_button("last-column", "Add column at end", rect_fields(-15, 48, 15, 78, (1, 1), (1, 1)), "columns"),
            structure_button("last-row", "Add row at end", rect_fields(-97, -15, -67, 15, (0, 0), (0, 0)), "rows"),
        ]),
    ])
    layout = stack("body", vertical=False, ForceExpandHeight=False)
    layout["initialFields"] = {"PaddingLeft": 54, "PaddingTop": 42, "PaddingRight": 12, "PaddingBottom": 12}
    return anchored("body", "Table body", FILL, [layout], [data])

def csv_input():
    # The button must be inside ScrollRect so wheel events on the editor reach it.
    content = input_tile("csv-value", "CSV text",
                         {**rect_fields(0, 0, 0, 0, (0, 1), (1, 1)), "Pivot": [0.5, 1]},
                         "", 18, "Left", multiline=True)
    content["components"].extend([
        stack("csv-value", vertical=True),
        comp("csv-fit", "UIX.ContentSizeFitter", {"HorizontalFit": "Disabled", "VerticalFit": "PreferredSize"}),
        comp("csv-scroll", "UIX.ScrollRect", {
            "ViewportOverride": "$component:csv-viewport-rect", "VerticalAlign": "Top", "HorizontalAlign": "Left",
        }, {"NormalizedPosition": [0, 0]}),
    ])
    # UIX tests the mask graphic before checking any of its children for pointer hits.
    viewport = anchored("csv-viewport", "Viewport", rect_fields(0, 0, -24, 0, (0, 0), (1, 1)), [
        image("csv-viewport", CELL, hit=True), comp("csv-mask", "UIX.Mask", {"ShowMaskGraphic": True}),
        *size_reader("csv-viewport"),
    ], [content])
    # ScrollRect starts at the top (0). A vertical slider starts at the bottom.
    # The slider drives both anchors and TableLayout supplies the offsets.
    handle = anchored("csv-handle", "Handle", {}, [
        image("csv-handle", BLUE, hit=True, driven=True),
    ])
    slider = anchored("csv-slider", "Vertical slider", FILL, [
        image("csv-slider", PANEL, hit=True),
        comp("csv-slider-control", "UIX.Slider<float>", {
            "Enabled": True, "SlideDirection": "Vertical", "Min": 1, "Max": 0, "AnchorOffset": [0.5, 0],
            "HandleAnchorMinDrive": "$member:csv-handle-rect.AnchorMin",
            "HandleAnchorMaxDrive": "$member:csv-handle-rect.AnchorMax",
            "ColorDrivers": [{
                "ColorDrive": "$member:csv-handle-image.Tint", "TintColorMode": "Explicit",
                "NormalColor": BLUE, "HighlightColor": TEAL, "PressColor": EDIT_OUTLINE,
            }],
        }, {"Value": 0}),
    ], [handle])
    bar = anchored("csv-scrollbar", "Scrollbar", rect_fields(-20, 0, 0, 0, (1, 0), (1, 1)),
                   [image("csv-scrollbar", PANEL)], [slider])
    return anchored("csv-input", "CSV input", FILL, children=[viewport, bar])

def csv_panel():
    skip = tile("csv-header", "Ignore CSV header row", FILL, None, control=True, mutable=True)
    skip["components"].append(comp("csv-header-mark", "BooleanValueDriver<string>", {
        "TargetField": "$member:csv-header-label-text.Content",
        "FalseValue": "□ 1行目を除外", "TrueValue": "☑ 1行目を除外",
    }))
    attach_checkbox(skip, "csv-skip.Value", "csv-header-mark.State")
    header = anchored("csv-options", "CSV options", FILL, [
        stack("csv-options", vertical=False, PaddingBottom=1),
    ], [layout_item(skip, PreferredWidth=248)])
    # Keep arbitrary CSV strings from increasing the intrinsic size of the controls.
    actions = anchored("csv-actions", "CSV actions", FILL, [stack("csv-actions", vertical=False, Spacing=8)], [
        layout_item(label("csv-status", "", MUTED, 16, FILL, "Left", True, "Status"),
                    MinWidth=0, PreferredWidth=0, FlexibleWidth=1, MinHeight=0),
        layout_item(tile("csv-apply", "Apply CSV", FILL, "表を置換", GREEN, TEAL,
                         control=True), PreferredWidth=168),
    ])
    content = anchored("csv-content", "CSV content", rect_fields(0, 5, 0, -1, (0, 0), (1, 1)), [
        image("csv", HEADER),
        stack("csv-content", vertical=True, PaddingLeft=12, PaddingRight=12, PaddingTop=5, PaddingBottom=4, Spacing=5),
    ], [
        layout_item(header, PreferredHeight=34),
        layout_item(csv_input(), FlexibleHeight=1),
        layout_item(actions, PreferredHeight=38),
    ])
    return anchored("csv", "CSV import", FILL, children=[content])

def panel():
    footer = anchored("footer", "Settings footer", FILL, [
        stack("footer", vertical=False, HorizontalAlign="Right", PaddingRight=12, PaddingTop=3, PaddingBottom=4),
    ], [
        layout_item(color_toggle("csv-open", "Toggle CSV", "csv-open-state.Value",
                                 label("csv-open-label", "CSV取り込み")), PreferredWidth=138),
    ])
    return anchored("panel", "Panel", FILL, [
        stack("panel", vertical=True), layout_element("panel-element", MinWidth=320),
    ], [
        layout_item(toolbar(), PreferredHeight=54),
        table_body(),
        layout_item(footer, PreferredHeight=45),
        layout_item(csv_panel(), PreferredHeight=220),
    ])

CANVAS = anchored("canvas", "Canvas", FILL, [
    *mode_drivers("edit-border", "Edit", "$member:edit-frame-image.Enabled"),
    *mode_drivers("setup-tools", "Settings", "$member:settings-surface-image.Enabled",
                  "$slot-member:footer.IsActive",
                  "$slot-member:last-column.IsActive", "$slot-member:last-row.IsActive"),
    comp("canvas-component", "UIX.Canvas",
         {"AcceptRemoteTouch": True, "AcceptPhysicalTouch": True, "IgnoreTouchesFromBehind": True},
         {"Size": [0, 0]}),
    comp("canvas-fit", "UIX.ContentSizeFitter", {"HorizontalFit": "PreferredSize", "VerticalFit": "PreferredSize"}),
    *size_reader("panel"),
    overlap("canvas"),
    # Canvas dispatches a drop before the root Grabbable releases its grabber.
    # Clear the hit target while holding the table, but not while holding a cell value.
    comp("block-table-drop", "ReferenceEqualityDriver<[FrooxEngine]FrooxEngine.Grabber>", {
        "TargetReference": "$member:grab._grabber", "Reference": None, "Invert": True,
        "Target": "$member:canvas-component.BlockAllInteractions",
    }),
], [
    # The backdrop fills the overlapping layout behind the panel, with no intrinsic size.
    anchored("backdrop", "Backdrop", FILL, [image("backdrop", PANEL, material="front-material", sprite="panel-round")], [
        anchored("rear", "Rear cover", FILL, [image("rear", PANEL, material="rear-material", sprite="panel-round")], [
            # Keep the logo centered and let PreserveAspect fit it to the available space.
            anchored("rear-logo", "Logo", rect_fields(0, 0, 0, 0, (0.3, 0.3), (0.7, 0.7)), [
                comp("rear-logo-image", "UIX.Image", {
                    "Sprite": "$component:logo-sprite", "Material": "$component:logo-material",
                    "Tint": [0.882353, 0.882353, 0.87843144, 1], "PreserveAspect": True,
                    "FlipHorizontally": True, "InteractionTarget": False,
                }),
            ]),
        ]),
        anchored("settings-surface", "Settings surface", rect_fields(8, 8, -8, -51, (0, 0), (1, 1)), [
            image("settings-surface", SURFACE, initial_enabled=False),
        ]),
    ]),
    panel(),
    overlay("canvas-overlay", [
        anchored("edit-frame", "Edit mode border", FILL, [
            image("edit-frame", EDIT_OUTLINE, material="guide-material", sprite="edit-frame-sprite",
                  initial_enabled=False),
        ]),
        marker("insert-guide", "", TEAL),
        marker("resize-guide", "", BLUE),
        anchored("resize-wash", "Resizing row or column", DYNAMIC,
                 [image("resize-wash", [0.38, 0.64, 0.94, 0.14], material="guide-material",
                        initial_enabled=False)], dynamic=True),
        tile("drag-caption", "Drag target", DYNAMIC, "", TEAL, PANEL, 16, dynamic=True, mutable=True,
             sprite="control-round", material="guide-material", enabled=False, driven_bg=True, driven_fg=True),
    ]),
], dynamic=False)
CANVAS["components"].pop(0)  # Canvas creates its own root RectTransform.
CANVAS["slot"]["scale"] = [0.001] * 3
def cell_presentation(cell):
    # Keep the same TextEditor and raw string for editing, Grab and Paste.
    # Gate presses independently of TextField.Enabled so a bool cell can
    # still accept native drops without focusing the keyboard.
    formatted = label("cell-formatted", None, size=20, mutable=True, name="Formatted",
                      shape=rect_fields(8, 3, -8, -3, (0, 0), (1, 1)))
    formatted["components"][-1]["fields"].update(HorizontalAutoSize=True, AutoSizeMin=0, AutoSizeMax=20)
    box = anchored("cell-check", "Checkbox", rect_fields(-17, -17, 17, 17, (.5, .5), (.5, .5)), [
        image("cell-check", HEADER, True, driven=True, sprite="control-round"),
        button("cell-check", "cell-check", HEADER),
        comp("cell-check-value", "ValueField<bool>", initial={"Value": False}),
    ], [anchored("cell-tick", "Check", rect_fields(6, 6, -6, -6, (0, 0), (1, 1)), [
        image("cell-tick", TEAL, initial_enabled=False, sprite="control-round"),
    ])])
    attach_checkbox(box, "cell-check-value.Value", "cell-tick-image.Enabled")
    box["components"].append(comp("cell-check-press",
        "ButtonDynamicImpulseTriggerWithReference<[FrooxEngine]FrooxEngine.Slot>", {
            "Target": "$slot:logic",
            "PressedData": {"Tag": "Table/CheckCell", "Reference": "$slot:cell-template"},
        }))
    cell["children"].extend([formatted, box])
    cell["components"].extend([
        comp("cell-editing", "DynamicValueVariable<bool>", {"VariableName": "Cell/Editing"}, {"Value": False}),
        dynamic_field("cell", "bool", "TextPress", "cell-template-input-face-button.SendSlotEvents", space="Cell"),
        comp("cell-bool-source", "DynamicValueVariable<string>", {"VariableName": "Cell/BoolSource"}),
        comp("cell-accepted", "DynamicValueVariable<string>", {"VariableName": "Cell/Accepted"}),
        dynamic_field("cell", "bool", "RawVisible", "cell-template-label-text.Enabled", space="Cell"),
        dynamic_field("cell", "string", "Formatted", "cell-formatted-text.Content", space="Cell"),
        dynamic_field("cell", "bool", "Checked", "cell-check-value.Value", space="Cell"),
        dynamic_field("cell", "bool", "Invalid", "cell-warning.State", space="Cell"),
        comp("cell-warning", "BooleanValueDriver<colorX>", {
            "TargetField": "$member:cell-template-label-text.Color", "TrueValue": RED, "FalseValue": INK,
        }),
    ])

CELL_TEMPLATE = input_tile("cell-template", "Cell", FILL, None, edit_gate=True, cell=True)
cell_presentation(CELL_TEMPLATE)
CELL_TEMPLATE["components"] += [
    layout_element("cell-template-layout", MinWidth=MIN_COLUMN_WIDTH, initial={"PreferredWidth": COLUMN_WIDTH}),
    comp("cell-template-width", "ValueCopy<float>", {
        "Target": "$member:cell-template-layout.PreferredWidth", "WriteBack": False,
    }),
    comp("cell-template-width-source", "DynamicReference<[FrooxEngine]FrooxEngine.IField<float>>", {
        "VariableName": "Cell/WidthSource", "TargetReference": "$member:cell-template-width.Source",
        "OverrideOnLink": False,
    }),
]
TEMPLATES = node("templates", "Templates", children=[
    # During duplication cell fields must never register in the enclosing row's space.
    axis_template("column"), axis_template("row"), table_scope(CELL_TEMPLATE, "Cell"),
])
def dump(path, document):
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

def binding(selector, drive=False):
    return {"mode": "drive" if drive else "source", "target": selector}

def add_module(modules, name, inputs, outputs=(), *, parent=None, depends=()):
    result = {
        "name": name, "module": name, "source": name + ".pg",
        "bindings": {**{key: binding(value) for key, value in inputs.items()},
                     **{key: binding(value, True) for key, value in dict(outputs).items()}},
    }
    if depends:
        result["dependsOn"] = list(depends)
    if parent:
        result["parent"] = "$slot:" + parent
    modules.append(result)

def main():
    assets = PROJECT / "content" / "spreadsheet-assets"
    write_rounded_mask(assets / "ui-round-fill.png", 256, radius=53, inset=11.25)
    write_insert_disc(assets / "insert-disc.png")
    write_rounded_mask(assets / "edit-frame.png", 128, radius=23, stroke=2.5)
    write_receive_icon(assets / "receive-icon.png")
    document = {"schemaVersion": "1", "ownership": {"key": "hamadori-spreadsheet"}, "assets": {
        "round-mask": {"kind": "texture", "source": "spreadsheet-assets/ui-round-fill.png"},
        "add-disc": {"kind": "texture", "source": "spreadsheet-assets/insert-disc.png"},
        "edit-frame": {"kind": "texture", "source": "spreadsheet-assets/edit-frame.png"},
        "receive-icon": {"kind": "texture", "source": "spreadsheet-assets/receive-icon.png"},
    },
                **node("item", DEFAULT_TITLE, [
                           comp("object-root", "ObjectRoot"),
                           comp("mode-space", "DynamicVariableSpace", {"SpaceName": "FlexTable", "OnlyDirectBinding": True}),
                           comp("grab", "Grabbable", {"Scalable": True}),
                       ],
                       [node("dv", "DV", children=[
                            node("tool-name-slot", "ToolName", [
                                comp("tool-name", "DynamicValueVariable<string>",
                                     {"VariableName": "FlexTable/ToolName", "Value": TOOL_NAME}),
                            ]),
                            node("version-slot", "Version", [
                                comp("version", "DynamicValueVariable<string>",
                                     {"VariableName": "FlexTable/Version", "Value": VERSION}),
                            ]),
                            node("title-slot", "Title", [
                                dynamic_field("title", "string", "Title", "title-label-text.Content", space="FlexTable"),
                            ]),
                            node("csv-source-slot", "CsvSource", [
                                dynamic_field("csv-value", "string", "CsvSource", "csv-value-label-text.Content", space="FlexTable"),
                            ]),
                            node("edit-mode-slot", "Edit", [mode_variable("edit-mode", "Edit")]),
                            node("setup-mode-slot", "Settings", [mode_variable("setup-mode", "Settings")]),
                            node("view-mode-slot", "Viewing", [
                                mode_variable("view-mode", "Viewing", True),
                                comp("view-inverse", "ValueEqualityDriver<bool>", {
                                    "TargetValue": "$member:edit-mode.Value", "Reference": False,
                                    "Target": "$member:view-mode.Value",
                                }),
                            ]),
                        ]),
                        node("assets", "Assets", children=[
                            material("front-material", "Front"), material("rear-material", "Back"),
                            icon_provider("logo", LOGO_URL),
                            node("logo-material-slot", "Logo material", [
                                comp("logo-material", "UI_UnlitMaterial", {
                                    "Sidedness": "Back", "ZWrite": "Auto", "ZTest": "LessOrEqual",
                                    "AlphaClip": True, "AlphaCutoff": 0.01, "OffsetFactor": -1, "OffsetUnits": 0,
                                }),
                            ]),
                            node("guide-material-slot", "Guide material", [
                                comp("guide-material", "UI_UnlitMaterial", {
                                    "Sidedness": "Front", "ZWrite": "Off", "ZTest": "LessOrEqual",
                                    "OffsetFactor": -1, "OffsetUnits": -16,
                                }),
                            ]),
                            node("round-texture-slot", "Round mask texture", [
                                comp("round-texture", "StaticTexture2D", {"URL": "$asset:round-mask"}),
                            ]),
                            node("insert-texture-slot", "Insert disc texture", [
                                comp("insert-texture", "StaticTexture2D", {"URL": "$asset:add-disc"}),
                            ]),
                            node("edit-frame-texture-slot", "Edit frame texture", [
                                comp("edit-frame-texture", "StaticTexture2D", {"URL": "$asset:edit-frame"}),
                            ]),
                            *(icon_provider(key, url) for key, url in TOOLBAR_ICONS.items()),
                            sprite("panel-round", "Panel rounding", "round-texture", 48),
                            sprite("control-round", "Control rounding", "round-texture", 24),
                            sprite("insert-disc", "Insert disc", "insert-texture"),
                            sprite("edit-frame-sprite", "Edit frame sprite", "edit-frame-texture", 48),
                        ]),
                        node("logic", "Logic"), node("state", "State", children=[
                          node("row-totals-state", "Has row totals", [comp("row-totals", "ValueField<bool>")]),
                          node("column-totals-state", "Has column totals", [comp("column-totals", "ValueField<bool>")]),
                          node("csv-state", "CSV state", [
                            comp("csv-open-state", "ValueField<bool>", initial={"Value": False}),
                          ], [
                              node("csv-skip-state", "Skip first record", [
                                  comp("csv-skip", "ValueField<bool>", initial={"Value": True}),
                              ]),
                          ]),
                          node("next-column-state", "Next column ID", [
                              comp("next-column", "ValueField<int>", initial={"Value": 0}),
                          ]),
                          node("next-row-state", "Next row ID", [
                              comp("next-row", "ValueField<int>", initial={"Value": 1}),
                          ]),
                          node("structure-revision-state", "Structure revision", [
                              comp("structure-revision", "ValueField<int>", initial={"Value": 0}),
                          ]),
                          node("preview-state", "Pointer preview", [
                              comp("preview", "ValueField<float4>", initial={"Value": [0, 0, 0, 0]}),
                              comp("preview-text", "ValueField<string>", initial={"Value": ""}),
                          ]),
                          node("csv-stage", "CSV staging", children=[
                              node("stage-columns", "Columns"), node("stage-rows", "Rows"),
                          ]),
                        ]), CANVAS, TEMPLATES],
                       parent="Root", position=[0.0, 1.82, -1.56], scale=[1, 1, 1],
                       managedFields=["scale"])}
    check_button_colors(document)
    dump(PROJECT / "content" / "spreadsheet.json", document)
    modules = []
    total_flags = {"HasRowTotals": "$member:row-totals.Value", "HasColumnTotals": "$member:column-totals.Value"}
    add_module(modules, "TableLayout", {
        **total_flags, "Logic": "$slot:logic", "CsvOpen": "$member:csv-open-state.Value",
        "CsvPanel": "$slot:csv",
        "ViewportSize": "$member:csv-viewport-size.Value", "TextSize": "$member:csv-value-label-size.Value",
        "ScrollPosition": "$member:csv-scroll.NormalizedPosition", "ScrollValue": "$member:csv-slider-control.Value",
        "ColumnCaption": "$slot:col-caption", "RowCaption": "$slot:row-caption",
    }, {
        "TitlePlaceholder": "$member:title-label-text.NullContent", "DisplayName": "$member:display-name.Value",
        "BodyLeft": "$member:body-layout.PaddingLeft", "BodyTop": "$member:body-layout.PaddingTop",
        "BodyRight": "$member:body-layout.PaddingRight", "BodyBottom": "$member:body-layout.PaddingBottom",
        "InputHeight": "$member:csv-value-input-face-element.MinHeight",
        "HandleMin": "$member:csv-handle-rect.OffsetMin", "HandleMax": "$member:csv-handle-rect.OffsetMax",
    })
    add_module(modules, "TableTotals", {
        **total_flags, "Columns": "$slot:columns", "Rows": "$slot:rows",
    })
    add_module(modules, "TableCsv", {
        "Logic": "$slot:logic", "StageRows": "$slot:stage-rows",
        "CsvOpen": "$member:csv-open-state.Value", "SkipHeader": "$member:csv-skip.Value",
        "Status": "$member:csv-status-text.Content",
        "ApplyButton": "$component:csv-apply-button",
    })
    add_module(modules, "TablePointer", {
        "Logic": "$slot:logic",
        "Columns": "$slot:columns", "Rows": "$slot:rows",
        "PanelSize": "$member:panel-size.Value",
        "StructureRevision": "$member:structure-revision.Value",
        "DataSize": "$member:data-size.Value", "PanelMinWidth": "$member:panel-element.MinWidth",
        "FirstX": "$member:body-layout.PaddingLeft", "RightPadding": "$member:body-layout.PaddingRight",
        "TopPadding": "$member:body-layout.PaddingTop", "ToolbarHeight": "$member:toolbar-element.PreferredHeight",
        "MinColumnWidth": "$member:column-template-layout.MinWidth", "MinRowHeight": "$member:row-template-layout.MinHeight",
        "Preview": "$member:preview.Value",
        "PreviewText": "$member:preview-text.Value",
    }, {
        "InsertVisible": "$member:insert-guide-image.Enabled",
        "ResizeVisible": "$member:resize-guide-image.Enabled",
        "WashVisible": "$member:resize-wash-image.Enabled",
        "CaptionVisible": "$member:drag-caption-image.Enabled",
        "CaptionTextVisible": "$member:drag-caption-label-text.Enabled",
        "InsertMin": "$member:insert-guide-rect.OffsetMin", "InsertMax": "$member:insert-guide-rect.OffsetMax",
        "ResizeMin": "$member:resize-guide-rect.OffsetMin", "ResizeMax": "$member:resize-guide-rect.OffsetMax",
        "WashMin": "$member:resize-wash-rect.OffsetMin", "WashMax": "$member:resize-wash-rect.OffsetMax",
        "CaptionMin": "$member:drag-caption-rect.OffsetMin", "CaptionMax": "$member:drag-caption-rect.OffsetMax",
        "CaptionText": "$member:drag-caption-label-text.Content",
        "CaptionBackground": "$member:drag-caption-image.Tint",
        "CaptionForeground": "$member:drag-caption-label-text.Color",
    })
    for axis in ("column", "row"):
        handles = []
        template = axis + "-template"
        add_module(handles, "HandleInput", {
            "Move": "$component:" + template + "-move-button",
            "Resize": "$component:" + template + "-resize-button",
            "Logic": "$slot:logic",
        })
        dump(MODULES / (axis + "-modules.json"), {
            "schemaVersion": "1", "projectDirectory": ".", "parent": "$slot:" + template,
            "worldState": STATE, "deployState": "../../.resoloop/flux-state/spreadsheet-" + axis + ".json",
            "modules": handles,
        })
    cell_modules = []
    add_module(cell_modules, "CellInput", {
        "Cell": "$slot:cell-template",
        "Face": "$component:cell-template-input-face-button",
        "Editor": "$component:cell-template-input-face-editor", "Logic": "$slot:logic",
    })
    dump(MODULES / "cell-modules.json", {
        "schemaVersion": "1", "projectDirectory": ".", "parent": "$slot:cell-template",
        "worldState": STATE, "deployState": "../../.resoloop/flux-state/spreadsheet-cell.json",
        "modules": cell_modules,
    })
    main_bindings = {
        **total_flags,
        "Logic": "$slot:logic",
        "Columns": "$slot:columns", "Rows": "$slot:rows", "Templates": "$slot:templates",
        "ColumnTemplate": "$slot:column-template", "RowTemplate": "$slot:row-template",
        "CellTemplate": "$slot:cell-template",
        "Stage": "$slot:csv-stage", "StageColumns": "$slot:stage-columns", "StageRows": "$slot:stage-rows",
        "CsvOpen": "$member:csv-open-state.Value",
        "NextColumn": "$member:next-column.Value", "NextRow": "$member:next-row.Value",
        "StructureRevision": "$member:structure-revision.Value",
    }
    add_module(modules, "Table", main_bindings, depends=["TableLayout", "TableTotals", "TablePointer", "TableCsv"])
    dump(MODULES / "modules.json", {
        "schemaVersion": "1", "projectDirectory": ".", "parent": "$slot:logic",
        "worldState": STATE, "deployState": "../../.resoloop/flux-state/spreadsheet.json",
        "modules": modules,
    })

if __name__ == "__main__":
    main()
