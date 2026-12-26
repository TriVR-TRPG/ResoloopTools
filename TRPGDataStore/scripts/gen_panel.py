#!/usr/bin/env python3
"""Generate content/panel.json for TRPGCharacterPanel (Shared 2-Pane View)."""
from __future__ import annotations

from pathlib import Path
from chr_detail_builders import (
    build_right_pane,
    build_state_slot,
    build_templates_slot,
    build_topbar_icon_buttons,
)
from uix_helpers import (
    STYLE,
    TOPBAR_ICON_ASSETS,
    T_BTN_TRIG,
    T_CANVAS,
    T_DV_SPACE,
    T_GRABBABLE,
    T_HLAYOUT,
    T_IMAGE,
    T_OBJ_ROOT,
    T_VLAYOUT,
    build_backdrop_nodes,
    build_shared_assets,
    button_slot,
    layout_elem,
    rect_comp,
    scroll_box,
    text_slot,
    workspace_parent,
    write_manifest,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT_DIR / "content" / "panel.json"


def build_manifest() -> dict:
    state_slot = build_state_slot()

    top_bar = {
        "slot": {"key": "pnl_top_bar", "name": "TopBar"},
        "components": [
            rect_comp("top_rect"),
            layout_elem("top_le", MinHeight=48, PreferredHeight=48),
            {"key": "top_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.10, 0.12, 0.17, 1.0], "InteractionTarget": False}},
            {"key": "top_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 6, "PaddingBottom": 6, "PaddingLeft": 12, "PaddingRight": 10, "Spacing": 8, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [
            {
                "slot": {"key": "top_accent", "name": "Accent"},
                "components": [rect_comp("top_acc_rect"), layout_elem("top_acc_le", MinWidth=6, PreferredWidth=6), {"key": "top_acc_img", "type": T_IMAGE, "fields": {"Tint": STYLE["Hero.Cyan"], "InteractionTarget": False}}],
            },
            text_slot("top_title", "Title", content="TRPG キャラクター管理", size=22.0, color=STYLE["Neutrals.Light"], layout={"MinWidth": 260, "FlexibleWidth": 1.0}),
            text_slot("top_rev", "RevLabel", content="Rev.0", size=14.0, color=STYLE["Neutrals.Sub"], h_align="Right", layout={"MinWidth": 64, "PreferredWidth": 64}),
            button_slot(
                "top_btn_addgrp",
                "BtnAddGroup",
                "+ グループ",
                "pnl_sprite_sm",
                STYLE["Sub.Cyan"],
                text_color=STYLE["Hero.Cyan"],
                text_size=15.0,
                layout={"MinWidth": 104, "PreferredWidth": 104},
                extra_comps=[
                    {"key": "top_addgrp_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Act.AddGroup", "ExcludeDisabled": False}},
                ],
            ),
            button_slot(
                "top_btn_ref",
                "BtnRefresh",
                "更新",
                "pnl_sprite_sm",
                STYLE["Neutrals.Mid"],
                text_size=15.0,
                layout={"MinWidth": 58, "PreferredWidth": 58},
                extra_comps=[{"key": "top_ref_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.Refresh", "ExcludeDisabled": False}}],
            ),
            *build_topbar_icon_buttons(),
        ],
    }

    left_pane = scroll_box(
        "pnl_left_pane",
        "LeftPane",
        "pnl_group_container",
        spacing=10.0,
        padding=8.0,
        layout={"MinWidth": 340, "PreferredWidth": 345},
        bg_color=[0.09, 0.10, 0.14, 1.0],
        sprite_key="pnl_sprite_sm",
    )

    body = {
        "slot": {"key": "pnl_body", "name": "Body"},
        "components": [
            rect_comp("body_rect"),
            layout_elem("body_le", FlexibleHeight=1.0),
            {"key": "body_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 10, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [left_pane, build_right_pane()],
    }

    canvas = {
        "slot": {"key": "pnl_canvas", "name": "Canvas"},
        "components": [
            {"key": "pnl_canvas_comp", "type": T_CANVAS, "fields": {"Size": [1.10, 0.84], "UnitScale": 1000.0, "PixelScale": 1.0, "AcceptRemoteTouch": True, "IgnoreTouchesFromBehind": True}},
            {"key": "pnl_canvas_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 14, "PaddingBottom": 14, "PaddingLeft": 14, "PaddingRight": 14, "Spacing": 10, "ForceExpandWidth": True, "ForceExpandHeight": False}},
        ],
        "children": [
            *build_backdrop_nodes("pnl", "pnl_sprite_lg", STYLE["Neutrals.Dark"]),
            top_bar,
            body,
        ],
    }

    return {
        "schemaVersion": "1",
        "ownership": {"key": "trpg_character_panel"},
        "limits": {"expandedNodes": 80000},
        "assets": TOPBAR_ICON_ASSETS,
        "slot": {
            "key": "pnl_root",
            "name": "TRPGCharacterPanel",
            "parent": workspace_parent("panel"),
            "position": [-0.85, 1.35, 4.6],
            "rotation": [0.0, 0.0, 0.0, 1.0],
            "scale": [1.0, 1.0, 1.0],
        },
        "components": [
            {"key": "pnl_obj_root", "type": T_OBJ_ROOT},
            {"key": "pnl_grabbable", "type": T_GRABBABLE, "fields": {"Scalable": True}},
            {"key": "pnl_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Panel", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
        ],
        "children": [
            build_shared_assets("pnl", include_topbar_icons=True),
            state_slot,
            canvas,
            {"slot": {"key": "pnl_icrop_host", "name": "IconCropHost", "position": [0.0, 0.0, -0.28], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]}},
            build_templates_slot(),
            {"slot": {"key": "pnl_flux", "name": "Flux"}},
        ],
        "tests": [
            {
                "name": "panel-structure",
                "assertions": [
                    {"target": "$slot:pnl_root", "exists": True},
                    {"target": "$slot:pnl_canvas", "exists": True},
                    {"target": "$slot:pnl_group_container", "exists": True},
                    {"target": "$slot:pnl_stat_container", "exists": True},
                    {"target": "$member:pnl_mat_front.ZWrite", "expected": "On"},
                    {"target": "$member:pnl_mat_rear.Sidedness", "expected": "Back"},
                ],
            }
        ],
    }


def main():
    write_manifest(OUT_PATH, build_manifest())


if __name__ == "__main__":
    main()
