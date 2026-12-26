#!/usr/bin/env python3
"""Generate content/desktop-hud.json for TRPGDesktopHud (Desktop-overlay multi-character HUD + world-space config panel)."""
from __future__ import annotations

from pathlib import Path
from uix_helpers import workspace_parent, write_manifest

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "content" / "desktop-hud.json"

CIRCLE_TEX_URL = "resdb:///cb7ba11c8a391d6c8b4b5c5122684888a6a719179996e88c954a49b6b031a845.png"

# Core Component Types
T_OBJ_ROOT = "[FrooxEngine]FrooxEngine.ObjectRoot"
T_GRABBABLE = "[FrooxEngine]FrooxEngine.Grabbable"
T_PAU = "[FrooxEngine]FrooxEngine.PositionAtUser"
T_RTO = "[FrooxEngine]FrooxEngine.RenderTransformOverride"
T_DV_SPACE = "[FrooxEngine]FrooxEngine.DynamicVariableSpace"
T_CANVAS = "[FrooxEngine]FrooxEngine.UIX.Canvas"
T_RECT = "[FrooxEngine]FrooxEngine.UIX.RectTransform"
T_IMAGE = "[FrooxEngine]FrooxEngine.UIX.Image"
T_RAW_IMAGE = "[FrooxEngine]FrooxEngine.UIX.RawImage"
T_TEXT = "[FrooxEngine]FrooxEngine.UIX.Text"
T_BUTTON = "[FrooxEngine]FrooxEngine.UIX.Button"
T_TEXT_FIELD = "[FrooxEngine]FrooxEngine.UIX.TextField"
T_TEXT_EDITOR = "[FrooxEngine]FrooxEngine.TextEditor"
T_HLAYOUT = "[FrooxEngine]FrooxEngine.UIX.HorizontalLayout"
T_VLAYOUT = "[FrooxEngine]FrooxEngine.UIX.VerticalLayout"
T_LAYOUT_ELEM = "[FrooxEngine]FrooxEngine.UIX.LayoutElement"
T_IGNORE_LAYOUT = "[FrooxEngine]FrooxEngine.UIX.IgnoreLayout"
T_FITTER = "[FrooxEngine]FrooxEngine.UIX.ContentSizeFitter"
T_MASK = "[FrooxEngine]FrooxEngine.UIX.Mask"
T_SCROLL = "[FrooxEngine]FrooxEngine.UIX.ScrollRect"
T_UI_MAT = "[FrooxEngine]FrooxEngine.UI_UnlitMaterial"
T_UI_TEXT_MAT = "[FrooxEngine]FrooxEngine.UI_TextUnlitMaterial"
T_STATIC_TEX = "[FrooxEngine]FrooxEngine.StaticTexture2D"
T_SPRITE = "[FrooxEngine]FrooxEngine.SpriteProvider"
T_FMT = "[FrooxEngine]FrooxEngine.MultiValueTextFormatDriver"
T_MULTI_BOOL = "[FrooxEngine]FrooxEngine.MultiBoolConditionDriver"
T_BTN_TRIG = "[FrooxEngine]FrooxEngine.ButtonDynamicImpulseTrigger"

SLOT_T = "[FrooxEngine]FrooxEngine.Slot"
TEX_PROVIDER_T = "[FrooxEngine]FrooxEngine.IAssetProvider<[FrooxEngine]FrooxEngine.ITexture2D>"

T_BTN_VAL_STR = "[FrooxEngine]FrooxEngine.ButtonValueSet<string>"
T_BTN_REF_SLOT = f"[FrooxEngine]FrooxEngine.ButtonReferenceSet<{SLOT_T}>"

T_VMD_F3 = "[FrooxEngine]FrooxEngine.ValueMultiDriver<float3>"
T_VMD_F2 = "[FrooxEngine]FrooxEngine.ValueMultiDriver<float2>"
T_VMD_FLOAT = "[FrooxEngine]FrooxEngine.ValueMultiDriver<float>"
T_VMD_BOOL = "[FrooxEngine]FrooxEngine.ValueMultiDriver<bool>"
T_VMD_STR = "[FrooxEngine]FrooxEngine.ValueMultiDriver<string>"
T_VMD_COL = "[FrooxEngine]FrooxEngine.ValueMultiDriver<colorX>"

T_VF_BOOL = "[FrooxEngine]FrooxEngine.ValueField<bool>"
T_VF_INT = "[FrooxEngine]FrooxEngine.ValueField<int>"
T_VF_FLOAT = "[FrooxEngine]FrooxEngine.ValueField<float>"
T_VF_STR = "[FrooxEngine]FrooxEngine.ValueField<string>"
T_VF_COL = "[FrooxEngine]FrooxEngine.ValueField<colorX>"
T_RF_SLOT = f"[FrooxEngine]FrooxEngine.ReferenceField<{SLOT_T}>"

T_UOV_INT = "[FrooxEngine]FrooxEngine.ValueUserOverride<int>"
T_UOV_FLOAT = "[FrooxEngine]FrooxEngine.ValueUserOverride<float>"
T_UOV_BOOL = "[FrooxEngine]FrooxEngine.ValueUserOverride<bool>"

T_DV_BOOL = "[FrooxEngine]FrooxEngine.DynamicValueVariable<bool>"
T_DV_INT = "[FrooxEngine]FrooxEngine.DynamicValueVariable<int>"
T_DV_STR = "[FrooxEngine]FrooxEngine.DynamicValueVariable<string>"
T_DR_SLOT = f"[FrooxEngine]FrooxEngine.DynamicReferenceVariable<{SLOT_T}>"

T_DVV_BOOL = "[FrooxEngine]FrooxEngine.DynamicValueVariableDriver<bool>"
T_DVV_INT = "[FrooxEngine]FrooxEngine.DynamicValueVariableDriver<int>"
T_DVV_FLOAT = "[FrooxEngine]FrooxEngine.DynamicValueVariableDriver<float>"
T_DVV_STR = "[FrooxEngine]FrooxEngine.DynamicValueVariableDriver<string>"
T_DVV_COL = "[FrooxEngine]FrooxEngine.DynamicValueVariableDriver<colorX>"
T_DVV_URI = "[FrooxEngine]FrooxEngine.DynamicValueVariableDriver<Uri>"
T_DRV_TEX = f"[FrooxEngine]FrooxEngine.DynamicReferenceVariableDriver<{TEX_PROVIDER_T}>"

T_EQ_STR = "[FrooxEngine]FrooxEngine.ValueEqualityDriver<string>"
T_EQ_INT = "[FrooxEngine]FrooxEngine.ValueEqualityDriver<int>"
T_EQ_URI = "[FrooxEngine]FrooxEngine.ValueEqualityDriver<Uri>"
T_BOOL_DRV_STR = "[FrooxEngine]FrooxEngine.BooleanValueDriver<string>"
T_BOOL_DRV_COL = "[FrooxEngine]FrooxEngine.BooleanValueDriver<colorX>"
T_VAL_COPY_BOOL = "[FrooxEngine]FrooxEngine.ValueCopy<bool>"
T_VAL_COPY_STR = "[FrooxEngine]FrooxEngine.ValueCopy<string>"
T_VAL_COPY_COL = "[FrooxEngine]FrooxEngine.ValueCopy<colorX>"
T_REF_COPY_SLOT = f"[FrooxEngine]FrooxEngine.ReferenceCopy<{SLOT_T}>"
T_REF_EQ_TEX = f"[FrooxEngine]FrooxEngine.ReferenceEqualityDriver<{TEX_PROVIDER_T}>"

# HUD translucent palette (text opaque alpha=1.0)
C_CARD_BG = [0.04, 0.06, 0.10, 0.34]
C_PANEL_INNER = [0.06, 0.08, 0.14, 0.22]
C_TRACK = [0.06, 0.08, 0.13, 0.26]
C_ACCENT = [0.38, 0.82, 0.98, 1.0]
C_YELLOW = [0.98, 0.82, 0.34, 1.0]
C_TEXT_MAIN = [0.96, 0.97, 1.0, 1.0]
C_TEXT_SUB = [0.74, 0.80, 0.90, 1.0]
C_HP_FILL = [0.16, 0.62, 0.30, 0.55]
C_BADGE_BG = [0.12, 0.18, 0.28, 0.48]
C_GM_BG = [0.35, 0.20, 0.48, 0.55]
C_GM_FG = [0.84, 0.62, 1.0, 1.0]

# World config panel opaque dark-navy palette (matches TRPGDataStore)
P_DARK_BG = [0.07, 0.08, 0.12, 1.0]
P_SEC_BG = [0.10, 0.12, 0.18, 1.0]
P_ED_BG = [0.08, 0.10, 0.16, 1.0]
P_SCROLL_BG = [0.05, 0.06, 0.09, 1.0]
P_INPUT_BG = [0.04, 0.05, 0.08, 1.0]
P_ROW_NORM = [0.13, 0.15, 0.22, 1.0]
P_ROW_SEL = [0.15, 0.32, 0.44, 1.0]
P_BTN_NORM = [0.17, 0.20, 0.28, 1.0]
P_BTN_ACT = [0.16, 0.40, 0.54, 1.0]
P_BTN_ON = [0.14, 0.48, 0.30, 1.0]
P_BTN_OFF = [0.18, 0.20, 0.26, 1.0]
P_GM_BG = [0.29, 0.18, 0.39, 1.0]

# Color presets for panel swatches (0=Auto, 1..8=Named)
COLOR_PRESETS = [
    ("自動", [0.24, 0.28, 0.38, 1.0]),
    ("緑", [0.16, 0.56, 0.28, 1.0]),
    ("青", [0.16, 0.46, 0.74, 1.0]),
    ("紫", [0.48, 0.32, 0.72, 1.0]),
    ("赤", [0.72, 0.20, 0.22, 1.0]),
    ("橙", [0.76, 0.44, 0.14, 1.0]),
    ("黄", [0.68, 0.56, 0.12, 1.0]),
    ("水", [0.16, 0.58, 0.64, 1.0]),
    ("灰", [0.38, 0.42, 0.48, 1.0]),
]


def make_node(
    key: str,
    name: str,
    components=None,
    children=None,
    position=None,
    rotation=None,
    scale=None,
    active: bool | None = None,
    managed_fields=None,
    parent=None,
):
    slot: dict = {"key": key, "name": name}
    if parent is not None:
        slot["parent"] = parent
    if position is not None:
        slot["position"] = list(position)
    if rotation is not None:
        slot["rotation"] = list(rotation)
    if scale is not None:
        slot["scale"] = list(scale)
    if managed_fields is not None:
        slot["managedFields"] = list(managed_fields)
    node: dict = {"slot": slot}
    if components:
        node["components"] = components
    if children:
        node["children"] = children
    return node


def make_rect(
    key: str,
    anchor_min=(0.0, 0.0),
    anchor_max=(1.0, 1.0),
    offset_min=(0.0, 0.0),
    offset_max=(0.0, 0.0),
    pivot=(0.5, 0.5),
    omit_fields=None,
):
    omit = set(omit_fields or ())
    fields: dict = {}
    if "AnchorMin" not in omit:
        fields["AnchorMin"] = list(anchor_min)
    if "AnchorMax" not in omit:
        fields["AnchorMax"] = list(anchor_max)
    if "OffsetMin" not in omit:
        fields["OffsetMin"] = list(offset_min)
    if "OffsetMax" not in omit:
        fields["OffsetMax"] = list(offset_max)
    if "Pivot" not in omit:
        fields["Pivot"] = list(pivot)
    return {"key": key, "type": T_RECT, "fields": fields}


def make_hud_image(key: str, tint=None, sprite_key: str | None = "sprite_sm", interaction_target: bool = False):
    fields: dict = {"Material": "$component:mat_hud_ui", "InteractionTarget": interaction_target}
    if sprite_key is not None:
        fields["Sprite"] = f"$component:{sprite_key}"
        fields["NineSliceSizing"] = "FixedSize"
    if tint is not None:
        fields["Tint"] = list(tint)
    return {"key": key, "type": T_IMAGE, "fields": fields}


def make_hud_text(
    key: str,
    content: str | None,
    size: float | None = 15.0,
    color=C_TEXT_MAIN,
    h_align: str = "Left",
    v_align: str = "Middle",
    interaction_target: bool = False,
    omit_color: bool = False,
    auto_size_x: bool = False,
    auto_size_min: float = 8.0,
    auto_size_max: float = 16.0,
):
    fields: dict = {
        "HorizontalAlign": h_align,
        "VerticalAlign": v_align,
        "InteractionTarget": interaction_target,
        "Materials": ["$component:mat_hud_text"],
    }
    if size is not None:
        fields["Size"] = size
    if auto_size_x:
        fields["HorizontalAutoSize"] = True
        fields["AutoSizeMin"] = auto_size_min
        fields["AutoSizeMax"] = auto_size_max
    if not omit_color:
        fields["Color"] = list(color)
    if content is not None:
        fields["Content"] = content
    return {"key": key, "type": T_TEXT, "fields": fields}


def make_panel_image(key: str, tint=None, sprite_key: str | None = "sprite_panel_sm", material_key: str | None = None, interaction_target: bool = False):
    fields: dict = {"InteractionTarget": interaction_target}
    if material_key is not None:
        fields["Material"] = f"$component:{material_key}"
    if sprite_key is not None:
        fields["Sprite"] = f"$component:{sprite_key}"
        fields["NineSliceSizing"] = "FixedSize"
    if tint is not None:
        fields["Tint"] = list(tint)
    return {"key": key, "type": T_IMAGE, "fields": fields}


def make_panel_text(
    key: str,
    content: str | None,
    size: float = 14.5,
    color=C_TEXT_MAIN,
    h_align: str = "Left",
    v_align: str = "Middle",
    interaction_target: bool = False,
    auto_size_x: bool = False,
    auto_size_min: float = 8.0,
):
    fields: dict = {
        "Size": size,
        "Color": list(color),
        "HorizontalAlign": h_align,
        "VerticalAlign": v_align,
        "InteractionTarget": interaction_target,
    }
    if auto_size_x:
        fields["HorizontalAutoSize"] = True
        fields["AutoSizeMin"] = auto_size_min
        fields["AutoSizeMax"] = size
    if content is not None:
        fields["Content"] = content
    return {"key": key, "type": T_TEXT, "fields": fields}


def make_color_driver(img_key: str, hi_delta=None, pr_delta=None, explicit=None):
    if explicit is not None:
        n, h, p, d = explicit
        return {
            "ColorDrive": f"$member:{img_key}.Tint",
            "TintColorMode": "Explicit",
            "NormalColor": list(n),
            "HighlightColor": list(h),
            "PressColor": list(p),
            "DisabledColor": list(d),
        }
    return {
        "ColorDrive": f"$member:{img_key}.Tint",
        "TintColorMode": "Additive",
        "NormalColor": [0.0, 0.0, 0.0, 0.0],
        "HighlightColor": list(hi_delta or [0.10, 0.13, 0.18, 0.0]),
        "PressColor": list(pr_delta or [0.18, 0.22, 0.28, 0.0]),
        "DisabledColor": [0.0, 0.0, 0.0, 0.0],
    }


def make_driver_slot(slot_key: str, name: str, drv_key: str, drv_type: str, value, drives: list[str]):
    return make_node(
        slot_key,
        name,
        components=[{"key": drv_key, "type": drv_type, "fields": {"Value": value, "Drives": drives}}],
    )


def make_world_dv_slot(slot_key: str, name: str, vf_key: str, vf_type: str, dvv_type: str, var_name: str, default_val):
    return make_node(
        slot_key,
        name,
        components=[
            {"key": vf_key, "type": vf_type, "initialFields": {"Value": default_val}},
            {
                "key": f"{vf_key}_drv",
                "type": dvv_type,
                "fields": {"VariableName": var_name, "Target": f"$member:{vf_key}.Value", "DefaultValue": default_val},
            },
        ],
    )


def make_byid_val_slot(
    slot_key: str,
    name: str,
    key_prefix: str,
    vf_type: str,
    dvv_type: str,
    default_val,
    id_member: str,
    has_member: str,
    field_name: str,
):
    return make_node(
        slot_key,
        name,
        components=[
            {"key": f"{key_prefix}_vf", "type": vf_type, "initialFields": {"Value": default_val}},
            {
                "key": f"{key_prefix}_drv",
                "type": dvv_type,
                "fields": {"Target": f"$member:{key_prefix}_vf.Value", "DefaultValue": default_val},
            },
            {
                "key": f"{key_prefix}_fmt",
                "type": T_FMT,
                "fields": {
                    "Format": "",
                    "Sources": [id_member],
                    "Text": f"$member:{key_prefix}_drv.VariableName",
                },
            },
            {
                "key": f"{key_prefix}_gate",
                "type": T_BOOL_DRV_STR,
                "fields": {
                    "FalseValue": "",
                    "TrueValue": f"World/TRPG.Chr.ById.{{0}}.{field_name}",
                    "TargetField": f"$member:{key_prefix}_fmt.Format",
                },
            },
            {
                "key": f"{key_prefix}_gcp",
                "type": T_VAL_COPY_BOOL,
                "fields": {"Source": has_member, "Target": f"$member:{key_prefix}_gate.State", "WriteBack": False},
            },
        ],
    )


def make_panel_button(
    slot_key: str,
    name: str,
    label: str | None,
    bg_color=P_BTN_NORM,
    flex_w: float = 1.0,
    min_h: float = 30.0,
    min_w: float | None = None,
    font_size: float = 13.0,
    text_key: str | None = None,
    drive_base_color: bool = False,
    drive_text: bool = False,
    extra_comps=None,
    managed_fields=None,
):
    t_key = text_key or f"{slot_key}_txt"
    le_fields: dict = {"FlexibleWidth": flex_w, "MinHeight": min_h, "PreferredHeight": min_h}
    if min_w is not None:
        le_fields["MinWidth"] = min_w
        le_fields["PreferredWidth"] = min_w
    btn_fields: dict = {"ColorDrivers": [make_color_driver(f"{slot_key}_img")]}
    if not drive_base_color:
        btn_fields["BaseColor"] = list(bg_color)
    comps = [
        make_rect(f"{slot_key}_rect"),
        {"key": f"{slot_key}_le", "type": T_LAYOUT_ELEM, "fields": le_fields},
        make_panel_image(f"{slot_key}_img", None, sprite_key="sprite_panel_sm", interaction_target=True),
        {"key": f"{slot_key}_btn", "type": T_BUTTON, "fields": btn_fields},
    ]
    if extra_comps:
        comps.extend(extra_comps)
    return make_node(
        slot_key,
        name,
        managed_fields=managed_fields,
        components=comps,
        children=[
            make_node(
                f"{slot_key}_lbl",
                "Label",
                components=[
                    make_rect(f"{slot_key}_lbl_rect", offset_min=(3, 1), offset_max=(-3, -1)),
                    make_panel_text(t_key, None if drive_text else label, size=font_size, color=C_TEXT_MAIN, h_align="Center", v_align="Middle", auto_size_x=True, auto_size_min=8.0),
                ],
            )
        ],
    )


def make_panel_text_input(key: str, name: str, placeholder: str, initial_text: str = "", flex_w: float = 1.0, min_h: float = 28.0, min_w: float = 60.0):
    txt_fields: dict = {
        "Size": 13.0,
        "Color": list(C_TEXT_MAIN),
        "HorizontalAlign": "Left",
        "VerticalAlign": "Middle",
        "ParseRichText": False,
        "InteractionTarget": False,
        "HorizontalAutoSize": True,
        "VerticalAutoSize": True,
        "AutoSizeMin": 8.0,
        "AutoSizeMax": 13.0,
        "NullContent": f"<color=#6E7785>{placeholder}</color>",
    }
    txt_comp: dict = {"key": f"{key}_txt", "type": T_TEXT, "fields": txt_fields, "initialFields": {"Content": initial_text}}
    return make_node(
        key,
        name,
        components=[
            make_rect(f"{key}_rect"),
            {"key": f"{key}_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": flex_w, "MinWidth": min_w, "MinHeight": min_h, "PreferredHeight": min_h}},
            {
                "key": f"{key}_btn",
                "type": T_BUTTON,
                "fields": {
                    "ClearFocusOnPress": False,
                    "BaseColor": list(P_INPUT_BG),
                    "ColorDrivers": [make_color_driver(f"{key}_img", hi_delta=[0.07, 0.08, 0.11, 0.0], pr_delta=[0.13, 0.15, 0.19, 0.0])],
                },
            },
            make_panel_image(f"{key}_img", None, sprite_key="sprite_panel_sm", interaction_target=True),
            {"key": f"{key}_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
            {
                "key": f"{key}_editor",
                "type": T_TEXT_EDITOR,
                "fields": {"Text": f"$component:{key}_txt", "Undo": False, "FinishHandling": "LeaveAsIs"},
            },
            {"key": f"{key}_field", "type": T_TEXT_FIELD, "fields": {"Editor": f"$component:{key}_editor"}},
        ],
        children=[
            make_node(
                f"{key}_txt_slot",
                "Text",
                components=[make_rect(f"{key}_txt_rect", offset_min=(6.0, 2.0), offset_max=(-6.0, -2.0)), txt_comp],
            )
        ],
    )


def make_scroll_box(key: str, name: str, content_key: str, spacing: float = 5.0, padding: float = 6.0):
    return make_node(
        key,
        name,
        components=[
            make_rect(f"{key}_vp_rect"),
            {"key": f"{key}_vp_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleHeight": 1.0, "FlexibleWidth": 1.0}},
            make_panel_image(f"{key}_vp_img", P_SCROLL_BG, sprite_key="sprite_panel_sm", interaction_target=True),
            {"key": f"{key}_vp_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
        ],
        children=[
            make_node(
                content_key,
                "Content",
                components=[
                    make_rect(f"{content_key}_rect", anchor_min=(0.0, 1.0), anchor_max=(1.0, 1.0), pivot=(0.5, 1.0)),
                    {"key": f"{content_key}_scroll", "type": T_SCROLL, "fields": {"ViewportOverride": f"$component:{key}_vp_rect"}},
                    {
                        "key": f"{content_key}_vlay",
                        "type": T_VLAYOUT,
                        "fields": {
                            "PaddingTop": padding,
                            "PaddingBottom": padding + 6.0,
                            "PaddingLeft": padding,
                            "PaddingRight": padding,
                            "Spacing": spacing,
                            "VerticalAlign": "Top",
                            "ForceExpandWidth": True,
                            "ForceExpandHeight": False,
                        },
                    },
                    {"key": f"{content_key}_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "PreferredSize"}},
                ],
            )
        ],
    )


def make_stat_gm_gate_nodes(prefix: str, id_member: str, has_member: str, sg_id_member: str, sg_has_member: str, badge_slot_key: str, row_slot_key: str | None = None, extra_all_conds=None):
    nodes = [
        make_byid_val_slot(f"{prefix}_self_gm", "SelfGM", f"{prefix}_self_gm", T_VF_BOOL, T_DVV_BOOL, True, id_member, has_member, "IsGMOnly"),
        make_byid_val_slot(f"{prefix}_sg_gm", "SgGM", f"{prefix}_sg_gm", T_VF_BOOL, T_DVV_BOOL, True, sg_id_member, sg_has_member, "IsGMOnly"),
        make_node(
            f"{prefix}_is_gm",
            "IsGM",
            components=[
                {"key": f"{prefix}_is_gm_vf", "type": T_VF_BOOL, "initialFields": {"Value": True}},
                {
                    "key": f"{prefix}_is_gm_cond",
                    "type": T_MULTI_BOOL,
                    "fields": {
                        "Mode": "Any",
                        "Target": f"$member:{prefix}_is_gm_vf.Value",
                        "Conditions": [
                            {"Field": f"$member:{prefix}_self_gm_vf.Value"},
                            {"Field": f"$member:{prefix}_sg_gm_vf.Value"},
                        ],
                    },
                },
            ],
        ),
        make_node(
            f"{prefix}_gm_ok",
            "GmOk",
            components=[
                {"key": f"{prefix}_gm_ok_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                {
                    "key": f"{prefix}_gm_ok_cond",
                    "type": T_MULTI_BOOL,
                    "fields": {
                        "Mode": "Any",
                        "Target": f"$member:{prefix}_gm_ok_vf.Value",
                        "Conditions": [
                            {"Field": f"$member:{prefix}_is_gm_vf.Value", "Invert": True},
                            {"Field": "$member:w_is_gm_vf.Value"},
                        ],
                    },
                },
            ],
        ),
    ]
    conds = [
        {"Field": has_member},
        {"Field": f"$member:{prefix}_gm_ok_vf.Value"},
    ]
    if extra_all_conds:
        conds.extend(extra_all_conds)
    can_view_comps = [
        {"key": f"{prefix}_can_view_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
        {
            "key": f"{prefix}_can_view_cond",
            "type": T_MULTI_BOOL,
            "fields": {"Mode": "All", "Target": f"$member:{prefix}_can_view_vf.Value", "Conditions": conds},
        },
        {
            "key": f"{prefix}_gm_badge_cp",
            "type": T_VAL_COPY_BOOL,
            "fields": {"Source": f"$member:{prefix}_is_gm_vf.Value", "Target": f"$slot-member:{badge_slot_key}.IsActive", "WriteBack": False},
        },
    ]
    if row_slot_key is not None:
        can_view_comps.append(
            {
                "key": f"{prefix}_row_vis_cp",
                "type": T_VAL_COPY_BOOL,
                "fields": {"Source": f"$member:{prefix}_can_view_vf.Value", "Target": f"$slot-member:{row_slot_key}.IsActive", "WriteBack": False},
            }
        )
    nodes.append(make_node(f"{prefix}_can_view", "CanView", components=can_view_comps))
    return nodes


# =============================================================================
# Template Builders (Duplicated by Host into Entries / StatConfigs / HUD / Panel)
# =============================================================================

def build_tpl_hud_entry() -> dict:
    return make_node(
        "tpl_hud_entry",
        "TplHudEntry",
        active=False,
        components=[
            {"key": "te_space", "type": T_DV_SPACE, "fields": {"SpaceName": "HudEntry", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            {"key": "te_chr_id", "type": T_DV_STR, "fields": {"VariableName": "HudEntry/ChrId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "te_chr_slot", "type": T_DR_SLOT, "fields": {"VariableName": "HudEntry/ChrSlot", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "te_stats", "type": T_DV_STR, "fields": {"VariableName": "HudEntry/SelectedStats", "Value": "|", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        ],
    )


def build_tpl_hud_stat_cfg() -> dict:
    # Per-stat display customization record stored under SharedState/StatConfigs
    return make_node(
        "tpl_hud_stat_cfg",
        "TplHudStatCfg",
        active=False,
        components=[
            {"key": "tsc_space", "type": T_DV_SPACE, "fields": {"SpaceName": "StatCfg", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            {"key": "tsc_stat_id", "type": T_DV_STR, "fields": {"VariableName": "StatCfg/StatId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "tsc_style", "type": T_DV_INT, "fields": {"VariableName": "StatCfg/Style", "Value": 0, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "tsc_color", "type": T_DV_INT, "fields": {"VariableName": "StatCfg/Color", "Value": 0, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "tsc_size", "type": T_DV_INT, "fields": {"VariableName": "StatCfg/Size", "Value": 1, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "tsc_label", "type": T_DV_BOOL, "fields": {"VariableName": "StatCfg/ShowLabel", "Value": True, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "tsc_true_txt", "type": T_DV_STR, "fields": {"VariableName": "StatCfg/TrueText", "Value": "ON", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "tsc_false_txt", "type": T_DV_STR, "fields": {"VariableName": "StatCfg/FalseText", "Value": "OFF", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "tsc_hide_empty", "type": T_DV_BOOL, "fields": {"VariableName": "StatCfg/HideEmpty", "Value": False, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "tsc_use_sc", "type": T_DV_BOOL, "fields": {"VariableName": "StatCfg/UseStateColor", "Value": False, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        ],
    )


def build_tpl_hud_card() -> dict:
    dv_node = make_node(
        "tc_dv",
        "DV",
        children=[
            make_node(
                "tc_ids",
                "Ids",
                components=[
                    {"key": "tc_chr_id_dv", "type": T_DV_STR, "fields": {"VariableName": "Card/ChrId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tc_grp_id_dv", "type": T_DV_STR, "fields": {"VariableName": "Card/GrpId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tc_chr_slot_dv", "type": T_DR_SLOT, "fields": {"VariableName": "Card/ChrSlot", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tc_stats_box_dv", "type": T_DR_SLOT, "fields": {"VariableName": "Card/StatsBox", "Reference": "$slot:tc_stats_box", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tc_chr_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "tc_chr_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:tc_chr_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:tc_chr_has_vf.Value"}},
                    {"key": "tc_grp_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "tc_grp_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:tc_grp_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:tc_grp_has_vf.Value"}},
                ],
            ),
            make_byid_val_slot("tc_b_name", "ChrName", "tc_chr_name", T_VF_STR, T_DVV_STR, "", "$member:tc_chr_id_dv.Value", "$member:tc_chr_has_vf.Value", "Name"),
            make_byid_val_slot("tc_b_hide", "ChrHideName", "tc_chr_hide", T_VF_BOOL, T_DVV_BOOL, False, "$member:tc_chr_id_dv.Value", "$member:tc_chr_has_vf.Value", "HideName"),
            make_byid_val_slot("tc_b_col", "ChrColor", "tc_chr_col", T_VF_COL, T_DVV_COL, C_ACCENT, "$member:tc_chr_id_dv.Value", "$member:tc_chr_has_vf.Value", "Color"),
            make_byid_val_slot("tc_b_turn", "ChrTurnState", "tc_chr_turn", T_VF_INT, T_DVV_INT, 0, "$member:tc_chr_id_dv.Value", "$member:tc_chr_has_vf.Value", "TurnState"),
            make_byid_val_slot("tc_b_hsc", "ChrHasStateColor", "tc_chr_has_sc", T_VF_BOOL, T_DVV_BOOL, False, "$member:tc_chr_id_dv.Value", "$member:tc_chr_has_vf.Value", "EffHasStateColor"),
            make_byid_val_slot("tc_b_sc", "ChrStateColor", "tc_chr_sc", T_VF_COL, T_DVV_COL, C_ACCENT, "$member:tc_chr_id_dv.Value", "$member:tc_chr_has_vf.Value", "EffStateColor"),
            make_byid_val_slot("tc_b_var", "ChrVariant", "tc_chr_var", T_VF_STR, T_DVV_STR, "", "$member:tc_chr_id_dv.Value", "$member:tc_chr_has_vf.Value", "EffVariantName"),
            make_byid_val_slot("tc_b_vis", "ChrVis", "tc_chr_vis", T_VF_INT, T_DVV_INT, 0, "$member:tc_chr_id_dv.Value", "$member:tc_chr_has_vf.Value", "Visibility"),
            make_byid_val_slot("tc_b_eicon", "ChrEffIcon", "tc_chr_eicon", T_VF_STR, T_DVV_STR, "", "$member:tc_chr_id_dv.Value", "$member:tc_chr_has_vf.Value", "EffIconId"),
            make_node(
                "tc_b_icon_tex",
                "ChrIconTex",
                components=[
                    {"key": "tc_eicon_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "tc_eicon_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:tc_chr_eicon_vf.Value", "Reference": "", "Invert": True, "Target": "$member:tc_eicon_has_vf.Value"}},
                    {"key": "tc_icon_drv", "type": T_DRV_TEX, "fields": {"Target": "$member:tc_icon_raw.Texture"}},
                    {"key": "tc_icon_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tc_chr_eicon_vf.Value"], "Text": "$member:tc_icon_drv.VariableName"}},
                    {"key": "tc_icon_gate", "type": T_BOOL_DRV_STR, "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Image", "TargetField": "$member:tc_icon_fmt.Format"}},
                    {"key": "tc_icon_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tc_eicon_has_vf.Value", "Target": "$member:tc_icon_gate.State", "WriteBack": False}},
                    {"key": "tc_icon_vis_eq", "type": T_REF_EQ_TEX, "fields": {"TargetReference": "$member:tc_icon_raw.Texture", "Invert": True, "Target": "$slot-member:tc_icon_img_slot.IsActive"}},
                ],
            ),
            make_byid_val_slot("tc_b_gname", "GrpName", "tc_grp_name", T_VF_STR, T_DVV_STR, "", "$member:tc_grp_id_dv.Value", "$member:tc_grp_has_vf.Value", "Name"),
            make_byid_val_slot("tc_b_gcol", "GrpColor", "tc_grp_col", T_VF_COL, T_DVV_COL, C_TEXT_SUB, "$member:tc_grp_id_dv.Value", "$member:tc_grp_has_vf.Value", "Color"),
            # Assigned Resonite player user info (UserName + UserIconUrl)
            make_byid_val_slot("tc_b_uname", "UserName", "tc_uname", T_VF_STR, T_DVV_STR, "", "$member:tc_chr_id_dv.Value", "$member:tc_chr_has_vf.Value", "UserName"),
            make_node(
                "tc_b_uicon",
                "UserIconTex",
                components=[
                    {"key": "tc_uicon_tex", "type": T_STATIC_TEX, "fields": {"PreferredProfile": "sRGB", "MipMaps": False}},
                    {"key": "tc_uicon_drv", "type": T_DVV_URI, "fields": {"Target": "$member:tc_uicon_tex.URL"}},
                    {"key": "tc_uicon_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tc_chr_id_dv.Value"], "Text": "$member:tc_uicon_drv.VariableName"}},
                    {"key": "tc_uicon_gate", "type": T_BOOL_DRV_STR, "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.UserIconUrl", "TargetField": "$member:tc_uicon_fmt.Format"}},
                    {"key": "tc_uicon_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tc_chr_has_vf.Value", "Target": "$member:tc_uicon_gate.State", "WriteBack": False}},
                    {"key": "tc_uicon_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "tc_uicon_has_eq", "type": T_EQ_URI, "fields": {"TargetValue": "$member:tc_uicon_tex.URL", "Invert": True, "Target": "$member:tc_uicon_has_vf.Value"}},
                ],
            ),
        ],
    )

    drv_node = make_node(
        "tc_drivers",
        "Drivers",
        children=[
            make_driver_slot("tc_sl_drv_act", "DrvActive", "tc_drv_active", T_VMD_BOOL, True, ["$member:tc_bg_img.Enabled", "$slot-member:tc_accent.IsActive", "$slot-member:tc_body.IsActive"]),
            make_driver_slot("tc_sl_drv_hid", "DrvHidden", "tc_drv_hidden", T_VMD_BOOL, False, ["$member:tc_ign.Enabled"]),
            make_driver_slot("tc_sl_drv_fc", "DrvFrameCol", "tc_drv_frame_col", T_VMD_COL, [0.38, 0.82, 0.98, 0.55], ["$member:tc_accent_img.Tint"]),
            make_driver_slot("tc_sl_drv_bg", "DrvCardBg", "tc_drv_card_bg", T_VMD_COL, C_CARD_BG, ["$member:tc_bg_img.Tint"]),
            make_driver_slot("tc_sl_drv_nm", "DrvDispName", "tc_drv_disp_name", T_VMD_STR, "未選択", ["$member:tc_name_txt.Content"]),
            make_driver_slot("tc_sl_drv_sub", "DrvDispSub", "tc_drv_disp_sub", T_VMD_STR, "TRPG", ["$member:tc_sub_txt.Content"]),
            make_driver_slot("tc_sl_drv_subact", "DrvSubAct", "tc_drv_sub_act", T_VMD_BOOL, True, ["$slot-member:tc_sub_slot.IsActive"]),
            make_driver_slot("tc_sl_drv_subc", "DrvDispSubCol", "tc_drv_disp_sub_col", T_VMD_COL, C_TEXT_SUB, ["$member:tc_sub_txt.Color"]),
            make_driver_slot("tc_sl_drv_init", "DrvIconInit", "tc_drv_icon_init", T_VMD_STR, "★", ["$member:tc_icon_ph_txt.Content"]),
            make_driver_slot("tc_sl_drv_tact", "DrvTurnAct", "tc_drv_turn_act", T_VMD_BOOL, False, ["$slot-member:tc_turn_slot.IsActive"]),
            make_driver_slot("tc_sl_drv_ttxt", "DrvTurnTxt", "tc_drv_turn_txt", T_VMD_STR, "−", ["$member:tc_turn_txt.Content"]),
            make_driver_slot("tc_sl_drv_tbg", "DrvTurnBg", "tc_drv_turn_bg", T_VMD_COL, [0.16, 0.20, 0.28, 0.42], ["$member:tc_turn_btn.BaseColor"]),
            make_driver_slot("tc_sl_drv_tfg", "DrvTurnFg", "tc_drv_turn_fg", T_VMD_COL, C_TEXT_MAIN, ["$member:tc_turn_txt.Color"]),
            make_driver_slot("tc_sl_drv_urow", "DrvUserRowAct", "tc_drv_urow_act", T_VMD_BOOL, False, ["$slot-member:tc_user_row.IsActive"]),
            make_driver_slot("tc_sl_drv_uifrm", "DrvUserIconFrameAct", "tc_drv_uicon_frm_act", T_VMD_BOOL, True, ["$member:tc_uicon_border.Enabled", "$member:tc_uicon_bg.Enabled"]),
            make_driver_slot("tc_sl_drv_uiact", "DrvUserIconRawAct", "tc_drv_uicon_raw_act", T_VMD_BOOL, False, ["$slot-member:tc_uicon_raw_slot.IsActive"]),
            make_driver_slot("tc_sl_drv_untxt", "DrvUserNameTxt", "tc_drv_uname_txt", T_VMD_STR, "", ["$member:tc_uname_txt.Content"]),
        ],
    )

    header_row = make_node(
        "tc_hdr_row",
        "HeaderRow",
        components=[
            make_rect("tc_hdr_rect"),
            {"key": "tc_hdr_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 38.0, "PreferredHeight": 38.0}},
            {"key": "tc_hdr_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 8.0, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        children=[
            make_node(
                "tc_icon_frame",
                "IconFrame",
                components=[
                    make_rect("tc_icon_rect"),
                    {"key": "tc_icon_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 36.0, "PreferredWidth": 36.0}},
                    make_hud_image("tc_icon_bg", C_PANEL_INNER, sprite_key="sprite_sm", interaction_target=False),
                ],
                children=[
                    make_node(
                        "tc_icon_ph",
                        "Placeholder",
                        components=[make_rect("tc_icon_ph_rect"), make_hud_text("tc_icon_ph_txt", None, size=16.0, color=C_TEXT_SUB, h_align="Center")],
                    ),
                    make_node(
                        "tc_icon_img_slot",
                        "IconRaw",
                        managed_fields=["position", "rotation", "scale"],
                        components=[
                            make_rect("tc_icon_raw_rect", offset_min=(2.0, 2.0), offset_max=(-2.0, -2.0)),
                            {"key": "tc_icon_raw", "type": T_RAW_IMAGE, "fields": {"Material": "$component:mat_hud_ui", "Tint": [1.0, 1.0, 1.0, 0.85], "PreserveAspect": True, "InteractionTarget": False}},
                        ],
                    ),
                ],
            ),
            make_node(
                "tc_meta",
                "MetaCol",
                components=[
                    make_rect("tc_meta_rect"),
                    {"key": "tc_meta_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}},
                    {"key": "tc_meta_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 1.0, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                ],
                children=[
                    make_node("tc_name_slot", "Name", components=[make_rect("tc_name_rect"), {"key": "tc_name_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 21.0, "PreferredHeight": 21.0}}, make_hud_text("tc_name_txt", None, size=16.5, color=C_TEXT_MAIN, h_align="Left")]),
                    make_node(
                        "tc_sub_row",
                        "SubRow",
                        components=[
                            make_rect("tc_sub_row_rect"),
                            {"key": "tc_sub_row_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 16.0, "PreferredHeight": 16.0}},
                            {"key": "tc_sub_row_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 6.0, "HorizontalAlign": "Left", "ForceExpandWidth": False, "ForceExpandHeight": True}},
                        ],
                        children=[
                            make_node(
                                "tc_sub_slot",
                                "Sub",
                                managed_fields=["position", "rotation", "scale"],
                                components=[
                                    make_rect("tc_sub_rect"),
                                    {"key": "tc_sub_fit", "type": T_FITTER, "fields": {"HorizontalFit": "PreferredSize", "VerticalFit": "Disabled"}},
                                    make_hud_text("tc_sub_txt", None, size=11.0, h_align="Left", omit_color=True),
                                ],
                            ),
                            make_node(
                                "tc_user_row",
                                "UserRow",
                                managed_fields=["position", "rotation", "scale"],
                                components=[
                                    make_rect("tc_user_row_rect"),
                                    {"key": "tc_user_row_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}},
                                    {"key": "tc_user_row_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4.0, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                                ],
                                children=[
                                    # 15x15 square frame (smaller than 36x36 char icon); stays visible as empty square border if no icon
                                    make_node(
                                        "tc_uicon_slot",
                                        "UserIconFrame",
                                        components=[
                                            make_rect("tc_uicon_rect"),
                                            {"key": "tc_uicon_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 15.0, "PreferredWidth": 15.0}},
                                        ],
                                        children=[
                                            make_node(
                                                "tc_uicon_box",
                                                "Border",
                                                components=[
                                                    make_rect("tc_uicon_box_rect", anchor_min=(0.0, 0.5), anchor_max=(1.0, 0.5), offset_min=(0.0, -7.5), offset_max=(0.0, 7.5)),
                                                    make_hud_image("tc_uicon_border", [0.66, 0.74, 0.88, 0.58], sprite_key=None, interaction_target=False),
                                                ],
                                                children=[
                                                    make_node(
                                                        "tc_uicon_inner",
                                                        "Inner",
                                                        components=[
                                                            make_rect("tc_uicon_inner_rect", offset_min=(1.0, 1.0), offset_max=(-1.0, -1.0)),
                                                            make_hud_image("tc_uicon_bg", [0.05, 0.07, 0.12, 0.55], sprite_key=None, interaction_target=False),
                                                        ],
                                                    ),
                                                    make_node(
                                                        "tc_uicon_raw_slot",
                                                        "Raw",
                                                        managed_fields=["position", "rotation", "scale"],
                                                        components=[
                                                            make_rect("tc_uicon_raw_rect"),
                                                            {"key": "tc_uicon_raw", "type": T_RAW_IMAGE, "fields": {"Material": "$component:mat_hud_ui", "Texture": "$component:tc_uicon_tex", "Tint": [1.0, 1.0, 1.0, 0.94], "PreserveAspect": True, "InteractionTarget": False}},
                                                        ],
                                                    ),
                                                ],
                                            )
                                        ],
                                    ),
                                    make_node(
                                        "tc_uname_slot",
                                        "UserName",
                                        components=[
                                            make_rect("tc_uname_rect"),
                                            {"key": "tc_uname_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}},
                                            make_hud_text("tc_uname_txt", None, size=10.5, color=C_TEXT_SUB, h_align="Left", auto_size_x=True, auto_size_min=7.5, auto_size_max=10.5),
                                        ],
                                    ),
                                ],
                            ),
                        ],
                    ),
                ],
            ),
            make_node(
                "tc_turn_slot",
                "TurnBadge",
                managed_fields=["position", "rotation", "scale"],
                components=[
                    make_rect("tc_turn_rect"),
                    {"key": "tc_turn_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 30.0, "PreferredWidth": 30.0}},
                    make_hud_image("tc_turn_img", None, sprite_key="sprite_sm", interaction_target=True),
                    {"key": "tc_turn_btn", "type": T_BUTTON, "fields": {"ColorDrivers": [make_color_driver("tc_turn_img", hi_delta=[0.12, 0.16, 0.22, 0.50], pr_delta=[0.18, 0.24, 0.30, 0.65])]}},
                    {"key": "tc_turn_set", "type": T_BTN_REF_SLOT, "fields": {"TargetReference": "$member:sh_act_slot_rf.Reference"}},
                    {"key": "tc_turn_set_cp", "type": T_REF_COPY_SLOT, "fields": {"Source": "$member:tc_chr_slot_dv.Reference", "Target": "$member:tc_turn_set.SetReference", "WriteBack": False}},
                    {"key": "tc_turn_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:root", "PressedTag": "Hud/Act.CycleTurn", "ExcludeDisabled": False}},
                ],
                children=[
                    make_node("tc_turn_lbl", "Label", components=[make_rect("tc_turn_lbl_rect"), make_hud_text("tc_turn_txt", None, size=14.0, h_align="Center", omit_color=True)])
                ],
            ),
        ],
    )

    stats_box = make_node(
        "tc_stats_box",
        "StatsBox",
        components=[
            make_rect("tc_stats_rect"),
            {"key": "tc_stats_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}},
            {"key": "tc_stats_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 4.0, "ForceExpandWidth": True, "ForceExpandHeight": False}},
            {"key": "tc_stats_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "MinSize"}},
        ],
    )

    return make_node(
        "tpl_hud_card",
        "TplHudCard",
        active=False,
        managed_fields=["position", "rotation", "scale"],
        components=[
            {"key": "tc_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Card", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            make_rect("tc_card_rect"),
            {"key": "tc_card_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}},
            {"key": "tc_ign", "type": T_IGNORE_LAYOUT, "initialFields": {"Enabled": False}},
            make_hud_image("tc_bg_img", None, sprite_key="sprite_card", interaction_target=True),
            {"key": "tc_card_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 0.0, "ForceExpandWidth": False, "ForceExpandHeight": True}},
            {"key": "tc_card_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "MinSize"}},
        ],
        children=[
            make_node("tc_accent", "AccentBar", managed_fields=["position", "rotation", "scale"], components=[make_rect("tc_accent_rect"), {"key": "tc_accent_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 4.0, "PreferredWidth": 4.0}}, make_hud_image("tc_accent_img", None, sprite_key="sprite_sm", interaction_target=False)]),
            make_node(
                "tc_body",
                "Body",
                managed_fields=["position", "rotation", "scale"],
                components=[
                    make_rect("tc_body_rect"),
                    {"key": "tc_body_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}},
                    {"key": "tc_body_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 6.0, "PaddingBottom": 6.0, "PaddingLeft": 8.0, "PaddingRight": 9.0, "Spacing": 5.0, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                    {"key": "tc_body_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "MinSize"}},
                ],
                children=[header_row, stats_box],
            ),
            dv_node,
            drv_node,
            make_node("tpl_hud_card_flux", "Flux"),
        ],
    )


def build_tpl_hud_stat_bar() -> dict:
    dv_node = make_node(
        "tb_dv",
        "DV",
        children=[
            make_node(
                "tb_ids",
                "Ids",
                components=[
                    {"key": "tb_id_dv", "type": T_DV_STR, "fields": {"VariableName": "Stat/Id", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tb_sg_id_dv", "type": T_DV_STR, "fields": {"VariableName": "Stat/SgId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tb_chr_id_dv", "type": T_DV_STR, "fields": {"VariableName": "Stat/ChrId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tb_slot_dv", "type": T_DR_SLOT, "fields": {"VariableName": "Stat/Slot", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tb_isflt_dv", "type": T_DV_BOOL, "fields": {"VariableName": "Stat/IsFloat", "Value": False, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tb_colidx_dv", "type": T_DV_INT, "fields": {"VariableName": "Stat/ColorIdx", "Value": 0, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tb_colpre_dv", "type": T_DV_INT, "fields": {"VariableName": "Stat/ColorPreset", "Value": 0, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tb_size_dv", "type": T_DV_INT, "fields": {"VariableName": "Stat/Size", "Value": 1, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tb_showlbl_dv", "type": T_DV_BOOL, "fields": {"VariableName": "Stat/ShowLabel", "Value": True, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tb_he_dv", "type": T_DV_BOOL, "fields": {"VariableName": "Stat/HideEmpty", "Value": False, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tb_usc_dv", "type": T_DV_BOOL, "fields": {"VariableName": "Stat/UseStateColor", "Value": False, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tb_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "tb_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:tb_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:tb_has_vf.Value"}},
                    {"key": "tb_sg_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "tb_sg_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:tb_sg_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:tb_sg_has_vf.Value"}},
                    {"key": "tb_chr_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "tb_chr_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:tb_chr_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:tb_chr_has_vf.Value"}},
                ],
            ),
            *make_stat_gm_gate_nodes("tb", "$member:tb_id_dv.Value", "$member:tb_has_vf.Value", "$member:tb_sg_id_dv.Value", "$member:tb_sg_has_vf.Value", "tb_bgm", row_slot_key=None),
            make_byid_val_slot("tb_b_hsc", "ChrHasSC", "tb_chr_hsc", T_VF_BOOL, T_DVV_BOOL, False, "$member:tb_chr_id_dv.Value", "$member:tb_chr_has_vf.Value", "EffHasStateColor"),
            make_byid_val_slot("tb_b_sc", "ChrSC", "tb_chr_sc", T_VF_COL, T_DVV_COL, C_ACCENT, "$member:tb_chr_id_dv.Value", "$member:tb_chr_has_vf.Value", "EffStateColor"),
            make_byid_val_slot("tb_b_name", "Name", "tb_name", T_VF_STR, T_DVV_STR, "", "$member:tb_id_dv.Value", "$member:tb_has_vf.Value", "Name"),
            make_byid_val_slot("tb_b_vtxt", "ValText", "tb_vtxt", T_VF_STR, T_DVV_STR, "", "$member:tb_id_dv.Value", "$member:tb_has_vf.Value", "ValueText"),
            make_byid_val_slot("tb_b_ival", "IntVal", "tb_ival", T_VF_INT, T_DVV_INT, 0, "$member:tb_id_dv.Value", "$member:tb_has_vf.Value", "Value"),
            make_byid_val_slot("tb_b_imax", "IntMax", "tb_imax", T_VF_INT, T_DVV_INT, 0, "$member:tb_id_dv.Value", "$member:tb_has_vf.Value", "Max"),
            make_byid_val_slot("tb_b_fval", "FltVal", "tb_fval", T_VF_FLOAT, T_DVV_FLOAT, 0.0, "$member:tb_id_dv.Value", "$member:tb_has_vf.Value", "Value"),
            make_byid_val_slot("tb_b_fmax", "FltMax", "tb_fmax", T_VF_FLOAT, T_DVV_FLOAT, 0.0, "$member:tb_id_dv.Value", "$member:tb_has_vf.Value", "Max"),
            make_byid_val_slot("tb_b_smax", "ShowMax", "tb_smax", T_VF_BOOL, T_DVV_BOOL, False, "$member:tb_id_dv.Value", "$member:tb_has_vf.Value", "ShowMax"),
            make_node(
                "tb_txt_copies",
                "TextCopies",
                components=[
                    {"key": "tb_cp_lbl", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:tb_name_vf.Value", "Target": "$member:tb_lbl_txt.Content", "WriteBack": False}},
                    {"key": "tb_cp_val", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:tb_vtxt_vf.Value", "Target": "$member:tb_val_txt.Content", "WriteBack": False}},
                ],
            ),
        ],
    )

    drv_node = make_node(
        "tb_drivers",
        "Drivers",
        children=[
            make_driver_slot("tb_sl_act", "DrvActive", "tb_drv_row_act", T_VMD_BOOL, True, ["$slot-member:tb_visual.IsActive"]),
            make_driver_slot("tb_sl_hid", "DrvHidden", "tb_drv_row_hid", T_VMD_BOOL, False, ["$member:tb_ign.Enabled"]),
            make_driver_slot("tb_sl_ops", "DrvOps", "tb_drv_ops_act", T_VMD_BOOL, False, ["$slot-member:tb_ops.IsActive"]),
            make_driver_slot("tb_sl_max", "DrvFillMax", "tb_drv_fill_max", T_VMD_F2, [1.0, 1.0], ["$member:tb_fill_rect.AnchorMax"]),
            make_driver_slot("tb_sl_col", "DrvFillCol", "tb_drv_fill_col", T_VMD_COL, C_HP_FILL, ["$member:tb_fill_img.Tint"]),
            make_driver_slot("tb_sl_rowh", "DrvRowH", "tb_drv_row_h", T_VMD_FLOAT, 24.0, ["$member:tb_row_le.MinHeight", "$member:tb_row_le.PreferredHeight"]),
            make_driver_slot("tb_sl_lblsz", "DrvLblSz", "tb_drv_lbl_sz", T_VMD_FLOAT, 13.0, ["$member:tb_lbl_txt.Size"]),
            make_driver_slot("tb_sl_valsz", "DrvValSz", "tb_drv_val_sz", T_VMD_FLOAT, 13.5, ["$member:tb_val_txt.Size"]),
            make_driver_slot("tb_sl_lblact", "DrvLblAct", "tb_drv_lbl_act", T_VMD_BOOL, True, ["$slot-member:tb_lbl_slot.IsActive"]),
        ],
    )

    return make_node(
        "tpl_hud_stat_bar",
        "TplHudStatBar",
        active=False,
        managed_fields=["position", "rotation", "scale"],
        components=[
            {"key": "tb_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Stat", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            make_rect("tb_row_rect"),
            {"key": "tb_row_le", "type": T_LAYOUT_ELEM, "fields": {}},
            {"key": "tb_ign", "type": T_IGNORE_LAYOUT, "initialFields": {"Enabled": False}},
        ],
        children=[
            make_node(
                "tb_visual",
                "Visual",
                managed_fields=["position", "rotation", "scale"],
                components=[
                    make_rect("tb_vis_rect"),
                    make_hud_image("tb_track_img", C_TRACK, sprite_key="sprite_sm", interaction_target=True),
                ],
                children=[
                    make_node("tb_fill", "Fill", components=[make_rect("tb_fill_rect", anchor_min=(0.0, 0.0), offset_min=(1.5, 1.5), offset_max=(-1.5, -1.5), omit_fields=("AnchorMax",)), make_hud_image("tb_fill_img", None, sprite_key="sprite_sm", interaction_target=False)]),
                    make_node(
                        "tb_text_ov",
                        "TextOverlay",
                        components=[make_rect("tb_text_ov_rect", offset_min=(7.0, 1.0), offset_max=(-7.0, -1.0)), {"key": "tb_text_ov_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4.0, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                        children=[
                            make_node(
                                "tb_bgm",
                                "BadgeGM",
                                managed_fields=["position", "rotation", "scale"],
                                components=[make_rect("tb_bgm_rect"), {"key": "tb_bgm_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 22.0, "PreferredWidth": 22.0}}, make_hud_image("tb_bgm_img", C_GM_BG, sprite_key="sprite_sm", interaction_target=False)],
                                children=[make_node("tb_bgm_lbl", "Label", components=[make_rect("tb_bgm_lbl_rect"), make_hud_text("tb_bgm_txt", "GM", size=9.5, color=C_GM_FG, h_align="Center")])],
                            ),
                            make_node(
                                "tb_lbl_slot",
                                "StatLabel",
                                managed_fields=["position", "rotation", "scale"],
                                components=[make_rect("tb_lbl_rect"), {"key": "tb_lbl_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 34.0, "FlexibleWidth": 0.6}}, make_hud_text("tb_lbl_txt", None, size=None, color=C_TEXT_MAIN, h_align="Left")],
                            ),
                            make_node(
                                "tb_val_slot",
                                "StatValue",
                                components=[make_rect("tb_val_rect"), {"key": "tb_val_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 48.0, "FlexibleWidth": 1.0}}, make_hud_text("tb_val_txt", None, size=None, color=[1.0, 1.0, 1.0, 1.0], h_align="Right")],
                            ),
                        ],
                    ),
                    make_node(
                        "tb_ops",
                        "IntegratedOps",
                        managed_fields=["position", "rotation", "scale"],
                        components=[make_rect("tb_ops_rect")],
                        children=[
                            make_node(
                                "tb_dec",
                                "BtnDecHalf",
                                components=[
                                    make_rect("tb_dec_rect", anchor_min=(0.0, 0.0), anchor_max=(0.5, 1.0)),
                                    make_hud_image("tb_dec_img", None, sprite_key="sprite_sm", interaction_target=True),
                                    {
                                        "key": "tb_dec_btn",
                                        "type": T_BUTTON,
                                        "fields": {
                                            "ColorDrivers": [
                                                make_color_driver("tb_dec_img", explicit=([0.0, 0.0, 0.0, 0.0], [0.82, 0.24, 0.26, 0.30], [0.88, 0.26, 0.28, 0.50], [0.0, 0.0, 0.0, 0.0])),
                                                {
                                                    "ColorDrive": "$member:tb_dec_txt.Color",
                                                    "TintColorMode": "Explicit",
                                                    "NormalColor": [1.0, 0.68, 0.68, 0.0],
                                                    "HighlightColor": [1.0, 0.74, 0.74, 0.92],
                                                    "PressColor": [1.0, 0.86, 0.86, 1.0],
                                                    "DisabledColor": [1.0, 0.68, 0.68, 0.0],
                                                },
                                            ]
                                        },
                                    },
                                    {"key": "tb_dec_set", "type": T_BTN_REF_SLOT, "fields": {"TargetReference": "$member:sh_act_slot_rf.Reference"}},
                                    {"key": "tb_dec_set_cp", "type": T_REF_COPY_SLOT, "fields": {"Source": "$member:tb_slot_dv.Reference", "Target": "$member:tb_dec_set.SetReference", "WriteBack": False}},
                                    {"key": "tb_dec_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:root", "PressedTag": "Hud/Act.StatDec", "ExcludeDisabled": False}},
                                ],
                                children=[make_node("tb_dec_hint", "MinusHint", components=[make_rect("tb_dec_hint_rect", offset_min=(4.0, 0.0), offset_max=(-10.0, 0.0)), make_hud_text("tb_dec_txt", "−", size=13.0, h_align="Right", omit_color=True)])],
                            ),
                            make_node(
                                "tb_inc",
                                "BtnIncHalf",
                                components=[
                                    make_rect("tb_inc_rect", anchor_min=(0.5, 0.0), anchor_max=(1.0, 1.0)),
                                    make_hud_image("tb_inc_img", None, sprite_key="sprite_sm", interaction_target=True),
                                    {
                                        "key": "tb_inc_btn",
                                        "type": T_BUTTON,
                                        "fields": {
                                            "ColorDrivers": [
                                                make_color_driver("tb_inc_img", explicit=([0.0, 0.0, 0.0, 0.0], [0.24, 0.78, 0.42, 0.30], [0.26, 0.86, 0.46, 0.50], [0.0, 0.0, 0.0, 0.0])),
                                                {
                                                    "ColorDrive": "$member:tb_inc_txt.Color",
                                                    "TintColorMode": "Explicit",
                                                    "NormalColor": [0.62, 0.96, 0.72, 0.0],
                                                    "HighlightColor": [0.68, 0.98, 0.78, 0.92],
                                                    "PressColor": [0.82, 1.0, 0.88, 1.0],
                                                    "DisabledColor": [0.62, 0.96, 0.72, 0.0],
                                                },
                                            ]
                                        },
                                    },
                                    {"key": "tb_inc_set", "type": T_BTN_REF_SLOT, "fields": {"TargetReference": "$member:sh_act_slot_rf.Reference"}},
                                    {"key": "tb_inc_set_cp", "type": T_REF_COPY_SLOT, "fields": {"Source": "$member:tb_slot_dv.Reference", "Target": "$member:tb_inc_set.SetReference", "WriteBack": False}},
                                    {"key": "tb_inc_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:root", "PressedTag": "Hud/Act.StatInc", "ExcludeDisabled": False}},
                                ],
                                children=[make_node("tb_inc_hint", "PlusHint", components=[make_rect("tb_inc_hint_rect", offset_min=(10.0, 0.0), offset_max=(-4.0, 0.0)), make_hud_text("tb_inc_txt", "+", size=13.0, h_align="Left", omit_color=True)])],
                            ),
                        ],
                    ),
                ],
            ),
            dv_node,
            drv_node,
            make_node("tpl_hud_bar_flux", "Flux"),
        ],
    )


def build_tpl_hud_stat_text() -> dict:
    # Customizable text row (supports numeric, text, and bool with custom True/False wording)
    dv_node = make_node(
        "tt_dv",
        "DV",
        children=[
            make_node(
                "tt_ids",
                "Ids",
                components=[
                    {"key": "tt_id_dv", "type": T_DV_STR, "fields": {"VariableName": "Stat/Id", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tt_sg_id_dv", "type": T_DV_STR, "fields": {"VariableName": "Stat/SgId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tt_chr_id_dv", "type": T_DV_STR, "fields": {"VariableName": "Stat/ChrId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tt_type_dv", "type": T_DV_INT, "fields": {"VariableName": "Stat/Type", "Value": 1, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tt_colpre_dv", "type": T_DV_INT, "fields": {"VariableName": "Stat/ColorPreset", "Value": 0, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tt_size_dv", "type": T_DV_INT, "fields": {"VariableName": "Stat/Size", "Value": 1, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tt_showlbl_dv", "type": T_DV_BOOL, "fields": {"VariableName": "Stat/ShowLabel", "Value": True, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tt_true_dv", "type": T_DV_STR, "fields": {"VariableName": "Stat/TrueText", "Value": "ON", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tt_false_dv", "type": T_DV_STR, "fields": {"VariableName": "Stat/FalseText", "Value": "OFF", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tt_he_dv", "type": T_DV_BOOL, "fields": {"VariableName": "Stat/HideEmpty", "Value": False, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tt_usc_dv", "type": T_DV_BOOL, "fields": {"VariableName": "Stat/UseStateColor", "Value": False, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tt_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "tt_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:tt_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:tt_has_vf.Value"}},
                    {"key": "tt_sg_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "tt_sg_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:tt_sg_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:tt_sg_has_vf.Value"}},
                    {"key": "tt_chr_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "tt_chr_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:tt_chr_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:tt_chr_has_vf.Value"}},
                ],
            ),
            *make_stat_gm_gate_nodes("tt", "$member:tt_id_dv.Value", "$member:tt_has_vf.Value", "$member:tt_sg_id_dv.Value", "$member:tt_sg_has_vf.Value", "tt_bgm", row_slot_key=None),
            make_byid_val_slot("tt_b_hsc", "ChrHasSC", "tt_chr_hsc", T_VF_BOOL, T_DVV_BOOL, False, "$member:tt_chr_id_dv.Value", "$member:tt_chr_has_vf.Value", "EffHasStateColor"),
            make_byid_val_slot("tt_b_sc", "ChrSC", "tt_chr_sc", T_VF_COL, T_DVV_COL, C_ACCENT, "$member:tt_chr_id_dv.Value", "$member:tt_chr_has_vf.Value", "EffStateColor"),
            make_byid_val_slot("tt_b_name", "Name", "tt_name", T_VF_STR, T_DVV_STR, "", "$member:tt_id_dv.Value", "$member:tt_has_vf.Value", "Name"),
            make_byid_val_slot("tt_b_vtxt", "ValText", "tt_vtxt", T_VF_STR, T_DVV_STR, "", "$member:tt_id_dv.Value", "$member:tt_has_vf.Value", "ValueText"),
            make_byid_val_slot("tt_b_ival", "IntVal", "tt_ival", T_VF_INT, T_DVV_INT, 0, "$member:tt_id_dv.Value", "$member:tt_has_vf.Value", "Value"),
            make_byid_val_slot("tt_b_fval", "FltVal", "tt_fval", T_VF_FLOAT, T_DVV_FLOAT, 0.0, "$member:tt_id_dv.Value", "$member:tt_has_vf.Value", "Value"),
            make_byid_val_slot("tt_b_bval", "BoolVal", "tt_bval", T_VF_BOOL, T_DVV_BOOL, False, "$member:tt_id_dv.Value", "$member:tt_has_vf.Value", "Value"),
        ],
    )

    drv_node = make_node(
        "tt_drivers",
        "Drivers",
        children=[
            make_driver_slot("tt_sl_act", "DrvActive", "tt_drv_act", T_VMD_BOOL, True, ["$slot-member:tt_visual.IsActive"]),
            make_driver_slot("tt_sl_hid", "DrvHidden", "tt_drv_hid", T_VMD_BOOL, False, ["$member:tt_ign.Enabled"]),
            make_driver_slot("tt_sl_txt", "DrvText", "tt_drv_txt", T_VMD_STR, "", ["$member:tt_txt.Content"]),
            make_driver_slot("tt_sl_col", "DrvColor", "tt_drv_col", T_VMD_COL, C_TEXT_MAIN, ["$member:tt_txt.Color"]),
            make_driver_slot("tt_sl_rowh", "DrvRowH", "tt_drv_row_h", T_VMD_FLOAT, 20.0, ["$member:tt_row_le.MinHeight", "$member:tt_row_le.PreferredHeight"]),
            make_driver_slot("tt_sl_fsz", "DrvFontSz", "tt_drv_fsz", T_VMD_FLOAT, 12.5, ["$member:tt_txt.Size"]),
        ],
    )

    return make_node(
        "tpl_hud_stat_text",
        "TplHudStatText",
        active=False,
        managed_fields=["position", "rotation", "scale"],
        components=[
            {"key": "tt_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Stat", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            make_rect("tt_row_rect"),
            {"key": "tt_row_le", "type": T_LAYOUT_ELEM, "fields": {}},
            {"key": "tt_ign", "type": T_IGNORE_LAYOUT, "initialFields": {"Enabled": False}},
        ],
        children=[
            make_node(
                "tt_visual",
                "Visual",
                managed_fields=["position", "rotation", "scale"],
                components=[
                    make_rect("tt_vis_rect"),
                    {"key": "tt_row_hlay", "type": T_HLAYOUT, "fields": {"PaddingLeft": 3.0, "PaddingRight": 3.0, "Spacing": 4.0, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                ],
                children=[
                    make_node(
                        "tt_bgm",
                        "BadgeGM",
                        managed_fields=["position", "rotation", "scale"],
                        components=[make_rect("tt_bgm_rect"), {"key": "tt_bgm_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 22.0, "PreferredWidth": 22.0}}, make_hud_image("tt_bgm_img", C_GM_BG, sprite_key="sprite_sm", interaction_target=False)],
                        children=[make_node("tt_bgm_lbl", "Label", components=[make_rect("tt_bgm_lbl_rect"), make_hud_text("tt_bgm_txt", "GM", size=9.5, color=C_GM_FG, h_align="Center")])],
                    ),
                    make_node(
                        "tt_txt_slot",
                        "Text",
                        components=[make_rect("tt_txt_rect"), {"key": "tt_txt_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}}, make_hud_text("tt_txt", None, size=None, h_align="Left", omit_color=True)],
                    ),
                ],
            ),
            dv_node,
            drv_node,
            make_node("tpl_hud_text_flux", "Flux"),
        ],
    )


def build_tpl_hud_badge_row() -> dict:
    # Horizontal container grouping consecutive badge-style stats (up to 3 per row)
    return make_node(
        "tpl_hud_badge_row",
        "TplHudBadgeRow",
        active=False,
        components=[
            make_rect("tbr_rect"),
            {"key": "tbr_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}},
            {"key": "tbr_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4.0, "ForceExpandWidth": False, "ForceExpandHeight": False}},
            {"key": "tbr_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "MinSize"}},
        ],
    )


def build_tpl_hud_stat_badge() -> dict:
    # Compact horizontal chip/badge stat (supports numeric, text, and bool with custom True/False wording)
    dv_node = make_node(
        "tbg_dv",
        "DV",
        children=[
            make_node(
                "tbg_ids",
                "Ids",
                components=[
                    {"key": "tbg_id_dv", "type": T_DV_STR, "fields": {"VariableName": "Stat/Id", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tbg_sg_id_dv", "type": T_DV_STR, "fields": {"VariableName": "Stat/SgId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tbg_chr_id_dv", "type": T_DV_STR, "fields": {"VariableName": "Stat/ChrId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tbg_type_dv", "type": T_DV_INT, "fields": {"VariableName": "Stat/Type", "Value": 1, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tbg_colpre_dv", "type": T_DV_INT, "fields": {"VariableName": "Stat/ColorPreset", "Value": 0, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tbg_size_dv", "type": T_DV_INT, "fields": {"VariableName": "Stat/Size", "Value": 1, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tbg_showlbl_dv", "type": T_DV_BOOL, "fields": {"VariableName": "Stat/ShowLabel", "Value": True, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tbg_true_dv", "type": T_DV_STR, "fields": {"VariableName": "Stat/TrueText", "Value": "ON", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tbg_false_dv", "type": T_DV_STR, "fields": {"VariableName": "Stat/FalseText", "Value": "OFF", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tbg_he_dv", "type": T_DV_BOOL, "fields": {"VariableName": "Stat/HideEmpty", "Value": False, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tbg_usc_dv", "type": T_DV_BOOL, "fields": {"VariableName": "Stat/UseStateColor", "Value": False, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tbg_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "tbg_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:tbg_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:tbg_has_vf.Value"}},
                    {"key": "tbg_sg_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "tbg_sg_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:tbg_sg_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:tbg_sg_has_vf.Value"}},
                    {"key": "tbg_chr_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "tbg_chr_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:tbg_chr_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:tbg_chr_has_vf.Value"}},
                ],
            ),
            *make_stat_gm_gate_nodes("tbg", "$member:tbg_id_dv.Value", "$member:tbg_has_vf.Value", "$member:tbg_sg_id_dv.Value", "$member:tbg_sg_has_vf.Value", "tbg_bgm", row_slot_key=None),
            make_byid_val_slot("tbg_b_hsc", "ChrHasSC", "tbg_chr_hsc", T_VF_BOOL, T_DVV_BOOL, False, "$member:tbg_chr_id_dv.Value", "$member:tbg_chr_has_vf.Value", "EffHasStateColor"),
            make_byid_val_slot("tbg_b_sc", "ChrSC", "tbg_chr_sc", T_VF_COL, T_DVV_COL, C_ACCENT, "$member:tbg_chr_id_dv.Value", "$member:tbg_chr_has_vf.Value", "EffStateColor"),
            make_byid_val_slot("tbg_b_name", "Name", "tbg_name", T_VF_STR, T_DVV_STR, "", "$member:tbg_id_dv.Value", "$member:tbg_has_vf.Value", "Name"),
            make_byid_val_slot("tbg_b_vtxt", "ValText", "tbg_vtxt", T_VF_STR, T_DVV_STR, "", "$member:tbg_id_dv.Value", "$member:tbg_has_vf.Value", "ValueText"),
            make_byid_val_slot("tbg_b_ival", "IntVal", "tbg_ival", T_VF_INT, T_DVV_INT, 0, "$member:tbg_id_dv.Value", "$member:tbg_has_vf.Value", "Value"),
            make_byid_val_slot("tbg_b_fval", "FltVal", "tbg_fval", T_VF_FLOAT, T_DVV_FLOAT, 0.0, "$member:tbg_id_dv.Value", "$member:tbg_has_vf.Value", "Value"),
            make_byid_val_slot("tbg_b_bval", "BoolVal", "tbg_bval", T_VF_BOOL, T_DVV_BOOL, False, "$member:tbg_id_dv.Value", "$member:tbg_has_vf.Value", "Value"),
        ],
    )

    drv_node = make_node(
        "tbg_drivers",
        "Drivers",
        children=[
            make_driver_slot("tbg_sl_act", "DrvActive", "tbg_drv_act", T_VMD_BOOL, True, ["$slot-member:tbg_visual.IsActive"]),
            make_driver_slot("tbg_sl_hid", "DrvHidden", "tbg_drv_hid", T_VMD_BOOL, False, ["$member:tbg_ign.Enabled"]),
            make_driver_slot("tbg_sl_txt", "DrvText", "tbg_drv_txt", T_VMD_STR, "", ["$member:tbg_txt.Content"]),
            make_driver_slot("tbg_sl_bgc", "DrvBgCol", "tbg_drv_bg_col", T_VMD_COL, C_BADGE_BG, ["$member:tbg_bg_img.Tint"]),
            make_driver_slot("tbg_sl_rowh", "DrvRowH", "tbg_drv_row_h", T_VMD_FLOAT, 22.0, ["$member:tbg_le.MinHeight", "$member:tbg_le.PreferredHeight"]),
            make_driver_slot("tbg_sl_fsz", "DrvFontSz", "tbg_drv_fsz", T_VMD_FLOAT, 12.0, ["$member:tbg_txt.Size", "$member:tbg_txt.AutoSizeMax"]),
        ],
    )

    return make_node(
        "tpl_hud_stat_badge",
        "TplHudStatBadge",
        active=False,
        managed_fields=["position", "rotation", "scale"],
        components=[
            {"key": "tbg_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Stat", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            make_rect("tbg_rect"),
            {"key": "tbg_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0, "MinWidth": 48.0}},
            {"key": "tbg_ign", "type": T_IGNORE_LAYOUT, "initialFields": {"Enabled": False}},
        ],
        children=[
            make_node(
                "tbg_visual",
                "Visual",
                managed_fields=["position", "rotation", "scale"],
                components=[
                    make_rect("tbg_vis_rect"),
                    make_hud_image("tbg_bg_img", None, sprite_key="sprite_sm", interaction_target=False),
                    {"key": "tbg_hlay", "type": T_HLAYOUT, "fields": {"PaddingLeft": 6.0, "PaddingRight": 6.0, "PaddingTop": 1.0, "PaddingBottom": 1.0, "Spacing": 3.0, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                ],
                children=[
                    make_node(
                        "tbg_bgm",
                        "BadgeGM",
                        managed_fields=["position", "rotation", "scale"],
                        components=[make_rect("tbg_bgm_rect"), {"key": "tbg_bgm_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 18.0, "PreferredWidth": 18.0}}, make_hud_image("tbg_bgm_img", C_GM_BG, sprite_key="sprite_sm", interaction_target=False)],
                        children=[make_node("tbg_bgm_lbl", "Label", components=[make_rect("tbg_bgm_lbl_rect"), make_hud_text("tbg_bgm_txt", "G", size=9.0, color=C_GM_FG, h_align="Center")])],
                    ),
                    make_node(
                        "tbg_txt_slot",
                        "Text",
                        components=[make_rect("tbg_txt_rect"), {"key": "tbg_txt_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}}, make_hud_text("tbg_txt", None, size=None, color=C_TEXT_MAIN, h_align="Center", auto_size_x=True, auto_size_min=8.0, auto_size_max=14.0)],
                    ),
                ],
            ),
            dv_node,
            drv_node,
            make_node("tpl_hud_badge_flux", "Flux"),
        ],
    )


def build_tpl_pnl_chr_row() -> dict:
    dv_node = make_node(
        "pcr_dv",
        "DV",
        children=[
            make_node(
                "pcr_ids",
                "Ids",
                components=[
                    {"key": "pcr_id_dv", "type": T_DV_STR, "fields": {"VariableName": "Row/Id", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pcr_gid_dv", "type": T_DV_STR, "fields": {"VariableName": "Row/GrpId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pcr_slot_dv", "type": T_DR_SLOT, "fields": {"VariableName": "Row/DataSlot", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pcr_on_dv", "type": T_DV_BOOL, "fields": {"VariableName": "Row/IsOn", "Value": False, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pcr_sel_dv", "type": T_DV_BOOL, "fields": {"VariableName": "Row/IsSel", "Value": False, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pcr_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "pcr_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:pcr_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:pcr_has_vf.Value"}},
                    {"key": "pcr_ghas_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "pcr_ghas_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:pcr_gid_dv.Value", "Reference": "", "Invert": True, "Target": "$member:pcr_ghas_vf.Value"}},
                ],
            ),
            make_byid_val_slot("pcr_b_name", "Name", "pcr_name", T_VF_STR, T_DVV_STR, "Character", "$member:pcr_id_dv.Value", "$member:pcr_has_vf.Value", "Name"),
            make_byid_val_slot("pcr_b_hide", "HideName", "pcr_hide", T_VF_BOOL, T_DVV_BOOL, False, "$member:pcr_id_dv.Value", "$member:pcr_has_vf.Value", "HideName"),
            make_byid_val_slot("pcr_b_col", "Color", "pcr_col", T_VF_COL, T_DVV_COL, C_ACCENT, "$member:pcr_id_dv.Value", "$member:pcr_has_vf.Value", "Color"),
            make_byid_val_slot("pcr_b_vis", "Vis", "pcr_vis", T_VF_INT, T_DVV_INT, 0, "$member:pcr_id_dv.Value", "$member:pcr_has_vf.Value", "Visibility"),
            make_byid_val_slot("pcr_b_eicon", "EffIcon", "pcr_eicon", T_VF_STR, T_DVV_STR, "", "$member:pcr_id_dv.Value", "$member:pcr_has_vf.Value", "EffIconId"),
            make_node(
                "pcr_b_icon_tex",
                "ChrIconTex",
                components=[
                    {"key": "pcr_eicon_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "pcr_eicon_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:pcr_eicon_vf.Value", "Reference": "", "Invert": True, "Target": "$member:pcr_eicon_has_vf.Value"}},
                    {"key": "pcr_icon_drv", "type": T_DRV_TEX, "fields": {"Target": "$member:pcr_icon_raw.Texture"}},
                    {"key": "pcr_icon_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:pcr_eicon_vf.Value"], "Text": "$member:pcr_icon_drv.VariableName"}},
                    {"key": "pcr_icon_gate", "type": T_BOOL_DRV_STR, "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Image", "TargetField": "$member:pcr_icon_fmt.Format"}},
                    {"key": "pcr_icon_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pcr_eicon_has_vf.Value", "Target": "$member:pcr_icon_gate.State", "WriteBack": False}},
                    {"key": "pcr_icon_vis_eq", "type": T_REF_EQ_TEX, "fields": {"TargetReference": "$member:pcr_icon_raw.Texture", "Invert": True, "Target": "$slot-member:pcr_icon_raw_slot.IsActive"}},
                ],
            ),
            make_byid_val_slot("pcr_b_gname", "GrpName", "pcr_gname", T_VF_STR, T_DVV_STR, "", "$member:pcr_gid_dv.Value", "$member:pcr_ghas_vf.Value", "Name"),
            make_byid_val_slot("pcr_b_gcol", "GrpColor", "pcr_gcol", T_VF_COL, T_DVV_COL, C_TEXT_SUB, "$member:pcr_gid_dv.Value", "$member:pcr_ghas_vf.Value", "Color"),
            make_node(
                "pcr_logic",
                "Logic",
                components=[
                    {"key": "pcr_mask_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "pcr_mask_cond", "type": T_MULTI_BOOL, "fields": {"Mode": "All", "Target": "$member:pcr_mask_vf.Value", "Conditions": [{"Field": "$member:pcr_hide_vf.Value"}, {"Field": "$member:w_is_gm_vf.Value", "Invert": True}]}},
                    {"key": "pcr_nm_drv", "type": T_BOOL_DRV_STR, "fields": {"TrueValue": "???", "FalseValue": "Character", "TargetField": "$member:pcr_sel_txt.Content"}},
                    {"key": "pcr_nm_fv", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:pcr_name_vf.Value", "Target": "$member:pcr_nm_drv.FalseValue", "WriteBack": False}},
                    {"key": "pcr_nm_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pcr_mask_vf.Value", "Target": "$member:pcr_nm_drv.State", "WriteBack": False}},
                    {"key": "pcr_grp_txt_cp", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:pcr_gname_vf.Value", "Target": "$member:pcr_grp_txt.Content", "WriteBack": False}},
                    {"key": "pcr_grp_col_cp", "type": T_VAL_COPY_COL, "fields": {"Source": "$member:pcr_gcol_vf.Value", "Target": "$member:pcr_grp_txt.Color", "WriteBack": False}},
                    {"key": "pcr_grp_act_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:pcr_gname_vf.Value", "Reference": "", "Invert": True, "Target": "$slot-member:pcr_grp_slot.IsActive"}},
                    {"key": "pcr_pub_vf", "type": T_VF_BOOL, "initialFields": {"Value": True}},
                    {"key": "pcr_pub_eq", "type": T_EQ_INT, "fields": {"TargetValue": "$member:pcr_vis_vf.Value", "Reference": 0, "Target": "$member:pcr_pub_vf.Value"}},
                    {"key": "pcr_vis_cond", "type": T_MULTI_BOOL, "fields": {"Mode": "Any", "Target": "$slot-member:tpl_pnl_chr_row.IsActive", "Conditions": [{"Field": "$member:pcr_pub_vf.Value"}, {"Field": "$member:w_is_gm_vf.Value"}]}},
                    {"key": "pcr_acc_cp", "type": T_VAL_COPY_COL, "fields": {"Source": "$member:pcr_col_vf.Value", "Target": "$member:pcr_acc_img.Tint", "WriteBack": False}},
                    {"key": "pcr_on_txt_drv", "type": T_BOOL_DRV_STR, "fields": {"TrueValue": "ON", "FalseValue": "OFF", "TargetField": "$member:pcr_tog_txt.Content"}},
                    {"key": "pcr_on_txt_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pcr_on_dv.Value", "Target": "$member:pcr_on_txt_drv.State", "WriteBack": False}},
                    {"key": "pcr_on_col_drv", "type": T_BOOL_DRV_COL, "fields": {"TrueValue": P_BTN_ON, "FalseValue": P_BTN_OFF, "TargetField": "$member:pcr_tog_btn.BaseColor"}},
                    {"key": "pcr_on_col_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pcr_on_dv.Value", "Target": "$member:pcr_on_col_drv.State", "WriteBack": False}},
                    {"key": "pcr_sel_col_drv", "type": T_BOOL_DRV_COL, "fields": {"TrueValue": P_ROW_SEL, "FalseValue": P_ROW_NORM, "TargetField": "$member:pcr_sel_btn.BaseColor"}},
                    {"key": "pcr_sel_col_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pcr_sel_dv.Value", "Target": "$member:pcr_sel_col_drv.State", "WriteBack": False}},
                    {"key": "pcr_up_act_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pcr_on_dv.Value", "Target": "$slot-member:pcr_up.IsActive", "WriteBack": False}},
                    {"key": "pcr_dn_act_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pcr_on_dv.Value", "Target": "$slot-member:pcr_dn.IsActive", "WriteBack": False}},
                ],
            ),
        ],
    )

    sel_btn = make_node(
        "pcr_sel",
        "BtnSelect",
        components=[
            make_rect("pcr_sel_rect"),
            {"key": "pcr_sel_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0, "MinHeight": 44.0, "PreferredHeight": 44.0}},
            make_panel_image("pcr_sel_img", None, sprite_key="sprite_panel_sm", interaction_target=True),
            {"key": "pcr_sel_btn", "type": T_BUTTON, "fields": {"ColorDrivers": [make_color_driver("pcr_sel_img")]}},
            {"key": "pcr_sel_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 4.0, "PaddingBottom": 4.0, "PaddingLeft": 5.0, "PaddingRight": 6.0, "Spacing": 6.0, "ForceExpandWidth": False, "ForceExpandHeight": True}},
            {"key": "pcr_sel_set_id", "type": T_BTN_VAL_STR, "fields": {"TargetValue": "$member:sh_act_str_vf.Value"}},
            {"key": "pcr_sel_set_id_cp", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:pcr_id_dv.Value", "Target": "$member:pcr_sel_set_id.SetValue", "WriteBack": False}},
            {"key": "pcr_sel_set_sl", "type": T_BTN_REF_SLOT, "fields": {"TargetReference": "$member:sh_act_slot_rf.Reference"}},
            {"key": "pcr_sel_set_sl_cp", "type": T_REF_COPY_SLOT, "fields": {"Source": "$member:pcr_slot_dv.Reference", "Target": "$member:pcr_sel_set_sl.SetReference", "WriteBack": False}},
            {"key": "pcr_sel_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:root", "PressedTag": "Hud/Act.SelectChr", "ExcludeDisabled": False}},
        ],
        children=[
            make_node(
                "pcr_icon_frame",
                "IconFrame",
                components=[
                    make_rect("pcr_icon_rect"),
                    {"key": "pcr_icon_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 36.0, "PreferredWidth": 36.0}},
                    make_panel_image("pcr_icon_bg", [0.06, 0.08, 0.12, 0.92], sprite_key="sprite_panel_sm", interaction_target=False),
                ],
                children=[
                    make_node(
                        "pcr_icon_raw_slot",
                        "IconRaw",
                        managed_fields=["position", "rotation", "scale"],
                        components=[
                            make_rect("pcr_icon_raw_rect", offset_min=(2.0, 2.0), offset_max=(-2.0, -2.0)),
                            {"key": "pcr_icon_raw", "type": T_RAW_IMAGE, "fields": {"Tint": [1.0, 1.0, 1.0, 1.0], "PreserveAspect": True, "InteractionTarget": False}},
                        ],
                    ),
                ],
            ),
            make_node(
                "pcr_meta",
                "MetaCol",
                components=[
                    make_rect("pcr_meta_rect"),
                    {"key": "pcr_meta_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}},
                    {"key": "pcr_meta_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 1.0, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                ],
                children=[
                    make_node(
                        "pcr_sel_lbl",
                        "Label",
                        components=[
                            make_rect("pcr_sel_lbl_rect"),
                            {"key": "pcr_sel_lbl_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 20.0, "PreferredHeight": 20.0}},
                            make_panel_text("pcr_sel_txt", "Character", size=13.5, color=C_TEXT_MAIN, h_align="Left", auto_size_x=True, auto_size_min=9.0),
                        ],
                    ),
                    make_node(
                        "pcr_grp_slot",
                        "Group",
                        managed_fields=["position", "rotation", "scale"],
                        components=[
                            make_rect("pcr_grp_rect"),
                            {"key": "pcr_grp_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 14.0, "PreferredHeight": 14.0}},
                            make_panel_text("pcr_grp_txt", "", size=10.5, color=C_TEXT_SUB, h_align="Left", auto_size_x=True, auto_size_min=8.0),
                        ],
                    ),
                ],
            ),
        ],
    )

    return make_node(
        "tpl_pnl_chr_row",
        "TplPnlChrRow",
        active=False,
        managed_fields=["position", "rotation", "scale"],
        components=[
            {"key": "pcr_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Row", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            make_rect("pcr_rect"),
            {"key": "pcr_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 44.0, "PreferredHeight": 44.0}},
            {"key": "pcr_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4.0, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        children=[
            make_node("pcr_acc", "Accent", components=[make_rect("pcr_acc_rect"), {"key": "pcr_acc_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 4.0, "PreferredWidth": 4.0}}, make_panel_image("pcr_acc_img", C_ACCENT, sprite_key="sprite_panel_sm", interaction_target=False)]),
            make_panel_button(
                "pcr_tog", "BtnToggle", "OFF", flex_w=0.0, min_w=46.0, min_h=44.0, font_size=13.0, text_key="pcr_tog_txt", drive_base_color=True,
                extra_comps=[
                    {"key": "pcr_tog_set_id", "type": T_BTN_VAL_STR, "fields": {"TargetValue": "$member:sh_act_str_vf.Value"}},
                    {"key": "pcr_tog_set_id_cp", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:pcr_id_dv.Value", "Target": "$member:pcr_tog_set_id.SetValue", "WriteBack": False}},
                    {"key": "pcr_tog_set_sl", "type": T_BTN_REF_SLOT, "fields": {"TargetReference": "$member:sh_act_slot_rf.Reference"}},
                    {"key": "pcr_tog_set_sl_cp", "type": T_REF_COPY_SLOT, "fields": {"Source": "$member:pcr_slot_dv.Reference", "Target": "$member:pcr_tog_set_sl.SetReference", "WriteBack": False}},
                    {"key": "pcr_tog_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:root", "PressedTag": "Hud/Act.ToggleChr", "ExcludeDisabled": False}},
                ],
            ),
            sel_btn,
            make_panel_button(
                "pcr_up", "BtnUp", "▲", bg_color=P_BTN_NORM, flex_w=0.0, min_w=28.0, min_h=44.0, font_size=12.0, managed_fields=["position", "rotation", "scale"],
                extra_comps=[
                    {"key": "pcr_up_set_id", "type": T_BTN_VAL_STR, "fields": {"TargetValue": "$member:sh_act_str_vf.Value"}},
                    {"key": "pcr_up_set_id_cp", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:pcr_id_dv.Value", "Target": "$member:pcr_up_set_id.SetValue", "WriteBack": False}},
                    {"key": "pcr_up_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:root", "PressedTag": "Hud/Act.MoveChrUp", "ExcludeDisabled": False}},
                ],
            ),
            make_panel_button(
                "pcr_dn", "BtnDown", "▼", bg_color=P_BTN_NORM, flex_w=0.0, min_w=28.0, min_h=44.0, font_size=12.0, managed_fields=["position", "rotation", "scale"],
                extra_comps=[
                    {"key": "pcr_dn_set_id", "type": T_BTN_VAL_STR, "fields": {"TargetValue": "$member:sh_act_str_vf.Value"}},
                    {"key": "pcr_dn_set_id_cp", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:pcr_id_dv.Value", "Target": "$member:pcr_dn_set_id.SetValue", "WriteBack": False}},
                    {"key": "pcr_dn_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:root", "PressedTag": "Hud/Act.MoveChrDown", "ExcludeDisabled": False}},
                ],
            ),
            dv_node,
        ],
    )


def build_tpl_pnl_stat_row() -> dict:
    # Right pane selectable stat row: Left area toggles HUD ON/OFF, Right button opens per-stat customization
    dv_node = make_node(
        "psr_dv",
        "DV",
        children=[
            make_node(
                "psr_ids",
                "Ids",
                components=[
                    {"key": "psr_id_dv", "type": T_DV_STR, "fields": {"VariableName": "Row/Id", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "psr_sg_id_dv", "type": T_DV_STR, "fields": {"VariableName": "Row/SgId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "psr_sel_dv", "type": T_DV_BOOL, "fields": {"VariableName": "Row/IsSelected", "Value": False, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "psr_edit_dv", "type": T_DV_BOOL, "fields": {"VariableName": "Row/IsEditing", "Value": False, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "psr_kind_dv", "type": T_DV_STR, "fields": {"VariableName": "Row/KindLabel", "Value": "バー", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "psr_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "psr_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:psr_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:psr_has_vf.Value"}},
                    {"key": "psr_sg_has_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "psr_sg_has_eq", "type": T_EQ_STR, "fields": {"TargetValue": "$member:psr_sg_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:psr_sg_has_vf.Value"}},
                ],
            ),
            *make_stat_gm_gate_nodes("psr", "$member:psr_id_dv.Value", "$member:psr_has_vf.Value", "$member:psr_sg_id_dv.Value", "$member:psr_sg_has_vf.Value", "psr_bgm", row_slot_key="tpl_pnl_stat_row"),
            make_byid_val_slot("psr_b_name", "Name", "psr_name", T_VF_STR, T_DVV_STR, "", "$member:psr_id_dv.Value", "$member:psr_has_vf.Value", "Name"),
            make_byid_val_slot("psr_b_vtxt", "ValText", "psr_vtxt", T_VF_STR, T_DVV_STR, "", "$member:psr_id_dv.Value", "$member:psr_has_vf.Value", "ValueText"),
            make_node(
                "psr_logic",
                "Logic",
                components=[
                    {"key": "psr_cp_nm", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:psr_name_vf.Value", "Target": "$member:psr_nm_txt.Content", "WriteBack": False}},
                    {"key": "psr_cp_val", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:psr_vtxt_vf.Value", "Target": "$member:psr_val_txt.Content", "WriteBack": False}},
                    {"key": "psr_cp_kind", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:psr_kind_dv.Value", "Target": "$member:psr_cfg_txt.Content", "WriteBack": False}},
                    {"key": "psr_chk_txt_drv", "type": T_BOOL_DRV_STR, "fields": {"TrueValue": "✓", "FalseValue": "□", "TargetField": "$member:psr_chk_txt.Content"}},
                    {"key": "psr_chk_txt_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:psr_sel_dv.Value", "Target": "$member:psr_chk_txt_drv.State", "WriteBack": False}},
                    {"key": "psr_bg_col_drv", "type": T_BOOL_DRV_COL, "fields": {"TrueValue": P_ROW_SEL, "FalseValue": P_ROW_NORM, "TargetField": "$member:psr_tog_btn.BaseColor"}},
                    {"key": "psr_bg_col_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:psr_sel_dv.Value", "Target": "$member:psr_bg_col_drv.State", "WriteBack": False}},
                    {"key": "psr_cfg_col_drv", "type": T_BOOL_DRV_COL, "fields": {"TrueValue": P_BTN_ACT, "FalseValue": P_BTN_NORM, "TargetField": "$member:psr_cfg_btn.BaseColor"}},
                    {"key": "psr_cfg_col_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:psr_edit_dv.Value", "Target": "$member:psr_cfg_col_drv.State", "WriteBack": False}},
                ],
            ),
        ],
    )

    return make_node(
        "tpl_pnl_stat_row",
        "TplPnlStatRow",
        active=False,
        managed_fields=["position", "rotation", "scale"],
        components=[
            {"key": "psr_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Row", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            make_rect("psr_rect"),
            {"key": "psr_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 32.0, "PreferredHeight": 32.0}},
            {"key": "psr_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4.0, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        children=[
            # Left clickable area: Toggle ON/OFF on HUD
            make_node(
                "psr_tog_area",
                "BtnToggleStat",
                components=[
                    make_rect("psr_tog_rect"),
                    {"key": "psr_tog_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}},
                    make_panel_image("psr_tog_img", None, sprite_key="sprite_panel_sm", interaction_target=True),
                    {"key": "psr_tog_btn", "type": T_BUTTON, "fields": {"ColorDrivers": [make_color_driver("psr_tog_img")]}},
                    {"key": "psr_set_id", "type": T_BTN_VAL_STR, "fields": {"TargetValue": "$member:sh_act_str_vf.Value"}},
                    {"key": "psr_set_id_cp", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:psr_id_dv.Value", "Target": "$member:psr_set_id.SetValue", "WriteBack": False}},
                    {"key": "psr_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:root", "PressedTag": "Hud/Act.ToggleStat", "ExcludeDisabled": False}},
                    {"key": "psr_tog_hlay", "type": T_HLAYOUT, "fields": {"PaddingLeft": 7.0, "PaddingRight": 7.0, "PaddingTop": 2.0, "PaddingBottom": 2.0, "Spacing": 5.0, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                ],
                children=[
                    make_node("psr_chk", "Check", components=[make_rect("psr_chk_rect"), {"key": "psr_chk_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 20.0, "PreferredWidth": 20.0}}, make_panel_text("psr_chk_txt", "□", size=15.0, color=C_ACCENT, h_align="Center")]),
                    make_node(
                        "psr_bgm",
                        "BadgeGM",
                        managed_fields=["position", "rotation", "scale"],
                        components=[make_rect("psr_bgm_rect"), {"key": "psr_bgm_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 26.0, "PreferredWidth": 26.0}}, make_panel_image("psr_bgm_img", P_GM_BG, sprite_key="sprite_panel_sm", interaction_target=False)],
                        children=[make_node("psr_bgm_lbl", "Label", components=[make_rect("psr_bgm_lbl_rect"), make_panel_text("psr_bgm_txt", "GM", size=10.5, color=C_GM_FG, h_align="Center")])],
                    ),
                    make_node("psr_nm", "Name", components=[make_rect("psr_nm_rect"), {"key": "psr_nm_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}}, make_panel_text("psr_nm_txt", "", size=14.0, color=C_TEXT_MAIN, h_align="Left", auto_size_x=True, auto_size_min=10.0)]),
                    make_node("psr_val", "Value", components=[make_rect("psr_val_rect"), {"key": "psr_val_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 56.0, "PreferredWidth": 66.0}}, make_panel_text("psr_val_txt", "", size=12.5, color=C_TEXT_SUB, h_align="Right", auto_size_x=True, auto_size_min=9.0)]),
                ],
            ),
            # Right clickable button: Select this stat for customization
            make_panel_button(
                "psr_cfg", "BtnCustomize", "バー", flex_w=0.0, min_w=96.0, min_h=32.0, font_size=11.5, text_key="psr_cfg_txt", drive_base_color=True,
                extra_comps=[
                    {"key": "psr_cfg_set_id", "type": T_BTN_VAL_STR, "fields": {"TargetValue": "$member:sh_act_str_vf.Value"}},
                    {"key": "psr_cfg_set_id_cp", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:psr_id_dv.Value", "Target": "$member:psr_cfg_set_id.SetValue", "WriteBack": False}},
                    {"key": "psr_cfg_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:root", "PressedTag": "Hud/Act.SelectStat", "ExcludeDisabled": False}},
                ],
            ),
            dv_node,
        ],
    )


def build_manifest() -> dict:
    rto_contexts = ["Camera", "Mirror", "Portal", "RenderToAsset"]
    rto_components = [
        {"key": f"rto_hide_{ctx.lower()}", "type": T_RTO, "identityFields": ["Context"], "fields": {"Context": ctx, "ScaleOverride": [0.0, 0.0, 0.0]}}
        for ctx in rto_contexts
    ]

    # 1. Shared Materials & Sprites
    assets_node = make_node(
        "assets",
        "Assets",
        children=[
            make_node("sl_mat_hud_ui", "MatHudUI", components=[{"key": "mat_hud_ui", "type": T_UI_MAT, "fields": {"BlendMode": "Alpha", "Sidedness": "Front", "ZWrite": "Off", "ZTest": "Always", "RenderQueue": 5000, "Overlay": False}}]),
            make_node("sl_mat_hud_text", "MatHudText", components=[{"key": "mat_hud_text", "type": T_UI_TEXT_MAT, "fields": {"BlendMode": "Alpha", "Sidedness": "Front", "ZWrite": "Off", "ZTest": "Always", "RenderQueue": 5000, "Overlay": False}}]),
            make_node("sl_mat_panel_front", "MatPanelFront", components=[{"key": "mat_panel_front", "type": T_UI_MAT, "fields": {"Sidedness": "Front", "ZWrite": "On", "ZTest": "LessOrEqual", "OffsetFactor": 1.0, "OffsetUnits": 100.0, "AlphaClip": True, "AlphaCutoff": 0.01}}]),
            make_node("sl_mat_panel_rear", "MatPanelRear", components=[{"key": "mat_panel_rear", "type": T_UI_MAT, "fields": {"Sidedness": "Back", "ZWrite": "On", "ZTest": "LessOrEqual", "OffsetFactor": 1.0, "OffsetUnits": 100.0, "AlphaClip": True, "AlphaCutoff": 0.01}}]),
            make_node("sl_circle_tex", "CircleTex", components=[{"key": "circle_tex", "type": T_STATIC_TEX, "fields": {"URL": CIRCLE_TEX_URL, "PreferredProfile": "sRGB", "MipMaps": False}}]),
            make_node("sl_sprite_card", "SpriteCard", components=[{"key": "sprite_card", "type": T_SPRITE, "fields": {"Texture": "$component:circle_tex", "Borders": [0.5, 0.5, 0.5, 0.5], "FixedSize": 12.0}}]),
            make_node("sl_sprite_sm", "SpriteSm", components=[{"key": "sprite_sm", "type": T_SPRITE, "fields": {"Texture": "$component:circle_tex", "Borders": [0.5, 0.5, 0.5, 0.5], "FixedSize": 6.0}}]),
            make_node("sl_sprite_panel_lg", "SpritePanelLg", components=[{"key": "sprite_panel_lg", "type": T_SPRITE, "fields": {"Texture": "$component:circle_tex", "Borders": [0.5, 0.5, 0.5, 0.5], "FixedSize": 20.0}}]),
            make_node("sl_sprite_panel_sm", "SpritePanelSm", components=[{"key": "sprite_panel_sm", "type": T_SPRITE, "fields": {"Texture": "$component:circle_tex", "Borders": [0.5, 0.5, 0.5, 0.5], "FixedSize": 10.0}}]),
        ],
    )

    # 2a. World-Synced Shared State
    shared_state_node = make_node(
        "shared_state",
        "SharedState",
        children=[
            make_node("sh_cfg_rev", "ConfigRev", components=[{"key": "sh_cfg_rev_vf", "type": T_VF_INT, "initialFields": {"Value": 0}}]),
            make_node("sh_sel_chr_id", "PanelSelChrId", components=[{"key": "sh_sel_chr_id_vf", "type": T_VF_STR, "initialFields": {"Value": ""}}]),
            make_node("sh_sel_chr_slot", "PanelSelChrSlot", components=[{"key": "sh_sel_chr_slot_rf", "type": T_RF_SLOT}]),
            make_node("sh_sel_stat_id", "PanelSelStatId", components=[{"key": "sh_sel_stat_id_vf", "type": T_VF_STR, "initialFields": {"Value": ""}}]),
            make_node("sh_sel_stat_type", "PanelSelStatType", components=[{"key": "sh_sel_stat_type_vf", "type": T_VF_INT, "initialFields": {"Value": -1}}]),
            make_node("sh_sel_stat_name", "PanelSelStatName", components=[{"key": "sh_sel_stat_name_vf", "type": T_VF_STR, "initialFields": {"Value": ""}}]),
            make_node("sh_ed_style", "EditStyle", components=[{"key": "sh_ed_style_vf", "type": T_VF_INT, "initialFields": {"Value": 0}}]),
            make_node("sh_ed_color", "EditColor", components=[{"key": "sh_ed_color_vf", "type": T_VF_INT, "initialFields": {"Value": 0}}]),
            make_node("sh_ed_size", "EditSize", components=[{"key": "sh_ed_size_vf", "type": T_VF_INT, "initialFields": {"Value": 1}}]),
            make_node("sh_ed_label", "EditShowLabel", components=[{"key": "sh_ed_label_vf", "type": T_VF_BOOL, "initialFields": {"Value": True}}]),
            make_node("sh_ed_true", "EditTrueText", components=[{"key": "sh_ed_true_vf", "type": T_VF_STR, "initialFields": {"Value": "ON"}}]),
            make_node("sh_ed_false", "EditFalseText", components=[{"key": "sh_ed_false_vf", "type": T_VF_STR, "initialFields": {"Value": "OFF"}}]),
            make_node("sh_ed_he", "EditHideEmpty", components=[{"key": "sh_ed_he_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}}]),
            make_node("sh_ed_usc", "EditUseStateColor", components=[{"key": "sh_ed_usc_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}}]),
            make_node("sh_act_slot", "ActionSlot", components=[{"key": "sh_act_slot_rf", "type": T_RF_SLOT}]),
            make_node("sh_act_str", "ActionStr", components=[{"key": "sh_act_str_vf", "type": T_VF_STR, "initialFields": {"Value": ""}}]),
            make_node("sh_req_pkt", "ReqPacket", components=[{"key": "sh_req_pkt_vf", "type": T_VF_STR, "initialFields": {"Value": ""}}]),
            make_node(
                "sh_const_false",
                "ConstFalse",
                components=[
                    {"key": "sh_false_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}},
                    {"key": "cp_tpl_inactive", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:sh_false_vf.Value", "Target": "$slot-member:templates.IsActive", "WriteBack": False}},
                    {"key": "cp_stg_inactive", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:sh_false_vf.Value", "Target": "$slot-member:sh_staging.IsActive", "WriteBack": False}},
                ],
            ),
            make_node("sh_entries", "Entries"),
            make_node("sh_stat_cfgs", "StatConfigs"),
            make_node("sh_staging", "Staging", managed_fields=["position", "rotation", "scale"]),
        ],
    )

    # 2b. Per-Client Local State
    local_state_node = make_node(
        "local_state",
        "LocalState",
        children=[
            make_node(
                "st_corner",
                "Corner",
                components=[
                    {"key": "st_corner_vf", "type": T_VF_INT, "initialFields": {"Value": 1}},
                    {"key": "st_corner_uov", "type": T_UOV_INT, "fields": {"Target": "$member:st_corner_vf.Value", "Default": 1, "CreateOverrideOnWrite": True, "PersistentOverrides": False, "ClearOnUserLeave": True}},
                ],
            ),
            make_node(
                "st_scale",
                "HudScale",
                components=[
                    {"key": "st_scale_vf", "type": T_VF_FLOAT, "initialFields": {"Value": 1.0}},
                    {"key": "st_scale_uov", "type": T_UOV_FLOAT, "fields": {"Target": "$member:st_scale_vf.Value", "Default": 1.0, "CreateOverrideOnWrite": True, "PersistentOverrides": False, "ClearOnUserLeave": True}},
                ],
            ),
            make_node(
                "st_show_help",
                "ShowHelp",
                components=[
                    {"key": "st_show_help_vf", "type": T_VF_BOOL, "initialFields": {"Value": True}},
                    {"key": "st_show_help_uov", "type": T_UOV_BOOL, "fields": {"Target": "$member:st_show_help_vf.Value", "Default": True, "CreateOverrideOnWrite": True, "PersistentOverrides": False, "ClearOnUserLeave": True}},
                ],
            ),
            make_node("st_is_focused", "LocalIsFocused", components=[{"key": "st_is_focused_vf", "type": T_VF_BOOL, "initialFields": {"Value": False}}]),
            make_node("st_card_bg", "LocalCardBg", components=[{"key": "st_card_bg_vf", "type": T_VF_COL, "initialFields": {"Value": C_CARD_BG}}]),
        ],
    )

    # 3. World/TRPG.* Bindings
    bindings_node = make_node(
        "bindings",
        "Bindings",
        children=[
            make_node("b_null_slot", "NullSlot", components=[{"key": "null_slot_rf", "type": T_RF_SLOT}]),
            make_world_dv_slot("b_w_rev", "WorldRev", "w_rev_vf", T_VF_INT, T_DVV_INT, "World/TRPG.Chr.Revision", 0),
            make_world_dv_slot("b_w_list_rev", "WorldListRev", "w_list_rev_vf", T_VF_INT, T_DVV_INT, "World/TRPG.Chr.ListRevision", 0),
            make_world_dv_slot("b_w_pl_rev", "PLRev", "w_pl_rev_vf", T_VF_INT, T_DVV_INT, "World/TRPG.PL.Revision", 0),
            make_world_dv_slot("b_w_roles_rev", "LocalRolesRev", "w_roles_rev_vf", T_VF_INT, T_DVV_INT, "World/TRPG.LocalRolesRev", 0),
            make_world_dv_slot("b_w_is_gm", "LocalIsGM", "w_is_gm_vf", T_VF_BOOL, T_DVV_BOOL, "World/TRPG.IsGM", False),
        ],
    )

    # 4. Drivers
    drivers_children = [
        make_driver_slot("sl_drv_anchor_scale", "DrvAnchorScale", "drv_anchor_scale", T_VMD_F3, [1.0, 1.0, 1.0], ["$slot-member:hud_anchor.Scale"]),
        make_driver_slot("sl_drv_canvas_size", "DrvCanvasSize", "drv_canvas_size", T_VMD_F2, [1920.0, 1080.0], ["$member:hud_canvas.Size"]),
        make_driver_slot("sl_drv_plane_scale", "DrvPlaneScale", "drv_plane_scale", T_VMD_F3, [0.00078151, 0.00078151, 0.00078151], ["$slot-member:hud_plane.Scale"]),
        make_driver_slot("sl_drv_plane_active", "DrvPlaneActive", "drv_plane_active", T_VMD_BOOL, True, ["$slot-member:hud_plane.IsActive"]),
        make_driver_slot("sl_drv_pau_enabled", "DrvPauEnabled", "drv_pau_enabled", T_VMD_BOOL, True, ["$member:pau_hud.Enabled"]),
        make_driver_slot("sl_drv_catcher_active", "DrvCatcherActive", "drv_catcher_active", T_VMD_BOOL, False, ["$slot-member:hud_focus_catcher.IsActive"]),
        make_driver_slot("sl_drv_help_act", "DrvHelpActive", "drv_help_act", T_VMD_BOOL, True, ["$slot-member:hud_help_panel.IsActive"]),
        make_driver_slot("sl_drv_help_off", "DrvHelpOffset", "drv_help_off", T_VMD_F2, [-24.0, 24.0], ["$member:hud_help_rect.OffsetMin", "$member:hud_help_rect.OffsetMax"]),
        make_driver_slot("sl_drv_help_txt", "DrvHelpText", "drv_help_txt", T_VMD_STR, "Ctrl+Shift+左クリック : HUDフォーカス", ["$member:hud_help_txt.Content"]),
        make_driver_slot("sl_drv_help_tcol", "DrvHelpTextCol", "drv_help_tcol", T_VMD_COL, [0.80, 0.86, 0.94, 1.0], ["$member:hud_help_txt.Color"]),
        make_driver_slot("sl_drv_help_on_col", "DrvHelpOnCol", "drv_help_on_col", T_VMD_COL, P_BTN_ACT, ["$member:btn_help_on_btn.BaseColor"]),
        make_driver_slot("sl_drv_help_off_col", "DrvHelpOffCol", "drv_help_off_col", T_VMD_COL, P_BTN_NORM, ["$member:btn_help_off_btn.BaseColor"]),
        make_driver_slot("sl_drv_dock_amin", "DrvDockAnchorMin", "drv_dock_amin", T_VMD_F2, [0.0, 1.0], ["$member:hud_dock_rect.AnchorMin"]),
        make_driver_slot("sl_drv_dock_amax", "DrvDockAnchorMax", "drv_dock_amax", T_VMD_F2, [0.0, 1.0], ["$member:hud_dock_rect.AnchorMax"]),
        make_driver_slot("sl_drv_dock_piv", "DrvDockPivot", "drv_dock_piv", T_VMD_F2, [0.0, 1.0], ["$member:hud_dock_rect.Pivot"]),
        make_driver_slot("sl_drv_dock_omin", "DrvDockOffsetMin", "drv_dock_omin", T_VMD_F2, [24.0, -24.0], ["$member:hud_dock_rect.OffsetMin"]),
        make_driver_slot("sl_drv_dock_omax", "DrvDockOffsetMax", "drv_dock_omax", T_VMD_F2, [276.0, -24.0], ["$member:hud_dock_rect.OffsetMax"]),
        make_driver_slot("sl_drv_dock_scale", "DrvDockScale", "drv_dock_scale", T_VMD_F3, [1.0, 1.0, 1.0], ["$slot-member:hud_dock.Scale"]),
        make_driver_slot("sl_drv_sc_txt", "DrvScaleText", "drv_sc_txt", T_VMD_STR, "100%", ["$member:cfg_sc_val_txt.Content"]),
        make_driver_slot("sl_drv_scp0", "DrvScP0Col", "drv_scp0_col", T_VMD_COL, P_BTN_NORM, ["$member:btn_sc_p0_btn.BaseColor"]),
        make_driver_slot("sl_drv_scp1", "DrvScP1Col", "drv_scp1_col", T_VMD_COL, P_BTN_ACT, ["$member:btn_sc_p1_btn.BaseColor"]),
        make_driver_slot("sl_drv_scp2", "DrvScP2Col", "drv_scp2_col", T_VMD_COL, P_BTN_NORM, ["$member:btn_sc_p2_btn.BaseColor"]),
        make_driver_slot("sl_drv_scp3", "DrvScP3Col", "drv_scp3_col", T_VMD_COL, P_BTN_NORM, ["$member:btn_sc_p3_btn.BaseColor"]),
        make_driver_slot("sl_drv_pnl_cnt", "DrvPnlCount", "drv_pnl_cnt", T_VMD_STR, "HUD表示中: 0キャラ", ["$member:cfg_cnt_txt.Content"]),
        make_driver_slot("sl_drv_pnl_rtitle", "DrvPnlRightTitle", "drv_pnl_rtitle", T_VMD_STR, "左からキャラを選択", ["$member:pnl_right_title_txt.Content"]),
        # Customization editor panel drivers
        make_driver_slot("sl_drv_ed_act", "DrvEdActive", "drv_ed_act", T_VMD_BOOL, False, ["$slot-member:cfg_ed_body.IsActive"]),
        make_driver_slot("sl_drv_ed_title", "DrvEdTitle", "drv_ed_title", T_VMD_STR, "右上の「設定」で項目カスタマイズ", ["$member:cfg_ed_title_txt.Content"]),
        make_driver_slot("sl_drv_ed_bar_act", "DrvEdBarAct", "drv_ed_bar_act", T_VMD_BOOL, True, ["$slot-member:btn_ed_st_0.IsActive"]),
        make_driver_slot("sl_drv_ed_bool_act", "DrvEdBoolAct", "drv_ed_bool_act", T_VMD_BOOL, False, ["$slot-member:cfg_ed_bool_row.IsActive"]),
        make_driver_slot("sl_drv_ed_st0", "DrvEdSt0", "drv_ed_st0", T_VMD_COL, P_BTN_NORM, ["$member:btn_ed_st_0_btn.BaseColor"]),
        make_driver_slot("sl_drv_ed_st1", "DrvEdSt1", "drv_ed_st1", T_VMD_COL, P_BTN_NORM, ["$member:btn_ed_st_1_btn.BaseColor"]),
        make_driver_slot("sl_drv_ed_st2", "DrvEdSt2", "drv_ed_st2", T_VMD_COL, P_BTN_NORM, ["$member:btn_ed_st_2_btn.BaseColor"]),
        make_driver_slot("sl_drv_ed_sz0", "DrvEdSz0", "drv_ed_sz0", T_VMD_COL, P_BTN_NORM, ["$member:btn_ed_sz_0_btn.BaseColor"]),
        make_driver_slot("sl_drv_ed_sz1", "DrvEdSz1", "drv_ed_sz1", T_VMD_COL, P_BTN_ACT, ["$member:btn_ed_sz_1_btn.BaseColor"]),
        make_driver_slot("sl_drv_ed_sz2", "DrvEdSz2", "drv_ed_sz2", T_VMD_COL, P_BTN_NORM, ["$member:btn_ed_sz_2_btn.BaseColor"]),
        make_driver_slot("sl_drv_ed_lbl_col", "DrvEdLblCol", "drv_ed_lbl_col", T_VMD_COL, P_BTN_ON, ["$member:btn_ed_lbl_btn.BaseColor"]),
        make_driver_slot("sl_drv_ed_lbl_txt", "DrvEdLblTxt", "drv_ed_lbl_txt", T_VMD_STR, "ラベル: 表示", ["$member:btn_ed_lbl_txt.Content"]),
        make_driver_slot("sl_drv_ed_he_col", "DrvEdHeCol", "drv_ed_he_col", T_VMD_COL, P_BTN_NORM, ["$member:btn_ed_he_btn.BaseColor"]),
        make_driver_slot("sl_drv_ed_he_txt", "DrvEdHeTxt", "drv_ed_he_txt", T_VMD_STR, "空/0/偽で非表示: OFF", ["$member:btn_ed_he_txt.Content"]),
        make_driver_slot("sl_drv_ed_usc_col", "DrvEdUscCol", "drv_ed_usc_col", T_VMD_COL, P_BTN_NORM, ["$member:btn_ed_usc_btn.BaseColor"]),
        make_driver_slot("sl_drv_ed_usc_txt", "DrvEdUscTxt", "drv_ed_usc_txt", T_VMD_STR, "状態カラー上書き: OFF", ["$member:btn_ed_usc_txt.Content"]),
    ]
    for i, (cname, _) in enumerate(COLOR_PRESETS):
        drivers_children.append(
            make_driver_slot(f"sl_drv_ed_col{i}", f"DrvEdCol{i}", f"drv_ed_col{i}", T_VMD_STR, cname, [f"$member:btn_ed_col_{i}_txt.Content"])
        )
    for c in range(5):
        drivers_children.append(
            make_driver_slot(f"sl_drv_cor{c}_col", f"DrvCorner{c}Col", f"drv_cor{c}_col", T_VMD_COL, P_BTN_NORM, [f"$member:btn_cor_{c}_btn.BaseColor"])
        )
    drivers_node = make_node("drivers", "Drivers", children=drivers_children)

    # 5. Templates
    templates_node = make_node(
        "templates",
        "Templates",
        managed_fields=["position", "rotation", "scale"],
        components=[{"key": "tpl_world_blk", "type": T_DV_SPACE, "fields": {"SpaceName": "World", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]}],
        children=[
            build_tpl_hud_entry(),
            build_tpl_hud_stat_cfg(),
            build_tpl_hud_card(),
            build_tpl_hud_stat_bar(),
            build_tpl_hud_stat_text(),
            build_tpl_hud_badge_row(),
            build_tpl_hud_stat_badge(),
            build_tpl_pnl_chr_row(),
            build_tpl_pnl_stat_row(),
        ],
    )

    # 6. World-Placed 2-Pane Configuration + Per-Stat Customization Panel
    corner_names = ["左下", "左上", "右下", "右上", "非表示"]

    stat_editor_section = make_node(
        "cfg_stat_editor",
        "StatEditor",
        components=[
            make_rect("cfg_ed_rect"),
            {"key": "cfg_ed_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}},
            make_panel_image("cfg_ed_bg", P_ED_BG, sprite_key="sprite_panel_sm", interaction_target=False),
            {"key": "cfg_ed_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 7.0, "PaddingBottom": 7.0, "PaddingLeft": 8.0, "PaddingRight": 8.0, "Spacing": 5.0, "ForceExpandWidth": True, "ForceExpandHeight": False}},
            {"key": "cfg_ed_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "MinSize"}},
        ],
        children=[
            make_node(
                "cfg_ed_title_slot",
                "Title",
                components=[make_rect("cfg_ed_title_rect"), {"key": "cfg_ed_title_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 20.0, "PreferredHeight": 20.0}}, make_panel_text("cfg_ed_title_txt", "右のボタンで項目の表示をカスタマイズ", size=12.5, color=C_YELLOW, h_align="Left")],
            ),
            make_node(
                "cfg_ed_body",
                "Body",
                managed_fields=["position", "rotation", "scale"],
                components=[
                    make_rect("cfg_ed_body_rect"),
                    {"key": "cfg_ed_body_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}},
                    {"key": "cfg_ed_body_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 5.0, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                    {"key": "cfg_ed_body_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "MinSize"}},
                ],
                children=[
                    # Row 1: Style (Bar / Text / Badge)
                    make_node(
                        "cfg_ed_style_row",
                        "StyleRow",
                        components=[make_rect("cfg_ed_st_rect"), {"key": "cfg_ed_st_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 28.0, "PreferredHeight": 28.0}}, {"key": "cfg_ed_st_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 5.0, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                        children=[
                            make_node("cfg_ed_st_lbl", "Lbl", components=[make_rect("cfg_ed_st_lbl_r"), {"key": "cfg_ed_st_lbl_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 42.0, "PreferredWidth": 42.0}}, make_panel_text("cfg_ed_st_lbl_t", "形式", size=12.5, color=C_TEXT_SUB, h_align="Left")]),
                            make_panel_button("btn_ed_st_0", "BtnStyleBar", "バー (±1)", drive_base_color=True, min_h=28.0, font_size=12.5, managed_fields=["position", "rotation", "scale"]),
                            make_panel_button("btn_ed_st_1", "BtnStyleText", "テキスト行", drive_base_color=True, min_h=28.0, font_size=12.5),
                            make_panel_button("btn_ed_st_2", "BtnStyleBadge", "横並びバッジ", drive_base_color=True, min_h=28.0, font_size=12.5),
                        ],
                    ),
                    # Row 2: Color presets
                    make_node(
                        "cfg_ed_col_row",
                        "ColorRow",
                        components=[make_rect("cfg_ed_col_rect"), {"key": "cfg_ed_col_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 28.0, "PreferredHeight": 28.0}}, {"key": "cfg_ed_col_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4.0, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                        children=[
                            make_node("cfg_ed_col_lbl", "Lbl", components=[make_rect("cfg_ed_col_lbl_r"), {"key": "cfg_ed_col_lbl_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 42.0, "PreferredWidth": 42.0}}, make_panel_text("cfg_ed_col_lbl_t", "色", size=12.5, color=C_TEXT_SUB, h_align="Left")]),
                            *[
                                make_panel_button(
                                    f"btn_ed_col_{i}",
                                    f"BtnColor{i}",
                                    cname,
                                    bg_color=cval,
                                    flex_w=1.3 if i == 0 else 1.0,
                                    min_h=28.0,
                                    font_size=11.5,
                                    drive_text=True,
                                )
                                for i, (cname, cval) in enumerate(COLOR_PRESETS)
                            ],
                        ],
                    ),
                    # Row 3: Size (Small / Medium / Large) + Label ON/OFF
                    make_node(
                        "cfg_ed_sz_row",
                        "SizeLabelRow",
                        components=[make_rect("cfg_ed_sz_rect"), {"key": "cfg_ed_sz_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 28.0, "PreferredHeight": 28.0}}, {"key": "cfg_ed_sz_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 5.0, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                        children=[
                            make_node("cfg_ed_sz_lbl", "Lbl", components=[make_rect("cfg_ed_sz_lbl_r"), {"key": "cfg_ed_sz_lbl_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 42.0, "PreferredWidth": 42.0}}, make_panel_text("cfg_ed_sz_lbl_t", "寸法", size=12.5, color=C_TEXT_SUB, h_align="Left")]),
                            make_panel_button("btn_ed_sz_0", "BtnSizeSm", "小", drive_base_color=True, min_h=28.0, font_size=12.5),
                            make_panel_button("btn_ed_sz_1", "BtnSizeMd", "中", drive_base_color=True, min_h=28.0, font_size=12.5),
                            make_panel_button("btn_ed_sz_2", "BtnSizeLg", "大", drive_base_color=True, min_h=28.0, font_size=12.5),
                            make_panel_button("btn_ed_lbl", "BtnToggleLabel", "ラベル: 表示", drive_base_color=True, drive_text=True, flex_w=1.8, min_h=28.0, font_size=12.5),
                        ],
                    ),
                    # Row 4: Display options (HideEmpty / UseStateColor)
                    make_node(
                        "cfg_ed_opt_row",
                        "OptionsRow",
                        components=[make_rect("cfg_ed_opt_rect"), {"key": "cfg_ed_opt_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 28.0, "PreferredHeight": 28.0}}, {"key": "cfg_ed_opt_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 5.0, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                        children=[
                            make_node("cfg_ed_opt_lbl", "Lbl", components=[make_rect("cfg_ed_opt_lbl_r"), {"key": "cfg_ed_opt_lbl_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 42.0, "PreferredWidth": 42.0}}, make_panel_text("cfg_ed_opt_lbl_t", "動作", size=12.5, color=C_TEXT_SUB, h_align="Left")]),
                            make_panel_button("btn_ed_he", "BtnToggleHideEmpty", "空/0/偽で非表示: OFF", drive_base_color=True, drive_text=True, flex_w=1.0, min_h=28.0, font_size=12.0),
                            make_panel_button("btn_ed_usc", "BtnToggleStateColor", "状態カラー上書き: OFF", drive_base_color=True, drive_text=True, flex_w=1.0, min_h=28.0, font_size=12.0),
                        ],
                    ),
                    # Row 4: Bool True/False wording (shown only when selected stat Type == 2)
                    make_node(
                        "cfg_ed_bool_row",
                        "BoolTextRow",
                        managed_fields=["position", "rotation", "scale"],
                        components=[make_rect("cfg_ed_bl_rect"), {"key": "cfg_ed_bl_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 28.0, "PreferredHeight": 28.0}}, {"key": "cfg_ed_bl_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4.0, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                        children=[
                            make_node("cfg_ed_bt_lbl", "LblT", components=[make_rect("cfg_ed_bt_lbl_r"), {"key": "cfg_ed_bt_lbl_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 34.0, "PreferredWidth": 34.0}}, make_panel_text("cfg_ed_bt_lbl_t", "真:", size=12.0, color=C_TEXT_SUB, h_align="Right")]),
                            make_panel_text_input("inp_bool_true", "InputBoolTrue", "ON", initial_text="ON", flex_w=1.0, min_h=28.0, min_w=64.0),
                            make_node("cfg_ed_bf_lbl", "LblF", components=[make_rect("cfg_ed_bf_lbl_r"), {"key": "cfg_ed_bf_lbl_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 34.0, "PreferredWidth": 34.0}}, make_panel_text("cfg_ed_bf_lbl_t", "偽:", size=12.0, color=C_TEXT_SUB, h_align="Right")]),
                            make_panel_text_input("inp_bool_false", "InputBoolFalse", "(空で非表示)", initial_text="OFF", flex_w=1.0, min_h=28.0, min_w=64.0),
                            make_panel_button("btn_bool_apply", "BtnBoolApply", "反映", bg_color=P_BTN_ON, flex_w=0.0, min_w=48.0, min_h=28.0, font_size=12.0),
                            make_panel_button("btn_bool_hide_f", "BtnBoolHideFalse", "偽非表示", bg_color=P_BTN_NORM, flex_w=0.0, min_w=62.0, min_h=28.0, font_size=11.0),
                        ],
                    ),
                ],
            ),
        ],
    )

    config_panel = make_node(
        "cfg_canvas",
        "ConfigPanel",
        components=[
            {"key": "cfg_canvas_comp", "type": T_CANVAS, "fields": {"Size": [0.92, 0.77], "UnitScale": 1000.0, "PixelScale": 1.0, "AcceptRemoteTouch": True, "IgnoreTouchesFromBehind": True}},
            {"key": "cfg_canvas_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 14.0, "PaddingBottom": 14.0, "PaddingLeft": 14.0, "PaddingRight": 14.0, "Spacing": 10.0, "ForceExpandWidth": True, "ForceExpandHeight": False}},
        ],
        children=[
            make_node("cfg_bg_front", "BackdropFront", components=[make_rect("cfg_bg_front_rect"), {"key": "cfg_bg_front_ign", "type": T_IGNORE_LAYOUT}, make_panel_image("cfg_bg_front_img", P_DARK_BG, sprite_key="sprite_panel_lg", material_key="mat_panel_front", interaction_target=True)]),
            make_node("cfg_bg_rear", "BackdropRear", components=[make_rect("cfg_bg_rear_rect"), {"key": "cfg_bg_rear_ign", "type": T_IGNORE_LAYOUT}, make_panel_image("cfg_bg_rear_img", P_DARK_BG, sprite_key="sprite_panel_lg", material_key="mat_panel_rear", interaction_target=False)]),
            # Top Header Bar
            make_node(
                "cfg_title_row",
                "TitleBar",
                components=[make_rect("cfg_title_rect"), {"key": "cfg_title_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 34.0, "PreferredHeight": 34.0}}, {"key": "cfg_title_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 8.0, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                children=[
                    make_node("cfg_title_slot", "Title", components=[make_rect("cfg_title_txt_rect"), {"key": "cfg_title_txt_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}}, make_panel_text("cfg_title_txt", "デスクトップ HUD 設定", size=20.0, color=C_ACCENT, h_align="Left")]),
                    make_node("cfg_cnt_slot", "Count", components=[make_rect("cfg_cnt_rect"), {"key": "cfg_cnt_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 150.0, "PreferredWidth": 160.0}}, make_panel_text("cfg_cnt_txt", "HUD表示中: 0キャラ", size=14.0, color=C_YELLOW, h_align="Right")]),
                    make_panel_button("btn_pnl_refresh", "BtnRefresh", "更新", bg_color=P_BTN_NORM, flex_w=0.0, min_w=64.0, min_h=34.0, font_size=14.0),
                ],
            ),
            # Center 2-Pane Shared Content Area
            make_node(
                "cfg_panes",
                "Panes",
                components=[make_rect("cfg_panes_rect"), {"key": "cfg_panes_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleHeight": 1.0}}, {"key": "cfg_panes_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 10.0, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                children=[
                    # Left Pane: Character List
                    make_node(
                        "cfg_left_pane",
                        "LeftPane",
                        components=[
                            make_rect("cfg_left_rect"),
                            {"key": "cfg_left_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 0.36}},
                            make_panel_image("cfg_left_bg", P_SEC_BG, sprite_key="sprite_panel_sm", interaction_target=False),
                            {"key": "cfg_left_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 8.0, "PaddingBottom": 8.0, "PaddingLeft": 8.0, "PaddingRight": 8.0, "Spacing": 6.0, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                        ],
                        children=[
                            make_node("pnl_left_hdr", "Header", components=[make_rect("pnl_left_hdr_rect"), {"key": "pnl_left_hdr_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 24.0, "PreferredHeight": 24.0}}, make_panel_text("pnl_left_hdr_txt", "表示キャラ（全員共通・上から順）", size=13.0, color=C_YELLOW, h_align="Left")]),
                            make_scroll_box("pnl_chr_scroll", "ChrScroll", "pnl_chr_list", spacing=5.0, padding=5.0),
                        ],
                    ),
                    # Right Pane: Per-Character Stat Checklist + Per-Stat Customization Editor
                    make_node(
                        "cfg_right_pane",
                        "RightPane",
                        components=[
                            make_rect("cfg_right_rect"),
                            {"key": "cfg_right_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 0.64}},
                            make_panel_image("cfg_right_bg", P_SEC_BG, sprite_key="sprite_panel_sm", interaction_target=False),
                            {"key": "cfg_right_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 8.0, "PaddingBottom": 8.0, "PaddingLeft": 8.0, "PaddingRight": 8.0, "Spacing": 6.0, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                        ],
                        children=[
                            make_node(
                                "pnl_right_hdr",
                                "Header",
                                components=[make_rect("pnl_right_hdr_rect"), {"key": "pnl_right_hdr_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 26.0, "PreferredHeight": 26.0}}, {"key": "pnl_right_hdr_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 5.0, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                                children=[
                                    make_node("pnl_right_title_slot", "Title", components=[make_rect("pnl_right_title_rect"), {"key": "pnl_right_title_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}}, make_panel_text("pnl_right_title_txt", "左からキャラを選択", size=13.5, color=C_ACCENT, h_align="Left")]),
                                    make_panel_button("btn_stat_all_on", "BtnAllOn", "全ON", bg_color=P_BTN_NORM, flex_w=0.0, min_w=50.0, min_h=26.0, font_size=12.0),
                                    make_panel_button("btn_stat_all_off", "BtnAllOff", "全OFF", bg_color=P_BTN_NORM, flex_w=0.0, min_w=54.0, min_h=26.0, font_size=12.0),
                                ],
                            ),
                            make_scroll_box("pnl_stat_scroll", "StatScroll", "pnl_stat_list", spacing=4.0, padding=5.0),
                            stat_editor_section,
                        ],
                    ),
                ],
            ),
            # Bottom Bar 1: Per-User HUD Position Setting (2x2 corner grid + Hide button)
            make_node(
                "cfg_sec_local",
                "LocalPositionSection",
                components=[
                    make_rect("cfg_sec_local_rect"),
                    {"key": "cfg_sec_local_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 74.0, "PreferredHeight": 74.0, "FlexibleHeight": 0.0}},
                    make_panel_image("cfg_sec_local_bg", P_SEC_BG, sprite_key="sprite_panel_sm", interaction_target=False),
                    {"key": "cfg_sec_local_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 6.0, "PaddingBottom": 6.0, "PaddingLeft": 10.0, "PaddingRight": 10.0, "Spacing": 8.0, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                ],
                children=[
                    make_node("cfg_local_lbl_slot", "Label", components=[make_rect("cfg_local_lbl_rect"), {"key": "cfg_local_lbl_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 205.0, "PreferredWidth": 210.0}}, make_panel_text("cfg_local_lbl_txt", "表示位置（ユーザーごと）", size=13.5, color=C_ACCENT, h_align="Left")]),
                    make_node(
                        "cfg_cor_grid",
                        "CornerGrid",
                        components=[
                            make_rect("cfg_cor_grid_rect"),
                            {"key": "cfg_cor_grid_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0, "FlexibleHeight": 0.0}},
                            {"key": "cfg_cor_grid_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 4.0, "ForceExpandWidth": True, "ForceExpandHeight": True}},
                        ],
                        children=[
                            make_node(
                                "cfg_cor_row_top",
                                "RowTop",
                                components=[
                                    make_rect("cfg_cor_rt_rect"),
                                    {"key": "cfg_cor_rt_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 29.0, "PreferredHeight": 29.0, "FlexibleHeight": 0.0}},
                                    {"key": "cfg_cor_rt_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 6.0, "ForceExpandWidth": True, "ForceExpandHeight": True}},
                                ],
                                children=[
                                    make_panel_button("btn_cor_1", "BtnCorner1", corner_names[1], drive_base_color=True, min_h=28.0, font_size=13.5),
                                    make_panel_button("btn_cor_3", "BtnCorner3", corner_names[3], drive_base_color=True, min_h=28.0, font_size=13.5),
                                ],
                            ),
                            make_node(
                                "cfg_cor_row_bot",
                                "RowBottom",
                                components=[
                                    make_rect("cfg_cor_rb_rect"),
                                    {"key": "cfg_cor_rb_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 29.0, "PreferredHeight": 29.0, "FlexibleHeight": 0.0}},
                                    {"key": "cfg_cor_rb_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 6.0, "ForceExpandWidth": True, "ForceExpandHeight": True}},
                                ],
                                children=[
                                    make_panel_button("btn_cor_0", "BtnCorner0", corner_names[0], drive_base_color=True, min_h=28.0, font_size=13.5),
                                    make_panel_button("btn_cor_2", "BtnCorner2", corner_names[2], drive_base_color=True, min_h=28.0, font_size=13.5),
                                ],
                            ),
                        ],
                    ),
                    make_node(
                        "cfg_cor_hide_wrap",
                        "HideWrap",
                        components=[
                            make_rect("cfg_cor_hw_rect"),
                            {"key": "cfg_cor_hw_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 96.0, "PreferredWidth": 96.0, "FlexibleWidth": 0.0, "FlexibleHeight": 0.0}},
                            {"key": "cfg_cor_hw_hlay", "type": T_HLAYOUT, "fields": {"ForceExpandWidth": False, "ForceExpandHeight": True}},
                        ],
                        children=[
                            make_panel_button("btn_cor_4", "BtnCorner4", corner_names[4], drive_base_color=True, flex_w=0.0, min_w=96.0, min_h=62.0, font_size=13.5),
                        ],
                    ),
                ],
            ),
            # Bottom Bar 2: Per-User HUD Scale Setting
            make_node(
                "cfg_sec_scale",
                "LocalScaleSection",
                components=[
                    make_rect("cfg_sec_sc_rect"),
                    {"key": "cfg_sec_sc_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 42.0, "PreferredHeight": 42.0}},
                    make_panel_image("cfg_sec_sc_bg", P_SEC_BG, sprite_key="sprite_panel_sm", interaction_target=False),
                    {"key": "cfg_sec_sc_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 6.0, "PaddingBottom": 6.0, "PaddingLeft": 10.0, "PaddingRight": 10.0, "Spacing": 6.0, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                ],
                children=[
                    make_node("cfg_sc_lbl_slot", "Label", components=[make_rect("cfg_sc_lbl_rect"), {"key": "cfg_sc_lbl_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 205.0, "PreferredWidth": 210.0}}, make_panel_text("cfg_sc_lbl_txt", "表示スケール（ユーザーごと）", size=13.5, color=C_ACCENT, h_align="Left")]),
                    make_panel_button("btn_sc_dec", "BtnScaleDec", "−10%", bg_color=P_BTN_NORM, flex_w=0.0, min_w=64.0, min_h=30.0, font_size=13.0),
                    make_node("cfg_sc_val_slot", "ScaleValue", components=[make_rect("cfg_sc_val_rect"), {"key": "cfg_sc_val_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 62.0, "PreferredWidth": 66.0}}, make_panel_text("cfg_sc_val_txt", "100%", size=14.5, color=C_YELLOW, h_align="Center")]),
                    make_panel_button("btn_sc_inc", "BtnScaleInc", "+10%", bg_color=P_BTN_NORM, flex_w=0.0, min_w=64.0, min_h=30.0, font_size=13.0),
                    make_panel_button("btn_sc_p0", "BtnScale75", "75%", drive_base_color=True, flex_w=1.0, min_h=30.0, font_size=13.0),
                    make_panel_button("btn_sc_p1", "BtnScale100", "100%", drive_base_color=True, flex_w=1.0, min_h=30.0, font_size=13.0),
                    make_panel_button("btn_sc_p2", "BtnScale125", "125%", drive_base_color=True, flex_w=1.0, min_h=30.0, font_size=13.0),
                    make_panel_button("btn_sc_p3", "BtnScale150", "150%", drive_base_color=True, flex_w=1.0, min_h=30.0, font_size=13.0),
                ],
            ),
            # Bottom Bar 3: Per-User Help Overlay Toggle
            make_node(
                "cfg_sec_help",
                "LocalHelpSection",
                components=[
                    make_rect("cfg_sec_help_rect"),
                    {"key": "cfg_sec_help_le", "type": T_LAYOUT_ELEM, "fields": {"MinHeight": 42.0, "PreferredHeight": 42.0, "FlexibleHeight": 0.0}},
                    make_panel_image("cfg_sec_help_bg", P_SEC_BG, sprite_key="sprite_panel_sm", interaction_target=False),
                    {"key": "cfg_sec_help_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 6.0, "PaddingBottom": 6.0, "PaddingLeft": 10.0, "PaddingRight": 10.0, "Spacing": 8.0, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                ],
                children=[
                    make_node("cfg_help_lbl_slot", "Label", components=[make_rect("cfg_help_lbl_rect"), {"key": "cfg_help_lbl_le", "type": T_LAYOUT_ELEM, "fields": {"MinWidth": 205.0, "PreferredWidth": 210.0}}, make_panel_text("cfg_help_lbl_txt", "操作説明（ユーザーごと）", size=13.5, color=C_ACCENT, h_align="Left")]),
                    make_panel_button("btn_help_on", "BtnHelpOn", "表示", drive_base_color=True, flex_w=1.0, min_h=30.0, font_size=13.5),
                    make_panel_button("btn_help_off", "BtnHelpOff", "非表示", drive_base_color=True, flex_w=1.0, min_h=30.0, font_size=13.5),
                ],
            ),
        ],
    )

    # 7. Screen-Locked Multi-Character Vertical HUD
    hud_card_list = make_node(
        "hud_card_list",
        "CardList",
        components=[
            make_rect("hud_card_list_rect"),
            {"key": "hud_card_list_le", "type": T_LAYOUT_ELEM, "fields": {"FlexibleWidth": 1.0}},
            {"key": "hud_card_list_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 6.0, "ForceExpandWidth": True, "ForceExpandHeight": False}},
            {"key": "hud_card_list_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "MinSize"}},
        ],
    )

    hud_dock = make_node(
        "hud_dock",
        "HudDock",
        managed_fields=["position", "rotation"],
        components=[
            make_rect("hud_dock_rect", omit_fields=("AnchorMin", "AnchorMax", "OffsetMin", "OffsetMax", "Pivot")),
            {"key": "hud_dock_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 6.0, "ForceExpandWidth": True, "ForceExpandHeight": False}},
            {"key": "hud_dock_fitter", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "MinSize"}},
        ],
        children=[hud_card_list],
    )

    hud_help_panel = make_node(
        "hud_help_panel",
        "HelpPanel",
        managed_fields=["position", "rotation", "scale"],
        components=[
            make_rect("hud_help_rect", anchor_min=(1.0, 0.0), anchor_max=(1.0, 0.0), pivot=(1.0, 0.0), omit_fields=("OffsetMin", "OffsetMax")),
            make_hud_image("hud_help_bg", [0.04, 0.06, 0.10, 0.46], sprite_key="sprite_sm", interaction_target=False),
            {"key": "hud_help_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 5.0, "PaddingBottom": 5.0, "PaddingLeft": 10.0, "PaddingRight": 10.0, "ForceExpandWidth": False, "ForceExpandHeight": False}},
            {"key": "hud_help_fit", "type": T_FITTER, "fields": {"HorizontalFit": "PreferredSize", "VerticalFit": "PreferredSize"}},
        ],
        children=[
            make_node(
                "hud_help_lbl",
                "Text",
                components=[
                    make_rect("hud_help_txt_rect"),
                    make_hud_text("hud_help_txt", None, size=12.0, h_align="Right", omit_color=True),
                ],
            )
        ],
    )

    hud_focus_catcher = make_node(
        "hud_focus_catcher",
        "FocusCatcher",
        managed_fields=["position", "rotation", "scale"],
        components=[
            make_rect("hud_catcher_rect", anchor_min=(0.5, 0.5), anchor_max=(0.5, 0.5), offset_min=(-16.0, -16.0), offset_max=(16.0, 16.0)),
            make_hud_image("hud_catcher_bg", [0.18, 0.52, 0.72, 0.45], sprite_key="sprite_sm", interaction_target=True),
        ],
    )

    hud_plane = make_node(
        "hud_plane",
        "HudPlane",
        position=[0.0, 0.0, 0.55],
        rotation=[0.0, 0.0, 0.0, 1.0],
        managed_fields=["position", "rotation"],
        components=[
            {"key": "hud_canvas", "type": T_CANVAS, "fields": {"UnitScale": 1.0, "PixelScale": 1.0, "StartingOffset": 30000, "LaserPassThrough": True, "AcceptRemoteTouch": True, "AcceptPhysicalTouch": False, "IgnoreTouchesFromBehind": True}},
            *rto_components,
        ],
        children=[hud_dock, hud_help_panel, hud_focus_catcher],
    )

    hud_anchor = make_node(
        "hud_anchor",
        "HudAnchor",
        managed_fields=[],
        components=[{"key": "pau_hud", "type": T_PAU, "fields": {"PositionAtLocalUser": True, "TargetPositionOffset": [0.0, 0.0, 0.0], "PositionSource": "View", "RotationSource": "View", "RunAfterFinalPoseUpdate": True}}],
        children=[hud_plane],
    )

    return {
        "schemaVersion": "1",
        "ownership": {"key": "trpg_desktop_hud"},
        "limits": {"expandedNodes": 30000},
        **make_node(
            "root",
            "TRPGDesktopHud",
            parent=workspace_parent("desktop_hud"),
            position=[2.18, 1.35, 4.6],
            rotation=[0.0, 0.0, 0.0, 1.0],
            scale=[1.0, 1.0, 1.0],
            components=[
                {"key": "obj_root", "type": T_OBJ_ROOT},
                {"key": "grabbable", "type": T_GRABBABLE, "fields": {"Scalable": False}},
            ],
            children=[assets_node, shared_state_node, local_state_node, bindings_node, drivers_node, templates_node, config_panel, hud_anchor],
        ),
        "tests": [
            {
                "name": "desktop-hud-structure",
                "assertions": [
                    {"target": "$slot:root", "exists": True},
                    {"target": "$slot:cfg_canvas", "exists": True},
                    {"target": "$slot:hud_anchor", "exists": True},
                    {"target": "$slot:hud_plane", "exists": True},
                    {"target": "$slot:hud_card_list", "exists": True},
                    {"target": "$slot:hud_help_panel", "exists": True},
                ],
            }
        ],
    }


def main() -> None:
    write_manifest(OUT_PATH, build_manifest())


if __name__ == "__main__":
    main()
