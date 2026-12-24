#!/usr/bin/env python3
"""Generate content/character-sheet.json for TRPGCharacterSheet (Single-Character Handheld Sheet)."""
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
    T_BTN_TOGGLE,
    T_BTN_TRIG,
    T_CANVAS,
    T_DV_SPACE,
    T_FMT,
    T_GRABBABLE,
    T_HLAYOUT,
    T_IMAGE,
    T_MULTI_BOOL,
    T_OBJ_ROOT,
    T_VLAYOUT,
    build_backdrop_nodes,
    build_shared_assets,
    button_slot,
    layout_elem,
    rect_comp,
    scroll_box,
    t_bool_drv,
    t_btn_set,
    t_dvv_drv,
    t_eq_drv,
    t_val_copy,
    t_vf,
    text_slot,
    workspace_parent,
    write_manifest,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT_DIR / "content" / "character-sheet.json"


def build_manifest() -> dict:
    t_vc_bool = t_val_copy("bool")
    extra_core_comps = [
        # Overlay character picker state (shared per sheet instance, gated by IsUnlocked for 0-RTT close on Lock)
        {"key": "vf_picker_open", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": "vf_picker_active", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {
            "key": "cond_picker_active",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "All",
                "Target": "$member:vf_picker_active.Value",
                "Conditions": [
                    {"Field": "$member:vf_is_unlocked.Value"},
                    {"Field": "$member:vf_picker_open.Value"},
                ],
            },
        },
        {"key": "drv_main_vis", "type": t_bool_drv("bool"), "fields": {"TrueValue": False, "FalseValue": True, "TargetField": "$slot-member:pnl_right_pane.IsActive"}},
        {"key": "cp_main_vis", "type": t_vc_bool, "fields": {"Source": "$member:vf_picker_active.Value", "Target": "$member:drv_main_vis.State", "WriteBack": False}},
        {"key": "cp_pick_vis", "type": t_vc_bool, "fields": {"Source": "$member:vf_picker_active.Value", "Target": "$slot-member:cs_picker_view.IsActive", "WriteBack": False}},
        # TopBar character selection control (hidden while locked)
        {"key": "top_pick_vis_cp", "type": t_vc_bool, "fields": {"Source": "$member:vf_is_unlocked.Value", "Target": "$slot-member:top_btn_pick.IsActive", "WriteBack": False}},
        {"key": "pick_btn_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Cyan"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": "$member:top_btn_pick_btn.BaseColor"}},
        {"key": "pick_btn_tint_cp", "type": t_vc_bool, "fields": {"Source": "$member:vf_picker_active.Value", "Target": "$member:pick_btn_tint.State", "WriteBack": False}},
        # TopBar group title & accent color (tracks selected character's parent ChrGroup, gated by visibility)
        {"key": "vf_sel_grp_id", "type": t_vf("string"), "initialFields": {"Value": ""}},
        {"key": "vf_sel_grp_has", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": "eq_sel_grp_has", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:vf_sel_grp_id.Value", "Reference": "", "Invert": True, "Target": "$member:vf_sel_grp_has.Value"}},
        {"key": "vf_sel_grp_show", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {
            "key": "cond_sel_grp_show",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "All",
                "Target": "$member:vf_sel_grp_show.Value",
                "Conditions": [
                    {"Field": "$member:vf_sel_grp_has.Value"},
                    {"Field": "$member:vf_sel_can_view.Value"},
                ],
            },
        },
        {"key": "drv_top_grp_name", "type": t_dvv_drv("string"), "fields": {"Target": "$member:top_title_txt.Content", "DefaultValue": "手元キャラシ"}},
        {"key": "fmt_top_grp_name_vn", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:vf_sel_grp_id.Value"], "Text": "$member:drv_top_grp_name.VariableName"}},
        {"key": "gate_top_grp_name_vn", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Name", "TargetField": "$member:fmt_top_grp_name_vn.Format"}},
        {"key": "gate_top_grp_name_cp", "type": t_vc_bool, "fields": {"Source": "$member:vf_sel_grp_show.Value", "Target": "$member:gate_top_grp_name_vn.State", "WriteBack": False}},
        {"key": "drv_top_grp_col", "type": t_dvv_drv("colorX"), "fields": {"Target": "$member:top_acc_img.Tint", "DefaultValue": STYLE["Hero.Cyan"]}},
        {"key": "fmt_top_grp_col_vn", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:vf_sel_grp_id.Value"], "Text": "$member:drv_top_grp_col.VariableName"}},
        {"key": "gate_top_grp_col_vn", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Color", "TargetField": "$member:fmt_top_grp_col_vn.Format"}},
        {"key": "gate_top_grp_col_cp", "type": t_vc_bool, "fields": {"Source": "$member:vf_sel_grp_show.Value", "Target": "$member:gate_top_grp_col_vn.State", "WriteBack": False}},
    ]

    state_slot = build_state_slot(
        include_addgrp=False,
        include_rev=False,
        extra_core_comps=extra_core_comps,
    )

    top_bar = {
        "slot": {"key": "pnl_top_bar", "name": "TopBar"},
        "components": [
            rect_comp("top_rect"),
            layout_elem("top_le", MinHeight=48, PreferredHeight=48),
            {"key": "top_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.10, 0.12, 0.17, 1.0], "InteractionTarget": False}},
            {"key": "top_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 6, "PaddingBottom": 6, "PaddingLeft": 12, "PaddingRight": 10, "Spacing": 6, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [
            {
                "slot": {"key": "top_accent", "name": "Accent"},
                "components": [rect_comp("top_acc_rect"), layout_elem("top_acc_le", MinWidth=6, PreferredWidth=6), {"key": "top_acc_img", "type": T_IMAGE, "fields": {"Tint": STYLE["Hero.Cyan"], "InteractionTarget": False}}],
            },
            text_slot("top_title", "Title", content="手元キャラシ", size=20.0, color=STYLE["Neutrals.Light"], layout={"MinWidth": 110, "FlexibleWidth": 1.0}, clip=True),
            button_slot(
                "top_btn_pick",
                "BtnPicker",
                "キャラ選択",
                "pnl_sprite_sm",
                STYLE["Neutrals.Mid"],
                text_color=STYLE["Hero.Cyan"],
                text_size=15.0,
                layout={"MinWidth": 96, "PreferredWidth": 96},
                extra_comps=[{"key": "top_btn_pick_tog", "type": T_BTN_TOGGLE, "fields": {"TargetValue": "$member:vf_picker_open.Value"}}],
            ),
            button_slot(
                "top_btn_ref",
                "BtnRefresh",
                "更新",
                "pnl_sprite_sm",
                STYLE["Neutrals.Mid"],
                text_size=15.0,
                layout={"MinWidth": 54, "PreferredWidth": 54},
                extra_comps=[{"key": "top_ref_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.Refresh", "ExcludeDisabled": False}}],
            ),
            *build_topbar_icon_buttons(),
        ],
    }

    main_pane = build_right_pane(
        empty_text="右上の [キャラ選択] ボタンから\nキャラクターを選択してください",
        layout_fields={"FlexibleHeight": 1.0},
    )

    picker_view = {
        "slot": {"key": "cs_picker_view", "name": "PickerView"},
        "components": [
            rect_comp("cs_pv_rect"),
            layout_elem("cs_pv_le", FlexibleHeight=1.0),
            {"key": "cs_pv_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.09, 0.10, 0.14, 1.0], "InteractionTarget": False}},
            {"key": "cs_pv_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 8, "PaddingBottom": 8, "PaddingLeft": 8, "PaddingRight": 8, "Spacing": 8, "ForceExpandWidth": True, "ForceExpandHeight": False}},
        ],
        "children": [
            {
                "slot": {"key": "cs_pick_hdr", "name": "PickerHeader"},
                "components": [
                    rect_comp("cs_ph_rect"),
                    layout_elem("cs_ph_le", MinHeight=36, PreferredHeight=36),
                    {"key": "cs_ph_hlay", "type": T_HLAYOUT, "fields": {"PaddingLeft": 4, "PaddingRight": 2, "Spacing": 8, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                ],
                "children": [
                    text_slot("cs_pick_title", "PickerTitle", content="表示するキャラクターを選択", size=17.0, color=STYLE["Hero.Cyan"], layout={"FlexibleWidth": 1.0}),
                    button_slot(
                        "cs_btn_mine",
                        "BtnSelectMine",
                        "自分",
                        "pnl_sprite_sm",
                        STYLE["Sub.Green"],
                        text_color=STYLE["Hero.Green"],
                        text_size=15.0,
                        layout={"MinWidth": 68, "PreferredWidth": 68},
                        extra_comps=[{"key": "cs_mine_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.SelectMyChr", "ExcludeDisabled": False}}],
                    ),
                    button_slot(
                        "cs_btn_back",
                        "BtnBack",
                        "戻る",
                        "pnl_sprite_sm",
                        STYLE["Neutrals.Mid"],
                        text_size=15.0,
                        layout={"MinWidth": 72, "PreferredWidth": 72},
                        extra_comps=[{"key": "cs_btn_back_set", "type": t_btn_set("bool"), "fields": {"TargetValue": "$member:vf_picker_open.Value", "SetValue": False}}],
                    ),
                ],
            },
            scroll_box(
                "cs_pick_scroll",
                "PickerScroll",
                "pnl_group_container",
                spacing=10.0,
                padding=8.0,
                layout={"FlexibleHeight": 1.0},
                bg_color=[0.07, 0.08, 0.11, 1.0],
                sprite_key="pnl_sprite_sm",
            ),
        ],
    }

    canvas = {
        "slot": {"key": "pnl_canvas", "name": "Canvas"},
        "components": [
            {"key": "pnl_canvas_comp", "type": T_CANVAS, "fields": {"Size": [0.74, 0.84], "UnitScale": 1000.0, "PixelScale": 1.0, "AcceptRemoteTouch": True, "IgnoreTouchesFromBehind": True}},
            {"key": "pnl_canvas_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 14, "PaddingBottom": 14, "PaddingLeft": 14, "PaddingRight": 14, "Spacing": 10, "ForceExpandWidth": True, "ForceExpandHeight": False}},
        ],
        "children": [
            *build_backdrop_nodes("pnl", "pnl_sprite_lg", STYLE["Neutrals.Dark"]),
            top_bar,
            main_pane,
            picker_view,
        ],
    }

    return {
        "schemaVersion": "1",
        "ownership": {"key": "trpg_character_sheet"},
        "limits": {"expandedNodes": 80000},
        "assets": TOPBAR_ICON_ASSETS,
        "slot": {
            "key": "pnl_root",
            "name": "TRPGCharacterSheet",
            "parent": workspace_parent("character_sheet"),
            "position": [0.16, 1.35, 4.6],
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
            build_templates_slot(
                group_editable=False,
                chr_editable=False,
                close_picker_key="vf_picker_open",
                include_chr_actions=False,
            ),
            {"slot": {"key": "pnl_flux", "name": "Flux"}},
        ],
        "tests": [
            {
                "name": "character-sheet-structure",
                "assertions": [
                    {"target": "$slot:pnl_root", "exists": True},
                    {"target": "$slot:pnl_canvas", "exists": True},
                    {"target": "$slot:pnl_group_container", "exists": True},
                    {"target": "$slot:pnl_stat_container", "exists": True},
                    {"target": "$slot:cs_picker_view", "exists": True},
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
