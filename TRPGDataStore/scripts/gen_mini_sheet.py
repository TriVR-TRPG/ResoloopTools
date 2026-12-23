#!/usr/bin/env python3
"""Generate content/mini-sheet.json for TRPGMiniSheet (zero-Flux handheld character card)."""
from __future__ import annotations

from pathlib import Path
from uix_helpers import (
    STYLE,
    T_CANVAS,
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
    numeric_input_slot,
    rect_comp,
    scrollable_text_input_slot,
    t_bool_drv,
    t_btn_shift,
    t_df,
    t_drv_drv,
    t_dvv_drv,
    t_eq_drv,
    t_val_copy,
    t_vf,
    text_input_slot,
    text_slot,
    write_manifest,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT_DIR / "content" / "mini-sheet.json"


def _bind_path(
    comps: list[dict],
    key: str,
    ty: str,
    base_ref: str,
    has_base_ref: str,
    fmt: str,
    target_ref: str,
    is_ref: bool = False,
    read_only: bool = False,
    default_val=None,
):
    """Bind a WorldByName path, keeping VariableName == '' whenever has_base_ref is False."""
    if read_only:
        ctype = t_drv_drv(ty) if is_ref else t_dvv_drv(ty)
        fields: dict = {"Target": target_ref}
        if not is_ref and default_val is not None:
            fields["DefaultValue"] = default_val
    else:
        ctype = t_df(ty)
        fields = {"TargetField": target_ref, "OverrideOnLink": False}
    comps.append({"key": key, "type": ctype, "fields": fields})
    comps.extend(
        [
            {"key": f"{key}_vn", "type": T_FMT, "fields": {"Format": "", "Sources": [base_ref], "Text": f"$member:{key}.VariableName"}},
            {"key": f"{key}_vn_gate", "type": t_bool_drv("string"), "fields": {"TrueValue": fmt, "FalseValue": "", "TargetField": f"$member:{key}_vn.Format"}},
            {"key": f"{key}_vn_gate_st", "type": t_val_copy("bool"), "fields": {"Source": has_base_ref, "Target": f"$member:{key}_vn_gate.State", "WriteBack": False}},
        ]
    )


def _nonempty_str_comps(prefix: str, target_member: str, out_vf_key: str) -> list[dict]:
    """Compute (target != '' AND target != null) so NullOnWhitespace empty inputs stay gated."""
    ne_empty = f"{prefix}_ne_empty_vf"
    ne_null = f"{prefix}_ne_null_vf"
    return [
        {"key": ne_empty, "type": t_vf("bool"), "initialFields": {"Value": True}},
        {"key": ne_null, "type": t_vf("bool"), "initialFields": {"Value": True}},
        {"key": f"{prefix}_ne_empty_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": target_member, "Reference": "", "Invert": True, "Target": f"$member:{ne_empty}.Value"}},
        {"key": f"{prefix}_ne_null_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": target_member, "Invert": True, "Target": f"$member:{ne_null}.Value"}},
        {"key": out_vf_key, "type": t_vf("bool"), "initialFields": {"Value": True}},
        {
            "key": f"{prefix}_nonempty_cond",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "All",
                "Target": f"$member:{out_vf_key}.Value",
                "Conditions": [{"Field": f"$member:{ne_empty}.Value"}, {"Field": f"$member:{ne_null}.Value"}],
            },
        },
    ]


def build_stat_slot_row(idx: int, default_stat: str, stat_base_ref: str, has_sg_ref: str) -> dict:
    p = f"ms_st{idx}"
    val_ref = f"$member:{p}_val_in_parser.ParsedValue"
    max_vf = f"{p}_max_vf"
    path_vf = f"{p}_path_vf"
    has_name_vf = f"{p}_has_name_vf"
    has_path_vf = f"{p}_has_path_vf"
    bind_comps: list[dict] = [
        {"key": max_vf, "type": t_vf("int"), "initialFields": {"Value": 0}},
        {"key": path_vf, "type": t_vf("string"), "initialFields": {"Value": ""}},
        *_nonempty_str_comps(f"{p}_name", f"$member:{p}_name_in_txt.Content", has_name_vf),
        {"key": has_path_vf, "type": t_vf("bool"), "initialFields": {"Value": True}},
        {
            "key": f"{p}_has_path_cond",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "All",
                "Target": f"$member:{has_path_vf}.Value",
                "Conditions": [{"Field": has_sg_ref}, {"Field": f"$member:{has_name_vf}.Value"}],
            },
        },
        {
            "key": f"{p}_path_fmt",
            "type": T_FMT,
            "fields": {
                "Format": "{0}.{1}",
                "Sources": [stat_base_ref, f"$member:{p}_name_in_txt.Content"],
                "Text": f"$member:{path_vf}.Value",
            },
            "identityFields": ["Format"],
        },
        {"key": f"{p}_max_fmt", "type": T_FMT, "fields": {"Format": "/{0}", "Sources": [f"$member:{max_vf}.Value"], "Text": f"$member:{p}_max_lbl_txt.Content"}, "identityFields": ["Format"]},
    ]
    _bind_path(bind_comps, f"{p}_val_bi", "int", f"$member:{path_vf}.Value", f"$member:{has_path_vf}.Value", "{0}.Value", val_ref)
    _bind_path(bind_comps, f"{p}_max_ro", "int", f"$member:{path_vf}.Value", f"$member:{has_path_vf}.Value", "{0}.Max", f"$member:{max_vf}.Value", read_only=True, default_val=0)
    _bind_path(bind_comps, f"{p}_smax_ro", "bool", f"$member:{path_vf}.Value", f"$member:{has_path_vf}.Value", "{0}.ShowMax", f"$slot-member:{p}_max_lbl.IsActive", read_only=True, default_val=False)

    def sbtn(bk: str, nm: str, lbl: str, delta: int, bg: list[float], w: float = 34.0) -> dict:
        return button_slot(
            bk,
            nm,
            lbl,
            "ms_sprite_sm",
            bg,
            text_size=14.0,
            layout={"MinWidth": w, "PreferredWidth": w},
            extra_comps=[{"key": f"{bk}_sh", "type": t_btn_shift("int"), "fields": {"TargetValue": val_ref, "Delta": delta, "Min": -9999, "Max": 99999}}],
        )

    return {
        "slot": {"key": f"{p}_row", "name": f"StatRow_{idx}"},
        "components": [
            rect_comp(f"{p}_rect"),
            layout_elem(f"{p}_le", MinHeight=38, PreferredHeight=38),
            {"key": f"{p}_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:ms_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.11, 0.13, 0.18, 1.0], "InteractionTarget": False}},
            {"key": f"{p}_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 4, "PaddingBottom": 4, "PaddingLeft": 6, "PaddingRight": 6, "Spacing": 4, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [
            {"slot": {"key": f"{p}_bindings", "name": "RowBindings"}, "components": bind_comps},
            text_input_slot(f"{p}_name_in", "StatName", "ms_sprite_sm", placeholder="項目", initial_text=default_stat, text_size=13.5, bg_color=STYLE["Neutrals.Dark"], layout={"MinWidth": 108, "PreferredWidth": 114}),
            sbtn(f"{p}_m5", "BtnM5", "-5", -5, STYLE["Sub.Red"], w=34),
            sbtn(f"{p}_m1", "BtnM1", "-1", -1, STYLE["Sub.Red"], w=30),
            {
                "slot": {"key": f"{p}_vbox", "name": "ValueBox"},
                "components": [
                    rect_comp(f"{p}_vbox_rect"),
                    layout_elem(f"{p}_vbox_le", MinWidth=78, FlexibleWidth=1.0),
                    {"key": f"{p}_vbox_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 2, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                ],
                "children": [
                    numeric_input_slot(f"{p}_val_in", "ValInput", "int", "ms_sprite_sm", initial_val=0, text_size=16.0, text_color=STYLE["Hero.Cyan"], bg_color=STYLE["Neutrals.Dark"], layout={"MinWidth": 46, "FlexibleWidth": 1.0}),
                    text_slot(f"{p}_max_lbl", "MaxLabel", content="/0", size=14.0, color=STYLE["Neutrals.Sub"], h_align="Left", layout={"MinWidth": 36, "PreferredWidth": 42}, clip=True),
                ],
            },
            sbtn(f"{p}_p1", "BtnP1", "+1", 1, STYLE["Sub.Green"], w=30),
            sbtn(f"{p}_p5", "BtnP5", "+5", 5, STYLE["Sub.Green"], w=34),
        ],
    }


def build_manifest() -> dict:
    bind_comps: list[dict] = [
        {"key": "ms_chr_path_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
        {"key": "ms_stat_base_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
        *_nonempty_str_comps("ms_grp", "$member:ms_grp_in_txt.Content", "ms_has_grp_vf"),
        *_nonempty_str_comps("ms_chr_in", "$member:ms_chr_in_txt.Content", "ms_has_chr_in_vf"),
        *_nonempty_str_comps("ms_sg_in", "$member:ms_sg_in_txt.Content", "ms_has_sg_in_vf"),
        {"key": "ms_has_chr_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
        {
            "key": "ms_has_chr_cond",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "All",
                "Target": "$member:ms_has_chr_vf.Value",
                "Conditions": [{"Field": "$member:ms_has_grp_vf.Value"}, {"Field": "$member:ms_has_chr_in_vf.Value"}],
            },
        },
        {"key": "ms_has_sg_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
        {
            "key": "ms_has_sg_cond",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "All",
                "Target": "$member:ms_has_sg_vf.Value",
                "Conditions": [{"Field": "$member:ms_has_chr_vf.Value"}, {"Field": "$member:ms_has_sg_in_vf.Value"}],
            },
        },
        {
            "key": "ms_chr_path_fmt",
            "type": T_FMT,
            "fields": {
                "Format": "World/TRPG.Chr.List.{0}.List.{1}",
                "Sources": ["$member:ms_grp_in_txt.Content", "$member:ms_chr_in_txt.Content"],
                "Text": "$member:ms_chr_path_vf.Value",
            },
            "identityFields": ["Format"],
        },
        {
            "key": "ms_stat_base_fmt",
            "type": T_FMT,
            "fields": {
                "Format": "{0}.List.{1}.List",
                "Sources": ["$member:ms_chr_path_vf.Value", "$member:ms_sg_in_txt.Content"],
                "Text": "$member:ms_stat_base_vf.Value",
            },
            "identityFields": ["Format"],
        },
    ]

    chr_path_ref = "$member:ms_chr_path_vf.Value"
    has_chr_ref = "$member:ms_has_chr_vf.Value"
    stat_base_ref = "$member:ms_stat_base_vf.Value"
    has_sg_ref = "$member:ms_has_sg_vf.Value"

    _bind_path(bind_comps, "ms_col_ro", "colorX", chr_path_ref, has_chr_ref, "{0}.Color", "$member:ms_hdr_frame_img.Tint", read_only=True, default_val=STYLE["Hero.Cyan"])
    _bind_path(bind_comps, "ms_img_ro", TEX_PROVIDER_T, chr_path_ref, has_chr_ref, "{0}.Image", "$member:ms_icon_raw.Texture", is_ref=True, read_only=True)
    _bind_path(bind_comps, "ms_name_ro", "string", chr_path_ref, has_chr_ref, "{0}.Name", "$member:ms_chr_name_txt.Content", read_only=True, default_val="(未接続)")
    _bind_path(bind_comps, "ms_kana_ro", "string", chr_path_ref, has_chr_ref, "{0}.NameKana", "$member:ms_chr_kana_txt.Content", read_only=True, default_val="")
    _bind_path(bind_comps, "ms_user_ro", "string", chr_path_ref, has_chr_ref, "{0}.UserName", "$member:ms_chr_user_txt.Content", read_only=True, default_val="")
    _bind_path(bind_comps, "ms_memo_bi", "string", chr_path_ref, has_chr_ref, "{0}.Memo", "$member:ms_memo_in_txt.Content")

    stat_rows = [build_stat_slot_row(idx, st_name, stat_base_ref, has_sg_ref) for idx, st_name in enumerate(["HP", "MP", "イニシアチブ"])]

    canvas = {
        "slot": {"key": "ms_canvas", "name": "Canvas"},
        "components": [
            {"key": "ms_canvas_comp", "type": T_CANVAS, "fields": {"Size": [0.44, 0.56], "UnitScale": 1000.0, "PixelScale": 1.0, "AcceptRemoteTouch": True, "IgnoreTouchesFromBehind": True}},
            {"key": "ms_canvas_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 12, "PaddingBottom": 12, "PaddingLeft": 12, "PaddingRight": 12, "Spacing": 8, "ForceExpandWidth": True, "ForceExpandHeight": False}},
        ],
        "children": [
            *build_backdrop_nodes("ms", "ms_sprite_lg", STYLE["Neutrals.Dark"]),
            {"slot": {"key": "ms_bindings", "name": "Bindings"}, "components": bind_comps},
            # Title & Path Selector
            text_slot("ms_title", "Title", content="手元ミニキャラシ (WorldDV直結)", size=16.0, color=STYLE["Hero.Cyan"], layout={"MinHeight": 24, "PreferredHeight": 24}),
            {
                "slot": {"key": "ms_target_row", "name": "TargetRow"},
                "components": [rect_comp("ms_tr_rect"), layout_elem("ms_tr_le", MinHeight=30, PreferredHeight=30), {"key": "ms_tr_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                "children": [
                    text_input_slot("ms_grp_in", "GroupInput", "ms_sprite_sm", placeholder="Group", initial_text="PC", text_size=13.0, bg_color=STYLE["Neutrals.Mid"], layout={"MinWidth": 70, "FlexibleWidth": 0.3}),
                    text_input_slot("ms_chr_in", "ChrInput", "ms_sprite_sm", placeholder="キャラ名", initial_text="アリシア", text_size=13.0, bg_color=STYLE["Neutrals.Mid"], layout={"MinWidth": 110, "FlexibleWidth": 0.45}),
                    text_input_slot("ms_sg_in", "StatGrpInput", "ms_sprite_sm", placeholder="ステG", initial_text="基本", text_size=13.0, bg_color=STYLE["Neutrals.Mid"], layout={"MinWidth": 70, "FlexibleWidth": 0.25}),
                ],
            },
            # Character Card Header
            {
                "slot": {"key": "ms_hdr_frame", "name": "ChrHeaderFrame"},
                "components": [
                    rect_comp("ms_hf_rect"),
                    layout_elem("ms_hf_le", MinHeight=84, PreferredHeight=84),
                    {"key": "ms_hdr_frame_img", "type": T_IMAGE, "fields": {"Sprite": "$component:ms_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Hero.Cyan"], "InteractionTarget": False}},
                    {"key": "ms_hf_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 3, "PaddingBottom": 3, "PaddingLeft": 3, "PaddingRight": 3, "ForceExpandWidth": True, "ForceExpandHeight": True}},
                ],
                "children": [
                    {
                        "slot": {"key": "ms_hdr_in", "name": "Inner"},
                        "components": [
                            rect_comp("ms_hi_rect"),
                            {"key": "ms_hi_img", "type": T_IMAGE, "fields": {"Sprite": "$component:ms_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Neutrals.Dark"], "InteractionTarget": False}},
                            {"key": "ms_hi_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 6, "PaddingBottom": 6, "PaddingLeft": 8, "PaddingRight": 8, "Spacing": 8, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                        ],
                        "children": [
                            {
                                "slot": {"key": "ms_icon_box", "name": "Icon"},
                                "components": [
                                    rect_comp("ms_ib_rect"),
                                    layout_elem("ms_ib_le", MinWidth=66, PreferredWidth=66),
                                    {"key": "ms_ib_img", "type": T_IMAGE, "fields": {"Sprite": "$component:ms_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Neutrals.Mid"], "InteractionTarget": False}},
                                    {"key": "ms_ib_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
                                ],
                                "children": [
                                    {
                                        "slot": {"key": "ms_icon_raw_slot", "name": "RawIcon"},
                                        "components": [
                                            rect_comp("ms_ir_rect"),
                                            {"key": "ms_icon_raw", "type": T_RAW_IMAGE, "fields": {"PreserveAspect": True, "InteractionTarget": False}},
                                            {"key": "ms_icon_raw_vis", "type": T_REF_EQ_TEX, "fields": {"TargetReference": "$member:ms_icon_raw.Texture", "Target": "$member:ms_icon_raw.Enabled", "Invert": True}},
                                        ],
                                    }
                                ],
                            },
                            {
                                "slot": {"key": "ms_info", "name": "Info"},
                                "components": [rect_comp("ms_inf_rect"), layout_elem("ms_inf_le", FlexibleWidth=1.0), {"key": "ms_inf_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 2, "ForceExpandWidth": True, "ForceExpandHeight": False}}],
                                "children": [
                                    text_slot("ms_chr_name", "ChrName", content="(未接続)", size=20.0, layout={"MinHeight": 26, "PreferredHeight": 26}, clip=True),
                                    text_slot("ms_chr_kana", "ChrKana", content="", size=12.0, color=STYLE["Neutrals.Sub"], layout={"MinHeight": 16, "PreferredHeight": 16}, clip=True),
                                    text_slot("ms_chr_user", "ChrUser", content="", size=13.0, color=STYLE["Hero.Yellow"], layout={"MinHeight": 18, "PreferredHeight": 18}, clip=True),
                                ],
                            },
                        ],
                    }
                ],
            },
            # 3 Live Stat Rows
            *stat_rows,
            # Memo box
            text_slot("ms_memo_lbl", "MemoLabel", content="メモ", size=13.0, color=STYLE["Neutrals.Sub"], layout={"MinHeight": 18, "PreferredHeight": 18}),
            scrollable_text_input_slot("ms_memo_in", "MemoInput", "ms_sprite_sm", placeholder="メモ...", text_size=14.0, bg_color=STYLE["Neutrals.Mid"], layout={"FlexibleHeight": 1.0}, min_scroll_h=96.0),
        ],
    }

    return {
        "schemaVersion": "1",
        "ownership": {"key": "trpg_mini_sheet"},
        "slot": {
            "key": "ms_root",
            "name": "TRPGMiniSheet",
            "parent": "Root",
            "position": [0.15, 1.35, 4.6],
            "rotation": [0.0, 0.0, 0.0, 1.0],
            "scale": [1.0, 1.0, 1.0],
            "runtimeRelocatable": True,
        },
        "components": [
            {"key": "ms_obj_root", "type": T_OBJ_ROOT},
            {"key": "ms_grabbable", "type": T_GRABBABLE, "fields": {"Scalable": True}},
        ],
        "children": [build_shared_assets("ms"), canvas],
        "tests": [
            {
                "name": "mini-sheet-structure",
                "assertions": [
                    {"target": "$slot:ms_root", "exists": True},
                    {"target": "$slot:ms_canvas", "exists": True},
                    {"target": "$member:ms_mat_front.ZWrite", "expected": "On"},
                    {"target": "$member:ms_mat_rear.Sidedness", "expected": "Back"},
                ],
            }
        ],
    }


def main():
    write_manifest(OUT_PATH, build_manifest())


if __name__ == "__main__":
    main()
