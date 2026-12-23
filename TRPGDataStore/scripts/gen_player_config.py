#!/usr/bin/env python3
"""Generate content/player-config.json for standalone TRPGPlayerConfig (multi-user GM & PL slots)."""
from __future__ import annotations

from pathlib import Path
from uix_helpers import (
    SLOT_T,
    STYLE,
    T_BTN_TOGGLE,
    T_BTN_TRIG,
    T_CANVAS,
    T_DV_SPACE,
    T_FMT,
    T_GRABBABLE,
    T_HLAYOUT,
    T_IMAGE,
    T_MASK,
    T_OBJ_ROOT,
    T_RAW_IMAGE,
    T_STATIC_TEX,
    T_VLAYOUT,
    build_backdrop_nodes,
    build_shared_assets,
    button_slot,
    layout_elem,
    rect_comp,
    scroll_box,
    t_bool_drv,
    t_btn_set,
    t_df,
    t_dr,
    t_drv,
    t_dvv,
    t_dvv_drv,
    t_eq_drv,
    t_rf,
    t_val_copy,
    t_vf,
    t_vuo,
    text_slot,
    workspace_parent,
    write_manifest,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT_DIR / "content" / "player-config.json"

USER_T = "[FrooxEngine]FrooxEngine.User"
SYNC_LIST_STR_T = "[FrooxEngine]FrooxEngine.SyncFieldList<string>"
T_VAL_LIST_STR = "[FrooxEngine]FrooxEngine.ValueList<string>"
T_BOOL_UOG = "[FrooxEngine]FrooxEngine.BooleanUserOverrideGather"
T_CLOUD_USER_INFO = "[FrooxEngine]FrooxEngine.CloudUserInfo"
T_VAL_COPY_BOOL = t_val_copy("bool")
T_VAL_COPY_STR = t_val_copy("string")
T_VAL_COPY_URI = t_val_copy("Uri")


def build_tpl_pl_slot() -> dict:
    """Zero-ProtoFlux PL data slot template supporting multiple users per PL slot.

    Exposes:
      - Standard World/TRPG.*: World/TRPG.IsPL.{n} (UserOverride bool), World/TRPG.PL.{n} (leader User),
        World/TRPG.PL.{n}.Id / .Name / .IconUri
      - Multi-user additions: World/TRPG.PL.{n}.Names (comma-separated), World/TRPG.PL.{n}.Count (int),
        World/TRPG.PL.{n}.UserIds (SyncFieldList<string>)
    """
    p = "pc_tpl_pl"
    num_ref = f"$member:{p}_num.Value"
    uid_ref = f"$member:{p}_leader_uid.Value"
    has_num_ref = f"$member:{p}_has_num.Value"

    def gated_world_fmt(tag: str, fmt: str, target_var_member: str) -> list[dict]:
        """Set World VariableName only when TRPGPl/Number != 0 to prevent 0-frame staging collisions."""
        fmt_k = f"{p}_{tag}_fmt"
        return [
            {"key": fmt_k, "type": T_FMT, "fields": {"Format": "", "Sources": [num_ref], "Text": target_var_member}},
            {"key": f"{p}_{tag}_gate", "type": t_bool_drv("string"), "fields": {"TrueValue": fmt, "FalseValue": "", "TargetField": f"$member:{fmt_k}.Format"}},
            {"key": f"{p}_{tag}_gate_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": has_num_ref, "Target": f"$member:{p}_{tag}_gate.State", "WriteBack": False}},
        ]

    return {
        "slot": {"key": "pc_tpl_pl_slot", "name": "PLSlot"},
        "components": [
            {"key": f"{p}_space", "type": T_DV_SPACE, "fields": {"SpaceName": "TRPGPl", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            {"key": f"{p}_num", "type": t_dvv("int"), "fields": {"VariableName": "TRPGPl/Number", "OverrideOnLink": False}, "initialFields": {"Value": 0}, "identityFields": ["VariableName"]},
            {"key": f"{p}_has_num", "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": f"{p}_has_num_eq", "type": t_eq_drv("int"), "fields": {"TargetValue": num_ref, "Reference": 0, "Invert": True, "Target": has_num_ref}},
            # Multi-user member lists (UserIds & UserNames)
            {"key": f"{p}_uids_list", "type": T_VAL_LIST_STR},
            {"key": f"{p}_uids_dv", "type": t_drv(SYNC_LIST_STR_T), "fields": {"VariableName": "TRPGPl/UserIds", "Reference": f"$member:{p}_uids_list.Values", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": f"{p}_unames_list", "type": T_VAL_LIST_STR},
            {"key": f"{p}_unames_dv", "type": t_drv(SYNC_LIST_STR_T), "fields": {"VariableName": "TRPGPl/UserNames", "Reference": f"$member:{p}_unames_list.Values", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            # Aggregated Names & Count
            {"key": f"{p}_names", "type": t_dvv("string"), "fields": {"VariableName": "TRPGPl/Names", "OverrideOnLink": False}, "initialFields": {"Value": ""}, "identityFields": ["VariableName"]},
            {"key": f"{p}_count", "type": t_dvv("int"), "fields": {"VariableName": "TRPGPl/Count", "OverrideOnLink": False}, "initialFields": {"Value": 0}, "identityFields": ["VariableName"]},
            # Leader UserId -> CloudUserInfo
            {"key": f"{p}_leader_uid", "type": t_dvv("string"), "fields": {"VariableName": "TRPGPl/LeaderUserId", "OverrideOnLink": False}, "initialFields": {"Value": ""}, "identityFields": ["VariableName"]},
            {"key": f"{p}_cui", "type": T_CLOUD_USER_INFO},
            {"key": f"{p}_cui_uid_cp", "type": T_VAL_COPY_STR, "fields": {"Source": uid_ref, "Target": f"$member:{p}_cui.UserId", "WriteBack": False}},
            # World/TRPG.IsPL.{n} (UserOverride bool, true for ALL seated members on this slot) + TRPGPl/IsMe
            {"key": f"{p}_w_ispl", "type": t_dvv("bool"), "fields": {"OverrideOnLink": False}},
            {
                "key": f"{p}_w_ispl_uov",
                "type": t_vuo("bool"),
                "fields": {"Default": False, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": f"$member:{p}_w_ispl.Value"},
            },
            *gated_world_fmt("w_ispl", "World/TRPG.IsPL.{0}", f"$member:{p}_w_ispl.VariableName"),
            {"key": f"{p}_local_isme", "type": t_df("bool"), "fields": {"VariableName": "TRPGPl/IsMe", "TargetField": f"$member:{p}_w_ispl.Value", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            # World/TRPG.PL.{n} (leader User ref) + TRPGPl/User
            {"key": f"{p}_w_user", "type": t_drv(USER_T), "fields": {"OverrideOnLink": False}},
            *gated_world_fmt("w_user", "World/TRPG.PL.{0}", f"$member:{p}_w_user.VariableName"),
            {"key": f"{p}_local_user", "type": t_dr(USER_T), "fields": {"VariableName": "TRPGPl/User", "TargetReference": f"$member:{p}_w_user.Reference", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            # World/TRPG.PL.{n}.Id / .Name / .IconUri (leader CloudUserInfo)
            {"key": f"{p}_w_id", "type": t_df("string"), "fields": {"TargetField": uid_ref, "OverrideOnLink": False}},
            *gated_world_fmt("w_id", "World/TRPG.PL.{0}.Id", f"$member:{p}_w_id.VariableName"),
            {"key": f"{p}_w_name", "type": t_dvv("string"), "fields": {"OverrideOnLink": False}},
            {"key": f"{p}_w_name_cp", "type": T_VAL_COPY_STR, "fields": {"Source": f"$member:{p}_cui.Username", "Target": f"$member:{p}_w_name.Value", "WriteBack": False}},
            *gated_world_fmt("w_name", "World/TRPG.PL.{0}.Name", f"$member:{p}_w_name.VariableName"),
            {"key": f"{p}_w_icon", "type": t_dvv("Uri"), "fields": {"OverrideOnLink": False}},
            {"key": f"{p}_w_icon_cp", "type": T_VAL_COPY_URI, "fields": {"Source": f"$member:{p}_cui.IconURL", "Target": f"$member:{p}_w_icon.Value", "WriteBack": False}},
            *gated_world_fmt("w_icon", "World/TRPG.PL.{0}.IconUri", f"$member:{p}_w_icon.VariableName"),
            # Multi-user World DVs: World/TRPG.PL.{n}.Names, .Count, .UserIds
            {"key": f"{p}_w_names", "type": t_df("string"), "fields": {"TargetField": f"$member:{p}_names.Value", "OverrideOnLink": False}},
            *gated_world_fmt("w_names", "World/TRPG.PL.{0}.Names", f"$member:{p}_w_names.VariableName"),
            {"key": f"{p}_w_cnt", "type": t_df("int"), "fields": {"TargetField": f"$member:{p}_count.Value", "OverrideOnLink": False}},
            *gated_world_fmt("w_cnt", "World/TRPG.PL.{0}.Count", f"$member:{p}_w_cnt.VariableName"),
            {"key": f"{p}_w_uids", "type": t_drv(SYNC_LIST_STR_T), "fields": {"Reference": f"$member:{p}_uids_list.Values", "OverrideOnLink": False}},
            *gated_world_fmt("w_uids", "World/TRPG.PL.{0}.UserIds", f"$member:{p}_w_uids.VariableName"),
        ],
    }


def build_tpl_player_row() -> dict:
    """Compact UI row template for PL1..PLN; action buttons visible only in EditMode."""
    p = "pc_row"
    root_k = "pc_tpl_player_row"
    num_k = f"{p}_num_dv"
    isme_k = f"{p}_isme_vf"
    cnt_k = f"{p}_cnt_vf"
    return {
        "slot": {"key": root_k, "name": "TplPlayerRow"},
        "components": [
            {"key": f"{p}_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Row", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            rect_comp(f"{p}_rect"),
            layout_elem(f"{p}_le", MinHeight=44, PreferredHeight=44),
            {"key": f"{p}_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pc_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.11, 0.13, 0.18, 1.0], "InteractionTarget": False}},
            {"key": f"{p}_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 4, "PaddingBottom": 4, "PaddingLeft": 5, "PaddingRight": 6, "Spacing": 5, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [
            {
                "slot": {"key": f"{p}_dv", "name": "RowDV"},
                "components": [
                    {"key": num_k, "type": t_dvv("int"), "fields": {"VariableName": "Row/PLNum", "Value": 1, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": isme_k, "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": cnt_k, "type": t_vf("int"), "initialFields": {"Value": 0}},
                    {"key": f"{p}_isme_drv", "type": t_dvv_drv("bool"), "fields": {"Target": f"$member:{isme_k}.Value", "DefaultValue": False}},
                    {"key": f"{p}_isme_vn", "type": T_FMT, "fields": {"Format": "World/TRPG.IsPL.{0}", "Sources": [f"$member:{num_k}.Value"], "Text": f"$member:{p}_isme_drv.VariableName"}, "identityFields": ["Format"]},
                    {"key": f"{p}_names_raw", "type": t_vf("string"), "initialFields": {"Value": ""}},
                    {"key": f"{p}_names_drv", "type": t_dvv_drv("string"), "fields": {"Target": f"$member:{p}_names_raw.Value", "DefaultValue": ""}},
                    {"key": f"{p}_names_vn", "type": T_FMT, "fields": {"Format": "World/TRPG.PL.{0}.Names", "Sources": [f"$member:{num_k}.Value"], "Text": f"$member:{p}_names_drv.VariableName"}, "identityFields": ["Format"]},
                    {"key": f"{p}_cnt_drv", "type": t_dvv_drv("int"), "fields": {"Target": f"$member:{cnt_k}.Value", "DefaultValue": 0}},
                    {"key": f"{p}_cnt_vn", "type": T_FMT, "fields": {"Format": "World/TRPG.PL.{0}.Count", "Sources": [f"$member:{num_k}.Value"], "Text": f"$member:{p}_cnt_drv.VariableName"}, "identityFields": ["Format"]},
                    {"key": f"{p}_empty_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
                    {"key": f"{p}_empty_eq", "type": t_eq_drv("int"), "fields": {"TargetValue": f"$member:{cnt_k}.Value", "Reference": 0, "Target": f"$member:{p}_empty_vf.Value"}},
                    {"key": f"{p}_names_disp", "type": t_bool_drv("string"), "fields": {"TrueValue": "<color=#6E7785>空き</color>", "FalseValue": "", "TargetField": f"$member:{p}_names_txt.Content"}},
                    {"key": f"{p}_names_disp_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_empty_vf.Value", "Target": f"$member:{p}_names_disp.State", "WriteBack": False}},
                    {"key": f"{p}_names_disp_fv", "type": T_VAL_COPY_STR, "fields": {"Source": f"$member:{p}_names_raw.Value", "Target": f"$member:{p}_names_disp.FalseValue", "WriteBack": False}},
                    {"key": f"{p}_cnt_fmt", "type": T_FMT, "fields": {"Format": "{0}人", "Sources": [f"$member:{cnt_k}.Value"], "Text": f"$member:{p}_cnt_lbl_txt.Content"}, "identityFields": ["Format"]},
                    {"key": f"{p}_icon_tex", "type": T_STATIC_TEX, "fields": {"PreferredProfile": "sRGB", "MipMaps": False}},
                    {"key": f"{p}_icon_drv", "type": t_dvv_drv("Uri"), "fields": {"Target": f"$member:{p}_icon_tex.URL"}},
                    {"key": f"{p}_icon_vn", "type": T_FMT, "fields": {"Format": "World/TRPG.PL.{0}.IconUri", "Sources": [f"$member:{num_k}.Value"], "Text": f"$member:{p}_icon_drv.VariableName"}, "identityFields": ["Format"]},
                    {"key": f"{p}_icon_vis", "type": t_eq_drv("Uri"), "fields": {"TargetValue": f"$member:{p}_icon_tex.URL", "Target": f"$member:{p}_icon_raw.Enabled", "Invert": True}},
                    {"key": f"{p}_badge_fmt", "type": T_FMT, "fields": {"Format": "PL{0}", "Sources": [f"$member:{num_k}.Value"], "Text": f"$member:{p}_badge_lbl_txt.Content"}, "identityFields": ["Format"]},
                    {"key": f"{p}_btn_bg", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Cyan"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{p}_btn_seat_btn.BaseColor"}},
                    {"key": f"{p}_btn_bg_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{isme_k}.Value", "Target": f"$member:{p}_btn_bg.State", "WriteBack": False}},
                    {"key": f"{p}_btn_lbl", "type": t_bool_drv("string"), "fields": {"TrueValue": "離脱", "FalseValue": "参加", "TargetField": f"$member:{p}_btn_seat_lbl_txt.Content"}},
                    {"key": f"{p}_btn_lbl_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{isme_k}.Value", "Target": f"$member:{p}_btn_lbl.State", "WriteBack": False}},
                    {"key": f"{p}_seat_num_cp", "type": t_val_copy("int"), "fields": {"Source": f"$member:{num_k}.Value", "Target": f"$member:{p}_btn_seat_set.SetValue", "WriteBack": False}},
                    {"key": f"{p}_clr_num_cp", "type": t_val_copy("int"), "fields": {"Source": f"$member:{num_k}.Value", "Target": f"$member:{p}_btn_clr_set.SetValue", "WriteBack": False}},
                ],
            },
            {
                "slot": {"key": f"{p}_acc", "name": "Accent"},
                "components": [rect_comp(f"{p}_acc_rect"), layout_elem(f"{p}_acc_le", MinWidth=4, PreferredWidth=4), {"key": f"{p}_acc_img", "type": T_IMAGE, "fields": {"Tint": STYLE["Hero.Cyan"], "InteractionTarget": False}}],
            },
            {
                "slot": {"key": f"{p}_badge", "name": "Badge"},
                "components": [rect_comp(f"{p}_badge_rect"), layout_elem(f"{p}_badge_le", MinWidth=42, PreferredWidth=42), {"key": f"{p}_badge_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pc_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Cyan"], "InteractionTarget": False}}],
                "children": [text_slot(f"{p}_badge_lbl", "Label", content="PL1", size=14.0, color=STYLE["Hero.Cyan"], h_align="Center")],
            },
            {
                "slot": {"key": f"{p}_icon_box", "name": "IconBox"},
                "components": [
                    rect_comp(f"{p}_icon_rect"),
                    layout_elem(f"{p}_icon_le", MinWidth=36, PreferredWidth=36),
                    {"key": f"{p}_icon_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pc_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Neutrals.Dark"], "InteractionTarget": False}},
                    {"key": f"{p}_icon_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
                ],
                "children": [
                    {
                        "slot": {"key": f"{p}_icon_raw_slot", "name": "RawIcon"},
                        "components": [
                            rect_comp(f"{p}_icon_raw_rect"),
                            {"key": f"{p}_icon_raw", "type": T_RAW_IMAGE, "fields": {"Texture": f"$component:{p}_icon_tex", "PreserveAspect": True, "InteractionTarget": False}},
                        ],
                    }
                ],
            },
            text_slot(
                f"{p}_names",
                "MemberNames",
                content="<color=#6E7785>空き</color>",
                size=15.0,
                color=STYLE["Neutrals.Light"],
                layout={"MinWidth": 70, "FlexibleWidth": 1.0},
                clip=True,
            ),
            text_slot(f"{p}_cnt_lbl", "CountLabel", content="0人", size=12.5, color=STYLE["Neutrals.Sub"], h_align="Right", layout={"MinWidth": 28, "PreferredWidth": 28}),
            button_slot(
                f"{p}_btn_seat",
                "BtnSeat",
                "参加",
                "pc_sprite_sm",
                STYLE["Neutrals.Mid"],
                text_color=STYLE["Hero.Cyan"],
                text_size=12.5,
                layout={"MinWidth": 48, "PreferredWidth": 48},
                extra_comps=[
                    {"key": f"{p}_btn_seat_set", "type": t_btn_set("int"), "fields": {"TargetValue": "$member:pc_vf_act_int.Value", "SetValue": 1}},
                    {"key": f"{p}_btn_seat_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pc_root", "PressedTag": "TRPGPl/Cmd.TogglePL", "ExcludeDisabled": False}},
                    {"key": f"{p}_btn_seat_evis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "PlayerCfg/IsEditMode", "Target": f"$slot-member:{p}_btn_seat.IsActive", "DefaultValue": False}, "identityFields": ["VariableName"]},
                ],
            ),
            button_slot(
                f"{p}_btn_pick",
                "BtnPickUser",
                "+追加",
                "pc_sprite_sm",
                STYLE["Sub.Green"],
                text_color=STYLE["Hero.Green"],
                text_size=12.0,
                layout={"MinWidth": 54, "PreferredWidth": 54},
                extra_comps=[
                    {"key": f"{p}_btn_pick_set", "type": t_btn_set("int"), "fields": {"TargetValue": "$member:pc_vf_pick_target.Value", "SetValue": 1}},
                    {"key": f"{p}_btn_pick_cp", "type": t_val_copy("int"), "fields": {"Source": f"$member:{num_k}.Value", "Target": f"$member:{p}_btn_pick_set.SetValue", "WriteBack": False}},
                    {"key": f"{p}_btn_pick_evis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "PlayerCfg/IsEditMode", "Target": f"$slot-member:{p}_btn_pick.IsActive", "DefaultValue": False}, "identityFields": ["VariableName"]},
                ],
            ),
            button_slot(
                f"{p}_btn_clr",
                "BtnClear",
                "解除",
                "pc_sprite_sm",
                STYLE["Sub.Red"],
                text_color=STYLE["Hero.Red"],
                text_size=12.0,
                layout={"MinWidth": 44, "PreferredWidth": 44},
                extra_comps=[
                    {"key": f"{p}_btn_clr_set", "type": t_btn_set("int"), "fields": {"TargetValue": "$member:pc_vf_act_int.Value", "SetValue": 1}},
                    {"key": f"{p}_btn_clr_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pc_root", "PressedTag": "TRPGPl/Cmd.ClearPL", "ExcludeDisabled": False}},
                    {"key": f"{p}_btn_clr_evis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "PlayerCfg/IsEditMode", "Target": f"$slot-member:{p}_btn_clr.IsActive", "DefaultValue": False}, "identityFields": ["VariableName"]},
                ],
            ),
        ],
    }


def build_tpl_session_user_row() -> dict:
    """Compact UI row template for a user currently in the session (with per-client Add/Added toggle state)."""
    p = "pc_urow"
    root_k = "pc_tpl_user_row"
    uid_k = f"{p}_uid_dv"
    uname_k = f"{p}_uname_dv"
    in_k = f"{p}_in_dv"
    return {
        "slot": {"key": root_k, "name": "TplSessionUserRow"},
        "components": [
            {"key": f"{p}_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Row", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            rect_comp(f"{p}_rect"),
            layout_elem(f"{p}_le", MinHeight=42, PreferredHeight=42),
            {"key": f"{p}_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pc_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.11, 0.13, 0.18, 1.0], "InteractionTarget": False}},
            {"key": f"{p}_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 4, "PaddingBottom": 4, "PaddingLeft": 6, "PaddingRight": 6, "Spacing": 6, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [
            {
                "slot": {"key": f"{p}_dv", "name": "RowDV"},
                "components": [
                    {"key": uid_k, "type": t_dvv("string"), "fields": {"VariableName": "Row/UserId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": uname_k, "type": t_dvv("string"), "fields": {"VariableName": "Row/UserName", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": in_k, "type": t_dvv("bool"), "fields": {"VariableName": "Row/InTarget", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {
                        "key": f"{p}_in_uov",
                        "type": t_vuo("bool"),
                        "fields": {"Default": False, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": f"$member:{in_k}.Value"},
                    },
                    {"key": f"{p}_uname_cp", "type": T_VAL_COPY_STR, "fields": {"Source": f"$member:{uname_k}.Value", "Target": f"$member:{p}_name_txt.Content", "WriteBack": False}},
                    {"key": f"{p}_cui", "type": T_CLOUD_USER_INFO},
                    {"key": f"{p}_cui_uid_cp", "type": T_VAL_COPY_STR, "fields": {"Source": f"$member:{uid_k}.Value", "Target": f"$member:{p}_cui.UserId", "WriteBack": False}},
                    {"key": f"{p}_icon_tex", "type": T_STATIC_TEX, "fields": {"PreferredProfile": "sRGB", "MipMaps": False}},
                    {"key": f"{p}_icon_cp", "type": T_VAL_COPY_URI, "fields": {"Source": f"$member:{p}_cui.IconURL", "Target": f"$member:{p}_icon_tex.URL", "WriteBack": False}},
                    {"key": f"{p}_icon_vis", "type": t_eq_drv("Uri"), "fields": {"TargetValue": f"$member:{p}_icon_tex.URL", "Target": f"$member:{p}_icon_raw.Enabled", "Invert": True}},
                    {"key": f"{p}_btn_bg", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Green"], "FalseValue": STYLE["Sub.Cyan"], "TargetField": f"$member:{p}_btn_add_btn.BaseColor"}},
                    {"key": f"{p}_btn_bg_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{in_k}.Value", "Target": f"$member:{p}_btn_bg.State", "WriteBack": False}},
                    {"key": f"{p}_btn_tc", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Hero.Green"], "FalseValue": STYLE["Hero.Cyan"], "TargetField": f"$member:{p}_btn_add_lbl_txt.Color"}},
                    {"key": f"{p}_btn_tc_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{in_k}.Value", "Target": f"$member:{p}_btn_tc.State", "WriteBack": False}},
                    {"key": f"{p}_btn_lbl", "type": t_bool_drv("string"), "fields": {"TrueValue": "追加済", "FalseValue": "追加", "TargetField": f"$member:{p}_btn_add_lbl_txt.Content"}},
                    {"key": f"{p}_btn_lbl_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{in_k}.Value", "Target": f"$member:{p}_btn_lbl.State", "WriteBack": False}},
                    {"key": f"{p}_act_uid_cp", "type": T_VAL_COPY_STR, "fields": {"Source": f"$member:{uid_k}.Value", "Target": f"$member:{p}_btn_add_uid_set.SetValue", "WriteBack": False}},
                    {"key": f"{p}_act_uname_cp", "type": T_VAL_COPY_STR, "fields": {"Source": f"$member:{uname_k}.Value", "Target": f"$member:{p}_btn_add_uname_set.SetValue", "WriteBack": False}},
                ],
            },
            {
                "slot": {"key": f"{p}_icon_box", "name": "IconBox"},
                "components": [
                    rect_comp(f"{p}_icon_rect"),
                    layout_elem(f"{p}_icon_le", MinWidth=34, PreferredWidth=34),
                    {"key": f"{p}_icon_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pc_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Neutrals.Dark"], "InteractionTarget": False}},
                    {"key": f"{p}_icon_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
                ],
                "children": [
                    {
                        "slot": {"key": f"{p}_icon_raw_slot", "name": "RawIcon"},
                        "components": [
                            rect_comp(f"{p}_icon_raw_rect"),
                            {"key": f"{p}_icon_raw", "type": T_RAW_IMAGE, "fields": {"Texture": f"$component:{p}_icon_tex", "PreserveAspect": True, "InteractionTarget": False}},
                        ],
                    }
                ],
            },
            text_slot(f"{p}_name", "UserName", content="", size=15.0, color=STYLE["Neutrals.Light"], layout={"MinWidth": 100, "FlexibleWidth": 1.0}, clip=True),
            button_slot(
                f"{p}_btn_add",
                "BtnToggleUser",
                "追加",
                "pc_sprite_sm",
                STYLE["Sub.Cyan"],
                text_color=STYLE["Hero.Cyan"],
                text_size=13.0,
                layout={"MinWidth": 64, "PreferredWidth": 64},
                extra_comps=[
                    {"key": f"{p}_btn_add_uid_set", "type": t_btn_set("string"), "fields": {"TargetValue": "$member:pc_vf_act_uid.Value", "SetValue": ""}},
                    {"key": f"{p}_btn_add_uname_set", "type": t_btn_set("string"), "fields": {"TargetValue": "$member:pc_vf_act_uname.Value", "SetValue": ""}},
                    {"key": f"{p}_btn_add_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pc_root", "PressedTag": "TRPGPl/Cmd.TogglePickedUser", "ExcludeDisabled": False}},
                ],
            ),
        ],
    }


def build_manifest() -> dict:
    data_slot = {
        "slot": {"key": "pc_data", "name": "Data"},
        "children": [
            {
                "slot": {"key": "pc_gm_slot", "name": "GM"},
                "components": [
                    {"key": "pc_dv_isgm", "type": t_dvv("bool"), "fields": {"VariableName": "World/TRPG.IsGM", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {
                        "key": "pc_uog_isgm",
                        "type": T_BOOL_UOG,
                        "fields": {
                            "Default": False,
                            "ExcludeHeadless": True,
                            "CreateOverrideOnWrite": True,
                            "ClearOnUserLeave": True,
                            "PersistentOverrides": False,
                            "Target": "$member:pc_dv_isgm.Value",
                        },
                    },
                    {"key": "pc_dv_isgm_any", "type": t_dvv("bool"), "fields": {"VariableName": "World/TRPG.IsGM.Any", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pc_cp_isgm_any", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pc_uog_isgm.Any", "Target": "$member:pc_dv_isgm_any.Value", "WriteBack": False}},
                    {"key": "pc_dv_gm", "type": t_drv(USER_T), "fields": {"VariableName": "World/TRPG.GM", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pc_cui_gm", "type": T_CLOUD_USER_INFO},
                    {"key": "pc_dv_gm_id", "type": t_df("string"), "fields": {"VariableName": "World/TRPG.GM.Id", "TargetField": "$member:pc_cui_gm.UserId", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pc_dv_gm_name", "type": t_dvv("string"), "fields": {"VariableName": "World/TRPG.GM.Name", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pc_cp_gm_name", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:pc_cui_gm.Username", "Target": "$member:pc_dv_gm_name.Value", "WriteBack": False}},
                    {"key": "pc_dv_gm_icon", "type": t_dvv("Uri"), "fields": {"VariableName": "World/TRPG.GM.IconUri", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pc_cp_gm_icon", "type": T_VAL_COPY_URI, "fields": {"Source": "$member:pc_cui_gm.IconURL", "Target": "$member:pc_dv_gm_icon.Value", "WriteBack": False}},
                    # Multi-user GM lists & summary DVs
                    {"key": "pc_gm_uids_list", "type": T_VAL_LIST_STR},
                    {"key": "pc_dv_gm_uids", "type": t_drv(SYNC_LIST_STR_T), "fields": {"VariableName": "World/TRPG.GM.UserIds", "Reference": "$member:pc_gm_uids_list.Values", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pc_dv_gm_uids_local", "type": t_drv(SYNC_LIST_STR_T), "fields": {"VariableName": "PlayerCfg/GMUserIds", "Reference": "$member:pc_gm_uids_list.Values", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pc_gm_unames_list", "type": T_VAL_LIST_STR},
                    {"key": "pc_dv_gm_unames", "type": t_drv(SYNC_LIST_STR_T), "fields": {"VariableName": "PlayerCfg/GMUserNames", "Reference": "$member:pc_gm_unames_list.Values", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pc_dv_gm_names", "type": t_dvv("string"), "fields": {"VariableName": "World/TRPG.GM.Names", "OverrideOnLink": False}, "initialFields": {"Value": ""}, "identityFields": ["VariableName"]},
                    {"key": "pc_dv_gm_cnt", "type": t_dvv("int"), "fields": {"VariableName": "World/TRPG.GM.Count", "OverrideOnLink": False}, "initialFields": {"Value": 0}, "identityFields": ["VariableName"]},
                    {"key": "pc_rf_null_user", "type": t_rf(USER_T)},
                ],
            },
            {
                "slot": {"key": "pc_global_slot", "name": "GlobalPL"},
                "components": [
                    {"key": "pc_dv_root", "type": t_drv(SLOT_T), "fields": {"VariableName": "World/TRPG.PlayerConfig.Root", "Reference": "$slot:pc_root", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pc_dv_ispl", "type": t_dvv("bool"), "fields": {"VariableName": "World/TRPG.IsPL", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pc_uov_ispl", "type": t_vuo("bool"), "fields": {"Default": False, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:pc_dv_ispl.Value"}},
                    {"key": "pc_dv_local_plnum", "type": t_dvv("int"), "fields": {"VariableName": "World/TRPG.LocalPLNumber", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pc_uov_local_plnum", "type": t_vuo("int"), "fields": {"Default": 0, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:pc_dv_local_plnum.Value"}},
                    # Client-local revision bumped AFTER _syncLocalRoles updates World/TRPG.IsPL.{n} (eliminates cross-module PLRev race)
                    {"key": "pc_dv_local_roles_rev", "type": t_dvv("int"), "fields": {"VariableName": "World/TRPG.LocalRolesRev", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pc_uov_local_roles_rev", "type": t_vuo("int"), "fields": {"Default": 0, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:pc_dv_local_roles_rev.Value"}},
                    {"key": "pc_dv_pl_count", "type": t_dvv("int"), "fields": {"VariableName": "World/TRPG.PL.Count", "OverrideOnLink": False}, "initialFields": {"Value": 0}, "identityFields": ["VariableName"]},
                    {"key": "pc_dv_pl_rev", "type": t_dvv("int"), "fields": {"VariableName": "World/TRPG.PL.Revision", "OverrideOnLink": False}, "initialFields": {"Value": 1}, "identityFields": ["VariableName"]},
                    {"key": "pc_vf_add_pl_req", "type": t_vf("int"), "initialFields": {"Value": 0}},
                    {"key": "pc_vf_rem_pl_req", "type": t_vf("int"), "initialFields": {"Value": 0}},
                    {"key": "pc_dv_pl_list", "type": t_drv(SLOT_T), "fields": {"VariableName": "World/TRPG.PL.List", "Reference": "$slot:pc_pl_list", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pc_vf_act_int", "type": t_vf("int"), "initialFields": {"Value": 0}},
                    {"key": "pc_uov_act_int", "type": t_vuo("int"), "fields": {"Default": 0, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:pc_vf_act_int.Value"}},
                    # Client-local EditMode (OFF hides ALL action buttons except the Edit toggle itself)
                    {"key": "pc_dv_edit_mode", "type": t_dvv("bool"), "fields": {"VariableName": "PlayerCfg/IsEditMode", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "pc_uov_edit_mode", "type": t_vuo("bool"), "fields": {"Default": False, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:pc_dv_edit_mode.Value"}},
                    {"key": "pc_edit_btn_bg", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Yellow"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": "$member:pc_btn_edit_btn.BaseColor"}},
                    {"key": "pc_edit_btn_bg_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pc_dv_edit_mode.Value", "Target": "$member:pc_edit_btn_bg.State", "WriteBack": False}},
                    {"key": "pc_edit_btn_lbl", "type": t_bool_drv("string"), "fields": {"TrueValue": "完了", "FalseValue": "編集", "TargetField": "$member:pc_btn_edit_lbl_txt.Content"}},
                    {"key": "pc_edit_btn_lbl_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pc_dv_edit_mode.Value", "Target": "$member:pc_edit_btn_lbl.State", "WriteBack": False}},
                    # Client-local session user picker state (-1: closed, 0: GM, >=1: PL{n})
                    {"key": "pc_vf_pick_target", "type": t_vf("int"), "initialFields": {"Value": -1}},
                    {"key": "pc_uov_pick_target", "type": t_vuo("int"), "fields": {"Default": -1, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:pc_vf_pick_target.Value"}},
                    {"key": "pc_vf_act_uid", "type": t_vf("string"), "initialFields": {"Value": ""}},
                    {"key": "pc_uov_act_uid", "type": t_vuo("string"), "fields": {"Default": "", "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:pc_vf_act_uid.Value"}},
                    {"key": "pc_vf_act_uname", "type": t_vf("string"), "initialFields": {"Value": ""}},
                    {"key": "pc_uov_act_uname", "type": t_vuo("string"), "fields": {"Default": "", "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:pc_vf_act_uname.Value"}},
                    {"key": "pc_vf_users_rev", "type": t_vf("int"), "initialFields": {"Value": 1}},
                    {"key": "pc_vf_ref_users_req", "type": t_vf("int"), "initialFields": {"Value": 0}},
                    {"key": "pc_eq_main_vis", "type": t_eq_drv("int"), "fields": {"TargetValue": "$member:pc_vf_pick_target.Value", "Reference": -1, "Target": "$slot-member:pc_main_view.IsActive"}},
                    {"key": "pc_eq_pick_vis", "type": t_eq_drv("int"), "fields": {"TargetValue": "$member:pc_vf_pick_target.Value", "Reference": -1, "Invert": True, "Target": "$slot-member:pc_picker_view.IsActive"}},
                    # Picker header title: "GM に追加" (target==0) vs "PL{n} に追加" (target>=1)
                    {"key": "pc_vf_pick_isgm", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "pc_eq_pick_isgm", "type": t_eq_drv("int"), "fields": {"TargetValue": "$member:pc_vf_pick_target.Value", "Reference": 0, "Target": "$member:pc_vf_pick_isgm.Value"}},
                    {"key": "pc_vf_pick_pl_title", "type": t_vf("string"), "initialFields": {"Value": ""}},
                    {"key": "pc_fmt_pick_pl_title", "type": T_FMT, "fields": {"Format": "PL{0} にユーザーを追加", "Sources": ["$member:pc_vf_pick_target.Value"], "Text": "$member:pc_vf_pick_pl_title.Value"}, "identityFields": ["Format"]},
                    {"key": "pc_drv_pick_title", "type": t_bool_drv("string"), "fields": {"TrueValue": "GM にユーザーを追加", "FalseValue": "PL にユーザーを追加", "TargetField": "$member:pc_pick_title_txt.Content"}},
                    {"key": "pc_cp_pick_title_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pc_vf_pick_isgm.Value", "Target": "$member:pc_drv_pick_title.State", "WriteBack": False}},
                    {"key": "pc_cp_pick_title_fv", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:pc_vf_pick_pl_title.Value", "Target": "$member:pc_drv_pick_title.FalseValue", "WriteBack": False}},
                    # UI header formatters
                    {"key": "pc_plcnt_fmt", "type": T_FMT, "fields": {"Format": "PL枠: {0}人", "Sources": ["$member:pc_dv_pl_count.Value"], "Text": "$member:pc_top_plcnt_txt.Content"}, "identityFields": ["Format"]},
                    {"key": "pc_gmcnt_fmt", "type": T_FMT, "fields": {"Format": "{0}人", "Sources": ["$member:pc_dv_gm_cnt.Value"], "Text": "$member:pc_gm_cnt_lbl_txt.Content"}, "identityFields": ["Format"]},
                    {"key": "pc_gm_empty_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
                    {"key": "pc_gm_empty_eq", "type": t_eq_drv("int"), "fields": {"TargetValue": "$member:pc_dv_gm_cnt.Value", "Reference": 0, "Target": "$member:pc_gm_empty_vf.Value"}},
                    {"key": "pc_gm_names_disp", "type": t_bool_drv("string"), "fields": {"TrueValue": "<color=#6E7785>未設定</color>", "FalseValue": "", "TargetField": "$member:pc_gm_names_txt.Content"}},
                    {"key": "pc_gm_names_disp_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pc_gm_empty_vf.Value", "Target": "$member:pc_gm_names_disp.State", "WriteBack": False}},
                    {"key": "pc_gm_names_disp_fv", "type": T_VAL_COPY_STR, "fields": {"Source": "$member:pc_dv_gm_names.Value", "Target": "$member:pc_gm_names_disp.FalseValue", "WriteBack": False}},
                    {"key": "pc_gm_btn_bg", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Purple"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": "$member:pc_gm_btn_seat_btn.BaseColor"}},
                    {"key": "pc_gm_btn_bg_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pc_dv_isgm.Value", "Target": "$member:pc_gm_btn_bg.State", "WriteBack": False}},
                    {"key": "pc_gm_btn_lbl", "type": t_bool_drv("string"), "fields": {"TrueValue": "離脱", "FalseValue": "参加", "TargetField": "$member:pc_gm_btn_seat_lbl_txt.Content"}},
                    {"key": "pc_gm_btn_lbl_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pc_dv_isgm.Value", "Target": "$member:pc_gm_btn_lbl.State", "WriteBack": False}},
                    {"key": "pc_gm_icon_tex", "type": T_STATIC_TEX, "fields": {"PreferredProfile": "sRGB", "MipMaps": False}},
                    {"key": "pc_gm_icon_cp", "type": T_VAL_COPY_URI, "fields": {"Source": "$member:pc_dv_gm_icon.Value", "Target": "$member:pc_gm_icon_tex.URL", "WriteBack": False}},
                    {"key": "pc_gm_icon_vis", "type": t_eq_drv("Uri"), "fields": {"TargetValue": "$member:pc_gm_icon_tex.URL", "Target": "$member:pc_gm_icon_raw.Enabled", "Invert": True}},
                    # Keep Templates & Staging inactive declaratively
                    {"key": "pc_vf_false", "type": t_vf("bool"), "fields": {"Value": False}},
                    {"key": "pc_cp_tpl_inactive", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pc_vf_false.Value", "Target": "$slot-member:pc_templates.IsActive", "WriteBack": False}},
                    {"key": "pc_cp_stg_inactive", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pc_vf_false.Value", "Target": "$slot-member:pc_staging.IsActive", "WriteBack": False}},
                ],
            },
            {"slot": {"key": "pc_pl_list", "name": "PLs"}},
        ],
    }

    top_bar = {
        "slot": {"key": "pc_top_bar", "name": "TopBar"},
        "components": [
            rect_comp("pc_top_rect"),
            layout_elem("pc_top_le", MinHeight=38, PreferredHeight=38),
            {"key": "pc_top_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pc_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.10, 0.12, 0.17, 1.0], "InteractionTarget": False}},
            {"key": "pc_top_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 4, "PaddingBottom": 4, "PaddingLeft": 7, "PaddingRight": 7, "Spacing": 5, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [
            {
                "slot": {"key": "pc_top_acc", "name": "Accent"},
                "components": [rect_comp("pc_top_acc_rect"), layout_elem("pc_top_acc_le", MinWidth=4, PreferredWidth=4), {"key": "pc_top_acc_img", "type": T_IMAGE, "fields": {"Tint": STYLE["Hero.Purple"], "InteractionTarget": False}}],
            },
            text_slot("pc_top_title", "Title", content="プレイヤー設定", size=16.0, color=STYLE["Neutrals.Light"], layout={"MinWidth": 110, "FlexibleWidth": 1.0}),
            text_slot("pc_top_plcnt", "PLCountLabel", content="PL枠: 4人", size=12.5, color=STYLE["Neutrals.Sub"], h_align="Right", layout={"MinWidth": 58, "PreferredWidth": 58}),
            button_slot(
                "pc_btn_addpl",
                "BtnAddPL",
                "+PL",
                "pc_sprite_sm",
                STYLE["Sub.Cyan"],
                text_color=STYLE["Hero.Cyan"],
                text_size=12.5,
                layout={"MinWidth": 42, "PreferredWidth": 42},
                extra_comps=[
                    {"key": "pc_addpl_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pc_root", "PressedTag": "TRPGPl/Cmd.AddPL", "ExcludeDisabled": False}},
                    {"key": "pc_addpl_evis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "PlayerCfg/IsEditMode", "Target": "$slot-member:pc_btn_addpl.IsActive", "DefaultValue": False}, "identityFields": ["VariableName"]},
                ],
            ),
            button_slot(
                "pc_btn_rempl",
                "BtnRemovePL",
                "-PL",
                "pc_sprite_sm",
                STYLE["Sub.Red"],
                text_color=STYLE["Hero.Red"],
                text_size=12.5,
                layout={"MinWidth": 42, "PreferredWidth": 42},
                extra_comps=[
                    {"key": "pc_rempl_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pc_root", "PressedTag": "TRPGPl/Cmd.RemovePL", "ExcludeDisabled": False}},
                    {"key": "pc_rempl_evis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "PlayerCfg/IsEditMode", "Target": "$slot-member:pc_btn_rempl.IsActive", "DefaultValue": False}, "identityFields": ["VariableName"]},
                ],
            ),
            button_slot(
                "pc_btn_edit",
                "BtnEditMode",
                "編集",
                "pc_sprite_sm",
                STYLE["Neutrals.Mid"],
                text_color=STYLE["Hero.Yellow"],
                text_size=13.0,
                layout={"MinWidth": 50, "PreferredWidth": 50},
                extra_comps=[
                    {"key": "pc_btn_edit_tog", "type": T_BTN_TOGGLE, "fields": {"TargetValue": "$member:pc_dv_edit_mode.Value"}},
                ],
            ),
        ],
    }

    gm_card = {
        "slot": {"key": "pc_gm_wrap", "name": "GMRowWrap"},
        "components": [
            rect_comp("pc_gm_wrap_rect"),
            layout_elem("pc_gm_wrap_le", MinHeight=44, PreferredHeight=44),
            {"key": "pc_gm_wrap_hlay", "type": T_HLAYOUT, "fields": {"PaddingLeft": 5, "PaddingRight": 5, "ForceExpandWidth": True, "ForceExpandHeight": True}},
        ],
        "children": [
            {
                "slot": {"key": "pc_gm_card", "name": "GMCard"},
                "components": [
                    rect_comp("pc_gm_rect"),
                    layout_elem("pc_gm_le", FlexibleWidth=1.0),
                    {"key": "pc_gm_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pc_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.13, 0.11, 0.20, 1.0], "InteractionTarget": False}},
                    {"key": "pc_gm_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 4, "PaddingBottom": 4, "PaddingLeft": 5, "PaddingRight": 6, "Spacing": 5, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                ],
                "children": [
                    {
                        "slot": {"key": "pc_gm_acc", "name": "Accent"},
                        "components": [rect_comp("pc_gm_acc_rect"), layout_elem("pc_gm_acc_le", MinWidth=4, PreferredWidth=4), {"key": "pc_gm_acc_img", "type": T_IMAGE, "fields": {"Tint": STYLE["Hero.Purple"], "InteractionTarget": False}}],
                    },
                    {
                        "slot": {"key": "pc_gm_badge", "name": "Badge"},
                        "components": [rect_comp("pc_gm_bdg_rect"), layout_elem("pc_gm_bdg_le", MinWidth=42, PreferredWidth=42), {"key": "pc_gm_bdg_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pc_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Purple"], "InteractionTarget": False}}],
                        "children": [text_slot("pc_gm_bdg_lbl", "Label", content="GM", size=14.0, color=STYLE["Hero.Purple"], h_align="Center")],
                    },
                    {
                        "slot": {"key": "pc_gm_icon_box", "name": "IconBox"},
                        "components": [
                            rect_comp("pc_gm_ib_rect"),
                            layout_elem("pc_gm_ib_le", MinWidth=36, PreferredWidth=36),
                            {"key": "pc_gm_ib_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pc_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Neutrals.Dark"], "InteractionTarget": False}},
                            {"key": "pc_gm_ib_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
                        ],
                        "children": [
                            {
                                "slot": {"key": "pc_gm_icon_raw_slot", "name": "RawIcon"},
                                "components": [
                                    rect_comp("pc_gm_ir_rect"),
                                    {"key": "pc_gm_icon_raw", "type": T_RAW_IMAGE, "fields": {"Texture": "$component:pc_gm_icon_tex", "PreserveAspect": True, "InteractionTarget": False}},
                                ],
                            }
                        ],
                    },
                    text_slot(
                        "pc_gm_names",
                        "GMNames",
                        content="<color=#6E7785>未設定</color>",
                        size=15.0,
                        color=STYLE["Neutrals.Light"],
                        layout={"MinWidth": 70, "FlexibleWidth": 1.0},
                        clip=True,
                    ),
                    text_slot("pc_gm_cnt_lbl", "GMCountLabel", content="0人", size=12.5, color=STYLE["Hero.Purple"], h_align="Right", layout={"MinWidth": 28, "PreferredWidth": 28}),
                    button_slot(
                        "pc_gm_btn_seat",
                        "BtnToggleGM",
                        "参加",
                        "pc_sprite_sm",
                        STYLE["Neutrals.Mid"],
                        text_color=STYLE["Hero.Purple"],
                        text_size=12.5,
                        layout={"MinWidth": 48, "PreferredWidth": 48},
                        extra_comps=[
                            {"key": "pc_gm_seat_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pc_root", "PressedTag": "TRPGPl/Cmd.ToggleGM", "ExcludeDisabled": False}},
                            {"key": "pc_gm_seat_evis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "PlayerCfg/IsEditMode", "Target": "$slot-member:pc_gm_btn_seat.IsActive", "DefaultValue": False}, "identityFields": ["VariableName"]},
                        ],
                    ),
                    button_slot(
                        "pc_gm_btn_pick",
                        "BtnPickGM",
                        "+追加",
                        "pc_sprite_sm",
                        STYLE["Sub.Green"],
                        text_color=STYLE["Hero.Green"],
                        text_size=12.0,
                        layout={"MinWidth": 54, "PreferredWidth": 54},
                        extra_comps=[
                            {"key": "pc_gm_pick_set", "type": t_btn_set("int"), "fields": {"TargetValue": "$member:pc_vf_pick_target.Value", "SetValue": 0}},
                            {"key": "pc_gm_pick_evis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "PlayerCfg/IsEditMode", "Target": "$slot-member:pc_gm_btn_pick.IsActive", "DefaultValue": False}, "identityFields": ["VariableName"]},
                        ],
                    ),
                    button_slot(
                        "pc_gm_btn_clr",
                        "BtnClearGM",
                        "解除",
                        "pc_sprite_sm",
                        STYLE["Sub.Red"],
                        text_color=STYLE["Hero.Red"],
                        text_size=12.0,
                        layout={"MinWidth": 44, "PreferredWidth": 44},
                        extra_comps=[
                            {"key": "pc_gm_clr_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pc_root", "PressedTag": "TRPGPl/Cmd.ClearGM", "ExcludeDisabled": False}},
                            {"key": "pc_gm_clr_evis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "PlayerCfg/IsEditMode", "Target": "$slot-member:pc_gm_btn_clr.IsActive", "DefaultValue": False}, "identityFields": ["VariableName"]},
                        ],
                    ),
                ],
            }
        ],
    }

    main_view = {
        "slot": {"key": "pc_main_view", "name": "MainView"},
        "components": [
            rect_comp("pc_main_rect"),
            layout_elem("pc_main_le", FlexibleHeight=1.0),
            {"key": "pc_main_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 6, "ForceExpandWidth": True, "ForceExpandHeight": False}},
        ],
        "children": [
            gm_card,
            scroll_box("pc_pl_scroll", "PLScroll", "pc_pl_container", spacing=5.0, padding=5.0, layout={"FlexibleHeight": 1.0}, bg_color=[0.06, 0.07, 0.10, 0.95], sprite_key="pc_sprite_sm"),
        ],
    }

    picker_view = {
        "slot": {"key": "pc_picker_view", "name": "UserPickerView"},
        "components": [
            rect_comp("pc_pick_rect"),
            layout_elem("pc_pick_le", FlexibleHeight=1.0),
            {"key": "pc_pick_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 6, "ForceExpandWidth": True, "ForceExpandHeight": False}},
        ],
        "children": [
            {
                "slot": {"key": "pc_pick_hdr", "name": "PickerHeader"},
                "components": [
                    rect_comp("pc_phdr_rect"),
                    layout_elem("pc_phdr_le", MinHeight=36, PreferredHeight=36),
                    {"key": "pc_phdr_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pc_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.11, 0.14, 0.19, 1.0], "InteractionTarget": False}},
                    {"key": "pc_phdr_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 4, "PaddingBottom": 4, "PaddingLeft": 8, "PaddingRight": 6, "Spacing": 5, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                ],
                "children": [
                    text_slot("pc_pick_title", "PickerTitle", content="ユーザーを追加", size=14.5, color=STYLE["Hero.Green"], layout={"MinWidth": 120, "FlexibleWidth": 1.0}, clip=True),
                    button_slot(
                        "pc_pick_btn_ref",
                        "BtnRefreshUsers",
                        "更新",
                        "pc_sprite_sm",
                        STYLE["Neutrals.Mid"],
                        text_size=12.5,
                        layout={"MinWidth": 48, "PreferredWidth": 48},
                        extra_comps=[{"key": "pc_pick_ref_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pc_root", "PressedTag": "TRPGPl/Cmd.RefreshUsers", "ExcludeDisabled": False}}],
                    ),
                    button_slot(
                        "pc_pick_btn_back",
                        "BtnBack",
                        "戻る",
                        "pc_sprite_sm",
                        STYLE["Sub.Cyan"],
                        text_color=STYLE["Hero.Cyan"],
                        text_size=12.5,
                        layout={"MinWidth": 52, "PreferredWidth": 52},
                        extra_comps=[{"key": "pc_pick_back_set", "type": t_btn_set("int"), "fields": {"TargetValue": "$member:pc_vf_pick_target.Value", "SetValue": -1}}],
                    ),
                ],
            },
            scroll_box("pc_usr_scroll", "UserScroll", "pc_usr_container", spacing=5.0, padding=5.0, layout={"FlexibleHeight": 1.0}, bg_color=[0.06, 0.07, 0.10, 0.95], sprite_key="pc_sprite_sm"),
        ],
    }

    canvas = {
        "slot": {"key": "pc_canvas", "name": "Canvas"},
        "components": [
            {"key": "pc_canvas_comp", "type": T_CANVAS, "fields": {"Size": [0.43, 0.323], "UnitScale": 1000.0, "PixelScale": 1.0, "AcceptRemoteTouch": True, "IgnoreTouchesFromBehind": True}},
            {"key": "pc_vf_canvas_pos", "type": t_vf("float3"), "initialFields": {"Value": [0.0, 0.0, 0.0]}},
            {"key": "pc_cp_canvas_pos", "type": t_val_copy("float3"), "fields": {"Source": "$member:pc_vf_canvas_pos.Value", "Target": "$slot-member:pc_canvas.Position", "WriteBack": False}},
            {"key": "pc_canvas_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 10, "PaddingBottom": 10, "PaddingLeft": 10, "PaddingRight": 10, "Spacing": 6, "ForceExpandWidth": True, "ForceExpandHeight": False}},
        ],
        "children": [
            *build_backdrop_nodes("pc", "pc_sprite_lg", STYLE["Neutrals.Dark"]),
            top_bar,
            main_view,
            picker_view,
        ],
    }

    templates = {
        "slot": {"key": "pc_templates", "name": "Templates"},
        "components": [
            {"key": "pc_tpl_world_blk", "type": T_DV_SPACE, "fields": {"SpaceName": "World", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            {"key": "pc_tpl_pc_blk", "type": T_DV_SPACE, "fields": {"SpaceName": "PlayerCfg", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
        ],
        "children": [
            build_tpl_pl_slot(),
            build_tpl_player_row(),
            build_tpl_session_user_row(),
        ],
    }

    staging = {
        "slot": {"key": "pc_staging", "name": "Staging"},
        "components": [
            {"key": "pc_staging_blk", "type": T_DV_SPACE, "fields": {"SpaceName": "World", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
        ],
    }

    return {
        "schemaVersion": "1",
        "ownership": {"key": "trpg_player_config"},
        "slot": {
            "key": "pc_root",
            "name": "TRPGPlayerConfig",
            "parent": workspace_parent("player_config"),
            "position": [-1.85, 1.35, 4.6],
            "rotation": [0.0, 0.0, 0.0, 1.0],
            "scale": [1.0, 1.0, 1.0],
        },
        "components": [
            {"key": "pc_obj_root", "type": T_OBJ_ROOT},
            {"key": "pc_grabbable", "type": T_GRABBABLE, "fields": {"Scalable": True}},
            {"key": "pc_space", "type": T_DV_SPACE, "fields": {"SpaceName": "PlayerCfg", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
        ],
        "children": [
            build_shared_assets("pc"),
            data_slot,
            canvas,
            templates,
            staging,
            {"slot": {"key": "pc_flux", "name": "Flux"}},
        ],
        "tests": [
            {
                "name": "player-config-structure",
                "assertions": [
                    {"target": "$slot:pc_root", "exists": True},
                    {"target": "$slot:pc_canvas", "exists": True},
                    {"target": "$slot:pc_pl_list", "exists": True},
                    {"target": "$slot:pc_pl_container", "exists": True},
                    {"target": "$member:pc_dv_isgm.VariableName", "expected": "World/TRPG.IsGM"},
                    {"target": "$member:pc_dv_gm.VariableName", "expected": "World/TRPG.GM"},
                    {"target": "$member:pc_dv_ispl.VariableName", "expected": "World/TRPG.IsPL"},
                    {"target": "$member:pc_dv_pl_count.VariableName", "expected": "World/TRPG.PL.Count"},
                ],
            }
        ],
    }


def main():
    write_manifest(OUT_PATH, build_manifest())


if __name__ == "__main__":
    main()
