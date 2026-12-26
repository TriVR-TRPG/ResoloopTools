#!/usr/bin/env python3
"""Shared UIX manifest builders with dark navy aesthetic."""
from __future__ import annotations

import json
from pathlib import Path

WORKSPACE_NAME = "TRPGTools"
WORKSPACE_CONTAINERS = {
    "store": "Store",
    "player_config": "PlayerConfig",
    "panel": "CharacterPanel",
    "character_sheet": "CharacterSheet",
    "initiative": "InitiativeTracker",
    "token": "CharacterToken",
    "desktop_hud": "DesktopHud",
    "tokens": "Tokens",
    "figures": "Figures",
}


def workspace_parent(slug: str) -> str:
    return f"Root/{WORKSPACE_NAME}/{WORKSPACE_CONTAINERS[slug]}"


# Standard sRGB dark-navy palette for TRPG tools
STYLE = {
    "Neutrals.Dark": [0.07, 0.08, 0.11, 1.0],
    "Neutrals.Mid": [0.17, 0.18, 0.21, 1.0],
    "Neutrals.Light": [0.88, 0.88, 0.88, 1.0],
    "Neutrals.Sub": [0.58, 0.62, 0.68, 1.0],
    "Hero.Yellow": [0.97, 0.97, 0.44, 1.0],
    "Hero.Red": [1.0, 0.46, 0.46, 1.0],
    "Hero.Green": [0.35, 0.92, 0.36, 1.0],
    "Hero.Purple": [0.73, 0.39, 0.95, 1.0],
    "Hero.Cyan": [0.38, 0.82, 0.98, 1.0],
    "Hero.Orange": [0.9, 0.62, 0.31, 1.0],
    "Sub.Yellow": [0.28, 0.29, 0.17, 1.0],
    "Sub.Green": [0.14, 0.32, 0.17, 1.0],
    "Sub.Red": [0.36, 0.20, 0.23, 1.0],
    "Sub.Purple": [0.29, 0.18, 0.39, 1.0],
    "Sub.Cyan": [0.16, 0.30, 0.36, 1.0],
    "Sub.Orange": [0.28, 0.22, 0.16, 1.0],
    "Dark.Orange": [0.16, 0.14, 0.14, 1.0],
    "Dark.Cyan": [0.10, 0.16, 0.21, 1.0],
    "Dark.Purple": [0.14, 0.12, 0.21, 1.0],
    "Dark.Red": [0.10, 0.07, 0.09, 1.0],
    "Dark.Green": [0.10, 0.18, 0.14, 1.0],
}

PRESET_PALETTE = [
    ("Cyan", STYLE["Hero.Cyan"]),
    ("Green", STYLE["Hero.Green"]),
    ("Yellow", STYLE["Hero.Yellow"]),
    ("Orange", STYLE["Hero.Orange"]),
    ("Red", STYLE["Hero.Red"]),
    ("Purple", STYLE["Hero.Purple"]),
    ("Light", STYLE["Neutrals.Light"]),
    ("Mid", STYLE["Neutrals.Mid"]),
]

CIRCLE_TEX_URL = "resdb:///cb7ba11c8a391d6c8b4b5c5122684888a6a719179996e88c954a49b6b031a845.png"

TOPBAR_ICON_ASSETS = {
    "icon_edit": {"kind": "texture", "source": "../assets/icons/edit.png"},
    "icon_lock_open": {"kind": "texture", "source": "../assets/icons/lock_open.png"},
    "icon_lock_closed": {"kind": "texture", "source": "../assets/icons/lock_closed.png"},
    "icon_grab_on": {"kind": "texture", "source": "../assets/icons/grab_on.png"},
    "icon_grab_off": {"kind": "texture", "source": "../assets/icons/grab_off.png"},
    "icon_token": {"kind": "texture", "source": "../assets/icons/token.png"},
}

# Component type constants
T_OBJ_ROOT = "[FrooxEngine]FrooxEngine.ObjectRoot"
T_GRABBABLE = "[FrooxEngine]FrooxEngine.Grabbable"
T_DV_SPACE = "[FrooxEngine]FrooxEngine.DynamicVariableSpace"
T_CANVAS = "[FrooxEngine]FrooxEngine.UIX.Canvas"
T_RECT = "[FrooxEngine]FrooxEngine.UIX.RectTransform"
T_IMAGE = "[FrooxEngine]FrooxEngine.UIX.Image"
T_RAW_IMAGE = "[FrooxEngine]FrooxEngine.UIX.RawImage"
T_TEXT = "[FrooxEngine]FrooxEngine.UIX.Text"
T_BUTTON = "[FrooxEngine]FrooxEngine.UIX.Button"
T_MASK = "[FrooxEngine]FrooxEngine.UIX.Mask"
T_SCROLL = "[FrooxEngine]FrooxEngine.UIX.ScrollRect"
T_VLAYOUT = "[FrooxEngine]FrooxEngine.UIX.VerticalLayout"
T_HLAYOUT = "[FrooxEngine]FrooxEngine.UIX.HorizontalLayout"
T_LAYOUT_ELEM = "[FrooxEngine]FrooxEngine.UIX.LayoutElement"
T_FITTER = "[FrooxEngine]FrooxEngine.UIX.ContentSizeFitter"
T_IGNORE_LAYOUT = "[FrooxEngine]FrooxEngine.UIX.IgnoreLayout"
T_TEXT_FIELD = "[FrooxEngine]FrooxEngine.UIX.TextField"
T_TEXT_EDITOR = "[FrooxEngine]FrooxEngine.TextEditor"
T_INT_PARSER = "[FrooxEngine]FrooxEngine.IntTextEditorParser"
T_FLOAT_PARSER = "[FrooxEngine]FrooxEngine.FloatTextEditorParser"
T_UI_MAT = "[FrooxEngine]FrooxEngine.UI_UnlitMaterial"
T_STATIC_TEX = "[FrooxEngine]FrooxEngine.StaticTexture2D"
T_SPRITE = "[FrooxEngine]FrooxEngine.SpriteProvider"
T_FMT = "[FrooxEngine]FrooxEngine.MultiValueTextFormatDriver"
T_MULTI_BOOL = "[FrooxEngine]FrooxEngine.MultiBoolConditionDriver"
T_BTN_TRIG = "[FrooxEngine]FrooxEngine.ButtonDynamicImpulseTrigger"
T_BTN_TOGGLE = "[FrooxEngine]FrooxEngine.ButtonToggle"
T_ASSET_RECV_TEX = "[FrooxEngine]FrooxEngine.UIX.AssetReceiver<[FrooxEngine]FrooxEngine.ITexture2D>"

SLOT_T = "[FrooxEngine]FrooxEngine.Slot"
TEX_PROVIDER_T = "[FrooxEngine]FrooxEngine.IAssetProvider<[FrooxEngine]FrooxEngine.ITexture2D>"
T_REF_EQ_TEX = f"[FrooxEngine]FrooxEngine.ReferenceEqualityDriver<{TEX_PROVIDER_T}>"
SYNC_DICT_STR_SLOT_T = "[FrooxEngine]FrooxEngine.SyncRefDictionary<string,[FrooxEngine]FrooxEngine.Slot>"
T_REF_DICT_STR_SLOT = "[FrooxEngine]FrooxEngine.ReferenceDictionary<string,[FrooxEngine]FrooxEngine.Slot>"


def t_vf(ty: str) -> str:
    return f"[FrooxEngine]FrooxEngine.ValueField<{ty}>"


def t_rf(ty: str) -> str:
    return f"[FrooxEngine]FrooxEngine.ReferenceField<{ty}>"


def t_df(ty: str) -> str:
    return f"[FrooxEngine]FrooxEngine.DynamicField<{ty}>"


def t_dr(ty: str) -> str:
    return f"[FrooxEngine]FrooxEngine.DynamicReference<{ty}>"


def t_dvv(ty: str) -> str:
    return f"[FrooxEngine]FrooxEngine.DynamicValueVariable<{ty}>"


def t_drv(ty: str) -> str:
    return f"[FrooxEngine]FrooxEngine.DynamicReferenceVariable<{ty}>"


def t_dvv_drv(ty: str) -> str:
    return f"[FrooxEngine]FrooxEngine.DynamicValueVariableDriver<{ty}>"


def t_drv_drv(ty: str) -> str:
    return f"[FrooxEngine]FrooxEngine.DynamicReferenceVariableDriver<{ty}>"


def t_val_copy(ty: str) -> str:
    return f"[FrooxEngine]FrooxEngine.ValueCopy<{ty}>"


def t_bool_drv(ty: str) -> str:
    return f"[FrooxEngine]FrooxEngine.BooleanValueDriver<{ty}>"


def t_eq_drv(ty: str) -> str:
    return f"[FrooxEngine]FrooxEngine.ValueEqualityDriver<{ty}>"


def t_btn_set(ty: str) -> str:
    return f"[FrooxEngine]FrooxEngine.ButtonValueSet<{ty}>"


def t_btn_shift(ty: str) -> str:
    return f"[FrooxEngine]FrooxEngine.ButtonValueShift<{ty}>"


def t_vuo(ty: str) -> str:
    return f"[FrooxEngine]FrooxEngine.ValueUserOverride<{ty}>"


def t_ruo(ty: str) -> str:
    return f"[FrooxEngine]FrooxEngine.ReferenceUserOverride<{ty}>"


def build_shared_assets(prefix: str, include_topbar_icons: bool = False) -> dict:
    """Create shared Assets subtree with rounded sprites, front/rear UI_UnlitMaterials, and optional TopBar icon textures."""
    children = [
            {
                "slot": {"key": f"{prefix}_asset_circle_tex", "name": "CircleTex"},
                "components": [
                    {
                        "key": f"{prefix}_circle_tex",
                        "type": T_STATIC_TEX,
                        "fields": {"URL": CIRCLE_TEX_URL, "PreferredProfile": "sRGB", "MipMaps": False},
                    }
                ],
            },
            {
                "slot": {"key": f"{prefix}_asset_sprite_lg", "name": "RoundedSpriteLg"},
                "components": [
                    {
                        "key": f"{prefix}_sprite_lg",
                        "type": T_SPRITE,
                        "fields": {
                            "Texture": f"$component:{prefix}_circle_tex",
                            "Borders": [0.5, 0.5, 0.5, 0.5],
                            "FixedSize": 24.0,
                        },
                    }
                ],
            },
            {
                "slot": {"key": f"{prefix}_asset_sprite_sm", "name": "RoundedSpriteSm"},
                "components": [
                    {
                        "key": f"{prefix}_sprite_sm",
                        "type": T_SPRITE,
                        "fields": {
                            "Texture": f"$component:{prefix}_circle_tex",
                            "Borders": [0.5, 0.5, 0.5, 0.5],
                            "FixedSize": 10.0,
                        },
                    }
                ],
            },
            {
                "slot": {"key": f"{prefix}_asset_mat_front", "name": "FrontBgMaterial"},
                "components": [
                    {
                        "key": f"{prefix}_mat_front",
                        "type": T_UI_MAT,
                        "fields": {
                            "Sidedness": "Front",
                            "ZWrite": "On",
                            "ZTest": "LessOrEqual",
                            "OffsetFactor": 1.0,
                            "OffsetUnits": 100.0,
                            "AlphaClip": True,
                            "AlphaCutoff": 0.01,
                        },
                    }
                ],
            },
            {
                "slot": {"key": f"{prefix}_asset_mat_rear", "name": "RearBgMaterial"},
                "components": [
                    {
                        "key": f"{prefix}_mat_rear",
                        "type": T_UI_MAT,
                        "fields": {
                            "Sidedness": "Back",
                            "ZWrite": "On",
                            "ZTest": "LessOrEqual",
                            "OffsetFactor": 1.0,
                            "OffsetUnits": 100.0,
                            "AlphaClip": True,
                            "AlphaCutoff": 0.01,
                        },
                    }
                ],
            },
        ]
    if include_topbar_icons:
        for icon_key in TOPBAR_ICON_ASSETS:
            children.append(
                {
                    "slot": {"key": f"{prefix}_asset_{icon_key}", "name": f"Tex_{icon_key}"},
                    "components": [
                        {
                            "key": f"{prefix}_tex_{icon_key}",
                            "type": T_STATIC_TEX,
                            "fields": {
                                "URL": f"$asset:{icon_key}",
                                "PreferredProfile": "sRGB",
                                "MipMaps": False,
                            },
                        }
                    ],
                }
            )
    return {
        "slot": {"key": f"{prefix}_assets", "name": "Assets"},
        "children": children,
    }


def build_backdrop_nodes(prefix: str, sprite_key: str, bg_color: list[float] | None = None) -> list[dict]:
    """Build front + reverse-culling rear backdrop slots (IgnoreLayout)."""
    col = bg_color or STYLE["Neutrals.Dark"]
    return [
        {
            "slot": {"key": f"{prefix}_bg_front", "name": "BackdropFront"},
            "components": [
                {"key": f"{prefix}_bg_front_rect", "type": T_RECT},
                {"key": f"{prefix}_bg_front_ign", "type": T_IGNORE_LAYOUT},
                {
                    "key": f"{prefix}_bg_front_img",
                    "type": T_IMAGE,
                    "fields": {
                        "Sprite": f"$component:{sprite_key}",
                        "Material": f"$component:{prefix}_mat_front",
                        "NineSliceSizing": "FixedSize",
                        "Tint": col,
                        "InteractionTarget": True,
                    },
                },
            ],
            "children": [
                {
                    "slot": {"key": f"{prefix}_bg_rear", "name": "BackdropRear"},
                    "components": [
                        {"key": f"{prefix}_bg_rear_rect", "type": T_RECT},
                        {"key": f"{prefix}_bg_rear_ign", "type": T_IGNORE_LAYOUT},
                        {
                            "key": f"{prefix}_bg_rear_img",
                            "type": T_IMAGE,
                            "fields": {
                                "Sprite": f"$component:{sprite_key}",
                                "Material": f"$component:{prefix}_mat_rear",
                                "NineSliceSizing": "FixedSize",
                                "Tint": col,
                                "InteractionTarget": False,
                            },
                        },
                    ],
                }
            ],
        }
    ]


def layout_elem(key: str, **kwargs) -> dict:
    return {"key": key, "type": T_LAYOUT_ELEM, "fields": kwargs}


def rect_comp(key: str, **kwargs) -> dict:
    c: dict = {"key": key, "type": T_RECT}
    if kwargs:
        c["fields"] = kwargs
    return c


def text_slot(
    key: str,
    name: str,
    content: str = "",
    size: float = 18.0,
    color: list[float] | None = None,
    h_align: str = "Left",
    v_align: str = "Middle",
    layout: dict | None = None,
    rect_fields: dict | None = None,
    clip: bool = False,
) -> dict:
    t_fields: dict = {
        "Size": size,
        "Color": color or STYLE["Neutrals.Light"],
        "HorizontalAlign": h_align,
        "VerticalAlign": v_align,
        "ParseRichText": True,
        "InteractionTarget": False,
        "HorizontalAutoSize": True,
        "VerticalAutoSize": True,
        "AutoSizeMin": 6.0,
        "AutoSizeMax": size,
        "Content": content,
    }
    t_comp: dict = {"key": f"{key}_txt", "type": T_TEXT, "fields": t_fields}
    if clip:
        comps: list[dict] = [
            rect_comp(f"{key}_rect"),
            {"key": f"{key}_clip_img", "type": T_IMAGE, "fields": {"Tint": [1.0, 1.0, 1.0, 1.0], "InteractionTarget": False}},
            {"key": f"{key}_clip_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": False}},
        ]
        if layout:
            comps.append(layout_elem(f"{key}_le", **layout))
        return {
            "slot": {"key": key, "name": name},
            "components": comps,
            "children": [
                {
                    "slot": {"key": f"{key}_txt_slot", "name": "Text"},
                    "components": [rect_comp(f"{key}_txt_rect", **(rect_fields or {})), t_comp],
                }
            ],
        }
    comps = [rect_comp(f"{key}_rect", **(rect_fields or {})), t_comp]
    if layout:
        comps.append(layout_elem(f"{key}_le", **layout))
    return {"slot": {"key": key, "name": name}, "components": comps}


def make_color_driver(
    img_key: str,
    bg_color: list[float] | None = None,
    highlight_delta: list[float] | None = None,
    press_delta: list[float] | None = None,
    explicit_bright: bool = False,
) -> dict:
    """Build a UIX InteractionElement.ColorDriver entry driving Image.Tint on hover/press.

    Uses Additive mode against Button.BaseColor by default so both static buttons and
    dynamically recolored buttons (driving Button.BaseColor) respond cleanly to hover/press.
    For very bright swatches (e.g. white/yellow), falls back to Explicit mode so hover is visible.
    """
    if explicit_bright and bg_color is not None:
        r, g, b, a = bg_color
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        if lum > 0.65:
            hi = [max(0.0, r * 0.82), max(0.0, g * 0.82), max(0.0, b * 0.82), a]
            pr = [max(0.0, r * 0.65), max(0.0, g * 0.65), max(0.0, b * 0.65), a]
        else:
            hi = [min(1.0, r + 0.16), min(1.0, g + 0.16), min(1.0, b + 0.16), a]
            pr = [min(1.0, r + 0.28), min(1.0, g + 0.28), min(1.0, b + 0.28), a]
        return {
            "ColorDrive": f"$member:{img_key}.Tint",
            "TintColorMode": "Explicit",
            "NormalColor": [r, g, b, a],
            "HighlightColor": hi,
            "PressColor": pr,
            "DisabledColor": [r * 0.45, g * 0.45, b * 0.45, a],
        }
    return {
        "ColorDrive": f"$member:{img_key}.Tint",
        "TintColorMode": "Additive",
        "NormalColor": [0.0, 0.0, 0.0, 0.0],
        "HighlightColor": highlight_delta or [0.12, 0.14, 0.17, 0.0],
        "PressColor": press_delta or [0.22, 0.24, 0.28, 0.0],
        "DisabledColor": bg_color if bg_color is not None else [0.12, 0.13, 0.16, 1.0],
    }


def button_slot(
    key: str,
    name: str,
    label: str,
    sprite_key: str,
    bg_color: list[float],
    text_color: list[float] | None = None,
    text_size: float = 17.0,
    layout: dict | None = None,
    extra_comps: list[dict] | None = None,
    explicit_bright: bool = False,
    pass_through_v: bool = False,
    pass_through_h: bool = False,
) -> dict:
    btn_base = [1.0, 1.0, 1.0, 1.0] if explicit_bright else bg_color
    btn_fields: dict = {
        "BaseColor": btn_base,
        "ColorDrivers": [make_color_driver(f"{key}_img", bg_color=bg_color, explicit_bright=explicit_bright)],
    }
    if pass_through_v:
        btn_fields["PassThroughVerticalMovement"] = True
    if pass_through_h:
        btn_fields["PassThroughHorizontalMovement"] = True
    comps: list[dict] = [
        rect_comp(f"{key}_rect"),
        {
            "key": f"{key}_btn",
            "type": T_BUTTON,
            "fields": btn_fields,
        },
        {
            "key": f"{key}_img",
            "type": T_IMAGE,
            "fields": {
                "Sprite": f"$component:{sprite_key}",
                "NineSliceSizing": "FixedSize",
                "InteractionTarget": True,
            },
        },
    ]
    if layout:
        comps.append(layout_elem(f"{key}_le", **layout))
    if extra_comps:
        comps.extend(extra_comps)
    children = [
        text_slot(
            f"{key}_lbl",
            "Label",
            content=label,
            size=text_size,
            color=text_color or STYLE["Neutrals.Light"],
            h_align="Center",
            v_align="Middle",
            rect_fields={"OffsetMin": [4, 2], "OffsetMax": [-4, -2]},
        )
    ]
    return {"slot": {"key": key, "name": name}, "components": comps, "children": children}


def icon_button_slot(
    key: str,
    name: str,
    sprite_key: str,
    bg_color: list[float],
    icon_tex_key: str | None = None,
    icon_tint: list[float] | None = None,
    dual_icons: tuple[tuple[str, list[float], bool], tuple[str, list[float], bool]] | None = None,
    icon_pad: float = 6.0,
    layout: dict | None = None,
    extra_comps: list[dict] | None = None,
) -> dict:
    """Build a square icon-only UIX Button with hover ColorDrivers and single or dual-state RawImage icons."""
    comps: list[dict] = [
        rect_comp(f"{key}_rect"),
        {
            "key": f"{key}_btn",
            "type": T_BUTTON,
            "fields": {
                "BaseColor": bg_color,
                "ColorDrivers": [make_color_driver(f"{key}_img", bg_color=bg_color)],
            },
        },
        {
            "key": f"{key}_img",
            "type": T_IMAGE,
            "fields": {
                "Sprite": f"$component:{sprite_key}",
                "NineSliceSizing": "FixedSize",
                "InteractionTarget": True,
            },
        },
    ]
    if layout:
        comps.append(layout_elem(f"{key}_le", **layout))
    if extra_comps:
        comps.extend(extra_comps)

    pad_rect = {"OffsetMin": [icon_pad, icon_pad], "OffsetMax": [-icon_pad, -icon_pad]}
    children: list[dict] = []
    if dual_icons is not None:
        (on_tex, on_tint, on_init), (off_tex, off_tint, off_init) = dual_icons
        children.append(
            {
                "slot": {"key": f"{key}_ico_on", "name": "IconOn"},
                "components": [
                    rect_comp(f"{key}_ico_on_rect", **pad_rect),
                    {
                        "key": f"{key}_ico_on_raw",
                        "type": T_RAW_IMAGE,
                        "fields": {
                            "Texture": f"$component:{on_tex}",
                            "Tint": on_tint,
                            "PreserveAspect": True,
                            "InteractionTarget": False,
                            "Enabled": on_init,
                        },
                    },
                ],
            }
        )
        children.append(
            {
                "slot": {"key": f"{key}_ico_off", "name": "IconOff"},
                "components": [
                    rect_comp(f"{key}_ico_off_rect", **pad_rect),
                    {
                        "key": f"{key}_ico_off_raw",
                        "type": T_RAW_IMAGE,
                        "fields": {
                            "Texture": f"$component:{off_tex}",
                            "Tint": off_tint,
                            "PreserveAspect": True,
                            "InteractionTarget": False,
                            "Enabled": off_init,
                        },
                    },
                ],
            }
        )
    elif icon_tex_key is not None:
        children.append(
            {
                "slot": {"key": f"{key}_ico", "name": "Icon"},
                "components": [
                    rect_comp(f"{key}_ico_rect", **pad_rect),
                    {
                        "key": f"{key}_ico_raw",
                        "type": T_RAW_IMAGE,
                        "fields": {
                            "Texture": f"$component:{icon_tex_key}",
                            "Tint": icon_tint or STYLE["Neutrals.Light"],
                            "PreserveAspect": True,
                            "InteractionTarget": False,
                        },
                    },
                ],
            }
        )
    return {"slot": {"key": key, "name": name}, "components": comps, "children": children}


def text_input_slot(
    key: str,
    name: str,
    sprite_key: str,
    placeholder: str = "",
    initial_text: str = "",
    text_size: float = 17.0,
    text_color: list[float] | None = None,
    bg_color: list[float] | None = None,
    layout: dict | None = None,
    multiline: bool = False,
    extra_comps: list[dict] | None = None,
) -> dict:
    """Editable UIX TextField + TextEditor + Button + self-Mask so text clips cleanly and never gets occluded."""
    col = bg_color or STYLE["Neutrals.Mid"]
    # Single-line inputs auto-shrink to fit within bounds (with self-Mask as hard safety net).
    # Multiline inputs wrap naturally and shrink gently down to AutoSizeMin before clipping.
    t_fields: dict = {
        "Size": text_size,
        "Color": text_color or STYLE["Neutrals.Light"],
        "HorizontalAlign": "Left",
        "VerticalAlign": "Top" if multiline else "Middle",
        "ParseRichText": False,
        "InteractionTarget": False,
        "HorizontalAutoSize": not multiline,
        "VerticalAutoSize": True,
        "AutoSizeMin": 10.0 if multiline else 6.0,
        "AutoSizeMax": text_size,
    }
    if placeholder:
        t_fields["NullContent"] = f"<color=#6E7785>{placeholder}</color>"
    txt_comp: dict = {"key": f"{key}_txt", "type": T_TEXT, "fields": t_fields}
    if initial_text or not placeholder:
        txt_comp["initialFields"] = {"Content": initial_text}

    pad_y = 4 if multiline else 2
    txt_node = {
        "slot": {"key": f"{key}_txt_slot", "name": "Text"},
        "components": [
            rect_comp(f"{key}_txt_rect", OffsetMin=[8, pad_y], OffsetMax=[-8, -pad_y]),
            txt_comp,
        ],
    }

    comps: list[dict] = [
        rect_comp(f"{key}_rect"),
        {
            "key": f"{key}_btn",
            "type": T_BUTTON,
            "fields": {
                "ClearFocusOnPress": False,
                "BaseColor": col,
                "ColorDrivers": [
                    make_color_driver(
                        f"{key}_img",
                        highlight_delta=[0.07, 0.08, 0.11, 0.0],
                        press_delta=[0.13, 0.15, 0.19, 0.0],
                    )
                ],
            },
        },
        {
            "key": f"{key}_img",
            "type": T_IMAGE,
            "fields": {
                "Sprite": f"$component:{sprite_key}",
                "NineSliceSizing": "FixedSize",
                "InteractionTarget": True,
            },
        },
        {
            "key": f"{key}_mask",
            "type": T_MASK,
            "fields": {"ShowMaskGraphic": True},
        },
        {
            "key": f"{key}_editor",
            "type": T_TEXT_EDITOR,
            "fields": {
                "Text": f"$component:{key}_txt",
                "Undo": True,
                "FinishHandling": "NullOnWhitespace",
            },
        },
        {
            "key": f"{key}_field",
            "type": T_TEXT_FIELD,
            "fields": {"Editor": f"$component:{key}_editor"},
        },
    ]
    if layout:
        comps.append(layout_elem(f"{key}_le", **layout))
    if extra_comps:
        comps.extend(extra_comps)

    return {
        "slot": {"key": key, "name": name},
        "components": comps,
        "children": [txt_node],
    }


def scrollable_text_input_slot(
    key: str,
    name: str,
    sprite_key: str,
    placeholder: str = "",
    text_size: float = 16.0,
    bg_color: list[float] | None = None,
    layout: dict | None = None,
    min_scroll_h: float = 480.0,
    extra_comps: list[dict] | None = None,
) -> dict:
    """Scrollable + clipped multiline TextField for long memos (keeps {key}_txt/{key}_btn/{key}_img/{key}_field keys)."""
    col = bg_color or STYLE["Neutrals.Mid"]
    t_fields: dict = {
        "Size": text_size,
        "Color": STYLE["Neutrals.Light"],
        "HorizontalAlign": "Left",
        "VerticalAlign": "Top",
        "ParseRichText": False,
        "InteractionTarget": False,
    }
    if placeholder:
        t_fields["NullContent"] = f"<color=#6E7785>{placeholder}</color>"

    input_comps: list[dict] = [
        rect_comp(f"{key}_rect"),
        {
            "key": f"{key}_btn",
            "type": T_BUTTON,
            "fields": {
                "ClearFocusOnPress": False,
                "BaseColor": col,
                "ColorDrivers": [
                    make_color_driver(
                        f"{key}_img",
                        highlight_delta=[0.06, 0.07, 0.10, 0.0],
                        press_delta=[0.11, 0.13, 0.17, 0.0],
                    )
                ],
            },
        },
        {
            "key": f"{key}_img",
            "type": T_IMAGE,
            "fields": {
                "Sprite": f"$component:{sprite_key}",
                "NineSliceSizing": "FixedSize",
                "InteractionTarget": True,
            },
        },
        {
            "key": f"{key}_editor",
            "type": T_TEXT_EDITOR,
            "fields": {
                "Text": f"$component:{key}_txt",
                "Undo": True,
                "FinishHandling": "NullOnWhitespace",
            },
        },
        {
            "key": f"{key}_field",
            "type": T_TEXT_FIELD,
            "fields": {"Editor": f"$component:{key}_editor"},
        },
        {
            "key": f"{key}_vlay",
            "type": T_VLAYOUT,
            "fields": {
                "PaddingTop": 8,
                "PaddingBottom": 12,
                "PaddingLeft": 10,
                "PaddingRight": 10,
                "ForceExpandWidth": True,
                "ForceExpandHeight": False,
            },
        },
        {"key": f"{key}_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "PreferredSize"}},
    ]
    if extra_comps:
        input_comps.extend(extra_comps)

    vp_comps: list[dict] = [
        rect_comp(f"{key}_vp_rect"),
        {
            "key": f"{key}_vp_img",
            "type": T_IMAGE,
            "fields": {
                "Sprite": f"$component:{sprite_key}",
                "NineSliceSizing": "FixedSize",
                "Tint": STYLE["Neutrals.Dark"],
                "InteractionTarget": True,
            },
        },
        {"key": f"{key}_vp_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
    ]
    if layout:
        vp_comps.append(layout_elem(f"{key}_vp_le", **layout))

    txt_comp: dict = {"key": f"{key}_txt", "type": T_TEXT, "fields": t_fields}
    if not placeholder:
        txt_comp["initialFields"] = {"Content": ""}

    return {
        "slot": {"key": f"{key}_vp", "name": f"{name}Viewport"},
        "components": vp_comps,
        "children": [
            {
                "slot": {"key": f"{key}_sc", "name": f"{name}Scroll"},
                "components": [
                    rect_comp(f"{key}_sc_rect", AnchorMin=[0, 1], AnchorMax=[1, 1], Pivot=[0.5, 1]),
                    {"key": f"{key}_sc_img", "type": T_IMAGE, "fields": {"Tint": [0.0, 0.0, 0.0, 0.0], "InteractionTarget": True}},
                    {"key": f"{key}_scroll", "type": T_SCROLL, "fields": {"ViewportOverride": f"$component:{key}_vp_rect"}},
                    {"key": f"{key}_sc_vlay", "type": T_VLAYOUT, "fields": {"ForceExpandWidth": True, "ForceExpandHeight": False}},
                    {"key": f"{key}_sc_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "PreferredSize"}},
                ],
                "children": [
                    {
                        "slot": {"key": key, "name": name},
                        "components": input_comps,
                        "children": [
                            {
                                "slot": {"key": f"{key}_txt_slot", "name": "Text"},
                                "components": [
                                    rect_comp(f"{key}_txt_rect"),
                                    layout_elem(f"{key}_txt_le", MinHeight=min_scroll_h),
                                    txt_comp,
                                ],
                            }
                        ],
                    }
                ],
            }
        ],
    }


def numeric_input_slot(
    key: str,
    name: str,
    val_ty: str,
    sprite_key: str,
    initial_val=0,
    text_size: float = 16.0,
    text_color: list[float] | None = None,
    bg_color: list[float] | None = None,
    layout: dict | None = None,
    extra_comps: list[dict] | None = None,
) -> dict:
    """Editable numeric UIX TextField backed by IntTextEditorParser / FloatTextEditorParser.

    Uses AutoSize without an extra UIX.Mask to avoid excessive nested Mask chunks per stat row,
    and sets TextEditor.Undo=False so remote ParsedValue updates do not pollute users' Undo stacks.
    """
    col = bg_color or STYLE["Neutrals.Dark"]
    parser_t = T_INT_PARSER if val_ty == "int" else T_FLOAT_PARSER
    t_fields: dict = {
        "Size": text_size,
        "Color": text_color or STYLE["Hero.Cyan"],
        "HorizontalAlign": "Center",
        "VerticalAlign": "Middle",
        "HorizontalAutoSize": True,
        "VerticalAutoSize": True,
        "AutoSizeMin": 8.0,
        "AutoSizeMax": text_size,
        "ParseRichText": False,
        "InteractionTarget": False,
    }
    txt_node = {
        "slot": {"key": f"{key}_txt_slot", "name": "Text"},
        "components": [
            rect_comp(f"{key}_txt_rect", OffsetMin=[4, 2], OffsetMax=[-4, -2]),
            {
                "key": f"{key}_txt",
                "type": T_TEXT,
                "fields": t_fields,
                "initialFields": {"Content": str(initial_val)},
            },
        ],
    }
    parser_fields: dict = {
        "ParseContinuously": False,
        "UpdateStringFromValue": True,
    }
    if val_ty == "float":
        parser_fields["DecimalPlaces"] = 3
        parser_fields["StringFormat"] = "0.###"
    comps: list[dict] = [
        rect_comp(f"{key}_rect"),
        {
            "key": f"{key}_btn",
            "type": T_BUTTON,
            "fields": {
                "ClearFocusOnPress": False,
                "BaseColor": col,
                "ColorDrivers": [
                    make_color_driver(
                        f"{key}_img",
                        bg_color=col,
                        highlight_delta=[0.08, 0.10, 0.14, 0.0],
                        press_delta=[0.14, 0.17, 0.22, 0.0],
                    )
                ],
            },
        },
        {
            "key": f"{key}_img",
            "type": T_IMAGE,
            "fields": {
                "Sprite": f"$component:{sprite_key}",
                "NineSliceSizing": "FixedSize",
                "InteractionTarget": True,
            },
        },
        {
            "key": f"{key}_editor",
            "type": T_TEXT_EDITOR,
            "fields": {
                "Text": f"$component:{key}_txt",
                "Undo": False,
                "FinishHandling": "LeaveAsIs",
            },
        },
        {
            "key": f"{key}_field",
            "type": T_TEXT_FIELD,
            "fields": {"Editor": f"$component:{key}_editor"},
        },
        {
            "key": f"{key}_parser",
            "type": parser_t,
            "fields": parser_fields,
            "initialFields": {"ParsedValue": initial_val},
        },
    ]
    if layout:
        comps.append(layout_elem(f"{key}_le", **layout))
    if extra_comps:
        comps.extend(extra_comps)

    return {
        "slot": {"key": key, "name": name},
        "components": comps,
        "children": [txt_node],
    }


def scroll_box(
    key: str,
    name: str,
    content_key: str,
    spacing: float = 8.0,
    padding: float = 8.0,
    layout: dict | None = None,
    bg_color: list[float] | None = None,
    sprite_key: str | None = None,
) -> dict:
    """Viewport (Image + Mask) -> Content (RectTransform + ScrollRect + VerticalLayout + ContentSizeFitter)."""
    vp_img_fields: dict = {"Tint": bg_color or [0.05, 0.06, 0.09, 0.9], "InteractionTarget": True}
    if sprite_key:
        vp_img_fields["Sprite"] = f"$component:{sprite_key}"
        vp_img_fields["NineSliceSizing"] = "FixedSize"
    vp_comps: list[dict] = [
        rect_comp(f"{key}_vp_rect"),
        {"key": f"{key}_vp_img", "type": T_IMAGE, "fields": vp_img_fields},
        {"key": f"{key}_vp_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
    ]
    if layout:
        vp_comps.append(layout_elem(f"{key}_vp_le", **layout))

    content_node: dict = {
        "slot": {"key": content_key, "name": "Content"},
        "components": [
            rect_comp(f"{content_key}_rect", AnchorMin=[0, 1], AnchorMax=[1, 1], Pivot=[0.5, 1]),
            {
                "key": f"{content_key}_scroll",
                "type": T_SCROLL,
                "fields": {"ViewportOverride": f"$component:{key}_vp_rect"},
            },
            {
                "key": f"{content_key}_vlay",
                "type": T_VLAYOUT,
                "fields": {
                    "PaddingTop": padding,
                    "PaddingBottom": padding + 8.0,
                    "PaddingLeft": padding,
                    "PaddingRight": padding,
                    "Spacing": spacing,
                    "ForceExpandWidth": True,
                    "ForceExpandHeight": False,
                },
            },
            {
                "key": f"{content_key}_fit",
                "type": T_FITTER,
                "fields": {"HorizontalFit": "Disabled", "VerticalFit": "PreferredSize"},
            },
        ],
    }

    return {"slot": {"key": key, "name": name}, "components": vp_comps, "children": [content_node]}


_DRIVER_TARGET_MEMBERS = frozenset({
    "Target",
    "TargetField",
    "Text",
    "TargetValue",
    "DrivenField",
    "ColorDrive",
    "TintColorDrive",
    "TargetColor",
})
_DRIVER_SOURCE_MEMBERS = frozenset({"Source", "Sources", "A", "B", "Condition", "Value", "Reference"})


def _demote_driven_fields_to_initial(out_path: Path, manifest: dict) -> int:
    """Move fields driven by component drivers or Flux `drive` bindings from `fields` to `initialFields`.

    Runtime-driven fields inevitably diverge from their static declaration after Resonite
    evaluates drivers or ProtoFlux, causing spurious mutations on subsequent `resoloop apply`.
    Declaring them as `initialFields` preserves initial creation values while letting re-apply
    converge with zero no-op drift.
    """
    driven: set[tuple[str, str]] = set()

    def _add_member_ref(ref: object) -> None:
        if isinstance(ref, str) and ref.startswith("$member:"):
            body = ref[len("$member:"):]
            dot = body.rfind(".")
            if dot > 0:
                driven.add((body[:dot], body[dot + 1:]))

    def _scan_drivers(node: dict) -> None:
        for comp in node.get("components") or []:
            ctype = comp.get("type") or ""
            is_driver_type = any(tok in ctype for tok in ("Driver", "Copy", "DynamicField", "ValueUserOverride"))
            for field_map in (comp.get("fields") or {}, comp.get("initialFields") or {}):
                for fname, val in field_map.items():
                    if isinstance(val, str) and val.startswith("$member:"):
                        if fname in _DRIVER_TARGET_MEMBERS or (is_driver_type and fname not in _DRIVER_SOURCE_MEMBERS):
                            _add_member_ref(val)
                    elif isinstance(val, list):
                        for elem in val:
                            if isinstance(elem, dict):
                                for ef, ev in elem.items():
                                    if ef in _DRIVER_TARGET_MEMBERS:
                                        _add_member_ref(ev)
        for ch in node.get("children") or []:
            _scan_drivers(ch)

    _scan_drivers(manifest)

    # Also inspect matching flux/*.flux.json manifests for `mode: "drive"` bindings.
    flux_dir = out_path.parent.parent / "flux"
    stem = out_path.stem
    if flux_dir.is_dir():
        flux_files = list(flux_dir.glob(f"{stem}.flux.json")) + list(flux_dir.glob(f"{stem}-*.flux.json"))
        for fpath in sorted(set(flux_files)):
            try:
                fdoc = json.loads(fpath.read_text(encoding="utf-8"))
            except Exception:
                continue
            for mod in fdoc.get("modules") or []:
                for binding in (mod.get("bindings") or {}).values():
                    if isinstance(binding, dict) and binding.get("mode") == "drive":
                        _add_member_ref(binding.get("target"))

    moved = 0

    def _apply_demotion(node: dict) -> None:
        nonlocal moved
        for comp in node.get("components") or []:
            ckey = comp.get("key")
            fields = comp.get("fields")
            if not ckey or not isinstance(fields, dict):
                continue
            to_move = [fname for fname in list(fields.keys()) if (ckey, fname) in driven]
            if not to_move:
                continue
            initial = comp.setdefault("initialFields", {})
            for fname in to_move:
                if fname not in initial:
                    initial[fname] = fields.pop(fname)
                else:
                    fields.pop(fname)
                moved += 1
            if not fields:
                del comp["fields"]
        for ch in node.get("children") or []:
            _apply_demotion(ch)

    _apply_demotion(manifest)
    return moved


def write_manifest(out_path: Path, manifest: dict) -> None:
    """Serialize manifest JSON and print slot/component counts."""
    moved = _demote_driven_fields_to_initial(out_path, manifest)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def _count(node: dict) -> tuple[int, int]:
        s = 1
        c = len(node.get("components") or [])
        for ch in node.get("children") or []:
            cs, cc = _count(ch)
            s += cs
            c += cc
        return s, c

    slots, comps = _count(manifest)
    suffix = f", {moved} driven fields -> initialFields" if moved else ""
    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes, {slots} slots, {comps} components{suffix})")
