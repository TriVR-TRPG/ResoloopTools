#!/usr/bin/env python3
"""Generate content/initiative.json for TRPGInitiativeTracker (Sample Linked View)."""
from __future__ import annotations

from pathlib import Path
from uix_helpers import (
    SLOT_T,
    STYLE,
    T_BTN_TRIG,
    T_CANVAS,
    T_DV_SPACE,
    T_FMT,
    T_GRABBABLE,
    T_HLAYOUT,
    T_IMAGE,
    T_MASK,
    T_MULTI_BOOL,
    T_OBJ_ROOT,
    T_RAW_IMAGE,
    T_REF_EQ_TEX,
    T_VLAYOUT,
    TEX_PROVIDER_T,
    build_backdrop_nodes,
    build_shared_assets,
    button_slot,
    layout_elem,
    rect_comp,
    scroll_box,
    t_bool_drv,
    t_drv,
    t_drv_drv,
    t_dvv,
    t_dvv_drv,
    t_eq_drv,
    t_val_copy,
    t_vf,
    t_vuo,
    text_input_slot,
    text_slot,
    workspace_parent,
    write_manifest,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT_DIR / "content" / "initiative.json"


def build_tpl_init_row() -> dict:
    p = "ini_r"
    root_k = "ini_tpl_row"
    id_dv = f"{p}_id_dv"
    ds_dv = f"{p}_ds_dv"
    val_dv = f"{p}_val_dv"
    vis_vf = f"{p}_vis_vf"
    is_pub_vf = f"{p}_is_pub_vf"
    is_gm_vf = f"{p}_is_gm_vf"
    is_res_vf = f"{p}_is_res_vf"
    loc_ok_dv = f"{p}_loc_ok_dv"
    res_ok_vf = f"{p}_res_ok_vf"
    cur_id_vf = f"{p}_cur_id_vf"
    is_cur_vf = f"{p}_is_cur_vf"

    row_dv_comps: list[dict] = [
        {"key": id_dv, "type": t_dvv("string"), "fields": {"VariableName": "Row/Id", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        {"key": ds_dv, "type": t_drv(SLOT_T), "fields": {"VariableName": "Row/DataSlot", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        {"key": val_dv, "type": t_dvv("int"), "fields": {"VariableName": "Row/InitVal", "Value": 0, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        {"key": f"{p}_val_fmt", "type": T_FMT, "fields": {"Format": "{0}", "Sources": [f"$member:{val_dv}.Value"], "Text": f"$member:{p}_val_txt.Content"}, "identityFields": ["Format"]},
        # Bind Color, Name, Visibility from World/TRPG.Chr.ById.<id>.* (Icon follows EffIconId below)
        {"key": f"{p}_col_drv", "type": t_dvv_drv("colorX"), "fields": {"Target": f"$member:{p}_acc_img.Tint", "DefaultValue": STYLE["Hero.Cyan"]}},
        {"key": f"{p}_col_vn", "type": T_FMT, "fields": {"Format": "World/TRPG.Chr.ById.{0}.Color", "Sources": [f"$member:{id_dv}.Value"], "Text": f"$member:{p}_col_drv.VariableName"}, "identityFields": ["Format"]},
        {"key": f"{p}_raw_name_vf", "type": t_vf("string"), "initialFields": {"Value": "Character"}},
        {"key": f"{p}_name_drv", "type": t_dvv_drv("string"), "fields": {"Target": f"$member:{p}_raw_name_vf.Value", "DefaultValue": "Character"}},
        {"key": f"{p}_name_vn", "type": T_FMT, "fields": {"Format": "World/TRPG.Chr.ById.{0}.Name", "Sources": [f"$member:{id_dv}.Value"], "Text": f"$member:{p}_name_drv.VariableName"}, "identityFields": ["Format"]},
        {"key": f"{p}_hn_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": f"{p}_hn_drv", "type": t_dvv_drv("bool"), "fields": {"Target": f"$member:{p}_hn_vf.Value", "DefaultValue": False}},
        {"key": f"{p}_hn_vn", "type": T_FMT, "fields": {"Format": "World/TRPG.Chr.ById.{0}.HideName", "Sources": [f"$member:{id_dv}.Value"], "Text": f"$member:{p}_hn_drv.VariableName"}, "identityFields": ["Format"]},
        {"key": f"{p}_mask_name_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {
            "key": f"{p}_mask_name_cond",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "All",
                "Target": f"$member:{p}_mask_name_vf.Value",
                "Conditions": [{"Field": f"$member:{p}_hn_vf.Value"}, {"Field": f"$member:{is_gm_vf}.Value", "Invert": True}],
            },
        },
        {"key": f"{p}_name_mask_drv", "type": t_bool_drv("string"), "fields": {"TrueValue": "???", "FalseValue": "Character", "TargetField": f"$member:{p}_name_txt.Content"}},
        {"key": f"{p}_name_mask_fv", "type": t_val_copy("string"), "fields": {"Source": f"$member:{p}_raw_name_vf.Value", "Target": f"$member:{p}_name_mask_drv.FalseValue", "WriteBack": False}},
        {"key": f"{p}_name_mask_st", "type": t_val_copy("bool"), "fields": {"Source": f"$member:{p}_mask_name_vf.Value", "Target": f"$member:{p}_name_mask_drv.State", "WriteBack": False}},
        {
            "key": f"{p}_badge_hn_cond",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "All",
                "Target": f"$slot-member:{p}_badge_hn.IsActive",
                "Conditions": [{"Field": f"$member:{p}_hn_vf.Value"}, {"Field": f"$member:{is_gm_vf}.Value"}],
            },
        },
        # Local visibility (fail-closed): Public (0) || World/TRPG.IsGM || (Restricted (2) && Row/LocalAllowed)
        {"key": vis_vf, "type": t_vf("int"), "initialFields": {"Value": -1}},
        {"key": f"{p}_vis_drv", "type": t_dvv_drv("int"), "fields": {"Target": f"$member:{vis_vf}.Value", "DefaultValue": -1}},
        {"key": f"{p}_vis_vn", "type": T_FMT, "fields": {"Format": "World/TRPG.Chr.ById.{0}.Visibility", "Sources": [f"$member:{id_dv}.Value"], "Text": f"$member:{p}_vis_drv.VariableName"}, "identityFields": ["Format"]},
        {"key": is_pub_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": is_res_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": is_gm_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": loc_ok_dv, "type": t_dvv("bool"), "fields": {"VariableName": "Row/LocalAllowed", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        {
            "key": f"{p}_loc_ok_uov",
            "type": t_vuo("bool"),
            "fields": {"Default": False, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": f"$member:{loc_ok_dv}.Value"},
        },
        {"key": res_ok_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": f"{p}_eq_pub", "type": t_eq_drv("int"), "fields": {"TargetValue": f"$member:{vis_vf}.Value", "Reference": 0, "Target": f"$member:{is_pub_vf}.Value"}},
        {"key": f"{p}_eq_gmo", "type": t_eq_drv("int"), "fields": {"TargetValue": f"$member:{vis_vf}.Value", "Reference": 1, "Target": f"$slot-member:{p}_badge_gm.IsActive"}},
        {"key": f"{p}_eq_res", "type": t_eq_drv("int"), "fields": {"TargetValue": f"$member:{vis_vf}.Value", "Reference": 2, "Target": f"$member:{is_res_vf}.Value"}},
        {"key": f"{p}_is_gm_drv", "type": t_dvv_drv("bool"), "fields": {"VariableName": "World/TRPG.IsGM", "Target": f"$member:{is_gm_vf}.Value", "DefaultValue": False}, "identityFields": ["VariableName"]},
        {
            "key": f"{p}_res_ok_cond",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "All",
                "Target": f"$member:{res_ok_vf}.Value",
                "Conditions": [{"Field": f"$member:{is_res_vf}.Value"}, {"Field": f"$member:{loc_ok_dv}.Value"}],
            },
        },
        {
            "key": f"{p}_vis_cond",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "Any",
                "Target": f"$slot-member:{root_k}.IsActive",
                "Conditions": [{"Field": f"$member:{is_pub_vf}.Value"}, {"Field": f"$member:{is_gm_vf}.Value"}, {"Field": f"$member:{res_ok_vf}.Value"}],
            },
        },
        {"key": f"{p}_res_cp", "type": t_val_copy("bool"), "fields": {"Source": f"$member:{is_res_vf}.Value", "Target": f"$slot-member:{p}_badge_res.IsActive", "WriteBack": False}},
        # Active turn highlight: Panel/ActiveChrId == Row/Id
        {"key": cur_id_vf, "type": t_vf("string"), "initialFields": {"Value": ""}},
        {"key": is_cur_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": f"{p}_cur_drv", "type": t_dvv_drv("string"), "fields": {"VariableName": "Panel/ActiveChrId", "Target": f"$member:{cur_id_vf}.Value", "DefaultValue": ""}, "identityFields": ["VariableName"]},
        {"key": f"{p}_cur_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": f"$member:{cur_id_vf}.Value", "Target": f"$member:{is_cur_vf}.Value"}},
        {"key": f"{p}_cur_ref", "type": t_val_copy("string"), "fields": {"Source": f"$member:{id_dv}.Value", "Target": f"$member:{p}_cur_eq.Reference", "WriteBack": False}},
        {"key": f"{p}_cur_bg", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Yellow"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{p}_bg_img.Tint"}},
        {"key": f"{p}_cur_bg_cp", "type": t_val_copy("bool"), "fields": {"Source": f"$member:{is_cur_vf}.Value", "Target": f"$member:{p}_cur_bg.State", "WriteBack": False}},
        {"key": f"{p}_cur_mk", "type": t_bool_drv("string"), "fields": {"TrueValue": "▶", "FalseValue": "", "TargetField": f"$member:{p}_mark_txt.Content"}},
        {"key": f"{p}_cur_mk_cp", "type": t_val_copy("bool"), "fields": {"Source": f"$member:{is_cur_vf}.Value", "Target": f"$member:{p}_cur_mk.State", "WriteBack": False}},
    ]

    return {
        "slot": {"key": root_k, "name": "TplInitRow"},
        "components": [
            {"key": f"{p}_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Row", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            rect_comp(f"{p}_rect"),
            layout_elem(f"{p}_le", MinHeight=46, PreferredHeight=46),
            {"key": f"{p}_bg_img", "type": T_IMAGE, "fields": {"Sprite": "$component:ini_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Neutrals.Mid"], "InteractionTarget": True}},
            {"key": f"{p}_row_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
            {"key": f"{p}_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 4, "PaddingBottom": 4, "PaddingLeft": 6, "PaddingRight": 8, "Spacing": 6, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [
            {
                "slot": {"key": f"{p}_dv", "name": "RowDV"},
                "components": row_dv_comps,
                "children": [
                    {
                        "slot": {"key": f"{p}_eff_ic_dv", "name": "EffIconBind"},
                        "components": [
                            {"key": f"{p}_eff_ic_id_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
                            {"key": f"{p}_eff_ic_drv", "type": t_dvv_drv("string"), "fields": {"Target": f"$member:{p}_eff_ic_id_vf.Value", "DefaultValue": ""}},
                            {"key": f"{p}_eff_ic_vn", "type": T_FMT, "fields": {"Format": "World/TRPG.Chr.ById.{0}.EffIconId", "Sources": [f"$member:{id_dv}.Value"], "Text": f"$member:{p}_eff_ic_drv.VariableName"}, "identityFields": ["Format"]},
                            {"key": f"{p}_eff_ic_has_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                            {"key": f"{p}_eff_ic_has_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": f"$member:{p}_eff_ic_id_vf.Value", "Reference": "", "Invert": True, "Target": f"$member:{p}_eff_ic_has_vf.Value"}},
                        ],
                        "children": [
                            {
                                "slot": {"key": f"{p}_eff_img_dv", "name": "EffIconTex"},
                                "components": [
                                    {"key": f"{p}_img_drv", "type": t_drv_drv(TEX_PROVIDER_T), "fields": {"Target": f"$member:{p}_icon_raw.Texture"}},
                                    {"key": f"{p}_img_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": [f"$member:{p}_eff_ic_id_vf.Value"], "Text": f"$member:{p}_img_drv.VariableName"}},
                                    {"key": f"{p}_img_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Image", "TargetField": f"$member:{p}_img_fmt.Format"}},
                                    {"key": f"{p}_img_gcp", "type": t_val_copy("bool"), "fields": {"Source": f"$member:{p}_eff_ic_has_vf.Value", "Target": f"$member:{p}_img_gate.State", "WriteBack": False}},
                                ],
                            }
                        ],
                    }
                ],
            },
            text_slot(f"{p}_mark", "TurnMark", content="", size=18.0, color=STYLE["Hero.Yellow"], h_align="Center", layout={"MinWidth": 22, "PreferredWidth": 22}),
            {
                "slot": {"key": f"{p}_acc", "name": "Accent"},
                "components": [rect_comp(f"{p}_acc_rect"), layout_elem(f"{p}_acc_le", MinWidth=5, PreferredWidth=5), {"key": f"{p}_acc_img", "type": T_IMAGE, "fields": {"Tint": STYLE["Hero.Cyan"], "InteractionTarget": False}}],
            },
            {
                "slot": {"key": f"{p}_icon", "name": "Icon"},
                "components": [
                    rect_comp(f"{p}_icon_rect"),
                    layout_elem(f"{p}_icon_le", MinWidth=38, PreferredWidth=38),
                    {"key": f"{p}_icon_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:ini_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Neutrals.Dark"], "InteractionTarget": False}},
                    {"key": f"{p}_icon_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
                ],
                "children": [
                    {"slot": {"key": f"{p}_icon_r", "name": "Raw"}, "components": [rect_comp(f"{p}_ir_rect"), {"key": f"{p}_icon_raw", "type": T_RAW_IMAGE, "fields": {"PreserveAspect": True, "InteractionTarget": False}}, {"key": f"{p}_icon_raw_vis", "type": T_REF_EQ_TEX, "fields": {"TargetReference": f"$member:{p}_icon_raw.Texture", "Target": f"$member:{p}_icon_raw.Enabled", "Invert": True}}]}
                ],
            },
            text_slot(f"{p}_name", "Name", content="Character", size=17.0, layout={"MinWidth": 100, "FlexibleWidth": 1.0}),
            {
                "slot": {"key": f"{p}_badge_hn", "name": "BadgeHideName"},
                "components": [rect_comp(f"{p}_bhn_rect"), layout_elem(f"{p}_bhn_le", MinWidth=34, PreferredWidth=34), {"key": f"{p}_bhn_img", "type": T_IMAGE, "fields": {"Sprite": "$component:ini_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Purple"], "InteractionTarget": False}}],
                "children": [text_slot(f"{p}_bhn_lbl", "Label", content="???", size=12.0, color=STYLE["Hero.Purple"], h_align="Center")],
            },
            {
                "slot": {"key": f"{p}_badge_gm", "name": "BadgeGM"},
                "components": [rect_comp(f"{p}_bgm_rect"), layout_elem(f"{p}_bgm_le", MinWidth=42, PreferredWidth=42), {"key": f"{p}_bgm_img", "type": T_IMAGE, "fields": {"Sprite": "$component:ini_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Purple"], "InteractionTarget": False}}],
                "children": [text_slot(f"{p}_bgm_lbl", "Label", content="GM", size=12.0, color=STYLE["Hero.Purple"], h_align="Center")],
            },
            {
                "slot": {"key": f"{p}_badge_res", "name": "BadgeRestricted"},
                "components": [rect_comp(f"{p}_bres_rect"), layout_elem(f"{p}_bres_le", MinWidth=46, PreferredWidth=46), {"key": f"{p}_bres_img", "type": T_IMAGE, "fields": {"Sprite": "$component:ini_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Orange"], "InteractionTarget": False}}],
                "children": [text_slot(f"{p}_bres_lbl", "Label", content="PL限定", size=11.0, color=STYLE["Hero.Orange"], h_align="Center")],
            },
            {
                "slot": {"key": f"{p}_vbox", "name": "InitBox"},
                "components": [rect_comp(f"{p}_vb_rect"), layout_elem(f"{p}_vb_le", MinWidth=52, PreferredWidth=52), {"key": f"{p}_vb_img", "type": T_IMAGE, "fields": {"Sprite": "$component:ini_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Neutrals.Dark"], "InteractionTarget": False}}],
                "children": [text_slot(f"{p}_val", "Val", content="0", size=19.0, color=STYLE["Hero.Yellow"], h_align="Center")],
            },
        ],
    }


def build_manifest() -> dict:
    state_slot = {
        "slot": {"key": "ini_state", "name": "State"},
        "components": [
            {"key": "ini_vf_rev", "type": t_vf("int"), "initialFields": {"Value": 0}},
            {"key": "ini_drv_rev", "type": t_dvv_drv("int"), "fields": {"VariableName": "World/TRPG.Chr.Revision", "Target": "$member:ini_vf_rev.Value", "DefaultValue": 0}, "identityFields": ["VariableName"]},
            {"key": "ini_vf_list_rev", "type": t_vf("int"), "initialFields": {"Value": 0}},
            {"key": "ini_drv_list_rev", "type": t_dvv_drv("int"), "fields": {"VariableName": "World/TRPG.Chr.ListRevision", "Target": "$member:ini_vf_list_rev.Value", "DefaultValue": 0}, "identityFields": ["VariableName"]},
            {"key": "ini_vf_pl_rev", "type": t_vf("int"), "initialFields": {"Value": 0}},
            {"key": "ini_drv_pl_rev", "type": t_dvv_drv("int"), "fields": {"VariableName": "World/TRPG.LocalRolesRev", "Target": "$member:ini_vf_pl_rev.Value", "DefaultValue": 0}, "identityFields": ["VariableName"]},
            {"key": "ini_vf_view_rev", "type": t_vf("int"), "initialFields": {"Value": 1}},
            {"key": "ini_vf_rebuild_req", "type": t_vf("int"), "initialFields": {"Value": 0}},
            {"key": "ini_vf_reset_req", "type": t_vf("int"), "initialFields": {"Value": 0}},
            {"key": "ini_vf_next_req", "type": t_vf("int"), "initialFields": {"Value": 0}},
            {"key": "ini_vf_round", "type": t_vf("int"), "initialFields": {"Value": 1}},
            {"key": "ini_vf_turn", "type": t_vf("int"), "initialFields": {"Value": 0}},
            {"key": "ini_dv_active", "type": t_dvv("string"), "fields": {"VariableName": "Panel/ActiveChrId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "ini_round_fmt", "type": T_FMT, "fields": {"Format": "Round {0}", "Sources": ["$member:ini_vf_round.Value"], "Text": "$member:ini_round_lbl_txt.Content"}, "identityFields": ["Format"]},
            # Keep Templates inactive declaratively
            {"key": "ini_vf_false", "type": t_vf("bool"), "fields": {"Value": False}},
            {"key": "ini_cp_tpl_inactive", "type": t_val_copy("bool"), "fields": {"Source": "$member:ini_vf_false.Value", "Target": "$slot-member:ini_templates.IsActive", "WriteBack": False}},
        ],
    }

    canvas = {
        "slot": {"key": "ini_canvas", "name": "Canvas"},
        "components": [
            {"key": "ini_canvas_comp", "type": T_CANVAS, "fields": {"Size": [0.46, 0.62], "UnitScale": 1000.0, "PixelScale": 1.0, "AcceptRemoteTouch": True, "IgnoreTouchesFromBehind": True}},
            {"key": "ini_canvas_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 12, "PaddingBottom": 12, "PaddingLeft": 12, "PaddingRight": 12, "Spacing": 8, "ForceExpandWidth": True, "ForceExpandHeight": False}},
        ],
        "children": [
            *build_backdrop_nodes("ini", "ini_sprite_lg", STYLE["Neutrals.Dark"]),
            {
                "slot": {"key": "ini_top", "name": "Header"},
                "components": [rect_comp("ini_top_rect"), layout_elem("ini_top_le", MinHeight=38, PreferredHeight=38), {"key": "ini_top_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 6, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                "children": [
                    text_slot("ini_title", "Title", content="イニシアチブ表", size=20.0, color=STYLE["Hero.Yellow"], layout={"FlexibleWidth": 1.0}),
                    text_slot("ini_round_lbl", "RoundLabel", content="Round 1", size=18.0, color=STYLE["Hero.Cyan"], h_align="Right", layout={"MinWidth": 96, "PreferredWidth": 96}),
                ],
            },
            {
                "slot": {"key": "ini_cfg", "name": "StatSelector"},
                "components": [rect_comp("ini_cfg_rect"), layout_elem("ini_cfg_le", MinHeight=32, PreferredHeight=32), {"key": "ini_cfg_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 6, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                "children": [
                    text_slot("ini_stat_lbl", "StatLabel", content="参照ステータス:", size=13.0, color=STYLE["Neutrals.Sub"], layout={"MinWidth": 102, "PreferredWidth": 102}),
                    text_input_slot("ini_stat_in", "StatInput", "ini_sprite_sm", placeholder="イニシアチブ", initial_text="イニシアチブ", text_size=14.0, bg_color=STYLE["Neutrals.Mid"], layout={"FlexibleWidth": 1.0}),
                    button_slot("ini_btn_ref", "BtnRefresh", "更新", "ini_sprite_sm", STYLE["Sub.Cyan"], text_color=STYLE["Hero.Cyan"], text_size=14.0, layout={"MinWidth": 58, "PreferredWidth": 58}, extra_comps=[{"key": "ini_ref_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:ini_root", "PressedTag": "Init/Cmd.Rebuild", "ExcludeDisabled": False}}]),
                ],
            },
            scroll_box("ini_scroll", "ListScroll", "ini_list_container", spacing=6.0, padding=6.0, layout={"FlexibleHeight": 1.0}, sprite_key="ini_sprite_sm"),
            {
                "slot": {"key": "ini_ctrl", "name": "Controls"},
                "components": [rect_comp("ini_ctrl_rect"), layout_elem("ini_ctrl_le", MinHeight=40, PreferredHeight=40), {"key": "ini_ctrl_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 8, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                "children": [
                    button_slot("ini_btn_reset", "BtnReset", "リセット", "ini_sprite_sm", STYLE["Neutrals.Mid"], text_size=15.0, layout={"MinWidth": 92, "PreferredWidth": 92}, extra_comps=[{"key": "ini_rst_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:ini_root", "PressedTag": "Init/Cmd.Reset", "ExcludeDisabled": False}}]),
                    button_slot("ini_btn_next", "BtnNext", "次の手番 ▶", "ini_sprite_sm", STYLE["Sub.Yellow"], text_color=STYLE["Hero.Yellow"], text_size=17.0, layout={"FlexibleWidth": 1.0}, extra_comps=[{"key": "ini_nxt_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:ini_root", "PressedTag": "Init/Cmd.NextTurn", "ExcludeDisabled": False}}]),
                ],
            },
        ],
    }

    templates = {
        "slot": {"key": "ini_templates", "name": "Templates"},
        "components": [
            {"key": "ini_tpl_blk", "type": T_DV_SPACE, "fields": {"SpaceName": "World", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            {"key": "ini_tpl_pnl_blk", "type": T_DV_SPACE, "fields": {"SpaceName": "Panel", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
        ],
        "children": [build_tpl_init_row()],
    }

    return {
        "schemaVersion": "1",
        "ownership": {"key": "trpg_initiative_tracker"},
        "slot": {
            "key": "ini_root",
            "name": "TRPGInitiativeTracker",
            "parent": workspace_parent("initiative"),
            "position": [0.88, 1.35, 4.6],
            "rotation": [0.0, 0.0, 0.0, 1.0],
            "scale": [1.0, 1.0, 1.0],
        },
        "components": [
            {"key": "ini_obj_root", "type": T_OBJ_ROOT},
            {"key": "ini_grabbable", "type": T_GRABBABLE, "fields": {"Scalable": True}},
            {"key": "ini_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Panel", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
        ],
        "children": [build_shared_assets("ini"), state_slot, canvas, templates, {"slot": {"key": "ini_flux", "name": "Flux"}}],
        "tests": [
            {
                "name": "initiative-structure",
                "assertions": [
                    {"target": "$slot:ini_root", "exists": True},
                    {"target": "$slot:ini_canvas", "exists": True},
                    {"target": "$slot:ini_list_container", "exists": True},
                    {"target": "$member:ini_mat_front.ZWrite", "expected": "On"},
                    {"target": "$member:ini_mat_rear.Sidedness", "expected": "Back"},
                ],
            }
        ],
    }


def main():
    write_manifest(OUT_PATH, build_manifest())


if __name__ == "__main__":
    main()
