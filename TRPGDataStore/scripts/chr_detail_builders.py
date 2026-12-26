"""Shared character detail, template, and CoreState builders for TRPGCharacterPanel & TRPGCharacterSheet."""
from __future__ import annotations

from uix_helpers import (
    PRESET_PALETTE,
    SLOT_T,
    STYLE,
    SYNC_DICT_STR_SLOT_T,
    T_ASSET_RECV_TEX,
    T_BTN_TOGGLE,
    T_BTN_TRIG,
    T_BUTTON,
    T_CANVAS,
    T_DV_SPACE,
    T_FITTER,
    T_FMT,
    T_GRABBABLE,
    T_HLAYOUT,
    T_IMAGE,
    T_MASK,
    T_MULTI_BOOL,
    T_RAW_IMAGE,
    T_RECT,
    T_REF_DICT_STR_SLOT,
    T_REF_EQ_TEX,
    T_SCROLL,
    T_VLAYOUT,
    TEX_PROVIDER_T,
    build_backdrop_nodes,
    build_shared_assets,
    button_slot,
    icon_button_slot,
    layout_elem,
    make_color_driver,
    numeric_input_slot,
    rect_comp,
    scroll_box,
    scrollable_text_input_slot,
    t_bool_drv,
    t_btn_set,
    t_btn_shift,
    t_df,
    t_dr,
    t_drv,
    t_drv_drv,
    t_dvv,
    t_dvv_drv,
    t_eq_drv,
    t_rf,
    t_ruo,
    t_val_copy,
    t_vf,
    t_vuo,
    text_input_slot,
    text_slot,
)


T_BTN_REF_SET_SLOT = "[FrooxEngine]FrooxEngine.ButtonReferenceSet<[FrooxEngine]FrooxEngine.Slot>"
T_BTN_REF_SET_TEX = f"[FrooxEngine]FrooxEngine.ButtonReferenceSet<{TEX_PROVIDER_T}>"
T_REF_EQ_SLOT = f"[FrooxEngine]FrooxEngine.ReferenceEqualityDriver<{SLOT_T}>"
T_VAL_COPY_BOOL = t_val_copy("bool")
T_VAL_MULTI_BOOL = "[FrooxEngine]FrooxEngine.ValueMultiDriver<bool>"
T_OBJ_ROOT = "[FrooxEngine]FrooxEngine.ObjectRoot"
T_MESH_RENDERER = "[FrooxEngine]FrooxEngine.MeshRenderer"
T_QUAD_MESH = "[FrooxEngine]FrooxEngine.QuadMesh"
T_FRAME_MESH = "[FrooxEngine]FrooxEngine.FrameMesh"
T_UNLIT_MAT = "[FrooxEngine]FrooxEngine.UnlitMaterial"
T_REFL_MAT = "[FrooxEngine]FrooxEngine.ReflectionMaterial"
T_RTEX_PROV = "[FrooxEngine]FrooxEngine.RenderTextureProvider"
T_CAM_PORTAL = "[FrooxEngine]FrooxEngine.CameraPortal"
T_CAMERA = "[FrooxEngine]FrooxEngine.Camera"
T_LIGHT = "[FrooxEngine]FrooxEngine.Light"
T_TEXT_RENDERER = "[FrooxEngine]FrooxEngine.TextRenderer"
T_TEXT_UNLIT_MAT = "[FrooxEngine]FrooxEngine.TextUnlitMaterial"
T_SLIDER = "[FrooxEngine]FrooxEngine.Slider"
T_BOX_COL = "[FrooxEngine]FrooxEngine.BoxCollider"
T_CYL_COL = "[FrooxEngine]FrooxEngine.CylinderCollider"
T_SPH_COL = "[FrooxEngine]FrooxEngine.SphereCollider"
T_SPH_MESH = "[FrooxEngine]FrooxEngine.SphereMesh"
T_CYL_MESH = "[FrooxEngine]FrooxEngine.CylinderMesh"
T_TORUS_MESH = "[FrooxEngine]FrooxEngine.TorusMesh"
T_CONE_MESH = "[FrooxEngine]FrooxEngine.ConeMesh"
T_PBS = "[FrooxEngine]FrooxEngine.PBS_Metallic"
T_FRESNEL_MAT = "[FrooxEngine]FrooxEngine.FresnelMaterial"
T_SNAPPER = "[FrooxEngine]FrooxEngine.Snapper"
T_SNAP_TARGET = "[FrooxEngine]FrooxEngine.SnapTarget"
T_LOOK_AT_USER = "[FrooxEngine]FrooxEngine.LookAtUser"
T_REF_MULTI_SLOT = f"[FrooxEngine]FrooxEngine.ReferenceMultiDriver<{SLOT_T}>"
T_REF_MULTI_TEX = f"[FrooxEngine]FrooxEngine.ReferenceMultiDriver<{TEX_PROVIDER_T}>"
T_REF_COPY_TEX = f"[FrooxEngine]FrooxEngine.ReferenceCopy<{TEX_PROVIDER_T}>"
T_ITEX_META = "[FrooxEngine]FrooxEngine.ITexture2DAssetMetadata"
T_UIX_SLIDER_F = "[FrooxEngine]FrooxEngine.UIX.Slider<float>"
T_F3_TO_F2 = "[FrooxEngine]FrooxEngine.Float3ToFloat2SwizzleDriver"
T_ASSET_PROXY_TEX = "[FrooxEngine]FrooxEngine.AssetProxy<[FrooxEngine]FrooxEngine.ITexture2D>"
APL_ON_BG = [0.56, 0.34, 0.14, 1.0]
APL_ON_TXT = [1.0, 0.92, 0.72, 1.0]

STATE_COLOR_PALETTE: list[tuple[str, list[float]]] = [
    ("Warn", [0.98, 0.82, 0.24, 1.0]),
    ("Crit", [0.95, 0.24, 0.26, 1.0]),
    ("Down", [0.30, 0.31, 0.36, 1.0]),
    ("Poison", [0.72, 0.34, 0.96, 1.0]),
    ("Freeze", [0.30, 0.72, 0.98, 1.0]),
    ("Buff", [0.32, 0.88, 0.46, 1.0]),
    ("Burn", [0.98, 0.54, 0.20, 1.0]),
    ("Charm", [0.96, 0.42, 0.72, 1.0]),
    ("Light", [0.96, 0.97, 1.00, 1.0]),
    ("Shadow", [0.07, 0.08, 0.11, 1.0]),
]


def _name_autosan_comps(key: str, id_member_ref: str) -> list[dict]:
    """Attach ButtonValueSet<string> so clicking a NameInput tracks its entity ID for auto-Sanitize."""
    return [
        {
            "key": f"{key}_asan_set",
            "type": t_btn_set("string"),
            "fields": {"TargetValue": "$member:vf_edit_name_id.Value", "SetValue": ""},
        },
        {
            "key": f"{key}_asan_cp",
            "type": t_val_copy("string"),
            "fields": {"Source": id_member_ref, "Target": f"$member:{key}_asan_set.SetValue", "WriteBack": False},
        },
    ]


def _input_gate_comps(
    key: str,
    dv_name: str,
    is_text_field: bool = True,
    bg_pair: tuple[list[float], list[float]] | None = None,
    toggle_comp_key: str | None = None,
) -> list[dict]:
    """Gate interactivity of a text/numeric input or toggle button by a Panel/* boolean DV.

    Keeps Button.Enabled=True so ColorDrivers continue driving Image.Tint from Button.BaseColor
    (allowing bg_pair to switch active vs read-only background colors cleanly), while gating
    pointer interaction via Image.InteractionTarget and disabling TextField / ButtonToggle.
    """
    default_v = dv_name == "Panel/IsUnlocked"
    vf = f"{key}_gate_vf"
    comps: list[dict] = [
        {"key": vf, "type": t_vf("bool"), "initialFields": {"Value": default_v}},
        {
            "key": f"{key}_gate_drv",
            "type": t_dvv_drv("bool"),
            "fields": {"VariableName": dv_name, "Target": f"$member:{vf}.Value", "DefaultValue": default_v},
            "identityFields": ["VariableName"],
        },
        {"key": f"{key}_gate_it", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{vf}.Value", "Target": f"$member:{key}_img.InteractionTarget", "WriteBack": False}},
    ]
    if toggle_comp_key is not None:
        comps.append({"key": f"{key}_gate_tog", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{vf}.Value", "Target": f"$member:{toggle_comp_key}.Enabled", "WriteBack": False}})
    if is_text_field:
        comps.append({"key": f"{key}_gate_tf", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{vf}.Value", "Target": f"$member:{key}_field.Enabled", "WriteBack": False}})
    if bg_pair is not None:
        on_col, off_col = bg_pair
        comps.extend(
            [
                {"key": f"{key}_gate_bg_drv", "type": t_bool_drv("colorX"), "fields": {"TrueValue": on_col, "FalseValue": off_col, "TargetField": f"$member:{key}_btn.BaseColor"}},
                {"key": f"{key}_gate_bg_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{vf}.Value", "Target": f"$member:{key}_gate_bg_drv.State", "WriteBack": False}},
            ]
        )
    return comps


def _edit_gm_vis_comps(key: str, target_slot_key: str, is_gm_vf_member: str) -> list[dict]:
    """Show a control only when Panel/IsEditActive is ON AND the local user is GM (reusing RowDV's IsGM VF)."""
    ev = f"{key}_vis_edit_vf"
    return [
        {"key": ev, "type": t_vf("bool"), "initialFields": {"Value": False}},
        {
            "key": f"{key}_vis_edit_drv",
            "type": t_dvv_drv("bool"),
            "fields": {"VariableName": "Panel/IsEditActive", "Target": f"$member:{ev}.Value", "DefaultValue": False},
            "identityFields": ["VariableName"],
        },
        {
            "key": f"{key}_vis_cond",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "All",
                "Target": f"$slot-member:{target_slot_key}.IsActive",
                "Conditions": [{"Field": f"$member:{ev}.Value"}, {"Field": is_gm_vf_member}],
            },
        },
    ]


def _color_palette_row(prefix: str, color_vf_member: str, edit_only: bool = True, bg_color: list[float] | None = None) -> dict:
    """Compact 8-swatch color picker row driving a ValueField<colorX>."""
    swatches = [
        text_slot(
            f"{prefix}_pal_lbl",
            "Label",
            content="色:",
            size=12.0,
            color=STYLE["Neutrals.Sub"],
            layout={"MinWidth": 22, "PreferredWidth": 22},
        )
    ]
    for cname, cval in PRESET_PALETTE:
        ck = f"{prefix}_sw_{cname.lower()}"
        swatches.append(
            button_slot(
                ck,
                f"Swatch_{cname}",
                "",
                "pnl_sprite_sm",
                cval,
                layout={"MinWidth": 22, "PreferredWidth": 22, "MinHeight": 20, "PreferredHeight": 20},
                extra_comps=[{"key": f"{ck}_set", "type": t_btn_set("colorX"), "fields": {"TargetValue": color_vf_member, "SetValue": cval}}],
                explicit_bright=True,
            )
        )
    comps: list[dict] = [
        rect_comp(f"{prefix}_pal_rect"),
        layout_elem(f"{prefix}_pal_le", MinHeight=26, PreferredHeight=26),
    ]
    if bg_color is not None:
        comps.append(
            {
                "key": f"{prefix}_pal_bg",
                "type": T_IMAGE,
                "fields": {
                    "Sprite": "$component:pnl_sprite_sm",
                    "NineSliceSizing": "FixedSize",
                    "Tint": bg_color,
                    "InteractionTarget": False,
                },
            }
        )
    comps.append(
        {
            "key": f"{prefix}_pal_hlay",
            "type": T_HLAYOUT,
            "fields": {
                "PaddingLeft": 6,
                "PaddingRight": 6,
                "PaddingTop": 3,
                "PaddingBottom": 3,
                "Spacing": 4,
                "HorizontalAlign": "Left",
                "ForceExpandWidth": False,
                "ForceExpandHeight": True,
            },
        }
    )
    if edit_only:
        comps.append(
            {
                "key": f"{prefix}_pal_vis",
                "type": t_dvv_drv("bool"),
                "fields": {"VariableName": "Panel/IsEditActive", "Target": f"$slot-member:{prefix}_pal_row.IsActive", "DefaultValue": False},
                "identityFields": ["VariableName"],
            }
        )
    return {"slot": {"key": f"{prefix}_pal_row", "name": "ColorPaletteRow"}, "components": comps, "children": swatches}


def _byid_bind(
    comps: list[dict],
    key: str,
    ty: str,
    prefix_ref,
    field_name: str,
    target_ref: str,
    is_ref: bool = False,
    read_only: bool = False,
    default_val=None,
):
    """Attach DynamicField/DynamicReference (bidirectional) or Dynamic*VariableDriver (read-only).

    When prefix_ref is a (id_ref, has_id_ref) tuple and read_only is False, the VariableName
    format is gated by has_id_ref so cloned template rows keep VariableName == "" (unregistered
    in DynamicVariableSpace) until their real Row/Id is assigned — preventing cross-row
    overwrite between sibling clones during multiplayer sync.
    """
    if read_only:
        c_type = t_drv_drv(ty) if is_ref else t_dvv_drv(ty)
        fields: dict = {"Target": target_ref}
        if not is_ref and default_val is not None:
            fields["DefaultValue"] = default_val
    else:
        c_type = t_dr(ty) if is_ref else t_df(ty)
        t_prop = "TargetReference" if is_ref else "TargetField"
        fields = {t_prop: target_ref, "OverrideOnLink": False}

    comps.append({"key": key, "type": c_type, "fields": fields})
    if isinstance(prefix_ref, tuple):
        id_ref, has_id_ref = prefix_ref
        full_fmt = f"World/TRPG.Chr.ById.{{0}}.{field_name}"
        if read_only:
            comps.append(
                {
                    "key": f"{key}_vn",
                    "type": T_FMT,
                    "fields": {
                        "Format": full_fmt,
                        "Sources": [id_ref],
                        "Text": f"$member:{key}.VariableName",
                    },
                    "identityFields": ["Format"],
                }
            )
        else:
            comps.append(
                {
                    "key": f"{key}_vn",
                    "type": T_FMT,
                    "fields": {
                        "Format": "",
                        "Sources": [id_ref],
                        "Text": f"$member:{key}.VariableName",
                    },
                }
            )
            comps.append(
                {
                    "key": f"{key}_vn_gate",
                    "type": t_bool_drv("string"),
                    "fields": {
                        "FalseValue": "",
                        "TrueValue": full_fmt,
                        "TargetField": f"$member:{key}_vn.Format",
                    },
                }
            )
            comps.append(
                {
                    "key": f"{key}_vn_gate_cp",
                    "type": T_VAL_COPY_BOOL,
                    "fields": {
                        "Source": has_id_ref,
                        "Target": f"$member:{key}_vn_gate.State",
                        "WriteBack": False,
                    },
                }
            )
    else:
        comps.append(
            {
                "key": f"{key}_vn",
                "type": T_FMT,
                "fields": {
                    "Format": f"{{0}}.{field_name}",
                    "Sources": [prefix_ref],
                    "Text": f"$member:{key}.VariableName",
                },
                "identityFields": ["Format"],
            }
        )


def _row_slot_btn(
    key: str,
    name: str,
    label: str,
    tag: str,
    bg_color: list[float],
    data_slot_ref: str,
    width: float = 30.0,
    height: float = 28.0,
    text_color: list[float] | None = None,
    text_size: float = 15.0,
    edit_only: bool = False,
) -> dict:
    """Compact row button: ButtonReferenceSet<Slot> -> rf_act_slot, then ButtonDynamicImpulseTrigger -> pnl_root."""
    act_tag = f"Panel/Act.{tag.split('.')[-1]}"
    extra = [
        {
            "key": f"{key}_rset",
            "type": T_BTN_REF_SET_SLOT,
            "fields": {"TargetReference": "$member:rf_act_slot.Reference"},
        },
        {
            "key": f"{key}_arg_drv",
            "type": t_drv_drv(SLOT_T),
            "fields": {"VariableName": data_slot_ref, "Target": f"$member:{key}_rset.SetReference"},
            "identityFields": ["VariableName"],
        },
        {
            "key": f"{key}_trig",
            "type": T_BTN_TRIG,
            "fields": {"Target": "$slot:pnl_root", "PressedTag": act_tag, "ExcludeDisabled": False},
        },
    ]
    if edit_only:
        extra.append(
            {
                "key": f"{key}_edit_vis",
                "type": t_dvv_drv("bool"),
                "fields": {
                    "VariableName": "Panel/IsEditActive",
                    "Target": f"$slot-member:{key}.IsActive",
                    "DefaultValue": False,
                },
                "identityFields": ["VariableName"],
            }
        )
    return button_slot(
        key,
        name,
        label,
        "pnl_sprite_sm",
        bg_color,
        text_color=text_color,
        text_size=text_size,
        layout={"MinWidth": width, "PreferredWidth": width, "MinHeight": height, "PreferredHeight": height},
        extra_comps=extra,
    )


def _row_base_dv(prefix: str, root_key: str, need_has_id: bool = True) -> tuple[dict, tuple[str, str]]:
    """Create local Row DV slot (Row/Id, Row/DataSlot[, Row/HasId]) + OrderOffset driver.

    Row/Id starts empty ("") so cloned rows keep bidirectional DynamicFields unregistered
    until PanelCore writes the real target ID.
    """
    id_k = f"{prefix}_row_id"
    ds_k = f"{prefix}_row_ds"
    has_k = f"{prefix}_row_has_id"
    ord_k = f"{prefix}_row_ord"
    comps: list[dict] = [
        {
            "key": id_k,
            "type": t_dvv("string"),
            "fields": {"VariableName": "Row/Id", "Value": "", "OverrideOnLink": False},
            "identityFields": ["VariableName"],
        },
        {
            "key": ds_k,
            "type": t_drv(SLOT_T),
            "fields": {"VariableName": "Row/DataSlot", "OverrideOnLink": False},
            "identityFields": ["VariableName"],
        },
    ]
    if need_has_id:
        comps.extend(
            [
                {"key": has_k, "type": t_vf("bool"), "initialFields": {"Value": False}},
                {
                    "key": f"{has_k}_eq",
                    "type": t_eq_drv("string"),
                    "fields": {
                        "TargetValue": f"$member:{id_k}.Value",
                        "Reference": "",
                        "Invert": True,
                        "Target": f"$member:{has_k}.Value",
                    },
                },
            ]
        )
    px_ref = (f"$member:{id_k}.Value", f"$member:{has_k}.Value" if need_has_id else "")
    _byid_bind(
        comps,
        ord_k,
        "long",
        px_ref,
        "Order",
        f"$slot-member:{root_key}.OrderOffset",
        read_only=True,
        default_val=0,
    )
    return {"slot": {"key": f"{prefix}_row_dv", "name": "RowDV"}, "components": comps}, px_ref


def _gmonly_vis_comps(prefix: str, root_key: str, gmo_vf: str) -> list[dict]:
    """Attach client-local IsGMOnly visibility driver: active if (not gmo_vf) OR (World/TRPG.IsGM)."""
    is_gm_vf = f"{prefix}_is_gm_vf"
    return [
        {"key": is_gm_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
        {
            "key": f"{prefix}_is_gm_drv",
            "type": t_dvv_drv("bool"),
            "fields": {
                "VariableName": "World/TRPG.IsGM",
                "Target": f"$member:{is_gm_vf}.Value",
                "DefaultValue": False,
            },
            "identityFields": ["VariableName"],
        },
        {
            "key": f"{prefix}_vis_cond",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "Any",
                "Target": f"$slot-member:{root_key}.IsActive",
                "Conditions": [
                    {"Field": f"$member:{gmo_vf}.Value", "Invert": True},
                    {"Field": f"$member:{is_gm_vf}.Value"},
                ],
            },
        },
    ]


# ---------------------------------------------------------------------------
# Templates (placed outside Canvas so they never render until cloned)
# ---------------------------------------------------------------------------

def build_tpl_group_row(editable: bool = True) -> dict:
    p = "tgrp"
    root_k = "pnl_tpl_group_row"
    row_dv, px_ref = _row_base_dv(p, root_k, need_has_id=editable)

    # Collapse state
    col_vf = f"{p}_collapsed_vf"
    row_dv["components"].extend(
        [
            {"key": col_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
            {
                "key": f"{p}_list_vis",
                "type": t_bool_drv("bool"),
                "fields": {
                    "TrueValue": False,
                    "FalseValue": True,
                    "TargetField": f"$slot-member:{p}_chr_list.IsActive",
                },
            },
            {
                "key": f"{p}_list_vis_cp",
                "type": T_VAL_COPY_BOOL,
                "fields": {"Source": f"$member:{col_vf}.Value", "Target": f"$member:{p}_list_vis.State", "WriteBack": False},
            },
            {
                "key": f"{p}_col_lbl_drv",
                "type": t_bool_drv("string"),
                "fields": {
                    "TrueValue": "▶",
                    "FalseValue": "▼",
                    "TargetField": f"$member:{p}_btn_col_lbl_txt.Content",
                },
            },
            {
                "key": f"{p}_col_lbl_cp",
                "type": T_VAL_COPY_BOOL,
                "fields": {"Source": f"$member:{col_vf}.Value", "Target": f"$member:{p}_col_lbl_drv.State", "WriteBack": False},
            },
        ]
    )

    col_vf_k = f"{p}_color_vf"
    if editable:
        # Bind outer border tint (bidirectional via ColorPaletteRow in EditMode) & Name TextField
        row_dv["components"].append({"key": col_vf_k, "type": t_vf("colorX"), "initialFields": {"Value": STYLE["Hero.Cyan"]}})
        _byid_bind(row_dv["components"], f"{p}_col_bind", "colorX", px_ref, "Color", f"$member:{col_vf_k}.Value")
        row_dv["components"].append(
            {
                "key": f"{p}_col_frame_cp",
                "type": t_val_copy("colorX"),
                "fields": {"Source": f"$member:{col_vf_k}.Value", "Target": f"$member:{p}_frame_img.Tint", "WriteBack": False},
            }
        )
        _byid_bind(row_dv["components"], f"{p}_name_bind", "string", px_ref, "Name", f"$member:{p}_name_in_txt.Content")
    else:
        _byid_bind(row_dv["components"], f"{p}_col_drv", "colorX", px_ref, "Color", f"$member:{p}_frame_img.Tint", read_only=True, default_val=STYLE["Hero.Cyan"])
        _byid_bind(row_dv["components"], f"{p}_name_drv", "string", px_ref, "Name", f"$member:{p}_name_lbl_txt.Content", read_only=True, default_val="Group")

    hdr_children: list[dict] = [
        button_slot(
            f"{p}_btn_col",
            "BtnCollapse",
            "▼",
            "pnl_sprite_sm",
            STYLE["Neutrals.Mid"],
            text_size=14.0,
            layout={"MinWidth": 28, "PreferredWidth": 28},
            extra_comps=[{"key": f"{p}_btn_col_tog", "type": T_BTN_TOGGLE, "fields": {"TargetValue": f"$member:{col_vf}.Value"}}],
        ),
    ]
    if editable:
        hdr_children.extend(
            [
                text_input_slot(
                    f"{p}_name_in",
                    "NameInput",
                    "pnl_sprite_sm",
                    placeholder="グループ名",
                    text_size=16.0,
                    bg_color=STYLE["Neutrals.Dark"],
                    layout={"MinWidth": 100, "FlexibleWidth": 1.0},
                    extra_comps=[
                        *_name_autosan_comps(f"{p}_name_in", px_ref[0]),
                        *_input_gate_comps(f"{p}_name_in", "Panel/IsEditActive", bg_pair=(STYLE["Neutrals.Mid"], STYLE["Neutrals.Dark"])),
                    ],
                ),
                _row_slot_btn(f"{p}_btn_addc", "BtnAddChr", "+", "TRPGChr/Cmd.AddChr", STYLE["Sub.Cyan"], "Row/DataSlot", width=28, text_color=STYLE["Hero.Cyan"], text_size=18.0, edit_only=True),
                _row_slot_btn(f"{p}_btn_up", "BtnUp", "▲", "TRPGChr/Cmd.MoveUp", STYLE["Sub.Green"], "Row/DataSlot", width=24, text_size=12.0, edit_only=True),
                _row_slot_btn(f"{p}_btn_dn", "BtnDown", "▼", "TRPGChr/Cmd.MoveDown", STYLE["Sub.Green"], "Row/DataSlot", width=24, text_size=12.0, edit_only=True),
                _row_slot_btn(f"{p}_btn_del", "BtnDelete", "×", "Panel/Cmd.SafeDelete", STYLE["Sub.Red"], "Row/DataSlot", width=26, text_color=STYLE["Hero.Red"], text_size=17.0, edit_only=True),
            ]
        )
    else:
        hdr_children.append(
            text_slot(f"{p}_name_lbl", "GroupName", content="Group", size=16.0, color=STYLE["Neutrals.Light"], layout={"MinWidth": 100, "FlexibleWidth": 1.0}, clip=True)
        )

    hdr = {
        "slot": {"key": f"{p}_hdr", "name": "Header"},
        "components": [
            rect_comp(f"{p}_hdr_rect"),
            {
                "key": f"{p}_hdr_img",
                "type": T_IMAGE,
                "fields": {
                    "Sprite": "$component:pnl_sprite_sm",
                    "NineSliceSizing": "FixedSize",
                    "Tint": STYLE["Neutrals.Dark"],
                    "InteractionTarget": False,
                },
            },
            {
                "key": f"{p}_hdr_hlay",
                "type": T_HLAYOUT,
                "fields": {
                    "PaddingTop": 4,
                    "PaddingBottom": 4,
                    "PaddingLeft": 6,
                    "PaddingRight": 6,
                    "Spacing": 4,
                    "ForceExpandWidth": False,
                    "ForceExpandHeight": True,
                },
            },
            layout_elem(f"{p}_hdr_le", MinHeight=38, PreferredHeight=38),
        ],
        "children": hdr_children,
    }

    chr_list = {
        "slot": {"key": f"{p}_chr_list", "name": "ChrList"},
        "components": [
            rect_comp(f"{p}_clist_rect"),
            {
                "key": f"{p}_clist_vlay",
                "type": T_VLAYOUT,
                "fields": {
                    "PaddingTop": 4,
                    "PaddingBottom": 2,
                    "PaddingLeft": 4,
                    "PaddingRight": 4,
                    "Spacing": 5,
                    "ForceExpandWidth": True,
                    "ForceExpandHeight": False,
                },
            },
            {"key": f"{p}_clist_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "PreferredSize"}},
        ],
    }

    children = [row_dv, hdr]
    if editable:
        children.append(_color_palette_row(p, f"$member:{col_vf_k}.Value", edit_only=True, bg_color=STYLE["Neutrals.Dark"]))
    children.append(chr_list)

    return {
        "slot": {"key": root_k, "name": "TplGroupRow"},
        "components": [
            {"key": f"{p}_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Row", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            rect_comp(f"{p}_rect"),
            {
                "key": f"{p}_frame_img",
                "type": T_IMAGE,
                "fields": {
                    "Sprite": "$component:pnl_sprite_sm",
                    "NineSliceSizing": "FixedSize",
                    "Tint": STYLE["Hero.Cyan"],
                    "InteractionTarget": True,
                },
            },
            {"key": f"{p}_row_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
            {
                "key": f"{p}_vlay",
                "type": T_VLAYOUT,
                "fields": {
                    "PaddingTop": 3,
                    "PaddingBottom": 3,
                    "PaddingLeft": 3,
                    "PaddingRight": 3,
                    "Spacing": 3,
                    "ForceExpandWidth": True,
                    "ForceExpandHeight": False,
                },
            },
            {"key": f"{p}_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "PreferredSize"}},
            {
                "key": f"{p}_clist_dv",
                "type": t_drv(SLOT_T),
                "fields": {"VariableName": "Row/ChrListSlot", "Reference": f"$slot:{p}_chr_list", "OverrideOnLink": False},
                "identityFields": ["VariableName"],
            },
        ],
        "children": children,
    }


def build_tpl_chr_row(editable: bool = True, close_picker_key: str | None = None) -> dict:
    p = "tchr"
    root_k = "pnl_tpl_chr_row"
    row_dv, px_ref = _row_base_dv(p, root_k, need_has_id=False)

    # Local visibility: Public (Visibility==0) OR World/TRPG.IsGM OR Row/LocalAllowed (for Restricted)
    vis_vf = f"{p}_vis_vf"
    is_pub_vf = f"{p}_is_pub_vf"
    is_res_vf = f"{p}_is_res_vf"
    is_gm_vf = f"{p}_is_gm_vf"
    loc_ok_dv = f"{p}_loc_ok_dv"
    sel_id_vf = f"{p}_sel_id_vf"
    is_sel_vf = f"{p}_is_sel_vf"
    plnum_vf = f"{p}_plnum_vf"
    uname_vf = f"{p}_uname_vf"

    row_dv["components"].extend(
        [
            {"key": vis_vf, "type": t_vf("int"), "initialFields": {"Value": -1}},
            {"key": is_pub_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": is_res_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": is_gm_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": loc_ok_dv, "type": t_dvv("bool"), "fields": {"VariableName": "Row/LocalAllowed", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {
                "key": f"{p}_loc_ok_uov",
                "type": t_vuo("bool"),
                "fields": {
                    "Default": False,
                    "CreateOverrideOnWrite": True,
                    "ClearOnUserLeave": True,
                    "PersistentOverrides": False,
                    "Target": f"$member:{loc_ok_dv}.Value",
                },
            },
            {"key": f"{p}_res_ok_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": sel_id_vf, "type": t_vf("string"), "initialFields": {"Value": ""}},
            {"key": is_sel_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": plnum_vf, "type": t_vf("int"), "initialFields": {"Value": -1}},
            {"key": uname_vf, "type": t_vf("string"), "initialFields": {"Value": ""}},
            {"key": f"{p}_is_npc_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
            {"key": f"{p}_is_gmchr_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": f"{p}_raw_name_vf", "type": t_vf("string"), "initialFields": {"Value": "Character"}},
            {"key": f"{p}_hn_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": f"{p}_mask_name_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": f"{p}_plnum_str_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
            {"key": f"{p}_non_npc_str_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
            {"key": f"{p}_role_str_vf", "type": t_vf("string"), "initialFields": {"Value": "NPC"}},
        ]
    )
    _byid_bind(row_dv["components"], f"{p}_vis_drv", "int", px_ref, "Visibility", f"$member:{vis_vf}.Value", read_only=True, default_val=-1)
    _byid_bind(row_dv["components"], f"{p}_col_drv", "colorX", px_ref, "Color", f"$member:{p}_accent_img.Tint", read_only=True, default_val=STYLE["Hero.Green"])
    _byid_bind(row_dv["components"], f"{p}_name_drv", "string", px_ref, "Name", f"$member:{p}_raw_name_vf.Value", read_only=True, default_val="Character")
    _byid_bind(row_dv["components"], f"{p}_hn_drv", "bool", px_ref, "HideName", f"$member:{p}_hn_vf.Value", read_only=True, default_val=False)
    _byid_bind(row_dv["components"], f"{p}_plnum_drv", "int", px_ref, "PLNumber", f"$member:{plnum_vf}.Value", read_only=True, default_val=-1)
    _byid_bind(row_dv["components"], f"{p}_uname_drv", "string", px_ref, "UserName", f"$member:{uname_vf}.Value", read_only=True, default_val="")

    row_dv["components"].extend(
        [
            # HideName masking: PL sees "???", GM sees real name + purple "???" badge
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
            {"key": f"{p}_name_mask_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_mask_name_vf.Value", "Target": f"$member:{p}_name_mask_drv.State", "WriteBack": False}},
            {
                "key": f"{p}_badge_hn_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "All",
                    "Target": f"$slot-member:{p}_badge_hn.IsActive",
                    "Conditions": [{"Field": f"$member:{p}_hn_vf.Value"}, {"Field": f"$member:{is_gm_vf}.Value"}],
                },
            },
            # Visibility == 0 (Public), == 1 (GMOnly), == 2 (Restricted)
            {"key": f"{p}_eq_pub", "type": t_eq_drv("int"), "fields": {"TargetValue": f"$member:{vis_vf}.Value", "Reference": 0, "Target": f"$member:{is_pub_vf}.Value"}},
            {"key": f"{p}_eq_gmo", "type": t_eq_drv("int"), "fields": {"TargetValue": f"$member:{vis_vf}.Value", "Reference": 1, "Target": f"$slot-member:{p}_badge_gm.IsActive"}},
            {"key": f"{p}_eq_res", "type": t_eq_drv("int"), "fields": {"TargetValue": f"$member:{vis_vf}.Value", "Reference": 2, "Target": f"$member:{is_res_vf}.Value"}},
            {
                "key": f"{p}_is_gm_drv",
                "type": t_dvv_drv("bool"),
                "fields": {"VariableName": "World/TRPG.IsGM", "Target": f"$member:{is_gm_vf}.Value", "DefaultValue": False},
                "identityFields": ["VariableName"],
            },
            # Dynamic client-local Restricted visibility (unlimited PL count via Row/LocalAllowed UserOverride)
            {
                "key": f"{p}_res_ok_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "All",
                    "Target": f"$member:{p}_res_ok_vf.Value",
                    "Conditions": [
                        {"Field": f"$member:{is_res_vf}.Value"},
                        {"Field": f"$member:{loc_ok_dv}.Value"},
                    ],
                },
            },
            {
                "key": f"{p}_vis_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "Any",
                    "Target": f"$slot-member:{root_k}.IsActive",
                    "Conditions": [
                        {"Field": f"$member:{is_pub_vf}.Value"},
                        {"Field": f"$member:{is_gm_vf}.Value"},
                        {"Field": f"$member:{p}_res_ok_vf.Value"},
                    ],
                },
            },
            # Restricted badge active flag (GMOnly badge is driven directly by eq_gmo)
            {"key": f"{p}_res_badge_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{is_res_vf}.Value", "Target": f"$slot-member:{p}_badge_res.IsActive", "WriteBack": False}},
            # Sub-line: NPC (-1), GM (0), or PL{n} (>=1) + optional UserName
            {"key": f"{p}_eq_npc", "type": t_eq_drv("int"), "fields": {"TargetValue": f"$member:{plnum_vf}.Value", "Reference": -1, "Target": f"$member:{p}_is_npc_vf.Value"}},
            {"key": f"{p}_eq_gmchr", "type": t_eq_drv("int"), "fields": {"TargetValue": f"$member:{plnum_vf}.Value", "Reference": 0, "Target": f"$member:{p}_is_gmchr_vf.Value"}},
            {
                "key": f"{p}_plnum_fmt",
                "type": T_FMT,
                "fields": {"Format": "PL{0}", "Sources": [f"$member:{plnum_vf}.Value"], "Text": f"$member:{p}_plnum_str_vf.Value"},
                "identityFields": ["Format"],
            },
            {
                "key": f"{p}_non_npc_drv",
                "type": t_bool_drv("string"),
                "fields": {"TrueValue": "GM", "FalseValue": "PL1", "TargetField": f"$member:{p}_non_npc_str_vf.Value"},
            },
            {"key": f"{p}_non_npc_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_is_gmchr_vf.Value", "Target": f"$member:{p}_non_npc_drv.State", "WriteBack": False}},
            {"key": f"{p}_non_npc_fv", "type": t_val_copy("string"), "fields": {"Source": f"$member:{p}_plnum_str_vf.Value", "Target": f"$member:{p}_non_npc_drv.FalseValue", "WriteBack": False}},
            {
                "key": f"{p}_role_drv",
                "type": t_bool_drv("string"),
                "fields": {"TrueValue": "NPC", "FalseValue": "GM", "TargetField": f"$member:{p}_role_str_vf.Value"},
            },
            {"key": f"{p}_role_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_is_npc_vf.Value", "Target": f"$member:{p}_role_drv.State", "WriteBack": False}},
            {"key": f"{p}_role_fv", "type": t_val_copy("string"), "fields": {"Source": f"$member:{p}_non_npc_str_vf.Value", "Target": f"$member:{p}_role_drv.FalseValue", "WriteBack": False}},
            {
                "key": f"{p}_sub_fmt",
                "type": T_FMT,
                "fields": {"Format": "{0}  {1}", "Sources": [f"$member:{p}_role_str_vf.Value", f"$member:{uname_vf}.Value"], "Text": f"$member:{p}_sub_txt.Content"},
                "identityFields": ["Format"],
            },
            # Selection highlight: Panel/SelectedChrId == Row/Id
            {
                "key": f"{p}_sel_drv",
                "type": t_dvv_drv("string"),
                "fields": {"VariableName": "Panel/SelectedChrId", "Target": f"$member:{sel_id_vf}.Value", "DefaultValue": ""},
                "identityFields": ["VariableName"],
            },
            {
                "key": f"{p}_sel_eq",
                "type": t_eq_drv("string"),
                "fields": {"TargetValue": f"$member:{sel_id_vf}.Value", "Target": f"$member:{is_sel_vf}.Value"},
            },
            {
                "key": f"{p}_sel_ref_cp",
                "type": t_val_copy("string"),
                "fields": {"Source": f"$member:{p}_row_id.Value", "Target": f"$member:{p}_sel_eq.Reference", "WriteBack": False},
            },
            {
                "key": f"{p}_sel_bg_drv",
                "type": t_bool_drv("colorX"),
                "fields": {
                    "TrueValue": STYLE["Sub.Cyan"],
                    "FalseValue": STYLE["Neutrals.Mid"],
                    "TargetField": f"$member:{p}_btn.BaseColor",
                },
            },
            {
                "key": f"{p}_sel_bg_cp",
                "type": T_VAL_COPY_BOOL,
                "fields": {"Source": f"$member:{is_sel_vf}.Value", "Target": f"$member:{p}_sel_bg_drv.State", "WriteBack": False},
            },
            # Click -> ButtonValueSet<string> directly sets Panel's SelectedChrId!
            {
                "key": f"{p}_click_val",
                "type": t_val_copy("string"),
                "fields": {"Source": f"$member:{p}_row_id.Value", "Target": f"$member:{p}_sel_set.SetValue", "WriteBack": False},
            },
        ]
    )
    row_dv["children"] = [
        {
            "slot": {"key": f"{p}_eff_ic_dv", "name": "EffIconBind"},
            "components": [
                {"key": f"{p}_eff_ic_id_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
                {"key": f"{p}_eff_ic_drv", "type": t_dvv_drv("string"), "fields": {"Target": f"$member:{p}_eff_ic_id_vf.Value", "DefaultValue": ""}},
                {"key": f"{p}_eff_ic_drv_vn", "type": T_FMT, "fields": {"Format": "World/TRPG.Chr.ById.{0}.EffIconId", "Sources": [f"$member:{p}_row_id.Value"], "Text": f"$member:{p}_eff_ic_drv.VariableName"}, "identityFields": ["Format"]},
                {"key": f"{p}_eff_ic_has_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                {"key": f"{p}_eff_ic_has_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": f"$member:{p}_eff_ic_id_vf.Value", "Reference": "", "Invert": True, "Target": f"$member:{p}_eff_ic_has_vf.Value"}},
            ],
            "children": [
                {
                    "slot": {"key": f"{p}_eff_img_dv", "name": "EffIconTex"},
                    "components": [
                        {"key": f"{p}_eff_img_drv", "type": t_drv_drv(TEX_PROVIDER_T), "fields": {"Target": f"$member:{p}_icon_raw.Texture"}},
                        {"key": f"{p}_eff_img_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": [f"$member:{p}_eff_ic_id_vf.Value"], "Text": f"$member:{p}_eff_img_drv.VariableName"}},
                        {"key": f"{p}_eff_img_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Image", "TargetField": f"$member:{p}_eff_img_fmt.Format"}},
                        {"key": f"{p}_eff_img_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_eff_ic_has_vf.Value", "Target": f"$member:{p}_eff_img_gate.State", "WriteBack": False}},
                    ],
                }
            ],
        }
    ]

    root_comps: list[dict] = [
        {"key": f"{p}_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Row", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
        rect_comp(f"{p}_rect"),
        layout_elem(f"{p}_le", MinHeight=52, PreferredHeight=52),
        {
            "key": f"{p}_btn",
            "type": T_BUTTON,
            "fields": {
                "BaseColor": STYLE["Neutrals.Mid"],
                "ColorDrivers": [make_color_driver(f"{p}_bg_img")],
                "PassThroughVerticalMovement": True,
            },
        },
        {
            "key": f"{p}_bg_img",
            "type": T_IMAGE,
            "fields": {
                "Sprite": "$component:pnl_sprite_sm",
                "NineSliceSizing": "FixedSize",
                "InteractionTarget": True,
            },
        },
        {"key": f"{p}_row_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
        {
            "key": f"{p}_sel_set",
            "type": t_btn_set("string"),
            "fields": {"TargetValue": "$member:vf_sel_chr_id.Value", "SetValue": ""},
        },
    ]
    if close_picker_key:
        root_comps.append(
            {
                "key": f"{p}_close_pick_set",
                "type": t_btn_set("bool"),
                "fields": {"TargetValue": f"$member:{close_picker_key}.Value", "SetValue": False},
            }
        )
    root_comps.append(
        {
            "key": f"{p}_hlay",
            "type": T_HLAYOUT,
            "fields": {
                "PaddingTop": 4,
                "PaddingBottom": 4,
                "PaddingLeft": 4,
                "PaddingRight": 6,
                "Spacing": 4,
                "ForceExpandWidth": False,
                "ForceExpandHeight": True,
            },
        }
    )

    row_children: list[dict] = [
        row_dv,
        {
            "slot": {"key": f"{p}_accent", "name": "Accent"},
            "components": [
                rect_comp(f"{p}_accent_rect"),
                layout_elem(f"{p}_accent_le", MinWidth=6, PreferredWidth=6),
                {"key": f"{p}_accent_img", "type": T_IMAGE, "fields": {"Tint": STYLE["Hero.Green"], "InteractionTarget": False}},
            ],
        },
        {
            "slot": {"key": f"{p}_icon", "name": "Icon"},
            "components": [
                rect_comp(f"{p}_icon_rect"),
                layout_elem(f"{p}_icon_le", MinWidth=44, PreferredWidth=44),
                {
                    "key": f"{p}_icon_bg",
                    "type": T_IMAGE,
                    "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Neutrals.Dark"], "InteractionTarget": False},
                },
            ],
            "children": [
                {
                    "slot": {"key": f"{p}_icon_img_slot", "name": "RawIcon"},
                    "components": [
                        rect_comp(f"{p}_icon_raw_rect", OffsetMin=[2, 2], OffsetMax=[-2, -2]),
                        {"key": f"{p}_icon_raw", "type": T_RAW_IMAGE, "fields": {"PreserveAspect": True, "InteractionTarget": False}},
                        {"key": f"{p}_icon_raw_vis", "type": T_REF_EQ_TEX, "fields": {"TargetReference": f"$member:{p}_icon_raw.Texture", "Target": f"$member:{p}_icon_raw.Enabled", "Invert": True}},
                    ],
                }
            ],
        },
        {
            "slot": {"key": f"{p}_info", "name": "Info"},
            "components": [
                rect_comp(f"{p}_info_rect"),
                layout_elem(f"{p}_info_le", MinWidth=50, FlexibleWidth=1.0),
                {"key": f"{p}_info_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 2, "ForceExpandWidth": True, "ForceExpandHeight": False}},
            ],
            "children": [
                text_slot(f"{p}_name", "Name", content="Character", size=16.0, layout={"MinHeight": 22, "PreferredHeight": 22}, clip=True),
                text_slot(f"{p}_sub", "Sub", content="", size=12.0, color=STYLE["Neutrals.Sub"], layout={"MinHeight": 16, "PreferredHeight": 16}, clip=True),
            ],
        },
        {
            "slot": {"key": f"{p}_badge_hn", "name": "BadgeHideName"},
            "components": [
                rect_comp(f"{p}_bhn_rect"),
                layout_elem(f"{p}_bhn_le", MinWidth=34, PreferredWidth=34),
                {"key": f"{p}_bhn_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Purple"], "InteractionTarget": False}},
            ],
            "children": [text_slot(f"{p}_bhn_lbl", "Label", content="???", size=12.0, color=STYLE["Hero.Purple"], h_align="Center")],
        },
        {
            "slot": {"key": f"{p}_badge_gm", "name": "BadgeGM"},
            "components": [
                rect_comp(f"{p}_bgm_rect"),
                layout_elem(f"{p}_bgm_le", MinWidth=54, PreferredWidth=54),
                {"key": f"{p}_bgm_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Purple"], "InteractionTarget": False}},
            ],
            "children": [text_slot(f"{p}_bgm_lbl", "Label", content="GM限定", size=12.0, color=STYLE["Hero.Purple"], h_align="Center")],
        },
        {
            "slot": {"key": f"{p}_badge_res", "name": "BadgeRestricted"},
            "components": [
                rect_comp(f"{p}_bres_rect"),
                layout_elem(f"{p}_bres_le", MinWidth=50, PreferredWidth=50),
                {"key": f"{p}_bres_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Orange"], "InteractionTarget": False}},
            ],
            "children": [text_slot(f"{p}_bres_lbl", "Label", content="PL限定", size=12.0, color=STYLE["Hero.Orange"], h_align="Center")],
        },
    ]
    if editable:
        row_children.extend(
            [
                _row_slot_btn(f"{p}_btn_up", "BtnUp", "▲", "TRPGChr/Cmd.MoveUp", STYLE["Sub.Green"], "Row/DataSlot", width=24, text_size=12.0, edit_only=True),
                _row_slot_btn(f"{p}_btn_dn", "BtnDown", "▼", "TRPGChr/Cmd.MoveDown", STYLE["Sub.Green"], "Row/DataSlot", width=24, text_size=12.0, edit_only=True),
                _row_slot_btn(f"{p}_btn_del", "BtnDelete", "×", "Panel/Cmd.SafeDelete", STYLE["Sub.Red"], "Row/DataSlot", width=26, text_color=STYLE["Hero.Red"], text_size=17.0, edit_only=True),
            ]
        )

    return {
        "slot": {"key": root_k, "name": "TplChrRow"},
        "components": root_comps,
        "children": row_children,
    }


def build_tpl_stat_group_row() -> dict:
    p = "tsg"
    root_k = "pnl_tpl_stat_group_row"
    row_dv, px_ref = _row_base_dv(p, root_k)

    col_vf_k = f"{p}_color_vf"
    gmo_edit_vf = f"{p}_gmo_edit_vf"
    row_dv["components"].extend(
        [
            {"key": col_vf_k, "type": t_vf("colorX"), "initialFields": {"Value": STYLE["Hero.Purple"]}},
            {"key": gmo_edit_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
            *_gmonly_vis_comps(p, root_k, gmo_edit_vf),
        ]
    )
    _byid_bind(row_dv["components"], f"{p}_name_bind", "string", px_ref, "Name", f"$member:{p}_name_in_txt.Content")
    _byid_bind(row_dv["components"], f"{p}_col_bind", "colorX", px_ref, "Color", f"$member:{col_vf_k}.Value")
    _byid_bind(row_dv["components"], f"{p}_gmo_bi", "bool", px_ref, "IsGMOnly", f"$member:{gmo_edit_vf}.Value")
    row_dv["components"].extend(
        [
            {
                "key": f"{p}_col_bar_cp",
                "type": t_val_copy("colorX"),
                "fields": {"Source": f"$member:{col_vf_k}.Value", "Target": f"$member:{p}_bar_img.Tint", "WriteBack": False},
            },
            {"key": f"{p}_gmo_badge_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{gmo_edit_vf}.Value", "Target": f"$slot-member:{p}_badge_gm.IsActive", "WriteBack": False}},
            {
                "key": f"{p}_gmo_btn_tint",
                "type": t_bool_drv("colorX"),
                "fields": {"TrueValue": STYLE["Sub.Purple"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{p}_btn_gmo_btn.BaseColor"},
            },
            {"key": f"{p}_gmo_btn_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{gmo_edit_vf}.Value", "Target": f"$member:{p}_gmo_btn_tint.State", "WriteBack": False}},
        ]
    )

    hdr = {
        "slot": {"key": f"{p}_hdr", "name": "Header"},
        "components": [
            rect_comp(f"{p}_hdr_rect"),
            layout_elem(f"{p}_hdr_le", MinHeight=34, PreferredHeight=34),
            {
                "key": f"{p}_hdr_hlay",
                "type": T_HLAYOUT,
                "fields": {"Spacing": 4, "ForceExpandWidth": False, "ForceExpandHeight": True},
            },
        ],
        "children": [
            {
                "slot": {"key": f"{p}_bar", "name": "Bar"},
                "components": [
                    rect_comp(f"{p}_bar_rect"),
                    layout_elem(f"{p}_bar_le", MinWidth=5, PreferredWidth=5),
                    {"key": f"{p}_bar_img", "type": T_IMAGE, "fields": {"Tint": STYLE["Hero.Purple"], "InteractionTarget": False}},
                ],
            },
            text_input_slot(
                f"{p}_name_in",
                "NameInput",
                "pnl_sprite_sm",
                placeholder="ステータスグループ名",
                text_size=16.0,
                bg_color=STYLE["Neutrals.Dark"],
                layout={"MinWidth": 120, "FlexibleWidth": 1.0},
                extra_comps=[
                    *_name_autosan_comps(f"{p}_name_in", px_ref[0]),
                    *_input_gate_comps(f"{p}_name_in", "Panel/IsEditActive", bg_pair=(STYLE["Neutrals.Mid"], [0.10, 0.11, 0.15, 1.0])),
                ],
            ),
            {
                "slot": {"key": f"{p}_badge_gm", "name": "BadgeGM"},
                "components": [
                    rect_comp(f"{p}_bgm_rect"),
                    layout_elem(f"{p}_bgm_le", MinWidth=52, PreferredWidth=52),
                    {"key": f"{p}_bgm_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Purple"], "InteractionTarget": False}},
                ],
                "children": [text_slot(f"{p}_bgm_lbl", "Label", content="GM限定", size=12.0, color=STYLE["Hero.Purple"], h_align="Center")],
            },
            button_slot(
                f"{p}_btn_gmo",
                "BtnGMOnly",
                "GM",
                "pnl_sprite_sm",
                STYLE["Neutrals.Mid"],
                text_size=13.0,
                layout={"MinWidth": 36, "PreferredWidth": 36},
                extra_comps=[
                    {"key": f"{p}_btn_gmo_tog", "type": T_BTN_TOGGLE, "fields": {"TargetValue": f"$member:{gmo_edit_vf}.Value"}},
                    *_edit_gm_vis_comps(f"{p}_btn_gmo", f"{p}_btn_gmo", f"$member:{p}_is_gm_vf.Value"),
                ],
            ),
            _row_slot_btn(f"{p}_btn_up", "BtnUp", "▲", "TRPGChr/Cmd.MoveUp", STYLE["Sub.Green"], "Row/DataSlot", width=24, text_size=12.0, edit_only=True),
            _row_slot_btn(f"{p}_btn_dn", "BtnDown", "▼", "TRPGChr/Cmd.MoveDown", STYLE["Sub.Green"], "Row/DataSlot", width=24, text_size=12.0, edit_only=True),
            _row_slot_btn(f"{p}_btn_del", "BtnDel", "×", "Panel/Cmd.SafeDelete", STYLE["Sub.Red"], "Row/DataSlot", width=26, text_color=STYLE["Hero.Red"], edit_only=True),
        ],
    }

    sg_pal_row = _color_palette_row(p, f"$member:{col_vf_k}.Value", edit_only=True)

    add_bar = {
        "slot": {"key": f"{p}_addbar", "name": "AddStatBar"},
        "components": [
            rect_comp(f"{p}_addbar_rect"),
            layout_elem(f"{p}_addbar_le", MinHeight=28, PreferredHeight=28),
            {"key": f"{p}_addbar_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4, "ForceExpandWidth": True, "ForceExpandHeight": True}},
            {"key": f"{p}_addbar_vis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "Panel/IsEditActive", "Target": f"$slot-member:{p}_addbar.IsActive", "DefaultValue": False}, "identityFields": ["VariableName"]},
        ],
        "children": [
            _row_slot_btn(f"{p}_add_int", "AddInt", "+数値", "TRPGChr/Cmd.AddStat.Int", STYLE["Dark.Green"], "Row/DataSlot", width=60, height=26, text_color=STYLE["Hero.Green"], text_size=13.0),
            _row_slot_btn(f"{p}_add_flt", "AddFloat", "+小数", "TRPGChr/Cmd.AddStat.Float", STYLE["Dark.Cyan"], "Row/DataSlot", width=60, height=26, text_color=STYLE["Hero.Cyan"], text_size=13.0),
            _row_slot_btn(f"{p}_add_str", "AddStr", "+1行", "TRPGChr/Cmd.AddStat.String", STYLE["Dark.Red"], "Row/DataSlot", width=60, height=26, text_color=STYLE["Hero.Red"], text_size=13.0),
            _row_slot_btn(f"{p}_add_txt", "AddText", "+複数行", "TRPGChr/Cmd.AddStat.Text", STYLE["Dark.Orange"], "Row/DataSlot", width=64, height=26, text_color=STYLE["Hero.Orange"], text_size=13.0),
            _row_slot_btn(f"{p}_add_bool", "AddBool", "+真偽", "TRPGChr/Cmd.AddStat.Bool", STYLE["Dark.Purple"], "Row/DataSlot", width=60, height=26, text_color=STYLE["Hero.Purple"], text_size=13.0),
        ],
    }

    stat_list = {
        "slot": {"key": f"{p}_stat_list", "name": "StatList"},
        "components": [
            rect_comp(f"{p}_slist_rect"),
            {"key": f"{p}_slist_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 4, "Spacing": 5, "ForceExpandWidth": True, "ForceExpandHeight": False}},
            {"key": f"{p}_slist_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "PreferredSize"}},
        ],
    }

    divider = {
        "slot": {"key": f"{p}_div", "name": "Divider"},
        "components": [
            rect_comp(f"{p}_div_rect"),
            layout_elem(f"{p}_div_le", MinHeight=1, PreferredHeight=1),
            {"key": f"{p}_div_img", "type": T_IMAGE, "fields": {"Tint": [0.22, 0.24, 0.31, 1.0], "InteractionTarget": False}},
        ],
    }

    return {
        "slot": {"key": root_k, "name": "TplStatGroupRow"},
        "components": [
            {"key": f"{p}_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Row", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            rect_comp(f"{p}_rect"),
            {"key": f"{p}_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.10, 0.11, 0.15, 1.0], "InteractionTarget": True}},
            {"key": f"{p}_row_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
            {"key": f"{p}_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 7, "PaddingBottom": 7, "PaddingLeft": 8, "PaddingRight": 8, "Spacing": 5, "ForceExpandWidth": True, "ForceExpandHeight": False}},
            {"key": f"{p}_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "PreferredSize"}},
            {"key": f"{p}_slist_dv", "type": t_drv(SLOT_T), "fields": {"VariableName": "Row/StatListSlot", "Reference": f"$slot:{p}_stat_list", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        ],
        "children": [row_dv, hdr, divider, sg_pal_row, add_bar, stat_list],
    }


def _stat_common_edit_controls(p: str, gmo_vf: str) -> list[dict]:
    """Return GM badge (normal mode) + EditMode controls shared by all 5 stat row types."""
    return [
        {
            "slot": {"key": f"{p}_badge_gm", "name": "BadgeGM"},
            "components": [
                rect_comp(f"{p}_bgm_rect"),
                layout_elem(f"{p}_bgm_le", MinWidth=52, PreferredWidth=52),
                {"key": f"{p}_bgm_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Purple"], "InteractionTarget": False}},
                {
                    "key": f"{p}_bgm_vis",
                    "type": T_MULTI_BOOL,
                    "fields": {
                        "Mode": "All",
                        "Target": f"$slot-member:{p}_badge_gm.IsActive",
                        "Conditions": [
                            {"Field": f"$member:{gmo_vf}.Value"},
                            {"Field": f"$member:{p}_btn_gmo_vis_edit_vf.Value", "Invert": True},
                        ],
                    },
                },
            ],
            "children": [text_slot(f"{p}_bgm_lbl", "Label", content="GM限定", size=12.0, color=STYLE["Hero.Purple"], h_align="Center")],
        },
        button_slot(
            f"{p}_btn_gmo",
            "BtnGMOnly",
            "GM",
            "pnl_sprite_sm",
            STYLE["Neutrals.Mid"],
            text_size=12.0,
            layout={"MinWidth": 34, "PreferredWidth": 34},
            extra_comps=[
                {"key": f"{p}_btn_gmo_tog", "type": T_BTN_TOGGLE, "fields": {"TargetValue": f"$member:{gmo_vf}.Value"}},
                *_edit_gm_vis_comps(f"{p}_btn_gmo", f"{p}_btn_gmo", f"$member:{p}_is_gm_vf.Value"),
            ],
        ),
        _row_slot_btn(f"{p}_btn_up", "BtnUp", "▲", "TRPGChr/Cmd.MoveUp", STYLE["Sub.Green"], "Row/DataSlot", width=22, text_size=11.0, edit_only=True),
        _row_slot_btn(f"{p}_btn_dn", "BtnDown", "▼", "TRPGChr/Cmd.MoveDown", STYLE["Sub.Green"], "Row/DataSlot", width=22, text_size=11.0, edit_only=True),
        _row_slot_btn(f"{p}_btn_del", "BtnDel", "×", "Panel/Cmd.SafeDelete", STYLE["Sub.Red"], "Row/DataSlot", width=24, text_color=STYLE["Hero.Red"], edit_only=True),
    ]


STAT_ROW_BG = [0.15, 0.16, 0.21, 1.0]
STAT_NAME_W = 176.0


def build_tpl_stat_numeric(kind: str, val_ty: str, step1, step10) -> dict:
    """Stat row template for int or float with unified grid alignment across all stat types."""
    p = f"tst_{kind}"
    root_k = f"pnl_tpl_stat_{kind}"
    row_dv, px_ref = _row_base_dv(p, root_k)

    val_vf = f"{p}_val_vf"
    min_vf = f"{p}_min_vf"
    max_vf = f"{p}_max_vf"
    showmax_vf = f"{p}_showmax_vf"
    step10_vf = f"{p}_step10_vf"
    minstop_vf = f"{p}_minstop_vf"
    maxstop_vf = f"{p}_maxstop_vf"
    gmo_vf = f"{p}_gmo_edit_vf"

    zero_v = 0 if val_ty == "int" else 0.0
    max_default = 100 if val_ty == "int" else 100.0

    row_dv["components"].extend(
        [
            {"key": val_vf, "type": t_vf(val_ty), "initialFields": {"Value": zero_v}},
            {"key": min_vf, "type": t_vf(val_ty), "initialFields": {"Value": zero_v}},
            {"key": max_vf, "type": t_vf(val_ty), "initialFields": {"Value": max_default}},
            {"key": showmax_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": step10_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": minstop_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": maxstop_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": gmo_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
            *_gmonly_vis_comps(p, root_k, gmo_vf),
        ]
    )
    _byid_bind(row_dv["components"], f"{p}_name_bi", "string", px_ref, "Name", f"$member:{p}_name_in_txt.Content")
    _byid_bind(row_dv["components"], f"{p}_val_bi", val_ty, px_ref, "Value", f"$member:{val_vf}.Value")
    _byid_bind(row_dv["components"], f"{p}_min_bi", val_ty, px_ref, "Min", f"$member:{min_vf}.Value")
    _byid_bind(row_dv["components"], f"{p}_max_bi", val_ty, px_ref, "Max", f"$member:{max_vf}.Value")
    _byid_bind(row_dv["components"], f"{p}_smax_bi", "bool", px_ref, "ShowMax", f"$member:{showmax_vf}.Value")
    _byid_bind(row_dv["components"], f"{p}_s10_bi", "bool", px_ref, "IsStep10", f"$member:{step10_vf}.Value")
    _byid_bind(row_dv["components"], f"{p}_mins_bi", "bool", px_ref, "IsMinStop", f"$member:{minstop_vf}.Value")
    _byid_bind(row_dv["components"], f"{p}_maxs_bi", "bool", px_ref, "IsMaxStop", f"$member:{maxstop_vf}.Value")
    _byid_bind(row_dv["components"], f"{p}_gmo_bi", "bool", px_ref, "IsGMOnly", f"$member:{gmo_vf}.Value")

    # Effective Min/Max clamping drivers for ButtonValueShift<int> (float shifts are clamped in PanelCore)
    if val_ty == "int":
        row_dv["components"].extend(
            [
                {"key": f"{p}_eff_min", "type": t_vf("int"), "initialFields": {"Value": -2147483647}},
                {"key": f"{p}_eff_max", "type": t_vf("int"), "initialFields": {"Value": 2147483647}},
                {"key": f"{p}_emin_drv", "type": t_bool_drv("int"), "fields": {"FalseValue": -2147483647, "TargetField": f"$member:{p}_eff_min.Value"}},
                {"key": f"{p}_emin_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{minstop_vf}.Value", "Target": f"$member:{p}_emin_drv.State", "WriteBack": False}},
                {"key": f"{p}_emin_tv", "type": t_val_copy("int"), "fields": {"Source": f"$member:{min_vf}.Value", "Target": f"$member:{p}_emin_drv.TrueValue", "WriteBack": False}},
                {"key": f"{p}_emax_drv", "type": t_bool_drv("int"), "fields": {"FalseValue": 2147483647, "TargetField": f"$member:{p}_eff_max.Value"}},
                {"key": f"{p}_emax_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{maxstop_vf}.Value", "Target": f"$member:{p}_emax_drv.State", "WriteBack": False}},
                {"key": f"{p}_emax_tv", "type": t_val_copy("int"), "fields": {"Source": f"$member:{max_vf}.Value", "Target": f"$member:{p}_emax_drv.TrueValue", "WriteBack": False}},
            ]
        )

    row_dv["components"].extend(
        [
            # Bidirectional ValueCopy (WriteBack=True) connecting ValueFields <-> direct numeric input parsers
            {"key": f"{p}_val_in_cp", "type": t_val_copy(val_ty), "fields": {"Source": f"$member:{val_vf}.Value", "Target": f"$member:{p}_val_in_parser.ParsedValue", "WriteBack": True}},
            {"key": f"{p}_max_in_cp", "type": t_val_copy(val_ty), "fields": {"Source": f"$member:{max_vf}.Value", "Target": f"$member:{p}_max_in_parser.ParsedValue", "WriteBack": True}},
            {"key": f"{p}_cfg_min_cp", "type": t_val_copy(val_ty), "fields": {"Source": f"$member:{min_vf}.Value", "Target": f"$member:{p}_cfg_min_in_parser.ParsedValue", "WriteBack": True}},
            {"key": f"{p}_cfg_max_cp", "type": t_val_copy(val_ty), "fields": {"Source": f"$member:{max_vf}.Value", "Target": f"$member:{p}_cfg_max_in_parser.ParsedValue", "WriteBack": True}},
            # ShowMax inline visibility (inside fixed-width MaxSlot) & ±10 buttons visibility
            {"key": f"{p}_max_inline_vis", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{showmax_vf}.Value", "Target": f"$slot-member:{p}_max_inline.IsActive", "WriteBack": False}},
            {"key": f"{p}_m10_vis", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{step10_vf}.Value", "Target": f"$slot-member:{p}_btn_m10.IsActive", "WriteBack": False}},
            {"key": f"{p}_p10_vis", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{step10_vf}.Value", "Target": f"$slot-member:{p}_btn_p10.IsActive", "WriteBack": False}},
            # Toggle button highlight tints in settings row (drive Button.BaseColor so hover ColorDrivers stay active)
            {"key": f"{p}_gmo_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Purple"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{p}_btn_gmo_btn.BaseColor"}},
            {"key": f"{p}_gmo_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{gmo_vf}.Value", "Target": f"$member:{p}_gmo_tint.State", "WriteBack": False}},
            {"key": f"{p}_smax_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Cyan"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{p}_cfg_smax_btn.BaseColor"}},
            {"key": f"{p}_smax_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{showmax_vf}.Value", "Target": f"$member:{p}_smax_tint.State", "WriteBack": False}},
            {"key": f"{p}_s10_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Cyan"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{p}_cfg_s10_btn.BaseColor"}},
            {"key": f"{p}_s10_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{step10_vf}.Value", "Target": f"$member:{p}_s10_tint.State", "WriteBack": False}},
            {"key": f"{p}_mins_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Green"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{p}_cfg_mins_btn.BaseColor"}},
            {"key": f"{p}_mins_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{minstop_vf}.Value", "Target": f"$member:{p}_mins_tint.State", "WriteBack": False}},
            {"key": f"{p}_maxs_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Green"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{p}_cfg_maxs_btn.BaseColor"}},
            {"key": f"{p}_maxs_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{maxstop_vf}.Value", "Target": f"$member:{p}_maxs_tint.State", "WriteBack": False}},
        ]
    )

    def shift_btn(bk: str, nm: str, lbl: str, delta, bg: list[float], text_size: float = 14.0) -> dict:
        if val_ty == "float":
            extra = [
                {"key": f"{bk}_rset", "type": T_BTN_REF_SET_SLOT, "fields": {"TargetReference": "$member:rf_act_slot.Reference"}},
                {"key": f"{bk}_arg_drv", "type": t_drv_drv(SLOT_T), "fields": {"VariableName": "Row/DataSlot", "Target": f"$member:{bk}_rset.SetReference"}, "identityFields": ["VariableName"]},
                {"key": f"{bk}_fset", "type": t_btn_set("float"), "fields": {"TargetValue": "$member:vf_act_float.Value", "SetValue": float(delta)}},
                {"key": f"{bk}_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Act.ShiftFloat", "ExcludeDisabled": False}},
            ]
        else:
            sh_k = f"{bk}_sh"
            extra = [
                {"key": sh_k, "type": t_btn_shift(val_ty), "fields": {"TargetValue": f"$member:{val_vf}.Value", "Delta": delta, "WrapAround": False}},
                {"key": f"{bk}_mincp", "type": t_val_copy(val_ty), "fields": {"Source": f"$member:{p}_eff_min.Value", "Target": f"$member:{sh_k}.Min", "WriteBack": False}},
                {"key": f"{bk}_maxcp", "type": t_val_copy(val_ty), "fields": {"Source": f"$member:{p}_eff_max.Value", "Target": f"$member:{sh_k}.Max", "WriteBack": False}},
            ]
        return button_slot(
            bk,
            nm,
            lbl,
            "pnl_sprite_sm",
            bg,
            text_size=text_size,
            layout={"FlexibleHeight": 1.0},
            extra_comps=extra,
        )

    def step_col(col_k: str, col_nm: str, btn1_node: dict, btn10_node: dict) -> dict:
        """Vertical stack: ±1 fills full height when ±10 is OFF, or splits 50/50 vertically (±1 top, ±10 bottom) when ON."""
        return {
            "slot": {"key": col_k, "name": col_nm},
            "components": [
                rect_comp(f"{col_k}_rect"),
                layout_elem(f"{col_k}_le", MinWidth=46, PreferredWidth=46),
                {"key": f"{col_k}_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 2, "ForceExpandWidth": True, "ForceExpandHeight": True}},
                {
                    "key": f"{col_k}_ul_vis",
                    "type": t_dvv_drv("bool"),
                    "fields": {"VariableName": "Panel/IsUnlocked", "Target": f"$slot-member:{col_k}.IsActive", "DefaultValue": True},
                    "identityFields": ["VariableName"],
                },
            ],
            "children": [btn1_node, btn10_node],
        }

    # Unified widths across BOTH int and float so -, Value, /, Max, + align 100% vertically
    val_w = 78
    max_w = 68
    max_slot_w = 14 + 2 + max_w
    sub_red_10 = [0.29, 0.14, 0.17, 1.0]
    sub_green_10 = [0.10, 0.25, 0.13, 1.0]

    minus_col = step_col(
        f"{p}_minus_col",
        "MinusCol",
        shift_btn(f"{p}_btn_m1", "BtnM1", f"-{int(step1)}", -step1, STYLE["Sub.Red"], text_size=13.5),
        shift_btn(f"{p}_btn_m10", "BtnM10", f"-{int(step10)}", -step10, sub_red_10, text_size=12.0),
    )
    plus_col = step_col(
        f"{p}_plus_col",
        "PlusCol",
        shift_btn(f"{p}_btn_p1", "BtnP1", f"+{int(step1)}", step1, STYLE["Sub.Green"], text_size=13.5),
        shift_btn(f"{p}_btn_p10", "BtnP10", f"+{int(step10)}", step10, sub_green_10, text_size=12.0),
    )

    main_row = {
        "slot": {"key": f"{p}_main", "name": "MainRow"},
        "components": [
            rect_comp(f"{p}_main_rect"),
            layout_elem(f"{p}_main_le", MinHeight=44, PreferredHeight=44),
            {"key": f"{p}_main_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 6, "HorizontalAlign": "Left", "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [
            text_input_slot(
                f"{p}_name_in",
                "NameInput",
                "pnl_sprite_sm",
                placeholder="項目名",
                text_size=15.0,
                bg_color=STYLE["Neutrals.Dark"],
                layout={"MinWidth": STAT_NAME_W, "PreferredWidth": STAT_NAME_W},
                extra_comps=[
                    *_name_autosan_comps(f"{p}_name_in", px_ref[0]),
                    *_input_gate_comps(f"{p}_name_in", "Panel/IsEditActive", bg_pair=(STYLE["Neutrals.Dark"], STAT_ROW_BG)),
                ],
            ),
            minus_col,
            numeric_input_slot(
                f"{p}_val_in",
                "ValueInput",
                val_ty,
                "pnl_sprite_sm",
                initial_val=zero_v,
                text_size=18.0,
                text_color=STYLE["Hero.Cyan"],
                bg_color=STYLE["Neutrals.Dark"],
                layout={"MinWidth": val_w, "PreferredWidth": val_w},
                extra_comps=_input_gate_comps(f"{p}_val_in", "Panel/IsUnlocked", bg_pair=(STYLE["Neutrals.Dark"], STAT_ROW_BG)),
            ),
            plus_col,
            {
                "slot": {"key": f"{p}_max_slot", "name": "MaxSlot"},
                "components": [
                    rect_comp(f"{p}_mslot_rect"),
                    layout_elem(f"{p}_mslot_le", MinWidth=max_slot_w, PreferredWidth=max_slot_w),
                ],
                "children": [
                    {
                        "slot": {"key": f"{p}_max_inline", "name": "MaxInline"},
                        "components": [
                            rect_comp(f"{p}_mi_rect"),
                            {"key": f"{p}_mi_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 2, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                        ],
                        "children": [
                            text_slot(f"{p}_slash", "Slash", content="/", size=15.0, color=STYLE["Neutrals.Sub"], h_align="Center", layout={"MinWidth": 14, "PreferredWidth": 14}),
                            numeric_input_slot(
                                f"{p}_max_in",
                                "MaxInput",
                                val_ty,
                                "pnl_sprite_sm",
                                initial_val=max_default,
                                text_size=15.0,
                                text_color=[0.74, 0.82, 0.90, 1.0],
                                bg_color=STYLE["Neutrals.Dark"],
                                layout={"MinWidth": max_w, "PreferredWidth": max_w},
                                extra_comps=_input_gate_comps(f"{p}_max_in", "Panel/IsUnlocked", bg_pair=(STYLE["Neutrals.Dark"], STAT_ROW_BG)),
                            ),
                        ],
                    }
                ],
            },
            {"slot": {"key": f"{p}_spacer", "name": "RightSpacer"}, "components": [rect_comp(f"{p}_sp_rect"), layout_elem(f"{p}_sp_le", FlexibleWidth=1.0)]},
            *_stat_common_edit_controls(p, gmo_vf),
        ],
    }

    cfg_row = {
        "slot": {"key": f"{p}_cfg", "name": "EditConfigRow"},
        "components": [
            rect_comp(f"{p}_cfg_rect"),
            layout_elem(f"{p}_cfg_le", MinHeight=28, PreferredHeight=28),
            {"key": f"{p}_cfg_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4, "HorizontalAlign": "Left", "ForceExpandWidth": False, "ForceExpandHeight": True}},
            {"key": f"{p}_cfg_vis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "Panel/IsEditActive", "Target": f"$slot-member:{p}_cfg.IsActive", "DefaultValue": False}, "identityFields": ["VariableName"]},
        ],
        "children": [
            {"slot": {"key": f"{p}_cfg_indent", "name": "Indent"}, "components": [rect_comp(f"{p}_cfg_ind_rect"), layout_elem(f"{p}_cfg_ind_le", MinWidth=STAT_NAME_W + 2, PreferredWidth=STAT_NAME_W + 2)]},
            button_slot(f"{p}_cfg_smax", "TogShowMax", "最大表示", "pnl_sprite_sm", STYLE["Neutrals.Mid"], text_size=12.0, layout={"MinWidth": 62, "PreferredWidth": 62}, extra_comps=[{"key": f"{p}_cfg_smax_t", "type": T_BTN_TOGGLE, "fields": {"TargetValue": f"$member:{showmax_vf}.Value"}}]),
            button_slot(f"{p}_cfg_s10", "TogStep10", "±10", "pnl_sprite_sm", STYLE["Neutrals.Mid"], text_size=12.0, layout={"MinWidth": 40, "PreferredWidth": 40}, extra_comps=[{"key": f"{p}_cfg_s10_t", "type": T_BTN_TOGGLE, "fields": {"TargetValue": f"$member:{step10_vf}.Value"}}]),
            button_slot(f"{p}_cfg_mins", "TogMinStop", "下限止", "pnl_sprite_sm", STYLE["Neutrals.Mid"], text_size=12.0, layout={"MinWidth": 50, "PreferredWidth": 50}, extra_comps=[{"key": f"{p}_cfg_mins_t", "type": T_BTN_TOGGLE, "fields": {"TargetValue": f"$member:{minstop_vf}.Value"}}]),
            button_slot(f"{p}_cfg_maxs", "TogMaxStop", "上限止", "pnl_sprite_sm", STYLE["Neutrals.Mid"], text_size=12.0, layout={"MinWidth": 50, "PreferredWidth": 50}, extra_comps=[{"key": f"{p}_cfg_maxs_t", "type": T_BTN_TOGGLE, "fields": {"TargetValue": f"$member:{maxstop_vf}.Value"}}]),
            text_slot(f"{p}_cfg_min_lbl", "MinLabel", content="Min:", size=12.0, color=STYLE["Neutrals.Sub"], h_align="Right", layout={"MinWidth": 30, "PreferredWidth": 30}),
            numeric_input_slot(f"{p}_cfg_min_in", "MinInput", val_ty, "pnl_sprite_sm", initial_val=zero_v, text_size=13.0, text_color=STYLE["Neutrals.Light"], bg_color=STYLE["Neutrals.Dark"], layout={"MinWidth": 56, "PreferredWidth": 56}),
            text_slot(f"{p}_cfg_max_lbl", "MaxLabel", content="Max:", size=12.0, color=STYLE["Neutrals.Sub"], h_align="Right", layout={"MinWidth": 32, "PreferredWidth": 32}),
            numeric_input_slot(f"{p}_cfg_max_in", "MaxInput", val_ty, "pnl_sprite_sm", initial_val=max_default, text_size=13.0, text_color=STYLE["Neutrals.Light"], bg_color=STYLE["Neutrals.Dark"], layout={"MinWidth": 56, "PreferredWidth": 56}),
        ],
    }

    return {
        "slot": {"key": root_k, "name": f"TplStat_{kind}"},
        "components": [
            {"key": f"{p}_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Row", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            rect_comp(f"{p}_rect"),
            {"key": f"{p}_card_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STAT_ROW_BG, "InteractionTarget": True}},
            {"key": f"{p}_row_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
            {"key": f"{p}_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 4, "PaddingBottom": 4, "PaddingLeft": 8, "PaddingRight": 8, "Spacing": 4, "ForceExpandWidth": True, "ForceExpandHeight": False}},
            {"key": f"{p}_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "PreferredSize"}},
        ],
        "children": [row_dv, main_row, cfg_row],
    }


def build_tpl_stat_string(kind: str, multiline: bool) -> dict:
    p = f"tst_{kind}"
    root_k = f"pnl_tpl_stat_{kind}"
    row_dv, px_ref = _row_base_dv(p, root_k)

    gmo_vf = f"{p}_gmo_edit_vf"
    row_dv["components"].extend(
        [
            {"key": gmo_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
            *_gmonly_vis_comps(p, root_k, gmo_vf),
        ]
    )
    _byid_bind(row_dv["components"], f"{p}_name_bi", "string", px_ref, "Name", f"$member:{p}_name_in_txt.Content")
    _byid_bind(row_dv["components"], f"{p}_val_bi", "string", px_ref, "Value", f"$member:{p}_val_in_txt.Content")
    _byid_bind(row_dv["components"], f"{p}_gmo_bi", "bool", px_ref, "IsGMOnly", f"$member:{gmo_vf}.Value")
    row_dv["components"].extend(
        [
            {"key": f"{p}_gmo_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Purple"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{p}_btn_gmo_btn.BaseColor"}},
            {"key": f"{p}_gmo_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{gmo_vf}.Value", "Target": f"$member:{p}_gmo_tint.State", "WriteBack": False}},
        ]
    )

    h = 78 if multiline else 40
    return {
        "slot": {"key": root_k, "name": f"TplStat_{kind}"},
        "components": [
            {"key": f"{p}_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Row", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            rect_comp(f"{p}_rect"),
            layout_elem(f"{p}_le", MinHeight=h, PreferredHeight=h),
            {"key": f"{p}_card_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STAT_ROW_BG, "InteractionTarget": True}},
            {"key": f"{p}_row_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
            {"key": f"{p}_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 4, "PaddingBottom": 4, "PaddingLeft": 8, "PaddingRight": 8, "Spacing": 6, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [
            row_dv,
            text_input_slot(
                f"{p}_name_in",
                "NameInput",
                "pnl_sprite_sm",
                placeholder="項目名",
                text_size=15.0,
                bg_color=STYLE["Neutrals.Dark"],
                layout={"MinWidth": STAT_NAME_W, "PreferredWidth": STAT_NAME_W},
                extra_comps=[
                    *_name_autosan_comps(f"{p}_name_in", px_ref[0]),
                    *_input_gate_comps(f"{p}_name_in", "Panel/IsEditActive", bg_pair=(STYLE["Neutrals.Dark"], STAT_ROW_BG)),
                ],
            ),
            text_input_slot(
                f"{p}_val_in",
                "ValueInput",
                "pnl_sprite_sm",
                placeholder="テキスト入力...",
                text_size=15.0,
                bg_color=STYLE["Neutrals.Dark"],
                multiline=multiline,
                layout={"MinWidth": 160, "FlexibleWidth": 1.0},
                extra_comps=_input_gate_comps(f"{p}_val_in", "Panel/IsUnlocked", bg_pair=(STYLE["Neutrals.Dark"], STAT_ROW_BG)),
            ),
            *_stat_common_edit_controls(p, gmo_vf),
        ],
    }


def build_tpl_stat_bool() -> dict:
    p = "tst_bool"
    root_k = "pnl_tpl_stat_bool"
    row_dv, px_ref = _row_base_dv(p, root_k)

    val_vf = f"{p}_val_vf"
    gmo_vf = f"{p}_gmo_edit_vf"
    row_dv["components"].extend(
        [
            {"key": val_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": gmo_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
            *_gmonly_vis_comps(p, root_k, gmo_vf),
        ]
    )
    _byid_bind(row_dv["components"], f"{p}_name_bi", "string", px_ref, "Name", f"$member:{p}_name_in_txt.Content")
    _byid_bind(row_dv["components"], f"{p}_val_bi", "bool", px_ref, "Value", f"$member:{val_vf}.Value")
    _byid_bind(row_dv["components"], f"{p}_gmo_bi", "bool", px_ref, "IsGMOnly", f"$member:{gmo_vf}.Value")
    row_dv["components"].extend(
        [
            {"key": f"{p}_val_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Green"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{p}_tog_btn_btn.BaseColor"}},
            {"key": f"{p}_val_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{val_vf}.Value", "Target": f"$member:{p}_val_tint.State", "WriteBack": False}},
            {"key": f"{p}_val_lbl", "type": t_bool_drv("string"), "fields": {"TrueValue": "ON", "FalseValue": "OFF", "TargetField": f"$member:{p}_tog_btn_lbl_txt.Content"}},
            {"key": f"{p}_val_lbl_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{val_vf}.Value", "Target": f"$member:{p}_val_lbl.State", "WriteBack": False}},
            {"key": f"{p}_gmo_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Purple"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{p}_btn_gmo_btn.BaseColor"}},
            {"key": f"{p}_gmo_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{gmo_vf}.Value", "Target": f"$member:{p}_gmo_tint.State", "WriteBack": False}},
        ]
    )

    return {
        "slot": {"key": root_k, "name": "TplStat_bool"},
        "components": [
            {"key": f"{p}_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Row", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            rect_comp(f"{p}_rect"),
            layout_elem(f"{p}_le", MinHeight=40, PreferredHeight=40),
            {"key": f"{p}_card_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STAT_ROW_BG, "InteractionTarget": True}},
            {"key": f"{p}_row_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
            {"key": f"{p}_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 4, "PaddingBottom": 4, "PaddingLeft": 8, "PaddingRight": 8, "Spacing": 6, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [
            row_dv,
            text_input_slot(
                f"{p}_name_in",
                "NameInput",
                "pnl_sprite_sm",
                placeholder="フラグ名",
                text_size=15.0,
                bg_color=STYLE["Neutrals.Dark"],
                layout={"MinWidth": STAT_NAME_W, "PreferredWidth": STAT_NAME_W},
                extra_comps=[
                    *_name_autosan_comps(f"{p}_name_in", px_ref[0]),
                    *_input_gate_comps(f"{p}_name_in", "Panel/IsEditActive", bg_pair=(STYLE["Neutrals.Dark"], STAT_ROW_BG)),
                ],
            ),
            {
                "slot": {"key": f"{p}_val_wrap", "name": "BoolValueWrap"},
                "components": [
                    rect_comp(f"{p}_vw_rect"),
                    layout_elem(f"{p}_vw_le", MinWidth=160, FlexibleWidth=1.0),
                    {"key": f"{p}_vw_hlay", "type": T_HLAYOUT, "fields": {"HorizontalAlign": "Left", "ForceExpandWidth": False, "ForceExpandHeight": True}},
                ],
                "children": [
                    button_slot(
                        f"{p}_tog_btn",
                        "BtnToggle",
                        "OFF",
                        "pnl_sprite_sm",
                        STYLE["Neutrals.Mid"],
                        text_size=15.0,
                        layout={"MinWidth": 78, "PreferredWidth": 78},
                        extra_comps=[
                            {"key": f"{p}_tog_comp", "type": T_BTN_TOGGLE, "fields": {"TargetValue": f"$member:{val_vf}.Value"}},
                            *_input_gate_comps(f"{p}_tog_btn", "Panel/IsUnlocked", is_text_field=False, toggle_comp_key=f"{p}_tog_comp"),
                        ],
                    ),
                ],
            },
            *_stat_common_edit_controls(p, gmo_vf),
        ],
    }


def build_tpl_cmd_row() -> dict:
    """Editable split chat palette row: Command (expr) + 【Label】 + EditMode reorder/delete."""
    p = "tcmd"
    root_k = "pnl_tpl_cmd_row"
    row_dv, px_ref = _row_base_dv(p, root_k)

    _byid_bind(row_dv["components"], f"{p}_cmd_bi", "string", px_ref, "Command", f"$member:{p}_cmd_in_txt.Content")
    _byid_bind(row_dv["components"], f"{p}_lbl_bi", "string", px_ref, "Label", f"$member:{p}_lbl_in_txt.Content")
    # Show 【Label】 block whenever Label is non-empty (normalizing null -> "" via FormatDriver) OR EditMode is active
    row_dv["children"] = [
        {
            "slot": {"key": f"{p}_lbl_norm_slot", "name": "LabelNorm"},
            "components": [
                {"key": f"{p}_lbl_norm", "type": t_vf("string"), "initialFields": {"Value": ""}},
                {
                    "key": f"{p}_lbl_norm_fmt",
                    "type": T_FMT,
                    "fields": {"Format": "{0}", "Sources": [f"$member:{p}_lbl_in_txt.Content"], "Text": f"$member:{p}_lbl_norm.Value"},
                    "identityFields": ["Format"],
                },
            ],
        }
    ]
    row_dv["components"].extend(
        [
            {"key": f"{p}_lbl_has", "type": t_vf("bool"), "initialFields": {"Value": False}},
            {
                "key": f"{p}_lbl_has_eq",
                "type": t_eq_drv("string"),
                "fields": {"TargetValue": f"$member:{p}_lbl_norm.Value", "Reference": "", "Invert": True, "Target": f"$member:{p}_lbl_has.Value"},
            },
            {"key": f"{p}_edit_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
            {
                "key": f"{p}_edit_drv",
                "type": t_dvv_drv("bool"),
                "fields": {"VariableName": "Panel/IsEditActive", "Target": f"$member:{p}_edit_vf.Value", "DefaultValue": False},
                "identityFields": ["VariableName"],
            },
            {
                "key": f"{p}_lbl_vis_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "Any",
                    "Target": f"$slot-member:{p}_lbl_wrap.IsActive",
                    "Conditions": [{"Field": f"$member:{p}_lbl_has.Value"}, {"Field": f"$member:{p}_edit_vf.Value"}],
                },
            },
        ]
    )

    lbl_wrap = {
        "slot": {"key": f"{p}_lbl_wrap", "name": "LabelWrap"},
        "components": [
            rect_comp(f"{p}_lw_rect"),
            layout_elem(f"{p}_lw_le", MinWidth=120, FlexibleWidth=0.75),
            {"key": f"{p}_lw_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 2, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [
            text_slot(f"{p}_brk_l", "BrkL", content="【", size=15.0, color=STYLE["Neutrals.Sub"], h_align="Center", layout={"MinWidth": 16, "PreferredWidth": 16}),
            text_input_slot(
                f"{p}_lbl_in",
                "LabelInput",
                "pnl_sprite_sm",
                placeholder="ラベル (例: 目星)",
                text_size=15.0,
                text_color=STYLE["Hero.Yellow"],
                bg_color=STYLE["Neutrals.Dark"],
                layout={"MinWidth": 80, "FlexibleWidth": 1.0},
                extra_comps=_input_gate_comps(f"{p}_lbl_in", "Panel/IsEditActive", bg_pair=(STYLE["Neutrals.Dark"], STAT_ROW_BG)),
            ),
            text_slot(f"{p}_brk_r", "BrkR", content="】", size=15.0, color=STYLE["Neutrals.Sub"], h_align="Center", layout={"MinWidth": 16, "PreferredWidth": 16}),
        ],
    }

    return {
        "slot": {"key": root_k, "name": "TplCmdRow"},
        "components": [
            {"key": f"{p}_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Row", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            rect_comp(f"{p}_rect"),
            layout_elem(f"{p}_le", MinHeight=38, PreferredHeight=38),
            {"key": f"{p}_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STAT_ROW_BG, "InteractionTarget": True}},
            {"key": f"{p}_row_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
            {"key": f"{p}_hlay", "type": T_HLAYOUT, "fields": {"PaddingLeft": 6, "PaddingRight": 6, "PaddingTop": 4, "PaddingBottom": 4, "Spacing": 4, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [
            row_dv,
            text_input_slot(
                f"{p}_cmd_in",
                "CmdInput",
                "pnl_sprite_sm",
                placeholder="コマンド (例: 1d100<=75)",
                text_size=15.0,
                text_color=STYLE["Hero.Cyan"],
                bg_color=STYLE["Neutrals.Dark"],
                layout={"MinWidth": 130, "FlexibleWidth": 1.0},
                extra_comps=_input_gate_comps(f"{p}_cmd_in", "Panel/IsEditActive", bg_pair=(STYLE["Neutrals.Dark"], STAT_ROW_BG)),
            ),
            lbl_wrap,
            _row_slot_btn(f"{p}_btn_up", "BtnUp", "▲", "TRPGChr/Cmd.MoveUp", STYLE["Sub.Green"], "Row/DataSlot", width=22, text_size=11.0, edit_only=True),
            _row_slot_btn(f"{p}_btn_dn", "BtnDown", "▼", "TRPGChr/Cmd.MoveDown", STYLE["Sub.Green"], "Row/DataSlot", width=22, text_size=11.0, edit_only=True),
            _row_slot_btn(f"{p}_btn_del", "BtnDel", "×", "Panel/Cmd.SafeDelete", STYLE["Sub.Red"], "Row/DataSlot", width=24, text_color=STYLE["Hero.Red"], edit_only=True),
        ],
    }


# ---------------------------------------------------------------------------
# Right Pane Templates (per-selected-character isolated Header & Memo)
# Recreated on character switch so bidirectional DynamicFields NEVER retarget
# across characters in multiplayer sessions (zero cross-character overwrite).
# ---------------------------------------------------------------------------

def _sel_action_btn(bk: str, nm: str, lbl: str, tag: str, bg: list[float], w: float = 54.0, text_col=None, edit_only=False) -> dict:
    sel_tag = f"Panel/Sel.{tag.split('.')[-1]}"
    extra = [
        {"key": f"{bk}_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": sel_tag, "ExcludeDisabled": False}},
    ]
    if edit_only:
        extra.append({"key": f"{bk}_evis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "Panel/IsEditActive", "Target": f"$slot-member:{bk}.IsActive", "DefaultValue": False}, "identityFields": ["VariableName"]})
    return button_slot(bk, nm, lbl, "pnl_sprite_sm", bg, text_color=text_col, text_size=14.0, layout={"MinWidth": w, "PreferredWidth": w}, extra_comps=extra)


def build_tpl_hdr_pl_chip() -> dict:
    """Dynamic PL assignment chip (PL1..PLN) inside TplChrHeader/RowKanaPL."""
    p = "thpl"
    root_k = "pnl_tpl_hdr_pl_chip"
    num_k = f"{p}_num_dv"
    cur_k = f"{p}_cur_vf"
    eq_k = f"{p}_eq_vf"
    return button_slot(
        root_k,
        "TplHdrPlChip",
        "PL1",
        "pnl_sprite_sm",
        STYLE["Neutrals.Mid"],
        text_size=12.5,
        layout={"MinWidth": 40, "PreferredWidth": 42},
        extra_comps=[
            {"key": f"{p}_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Chip", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            {"key": num_k, "type": t_dvv("int"), "fields": {"VariableName": "Chip/PLNum", "Value": 1, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": cur_k, "type": t_vf("int"), "initialFields": {"Value": -1}},
            {"key": eq_k, "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": f"{p}_cur_drv", "type": t_dvv_drv("int"), "fields": {"VariableName": "Row/PLNumber", "Target": f"$member:{cur_k}.Value", "DefaultValue": -1}, "identityFields": ["VariableName"]},
            {"key": f"{p}_eq_drv", "type": t_eq_drv("int"), "fields": {"TargetValue": f"$member:{cur_k}.Value", "Target": f"$member:{eq_k}.Value"}},
            {"key": f"{p}_eq_ref_cp", "type": t_val_copy("int"), "fields": {"Source": f"$member:{num_k}.Value", "Target": f"$member:{p}_eq_drv.Reference", "WriteBack": False}},
            {"key": f"{p}_tint_drv", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Cyan"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{root_k}_btn.BaseColor"}},
            {"key": f"{p}_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{eq_k}.Value", "Target": f"$member:{p}_tint_drv.State", "WriteBack": False}},
            {"key": f"{p}_lbl_fmt", "type": T_FMT, "fields": {"Format": "PL{0}", "Sources": [f"$member:{num_k}.Value"], "Text": f"$member:{root_k}_lbl_txt.Content"}, "identityFields": ["Format"]},
            {"key": f"{p}_act_set", "type": t_btn_set("int"), "fields": {"TargetValue": "$member:vf_act_int.Value", "SetValue": 1}},
            {"key": f"{p}_act_cp", "type": t_val_copy("int"), "fields": {"Source": f"$member:{num_k}.Value", "Target": f"$member:{p}_act_set.SetValue", "WriteBack": False}},
            {"key": f"{p}_act_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.SetSelPL", "ExcludeDisabled": False}},
        ],
    )


def build_tpl_hdr_apl_chip() -> dict:
    """Dynamic AllowedPLs toggle chip (PL1..PLN) with clear ON/OFF lighting inside TplChrHeader."""
    p = "thapl"
    root_k = "pnl_tpl_hdr_apl_chip"
    num_k = f"{p}_num_dv"
    on_k = f"{p}_on_dv"
    return button_slot(
        root_k,
        "TplHdrAplChip",
        "PL1",
        "pnl_sprite_sm",
        STYLE["Neutrals.Mid"],
        text_color=STYLE["Neutrals.Sub"],
        text_size=12.0,
        layout={"MinWidth": 40, "PreferredWidth": 42},
        extra_comps=[
            {"key": f"{p}_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Chip", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            {"key": num_k, "type": t_dvv("int"), "fields": {"VariableName": "Chip/PLNum", "Value": 1, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": on_k, "type": t_dvv("bool"), "fields": {"VariableName": "Chip/IsAllowed", "Value": False, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": f"{p}_bg_drv", "type": t_bool_drv("colorX"), "fields": {"TrueValue": APL_ON_BG, "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{root_k}_btn.BaseColor"}},
            {"key": f"{p}_bg_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{on_k}.Value", "Target": f"$member:{p}_bg_drv.State", "WriteBack": False}},
            {"key": f"{p}_tc_drv", "type": t_bool_drv("colorX"), "fields": {"TrueValue": APL_ON_TXT, "FalseValue": STYLE["Neutrals.Sub"], "TargetField": f"$member:{root_k}_lbl_txt.Color"}},
            {"key": f"{p}_tc_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{on_k}.Value", "Target": f"$member:{p}_tc_drv.State", "WriteBack": False}},
            {"key": f"{p}_lbl_fmt", "type": T_FMT, "fields": {"Format": "PL{0}", "Sources": [f"$member:{num_k}.Value"], "Text": f"$member:{root_k}_lbl_txt.Content"}, "identityFields": ["Format"]},
            {"key": f"{p}_act_set", "type": t_btn_set("int"), "fields": {"TargetValue": "$member:vf_act_int.Value", "SetValue": 1}},
            {"key": f"{p}_act_cp", "type": t_val_copy("int"), "fields": {"Source": f"$member:{num_k}.Value", "Target": f"$member:{p}_act_set.SetValue", "WriteBack": False}},
            {"key": f"{p}_act_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.ToggleAllowedPL", "ExcludeDisabled": False}},
        ],
    )


def build_tpl_chr_header(include_chr_actions: bool = True) -> dict:
    px_ref = ("$member:rp_hdr_id_dv.Value", "$member:rp_hdr_has_id.Value")
    bind_comps: list[dict] = [
        {"key": "rp_hdr_id_dv", "type": t_dvv("string"), "fields": {"VariableName": "Row/Id", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        {"key": "rp_hdr_has_id", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": "rp_hdr_has_id_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:rp_hdr_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:rp_hdr_has_id.Value"}},
        {"key": "rp_plnum_vf", "type": t_vf("int"), "initialFields": {"Value": -1}},
        {"key": "rp_plnum_row_df", "type": t_df("int"), "fields": {"VariableName": "Row/PLNumber", "TargetField": "$member:rp_plnum_vf.Value", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        {"key": "rp_plchips_dv", "type": t_drv(SLOT_T), "fields": {"VariableName": "Row/PLChipsSlot", "Reference": "$slot:rp_pl_chips_box", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        {"key": "rp_aplchips_dv", "type": t_drv(SLOT_T), "fields": {"VariableName": "Row/AplChipsSlot", "Reference": "$slot:rp_apl_chips_box", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        {"key": "rp_vis_vf", "type": t_vf("int"), "initialFields": {"Value": 0}},
        {"key": "rp_hidename_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": "rp_mask_name_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": "rp_color_vf", "type": t_vf("colorX"), "initialFields": {"Value": STYLE["Hero.Green"]}},
        {"key": "rp_hdr_uname_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
        {"key": "rp_hdr_edit_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": "rp_hdr_ul_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
        {"key": "rp_hdr_plnum_str_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
        {"key": "rp_hdr_non_npc_str_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
        {"key": "rp_icon_isnull_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
        {"key": "rp_row3_vis_gm_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
    ]
    _byid_bind(bind_comps, "rp_bi_name", "string", px_ref, "Name", "$member:rp_name_in_txt.Content")
    _byid_bind(bind_comps, "rp_bi_kana", "string", px_ref, "NameKana", "$member:rp_kana_in_txt.Content")
    _byid_bind(bind_comps, "rp_bi_plnum", "int", px_ref, "PLNumber", "$member:rp_plnum_vf.Value")
    _byid_bind(bind_comps, "rp_bi_vis", "int", px_ref, "Visibility", "$member:rp_vis_vf.Value")
    _byid_bind(bind_comps, "rp_bi_hidename", "bool", px_ref, "HideName", "$member:rp_hidename_vf.Value")
    _byid_bind(bind_comps, "rp_bi_color", "colorX", px_ref, "Color", "$member:rp_color_vf.Value")
    _byid_bind(bind_comps, "rp_bi_img", TEX_PROVIDER_T, px_ref, "Image", "$member:rp_def_icon_rf.AssetReference", is_ref=True)
    _byid_bind(bind_comps, "rp_hdr_ro_uname", "string", px_ref, "UserName", "$member:rp_hdr_uname_vf.Value", read_only=True, default_val="")
    bind_comps.extend(
        [
            {"key": "rp_col_hdr_cp", "type": t_val_copy("colorX"), "fields": {"Source": "$member:rp_color_vf.Value", "Target": "$member:rp_hdr_frame_img.Tint", "WriteBack": False}},
            {"key": "rp_user_fmt", "type": T_FMT, "fields": {"Format": "担当: {0}", "Sources": ["$member:rp_hdr_uname_vf.Value"], "Text": "$member:rp_user_lbl_txt.Content"}, "identityFields": ["Format"]},
            # Reuse vis_chips equality results (rp_vis_1_eq_vf / rp_vis_2_eq_vf) for badges & AllowedPLs row
            {"key": "rp_hdr_bgm_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_vis_1_eq_vf.Value", "Target": "$slot-member:rp_hdr_badge_gm.IsActive", "WriteBack": False}},
            {"key": "rp_hdr_bres_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_vis_2_eq_vf.Value", "Target": "$slot-member:rp_hdr_badge_res.IsActive", "WriteBack": False}},
            {"key": "rp_vis_is_res", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_vis_2_eq_vf.Value", "Target": "$slot-member:rp_allowed_pls_row.IsActive", "WriteBack": False}},
            # EditMode & Unlocked gating for header controls, icon D&D, compact height, and read-only role badge
            {"key": "rp_hdr_edit_drv", "type": t_dvv_drv("bool"), "fields": {"VariableName": "Panel/IsEditActive", "Target": "$member:rp_hdr_edit_vf.Value", "DefaultValue": False}, "identityFields": ["VariableName"]},
            {"key": "rp_hdr_ul_drv", "type": t_dvv_drv("bool"), "fields": {"VariableName": "Panel/IsUnlocked", "Target": "$member:rp_hdr_ul_vf.Value", "DefaultValue": True}, "identityFields": ["VariableName"]},
            {"key": "rp_role_ro_drv", "type": t_bool_drv("bool"), "fields": {"TrueValue": False, "FalseValue": True, "TargetField": "$slot-member:rp_role_badge.IsActive"}},
            {"key": "rp_role_ro_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hdr_edit_vf.Value", "Target": "$member:rp_role_ro_drv.State", "WriteBack": False}},
            {"key": "rp_icon_recv_en", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hdr_edit_vf.Value", "Target": "$member:rp_icon_recv.Enabled", "WriteBack": False}},
            {"key": "rp_icon_it_en", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hdr_edit_vf.Value", "Target": "$member:rp_icon_box_img.InteractionTarget", "WriteBack": False}},
            # Show drop hint only in EditMode AND when no icon texture is assigned (avoids bleed-through on transparent PNGs)
            {"key": "rp_icon_isnull_eq", "type": T_REF_EQ_TEX, "fields": {"TargetReference": "$member:rp_icon_raw.Texture", "Target": "$member:rp_icon_isnull_vf.Value", "Invert": False}},
            {
                "key": "rp_icon_hint_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "All",
                    "Target": "$slot-member:rp_icon_hint.IsActive",
                    "Conditions": [{"Field": "$member:rp_hdr_edit_vf.Value"}, {"Field": "$member:rp_icon_isnull_vf.Value"}],
                },
            },
            # Show top-right clear button only in EditMode AND when default icon texture is assigned (clears default set)
            {
                "key": "rp_icon_clr_vis_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "All",
                    "Target": "$slot-member:rp_icon_btn_clr.IsActive",
                    "Conditions": [{"Field": "$member:rp_hdr_edit_vf.Value"}, {"Field": "$member:rp_def_icon_isnull_vf.Value", "Invert": True}],
                },
            },
            {"key": "rp_pl_edit_vis", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hdr_edit_vf.Value", "Target": "$slot-member:rp_pl_edit_wrap.IsActive", "WriteBack": False}},
            {"key": "rp_row4_vis", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hdr_edit_vf.Value", "Target": "$slot-member:rp_row4.IsActive", "WriteBack": False}},
            {"key": "rp_kana_ph_drv", "type": t_bool_drv("string"), "fields": {"TrueValue": "<color=#6E7785>カナ</color>", "FalseValue": "", "TargetField": "$member:rp_kana_in_txt.NullContent"}},
            {"key": "rp_kana_ph_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hdr_edit_vf.Value", "Target": "$member:rp_kana_ph_drv.State", "WriteBack": False}},
            # Compact header height (92px in normal/locked mode, 158px in edit mode) + exact square icon box (70x70 / 136x136)
            {"key": "rp_hdr_minh_drv", "type": t_bool_drv("float"), "fields": {"TrueValue": 158.0, "FalseValue": 92.0, "TargetField": "$member:rp_hdr_frame_le.MinHeight"}},
            {"key": "rp_hdr_minh_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hdr_edit_vf.Value", "Target": "$member:rp_hdr_minh_drv.State", "WriteBack": False}},
            {"key": "rp_hdr_prefh_drv", "type": t_bool_drv("float"), "fields": {"TrueValue": 158.0, "FalseValue": 92.0, "TargetField": "$member:rp_hdr_frame_le.PreferredHeight"}},
            {"key": "rp_hdr_prefh_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hdr_edit_vf.Value", "Target": "$member:rp_hdr_prefh_drv.State", "WriteBack": False}},
            {"key": "rp_icon_minw_drv", "type": t_bool_drv("float"), "fields": {"TrueValue": 136.0, "FalseValue": 70.0, "TargetField": "$member:rp_icon_box_le.MinWidth"}},
            {"key": "rp_icon_minw_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hdr_edit_vf.Value", "Target": "$member:rp_icon_minw_drv.State", "WriteBack": False}},
            {"key": "rp_icon_prefw_drv", "type": t_bool_drv("float"), "fields": {"TrueValue": 136.0, "FalseValue": 70.0, "TargetField": "$member:rp_icon_box_le.PreferredWidth"}},
            {"key": "rp_icon_prefw_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hdr_edit_vf.Value", "Target": "$member:rp_icon_prefw_drv.State", "WriteBack": False}},
            # Read-only role label (NPC / GM / PL{n}) for EditMode OFF (reuses rp_pl_npc_eq_vf & rp_pl_0_eq_vf)
            {"key": "rp_hdr_plnum_fmt", "type": T_FMT, "fields": {"Format": "PL{0}", "Sources": ["$member:rp_plnum_vf.Value"], "Text": "$member:rp_hdr_plnum_str_vf.Value"}, "identityFields": ["Format"]},
            {"key": "rp_hdr_non_npc_drv", "type": t_bool_drv("string"), "fields": {"TrueValue": "GM", "FalseValue": "PL1", "TargetField": "$member:rp_hdr_non_npc_str_vf.Value"}},
            {"key": "rp_hdr_non_npc_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_pl_0_eq_vf.Value", "Target": "$member:rp_hdr_non_npc_drv.State", "WriteBack": False}},
            {"key": "rp_hdr_non_npc_fv", "type": t_val_copy("string"), "fields": {"Source": "$member:rp_hdr_plnum_str_vf.Value", "Target": "$member:rp_hdr_non_npc_drv.FalseValue", "WriteBack": False}},
            {"key": "rp_hdr_role_drv", "type": t_bool_drv("string"), "fields": {"TrueValue": "NPC", "FalseValue": "GM", "TargetField": "$member:rp_role_badge_lbl_txt.Content"}},
            {"key": "rp_hdr_role_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_pl_npc_eq_vf.Value", "Target": "$member:rp_hdr_role_drv.State", "WriteBack": False}},
            {"key": "rp_hdr_role_fv", "type": t_val_copy("string"), "fields": {"Source": "$member:rp_hdr_non_npc_str_vf.Value", "Target": "$member:rp_hdr_role_drv.FalseValue", "WriteBack": False}},
            # Restrict RowVisibility (公開/GM限定/PL限定 & 許可PL) to EditMode ON AND GM only (reuses rp_hdr_edit_vf)
            {
                "key": "rp_row3_vis_gm_drv",
                "type": t_dvv_drv("bool"),
                "fields": {"VariableName": "World/TRPG.IsGM", "Target": "$member:rp_row3_vis_gm_vf.Value", "DefaultValue": False},
                "identityFields": ["VariableName"],
            },
            {
                "key": "rp_row3_vis_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "All",
                    "Target": "$slot-member:rp_row3.IsActive",
                    "Conditions": [{"Field": "$member:rp_hdr_edit_vf.Value"}, {"Field": "$member:rp_row3_vis_gm_vf.Value"}],
                },
            },
            # HideName (session state): PL sees static "???" (and Kana hidden); GM can toggle in normal/edit mode while unlocked (static badge when locked)
            {
                "key": "rp_mask_name_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "All",
                    "Target": "$member:rp_mask_name_vf.Value",
                    "Conditions": [{"Field": "$member:rp_hidename_vf.Value"}, {"Field": "$member:rp_row3_vis_gm_vf.Value", "Invert": True}],
                },
            },
            {"key": "rp_name_real_drv", "type": t_bool_drv("bool"), "fields": {"TrueValue": False, "FalseValue": True, "TargetField": "$slot-member:rp_name_in.IsActive"}},
            {"key": "rp_name_real_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_mask_name_vf.Value", "Target": "$member:rp_name_real_drv.State", "WriteBack": False}},
            {"key": "rp_name_mask_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_mask_name_vf.Value", "Target": "$slot-member:rp_name_masked.IsActive", "WriteBack": False}},
            {"key": "rp_kana_real_drv", "type": t_bool_drv("bool"), "fields": {"TrueValue": False, "FalseValue": True, "TargetField": "$slot-member:rp_kana_in.IsActive"}},
            {"key": "rp_kana_real_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_mask_name_vf.Value", "Target": "$member:rp_kana_real_drv.State", "WriteBack": False}},
            {
                "key": "rp_hn_btn_vis_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "All",
                    "Target": "$slot-member:rp_btn_hidename.IsActive",
                    "Conditions": [{"Field": "$member:rp_row3_vis_gm_vf.Value"}, {"Field": "$member:rp_hdr_ul_vf.Value"}],
                },
            },
            {
                "key": "rp_hdr_bhn_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "All",
                    "Target": "$slot-member:rp_hdr_badge_hn.IsActive",
                    "Conditions": [
                        {"Field": "$member:rp_hidename_vf.Value"},
                        {"Field": "$member:rp_row3_vis_gm_vf.Value"},
                        {"Field": "$member:rp_hdr_ul_vf.Value", "Invert": True},
                    ],
                },
            },
            {"key": "rp_hn_btn_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Purple"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": "$member:rp_btn_hidename_btn.BaseColor"}},
            {"key": "rp_hn_btn_tcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hidename_vf.Value", "Target": "$member:rp_hn_btn_tint.State", "WriteBack": False}},
            {"key": "rp_hn_btn_tcol", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Hero.Purple"], "FalseValue": STYLE["Neutrals.Sub"], "TargetField": "$member:rp_btn_hidename_lbl_txt.Color"}},
            {"key": "rp_hn_btn_tccp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hidename_vf.Value", "Target": "$member:rp_hn_btn_tcol.State", "WriteBack": False}},
        ]
    )

    # Fixed NPC (-1) and GM (0) chips; PL1..PLN are populated dynamically in rp_pl_chips_box
    pl_chips = []
    for pl_val, pl_lbl, w in [(-1, "NPC", 40), (0, "GM", 36)]:
        ck = f"rp_pl_{pl_val if pl_val >= 0 else 'npc'}"
        eq_vf = f"{ck}_eq_vf"
        bind_comps.extend(
            [
                {"key": eq_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
                {"key": f"{ck}_eq", "type": t_eq_drv("int"), "fields": {"TargetValue": "$member:rp_plnum_vf.Value", "Reference": pl_val, "Target": f"$member:{eq_vf}.Value"}},
                {"key": f"{ck}_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Cyan"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{ck}_btn.BaseColor"}},
                {"key": f"{ck}_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{eq_vf}.Value", "Target": f"$member:{ck}_tint.State", "WriteBack": False}},
            ]
        )
        pl_chips.append(
            button_slot(
                ck,
                f"BtnPL_{pl_lbl}",
                pl_lbl,
                "pnl_sprite_sm",
                STYLE["Neutrals.Mid"],
                text_size=12.5,
                layout={"MinWidth": w, "PreferredWidth": w},
                extra_comps=[{"key": f"{ck}_set", "type": t_btn_set("int"), "fields": {"TargetValue": "$member:rp_plnum_vf.Value", "SetValue": pl_val}}],
            )
        )

    vis_chips = []
    for v_val, v_lbl, v_on in [(0, "公開", STYLE["Sub.Green"]), (1, "GM限定", STYLE["Sub.Purple"]), (2, "PL限定", STYLE["Sub.Orange"])]:
        ck = f"rp_vis_{v_val}"
        eq_vf = f"{ck}_eq_vf"
        bind_comps.extend(
            [
                {"key": eq_vf, "type": t_vf("bool"), "initialFields": {"Value": False}},
                {"key": f"{ck}_eq", "type": t_eq_drv("int"), "fields": {"TargetValue": "$member:rp_vis_vf.Value", "Reference": v_val, "Target": f"$member:{eq_vf}.Value"}},
                {"key": f"{ck}_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": v_on, "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{ck}_btn.BaseColor"}},
                {"key": f"{ck}_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{eq_vf}.Value", "Target": f"$member:{ck}_tint.State", "WriteBack": False}},
            ]
        )
        vis_chips.append(
            button_slot(
                ck,
                f"BtnVis_{v_val}",
                v_lbl,
                "pnl_sprite_sm",
                STYLE["Neutrals.Mid"],
                text_size=13.0,
                layout={"MinWidth": 62, "PreferredWidth": 66},
                extra_comps=[{"key": f"{ck}_set", "type": t_btn_set("int"), "fields": {"TargetValue": "$member:rp_vis_vf.Value", "SetValue": v_val}}],
            )
        )

    apl_chips = [
        text_slot("rp_apl_lbl", "Label", content="許可PL:", size=12.0, color=STYLE["Hero.Orange"], layout={"MinWidth": 50, "PreferredWidth": 50}),
        {
            "slot": {"key": "rp_apl_scroll_vp", "name": "AplChipsViewport"},
            "components": [
                rect_comp("rp_apl_vp_rect"),
                layout_elem("rp_apl_vp_le", MinWidth=80, FlexibleWidth=1.0),
                {"key": "rp_apl_vp_img", "type": T_IMAGE, "fields": {"Tint": [1.0, 1.0, 1.0, 1.0], "InteractionTarget": True}},
                {"key": "rp_apl_vp_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": False}},
            ],
            "children": [
                {
                    "slot": {"key": "rp_apl_chips_box", "name": "AplChipsBox"},
                    "components": [
                        rect_comp("rp_apl_box_rect", AnchorMin=[0, 0], AnchorMax=[0, 1], Pivot=[0, 0.5]),
                        {"key": "rp_apl_box_img", "type": T_IMAGE, "fields": {"Tint": [0.0, 0.0, 0.0, 0.0], "InteractionTarget": True}},
                        {"key": "rp_apl_box_scroll", "type": T_SCROLL, "fields": {"ViewportOverride": "$component:rp_apl_vp_rect"}, "initialFields": {"NormalizedPosition": [1.0, 0.0]}},
                        {"key": "rp_apl_box_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 3, "HorizontalAlign": "Left", "ForceExpandWidth": False, "ForceExpandHeight": True}},
                        {"key": "rp_apl_box_fit", "type": T_FITTER, "fields": {"HorizontalFit": "PreferredSize", "VerticalFit": "Disabled"}},
                    ],
                }
            ],
        },
    ]

    swatches = [text_slot("rp_pal_lbl", "Label", content="色:", size=13.0, color=STYLE["Neutrals.Sub"], layout={"MinWidth": 26, "PreferredWidth": 26})]
    for cname, cval in PRESET_PALETTE:
        ck = f"rp_sw_{cname.lower()}"
        swatches.append(
            button_slot(
                ck,
                f"Swatch_{cname}",
                "",
                "pnl_sprite_sm",
                cval,
                layout={"MinWidth": 26, "PreferredWidth": 26, "MinHeight": 24, "PreferredHeight": 24},
                extra_comps=[{"key": f"{ck}_set", "type": t_btn_set("colorX"), "fields": {"TargetValue": "$member:rp_color_vf.Value", "SetValue": cval}}],
                explicit_bright=True,
            )
        )

    hud_bind_comps: list[dict] = [
        {"key": "rp_hidehud_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
    ]
    _byid_bind(hud_bind_comps, "rp_bi_hidehud", "bool", px_ref, "HideTokenHud", "$member:rp_hidehud_vf.Value")

    return {
        "slot": {"key": "pnl_tpl_chr_header", "name": "TplChrHeader"},
        "components": [
            {"key": "rp_hdr_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Row", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            rect_comp("rp_hdr_frame_rect"),
            layout_elem("rp_hdr_frame_le", MinHeight=158, PreferredHeight=158),
            {"key": "rp_hdr_frame_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Hero.Green"], "InteractionTarget": False}},
            {"key": "rp_hdr_frame_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 3, "PaddingBottom": 3, "PaddingLeft": 3, "PaddingRight": 3, "ForceExpandWidth": True, "ForceExpandHeight": True}},
        ],
        "children": [
            {
                "slot": {"key": "rp_hdr_dv", "name": "RowDV"},
                "components": bind_comps,
                "children": [
                    {
                        "slot": {"key": "rp_hdr_eff_icon_dv", "name": "ActiveIconBind"},
                        "components": [
                            {"key": "rp_def_icon_rf", "type": T_ASSET_PROXY_TEX},
                            {"key": "rp_hdr_eff_id_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
                            {"key": "rp_hdr_eff_id_drv", "type": t_dvv_drv("string"), "fields": {"Target": "$member:rp_hdr_eff_id_vf.Value", "DefaultValue": ""}},
                            {"key": "rp_hdr_eff_id_fmt", "type": T_FMT, "fields": {"Format": "World/TRPG.Chr.ById.{0}.EffIconId", "Sources": ["$member:rp_hdr_id_dv.Value"], "Text": "$member:rp_hdr_eff_id_drv.VariableName"}, "identityFields": ["Format"]},
                            {"key": "rp_hdr_eff_has_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                            {"key": "rp_hdr_eff_has_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:rp_hdr_eff_id_vf.Value", "Reference": "", "Invert": True, "Target": "$member:rp_hdr_eff_has_vf.Value"}},
                        ],
                        "children": [
                            {
                                "slot": {"key": "rp_hdr_eff_img_dv", "name": "ActiveIconTex"},
                                "components": [
                                    {"key": "rp_hdr_eff_img_drv", "type": t_drv_drv(TEX_PROVIDER_T), "fields": {"Target": "$member:rp_icon_raw.Texture"}},
                                    {"key": "rp_hdr_eff_img_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:rp_hdr_eff_id_vf.Value"], "Text": "$member:rp_hdr_eff_img_drv.VariableName"}},
                                    {"key": "rp_hdr_eff_img_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Image", "TargetField": "$member:rp_hdr_eff_img_fmt.Format"}},
                                    {"key": "rp_hdr_eff_img_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hdr_eff_has_vf.Value", "Target": "$member:rp_hdr_eff_img_gate.State", "WriteBack": False}},
                                ],
                            },
                            {
                                "slot": {"key": "rp_hdr_def_icon_chk", "name": "DefaultIconCheck"},
                                "components": [
                                    {"key": "rp_def_icon_isnull_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
                                    {"key": "rp_def_icon_isnull_eq", "type": T_REF_EQ_TEX, "fields": {"TargetReference": "$member:rp_def_icon_rf.AssetReference", "Target": "$member:rp_def_icon_isnull_vf.Value", "Invert": False}},
                                ],
                            },
                        ],
                    },
                    {
                        "slot": {"key": "rp_hdr_turn_dv", "name": "TurnBtnStyle"},
                        "components": [
                            {"key": "rp_turn_lbl_drv", "type": t_dvv_drv("string"), "fields": {"VariableName": "Panel/TurnBtnLabel", "Target": "$member:rp_btn_turn_lbl_txt.Content", "DefaultValue": "手番:-"}, "identityFields": ["VariableName"]},
                            {"key": "rp_turn_bg_drv", "type": t_dvv_drv("colorX"), "fields": {"VariableName": "Panel/TurnBtnBg", "Target": "$member:rp_btn_turn_btn.BaseColor", "DefaultValue": [0.18, 0.20, 0.25, 1.0]}, "identityFields": ["VariableName"]},
                            {"key": "rp_turn_fg_drv", "type": t_dvv_drv("colorX"), "fields": {"VariableName": "Panel/TurnBtnFg", "Target": "$member:rp_btn_turn_lbl_txt.Color", "DefaultValue": [0.64, 0.68, 0.75, 1.0]}, "identityFields": ["VariableName"]},
                            {"key": "rp_turn_vis_drv", "type": t_dvv_drv("bool"), "fields": {"VariableName": "Panel/IsUnlocked", "Target": "$slot-member:rp_btn_turn.IsActive", "DefaultValue": True}, "identityFields": ["VariableName"]},
                        ],
                    },
                    {"slot": {"key": "rp_hdr_hud_dv", "name": "TokenHudBind"}, "components": hud_bind_comps},
                    {
                        "slot": {"key": "rp_hdr_hud_lbl", "name": "TokenHudLabelStyle"},
                        "components": [
                            {"key": "rp_hud_btn_lbl", "type": t_bool_drv("string"), "fields": {"TrueValue": "HUD:OFF", "FalseValue": "HUD:ON", "TargetField": "$member:rp_btn_tok_hud_lbl_txt.Content"}},
                            {"key": "rp_hud_btn_lcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hidehud_vf.Value", "Target": "$member:rp_hud_btn_lbl.State", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "rp_hdr_hud_bg", "name": "TokenHudBgStyle"},
                        "components": [
                            {"key": "rp_hud_btn_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Neutrals.Mid"], "FalseValue": STYLE["Sub.Cyan"], "TargetField": "$member:rp_btn_tok_hud_btn.BaseColor"}},
                            {"key": "rp_hud_btn_tcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hidehud_vf.Value", "Target": "$member:rp_hud_btn_tint.State", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "rp_hdr_hud_fg", "name": "TokenHudFgStyle"},
                        "components": [
                            {"key": "rp_hud_btn_tcol", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Neutrals.Sub"], "FalseValue": STYLE["Hero.Cyan"], "TargetField": "$member:rp_btn_tok_hud_lbl_txt.Color"}},
                            {"key": "rp_hud_btn_tccp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_hidehud_vf.Value", "Target": "$member:rp_hud_btn_tcol.State", "WriteBack": False}},
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "rp_hdr_inner", "name": "Inner"},
                "components": [
                    rect_comp("rp_hdr_in_rect"),
                    {"key": "rp_hdr_in_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Neutrals.Dark"], "InteractionTarget": False}},
                    {"key": "rp_hdr_in_hlay", "type": T_HLAYOUT, "fields": {"PaddingTop": 8, "PaddingBottom": 8, "PaddingLeft": 10, "PaddingRight": 10, "Spacing": 10, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                ],
                "children": [
                    {
                        "slot": {"key": "rp_icon_box", "name": "IconDropZone"},
                        "components": [
                            rect_comp("rp_icon_box_rect"),
                            layout_elem("rp_icon_box_le", MinWidth=136, PreferredWidth=136),
                            {
                                "key": "rp_icon_box_btn",
                                "type": T_BUTTON,
                                "fields": {
                                    "BaseColor": STYLE["Neutrals.Mid"],
                                    "ColorDrivers": [make_color_driver("rp_icon_box_img", bg_color=STYLE["Neutrals.Mid"])],
                                },
                            },
                            {"key": "rp_icon_box_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "InteractionTarget": True}},
                            {"key": "rp_icon_recv", "type": T_ASSET_RECV_TEX, "fields": {"Reference": "$member:rp_def_icon_rf.AssetReference", "Undoable": True}},
                        ],
                        "children": [
                            text_slot("rp_icon_hint", "DropHint", content="アイコン画像", size=12.0, color=STYLE["Neutrals.Sub"], h_align="Center"),
                            {
                                "slot": {"key": "rp_icon_raw_slot", "name": "IconTexture"},
                                "components": [
                                    rect_comp("rp_icon_raw_rect", OffsetMin=[3, 3], OffsetMax=[-3, -3]),
                                    {"key": "rp_icon_raw", "type": T_RAW_IMAGE, "fields": {"PreserveAspect": True, "InteractionTarget": False}},
                                    {"key": "rp_icon_raw_vis", "type": T_REF_EQ_TEX, "fields": {"TargetReference": "$member:rp_icon_raw.Texture", "Target": "$member:rp_icon_raw.Enabled", "Invert": True}},
                                ],
                            },
                            {
                                "slot": {"key": "rp_icon_btn_clr", "name": "BtnClearIcon"},
                                "components": [
                                    rect_comp("rp_icon_btn_clr_rect", AnchorMin=[0.76, 0.76], AnchorMax=[0.96, 0.96]),
                                    {
                                        "key": "rp_icon_btn_clr_btn",
                                        "type": T_BUTTON,
                                        "fields": {
                                            "BaseColor": [0.36, 0.16, 0.20, 0.88],
                                            "ColorDrivers": [make_color_driver("rp_icon_btn_clr_img", bg_color=[0.36, 0.16, 0.20, 0.88])],
                                        },
                                    },
                                    {
                                        "key": "rp_icon_btn_clr_img",
                                        "type": T_IMAGE,
                                        "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "InteractionTarget": True},
                                    },
                                    {
                                        "key": "rp_icon_btn_clr_set",
                                        "type": T_BTN_REF_SET_TEX,
                                        "fields": {"TargetReference": "$member:rp_def_icon_rf.AssetReference"},
                                    },
                                ],
                                "children": [
                                    text_slot("rp_icon_btn_clr_lbl", "Label", content="×", size=16.0, color=STYLE["Neutrals.Light"], h_align="Center", rect_fields={"OffsetMin": [2, 1], "OffsetMax": [-2, -1]}),
                                ],
                            },
                        ],
                    },
                    {
                        "slot": {"key": "rp_meta", "name": "MetaRows"},
                        "components": [
                            rect_comp("rp_meta_rect"),
                            layout_elem("rp_meta_le", MinWidth=200, FlexibleWidth=1.0),
                            {"key": "rp_meta_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 5, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                        ],
                        "children": [
                            {
                                "slot": {"key": "rp_row1", "name": "RowName"},
                                "components": [rect_comp("rp_r1_rect"), layout_elem("rp_r1_le", MinHeight=34, PreferredHeight=34), {"key": "rp_r1_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 5, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                                "children": [
                                    text_input_slot(
                                        "rp_name_in",
                                        "NameInput",
                                        "pnl_sprite_sm",
                                        placeholder="キャラクター名",
                                        text_size=19.0,
                                        bg_color=STYLE["Neutrals.Dark"],
                                        layout={"MinWidth": 140, "FlexibleWidth": 1.0},
                                        extra_comps=[
                                            *_name_autosan_comps("rp_name_in", px_ref[0]),
                                            *_input_gate_comps("rp_name_in", "Panel/IsEditActive", bg_pair=(STYLE["Neutrals.Mid"], STYLE["Neutrals.Dark"])),
                                        ],
                                    ),
                                    text_slot(
                                        "rp_name_masked",
                                        "NameMasked",
                                        content="???",
                                        size=19.0,
                                        color=STYLE["Neutrals.Light"],
                                        layout={"MinWidth": 140, "FlexibleWidth": 1.0},
                                        rect_fields={"OffsetMin": [8, 2], "OffsetMax": [-8, -2]},
                                        clip=True,
                                    ),
                                    {
                                        "slot": {"key": "rp_hdr_badge_hn", "name": "BadgeHideName"},
                                        "components": [
                                            rect_comp("rp_hbhn_rect"),
                                            layout_elem("rp_hbhn_le", MinWidth=36, PreferredWidth=36),
                                            {"key": "rp_hbhn_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Purple"], "InteractionTarget": False}},
                                        ],
                                        "children": [text_slot("rp_hbhn_lbl", "Label", content="???", size=12.0, color=STYLE["Hero.Purple"], h_align="Center")],
                                    },
                                    button_slot(
                                        "rp_btn_hidename",
                                        "BtnHideName",
                                        "???",
                                        "pnl_sprite_sm",
                                        STYLE["Neutrals.Mid"],
                                        text_color=STYLE["Neutrals.Sub"],
                                        text_size=12.5,
                                        layout={"MinWidth": 44, "PreferredWidth": 44},
                                        extra_comps=[{"key": "rp_btn_hn_tog", "type": T_BTN_TOGGLE, "fields": {"TargetValue": "$member:rp_hidename_vf.Value"}}],
                                    ),
                                    {
                                        "slot": {"key": "rp_hdr_badge_gm", "name": "BadgeGM"},
                                        "components": [
                                            rect_comp("rp_hbgm_rect"),
                                            layout_elem("rp_hbgm_le", MinWidth=58, PreferredWidth=58),
                                            {"key": "rp_hbgm_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Purple"], "InteractionTarget": False}},
                                        ],
                                        "children": [text_slot("rp_hbgm_lbl", "Label", content="GM限定", size=12.0, color=STYLE["Hero.Purple"], h_align="Center")],
                                    },
                                    {
                                        "slot": {"key": "rp_hdr_badge_res", "name": "BadgeRestricted"},
                                        "components": [
                                            rect_comp("rp_hbres_rect"),
                                            layout_elem("rp_hbres_le", MinWidth=54, PreferredWidth=54),
                                            {"key": "rp_hbres_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Orange"], "InteractionTarget": False}},
                                        ],
                                        "children": [text_slot("rp_hbres_lbl", "Label", content="PL限定", size=12.0, color=STYLE["Hero.Orange"], h_align="Center")],
                                    },
                                    icon_button_slot(
                                        "rp_btn_tok",
                                        "BtnSpawnToken",
                                        "pnl_sprite_sm",
                                        STYLE["Sub.Cyan"],
                                        icon_tex_key="pnl_tex_icon_token",
                                        icon_tint=STYLE["Hero.Cyan"],
                                        icon_pad=5.0,
                                        layout={"MinWidth": 34, "PreferredWidth": 34},
                                        extra_comps=[
                                            {"key": "rp_btn_tok_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Sel.SpawnToken", "ExcludeDisabled": False}},
                                            {"key": "rp_btn_tok_vis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "Panel/IsUnlocked", "Target": "$slot-member:rp_btn_tok.IsActive", "DefaultValue": True}, "identityFields": ["VariableName"]},
                                        ],
                                    ),
                                    button_slot(
                                        "rp_btn_tok_hud",
                                        "BtnTokenHud",
                                        "HUD:ON",
                                        "pnl_sprite_sm",
                                        STYLE["Sub.Cyan"],
                                        text_color=STYLE["Hero.Cyan"],
                                        text_size=12.0,
                                        layout={"MinWidth": 60, "PreferredWidth": 60},
                                        extra_comps=[
                                            {"key": "rp_btn_tok_hud_tog", "type": T_BTN_TOGGLE, "fields": {"TargetValue": "$member:rp_hidehud_vf.Value"}},
                                            {"key": "rp_btn_tok_hud_vis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "Panel/IsUnlocked", "Target": "$slot-member:rp_btn_tok_hud.IsActive", "DefaultValue": True}, "identityFields": ["VariableName"]},
                                        ],
                                    ),
                                    button_slot(
                                        "rp_btn_turn",
                                        "BtnTurnState",
                                        "手番:-",
                                        "pnl_sprite_sm",
                                        [0.18, 0.20, 0.25, 1.0],
                                        text_color=[0.64, 0.68, 0.75, 1.0],
                                        text_size=11.5,
                                        layout={"MinWidth": 56, "PreferredWidth": 56},
                                        extra_comps=[
                                            {"key": "rp_btn_turn_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.CycleTurnState", "ExcludeDisabled": False}},
                                        ],
                                    ),
                                    *(
                                        [
                                            _sel_action_btn("rp_btn_dup", "BtnDuplicate", "複製", "TRPGChr/Cmd.DuplicateChr", STYLE["Sub.Cyan"], w=56, text_col=STYLE["Hero.Cyan"], edit_only=True),
                                            _sel_action_btn("rp_btn_del", "BtnDelete", "削除", "Panel/Cmd.SafeDelete", STYLE["Sub.Red"], w=56, text_col=STYLE["Hero.Red"], edit_only=True),
                                        ]
                                        if include_chr_actions
                                        else []
                                    ),
                                ],
                            },
                            {
                                "slot": {"key": "rp_row2", "name": "RowKanaPL"},
                                "components": [rect_comp("rp_r2_rect"), layout_elem("rp_r2_le", MinHeight=28, PreferredHeight=28), {"key": "rp_r2_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 6, "HorizontalAlign": "Left", "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                                "children": [
                                    text_input_slot(
                                        "rp_kana_in",
                                        "KanaInput",
                                        "pnl_sprite_sm",
                                        placeholder="カナ",
                                        text_size=14.0,
                                        bg_color=STYLE["Neutrals.Dark"],
                                        layout={"MinWidth": 88, "PreferredWidth": 108},
                                        extra_comps=_input_gate_comps("rp_kana_in", "Panel/IsEditActive", bg_pair=(STYLE["Neutrals.Mid"], STYLE["Neutrals.Dark"])),
                                    ),
                                    {
                                        "slot": {"key": "rp_role_badge", "name": "RoleBadge"},
                                        "components": [
                                            rect_comp("rp_rb_rect"),
                                            layout_elem("rp_rb_le", MinWidth=48, PreferredWidth=48),
                                            {"key": "rp_rb_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Cyan"], "InteractionTarget": False}},
                                        ],
                                        "children": [text_slot("rp_role_badge_lbl", "Label", content="NPC", size=12.5, color=STYLE["Hero.Cyan"], h_align="Center")],
                                    },
                                    {
                                        "slot": {"key": "rp_pl_edit_wrap", "name": "PLEditWrap"},
                                        "components": [
                                            rect_comp("rp_ple_rect"),
                                            layout_elem("rp_ple_le", MinWidth=180, FlexibleWidth=1.0),
                                            {"key": "rp_ple_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4, "HorizontalAlign": "Left", "ForceExpandWidth": False, "ForceExpandHeight": True}},
                                        ],
                                        "children": [
                                            *pl_chips,
                                            {
                                                "slot": {"key": "rp_pl_scroll_vp", "name": "PLChipsViewport"},
                                                "components": [
                                                    rect_comp("rp_pl_vp_rect"),
                                                    layout_elem("rp_pl_vp_le", MinWidth=80, FlexibleWidth=1.0),
                                                    {"key": "rp_pl_vp_img", "type": T_IMAGE, "fields": {"Tint": [1.0, 1.0, 1.0, 1.0], "InteractionTarget": True}},
                                                    {"key": "rp_pl_vp_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": False}},
                                                ],
                                                "children": [
                                                    {
                                                        "slot": {"key": "rp_pl_chips_box", "name": "PLChipsBox"},
                                                        "components": [
                                                            rect_comp("rp_pl_box_rect", AnchorMin=[0, 0], AnchorMax=[0, 1], Pivot=[0, 0.5]),
                                                            {"key": "rp_pl_box_img", "type": T_IMAGE, "fields": {"Tint": [0.0, 0.0, 0.0, 0.0], "InteractionTarget": True}},
                                                            {"key": "rp_pl_box_scroll", "type": T_SCROLL, "fields": {"ViewportOverride": "$component:rp_pl_vp_rect"}, "initialFields": {"NormalizedPosition": [1.0, 0.0]}},
                                                            {"key": "rp_pl_box_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 3, "HorizontalAlign": "Left", "ForceExpandWidth": False, "ForceExpandHeight": True}},
                                                            {"key": "rp_pl_box_fit", "type": T_FITTER, "fields": {"HorizontalFit": "PreferredSize", "VerticalFit": "Disabled"}},
                                                        ],
                                                    }
                                                ],
                                            },
                                        ],
                                    },
                                    text_slot("rp_user_lbl", "UserLabel", content="担当: ", size=13.0, color=STYLE["Hero.Yellow"], layout={"MinWidth": 96, "PreferredWidth": 130}, clip=True),
                                ],
                            },
                            {
                                "slot": {"key": "rp_row3", "name": "RowVisibility"},
                                "components": [rect_comp("rp_r3_rect"), layout_elem("rp_r3_le", MinHeight=28, PreferredHeight=28), {"key": "rp_r3_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4, "HorizontalAlign": "Left", "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                                "children": [
                                    *vis_chips,
                                    {
                                        "slot": {"key": "rp_allowed_pls_row", "name": "AllowedPLsRow"},
                                        "components": [rect_comp("rp_apl_rect"), layout_elem("rp_apl_le", MinWidth=200, FlexibleWidth=1.0), {"key": "rp_apl_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 3, "HorizontalAlign": "Left", "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                                        "children": apl_chips,
                                    },
                                ],
                            },
                            {
                                "slot": {"key": "rp_row4", "name": "RowPalette"},
                                "components": [rect_comp("rp_r4_rect"), layout_elem("rp_r4_le", MinHeight=26, PreferredHeight=26), {"key": "rp_r4_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 5, "HorizontalAlign": "Left", "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                                "children": swatches,
                            },
                        ],
                    },
                ],
            },
        ],
    }


def build_tpl_chr_memo() -> dict:
    px_ref = ("$member:rp_memo_id_dv.Value", "$member:rp_memo_has_id.Value")
    memo_comps: list[dict] = [
        {"key": "rp_memo_id_dv", "type": t_dvv("string"), "fields": {"VariableName": "Row/Id", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        {"key": "rp_memo_has_id", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": "rp_memo_has_id_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:rp_memo_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:rp_memo_has_id.Value"}},
    ]
    _byid_bind(memo_comps, "rp_bi_memo", "string", px_ref, "Memo", "$member:rp_memo_in_txt.Content")
    return {
        "slot": {"key": "pnl_tpl_chr_memo", "name": "TplChrMemo"},
        "components": [
            {"key": "rp_memo_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Row", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            rect_comp("rp_memo_tpl_rect"),
            layout_elem("rp_memo_tpl_le", FlexibleHeight=1.0),
            {"key": "rp_memo_tpl_vlay", "type": T_VLAYOUT, "fields": {"ForceExpandWidth": True, "ForceExpandHeight": True}},
        ],
        "children": [
            {"slot": {"key": "rp_memo_dv", "name": "RowDV"}, "components": memo_comps},
            scrollable_text_input_slot(
                "rp_memo_in",
                "MemoInput",
                "pnl_sprite_sm",
                placeholder="メモを入力...",
                text_size=16.0,
                bg_color=STYLE["Neutrals.Mid"],
                layout={"FlexibleHeight": 1.0},
                min_scroll_h=520.0,
                extra_comps=_input_gate_comps("rp_memo_in", "Panel/IsUnlocked", bg_pair=(STYLE["Neutrals.Mid"], STYLE["Neutrals.Dark"])),
            ),
        ],
    }


def build_tpl_variant_chip() -> dict:
    """Dynamic priority-ordered vertical variant row for the Appearance ('外見') left sidebar."""
    p = "tvc"
    root_k = "pnl_tpl_var_chip"
    return {
        "slot": {"key": root_k, "name": "TplVariantChip"},
        "components": [
            {"key": f"{p}_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Chip", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            rect_comp(f"{p}_rect"),
            layout_elem(f"{p}_le", MinHeight=32, PreferredHeight=32),
            {
                "key": f"{p}_btn",
                "type": T_BUTTON,
                "fields": {
                    "BaseColor": STYLE["Neutrals.Mid"],
                    "ColorDrivers": [make_color_driver(f"{p}_bg", bg_color=STYLE["Neutrals.Mid"])],
                    "PassThroughVerticalMovement": True,
                },
            },
            {"key": f"{p}_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "InteractionTarget": True}},
            {"key": f"{p}_mask", "type": T_MASK, "fields": {"ShowMaskGraphic": True}},
            {"key": f"{p}_hlay", "type": T_HLAYOUT, "fields": {"PaddingLeft": 6, "PaddingRight": 6, "PaddingTop": 3, "PaddingBottom": 3, "Spacing": 5, "ForceExpandWidth": False, "ForceExpandHeight": True}},
            {"key": f"{p}_act_set", "type": T_BTN_REF_SET_SLOT, "fields": {"TargetReference": "$member:rf_sel_asset_slot.Reference"}},
        ],
        "children": [
            {
                "slot": {"key": f"{p}_dv", "name": "ChipDV"},
                "components": [
                    {"key": f"{p}_id_dv", "type": t_dvv("string"), "fields": {"VariableName": "Chip/Id", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": f"{p}_ds_dv", "type": t_drv(SLOT_T), "fields": {"VariableName": "Chip/DataSlot", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": f"{p}_pri_dv", "type": t_dvv("string"), "fields": {"VariableName": "Chip/Priority", "Value": "1", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": f"{p}_ds_cp", "type": f"[FrooxEngine]FrooxEngine.ReferenceCopy<{SLOT_T}>", "fields": {"Source": f"$member:{p}_ds_dv.Reference", "Target": f"$member:{p}_act_set.SetReference", "WriteBack": False}},
                    {"key": f"{p}_sel_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
                    {"key": f"{p}_sel_drv", "type": t_dvv_drv("string"), "fields": {"VariableName": "Panel/SelAssetId", "Target": f"$member:{p}_sel_vf.Value", "DefaultValue": ""}, "identityFields": ["VariableName"]},
                    {"key": f"{p}_isel_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": f"{p}_isel_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": f"$member:{p}_sel_vf.Value", "Target": f"$member:{p}_isel_vf.Value"}},
                    {"key": f"{p}_isel_ref_cp", "type": t_val_copy("string"), "fields": {"Source": f"$member:{p}_id_dv.Value", "Target": f"$member:{p}_isel_eq.Reference", "WriteBack": False}},
                    {"key": f"{p}_bg_drv", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Cyan"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{p}_btn.BaseColor"}},
                    {"key": f"{p}_bg_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_isel_vf.Value", "Target": f"$member:{p}_bg_drv.State", "WriteBack": False}},
                ],
                "children": [
                    {
                        "slot": {"key": f"{p}_ord_dv", "name": "BindOrder"},
                        "components": [
                            {"key": f"{p}_ord_drv", "type": t_dvv_drv("long"), "fields": {"Target": f"$slot-member:{root_k}.OrderOffset", "DefaultValue": 0}},
                            {"key": f"{p}_ord_fmt", "type": T_FMT, "fields": {"Format": "World/TRPG.Chr.ById.{0}.Order", "Sources": [f"$member:{p}_id_dv.Value"], "Text": f"$member:{p}_ord_drv.VariableName"}, "identityFields": ["Format"]},
                        ],
                    },
                    {
                        "slot": {"key": f"{p}_name_dv", "name": "BindName"},
                        "components": [
                            {"key": f"{p}_nm_vf", "type": t_vf("string"), "initialFields": {"Value": "差分"}},
                            {"key": f"{p}_nm_drv", "type": t_dvv_drv("string"), "fields": {"Target": f"$member:{p}_nm_vf.Value", "DefaultValue": "差分"}},
                            {"key": f"{p}_nm_fmt", "type": T_FMT, "fields": {"Format": "World/TRPG.Chr.ById.{0}.Name", "Sources": [f"$member:{p}_id_dv.Value"], "Text": f"$member:{p}_nm_drv.VariableName"}, "identityFields": ["Format"]},
                        ],
                    },
                    {
                        "slot": {"key": f"{p}_lbl_dv", "name": "FormatLabel"},
                        "components": [
                            {"key": f"{p}_lbl_fmt", "type": T_FMT, "fields": {"Format": "{0}: {1}", "Sources": [f"$member:{p}_pri_dv.Value", f"$member:{p}_nm_vf.Value"], "Text": f"$member:{p}_lbl_txt.Content"}, "identityFields": ["Format"]},
                        ],
                    },
                    {
                        "slot": {"key": f"{p}_mat_dv", "name": "BindMatched"},
                        "components": [
                            {"key": f"{p}_mat_drv", "type": t_dvv_drv("bool"), "fields": {"Target": f"$slot-member:{p}_dot.IsActive", "DefaultValue": False}},
                            {"key": f"{p}_mat_fmt", "type": T_FMT, "fields": {"Format": "World/TRPG.Chr.ById.{0}.CondMatched", "Sources": [f"$member:{p}_id_dv.Value"], "Text": f"$member:{p}_mat_drv.VariableName"}, "identityFields": ["Format"]},
                        ],
                    },
                ],
            },
            {
                "slot": {"key": f"{p}_dot", "name": "MatchDot"},
                "components": [
                    rect_comp(f"{p}_dot_rect"),
                    layout_elem(f"{p}_dot_le", MinWidth=6, PreferredWidth=6),
                    {"key": f"{p}_dot_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Hero.Green"], "InteractionTarget": False}},
                ],
            },
            text_slot(f"{p}_lbl", "Label", content="1: 差分", size=12.5, color=STYLE["Neutrals.Light"], h_align="Left", layout={"MinWidth": 56, "FlexibleWidth": 1.0}, clip=False),
        ],
    }


def build_tpl_chr_standing() -> dict:
    """Per-set isolated Appearance ('外見') editor: Variant condition + Icon + StateColor + 4-view Standing + 3D Figure."""
    px_ref = ("$member:rp_std_id_dv.Value", "$member:rp_std_has_id.Value")
    var_px_ref = ("$member:rp_std_id_dv.Value", "$member:rp_std_has_var_id.Value")
    shared_comps: list[dict] = [
        {"key": "rp_std_id_dv", "type": t_dvv("string"), "fields": {"VariableName": "Row/Id", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        {"key": "rp_std_has_id", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": "rp_std_has_id_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:rp_std_id_dv.Value", "Reference": "", "Invert": True, "Target": "$member:rp_std_has_id.Value"}},
        {"key": "rp_std_isvar_dv", "type": t_dvv("bool"), "fields": {"VariableName": "Row/IsVariant", "Value": False, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        {"key": "rp_std_has_var_id", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {
            "key": "rp_std_has_var_cond",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "All",
                "Target": "$member:rp_std_has_var_id.Value",
                "Conditions": [{"Field": "$member:rp_std_has_id.Value"}, {"Field": "$member:rp_std_isvar_dv.Value"}],
            },
        },
        {"key": "rp_std_edit_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": "rp_std_edit_drv", "type": t_dvv_drv("bool"), "fields": {"VariableName": "Panel/IsEditActive", "Target": "$member:rp_std_edit_vf.Value", "DefaultValue": False}, "identityFields": ["VariableName"]},
        {"key": "rp_var_cond_vis_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_std_isvar_dv.Value", "Target": "$slot-member:rp_var_cond_wrap.IsActive", "WriteBack": False}},
    ]

    # Variant condition bar bindings (gated by HasId && IsVariant so Default set never links non-existent World Cond* vars)
    var_name_bind: list[dict] = []
    _byid_bind(var_name_bind, "rp_vnm_bi", "string", var_px_ref, "Name", "$member:rp_var_name_in_txt.Content")
    var_stat_bind: list[dict] = []
    _byid_bind(var_stat_bind, "rp_vst_bi", "string", var_px_ref, "CondStatName", "$member:rp_var_stat_in_txt.Content")
    var_val_bind: list[dict] = []
    _byid_bind(var_val_bind, "rp_vvl_bi", "string", var_px_ref, "CondValue", "$member:rp_var_val_in_txt.Content")

    var_cond_wrap = {
        "slot": {"key": "rp_var_cond_wrap", "name": "VariantCondWrap"},
        "components": [
            rect_comp("rp_vcw_rect"),
            layout_elem("rp_vcw_le", MinHeight=28, FlexibleHeight=0.0),
            {"key": "rp_vcw_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "PreferredSize"}},
            {"key": "rp_vcw_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.11, 0.13, 0.18, 1.0], "InteractionTarget": False}},
            {"key": "rp_vcw_vlay", "type": T_VLAYOUT, "fields": {"PaddingLeft": 8, "PaddingRight": 8, "PaddingTop": 4, "PaddingBottom": 4, "Spacing": 4, "ForceExpandWidth": True, "ForceExpandHeight": False}},
        ],
        "children": [
            {"slot": {"key": "rp_vc_nm_dv", "name": "BindVarName"}, "components": var_name_bind},
            {"slot": {"key": "rp_vc_st_dv", "name": "BindVarStat"}, "components": var_stat_bind},
            {"slot": {"key": "rp_vc_vl_dv", "name": "BindVarVal"}, "components": var_val_bind},
            {
                "slot": {"key": "rp_vc_ui_dv", "name": "CondUIState"},
                "components": [
                    {"key": "rp_vc_meta_vis", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_std_edit_vf.Value", "Target": "$slot-member:rp_var_meta_btns.IsActive", "WriteBack": False}},
                    {"key": "rp_vc_op_drv", "type": t_dvv_drv("string"), "fields": {"VariableName": "Panel/VarOpLabel", "Target": "$member:rp_var_btn_op_lbl_txt.Content", "DefaultValue": "="}, "identityFields": ["VariableName"]},
                    {"key": "rp_vc_vvis_drv", "type": t_dvv_drv("bool"), "fields": {"VariableName": "Panel/VarValVis", "Target": "$slot-member:rp_var_val_in.IsActive", "DefaultValue": True}, "identityFields": ["VariableName"]},
                    {"key": "rp_vc_st_drv", "type": t_dvv_drv("string"), "fields": {"VariableName": "Panel/VarStatText", "Target": "$member:rp_var_st_lbl_txt.Content", "DefaultValue": ""}, "identityFields": ["VariableName"]},
                    {"key": "rp_vc_sc_drv", "type": t_dvv_drv("colorX"), "fields": {"VariableName": "Panel/VarStatColor", "Target": "$member:rp_var_st_lbl_txt.Color", "DefaultValue": STYLE["Neutrals.Sub"]}, "identityFields": ["VariableName"]},
                ],
                "children": [
                    {
                        "slot": {"key": "rp_vc_op_it_dv", "name": "CondOpGate"},
                        "components": [
                            {"key": "rp_vc_op_it_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_std_edit_vf.Value", "Target": "$member:rp_var_btn_op_img.InteractionTarget", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "rp_vc_opp_vis_dv", "name": "CondOpPrevVis"},
                        "components": [
                            {"key": "rp_vc_opp_vis_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_std_edit_vf.Value", "Target": "$slot-member:rp_var_btn_opp.IsActive", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "rp_vc_opn_vis_dv", "name": "CondOpNextVis"},
                        "components": [
                            {"key": "rp_vc_opn_vis_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_std_edit_vf.Value", "Target": "$slot-member:rp_var_btn_opn.IsActive", "WriteBack": False}},
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "rp_var_meta_row", "name": "VarMetaRow"},
                "components": [
                    rect_comp("rp_vmr_rect"),
                    layout_elem("rp_vmr_le", MinHeight=26, PreferredHeight=26),
                    {"key": "rp_vmr_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 5, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                ],
                "children": [
                    text_slot("rp_vmr_lbl", "Lbl", content="差分名:", size=12.0, color=STYLE["Neutrals.Sub"], layout={"MinWidth": 44, "PreferredWidth": 44}),
                    text_input_slot(
                        "rp_var_name_in",
                        "VarNameInput",
                        "pnl_sprite_sm",
                        placeholder="差分名",
                        text_size=13.5,
                        bg_color=STYLE["Neutrals.Dark"],
                        layout={"MinWidth": 100, "FlexibleWidth": 1.0},
                        extra_comps=_input_gate_comps("rp_var_name_in", "Panel/IsEditActive", bg_pair=(STYLE["Neutrals.Mid"], STYLE["Neutrals.Dark"])),
                    ),
                    {
                        "slot": {"key": "rp_var_meta_btns", "name": "VarMetaBtns"},
                        "components": [
                            rect_comp("rp_vmb_rect"),
                            layout_elem("rp_vmb_le", MinWidth=112, PreferredWidth=112),
                            {"key": "rp_vmb_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                        ],
                        "children": [
                            button_slot("rp_var_btn_ml", "BtnPriUp", "▲", "pnl_sprite_sm", STYLE["Sub.Green"], text_color=STYLE["Hero.Green"], text_size=12.0, layout={"MinWidth": 28, "PreferredWidth": 28}, extra_comps=[{"key": "rp_vml_tr", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.VarMoveLeft", "ExcludeDisabled": False}}]),
                            button_slot("rp_var_btn_mr", "BtnPriDn", "▼", "pnl_sprite_sm", STYLE["Sub.Green"], text_color=STYLE["Hero.Green"], text_size=12.0, layout={"MinWidth": 28, "PreferredWidth": 28}, extra_comps=[{"key": "rp_vmr_tr", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.VarMoveRight", "ExcludeDisabled": False}}]),
                            button_slot("rp_var_btn_del", "BtnVarDel", "削除", "pnl_sprite_sm", STYLE["Sub.Red"], text_color=STYLE["Hero.Red"], text_size=12.0, layout={"MinWidth": 48, "PreferredWidth": 48}, extra_comps=[{"key": "rp_vdel_tr", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.VarDelete", "ExcludeDisabled": False}}]),
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "rp_var_cond_row", "name": "VarCondRow"},
                "components": [
                    rect_comp("rp_vcr_rect"),
                    layout_elem("rp_vcr_le", MinHeight=26, PreferredHeight=26),
                    {"key": "rp_vcr_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                ],
                "children": [
                    text_slot("rp_vcr_lbl", "Lbl", content="条件:", size=12.0, color=STYLE["Neutrals.Sub"], layout={"MinWidth": 32, "PreferredWidth": 32}),
                    text_input_slot(
                        "rp_var_stat_in",
                        "CondStatInput",
                        "pnl_sprite_sm",
                        placeholder="ステータス名",
                        text_size=12.5,
                        bg_color=STYLE["Neutrals.Dark"],
                        layout={"MinWidth": 88, "PreferredWidth": 102},
                        extra_comps=_input_gate_comps("rp_var_stat_in", "Panel/IsEditActive", bg_pair=(STYLE["Neutrals.Mid"], STYLE["Neutrals.Dark"])),
                    ),
                    button_slot("rp_var_btn_opp", "BtnCondOpPrev", "◀", "pnl_sprite_sm", STYLE["Sub.Cyan"], text_color=STYLE["Hero.Cyan"], text_size=11.0, layout={"MinWidth": 22, "PreferredWidth": 22}, extra_comps=[{"key": "rp_vopp_tr", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.VarPrevOp", "ExcludeDisabled": False}}]),
                    button_slot("rp_var_btn_op", "BtnCondOp", "=", "pnl_sprite_sm", STYLE["Sub.Cyan"], text_color=STYLE["Hero.Cyan"], text_size=12.5, layout={"MinWidth": 48, "PreferredWidth": 50}, extra_comps=[{"key": "rp_vop_tr", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.VarNextOp", "ExcludeDisabled": False}}]),
                    button_slot("rp_var_btn_opn", "BtnCondOpNext", "▶", "pnl_sprite_sm", STYLE["Sub.Cyan"], text_color=STYLE["Hero.Cyan"], text_size=11.0, layout={"MinWidth": 22, "PreferredWidth": 22}, extra_comps=[{"key": "rp_vopn_tr", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.VarNextOp", "ExcludeDisabled": False}}]),
                    text_input_slot(
                        "rp_var_val_in",
                        "CondValInput",
                        "pnl_sprite_sm",
                        placeholder="値 A",
                        text_size=12.5,
                        bg_color=STYLE["Neutrals.Dark"],
                        layout={"MinWidth": 52, "FlexibleWidth": 1.0},
                        extra_comps=_input_gate_comps("rp_var_val_in", "Panel/IsEditActive", bg_pair=(STYLE["Neutrals.Mid"], STYLE["Neutrals.Dark"])),
                    ),
                    {
                        "slot": {"key": "rp_var_st_badge", "name": "CondStatusBadge"},
                        "components": [
                            rect_comp("rp_vsb_rect"),
                            layout_elem("rp_vsb_le", MinWidth=48, PreferredWidth=48),
                            {"key": "rp_vsb_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.07, 0.08, 0.11, 0.90], "InteractionTarget": False}},
                        ],
                        "children": [text_slot("rp_var_st_lbl", "Label", content="不一致", size=11.0, color=STYLE["Neutrals.Sub"], h_align="Center")],
                    },
                ],
            },
        ],
    }

    # Set Icon + StateColor compact bar (64px)
    set_icon_bind: list[dict] = []
    _byid_bind(set_icon_bind, "rp_sic_bi", TEX_PROVIDER_T, px_ref, "Image", "$member:rp_set_icon_raw.Texture", is_ref=True)
    scol_has_bind: list[dict] = [{"key": "rp_scol_has_vf", "type": t_vf("bool"), "initialFields": {"Value": False}}]
    _byid_bind(scol_has_bind, "rp_scol_has_bi", "bool", px_ref, "HasStateColor", "$member:rp_scol_has_vf.Value")
    scol_val_bind: list[dict] = [{"key": "rp_scol_val_vf", "type": t_vf("colorX"), "initialFields": {"Value": [1.0, 1.0, 1.0, 1.0]}}]
    _byid_bind(scol_val_bind, "rp_scol_val_bi", "colorX", px_ref, "StateColor", "$member:rp_scol_val_vf.Value")

    scol_swatches = []
    for cname, cval in STATE_COLOR_PALETTE:
        ck = f"rp_scsw_{cname.lower()}"
        scol_swatches.append(
            button_slot(
                ck,
                f"StateSwatch_{cname}",
                "",
                "pnl_sprite_sm",
                cval,
                layout={"MinWidth": 24, "PreferredWidth": 24, "MinHeight": 22, "PreferredHeight": 22},
                extra_comps=[
                    {"key": f"{ck}_setc", "type": t_btn_set("colorX"), "fields": {"TargetValue": "$member:rp_scol_val_vf.Value", "SetValue": cval}},
                    {"key": f"{ck}_setb", "type": t_btn_set("bool"), "fields": {"TargetValue": "$member:rp_scol_has_vf.Value", "SetValue": True}},
                ],
                explicit_bright=True,
            )
        )

    set_ic_bar = {
        "slot": {"key": "rp_set_ic_bar", "name": "SetIconAndColorBar"},
        "components": [
            rect_comp("rp_sicb_rect"),
            layout_elem("rp_sicb_le", MinHeight=64, PreferredHeight=64, FlexibleHeight=0.0),
            {"key": "rp_sicb_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.16, 0.19, 0.25, 1.0], "InteractionTarget": False}},
            {"key": "rp_sicb_hlay", "type": T_HLAYOUT, "fields": {"PaddingLeft": 8, "PaddingRight": 8, "PaddingTop": 4, "PaddingBottom": 4, "Spacing": 10, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [
            {"slot": {"key": "rp_sic_bind_dv", "name": "BindSetIcon"}, "components": set_icon_bind},
            {"slot": {"key": "rp_sch_bind_dv", "name": "BindHasStateCol"}, "components": scol_has_bind},
            {"slot": {"key": "rp_scv_bind_dv", "name": "BindStateCol"}, "components": scol_val_bind},
            {
                "slot": {"key": "rp_sic_st_dv", "name": "SetIconState"},
                "components": [
                    {"key": "rp_sic_isnull_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
                    {"key": "rp_sic_isnull_eq", "type": T_REF_EQ_TEX, "fields": {"TargetReference": "$member:rp_set_icon_raw.Texture", "Target": "$member:rp_sic_isnull_vf.Value", "Invert": False}},
                    {"key": "rp_sic_recv_en", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_std_edit_vf.Value", "Target": "$member:rp_set_icon_recv.Enabled", "WriteBack": False}},
                    {
                        "key": "rp_sic_clr_vis",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "All",
                            "Target": "$slot-member:rp_set_icon_clr.IsActive",
                            "Conditions": [{"Field": "$member:rp_std_edit_vf.Value"}, {"Field": "$member:rp_sic_isnull_vf.Value", "Invert": True}],
                        },
                    },
                ],
                "children": [
                    {
                        "slot": {"key": "rp_sic_it_dv", "name": "SetIconInteract"},
                        "components": [
                            {"key": "rp_sic_it_en", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_std_edit_vf.Value", "Target": "$member:rp_set_icon_bg.InteractionTarget", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "rp_sic_hint_dv", "name": "SetIconHintVis"},
                        "components": [
                            {"key": "rp_sic_hint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_sic_isnull_vf.Value", "Target": "$slot-member:rp_set_icon_hint.IsActive", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "rp_scol_ui_dv", "name": "StateColorUI"},
                        "components": [
                            {"key": "rp_scol_lbl_drv", "type": t_bool_drv("string"), "fields": {"TrueValue": "ON", "FalseValue": "OFF (未設定)", "TargetField": "$member:rp_scol_tog_lbl_txt.Content"}},
                            {"key": "rp_scol_lbl_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_scol_has_vf.Value", "Target": "$member:rp_scol_lbl_drv.State", "WriteBack": False}},
                            {"key": "rp_scol_prev_cp", "type": t_val_copy("colorX"), "fields": {"Source": "$member:rp_scol_val_vf.Value", "Target": "$member:rp_scol_prev_img.Tint", "WriteBack": False}},
                        ],
                        "children": [
                            {
                                "slot": {"key": "rp_scol_vis_dv", "name": "StateColorVis"},
                                "components": [
                                    {"key": "rp_scol_prev_vis", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_scol_has_vf.Value", "Target": "$slot-member:rp_scol_prev.IsActive", "WriteBack": False}},
                                    {"key": "rp_scol_tog_en", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_std_edit_vf.Value", "Target": "$member:rp_scol_tog_img.InteractionTarget", "WriteBack": False}},
                                ],
                            },
                            {
                                "slot": {"key": "rp_scol_pal_dv", "name": "StateColorPalVis"},
                                "components": [
                                    {"key": "rp_scol_pal_vis", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_std_edit_vf.Value", "Target": "$slot-member:rp_scol_pal_row.IsActive", "WriteBack": False}},
                                ],
                            },
                            {
                                "slot": {"key": "rp_scol_togen_dv", "name": "StateColorTogEnable"},
                                "components": [
                                    {"key": "rp_scol_togen_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_std_edit_vf.Value", "Target": "$member:rp_scol_tog_t.Enabled", "WriteBack": False}},
                                ],
                            },
                            {
                                "slot": {"key": "rp_scol_bg_dv", "name": "StateColorBtnBg"},
                                "components": [
                                    {"key": "rp_scol_bg_drv", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Cyan"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": "$member:rp_scol_tog_btn.BaseColor"}},
                                    {"key": "rp_scol_bg_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_scol_has_vf.Value", "Target": "$member:rp_scol_bg_drv.State", "WriteBack": False}},
                                ],
                            },
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "rp_sic_crop_dv", "name": "CropIconBtnState"},
                "components": [
                    {"key": "rp_crop_btn_col_drv", "type": t_dvv_drv("colorX"), "fields": {"VariableName": "Panel/IconCropColor", "Target": "$member:rp_btn_crop_icon_btn.BaseColor", "DefaultValue": STYLE["Sub.Cyan"]}, "identityFields": ["VariableName"]},
                    {
                        "key": "rp_crop_btn_vis",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "All",
                            "Target": "$slot-member:rp_btn_crop_icon.IsActive",
                            "Conditions": [{"Field": "$member:rp_std_edit_vf.Value"}, {"Field": "$member:rp_std_f_isnull_vf.Value", "Invert": True}],
                        },
                    },
                ],
            },
            {
                "slot": {"key": "rp_set_icon_box", "name": "SetIconBox"},
                "components": [
                    rect_comp("rp_sib_rect"),
                    layout_elem("rp_sib_le", MinWidth=56, PreferredWidth=56),
                    {"key": "rp_set_icon_btn", "type": T_BUTTON, "fields": {"BaseColor": [0.07, 0.08, 0.11, 1.0], "ColorDrivers": [make_color_driver("rp_set_icon_bg", bg_color=[0.07, 0.08, 0.11, 1.0])]}},
                    {"key": "rp_set_icon_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "InteractionTarget": False}},
                    {"key": "rp_set_icon_recv", "type": T_ASSET_RECV_TEX, "fields": {"Reference": "$member:rp_set_icon_raw.Texture", "Undoable": True}},
                ],
                "children": [
                    text_slot("rp_set_icon_hint", "Hint", content="アイコン", size=10.5, color=STYLE["Neutrals.Sub"], h_align="Center", v_align="Middle"),
                    {
                        "slot": {"key": "rp_set_icon_raw_s", "name": "IconTex"},
                        "components": [
                            rect_comp("rp_sir_rect", OffsetMin=[2, 2], OffsetMax=[-2, -2]),
                            {"key": "rp_set_icon_raw", "type": T_RAW_IMAGE, "fields": {"PreserveAspect": True, "InteractionTarget": False}},
                            {"key": "rp_set_icon_raw_vis", "type": T_REF_EQ_TEX, "fields": {"TargetReference": "$member:rp_set_icon_raw.Texture", "Target": "$member:rp_set_icon_raw.Enabled", "Invert": True}},
                        ],
                    },
                    {
                        "slot": {"key": "rp_set_icon_clr", "name": "BtnClearSetIcon"},
                        "components": [
                            rect_comp("rp_siclr_rect", AnchorMin=[0.62, 0.62], AnchorMax=[0.96, 0.96]),
                            {"key": "rp_siclr_btn", "type": T_BUTTON, "fields": {"BaseColor": [0.36, 0.16, 0.20, 0.90], "ColorDrivers": [make_color_driver("rp_siclr_img", bg_color=[0.36, 0.16, 0.20, 0.90])]}},
                            {"key": "rp_siclr_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "InteractionTarget": True}},
                            {"key": "rp_siclr_set", "type": T_BTN_REF_SET_TEX, "fields": {"TargetReference": "$member:rp_set_icon_raw.Texture"}},
                        ],
                        "children": [text_slot("rp_siclr_lbl", "Label", content="×", size=12.0, color=STYLE["Neutrals.Light"], h_align="Center")],
                    },
                ],
            },
            button_slot(
                "rp_btn_crop_icon",
                "BtnCropIcon",
                "正面から\nアイコン",
                "pnl_sprite_sm",
                STYLE["Sub.Cyan"],
                text_color=STYLE["Hero.Cyan"],
                text_size=11.5,
                layout={"MinWidth": 72, "PreferredWidth": 72},
                extra_comps=[{"key": "rp_crop_icon_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.ToggleIconCropper", "ExcludeDisabled": False}}],
            ),
            {
                "slot": {"key": "rp_scol_col", "name": "StateColorCol"},
                "components": [
                    rect_comp("rp_scc_rect"),
                    layout_elem("rp_scc_le", MinWidth=180, FlexibleWidth=1.0),
                    {"key": "rp_scc_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 2, "PaddingBottom": 2, "Spacing": 4, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                ],
                "children": [
                    {
                        "slot": {"key": "rp_scol_top", "name": "StateColorTop"},
                        "components": [
                            rect_comp("rp_sct_rect"),
                            layout_elem("rp_sct_le", MinHeight=24, PreferredHeight=24),
                            {"key": "rp_sct_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 6, "HorizontalAlign": "Left", "ForceExpandWidth": False, "ForceExpandHeight": True}},
                        ],
                        "children": [
                            text_slot("rp_scol_lbl", "Lbl", content="状態カラー:", size=12.5, color=STYLE["Neutrals.Sub"], layout={"MinWidth": 72, "PreferredWidth": 72}),
                            button_slot(
                                "rp_scol_tog",
                                "BtnStateColorToggle",
                                "OFF (未設定)",
                                "pnl_sprite_sm",
                                STYLE["Neutrals.Mid"],
                                text_size=12.0,
                                layout={"MinWidth": 88, "PreferredWidth": 88},
                                extra_comps=[{"key": "rp_scol_tog_t", "type": T_BTN_TOGGLE, "fields": {"TargetValue": "$member:rp_scol_has_vf.Value"}}],
                            ),
                            {
                                "slot": {"key": "rp_scol_prev", "name": "ColorPreview"},
                                "components": [
                                    rect_comp("rp_scp_rect"),
                                    layout_elem("rp_scp_le", MinWidth=44, PreferredWidth=44),
                                    {"key": "rp_scol_prev_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [1.0, 1.0, 1.0, 1.0], "InteractionTarget": False}},
                                ],
                            },
                        ],
                    },
                    {
                        "slot": {"key": "rp_scol_pal_row", "name": "StateColorPaletteRow"},
                        "components": [
                            rect_comp("rp_scpr_rect"),
                            layout_elem("rp_scpr_le", MinHeight=24, PreferredHeight=24),
                            {"key": "rp_scpr_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 5, "HorizontalAlign": "Left", "ForceExpandWidth": False, "ForceExpandHeight": True}},
                        ],
                        "children": scol_swatches,
                    },
                ],
            },
        ],
    }

    # Per-character 3D Figure state bindings & preview thumbnail (dedicated sub-slots to uphold 1-slot-1-type)
    fig_bar_bind_comps: list[dict] = [
        {"key": "rp_fig_slot_rf", "type": t_rf(SLOT_T)},
        {"key": "rp_fig_slot_drv", "type": t_drv_drv(SLOT_T), "fields": {"Target": "$member:rp_fig_slot_rf.Reference"}},
        {"key": "rp_fig_slot_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:rp_std_id_dv.Value"], "Text": "$member:rp_fig_slot_drv.VariableName"}},
        {"key": "rp_fig_slot_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.FigureSlot", "TargetField": "$member:rp_fig_slot_fmt.Format"}},
        {"key": "rp_fig_slot_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_std_has_id.Value", "Target": "$member:rp_fig_slot_gate.State", "WriteBack": False}},
        {"key": "rp_fig_has_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": "rp_fig_has_eq", "type": T_REF_EQ_SLOT, "fields": {"TargetReference": "$member:rp_fig_slot_rf.Reference", "Target": "$member:rp_fig_has_vf.Value", "Invert": True}},
        {"key": "rp_fig_st_txt_drv", "type": t_bool_drv("string"), "fields": {"TrueValue": "3Dフィギュア: 設定済", "FalseValue": "3Dフィギュア: 未設定", "TargetField": "$member:rp_fig_status_txt.Content"}},
        {"key": "rp_fig_st_txt_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_fig_has_vf.Value", "Target": "$member:rp_fig_st_txt_drv.State", "WriteBack": False}},
        {"key": "rp_fig_st_col_drv", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Hero.Cyan"], "FalseValue": STYLE["Neutrals.Sub"], "TargetField": "$member:rp_fig_status_txt.Color"}},
        {"key": "rp_fig_st_col_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_fig_has_vf.Value", "Target": "$member:rp_fig_st_col_drv.State", "WriteBack": False}},
        {"key": "rp_fig_cap_lbl_drv", "type": t_dvv_drv("string"), "fields": {"VariableName": "Panel/FigCapLabel", "Target": "$member:rp_fig_btn_cap_lbl_txt.Content", "DefaultValue": "3D撮影 (5秒)"}, "identityFields": ["VariableName"]},
        {"key": "rp_fig_cap_col_drv", "type": t_dvv_drv("colorX"), "fields": {"VariableName": "Panel/FigCapColor", "Target": "$member:rp_fig_btn_cap_btn.BaseColor", "DefaultValue": STYLE["Neutrals.Mid"]}, "identityFields": ["VariableName"]},
    ]
    fig_prev_bind_comps: list[dict] = []
    _byid_bind(fig_prev_bind_comps, "rp_fig_prev_bi", TEX_PROVIDER_T, px_ref, "FigurePreview", "$member:rp_fig_prev_raw.Texture", is_ref=True)
    fig_prev_bind_comps.extend(
        [
            {"key": "rp_fig_prev_has_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": "rp_fig_prev_has_eq", "type": T_REF_EQ_TEX, "fields": {"TargetReference": "$member:rp_fig_prev_raw.Texture", "Target": "$member:rp_fig_prev_has_vf.Value", "Invert": True}},
            {
                "key": "rp_fig_prev_show_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "All",
                    "Target": "$member:rp_fig_prev_raw.Enabled",
                    "Conditions": [{"Field": "$member:rp_fig_has_vf.Value"}, {"Field": "$member:rp_fig_prev_has_vf.Value"}],
                },
            },
            {
                "key": "rp_fig_prev_hint_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "Any",
                    "Target": "$slot-member:rp_fig_prev_hint.IsActive",
                    "Conditions": [{"Field": "$member:rp_fig_has_vf.Value", "Invert": True}, {"Field": "$member:rp_fig_prev_has_vf.Value", "Invert": True}],
                },
            },
        ]
    )
    fig_bar_gate_comps: list[dict] = [
        {"key": "rp_fig_unlk_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": "rp_fig_unlk_drv", "type": t_dvv_drv("bool"), "fields": {"VariableName": "Panel/IsEditActive", "Target": "$member:rp_fig_unlk_vf.Value", "DefaultValue": False}, "identityFields": ["VariableName"]},
        {"key": "rp_fig_cap_vis_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_fig_unlk_vf.Value", "Target": "$slot-member:rp_fig_btn_cap.IsActive", "WriteBack": False}},
        {
            "key": "rp_fig_clr_vis",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "All",
                "Target": "$slot-member:rp_fig_btn_clr.IsActive",
                "Conditions": [{"Field": "$member:rp_fig_unlk_vf.Value"}, {"Field": "$member:rp_fig_has_vf.Value"}],
            },
        },
        {
            "key": "rp_fig_gen_vis",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "All",
                "Target": "$slot-member:rp_fig_btn_gen.IsActive",
                "Conditions": [{"Field": "$member:rp_fig_unlk_vf.Value"}, {"Field": "$member:rp_fig_has_vf.Value"}],
            },
        },
    ]

    fig_pos_gate_comps: list[dict] = [
        {"key": "rp_fig_pos_col_drv", "type": t_dvv_drv("colorX"), "fields": {"VariableName": "Panel/FigPosColor", "Target": "$member:rp_fig_btn_pos_btn.BaseColor", "DefaultValue": STYLE["Neutrals.Mid"]}, "identityFields": ["VariableName"]},
        {
            "key": "rp_fig_pos_vis",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "All",
                "Target": "$slot-member:rp_fig_btn_pos.IsActive",
                "Conditions": [{"Field": "$member:rp_fig_unlk_vf.Value"}, {"Field": "$member:rp_fig_has_vf.Value"}],
            },
        },
    ]

    fig_xfer_gate_comps: list[dict] = [
        {"key": "rp_fig_imp_col_drv", "type": t_dvv_drv("colorX"), "fields": {"VariableName": "Panel/FigImpColor", "Target": "$member:rp_fig_btn_imp_btn.BaseColor", "DefaultValue": STYLE["Neutrals.Mid"]}, "identityFields": ["VariableName"]},
        {"key": "rp_fig_imp_vis_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_fig_unlk_vf.Value", "Target": "$slot-member:rp_fig_btn_imp.IsActive", "WriteBack": False}},
        {
            "key": "rp_fig_exp_vis",
            "type": T_MULTI_BOOL,
            "fields": {
                "Mode": "All",
                "Target": "$slot-member:rp_fig_btn_exp.IsActive",
                "Conditions": [{"Field": "$member:rp_fig_unlk_vf.Value"}, {"Field": "$member:rp_fig_has_vf.Value"}],
            },
        },
    ]

    fig_bar_slot = {
        "slot": {"key": "rp_fig_bar", "name": "Figure3DBar"},
        "components": [
            rect_comp("rp_fig_bar_rect"),
            layout_elem("rp_fig_bar_le", MinHeight=84, PreferredHeight=84, FlexibleHeight=0.0),
            {"key": "rp_fig_bar_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.11, 0.13, 0.18, 1.0], "InteractionTarget": False}},
            {"key": "rp_fig_bar_hlay", "type": T_HLAYOUT, "fields": {"PaddingLeft": 8, "PaddingRight": 8, "PaddingTop": 5, "PaddingBottom": 5, "Spacing": 10, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [
            {"slot": {"key": "rp_fig_bind_dv", "name": "FigureBindDV"}, "components": fig_bar_bind_comps},
            {"slot": {"key": "rp_fig_prev_dv", "name": "FigurePrevDV"}, "components": fig_prev_bind_comps},
            {"slot": {"key": "rp_fig_gate_dv", "name": "FigureGateDV"}, "components": fig_bar_gate_comps},
            {"slot": {"key": "rp_fig_pos_gate_dv", "name": "FigurePosGateDV"}, "components": fig_pos_gate_comps},
            {"slot": {"key": "rp_fig_xfer_gate_dv", "name": "FigureTransferGateDV"}, "components": fig_xfer_gate_comps},
            {
                "slot": {"key": "rp_fig_thumb", "name": "FigureThumbBox"},
                "components": [
                    rect_comp("rp_fig_thumb_rect"),
                    layout_elem("rp_fig_thumb_le", MinWidth=72, PreferredWidth=72),
                    {"key": "rp_fig_thumb_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.07, 0.08, 0.11, 1.0], "InteractionTarget": False}},
                ],
                "children": [
                    text_slot("rp_fig_prev_hint", "Hint", content="3D\nなし", size=12.0, color=STYLE["Neutrals.Sub"], h_align="Center", v_align="Middle", rect_fields={"OffsetMin": [4, 4], "OffsetMax": [-4, -4]}),
                    {
                        "slot": {"key": "rp_fig_prev_slot", "name": "FigurePreviewTex"},
                        "components": [
                            rect_comp("rp_fig_prev_rect", OffsetMin=[4, 4], OffsetMax=[-4, -4]),
                            {"key": "rp_fig_prev_raw", "type": T_RAW_IMAGE, "fields": {"PreserveAspect": True, "InteractionTarget": False, "Enabled": False}},
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "rp_fig_ctrl_col", "name": "FigureCtrlCol"},
                "components": [
                    rect_comp("rp_fig_ctrl_rect"),
                    layout_elem("rp_fig_ctrl_le", MinWidth=180, FlexibleWidth=1.0),
                    {"key": "rp_fig_ctrl_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 2, "PaddingBottom": 2, "Spacing": 6, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                ],
                "children": [
                    {
                        "slot": {"key": "rp_fig_top_row", "name": "FigureTopRow"},
                        "components": [
                            rect_comp("rp_fig_trow_rect"),
                            layout_elem("rp_fig_trow_le", MinHeight=30, PreferredHeight=30),
                            {"key": "rp_fig_trow_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 6, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                        ],
                        "children": [
                            text_slot("rp_fig_status", "StatusLabel", content="3Dフィギュア: 未設定", size=13.5, color=STYLE["Neutrals.Sub"], h_align="Left", layout={"MinWidth": 130, "FlexibleWidth": 1.0}, clip=True),
                            button_slot(
                                "rp_fig_btn_exp",
                                "BtnExportFigure",
                                "エクスポート",
                                "pnl_sprite_sm",
                                STYLE["Sub.Green"],
                                text_color=STYLE["Hero.Green"],
                                text_size=12.0,
                                layout={"MinWidth": 90, "PreferredWidth": 90},
                                extra_comps=[{"key": "rp_fig_exp_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.ExportFigure", "ExcludeDisabled": False}}],
                            ),
                            button_slot(
                                "rp_fig_btn_imp",
                                "BtnImportFigure",
                                "インポート",
                                "pnl_sprite_sm",
                                STYLE["Neutrals.Mid"],
                                text_color=STYLE["Hero.Cyan"],
                                text_size=12.0,
                                layout={"MinWidth": 84, "PreferredWidth": 84},
                                extra_comps=[{"key": "rp_fig_imp_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.ToggleImportDock", "ExcludeDisabled": False}}],
                            ),
                        ],
                    },
                    {
                        "slot": {"key": "rp_fig_btn_row", "name": "FigureBtnRow"},
                        "components": [
                            rect_comp("rp_fig_brow_rect"),
                            layout_elem("rp_fig_brow_le", MinHeight=34, PreferredHeight=34),
                            {"key": "rp_fig_brow_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 6, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                        ],
                        "children": [
                            button_slot(
                                "rp_fig_btn_cap",
                                "BtnCaptureFigure",
                                "3D撮影 (5秒)",
                                "pnl_sprite_sm",
                                STYLE["Neutrals.Mid"],
                                text_size=13.0,
                                layout={"MinWidth": 116, "PreferredWidth": 124, "FlexibleWidth": 1.0},
                                extra_comps=[{"key": "rp_fig_cap_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.CaptureFigure", "ExcludeDisabled": False}}],
                            ),
                            button_slot(
                                "rp_fig_btn_pos",
                                "BtnOffsetFigure",
                                "位置調整",
                                "pnl_sprite_sm",
                                STYLE["Neutrals.Mid"],
                                text_color=STYLE["Neutrals.Light"],
                                text_size=13.0,
                                layout={"MinWidth": 78, "PreferredWidth": 78},
                                extra_comps=[{"key": "rp_fig_pos_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.ToggleOffsetEditor", "ExcludeDisabled": False}}],
                            ),
                            button_slot(
                                "rp_fig_btn_gen",
                                "BtnGen4View",
                                "4面図生成",
                                "pnl_sprite_sm",
                                STYLE["Sub.Cyan"],
                                text_color=STYLE["Hero.Cyan"],
                                text_size=13.0,
                                layout={"MinWidth": 86, "PreferredWidth": 86},
                                extra_comps=[{"key": "rp_fig_gen_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.GenStandingFromFigure", "ExcludeDisabled": False}}],
                            ),
                            button_slot(
                                "rp_fig_btn_clr",
                                "BtnClearFigure",
                                "3D削除",
                                "pnl_sprite_sm",
                                STYLE["Sub.Red"],
                                text_color=STYLE["Hero.Red"],
                                text_size=13.0,
                                layout={"MinWidth": 66, "PreferredWidth": 66},
                                extra_comps=[{"key": "rp_fig_clr_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.ClearFigure", "ExcludeDisabled": False}}],
                            ),
                        ],
                    },
                ],
            },
        ],
    }

    def _standing_cell(p: str, slot_name: str, label: str, dv_field: str) -> dict:
        bind_c: list[dict] = []
        _byid_bind(bind_c, f"{p}_bi", TEX_PROVIDER_T, px_ref, dv_field, f"$member:{p}_raw.Texture", is_ref=True)
        return {
            "slot": {"key": f"{p}_box", "name": slot_name},
            "components": [
                rect_comp(f"{p}_box_rect"),
                layout_elem(f"{p}_box_le", MinWidth=120, FlexibleWidth=1.0, FlexibleHeight=1.0),
                {
                    "key": f"{p}_box_btn",
                    "type": T_BUTTON,
                    "fields": {
                        "BaseColor": [0.11, 0.12, 0.16, 1.0],
                        "ColorDrivers": [make_color_driver(f"{p}_box_img", bg_color=[0.11, 0.12, 0.16, 1.0])],
                    },
                },
                {"key": f"{p}_box_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "InteractionTarget": False}},
                {"key": f"{p}_recv", "type": T_ASSET_RECV_TEX, "fields": {"Reference": f"$member:{p}_raw.Texture", "Undoable": True}},
            ],
            "children": [
                {"slot": {"key": f"{p}_bind_dv", "name": "BindDV"}, "components": bind_c},
                {
                    "slot": {"key": f"{p}_st_dv", "name": "StateDV"},
                    "components": [
                        {"key": f"{p}_isnull_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
                        {"key": f"{p}_isnull_eq", "type": T_REF_EQ_TEX, "fields": {"TargetReference": f"$member:{p}_raw.Texture", "Target": f"$member:{p}_isnull_vf.Value", "Invert": False}},
                        {"key": f"{p}_recv_en", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_std_edit_vf.Value", "Target": f"$member:{p}_recv.Enabled", "WriteBack": False}},
                        {"key": f"{p}_bg_drv", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Neutrals.Mid"], "FalseValue": [0.11, 0.12, 0.16, 1.0], "TargetField": f"$member:{p}_box_btn.BaseColor"}},
                        {
                            "key": f"{p}_clr_vis",
                            "type": T_MULTI_BOOL,
                            "fields": {
                                "Mode": "All",
                                "Target": f"$slot-member:{p}_btn_clr.IsActive",
                                "Conditions": [{"Field": "$member:rp_std_edit_vf.Value"}, {"Field": f"$member:{p}_isnull_vf.Value", "Invert": True}],
                            },
                        },
                    ],
                },
                {
                    "slot": {"key": f"{p}_it_dv", "name": "InteractDV"},
                    "components": [
                        {"key": f"{p}_it_en", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_std_edit_vf.Value", "Target": f"$member:{p}_box_img.InteractionTarget", "WriteBack": False}},
                    ],
                },
                {
                    "slot": {"key": f"{p}_bg_dv", "name": "BgStateDV"},
                    "components": [
                        {"key": f"{p}_bg_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_std_edit_vf.Value", "Target": f"$member:{p}_bg_drv.State", "WriteBack": False}},
                    ],
                },
                {
                    "slot": {"key": f"{p}_hint_dv", "name": "HintStateDV"},
                    "components": [
                        {
                            "key": f"{p}_hint_cond",
                            "type": T_MULTI_BOOL,
                            "fields": {
                                "Mode": "All",
                                "Target": f"$slot-member:{p}_hint.IsActive",
                                "Conditions": [{"Field": "$member:rp_std_edit_vf.Value"}, {"Field": f"$member:{p}_isnull_vf.Value"}],
                            },
                        },
                    ],
                },
                text_slot(
                    f"{p}_hint",
                    "Hint",
                    content=label,
                    size=15.0,
                    color=STYLE["Neutrals.Sub"],
                    h_align="Center",
                    v_align="Middle",
                    rect_fields={"OffsetMin": [12, 12], "OffsetMax": [-12, -12]},
                ),
                {
                    "slot": {"key": f"{p}_raw_slot", "name": "StandingTexture"},
                    "components": [
                        rect_comp(f"{p}_raw_rect", OffsetMin=[10, 10], OffsetMax=[-10, -10]),
                        {"key": f"{p}_raw", "type": T_RAW_IMAGE, "fields": {"PreserveAspect": True, "InteractionTarget": False}},
                        {"key": f"{p}_raw_vis", "type": T_REF_EQ_TEX, "fields": {"TargetReference": f"$member:{p}_raw.Texture", "Target": f"$member:{p}_raw.Enabled", "Invert": True}},
                    ],
                },
                {
                    "slot": {"key": f"{p}_tag", "name": "AngleBadge"},
                    "components": [
                        rect_comp(f"{p}_tag_rect", AnchorMin=[0.0, 1.0], AnchorMax=[0.0, 1.0], OffsetMin=[8, -30], OffsetMax=[54, -8]),
                        {"key": f"{p}_tag_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.06, 0.07, 0.10, 0.82], "InteractionTarget": False}},
                    ],
                    "children": [
                        text_slot(f"{p}_tag_lbl", "Label", content=label, size=12.0, color=STYLE["Neutrals.Light"], h_align="Center", rect_fields={"OffsetMin": [2, 1], "OffsetMax": [-2, -1]}),
                    ],
                },
                {
                    "slot": {"key": f"{p}_btn_clr", "name": "BtnClear"},
                    "components": [
                        rect_comp(f"{p}_btn_clr_rect", AnchorMin=[1.0, 1.0], AnchorMax=[1.0, 1.0], OffsetMin=[-38, -38], OffsetMax=[-8, -8]),
                        {
                            "key": f"{p}_btn_clr_btn",
                            "type": T_BUTTON,
                            "fields": {
                                "BaseColor": [0.36, 0.16, 0.20, 0.90],
                                "ColorDrivers": [make_color_driver(f"{p}_btn_clr_img", bg_color=[0.36, 0.16, 0.20, 0.90])],
                            },
                        },
                        {
                            "key": f"{p}_btn_clr_img",
                            "type": T_IMAGE,
                            "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "InteractionTarget": True},
                        },
                        {
                            "key": f"{p}_btn_clr_set",
                            "type": T_BTN_REF_SET_TEX,
                            "fields": {"TargetReference": f"$member:{p}_raw.Texture"},
                        },
                    ],
                    "children": [
                        text_slot(f"{p}_btn_clr_lbl", "Label", content="×", size=16.0, color=STYLE["Neutrals.Light"], h_align="Center", rect_fields={"OffsetMin": [2, 1], "OffsetMax": [-2, -1]}),
                    ],
                },
            ],
        }

    return {
        "slot": {"key": "pnl_tpl_chr_standing", "name": "TplChrStanding"},
        "components": [
            {"key": "rp_std_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Row", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            rect_comp("rp_std_tpl_rect"),
            layout_elem("rp_std_tpl_le", FlexibleHeight=1.0),
            {"key": "rp_std_tpl_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 8, "ForceExpandWidth": True, "ForceExpandHeight": True}},
        ],
        "children": [
            {"slot": {"key": "rp_std_dv", "name": "RowDV"}, "components": shared_comps},
            var_cond_wrap,
            set_ic_bar,
            {
                "slot": {"key": "rp_std_row_fb", "name": "RowFrontBack"},
                "components": [
                    rect_comp("rp_std_rfb_rect"),
                    layout_elem("rp_std_rfb_le", FlexibleHeight=1.0),
                    {"key": "rp_std_rfb_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 8, "ForceExpandWidth": True, "ForceExpandHeight": True}},
                ],
                "children": [
                    _standing_cell("rp_std_f", "DropFront", "正面", "StandingImage"),
                    _standing_cell("rp_std_b", "DropBack", "背面", "StandingImageBack"),
                ],
            },
            {
                "slot": {"key": "rp_std_row_lr", "name": "RowLeftRight"},
                "components": [
                    rect_comp("rp_std_rlr_rect"),
                    layout_elem("rp_std_rlr_le", FlexibleHeight=1.0),
                    {"key": "rp_std_rlr_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 8, "ForceExpandWidth": True, "ForceExpandHeight": True}},
                ],
                "children": [
                    _standing_cell("rp_std_l", "DropLeft", "左", "StandingImageLeft"),
                    _standing_cell("rp_std_r", "DropRight", "右", "StandingImageRight"),
                ],
            },
            fig_bar_slot,
        ],
    }


# ---------------------------------------------------------------------------
# Right Pane (read-only DV detail + per-character HeaderHost/MemoHost/StandingHost)
# ---------------------------------------------------------------------------

def build_right_pane(
    empty_text: str = "左のリストからキャラクターを選択するか\n[+ グループ] ボタンで作成してください",
    layout_fields: dict | None = None,
) -> dict:
    sel_px_ref = "$member:pnl_sel_px_vf.Value"

    # Read-only bindings for Tab 4 (DV detail) & tab switching (zero bidirectional DFs here)
    bind_comps: list[dict] = [
        {"key": "rp_ro_plnum_vf", "type": t_vf("int"), "initialFields": {"Value": -1}},
        {"key": "rp_uid_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
        {"key": "rp_uname_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
        {"key": "rp_safename_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
        {"key": "rp_path_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
        {"key": "rp_dv_hn_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": "rp_dv_mask_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
        {"key": "rp_dv_sname_disp_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
        {"key": "rp_dv_path_disp_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
    ]
    _byid_bind(bind_comps, "rp_ro_plnum", "int", sel_px_ref, "PLNumber", "$member:rp_ro_plnum_vf.Value", read_only=True, default_val=-1)
    _byid_bind(bind_comps, "rp_ro_uid", "string", sel_px_ref, "UserId", "$member:rp_uid_vf.Value", read_only=True, default_val="")
    _byid_bind(bind_comps, "rp_ro_uname", "string", sel_px_ref, "UserName", "$member:rp_uname_vf.Value", read_only=True, default_val="")
    _byid_bind(bind_comps, "rp_ro_sname", "string", sel_px_ref, "SafeName", "$member:rp_safename_vf.Value", read_only=True, default_val="")
    _byid_bind(bind_comps, "rp_ro_path", "string", sel_px_ref, "Path", "$member:rp_path_vf.Value", read_only=True, default_val="")
    _byid_bind(bind_comps, "rp_ro_hn", "bool", sel_px_ref, "HideName", "$member:rp_dv_hn_vf.Value", read_only=True, default_val=False)

    bind_comps.extend(
        [
            # Mask SafeName and name-based Path in DV tab when HideName=true for non-GM clients
            {
                "key": "rp_dv_mask_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "All",
                    "Target": "$member:rp_dv_mask_vf.Value",
                    "Conditions": [{"Field": "$member:rp_dv_hn_vf.Value"}, {"Field": "$member:vf_local_isgm.Value", "Invert": True}],
                },
            },
            {"key": "rp_dv_sname_drv", "type": t_bool_drv("string"), "fields": {"TrueValue": "???", "FalseValue": "", "TargetField": "$member:rp_dv_sname_disp_vf.Value"}},
            {"key": "rp_dv_sname_fv", "type": t_val_copy("string"), "fields": {"Source": "$member:rp_safename_vf.Value", "Target": "$member:rp_dv_sname_drv.FalseValue", "WriteBack": False}},
            {"key": "rp_dv_sname_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_dv_mask_vf.Value", "Target": "$member:rp_dv_sname_drv.State", "WriteBack": False}},
            {"key": "rp_dv_path_drv", "type": t_bool_drv("string"), "fields": {"TrueValue": "???", "FalseValue": "", "TargetField": "$member:rp_dv_path_disp_vf.Value"}},
            {"key": "rp_dv_path_fv", "type": t_val_copy("string"), "fields": {"Source": "$member:rp_path_vf.Value", "Target": "$member:rp_dv_path_drv.FalseValue", "WriteBack": False}},
            {"key": "rp_dv_path_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:rp_dv_mask_vf.Value", "Target": "$member:rp_dv_path_drv.State", "WriteBack": False}},
            {"key": "rp_dv_id_fmt", "type": T_FMT, "fields": {"Format": "ID: {0}   SafeName: {1}", "Sources": ["$member:vf_sel_chr_id.Value", "$member:rp_dv_sname_disp_vf.Value"], "Text": "$member:rp_dv_id_txt.Content"}, "identityFields": ["Format"]},
            {"key": "rp_dv_path_fmt", "type": T_FMT, "fields": {"Format": "名前パス:\n{0}.*", "Sources": ["$member:rp_dv_path_disp_vf.Value"], "Text": "$member:rp_dv_path_txt.Content"}, "identityFields": ["Format"]},
            {"key": "rp_dv_byid_fmt", "type": T_FMT, "fields": {"Format": "不変IDパス:\n{0}.*", "Sources": [sel_px_ref], "Text": "$member:rp_dv_byid_txt.Content"}, "identityFields": ["Format"]},
            {"key": "rp_dv_user_fmt", "type": T_FMT, "fields": {"Format": "PlayerConfig連携: PLNumber={0} / UserName={1} / UserId={2}", "Sources": ["$member:rp_ro_plnum_vf.Value", "$member:rp_uname_vf.Value", "$member:rp_uid_vf.Value"], "Text": "$member:rp_dv_user_txt.Content"}, "identityFields": ["Format"]},
            # Match HeaderHost height to compact (92px) vs edit (158px) TplChrHeader
            {"key": "rp_hh_minh_drv", "type": t_bool_drv("float"), "fields": {"TrueValue": 158.0, "FalseValue": 92.0, "TargetField": "$member:rp_hdr_host_le.MinHeight"}},
            {"key": "rp_hh_minh_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_edit_active.Value", "Target": "$member:rp_hh_minh_drv.State", "WriteBack": False}},
            {"key": "rp_hh_prefh_drv", "type": t_bool_drv("float"), "fields": {"TrueValue": 158.0, "FalseValue": 92.0, "TargetField": "$member:rp_hdr_host_le.PreferredHeight"}},
            {"key": "rp_hh_prefh_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_edit_active.Value", "Target": "$member:rp_hh_prefh_drv.State", "WriteBack": False}},
        ]
    )

    header_host = {
        "slot": {"key": "pnl_hdr_host", "name": "HeaderHost"},
        "components": [
            rect_comp("rp_hdr_host_rect"),
            layout_elem("rp_hdr_host_le", MinHeight=92, PreferredHeight=92),
            {"key": "rp_hdr_host_vlay", "type": T_VLAYOUT, "fields": {"ForceExpandWidth": True, "ForceExpandHeight": True}},
        ],
    }

    # Tabs (0:ステータス, 1:メモ, 2:チャットパレット, 3:外見 [equal width], 4:DV compact)
    tab_btns = []
    tab_specs = [
        (0, "ステータス", "rp_tab_stats", 15.0, {"MinWidth": 72, "FlexibleWidth": 1.0}),
        (1, "メモ", "rp_tab_memo", 15.0, {"MinWidth": 72, "FlexibleWidth": 1.0}),
        (2, "チャットパレット", "rp_tab_cmds", 15.0, {"MinWidth": 72, "FlexibleWidth": 1.0}),
        (3, "外見", "rp_tab_standing", 15.0, {"MinWidth": 72, "FlexibleWidth": 1.0}),
        (4, "DV", "rp_tab_dv", 14.0, {"MinWidth": 46, "PreferredWidth": 46, "FlexibleWidth": 0.0}),
    ]
    for tidx, tlbl, tpage_k, tsize, tlay in tab_specs:
        bk = f"rp_tbtn_{tidx}"
        eq_vf = f"{bk}_eq_vf"
        bind_comps.extend(
            [
                {"key": eq_vf, "type": t_vf("bool"), "initialFields": {"Value": tidx == 0}},
                {"key": f"{bk}_eq", "type": t_eq_drv("int"), "fields": {"TargetValue": "$member:vf_active_tab.Value", "Reference": tidx, "Target": f"$member:{eq_vf}.Value"}},
                {"key": f"{bk}_page_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{eq_vf}.Value", "Target": f"$slot-member:{tpage_k}.IsActive", "WriteBack": False}},
                {"key": f"{bk}_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Cyan"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": f"$member:{bk}_btn.BaseColor"}},
                {"key": f"{bk}_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{eq_vf}.Value", "Target": f"$member:{bk}_tint.State", "WriteBack": False}},
            ]
        )
        tab_btns.append(
            button_slot(
                bk,
                f"TabBtn_{tidx}",
                tlbl,
                "pnl_sprite_sm",
                STYLE["Sub.Cyan"] if tidx == 0 else STYLE["Neutrals.Mid"],
                text_size=tsize,
                layout=tlay,
                extra_comps=[{"key": f"{bk}_set", "type": t_btn_set("int"), "fields": {"TargetValue": "$member:vf_active_tab.Value", "SetValue": tidx}}],
            )
        )

    tab_bar = {
        "slot": {"key": "rp_tab_bar", "name": "TabBar"},
        "components": [rect_comp("rp_tbar_rect"), layout_elem("rp_tbar_le", MinHeight=34, PreferredHeight=34), {"key": "rp_tbar_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 6, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
        "children": tab_btns,
    }

    # Tab 0: Stats
    tab_stats = {
        "slot": {"key": "rp_tab_stats", "name": "TabStats"},
        "components": [rect_comp("rp_ts_rect"), layout_elem("rp_ts_le", FlexibleHeight=1.0), {"key": "rp_ts_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 6, "ForceExpandWidth": True, "ForceExpandHeight": False}}],
        "children": [
            {
                "slot": {"key": "rp_ts_bar", "name": "StatActionBar"},
                "components": [
                    rect_comp("rp_tsb_rect"),
                    layout_elem("rp_tsb_le", MinHeight=32, PreferredHeight=32),
                    {"key": "rp_tsb_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 6, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                    {"key": "rp_tsb_edit_vis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "Panel/IsEditActive", "Target": "$slot-member:rp_ts_bar.IsActive", "DefaultValue": False}, "identityFields": ["VariableName"]},
                ],
                "children": [
                    _sel_action_btn("rp_btn_add_sg", "BtnAddStatGroup", "+ ステータスグループ追加", "TRPGChr/Cmd.AddStatGroup", STYLE["Sub.Purple"], w=210, text_col=STYLE["Hero.Purple"]),
                ],
            },
            scroll_box("rp_stat_scroll", "StatScroll", "pnl_stat_container", spacing=8.0, padding=6.0, layout={"FlexibleHeight": 1.0}, sprite_key="pnl_sprite_sm"),
        ],
    }

    # Tab 1: Memo (per-character isolated MemoHost)
    tab_memo = {
        "slot": {"key": "rp_tab_memo", "name": "TabMemo"},
        "components": [rect_comp("rp_tm_rect"), layout_elem("rp_tm_le", FlexibleHeight=1.0), {"key": "rp_tm_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 6, "ForceExpandWidth": True, "ForceExpandHeight": False}}],
        "children": [
            {
                "slot": {"key": "pnl_memo_host", "name": "MemoHost"},
                "components": [
                    rect_comp("rp_memo_host_rect"),
                    layout_elem("rp_memo_host_le", FlexibleHeight=1.0),
                    {"key": "rp_memo_host_vlay", "type": T_VLAYOUT, "fields": {"ForceExpandWidth": True, "ForceExpandHeight": True}},
                ],
            },
        ],
    }

    # Tab 2: Chat Palette (scrollable command rows + bottom AddCmdRow)
    tab_cmds = {
        "slot": {"key": "rp_tab_cmds", "name": "TabCommands"},
        "components": [rect_comp("rp_tc_rect"), layout_elem("rp_tc_le", FlexibleHeight=1.0), {"key": "rp_tc_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 6, "ForceExpandWidth": True, "ForceExpandHeight": False}}],
        "children": [
            scroll_box("rp_cmd_scroll", "CmdScroll", "pnl_cmd_container", spacing=5.0, padding=6.0, layout={"FlexibleHeight": 1.0}, sprite_key="pnl_sprite_sm"),
            {
                "slot": {"key": "rp_cmd_add_row", "name": "AddCmdRow"},
                "components": [
                    rect_comp("rp_car_rect"),
                    layout_elem("rp_car_le", MinHeight=36, PreferredHeight=36),
                    {"key": "rp_car_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                    {"key": "rp_car_evis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "Panel/IsEditActive", "Target": "$slot-member:rp_cmd_add_row.IsActive", "DefaultValue": False}, "identityFields": ["VariableName"]},
                ],
                "children": [
                    text_input_slot("rp_new_cmd_in", "NewCmdInput", "pnl_sprite_sm", placeholder="例: 1d100<=75", text_size=15.0, text_color=STYLE["Hero.Cyan"], bg_color=STYLE["Neutrals.Mid"], layout={"MinWidth": 130, "FlexibleWidth": 1.0}),
                    text_slot("rp_new_brk_l", "NewBrkL", content="【", size=15.0, color=STYLE["Neutrals.Sub"], h_align="Center", layout={"MinWidth": 16, "PreferredWidth": 16}),
                    text_input_slot("rp_new_lbl_in", "NewLabelInput", "pnl_sprite_sm", placeholder="例: 目星", text_size=15.0, text_color=STYLE["Hero.Yellow"], bg_color=STYLE["Neutrals.Mid"], layout={"MinWidth": 100, "FlexibleWidth": 0.75}),
                    text_slot("rp_new_brk_r", "NewBrkR", content="】", size=15.0, color=STYLE["Neutrals.Sub"], h_align="Center", layout={"MinWidth": 16, "PreferredWidth": 16}),
                    button_slot(
                        "rp_btn_add_cmd",
                        "BtnAddCmd",
                        "+ 追加",
                        "pnl_sprite_sm",
                        STYLE["Sub.Cyan"],
                        text_color=STYLE["Hero.Cyan"],
                        text_size=15.0,
                        layout={"MinWidth": 74, "PreferredWidth": 74},
                        extra_comps=[{"key": "rp_btn_add_cmd_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.AddCommand", "ExcludeDisabled": False}}],
                    ),
                ],
            },
        ],
    }

    # Tab 3: Appearance ('外見' — Left vertical scrollable set list + Right per-set StandingHost)
    tab_standing = {
        "slot": {"key": "rp_tab_standing", "name": "TabStanding"},
        "components": [
            rect_comp("rp_tstd_rect"),
            layout_elem("rp_tstd_le", FlexibleHeight=1.0),
            {"key": "rp_tstd_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 8, "ForceExpandWidth": False, "ForceExpandHeight": True}},
        ],
        "children": [
            {
                "slot": {"key": "rp_var_side", "name": "VariantSideCol"},
                "components": [
                    rect_comp("rp_vside_rect"),
                    layout_elem("rp_vside_le", MinWidth=162, PreferredWidth=162, FlexibleWidth=0.0),
                    {"key": "rp_vside_vlay", "type": T_VLAYOUT, "fields": {"PaddingLeft": 5, "PaddingRight": 5, "PaddingTop": 5, "PaddingBottom": 5, "Spacing": 5, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                ],
                "children": [
                    button_slot(
                        "rp_btn_var_def",
                        "BtnDefaultSet",
                        "デフォルト",
                        "pnl_sprite_sm",
                        STYLE["Sub.Cyan"],
                        text_color=STYLE["Neutrals.Light"],
                        text_size=13.0,
                        layout={"MinHeight": 32, "PreferredHeight": 32},
                        extra_comps=[
                            {"key": "rp_btn_vdef_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.SelectDefaultSet", "ExcludeDisabled": False}},
                            {"key": "rp_btn_vdef_col", "type": t_dvv_drv("colorX"), "fields": {"VariableName": "Panel/VarDefColor", "Target": "$member:rp_btn_var_def_btn.BaseColor", "DefaultValue": STYLE["Sub.Cyan"]}, "identityFields": ["VariableName"]},
                        ],
                    ),
                    text_slot(
                        "rp_var_side_hdr",
                        "VariantListHeader",
                        content="差分 (上が高優先)",
                        size=10.5,
                        color=STYLE["Neutrals.Sub"],
                        h_align="Center",
                        layout={"MinHeight": 16, "PreferredHeight": 16},
                    ),
                    scroll_box(
                        "rp_var_scroll",
                        "VariantListScroll",
                        "pnl_var_chip_box",
                        spacing=4.0,
                        padding=3.0,
                        layout={"FlexibleHeight": 1.0},
                        bg_color=[0.06, 0.07, 0.10, 0.95],
                        sprite_key="pnl_sprite_sm",
                    ),
                    button_slot(
                        "rp_btn_add_var",
                        "BtnAddVariant",
                        "+ 差分を追加",
                        "pnl_sprite_sm",
                        STYLE["Sub.Purple"],
                        text_color=STYLE["Hero.Purple"],
                        text_size=12.5,
                        layout={"MinHeight": 30, "PreferredHeight": 30},
                        extra_comps=[
                            {"key": "rp_btn_addv_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.AddVariant", "ExcludeDisabled": False}},
                            {"key": "rp_btn_addv_vis", "type": t_dvv_drv("bool"), "fields": {"VariableName": "Panel/IsEditActive", "Target": "$slot-member:rp_btn_add_var.IsActive", "DefaultValue": False}, "identityFields": ["VariableName"]},
                        ],
                    ),
                ],
            },
            {
                "slot": {"key": "pnl_standing_host", "name": "StandingHost"},
                "components": [
                    rect_comp("rp_std_host_rect"),
                    layout_elem("rp_std_host_le", MinWidth=320, FlexibleWidth=1.0),
                    {"key": "rp_std_host_vlay", "type": T_VLAYOUT, "fields": {"ForceExpandWidth": True, "ForceExpandHeight": True}},
                ],
            },
        ],
    }

    # Tab 4: DV Details
    tab_dv = {
        "slot": {"key": "rp_tab_dv", "name": "TabDV"},
        "components": [rect_comp("rp_td_rect"), layout_elem("rp_td_le", FlexibleHeight=1.0), {"key": "rp_td_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 8, "PaddingLeft": 8, "PaddingRight": 8, "Spacing": 10, "ForceExpandWidth": True, "ForceExpandHeight": False}}],
        "children": [
            text_slot("rp_dv_id", "DvId", content="ID: ", size=16.0, color=STYLE["Hero.Cyan"], layout={"MinHeight": 28, "PreferredHeight": 28}, clip=True),
            text_slot("rp_dv_path", "DvPath", content="名前パス:", size=15.0, color=STYLE["Hero.Green"], layout={"MinHeight": 54, "PreferredHeight": 54}, clip=True),
            text_slot("rp_dv_byid", "DvById", content="不変IDパス:", size=15.0, color=STYLE["Hero.Yellow"], layout={"MinHeight": 54, "PreferredHeight": 54}, clip=True),
            text_slot("rp_dv_user", "DvUser", content="PlayerConfig連携:", size=14.0, color=STYLE["Neutrals.Light"], layout={"MinHeight": 32, "PreferredHeight": 32}, clip=True),
        ],
    }

    return {
        "slot": {"key": "pnl_right_pane", "name": "RightPane"},
        "components": [
            rect_comp("rp_rect"),
            layout_elem("rp_le", **(layout_fields or {"MinWidth": 400, "FlexibleWidth": 1.0})),
            {"key": "rp_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.09, 0.10, 0.14, 1.0], "InteractionTarget": False}},
            {"key": "rp_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 8, "PaddingBottom": 8, "PaddingLeft": 8, "PaddingRight": 8, "Spacing": 8, "ForceExpandWidth": True, "ForceExpandHeight": True}},
        ],
        "children": [
            {"slot": {"key": "rp_bindings", "name": "Bindings"}, "components": bind_comps},
            text_slot(
                "rp_empty",
                "EmptyPlaceholder",
                content=empty_text,
                size=20.0,
                color=STYLE["Neutrals.Sub"],
                h_align="Center",
                v_align="Middle",
                layout={"FlexibleHeight": 1.0},
            ),
            text_slot(
                "rp_hidden",
                "HiddenPlaceholder",
                content="このキャラクターは非公開設定です\n(GM または許可された PL のみ閲覧できます)",
                size=20.0,
                color=STYLE["Hero.Purple"],
                h_align="Center",
                v_align="Middle",
                layout={"FlexibleHeight": 1.0},
            ),
            {
                "slot": {"key": "rp_detail", "name": "DetailRoot"},
                "components": [
                    rect_comp("rp_det_rect"),
                    layout_elem("rp_det_le", FlexibleHeight=1.0),
                    {"key": "rp_det_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 8, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                ],
                "children": [header_host, tab_bar, tab_stats, tab_memo, tab_cmds, tab_standing, tab_dv],
            },
        ],
    }



def build_state_slot(
    include_addgrp: bool = True,
    include_rev: bool = True,
    extra_core_comps: list[dict] | None = None,
) -> dict:
    state_slot = {
        "slot": {"key": "pnl_state", "name": "State"},
        "children": [
            {
                "slot": {"key": "pnl_st_core", "name": "CoreState"},
                "components": [
                    {"key": "vf_world_rev", "type": t_vf("int"), "initialFields": {"Value": 0}},
                    {"key": "drv_world_rev", "type": t_dvv_drv("int"), "fields": {"VariableName": "World/TRPG.Chr.Revision", "Target": "$member:vf_world_rev.Value", "DefaultValue": 0}, "identityFields": ["VariableName"]},
                    {"key": "vf_world_list_rev", "type": t_vf("int"), "initialFields": {"Value": 0}},
                    {"key": "drv_world_list_rev", "type": t_dvv_drv("int"), "fields": {"VariableName": "World/TRPG.Chr.ListRevision", "Target": "$member:vf_world_list_rev.Value", "DefaultValue": 0}, "identityFields": ["VariableName"]},
                    {"key": "vf_left_view_rev", "type": t_vf("int"), "initialFields": {"Value": 1}},
                    {"key": "vf_refresh_req", "type": t_vf("int"), "initialFields": {"Value": 0}},
                    {"key": "vf_sel_chr_id", "type": t_vf("string"), "initialFields": {"Value": ""}},
                    {"key": "df_sel_chr_id", "type": t_df("string"), "fields": {"VariableName": "Panel/SelectedChrId", "TargetField": "$member:vf_sel_chr_id.Value", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "rf_sel_chr_slot", "type": t_rf(SLOT_T)},
                    {"key": "rf_null_slot", "type": t_rf(SLOT_T)},
                    {"key": "vf_active_tab", "type": t_vf("int"), "initialFields": {"Value": 0}},
                    # Same-callstack button action registers (no UserOverride so Button*Set -> ButtonDynamicImpulseTrigger reads fresh value synchronously without 1-frame lag)
                    {"key": "rf_act_slot", "type": t_rf(SLOT_T)},
                    {"key": "vf_act_int", "type": t_vf("int"), "initialFields": {"Value": 0}},
                    {"key": "vf_act_float", "type": t_vf("float"), "initialFields": {"Value": 0.0}},
                    {"key": "rf_del_target", "type": t_rf(SLOT_T)},
                    {
                        "key": "uov_del_target",
                        "type": t_ruo(SLOT_T),
                        "fields": {"CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:rf_del_target.Reference"},
                    },
                    {"key": "vf_del_time", "type": t_vf("double"), "initialFields": {"Value": 0.0}},
                    {
                        "key": "uov_del_time",
                        "type": t_vuo("double"),
                        "fields": {"Default": 0.0, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:vf_del_time.Value"},
                    },
                    # Shared Lock & EditMode state:
                    # - vf_is_locked: stops all value mutations & edits (read-only browsing remains allowed)
                    # - Panel/IsUnlocked: !IsLocked (gates normal value ops & EditMode button visibility)
                    # - vf_edit_mode: raw edit toggle (auto-cleared on lock by PanelCore)
                    # - Panel/IsEditActive: IsUnlocked && IsEditMode (gates all structural/definition edit UI)
                    {"key": "vf_is_locked", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "vf_is_unlocked", "type": t_vf("bool"), "initialFields": {"Value": True}},
                    {"key": "df_is_unlocked", "type": t_df("bool"), "fields": {"VariableName": "Panel/IsUnlocked", "TargetField": "$member:vf_is_unlocked.Value", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "drv_is_unlocked", "type": t_bool_drv("bool"), "fields": {"TrueValue": False, "FalseValue": True, "TargetField": "$member:vf_is_unlocked.Value"}},
                    {"key": "cp_is_unlocked", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_is_locked.Value", "Target": "$member:drv_is_unlocked.State", "WriteBack": False}},
                    {"key": "vf_edit_mode", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "vf_edit_active", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "df_edit_active", "type": t_df("bool"), "fields": {"VariableName": "Panel/IsEditActive", "TargetField": "$member:vf_edit_active.Value", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {
                        "key": "cond_edit_active",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "All",
                            "Target": "$member:vf_edit_active.Value",
                            "Conditions": [
                                {"Field": "$member:vf_is_unlocked.Value"},
                                {"Field": "$member:vf_edit_mode.Value"},
                            ],
                        },
                    },
                    # External standalone TRPGPlayerConfig bindings (dynamic PL count & multi-user role sync)
                    {"key": "vf_pl_count", "type": t_vf("int"), "initialFields": {"Value": 0}},
                    {"key": "drv_pl_count", "type": t_dvv_drv("int"), "fields": {"VariableName": "World/TRPG.PL.Count", "Target": "$member:vf_pl_count.Value", "DefaultValue": 0}, "identityFields": ["VariableName"]},
                    {"key": "vf_pl_rev", "type": t_vf("int"), "initialFields": {"Value": 0}},
                    {"key": "drv_pl_rev", "type": t_dvv_drv("int"), "fields": {"VariableName": "World/TRPG.LocalRolesRev", "Target": "$member:vf_pl_rev.Value", "DefaultValue": 0}, "identityFields": ["VariableName"]},
                    {"key": "vf_local_isgm", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "drv_local_isgm", "type": t_dvv_drv("bool"), "fields": {"VariableName": "World/TRPG.IsGM", "Target": "$member:vf_local_isgm.Value", "DefaultValue": False}, "identityFields": ["VariableName"]},
                    # Auto-Sanitize watcher: tracks last-clicked NameInput entity ID per user & watches its Name DV
                    {"key": "vf_edit_name_id", "type": t_vf("string"), "initialFields": {"Value": ""}},
                    {
                        "key": "uov_edit_name_id",
                        "type": t_vuo("string"),
                        "fields": {"Default": "", "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:vf_edit_name_id.Value"},
                    },
                    {"key": "vf_edit_name_has", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "eq_edit_name_has", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:vf_edit_name_id.Value", "Reference": "", "Invert": True, "Target": "$member:vf_edit_name_has.Value"}},
                    {"key": "vf_edit_name_val", "type": t_vf("string"), "initialFields": {"Value": ""}},
                    {"key": "drv_edit_name_val", "type": t_dvv_drv("string"), "fields": {"Target": "$member:vf_edit_name_val.Value", "DefaultValue": ""}},
                    {"key": "fmt_edit_name_vn", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:vf_edit_name_id.Value"], "Text": "$member:drv_edit_name_val.VariableName"}},
                    {"key": "gate_edit_name_vn", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Name", "TargetField": "$member:fmt_edit_name_vn.Format"}},
                    {"key": "gate_edit_name_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_edit_name_has.Value", "Target": "$member:gate_edit_name_vn.State", "WriteBack": False}},
                    {"key": "pnl_sel_px_vf", "type": t_vf("string")},
                    {"key": "pnl_sel_px_fmt", "type": T_FMT, "fields": {"Format": "World/TRPG.Chr.ById.{0}", "Sources": ["$member:vf_sel_chr_id.Value"], "Text": "$member:pnl_sel_px_vf.Value"}, "identityFields": ["Format"]},
                    # Right-pane per-client Visibility guard (fail-closed defaults: Public || LocalIsGM || (Restricted && SelLocalAllowed))
                    {"key": "vf_sel_vis", "type": t_vf("int"), "initialFields": {"Value": -1}},
                    {"key": "drv_sel_vis", "type": t_dvv_drv("int"), "fields": {"Target": "$member:vf_sel_vis.Value", "DefaultValue": -1}},
                    {"key": "fmt_sel_vis_vn", "type": T_FMT, "fields": {"Format": "{0}.Visibility", "Sources": ["$member:pnl_sel_px_vf.Value"], "Text": "$member:drv_sel_vis.VariableName"}, "identityFields": ["Format"]},
                    {"key": "vf_sel_is_pub", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "eq_sel_pub", "type": t_eq_drv("int"), "fields": {"TargetValue": "$member:vf_sel_vis.Value", "Reference": 0, "Target": "$member:vf_sel_is_pub.Value"}},
                    {"key": "vf_sel_is_res", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "eq_sel_res", "type": t_eq_drv("int"), "fields": {"TargetValue": "$member:vf_sel_vis.Value", "Reference": 2, "Target": "$member:vf_sel_is_res.Value"}},
                    {"key": "vf_sel_loc_ok", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {
                        "key": "uov_sel_loc_ok",
                        "type": t_vuo("bool"),
                        "fields": {"Default": False, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:vf_sel_loc_ok.Value"},
                    },
                    {"key": "vf_sel_res_ok", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {
                        "key": "cond_sel_res_ok",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "All",
                            "Target": "$member:vf_sel_res_ok.Value",
                            "Conditions": [{"Field": "$member:vf_sel_is_res.Value"}, {"Field": "$member:vf_sel_loc_ok.Value"}],
                        },
                    },
                    {"key": "vf_sel_can_view", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {
                        "key": "cond_sel_can_view",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "Any",
                            "Target": "$member:vf_sel_can_view.Value",
                            "Conditions": [
                                {"Field": "$member:vf_sel_is_pub.Value"},
                                {"Field": "$member:vf_local_isgm.Value"},
                                {"Field": "$member:vf_sel_res_ok.Value"},
                            ],
                        },
                    },
                    {"key": "vf_sel_nonempty", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    # Toggle EmptyPlaceholder / DetailRoot / HiddenPlaceholder
                    {"key": "eq_sel_empty", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:vf_sel_chr_id.Value", "Reference": "", "Target": "$slot-member:rp_empty.IsActive", "Invert": False}},
                    {"key": "eq_sel_nonempty", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:vf_sel_chr_id.Value", "Reference": "", "Target": "$member:vf_sel_nonempty.Value", "Invert": True}},
                    {
                        "key": "cond_rp_detail_vis",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "All",
                            "Target": "$slot-member:rp_detail.IsActive",
                            "Conditions": [{"Field": "$member:vf_sel_nonempty.Value"}, {"Field": "$member:vf_sel_can_view.Value"}],
                        },
                    },
                    {
                        "key": "cond_rp_hidden_vis",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "All",
                            "Target": "$slot-member:rp_hidden.IsActive",
                            "Conditions": [{"Field": "$member:vf_sel_nonempty.Value"}, {"Field": "$member:vf_sel_can_view.Value", "Invert": True}],
                        },
                    },
                    # TopBar button visibility & icon visual states (Grabbable / EditMode / Lock / +Group / Refresh)
                    *([{"key": "top_addgrp_vis_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_edit_active.Value", "Target": "$slot-member:top_btn_addgrp.IsActive", "WriteBack": False}}] if include_addgrp else []),
                    {"key": "top_ref_vis_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_edit_active.Value", "Target": "$slot-member:top_btn_ref.IsActive", "WriteBack": False}},
                    {"key": "top_edit_vis_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_is_unlocked.Value", "Target": "$slot-member:top_btn_edit.IsActive", "WriteBack": False}},
                    # Grabbable icon toggle (always available, directly tracks pnl_grabbable.Enabled)
                    {"key": "grab_btn_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Cyan"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": "$member:top_btn_grab_btn.BaseColor"}},
                    {"key": "grab_btn_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pnl_grabbable.Enabled", "Target": "$member:grab_btn_tint.State", "WriteBack": False}},
                    {"key": "grab_ico_on_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pnl_grabbable.Enabled", "Target": "$member:top_btn_grab_ico_on_raw.Enabled", "WriteBack": False}},
                    {"key": "grab_ico_off_drv", "type": t_bool_drv("bool"), "fields": {"TrueValue": False, "FalseValue": True, "TargetField": "$member:top_btn_grab_ico_off_raw.Enabled"}},
                    {"key": "grab_ico_off_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pnl_grabbable.Enabled", "Target": "$member:grab_ico_off_drv.State", "WriteBack": False}},
                    # EditMode pencil icon toggle
                    {"key": "edit_btn_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Yellow"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": "$member:top_btn_edit_btn.BaseColor"}},
                    {"key": "edit_btn_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_edit_active.Value", "Target": "$member:edit_btn_tint.State", "WriteBack": False}},
                    {"key": "edit_ico_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Hero.Yellow"], "FalseValue": STYLE["Neutrals.Light"], "TargetField": "$member:top_btn_edit_ico_raw.Tint"}},
                    {"key": "edit_ico_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_edit_active.Value", "Target": "$member:edit_ico_tint.State", "WriteBack": False}},
                    # Lock open/closed padlock icon toggle
                    {"key": "lock_btn_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Red"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": "$member:top_btn_lock_btn.BaseColor"}},
                    {"key": "lock_btn_tint_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_is_locked.Value", "Target": "$member:lock_btn_tint.State", "WriteBack": False}},
                    {"key": "lock_ico_on_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_is_locked.Value", "Target": "$member:top_btn_lock_ico_on_raw.Enabled", "WriteBack": False}},
                    {"key": "lock_ico_off_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_is_unlocked.Value", "Target": "$member:top_btn_lock_ico_off_raw.Enabled", "WriteBack": False}},
                    *([{"key": "rev_status_fmt", "type": T_FMT, "fields": {"Format": "Rev.{0}", "Sources": ["$member:vf_world_rev.Value"], "Text": "$member:top_rev_txt.Content"}, "identityFields": ["Format"]}] if include_rev else []),
                    *(extra_core_comps or []),
                    # Keep Templates inactive declaratively
                    {"key": "pnl_vf_false", "type": t_vf("bool"), "fields": {"Value": False}},
                    {"key": "pnl_cp_tpl_inactive", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pnl_vf_false.Value", "Target": "$slot-member:pnl_templates.IsActive", "WriteBack": False}},
                ],
            },
            {
                "slot": {"key": "pnl_st_null_str", "name": "NullString"},
                "components": [{"key": "vf_null_str", "type": t_vf("string")}],
            },
            {
                "slot": {"key": "pnl_st_fig_cap", "name": "FigureCaptureState"},
                "components": [
                    {"key": "dv_fig_cap_lbl", "type": t_dvv("string"), "fields": {"VariableName": "Panel/FigCapLabel", "Value": "3D撮影 (5秒)", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_fig_cap_col", "type": t_dvv("colorX"), "fields": {"VariableName": "Panel/FigCapColor", "Value": STYLE["Neutrals.Mid"], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_fig_pos_col", "type": t_dvv("colorX"), "fields": {"VariableName": "Panel/FigPosColor", "Value": STYLE["Neutrals.Mid"], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_fig_imp_col", "type": t_dvv("colorX"), "fields": {"VariableName": "Panel/FigImpColor", "Value": STYLE["Neutrals.Mid"], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {
                        "key": "pnl_fig_canvas_vis_md",
                        "type": T_VAL_MULTI_BOOL,
                        "fields": {
                            "Value": True,
                            "Drives": ["$slot-member:pnl_canvas.IsActive"],
                        },
                    },
                ],
                "children": [
                    {
                        "slot": {"key": "pnl_st_fig_cap_st", "name": "CapState"},
                        "components": [
                            {"key": "vf_fig_cap_st", "type": t_vf("int"), "initialFields": {"Value": 0}},
                            {
                                "key": "uov_fig_cap_st",
                                "type": t_vuo("int"),
                                "fields": {"Default": 0, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:vf_fig_cap_st.Value"},
                            },
                        ],
                    },
                    {
                        "slot": {"key": "pnl_st_fig_cap_seq", "name": "CapSeq"},
                        "components": [
                            {"key": "vf_fig_cap_seq", "type": t_vf("int"), "initialFields": {"Value": 0}},
                            {
                                "key": "uov_fig_cap_seq",
                                "type": t_vuo("int"),
                                "fields": {"Default": 0, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:vf_fig_cap_seq.Value"},
                            },
                        ],
                    },
                    {
                        "slot": {"key": "pnl_st_fig_off_ed", "name": "OffsetEditorState"},
                        "children": [
                            {"slot": {"key": "pnl_st_fig_off_ed_s", "name": "OpenEditorSlot"}, "components": [{"key": "rf_fig_off_ed", "type": t_rf(SLOT_T)}]},
                            {"slot": {"key": "pnl_st_fig_off_ed_c", "name": "OpenEditorChr"}, "components": [{"key": "rf_fig_off_ed_chr", "type": t_rf(SLOT_T)}]},
                            {"slot": {"key": "pnl_st_fig_off_req_s", "name": "ReqSeq"}, "components": [{"key": "vf_fig_off_req", "type": t_vf("int"), "initialFields": {"Value": 0}}]},
                            {"slot": {"key": "pnl_st_fig_off_act_s", "name": "ReqAction"}, "components": [{"key": "vf_fig_off_act", "type": t_vf("int"), "initialFields": {"Value": 0}}]},
                        ],
                    },
                    {
                        "slot": {"key": "pnl_st_fig_imp_dk", "name": "ImportDockState"},
                        "children": [
                            {"slot": {"key": "pnl_st_fig_imp_dk_s", "name": "OpenImportDock"}, "components": [{"key": "rf_fig_imp_dock", "type": t_rf(SLOT_T)}]},
                            {"slot": {"key": "pnl_st_fig_imp_dk_c", "name": "OpenImportChr"}, "components": [{"key": "rf_fig_imp_chr", "type": t_rf(SLOT_T)}]},
                            {"slot": {"key": "pnl_st_fig_imp_dk_z", "name": "OpenImportSnapZone"}, "components": [{"key": "rf_fig_imp_snap", "type": t_rf(SLOT_T)}]},
                            {"slot": {"key": "pnl_st_fig_imp_req_s", "name": "ImportReqSeq"}, "components": [{"key": "vf_fig_imp_req", "type": t_vf("int"), "initialFields": {"Value": 0}}]},
                            {"slot": {"key": "pnl_st_fig_imp_act_s", "name": "ImportReqAction"}, "components": [{"key": "vf_fig_imp_act", "type": t_vf("int"), "initialFields": {"Value": 0}}]},
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "pnl_st_icrop", "name": "IconCropState"},
                "components": [
                    {"key": "dv_icrop_col", "type": t_dvv("colorX"), "fields": {"VariableName": "Panel/IconCropColor", "Value": STYLE["Sub.Cyan"], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_title", "type": t_dvv("string"), "fields": {"VariableName": "Panel/Crop.Title", "Value": "アイコン切抜", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_info", "type": t_dvv("string"), "fields": {"VariableName": "Panel/Crop.Info", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_apply_lbl", "type": t_dvv("string"), "fields": {"VariableName": "Panel/Crop.ApplyLabel", "Value": "アイコン作成", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_apply_col", "type": t_dvv("colorX"), "fields": {"VariableName": "Panel/Crop.ApplyColor", "Value": STYLE["Sub.Green"], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_x", "type": t_dvv("float"), "fields": {"VariableName": "Panel/Crop.PosX", "OverrideOnLink": False}, "initialFields": {"Value": 0.5}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_y", "type": t_dvv("float"), "fields": {"VariableName": "Panel/Crop.PosY", "OverrideOnLink": False}, "initialFields": {"Value": 0.8}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_sz", "type": t_dvv("float"), "fields": {"VariableName": "Panel/Crop.Size", "OverrideOnLink": False}, "initialFields": {"Value": 0.5}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_fmin", "type": t_dvv("float2"), "fields": {"VariableName": "Panel/Crop.FrameMin", "Value": [0.0, 0.0], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_fmax", "type": t_dvv("float2"), "fields": {"VariableName": "Panel/Crop.FrameMax", "Value": [1.0, 1.0], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_bmin", "type": t_dvv("float2"), "fields": {"VariableName": "Panel/Crop.BoxMin", "Value": [0.25, 0.40], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_bmax", "type": t_dvv("float2"), "fields": {"VariableName": "Panel/Crop.BoxMax", "Value": [0.75, 0.90], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_stmin", "type": t_dvv("float2"), "fields": {"VariableName": "Panel/Crop.ShadeTopMin", "Value": [0.0, 0.90], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_sbmax", "type": t_dvv("float2"), "fields": {"VariableName": "Panel/Crop.ShadeBotMax", "Value": [1.0, 0.40], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_slmin", "type": t_dvv("float2"), "fields": {"VariableName": "Panel/Crop.ShadeLeftMin", "Value": [0.0, 0.40], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_slmax", "type": t_dvv("float2"), "fields": {"VariableName": "Panel/Crop.ShadeLeftMax", "Value": [0.25, 0.90], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_srmin", "type": t_dvv("float2"), "fields": {"VariableName": "Panel/Crop.ShadeRightMin", "Value": [0.75, 0.40], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_srmax", "type": t_dvv("float2"), "fields": {"VariableName": "Panel/Crop.ShadeRightMax", "Value": [1.0, 0.90], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_uv", "type": t_dvv("Rect"), "fields": {"VariableName": "Panel/Crop.UVRect", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_icrop_tex", "type": t_drv(TEX_PROVIDER_T), "fields": {"VariableName": "Panel/Crop.Tex", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                ],
                "children": [
                    {"slot": {"key": "pnl_st_icrop_ed", "name": "OpenCropSlot"}, "components": [{"key": "rf_icrop_ed", "type": t_rf(SLOT_T)}]},
                    {"slot": {"key": "pnl_st_icrop_chr", "name": "OpenCropChr"}, "components": [{"key": "rf_icrop_chr", "type": t_rf(SLOT_T)}]},
                    {"slot": {"key": "pnl_st_icrop_req", "name": "CropReqSeq"}, "components": [{"key": "vf_icrop_req", "type": t_vf("int"), "initialFields": {"Value": 0}}]},
                    {"slot": {"key": "pnl_st_icrop_act", "name": "CropReqAction"}, "components": [{"key": "vf_icrop_act", "type": t_vf("int"), "initialFields": {"Value": 0}}]},
                    {
                        "slot": {"key": "pnl_st_icrop_busy", "name": "CropBusy"},
                        "components": [
                            {"key": "vf_icrop_busy", "type": t_vf("int"), "initialFields": {"Value": 0}},
                            {
                                "key": "uov_icrop_busy",
                                "type": t_vuo("int"),
                                "fields": {"Default": 0, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:vf_icrop_busy.Value"},
                            },
                        ],
                    },
                    {
                        "slot": {"key": "pnl_st_icrop_src", "name": "CropSourceBind"},
                        "components": [
                            {"key": "vf_icrop_id", "type": t_vf("string"), "initialFields": {"Value": ""}},
                            {"key": "vf_icrop_has_id", "type": t_vf("bool"), "initialFields": {"Value": False}},
                            {"key": "eq_icrop_has_id", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:vf_icrop_id.Value", "Reference": "", "Invert": True, "Target": "$member:vf_icrop_has_id.Value"}},
                            {
                                "key": "icrop_tex_md",
                                "type": T_REF_MULTI_TEX,
                                "fields": {"Drives": ["$member:dv_icrop_tex.Reference", "$member:icrop_tex_meta.Texture"]},
                            },
                            {"key": "icrop_tex_drv", "type": t_drv_drv(TEX_PROVIDER_T), "fields": {"Target": "$member:icrop_tex_md.Reference"}},
                            {"key": "icrop_tex_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:vf_icrop_id.Value"], "Text": "$member:icrop_tex_drv.VariableName"}},
                            {"key": "icrop_tex_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.StandingImage", "TargetField": "$member:icrop_tex_fmt.Format"}},
                            {"key": "icrop_tex_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_icrop_has_id.Value", "Target": "$member:icrop_tex_gate.State", "WriteBack": False}},
                            {"key": "icrop_tex_meta", "type": T_ITEX_META},
                            {"key": "vf_icrop_tex_sz", "type": t_vf("int2"), "initialFields": {"Value": [-1, -1]}},
                            {"key": "cp_icrop_tex_sz", "type": t_val_copy("int2"), "fields": {"Source": "$member:icrop_tex_meta.Size", "Target": "$member:vf_icrop_tex_sz.Value", "WriteBack": False}},
                        ],
                        "children": [
                            {
                                "slot": {"key": "pnl_st_icrop_nm", "name": "CropTargetName"},
                                "components": [
                                    {"key": "vf_icrop_cname", "type": t_vf("string"), "initialFields": {"Value": ""}},
                                    {"key": "drv_icrop_cname", "type": t_dvv_drv("string"), "fields": {"Target": "$member:vf_icrop_cname.Value", "DefaultValue": ""}},
                                    {"key": "fmt_icrop_cname", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:vf_icrop_id.Value"], "Text": "$member:drv_icrop_cname.VariableName"}},
                                    {"key": "gate_icrop_cname", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Name", "TargetField": "$member:fmt_icrop_cname.Format"}},
                                    {"key": "gcp_icrop_cname", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_icrop_has_id.Value", "Target": "$member:gate_icrop_cname.State", "WriteBack": False}},
                                ],
                            },
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "pnl_st_var_ui", "name": "VariantUIState"},
                "components": [
                    {"key": "vf_sel_asset_id", "type": t_vf("string"), "initialFields": {"Value": ""}},
                    {"key": "df_sel_asset_id", "type": t_df("string"), "fields": {"VariableName": "Panel/SelAssetId", "TargetField": "$member:vf_sel_asset_id.Value", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "rf_sel_asset_slot", "type": t_rf(SLOT_T)},
                    {"key": "vf_sel_is_var", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "dv_var_def_col", "type": t_dvv("colorX"), "fields": {"VariableName": "Panel/VarDefColor", "Value": STYLE["Sub.Cyan"], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_var_op_lbl", "type": t_dvv("string"), "fields": {"VariableName": "Panel/VarOpLabel", "Value": "=", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_var_val_vis", "type": t_dvv("bool"), "fields": {"VariableName": "Panel/VarValVis", "Value": True, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_var_st_txt", "type": t_dvv("string"), "fields": {"VariableName": "Panel/VarStatText", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_var_st_col", "type": t_dvv("colorX"), "fields": {"VariableName": "Panel/VarStatColor", "Value": STYLE["Neutrals.Sub"], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_turn_lbl", "type": t_dvv("string"), "fields": {"VariableName": "Panel/TurnBtnLabel", "Value": "手番:-", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_turn_bg", "type": t_dvv("colorX"), "fields": {"VariableName": "Panel/TurnBtnBg", "Value": [0.18, 0.20, 0.25, 1.0], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "dv_turn_fg", "type": t_dvv("colorX"), "fields": {"VariableName": "Panel/TurnBtnFg", "Value": [0.64, 0.68, 0.75, 1.0], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                ],
                "children": [
                    {
                        "slot": {"key": "pnl_st_var_op", "name": "SelVarOp"},
                        "components": [
                            {"key": "vf_sel_var_op", "type": t_vf("int"), "initialFields": {"Value": 0}},
                            {"key": "drv_sel_var_op", "type": t_dvv_drv("int"), "fields": {"Target": "$member:vf_sel_var_op.Value", "DefaultValue": 0}},
                            {"key": "fmt_sel_var_op", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:vf_sel_asset_id.Value"], "Text": "$member:drv_sel_var_op.VariableName"}},
                            {"key": "gate_sel_var_op", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.CondOp", "TargetField": "$member:fmt_sel_var_op.Format"}},
                            {"key": "gcp_sel_var_op", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_sel_is_var.Value", "Target": "$member:gate_sel_var_op.State", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "pnl_st_var_mat", "name": "SelVarMatched"},
                        "components": [
                            {"key": "vf_sel_var_mat", "type": t_vf("bool"), "initialFields": {"Value": False}},
                            {"key": "drv_sel_var_mat", "type": t_dvv_drv("bool"), "fields": {"Target": "$member:vf_sel_var_mat.Value", "DefaultValue": False}},
                            {"key": "fmt_sel_var_mat", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:vf_sel_asset_id.Value"], "Text": "$member:drv_sel_var_mat.VariableName"}},
                            {"key": "gate_sel_var_mat", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.CondMatched", "TargetField": "$member:fmt_sel_var_mat.Format"}},
                            {"key": "gcp_sel_var_mat", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_sel_is_var.Value", "Target": "$member:gate_sel_var_mat.State", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "pnl_st_var_sty", "name": "SelVarStatType"},
                        "components": [
                            {"key": "vf_sel_var_sty", "type": t_vf("int"), "initialFields": {"Value": -1}},
                            {"key": "drv_sel_var_sty", "type": t_dvv_drv("int"), "fields": {"Target": "$member:vf_sel_var_sty.Value", "DefaultValue": -1}},
                            {"key": "fmt_sel_var_sty", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:vf_sel_asset_id.Value"], "Text": "$member:drv_sel_var_sty.VariableName"}},
                            {"key": "gate_sel_var_sty", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.ResolvedStatType", "TargetField": "$member:fmt_sel_var_sty.Format"}},
                            {"key": "gcp_sel_var_sty", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_sel_is_var.Value", "Target": "$member:gate_sel_var_sty.State", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "pnl_st_chr_turn", "name": "SelChrTurnState"},
                        "components": [
                            {"key": "vf_sel_chr_turn", "type": t_vf("int"), "initialFields": {"Value": 0}},
                            {"key": "drv_sel_chr_turn", "type": t_dvv_drv("int"), "fields": {"Target": "$member:vf_sel_chr_turn.Value", "DefaultValue": 0}},
                            {"key": "fmt_sel_chr_turn", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:vf_sel_chr_id.Value"], "Text": "$member:drv_sel_chr_turn.VariableName"}},
                            {"key": "gate_sel_chr_turn", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.TurnState", "TargetField": "$member:fmt_sel_chr_turn.Format"}},
                            {"key": "gcp_sel_chr_turn", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_sel_nonempty.Value", "Target": "$member:gate_sel_chr_turn.State", "WriteBack": False}},
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "pnl_view_maps", "name": "ViewMaps"},
                "children": [
                    {
                        "slot": {"key": "vm_groups", "name": "ViewGroupMap"},
                        "components": [
                            {"key": "dict_vgrp", "type": T_REF_DICT_STR_SLOT},
                            {"key": "dv_dict_vgrp", "type": t_drv(SYNC_DICT_STR_SLOT_T), "fields": {"VariableName": "Panel/ViewGroupMap", "Reference": "$member:dict_vgrp.References", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                        ],
                    },
                    {
                        "slot": {"key": "vm_chrs", "name": "ViewChrMap"},
                        "components": [
                            {"key": "dict_vchr", "type": T_REF_DICT_STR_SLOT},
                            {"key": "dv_dict_vchr", "type": t_drv(SYNC_DICT_STR_SLOT_T), "fields": {"VariableName": "Panel/ViewChrMap", "Reference": "$member:dict_vchr.References", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                        ],
                    },
                    {
                        "slot": {"key": "vm_sgrps", "name": "ViewStatGroupMap"},
                        "components": [
                            {"key": "dict_vsgrp", "type": T_REF_DICT_STR_SLOT},
                            {"key": "dv_dict_vsgrp", "type": t_drv(SYNC_DICT_STR_SLOT_T), "fields": {"VariableName": "Panel/ViewStatGroupMap", "Reference": "$member:dict_vsgrp.References", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                        ],
                    },
                    {
                        "slot": {"key": "vm_stats", "name": "ViewStatMap"},
                        "components": [
                            {"key": "dict_vstat", "type": T_REF_DICT_STR_SLOT},
                            {"key": "dv_dict_vstat", "type": t_drv(SYNC_DICT_STR_SLOT_T), "fields": {"VariableName": "Panel/ViewStatMap", "Reference": "$member:dict_vstat.References", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                        ],
                    },
                    {
                        "slot": {"key": "vm_cmds", "name": "ViewCmdMap"},
                        "components": [
                            {"key": "dict_vcmd", "type": T_REF_DICT_STR_SLOT},
                            {"key": "dv_dict_vcmd", "type": t_drv(SYNC_DICT_STR_SLOT_T), "fields": {"VariableName": "Panel/ViewCmdMap", "Reference": "$member:dict_vcmd.References", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                        ],
                    },
                ],
            },
        ],
    }
    return state_slot


def build_topbar_icon_buttons() -> list[dict]:
    """Build shared TopBar square icon toggle buttons: Grabbable, EditMode, and Lock."""
    sq_layout = {"MinWidth": 36, "PreferredWidth": 36}
    return [
        icon_button_slot(
            "top_btn_grab",
            "BtnGrabbable",
            "pnl_sprite_sm",
            STYLE["Sub.Cyan"],
            dual_icons=(
                ("pnl_tex_icon_grab_on", STYLE["Hero.Cyan"], True),
                ("pnl_tex_icon_grab_off", STYLE["Neutrals.Sub"], False),
            ),
            layout=sq_layout,
            extra_comps=[{"key": "top_btn_grab_tog", "type": T_BTN_TOGGLE, "fields": {"TargetValue": "$member:pnl_grabbable.Enabled"}}],
        ),
        icon_button_slot(
            "top_btn_edit",
            "BtnEditMode",
            "pnl_sprite_sm",
            STYLE["Neutrals.Mid"],
            icon_tex_key="pnl_tex_icon_edit",
            icon_tint=STYLE["Neutrals.Light"],
            layout=sq_layout,
            extra_comps=[{"key": "top_btn_edit_tog", "type": T_BTN_TOGGLE, "fields": {"TargetValue": "$member:vf_edit_mode.Value"}}],
        ),
        icon_button_slot(
            "top_btn_lock",
            "BtnLock",
            "pnl_sprite_sm",
            STYLE["Neutrals.Mid"],
            dual_icons=(
                ("pnl_tex_icon_lock_closed", STYLE["Hero.Red"], False),
                ("pnl_tex_icon_lock_open", STYLE["Neutrals.Light"], True),
            ),
            layout=sq_layout,
            extra_comps=[{"key": "top_btn_lock_tog", "type": T_BTN_TOGGLE, "fields": {"TargetValue": "$member:vf_is_locked.Value"}}],
        ),
    ]


def build_tpl_fig_isolator() -> dict:
    """Disposable ObjectRoot isolator template for externally stored character 3D figure masters."""
    return {
        "slot": {"key": "pnl_tpl_fig_iso", "name": "FigureIsolatorTemplate"},
        "components": [{"key": "pnl_tpl_fig_iso_or", "type": T_OBJ_ROOT}],
        "children": [
            {"slot": {"key": "pnl_tpl_fig_iso_assets", "name": "Assets"}},
        ],
    }


def build_tpl_fig_staging() -> dict:
    """Micro-scaled 0.001x staging template for zero-visual-flash 2-pass avatar figure baking."""
    return {
        "slot": {"key": "pnl_tpl_fig_stage", "name": "BakeStagingTemplate", "scale": [0.001, 0.001, 0.001]},
        "components": [{"key": "pnl_tpl_fig_stage_or", "type": T_OBJ_ROOT}],
        "children": [
            {"slot": {"key": "pnl_tpl_fig_stage_assets", "name": "TmpAssets"}},
        ],
    }


def build_tpl_fig_mirror() -> dict:
    """Self-contained full-body preview mirror with horizontal eye-level & center alignment guide + 5s countdown."""
    return {
        "slot": {"key": "pnl_tpl_fig_mirror", "name": "CaptureMirrorTemplate"},
        "components": [
            {"key": "pnl_mir_or", "type": T_OBJ_ROOT},
            {"key": "pnl_mir_space", "type": T_DV_SPACE, "fields": {"SpaceName": "CapMir", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            {"key": "pnl_mir_act_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
            {
                "key": "pnl_mir_act_uov",
                "type": t_vuo("bool"),
                "fields": {"Default": False, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:pnl_mir_act_vf.Value"},
            },
            {"key": "pnl_mir_act_df", "type": t_df("bool"), "fields": {"VariableName": "CapMir/Active", "TargetField": "$member:pnl_mir_act_vf.Value", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "pnl_mir_act_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:pnl_mir_act_vf.Value", "Target": "$slot-member:pnl_mir_vis.IsActive", "WriteBack": False}},
            {"key": "pnl_mir_cd_dv", "type": t_dvv("string"), "fields": {"VariableName": "CapMir/Countdown", "Value": "5", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "pnl_mir_cd_cp", "type": t_val_copy("string"), "fields": {"Source": "$member:pnl_mir_cd_dv.Value", "Target": "$member:pnl_mir_cd_num_tr.Text", "WriteBack": False}},
        ],
        "children": [
            {
                "slot": {"key": "pnl_mir_vis", "name": "MirrorVisual"},
                "children": [
                    {
                        "slot": {"key": "pnl_mir_surface", "name": "MirrorSurface", "position": [0.0, 0.0, 0.0]},
                        "components": [
                            {"key": "pnl_mir_rtex", "type": T_RTEX_PROV, "fields": {"Size": [1024, 1536]}},
                            {"key": "pnl_mir_quad", "type": T_QUAD_MESH, "fields": {"Size": [1.40, 2.10], "DualSided": False}},
                            {"key": "pnl_mir_mat", "type": T_REFL_MAT, "fields": {"ReflectionTexture": "$component:pnl_mir_rtex", "Sidedness": "Front"}},
                            {"key": "pnl_mir_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:pnl_mir_quad", "Materials": ["$component:pnl_mir_mat"], "ShadowCastMode": "Off"}},
                            {
                                "key": "pnl_mir_portal",
                                "type": T_CAM_PORTAL,
                                "fields": {
                                    "Renderer": "$component:pnl_mir_mr",
                                    "ReflectionTexture": "$component:pnl_mir_rtex",
                                    "RenderMode": "Mirror",
                                    "PlaneNormal": [0.0, 0.0, -1.0],
                                    "PlaneOffset": 0.001,
                                    "DisableShadows": True,
                                },
                            },
                        ],
                    },
                    {
                        "slot": {"key": "pnl_mir_back", "name": "MirrorBack", "position": [0.0, 0.0, 0.005], "rotation": [0.0, 1.0, 0.0, 0.0]},
                        "components": [
                            {"key": "pnl_mir_back_quad", "type": T_QUAD_MESH, "fields": {"Size": [1.45, 2.15], "DualSided": False}},
                            {"key": "pnl_mir_back_mat", "type": T_UNLIT_MAT, "fields": {"TintColor": [0.07, 0.08, 0.11, 0.95], "BlendMode": "Alpha", "Sidedness": "Front"}},
                            {"key": "pnl_mir_back_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:pnl_mir_back_quad", "Materials": ["$component:pnl_mir_back_mat"], "ShadowCastMode": "Off"}},
                        ],
                    },
                    {
                        "slot": {"key": "pnl_mir_frame", "name": "MirrorFrame", "position": [0.0, 0.0, -0.004]},
                        "components": [
                            {"key": "pnl_mir_frame_mesh", "type": T_FRAME_MESH, "fields": {"ContentSize": [1.40, 2.10], "Thickness": 0.025}},
                            {"key": "pnl_mir_frame_mat", "type": T_UNLIT_MAT, "fields": {"TintColor": STYLE["Hero.Cyan"], "BlendMode": "Opaque", "Sidedness": "Front"}},
                            {"key": "pnl_mir_frame_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:pnl_mir_frame_mesh", "Materials": ["$component:pnl_mir_frame_mat"], "ShadowCastMode": "Off"}},
                        ],
                    },
                    {
                        "slot": {"key": "pnl_mir_vline", "name": "CenterVerticalGuide", "position": [0.0, 0.0, -0.006]},
                        "components": [
                            {"key": "pnl_mir_vline_quad", "type": T_QUAD_MESH, "fields": {"Size": [0.006, 2.06], "DualSided": False}},
                            {"key": "pnl_mir_vline_mat", "type": T_UNLIT_MAT, "fields": {"TintColor": [0.38, 0.82, 0.98, 0.26], "BlendMode": "Alpha", "Sidedness": "Front", "RenderQueue": 3010}},
                            {"key": "pnl_mir_vline_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:pnl_mir_vline_quad", "Materials": ["$component:pnl_mir_vline_mat"], "ShadowCastMode": "Off"}},
                        ],
                    },
                    {
                        "slot": {"key": "pnl_mir_eye", "name": "EyeGuide", "position": [0.0, 0.35, -0.008]},
                        "components": [
                            {"key": "pnl_mir_eye_line_quad", "type": T_QUAD_MESH, "fields": {"Size": [1.38, 0.012], "DualSided": False}},
                            {"key": "pnl_mir_eye_mat", "type": T_UNLIT_MAT, "fields": {"TintColor": [0.97, 0.97, 0.44, 0.42], "BlendMode": "Alpha", "Sidedness": "Front", "RenderQueue": 3012}},
                            {"key": "pnl_mir_eye_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:pnl_mir_eye_line_quad", "Materials": ["$component:pnl_mir_eye_mat"], "ShadowCastMode": "Off"}},
                        ],
                        "children": [
                            {
                                "slot": {"key": "pnl_mir_eye_ret", "name": "EyeReticle", "position": [0.0, 0.0, -0.001]},
                                "components": [
                                    {"key": "pnl_mir_eye_ret_mesh", "type": T_FRAME_MESH, "fields": {"ContentSize": [0.09, 0.09], "Thickness": 0.010}},
                                    {"key": "pnl_mir_eye_ret_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:pnl_mir_eye_ret_mesh", "Materials": ["$component:pnl_mir_eye_mat"], "ShadowCastMode": "Off"}},
                                ],
                            },
                            {
                                "slot": {"key": "pnl_mir_eye_tab_l", "name": "TabLeft", "position": [-0.645, 0.0, -0.001]},
                                "components": [
                                    {"key": "pnl_mir_eye_tab_mesh", "type": T_QUAD_MESH, "fields": {"Size": [0.09, 0.032], "DualSided": False}},
                                    {"key": "pnl_mir_eye_tab_l_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:pnl_mir_eye_tab_mesh", "Materials": ["$component:pnl_mir_eye_mat"], "ShadowCastMode": "Off"}},
                                ],
                            },
                            {
                                "slot": {"key": "pnl_mir_eye_tab_r", "name": "TabRight", "position": [0.645, 0.0, -0.001]},
                                "components": [
                                    {"key": "pnl_mir_eye_tab_r_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:pnl_mir_eye_tab_mesh", "Materials": ["$component:pnl_mir_eye_mat"], "ShadowCastMode": "Off"}},
                                ],
                            },
                        ],
                    },
                    {
                        "slot": {"key": "pnl_mir_cd_panel", "name": "CountdownPanel", "position": [0.0, 0.84, -0.012]},
                        "components": [
                            {"key": "pnl_mir_cd_bg_q", "type": T_QUAD_MESH, "fields": {"Size": [1.10, 0.34], "DualSided": False}},
                            {"key": "pnl_mir_cd_bg_m", "type": T_UNLIT_MAT, "fields": {"TintColor": [0.07, 0.08, 0.11, 0.88], "BlendMode": "Alpha", "Sidedness": "Front", "RenderQueue": 3015}},
                            {"key": "pnl_mir_cd_bg_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:pnl_mir_cd_bg_q", "Materials": ["$component:pnl_mir_cd_bg_m"], "ShadowCastMode": "Off"}},
                        ],
                        "children": [
                            {
                                "slot": {"key": "pnl_mir_cd_num_slot", "name": "CountdownNum", "position": [0.0, 0.045, -0.002]},
                                "components": [
                                    {"key": "pnl_mir_txt_mat", "type": T_TEXT_UNLIT_MAT, "fields": {"Sidedness": "Front", "RenderQueue": 3020}},
                                    {"key": "pnl_mir_cd_num_tr", "type": T_TEXT_RENDERER, "fields": {"Text": "5", "Size": 1.85, "Color": STYLE["Hero.Cyan"], "HorizontalAlign": "Center", "VerticalAlign": "Middle", "Materials": ["$component:pnl_mir_txt_mat"]}},
                                ],
                            },
                            {
                                "slot": {"key": "pnl_mir_cd_sub_slot", "name": "CountdownSub", "position": [0.0, -0.10, -0.002]},
                                "components": [
                                    {"key": "pnl_mir_cd_sub_tr", "type": T_TEXT_RENDERER, "fields": {"Text": "正面を見てポーズを取ってください", "Size": 0.54, "Color": STYLE["Neutrals.Light"], "HorizontalAlign": "Center", "VerticalAlign": "Middle", "Materials": ["$component:pnl_mir_txt_mat"]}},
                                ],
                            },
                        ],
                    },
                ],
            },
        ],
    }


def build_tpl_fig_booth() -> dict:
    """Offscreen studio photo booth template (transparent PNG Orthographic camera + 3-point local studio lighting)."""
    return {
        "slot": {"key": "pnl_tpl_fig_booth", "name": "PhotoBoothTemplate"},
        "components": [
            {"key": "pnl_booth_or", "type": T_OBJ_ROOT},
            {"key": "pnl_booth_space", "type": T_DV_SPACE, "fields": {"SpaceName": "CapBooth", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            {"key": "pnl_booth_cam_drv", "type": t_drv(T_CAMERA), "fields": {"VariableName": "CapBooth/Cam", "Reference": "$component:pnl_booth_cam", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "pnl_booth_ortho_df", "type": t_df("float"), "fields": {"VariableName": "CapBooth/OrthoSize", "TargetField": "$member:pnl_booth_cam.OrthographicSize", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        ],
        "children": [
            {
                "slot": {"key": "pnl_booth_subj", "name": "SubjectMount", "position": [0.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                "components": [{"key": "pnl_booth_subj_or", "type": T_OBJ_ROOT}],
            },
            {
                "slot": {"key": "pnl_booth_cam_slot", "name": "BoothCam", "position": [0.0, 0.14, -0.8], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                "components": [
                    {
                        "key": "pnl_booth_cam",
                        "type": T_CAMERA,
                        "fields": {
                            "Projection": "Orthographic",
                            "OrthographicSize": 0.18,
                            "NearClipping": 0.01,
                            "FarClipping": 3.0,
                            "UseTransformScale": True,
                            "Clear": "Color",
                            "ClearColor": [0.0, 0.0, 0.0, 0.0],
                            "Postprocessing": False,
                            "ScreenSpaceReflections": False,
                            "MotionBlur": False,
                            "RenderShadows": False,
                            "SelectiveRender": ["$slot:pnl_booth_subj"],
                        },
                    },
                ],
            },
            {
                "slot": {"key": "pnl_booth_l1", "name": "LightFront", "position": [0.35, 0.45, -0.65]},
                "components": [
                    {"key": "pnl_booth_l1_c", "type": T_LIGHT, "fields": {"LightType": "Point", "Intensity": 1.35, "Color": [1.0, 1.0, 1.0, 1.0], "ShadowType": "None", "Range": 2.2}},
                ],
            },
            {
                "slot": {"key": "pnl_booth_l2", "name": "LightBackLeft", "position": [-0.55, 0.40, 0.55]},
                "components": [
                    {"key": "pnl_booth_l2_c", "type": T_LIGHT, "fields": {"LightType": "Point", "Intensity": 1.05, "Color": [1.0, 1.0, 1.0, 1.0], "ShadowType": "None", "Range": 2.2}},
                ],
            },
            {
                "slot": {"key": "pnl_booth_l3", "name": "LightBackRight", "position": [0.55, 0.40, 0.55]},
                "components": [
                    {"key": "pnl_booth_l3_c", "type": T_LIGHT, "fields": {"LightType": "Point", "Intensity": 1.05, "Color": [1.0, 1.0, 1.0, 1.0], "ShadowType": "None", "Range": 2.2}},
                ],
            },
        ],
    }


def build_tpl_fig_offset_editor() -> dict:
    """Dedicated popup 3D XZ-offset editor spawned in front of the panel (live synced to Chr/FigureOffset, Y locked)."""
    def _ed_byid_drv(slot_k: str, nm: str, p: str, ty: str, field_name: str, target_ref: str, default_val) -> dict:
        return {
            "slot": {"key": slot_k, "name": nm},
            "components": [
                {"key": f"{p}_drv", "type": t_dvv_drv(ty), "fields": {"Target": target_ref, "DefaultValue": default_val}},
                {"key": f"{p}_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:ed_chrid_dv.Value"], "Text": f"$member:{p}_drv.VariableName"}},
                {"key": f"{p}_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": f"World/TRPG.Chr.ById.{{0}}.{field_name}", "TargetField": f"$member:{p}_fmt.Format"}},
                {"key": f"{p}_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:ed_has_id_vf.Value", "Target": f"$member:{p}_gate.State", "WriteBack": False}},
            ],
        }

    def _dpad_btn(key: str, name: str, label: str, tag: str, bg_col: list[float], txt_col: list[float]) -> dict:
        return button_slot(
            key,
            name,
            label,
            "figed_sprite_sm",
            bg_col,
            text_color=txt_col,
            text_size=12.5,
            layout={"MinWidth": 64, "PreferredWidth": 80, "FlexibleWidth": 1.0},
            extra_comps=[{"key": f"{key}_trig", "type": T_BTN_TRIG, "fields": {"PressedTag": tag, "ExcludeDisabled": False}}],
        )

    def _dpad_spacer(key: str, name: str) -> dict:
        return {
            "slot": {"key": key, "name": name},
            "components": [rect_comp(f"{key}_rect"), layout_elem(f"{key}_le", MinWidth=64, PreferredWidth=80, FlexibleWidth=1.0)],
        }

    ed_assets = build_shared_assets("figed")
    ed_assets["children"].extend(
        [
            {
                "slot": {"key": "ed_3d_meshes", "name": "Meshes"},
                "components": [
                    {"key": "ed_mesh_base", "type": T_CYL_MESH, "fields": {"Radius": 0.095, "Height": 0.012, "Sides": 48, "FlatShading": False}},
                    {"key": "ed_mesh_ring", "type": T_TORUS_MESH, "fields": {"MajorRadius": 0.096, "MinorRadius": 0.0045, "MajorSegments": 48, "MinorSegments": 12}},
                    {"key": "ed_mesh_front_mk", "type": T_CONE_MESH, "fields": {"Height": 0.022, "RadiusBase": 0.016, "RadiusTop": 0.0, "Sides": 16, "Caps": True, "FlatShading": False}},
                    {"key": "ed_mesh_cross_x", "type": T_QUAD_MESH, "fields": {"Size": [0.184, 0.004], "DualSided": False}},
                    {"key": "ed_mesh_cross_z", "type": T_QUAD_MESH, "fields": {"Size": [0.004, 0.184], "DualSided": False}},
                    {"key": "ed_mesh_dot", "type": T_CYL_MESH, "fields": {"Radius": 0.007, "Height": 0.0016, "Sides": 16, "FlatShading": False}},
                ],
            },
            {
                "slot": {"key": "ed_3d_mats", "name": "Materials"},
                "components": [
                    {"key": "ed_mat_base", "type": T_PBS, "fields": {"AlbedoColor": [0.10, 0.13, 0.20, 0.55], "BlendMode": "Alpha", "Smoothness": 0.72, "Metallic": 0.20, "RenderQueue": 2990}},
                    {"key": "ed_mat_ring", "type": T_PBS, "fields": {"AlbedoColor": [0.38, 0.82, 0.98, 0.85], "BlendMode": "Alpha", "EmissiveColor": [0.04, 0.04, 0.05, 1.0], "Smoothness": 0.80, "Metallic": 0.20, "RenderQueue": 2995}},
                    {"key": "ed_mat_cross", "type": T_UNLIT_MAT, "fields": {"TintColor": [0.97, 0.97, 0.44, 0.45], "BlendMode": "Alpha", "Sidedness": "Double", "RenderQueue": 2996}},
                    {"key": "ed_mat_front_mk", "type": T_UNLIT_MAT, "fields": {"TintColor": [0.38, 0.82, 0.98, 0.92], "BlendMode": "Alpha", "Sidedness": "Front", "ZWrite": "On", "RenderQueue": 2997}},
                    {"key": "ed_mat_dot", "type": T_UNLIT_MAT, "fields": {"TintColor": [0.38, 0.82, 0.98, 0.88], "BlendMode": "Alpha", "Sidedness": "Front", "RenderQueue": 2998}},
                ],
            },
        ]
    )

    return {
        "slot": {"key": "pnl_tpl_fig_off_ed", "name": "OffsetEditorTemplate"},
        "components": [
            {"key": "ed_or", "type": T_OBJ_ROOT},
            {"key": "ed_grab", "type": T_GRABBABLE, "fields": {"Scalable": True}},
            {"key": "ed_space", "type": T_DV_SPACE, "fields": {"SpaceName": "FigEd", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
        ],
        "children": [
            ed_assets,
            {
                "slot": {"key": "ed_state", "name": "State"},
                "components": [
                    {"key": "ed_chrid_dv", "type": t_dvv("string"), "fields": {"VariableName": "FigEd/ChrId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "ed_has_id_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "ed_has_id_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:ed_chrid_dv.Value", "Reference": "", "Invert": True, "Target": "$member:ed_has_id_vf.Value"}},
                    {
                        "key": "ed_pnl_ref_md",
                        "type": T_REF_MULTI_SLOT,
                        "fields": {
                            "Drives": [
                                "$member:ed_btn_close_trig.Target",
                                "$member:ed_btn_rst_trig.Target",
                                "$member:ed_btn_up_trig.Target",
                                "$member:ed_btn_dn_trig.Target",
                                "$member:ed_btn_bk_trig.Target",
                                "$member:ed_btn_fr_trig.Target",
                                "$member:ed_btn_lt_trig.Target",
                                "$member:ed_btn_rt_trig.Target",
                            ]
                        },
                    },
                    {"key": "ed_pnl_ref_dr", "type": t_dr(SLOT_T), "fields": {"VariableName": "FigEd/PanelRoot", "TargetReference": "$member:ed_pnl_ref_md.Reference", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "ed_slider_orig_df", "type": t_df("float3"), "fields": {"VariableName": "FigEd/SliderOrigin", "TargetField": "$member:ed_fig_slider.Origin", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "ed_col_h_df", "type": t_df("float"), "fields": {"VariableName": "FigEd/ColHeight", "TargetField": "$member:ed_fig_cyl_col.Height", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "ed_col_off_df", "type": t_df("float3"), "fields": {"VariableName": "FigEd/ColOffset", "TargetField": "$member:ed_fig_cyl_col.Offset", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "ed_col_en_df", "type": t_df("bool"), "fields": {"VariableName": "FigEd/ColEnabled", "TargetField": "$member:ed_fig_cyl_col.Enabled", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "ed_readout_fmt", "type": T_FMT, "fields": {"Format": "位置 (X; Y; Z) : {0:F3} m", "Sources": ["$slot-member:ed_fig_handle.Position"], "Text": "$member:ed_readout_lbl_txt.Content"}, "identityFields": ["Format"]},
                ],
                "children": [
                    {
                        "slot": {"key": "ed_bind_off", "name": "BindOffset"},
                        "components": [
                            {"key": "ed_off_df", "type": t_df("float3"), "fields": {"TargetField": "$slot-member:ed_fig_handle.Position", "OverrideOnLink": False}},
                            {"key": "ed_off_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:ed_chrid_dv.Value"], "Text": "$member:ed_off_df.VariableName"}},
                            {"key": "ed_off_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.FigureOffset", "TargetField": "$member:ed_off_fmt.Format"}},
                            {"key": "ed_off_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:ed_has_id_vf.Value", "Target": "$member:ed_off_gate.State", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "ed_bind_name", "name": "BindName"},
                        "components": [
                            {"key": "ed_cname_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
                            {"key": "ed_cname_drv", "type": t_dvv_drv("string"), "fields": {"Target": "$member:ed_cname_vf.Value", "DefaultValue": ""}},
                            {"key": "ed_cname_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:ed_chrid_dv.Value"], "Text": "$member:ed_cname_drv.VariableName"}},
                            {"key": "ed_cname_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Name", "TargetField": "$member:ed_cname_fmt.Format"}},
                            {"key": "ed_cname_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:ed_has_id_vf.Value", "Target": "$member:ed_cname_gate.State", "WriteBack": False}},
                        ],
                        "children": [
                            {
                                "slot": {"key": "ed_bind_title", "name": "TitleFormat"},
                                "components": [
                                    {"key": "ed_title_fmt", "type": T_FMT, "fields": {"Format": "3D位置調整 — {0}", "Sources": ["$member:ed_cname_vf.Value"], "Text": "$member:ed_title_lbl_txt.Content"}, "identityFields": ["Format"]},
                                ],
                            }
                        ],
                    },
                    _ed_byid_drv("ed_bind_col", "BindColor", "ed_col", "colorX", "Color", "$member:ed_mat_ring.AlbedoColor", [0.38, 0.82, 0.98, 0.85]),
                ],
            },
            {
                "slot": {"key": "ed_stage", "name": "PreviewStage", "position": [0.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                "children": [
                    {
                        "slot": {"key": "ed_base_slot", "name": "PreviewBase", "position": [0.0, 0.006, 0.0]},
                        "components": [
                            {"key": "ed_base_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:ed_mesh_base", "Materials": ["$component:ed_mat_base"]}},
                            {"key": "ed_base_col", "type": T_CYL_COL, "fields": {"Radius": 0.10, "Height": 0.024, "Type": "NoCollision", "CharacterCollider": False}},
                        ],
                    },
                    {
                        "slot": {"key": "ed_ring_slot", "name": "PreviewRing", "position": [0.0, 0.008, 0.0]},
                        "components": [
                            {"key": "ed_ring_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:ed_mesh_ring", "Materials": ["$component:ed_mat_ring"]}},
                        ],
                    },
                    {
                        "slot": {"key": "ed_cross_x", "name": "CenterCrossX", "position": [0.0, 0.0124, 0.0], "rotation": [0.7071068, 0.0, 0.0, 0.7071068]},
                        "components": [
                            {"key": "ed_cross_x_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:ed_mesh_cross_x", "Materials": ["$component:ed_mat_cross"], "ShadowCastMode": "Off"}},
                        ],
                    },
                    {
                        "slot": {"key": "ed_cross_z", "name": "CenterCrossZ", "position": [0.0, 0.0124, 0.0], "rotation": [0.7071068, 0.0, 0.0, 0.7071068]},
                        "components": [
                            {"key": "ed_cross_z_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:ed_mesh_cross_z", "Materials": ["$component:ed_mat_cross"], "ShadowCastMode": "Off"}},
                        ],
                    },
                    {
                        "slot": {"key": "ed_front_mk", "name": "FrontMarker", "position": [0.0, 0.0124, -0.070], "rotation": [-0.7071068, 0.0, 0.0, 0.7071068], "scale": [1.0, 1.0, 0.12]},
                        "components": [
                            {"key": "ed_front_mk_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:ed_mesh_front_mk", "Materials": ["$component:ed_mat_front_mk"], "ShadowCastMode": "Off"}},
                        ],
                    },
                    {
                        "slot": {"key": "ed_fig_mount", "name": "PreviewMount", "position": [0.0, 0.0122, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                        "children": [
                            {
                                "slot": {"key": "ed_fig_handle", "name": "FigureHandle", "position": [0.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                                "components": [
                                    {
                                        "key": "ed_fig_slider",
                                        "type": T_SLIDER,
                                        "fields": {
                                            "Origin": [0.0, 0.0, 0.0],
                                            "Range": [0.40, 0.0, 0.40],
                                            "Rotatable": False,
                                            "Scalable": False,
                                            "DontDrive": True,
                                            "GrabPriority": 10,
                                        },
                                    },
                                    {
                                        "key": "ed_fig_cyl_col",
                                        "type": T_CYL_COL,
                                        "initialFields": {"Height": 0.28, "Offset": [0.0, 0.14, 0.0], "Enabled": True},
                                        "fields": {"Radius": 0.10, "Type": "NoCollision", "CharacterCollider": False},
                                    },
                                ],
                                "children": [
                                    {
                                        "slot": {"key": "ed_fig_dot", "name": "OriginDot", "position": [0.0, 0.0008, 0.0]},
                                        "components": [
                                            {"key": "ed_fig_dot_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:ed_mesh_dot", "Materials": ["$component:ed_mat_dot"], "ShadowCastMode": "Off"}},
                                        ],
                                    },
                                    {
                                        "slot": {"key": "ed_fig_host", "name": "FigureHost", "position": [0.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                                    },
                                ],
                            },
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "ed_ui_canvas", "name": "ControlPanel", "position": [0.0, -0.132, -0.145], "rotation": [0.156434, 0.0, 0.0, 0.987688], "scale": [1.0, 1.0, 1.0]},
                "components": [
                    {"key": "ed_ui_canvas_c", "type": T_CANVAS, "fields": {"Size": [0.276, 0.186], "UnitScale": 1000.0, "PixelScale": 1.0, "AcceptRemoteTouch": True, "IgnoreTouchesFromBehind": True}},
                ],
                "children": [
                    {
                        "slot": {"key": "ed_ui_root", "name": "Root"},
                        "components": [
                            rect_comp("ed_ui_root_rect"),
                            {"key": "ed_ui_root_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 8, "PaddingBottom": 8, "PaddingLeft": 8, "PaddingRight": 8, "Spacing": 5, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                        ],
                        "children": [
                            *build_backdrop_nodes("figed", "figed_sprite_lg", [0.07, 0.08, 0.11, 0.96]),
                            {
                                "slot": {"key": "ed_ui_top", "name": "TopBar"},
                                "components": [
                                    rect_comp("ed_ui_top_rect"),
                                    layout_elem("ed_ui_top_le", MinHeight=26, PreferredHeight=26),
                                    {"key": "ed_ui_top_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 6, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                                ],
                                "children": [
                                    text_slot("ed_title_lbl", "Title", content="3D位置調整", size=13.5, color=STYLE["Hero.Cyan"], layout={"MinWidth": 120, "FlexibleWidth": 1.0}, clip=True),
                                    button_slot(
                                        "ed_btn_close",
                                        "BtnClose",
                                        "×",
                                        "figed_sprite_sm",
                                        STYLE["Sub.Red"],
                                        text_color=STYLE["Hero.Red"],
                                        text_size=15.0,
                                        layout={"MinWidth": 28, "PreferredWidth": 28},
                                        extra_comps=[{"key": "ed_btn_close_trig", "type": T_BTN_TRIG, "fields": {"PressedTag": "Panel/Cmd.OffsetClose", "ExcludeDisabled": False}}],
                                    ),
                                ],
                            },
                            text_slot("ed_hint_lbl", "Hint", content="掴んで前後左右へドラッグ / ボタンで上下・微調整", size=10.5, color=STYLE["Neutrals.Sub"], h_align="Center", layout={"MinHeight": 16, "PreferredHeight": 16}, clip=True),
                            text_slot("ed_readout_lbl", "Readout", content="位置 (X; Y; Z) : [0.000; 0.000; 0.000] m", size=11.0, color=STYLE["Neutrals.Light"], h_align="Center", layout={"MinHeight": 18, "PreferredHeight": 18}, clip=True),
                            {
                                "slot": {"key": "ed_dpad_r1", "name": "RowBack"},
                                "components": [
                                    rect_comp("ed_dp1_rect"),
                                    layout_elem("ed_dp1_le", MinHeight=27, PreferredHeight=27),
                                    {"key": "ed_dp1_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 5, "ForceExpandWidth": True, "ForceExpandHeight": True}},
                                ],
                                "children": [
                                    _dpad_spacer("ed_sp_tl", "SpTL"),
                                    _dpad_btn("ed_btn_bk", "BtnBack", "↑ 奥", "Panel/Cmd.OffsetBack", STYLE["Neutrals.Mid"], STYLE["Neutrals.Light"]),
                                    _dpad_btn("ed_btn_up", "BtnUp", "▲ 上", "Panel/Cmd.OffsetUp", STYLE["Sub.Green"], STYLE["Hero.Green"]),
                                ],
                            },
                            {
                                "slot": {"key": "ed_dpad_r2", "name": "RowMid"},
                                "components": [
                                    rect_comp("ed_dp2_rect"),
                                    layout_elem("ed_dp2_le", MinHeight=27, PreferredHeight=27),
                                    {"key": "ed_dp2_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 5, "ForceExpandWidth": True, "ForceExpandHeight": True}},
                                ],
                                "children": [
                                    _dpad_btn("ed_btn_lt", "BtnLeft", "← 左", "Panel/Cmd.OffsetLeft", STYLE["Neutrals.Mid"], STYLE["Neutrals.Light"]),
                                    _dpad_btn("ed_btn_rst", "BtnReset", "中央 (0)", "Panel/Cmd.OffsetReset", STYLE["Sub.Cyan"], STYLE["Hero.Cyan"]),
                                    _dpad_btn("ed_btn_rt", "BtnRight", "→ 右", "Panel/Cmd.OffsetRight", STYLE["Neutrals.Mid"], STYLE["Neutrals.Light"]),
                                ],
                            },
                            {
                                "slot": {"key": "ed_dpad_r3", "name": "RowFront"},
                                "components": [
                                    rect_comp("ed_dp3_rect"),
                                    layout_elem("ed_dp3_le", MinHeight=27, PreferredHeight=27),
                                    {"key": "ed_dp3_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 5, "ForceExpandWidth": True, "ForceExpandHeight": True}},
                                ],
                                "children": [
                                    _dpad_spacer("ed_sp_bl", "SpBL"),
                                    _dpad_btn("ed_btn_fr", "BtnFront", "↓ 手前", "Panel/Cmd.OffsetFront", STYLE["Neutrals.Mid"], STYLE["Neutrals.Light"]),
                                    _dpad_btn("ed_btn_dn", "BtnDown", "▼ 下", "Panel/Cmd.OffsetDown", STYLE["Sub.Green"], STYLE["Hero.Green"]),
                                ],
                            },
                        ],
                    }
                ],
            },
        ],
    }


def build_tpl_icon_crop_booth() -> dict:
    """Offscreen 256x256 PNG crop booth: 1x1 Quad with UnlitMaterial(TextureScale/Offset) + Orthographic Camera."""
    return {
        "slot": {"key": "pnl_tpl_icon_crop_booth", "name": "IconCropBoothTemplate"},
        "components": [
            {"key": "icb_or", "type": T_OBJ_ROOT},
            {"key": "icb_space", "type": T_DV_SPACE, "fields": {"SpaceName": "CropBooth", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            {"key": "icb_cam_drv", "type": t_drv(T_CAMERA), "fields": {"VariableName": "CropBooth/Cam", "Reference": "$component:icb_cam", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "icb_tex_dr", "type": t_dr(TEX_PROVIDER_T), "fields": {"VariableName": "CropBooth/Tex", "TargetReference": "$member:icb_mat.Texture", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "icb_sc_df", "type": t_df("float2"), "fields": {"VariableName": "CropBooth/Scale", "TargetField": "$member:icb_mat.TextureScale", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
            {"key": "icb_off_df", "type": t_df("float2"), "fields": {"VariableName": "CropBooth/Offset", "TargetField": "$member:icb_mat.TextureOffset", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
        ],
        "children": [
            {
                "slot": {"key": "icb_quad", "name": "CropQuad", "position": [0.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                "components": [
                    {"key": "icb_mesh", "type": T_QUAD_MESH, "fields": {"Size": [1.0, 1.0], "DualSided": True}},
                    {
                        "key": "icb_mat",
                        "type": T_UNLIT_MAT,
                        "fields": {"TintColor": [1.0, 1.0, 1.0, 1.0], "BlendMode": "Alpha", "Sidedness": "Double", "ZWrite": "Off"},
                    },
                    {
                        "key": "icb_mr",
                        "type": T_MESH_RENDERER,
                        "fields": {"Mesh": "$component:icb_mesh", "Materials": ["$component:icb_mat"], "ShadowCastMode": "Off"},
                    },
                ],
            },
            {
                "slot": {"key": "icb_cam_slot", "name": "CropCam", "position": [0.0, 0.0, -1.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                "components": [
                    {
                        "key": "icb_cam",
                        "type": T_CAMERA,
                        "fields": {
                            "Projection": "Orthographic",
                            "OrthographicSize": 0.5,
                            "NearClipping": 0.1,
                            "FarClipping": 3.0,
                            "UseTransformScale": True,
                            "Clear": "Color",
                            "ClearColor": [0.0, 0.0, 0.0, 0.0],
                            "Postprocessing": False,
                            "ScreenSpaceReflections": False,
                            "MotionBlur": False,
                            "RenderShadows": False,
                            "SelectiveRender": ["$slot:icb_quad"],
                        },
                    },
                ],
            },
        ],
    }


def build_tpl_icon_crop_editor() -> dict:
    """Interactive popup square icon cropper using direct ValueCopy/ReferenceCopy links so grabbing never breaks bindings."""
    def _crop_slider_row(p: str, name: str, label: str, src_member: str, min_v: float, init_v: float, dec_tag: str, inc_tag: str) -> dict:
        return {
            "slot": {"key": f"{p}_row", "name": name},
            "components": [
                rect_comp(f"{p}_row_rect"),
                layout_elem(f"{p}_row_le", MinHeight=28, PreferredHeight=28),
                {"key": f"{p}_row_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4, "ForceExpandWidth": False, "ForceExpandHeight": True}},
            ],
            "children": [
                text_slot(f"{p}_lbl", "Label", content=label, size=12.5, color=STYLE["Neutrals.Sub"], layout={"MinWidth": 44, "PreferredWidth": 44}),
                button_slot(
                    f"{p}_dec",
                    "BtnDec",
                    "-",
                    "pnl_sprite_sm",
                    STYLE["Neutrals.Mid"],
                    text_size=14.0,
                    layout={"MinWidth": 26, "PreferredWidth": 26},
                    extra_comps=[{"key": f"{p}_dec_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": dec_tag, "ExcludeDisabled": False}}],
                ),
                {
                    "slot": {"key": f"{p}_track", "name": "SliderTrack"},
                    "components": [
                        rect_comp(f"{p}_trk_rect"),
                        layout_elem(f"{p}_trk_le", MinWidth=80, FlexibleWidth=1.0),
                        {"key": f"{p}_trk_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.10, 0.11, 0.16, 1.0], "InteractionTarget": True}},
                        {
                            "key": f"{p}_slider",
                            "type": T_UIX_SLIDER_F,
                            "initialFields": {"Value": init_v},
                            "fields": {
                                "Min": min_v,
                                "Max": 1.0,
                                "Clamp": True,
                                "SlideDirection": "Horizontal",
                                "AnchorOffset": [0.0, 0.5],
                                "HandleAnchorMinDrive": f"$member:{p}_hdl_rect.AnchorMin",
                                "HandleAnchorMaxDrive": f"$member:{p}_hdl_rect.AnchorMax",
                            },
                        },
                        {"key": f"{p}_cp", "type": t_val_copy("float"), "fields": {"Source": src_member, "Target": f"$member:{p}_slider.Value", "WriteBack": True}},
                    ],
                    "children": [
                        {
                            "slot": {"key": f"{p}_bar", "name": "TrackLine"},
                            "components": [
                                rect_comp(f"{p}_bar_rect", AnchorMin=[0.0, 0.5], AnchorMax=[1.0, 0.5], OffsetMin=[6, -2], OffsetMax=[-6, 2]),
                                {"key": f"{p}_bar_img", "type": T_IMAGE, "fields": {"Tint": [0.24, 0.28, 0.36, 1.0], "InteractionTarget": False}},
                            ],
                        },
                        {
                            "slot": {"key": f"{p}_hdl", "name": "Handle"},
                            "components": [
                                {"key": f"{p}_hdl_rect", "type": T_RECT, "fields": {"OffsetMin": [-7, -10], "OffsetMax": [7, 10]}},
                                {"key": f"{p}_hdl_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Hero.Cyan"], "InteractionTarget": False}},
                            ],
                        },
                    ],
                },
                button_slot(
                    f"{p}_inc",
                    "BtnInc",
                    "+",
                    "pnl_sprite_sm",
                    STYLE["Neutrals.Mid"],
                    text_size=14.0,
                    layout={"MinWidth": 26, "PreferredWidth": 26},
                    extra_comps=[{"key": f"{p}_inc_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": inc_tag, "ExcludeDisabled": False}}],
                ),
            ],
        }

    def _edge_line(key: str, name: str, amin: list[float], amax: list[float], omin: list[float], omax: list[float]) -> dict:
        return {
            "slot": {"key": key, "name": name},
            "components": [
                rect_comp(f"{key}_rect", AnchorMin=amin, AnchorMax=amax, OffsetMin=omin, OffsetMax=omax),
                {"key": f"{key}_img", "type": T_IMAGE, "fields": {"Tint": STYLE["Hero.Cyan"], "InteractionTarget": False}},
            ],
        }

    shade_tint = [0.02, 0.03, 0.05, 0.64]

    return {
        "slot": {"key": "pnl_tpl_icon_crop_ed", "name": "IconCropEditorTemplate"},
        "components": [
            {"key": "ice_or", "type": T_OBJ_ROOT},
            {"key": "ice_grab", "type": T_GRABBABLE, "fields": {"Scalable": True, "ReparentOnRelease": False}},
        ],
        "children": [
            {
                "slot": {"key": "ice_canvas", "name": "Canvas", "position": [0.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                "components": [
                    {"key": "ice_canvas_c", "type": T_CANVAS, "fields": {"Size": [0.64, 0.44], "UnitScale": 1000.0, "PixelScale": 1.0, "AcceptRemoteTouch": True, "IgnoreTouchesFromBehind": True}},
                    {"key": "ice_canvas_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 10, "PaddingBottom": 10, "PaddingLeft": 10, "PaddingRight": 10, "Spacing": 8, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                ],
                "children": [
                    # Reuse panel's shared front/rear UI materials directly
                    {
                        "slot": {"key": "ice_bg", "name": "Backdrop"},
                        "components": [
                            rect_comp("ice_bg_rect"),
                            {"key": "ice_bg_ign", "type": "[FrooxEngine]FrooxEngine.UIX.IgnoreLayout"},
                            {"key": "ice_bg_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_lg", "NineSliceSizing": "FixedSize", "Tint": [0.07, 0.08, 0.11, 0.98], "Material": "$component:pnl_mat_front", "InteractionTarget": True}},
                        ],
                        "children": [
                            {
                                "slot": {"key": "ice_bg_rear", "name": "RearCover"},
                                "components": [
                                    rect_comp("ice_bgr_rect"),
                                    {"key": "ice_bgr_img", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_lg", "NineSliceSizing": "FixedSize", "Tint": [0.07, 0.08, 0.11, 0.98], "Material": "$component:pnl_mat_rear", "InteractionTarget": False}},
                                ],
                            }
                        ],
                    },
                    {
                        "slot": {"key": "ice_hdr", "name": "Header"},
                        "components": [
                            rect_comp("ice_hdr_rect"),
                            layout_elem("ice_hdr_le", MinHeight=30, PreferredHeight=30),
                            {"key": "ice_hdr_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 6, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                        ],
                        "children": [
                            text_slot("ice_title", "Title", content="アイコン切抜", size=16.0, color=STYLE["Hero.Cyan"], layout={"MinWidth": 160, "FlexibleWidth": 1.0}, clip=True),
                            button_slot(
                                "ice_btn_close",
                                "BtnClose",
                                "×",
                                "pnl_sprite_sm",
                                STYLE["Sub.Red"],
                                text_color=STYLE["Hero.Red"],
                                text_size=16.0,
                                layout={"MinWidth": 30, "PreferredWidth": 30},
                                extra_comps=[{"key": "ice_close_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.CropClose", "ExcludeDisabled": False}}],
                            ),
                        ],
                    },
                    {
                        "slot": {"key": "ice_body", "name": "Body"},
                        "components": [
                            rect_comp("ice_body_rect"),
                            layout_elem("ice_body_le", FlexibleHeight=1.0),
                            {"key": "ice_body_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 10, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                        ],
                        "children": [
                            # Left pane: Source front standing image + live dark shade & square selection frame
                            {
                                "slot": {"key": "ice_left", "name": "SourcePane"},
                                "components": [
                                    rect_comp("ice_left_rect"),
                                    layout_elem("ice_left_le", MinWidth=350, PreferredWidth=350),
                                    {"key": "ice_left_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.05, 0.06, 0.09, 1.0], "InteractionTarget": False}},
                                ],
                                "children": [
                                    {
                                        "slot": {"key": "ice_stage", "name": "Stage"},
                                        "components": [
                                            rect_comp("ice_stage_rect", OffsetMin=[10, 10], OffsetMax=[-10, -10]),
                                        ],
                                        "children": [
                                            {
                                                "slot": {"key": "ice_img_frame", "name": "CropImageFrame"},
                                                "components": [
                                                    {"key": "ice_img_frame_rect", "type": T_RECT, "fields": {"OffsetMin": [0.0, 0.0], "OffsetMax": [0.0, 0.0]}},
                                                    {"key": "ice_fmin_cp", "type": t_val_copy("float2"), "fields": {"Source": "$member:dv_icrop_fmin.Value", "Target": "$member:ice_img_frame_rect.AnchorMin", "WriteBack": False}},
                                                    {"key": "ice_fmax_cp", "type": t_val_copy("float2"), "fields": {"Source": "$member:dv_icrop_fmax.Value", "Target": "$member:ice_img_frame_rect.AnchorMax", "WriteBack": False}},
                                                ],
                                                "children": [
                                                    {
                                                        "slot": {"key": "ice_src_img_s", "name": "SourceImage"},
                                                        "components": [
                                                            rect_comp("ice_src_img_rect"),
                                                            {"key": "ice_src_raw", "type": T_RAW_IMAGE, "fields": {"PreserveAspect": False, "InteractionTarget": False}},
                                                            {"key": "ice_src_tex_cp", "type": T_REF_COPY_TEX, "fields": {"Source": "$member:dv_icrop_tex.Reference", "Target": "$member:ice_src_raw.Texture", "WriteBack": False}},
                                                        ],
                                                    },
                                                    {
                                                        "slot": {"key": "ice_shade_top", "name": "ShadeTop"},
                                                        "components": [
                                                            {"key": "ice_st_rect", "type": T_RECT, "fields": {"AnchorMax": [1.0, 1.0], "OffsetMin": [0.0, 0.0], "OffsetMax": [0.0, 0.0]}},
                                                            {"key": "ice_st_cp", "type": t_val_copy("float2"), "fields": {"Source": "$member:dv_icrop_stmin.Value", "Target": "$member:ice_st_rect.AnchorMin", "WriteBack": False}},
                                                            {"key": "ice_st_img", "type": T_IMAGE, "fields": {"Tint": shade_tint, "InteractionTarget": False}},
                                                        ],
                                                    },
                                                    {
                                                        "slot": {"key": "ice_shade_bot", "name": "ShadeBot"},
                                                        "components": [
                                                            {"key": "ice_sb_rect", "type": T_RECT, "fields": {"AnchorMin": [0.0, 0.0], "OffsetMin": [0.0, 0.0], "OffsetMax": [0.0, 0.0]}},
                                                            {"key": "ice_sb_cp", "type": t_val_copy("float2"), "fields": {"Source": "$member:dv_icrop_sbmax.Value", "Target": "$member:ice_sb_rect.AnchorMax", "WriteBack": False}},
                                                            {"key": "ice_sb_img", "type": T_IMAGE, "fields": {"Tint": shade_tint, "InteractionTarget": False}},
                                                        ],
                                                    },
                                                    {
                                                        "slot": {"key": "ice_shade_left", "name": "ShadeLeft"},
                                                        "components": [
                                                            {"key": "ice_sl_rect", "type": T_RECT, "fields": {"OffsetMin": [0.0, 0.0], "OffsetMax": [0.0, 0.0]}},
                                                            {"key": "ice_sl_min_cp", "type": t_val_copy("float2"), "fields": {"Source": "$member:dv_icrop_slmin.Value", "Target": "$member:ice_sl_rect.AnchorMin", "WriteBack": False}},
                                                            {"key": "ice_sl_max_cp", "type": t_val_copy("float2"), "fields": {"Source": "$member:dv_icrop_slmax.Value", "Target": "$member:ice_sl_rect.AnchorMax", "WriteBack": False}},
                                                            {"key": "ice_sl_img", "type": T_IMAGE, "fields": {"Tint": shade_tint, "InteractionTarget": False}},
                                                        ],
                                                    },
                                                    {
                                                        "slot": {"key": "ice_shade_right", "name": "ShadeRight"},
                                                        "components": [
                                                            {"key": "ice_sr_rect", "type": T_RECT, "fields": {"OffsetMin": [0.0, 0.0], "OffsetMax": [0.0, 0.0]}},
                                                            {"key": "ice_sr_min_cp", "type": t_val_copy("float2"), "fields": {"Source": "$member:dv_icrop_srmin.Value", "Target": "$member:ice_sr_rect.AnchorMin", "WriteBack": False}},
                                                            {"key": "ice_sr_max_cp", "type": t_val_copy("float2"), "fields": {"Source": "$member:dv_icrop_srmax.Value", "Target": "$member:ice_sr_rect.AnchorMax", "WriteBack": False}},
                                                            {"key": "ice_sr_img", "type": T_IMAGE, "fields": {"Tint": shade_tint, "InteractionTarget": False}},
                                                        ],
                                                    },
                                                    {
                                                        "slot": {"key": "ice_sel_box", "name": "CropSelectionBox"},
                                                        "components": [
                                                            {"key": "ice_box_rect", "type": T_RECT, "fields": {"OffsetMin": [0.0, 0.0], "OffsetMax": [0.0, 0.0]}},
                                                            {"key": "ice_bmin_cp", "type": t_val_copy("float2"), "fields": {"Source": "$member:dv_icrop_bmin.Value", "Target": "$member:ice_box_rect.AnchorMin", "WriteBack": False}},
                                                            {"key": "ice_bmax_cp", "type": t_val_copy("float2"), "fields": {"Source": "$member:dv_icrop_bmax.Value", "Target": "$member:ice_box_rect.AnchorMax", "WriteBack": False}},
                                                        ],
                                                        "children": [
                                                            _edge_line("ice_edge_t", "EdgeTop", [0.0, 1.0], [1.0, 1.0], [0.0, -2.5], [0.0, 0.0]),
                                                            _edge_line("ice_edge_b", "EdgeBot", [0.0, 0.0], [1.0, 0.0], [0.0, 0.0], [0.0, 2.5]),
                                                            _edge_line("ice_edge_l", "EdgeLeft", [0.0, 0.0], [0.0, 1.0], [0.0, 0.0], [2.5, 0.0]),
                                                            _edge_line("ice_edge_r", "EdgeRight", [1.0, 0.0], [1.0, 1.0], [-2.5, 0.0], [0.0, 0.0]),
                                                        ],
                                                    },
                                                ],
                                            }
                                        ],
                                    }
                                ],
                            },
                            # Right pane: Live square icon preview, presets, X/Y/Size sliders, Apply button
                            {
                                "slot": {"key": "ice_right", "name": "ControlPane"},
                                "components": [
                                    rect_comp("ice_right_rect"),
                                    layout_elem("ice_right_le", MinWidth=240, FlexibleWidth=1.0),
                                    {"key": "ice_right_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 8, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                                ],
                                "children": [
                                    {
                                        "slot": {"key": "ice_prev_row", "name": "PreviewAndPresets"},
                                        "components": [
                                            rect_comp("ice_pr_rect"),
                                            layout_elem("ice_pr_le", MinHeight=132, PreferredHeight=132),
                                            {"key": "ice_pr_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 10, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                                        ],
                                        "children": [
                                            {
                                                "slot": {"key": "ice_prev_box", "name": "IconPreviewBox"},
                                                "components": [
                                                    rect_comp("ice_pb_rect"),
                                                    layout_elem("ice_pb_le", MinWidth=132, PreferredWidth=132),
                                                    {"key": "ice_pb_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:pnl_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.05, 0.06, 0.09, 1.0], "InteractionTarget": False}},
                                                ],
                                                "children": [
                                                    {
                                                        "slot": {"key": "ice_prev_raw_s", "name": "PreviewTex"},
                                                        "components": [
                                                            rect_comp("ice_pvr_rect", OffsetMin=[2, 2], OffsetMax=[-2, -2]),
                                                            {"key": "ice_prev_raw", "type": T_RAW_IMAGE, "fields": {"PreserveAspect": False, "InteractionTarget": False}},
                                                            {"key": "ice_prev_tex_cp", "type": T_REF_COPY_TEX, "fields": {"Source": "$member:dv_icrop_tex.Reference", "Target": "$member:ice_prev_raw.Texture", "WriteBack": False}},
                                                            {"key": "ice_prev_uv_cp", "type": t_val_copy("Rect"), "fields": {"Source": "$member:dv_icrop_uv.Value", "Target": "$member:ice_prev_raw.UVRect", "WriteBack": False}},
                                                        ],
                                                    }
                                                ],
                                            },
                                            {
                                                "slot": {"key": "ice_presets", "name": "PresetsCol"},
                                                "components": [
                                                    rect_comp("ice_ps_rect"),
                                                    layout_elem("ice_ps_le", MinWidth=84, FlexibleWidth=1.0),
                                                    {"key": "ice_ps_vlay", "type": T_VLAYOUT, "fields": {"Spacing": 6, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                                                ],
                                                "children": [
                                                    text_slot("ice_ps_lbl", "Label", content="プリセット", size=11.5, color=STYLE["Neutrals.Sub"], h_align="Center", layout={"MinHeight": 18, "PreferredHeight": 18}),
                                                    button_slot("ice_pre_face", "BtnPresetFace", "顔 (上部)", "pnl_sprite_sm", STYLE["Neutrals.Mid"], text_size=12.5, layout={"MinHeight": 32, "PreferredHeight": 32}, extra_comps=[{"key": "ice_pf_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.CropPresetFace", "ExcludeDisabled": False}}]),
                                                    button_slot("ice_pre_ctr", "BtnPresetCenter", "中央", "pnl_sprite_sm", STYLE["Neutrals.Mid"], text_size=12.5, layout={"MinHeight": 32, "PreferredHeight": 32}, extra_comps=[{"key": "ice_pc_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.CropPresetCenter", "ExcludeDisabled": False}}]),
                                                    button_slot("ice_pre_full", "BtnPresetFull", "全体 (最大)", "pnl_sprite_sm", STYLE["Neutrals.Mid"], text_size=12.5, layout={"MinHeight": 32, "PreferredHeight": 32}, extra_comps=[{"key": "ice_pl_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.CropPresetFull", "ExcludeDisabled": False}}]),
                                                ],
                                            },
                                        ],
                                    },
                                    text_slot("ice_info", "Info", content="画像読込中...", size=12.0, color=STYLE["Neutrals.Sub"], h_align="Center", layout={"MinHeight": 18, "PreferredHeight": 18}, clip=True),
                                    _crop_slider_row("ice_x", "RowPosX", "横 X", "$member:dv_icrop_x.Value", 0.0, 0.50, "Panel/Cmd.CropXDec", "Panel/Cmd.CropXInc"),
                                    _crop_slider_row("ice_y", "RowPosY", "縦 Y", "$member:dv_icrop_y.Value", 0.0, 0.80, "Panel/Cmd.CropYDec", "Panel/Cmd.CropYInc"),
                                    _crop_slider_row("ice_sz", "RowSize", "大きさ", "$member:dv_icrop_sz.Value", 0.10, 0.50, "Panel/Cmd.CropSzDec", "Panel/Cmd.CropSzInc"),
                                    {"slot": {"key": "ice_sp", "name": "Spacer"}, "components": [rect_comp("ice_sp_rect"), layout_elem("ice_sp_le", FlexibleHeight=1.0)]},
                                    {
                                        "slot": {"key": "ice_act_row", "name": "ActionRow"},
                                        "components": [
                                            rect_comp("ice_ar_rect"),
                                            layout_elem("ice_ar_le", MinHeight=38, PreferredHeight=38),
                                            {"key": "ice_ar_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 8, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                                        ],
                                        "children": [
                                            button_slot(
                                                "ice_btn_apply",
                                                "BtnApply",
                                                "アイコン作成",
                                                "pnl_sprite_sm",
                                                STYLE["Sub.Green"],
                                                text_color=STYLE["Hero.Green"],
                                                text_size=14.5,
                                                layout={"MinWidth": 130, "FlexibleWidth": 1.0},
                                                extra_comps=[{"key": "ice_apply_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.CropApply", "ExcludeDisabled": False}}],
                                            ),
                                            button_slot(
                                                "ice_btn_cancel",
                                                "BtnCancel",
                                                "閉じる",
                                                "pnl_sprite_sm",
                                                STYLE["Neutrals.Mid"],
                                                text_size=13.5,
                                                layout={"MinWidth": 72, "PreferredWidth": 72},
                                                extra_comps=[{"key": "ice_cancel_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:pnl_root", "PressedTag": "Panel/Cmd.CropClose", "ExcludeDisabled": False}}],
                                            ),
                                        ],
                                    },
                                ],
                            },
                        ],
                    },
                    {
                        "slot": {"key": "ice_ui_dv", "name": "UIStateDrivers"},
                        "components": [
                            {"key": "ice_title_cp", "type": t_val_copy("string"), "fields": {"Source": "$member:dv_icrop_title.Value", "Target": "$member:ice_title_txt.Content", "WriteBack": False}},
                            {"key": "ice_info_cp", "type": t_val_copy("string"), "fields": {"Source": "$member:dv_icrop_info.Value", "Target": "$member:ice_info_txt.Content", "WriteBack": False}},
                            {"key": "ice_ap_lbl_cp", "type": t_val_copy("string"), "fields": {"Source": "$member:dv_icrop_apply_lbl.Value", "Target": "$member:ice_btn_apply_lbl_txt.Content", "WriteBack": False}},
                            {"key": "ice_ap_col_cp", "type": t_val_copy("colorX"), "fields": {"Source": "$member:dv_icrop_apply_col.Value", "Target": "$member:ice_btn_apply_btn.BaseColor", "WriteBack": False}},
                        ],
                    },
                ],
            },
        ],
    }


def build_tpl_fig_orb() -> dict:
    """Self-contained portable figure orb item (ObjectRoot + Grabbable + Snapper + translucent sphere + embedded model)."""
    return {
        "slot": {"key": "pnl_tpl_fig_orb", "name": "FigureOrbTemplate"},
        "components": [
            {"key": "forb_or", "type": T_OBJ_ROOT},
            {"key": "forb_grab", "type": T_GRABBABLE, "fields": {"Scalable": True, "ReparentOnRelease": True}},
            {
                "key": "forb_snap",
                "type": T_SNAPPER,
                "fields": {
                    "UseBoundingBoxCenter": False,
                    "SnapCheckRadius": 0.085,
                    "CheckStaticColliders": True,
                    "Keywords": ["TRPGFigureOrb"],
                },
            },
            {"key": "forb_space", "type": T_DV_SPACE, "fields": {"SpaceName": "TRPGFigOrb", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
        ],
        "children": [
            {
                "slot": {"key": "forb_assets", "name": "OrbAssets"},
                "components": [
                    {"key": "forb_sph_mesh", "type": T_SPH_MESH, "fields": {"Radius": 0.085, "Segments": 32, "Rings": 20, "Shading": "Smooth", "DualSided": False}},
                    {"key": "forb_ring_mesh", "type": T_TORUS_MESH, "fields": {"MajorRadius": 0.038, "MinorRadius": 0.0022, "MajorSegments": 36, "MinorSegments": 10}},
                    {"key": "forb_disc_mesh", "type": T_CYL_MESH, "fields": {"Radius": 0.037, "Height": 0.003, "Sides": 32, "FlatShading": False}},
                    {
                        "key": "forb_shell_mat",
                        "type": T_FRESNEL_MAT,
                        "fields": {
                            "Exponent": 2.2,
                            "NearColor": [0.38, 0.82, 0.98, 0.08],
                            "FarColor": [0.46, 0.88, 1.0, 0.62],
                            "BlendMode": "Alpha",
                            "Sidedness": "Front",
                            "ZWrite": "Off",
                            "RenderQueue": 3010,
                        },
                    },
                    {"key": "forb_ring_mat", "type": T_UNLIT_MAT, "fields": {"TintColor": [0.38, 0.82, 0.98, 0.80], "BlendMode": "Alpha", "Sidedness": "Front", "RenderQueue": 3005}},
                    {"key": "forb_disc_mat", "type": T_PBS, "fields": {"AlbedoColor": [0.09, 0.12, 0.18, 0.68], "BlendMode": "Alpha", "Smoothness": 0.72, "Metallic": 0.25, "RenderQueue": 3002}},
                    {"key": "forb_txt_mat", "type": T_TEXT_UNLIT_MAT, "fields": {"Sidedness": "Front", "RenderQueue": 3015}},
                ],
            },
            {
                "slot": {"key": "forb_meta", "name": "OrbMeta"},
                "components": [
                    {"key": "forb_fmt_dv", "type": t_dvv("string"), "fields": {"VariableName": "TRPGFigOrb/Format", "Value": "TRPGFigureOrb_v1", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "forb_nm_dv", "type": t_dvv("string"), "fields": {"VariableName": "TRPGFigOrb/SourceName", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "forb_h_dv", "type": t_dvv("float"), "fields": {"VariableName": "TRPGFigOrb/FigureHeight", "Value": 0.28, "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "forb_box_dv", "type": t_dvv("float3"), "fields": {"VariableName": "TRPGFigOrb/FigureBoxSize", "Value": [0.18, 0.28, 0.18], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "forb_off_dv", "type": t_dvv("float3"), "fields": {"VariableName": "TRPGFigOrb/FigureOffset", "Value": [0.0, 0.0, 0.0], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "forb_col_dv", "type": t_dvv("colorX"), "fields": {"VariableName": "TRPGFigOrb/Color", "Value": [0.38, 0.82, 0.98, 0.90], "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "forb_mod_drv", "type": t_drv(SLOT_T), "fields": {"VariableName": "TRPGFigOrb/ModelSlot", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "forb_lbl_cp", "type": t_val_copy("string"), "fields": {"Source": "$member:forb_nm_dv.Value", "Target": "$member:forb_lbl_tr.Text", "WriteBack": False}},
                    {"key": "forb_col_cp", "type": t_val_copy("colorX"), "fields": {"Source": "$member:forb_col_dv.Value", "Target": "$member:forb_ring_mat.TintColor", "WriteBack": False}},
                ],
            },
            {
                "slot": {"key": "forb_shell", "name": "OrbShell", "position": [0.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                "components": [
                    {"key": "forb_shell_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:forb_sph_mesh", "Materials": ["$component:forb_shell_mat"], "ShadowCastMode": "Off"}},
                    {"key": "forb_shell_col", "type": T_SPH_COL, "fields": {"Radius": 0.085, "Type": "NoCollision", "CharacterCollider": False}},
                ],
            },
            {
                "slot": {"key": "forb_base", "name": "OrbBase", "position": [0.0, -0.052, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                "components": [
                    {"key": "forb_disc_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:forb_disc_mesh", "Materials": ["$component:forb_disc_mat"], "ShadowCastMode": "Off"}},
                ],
                "children": [
                    {
                        "slot": {"key": "forb_ring", "name": "OrbRing", "position": [0.0, 0.001, 0.0]},
                        "components": [
                            {"key": "forb_ring_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:forb_ring_mesh", "Materials": ["$component:forb_ring_mat"], "ShadowCastMode": "Off"}},
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "forb_holder", "name": "ModelHolder", "position": [0.0, -0.050, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [0.36, 0.36, 0.36]},
            },
            {
                "slot": {"key": "forb_lbl_slot", "name": "OrbLabel", "position": [0.0, -0.068, 0.0], "scale": [1.0, 1.0, 1.0]},
                "components": [
                    {"key": "forb_lbl_look", "type": T_LOOK_AT_USER, "fields": {"TargetAtLocalUser": True, "Invert": True, "AroundAxis": True, "Axis": [0.0, 1.0, 0.0], "PositionSource": "View"}},
                    {"key": "forb_lbl_tr", "type": T_TEXT_RENDERER, "fields": {"Text": "", "Size": 0.085, "Color": [0.94, 0.96, 1.0, 0.95], "HorizontalAlign": "Center", "VerticalAlign": "Middle", "Materials": ["$component:forb_txt_mat"]}},
                ],
            },
        ],
    }


def build_tpl_fig_imp_dock() -> dict:
    """Interactive SnapTarget import dock spawned in front of the panel to receive TRPGFigureOrb items."""
    imp_assets = build_shared_assets("figimp")
    imp_assets["children"].extend(
        [
            {
                "slot": {"key": "imp_3d_meshes", "name": "Meshes"},
                "components": [
                    {"key": "imp_mesh_base", "type": T_CYL_MESH, "fields": {"Radius": 0.092, "Height": 0.014, "Sides": 48, "FlatShading": False}},
                    {"key": "imp_mesh_ring", "type": T_TORUS_MESH, "fields": {"MajorRadius": 0.094, "MinorRadius": 0.0045, "MajorSegments": 48, "MinorSegments": 12}},
                    {"key": "imp_mesh_guide_sph", "type": T_SPH_MESH, "fields": {"Radius": 0.092, "Segments": 32, "Rings": 20, "Shading": "Smooth", "DualSided": False}},
                ],
                "children": [
                    {
                        "slot": {"key": "imp_3d_meshes_orb", "name": "OrbitMesh"},
                        "components": [
                            {"key": "imp_mesh_orbit", "type": T_TORUS_MESH, "fields": {"MajorRadius": 0.102, "MinorRadius": 0.0024, "MajorSegments": 48, "MinorSegments": 10}},
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "imp_3d_mats", "name": "Materials"},
                "components": [
                    {"key": "imp_mat_base", "type": T_PBS, "fields": {"AlbedoColor": [0.10, 0.13, 0.20, 0.72], "BlendMode": "Alpha", "Smoothness": 0.72, "Metallic": 0.22, "RenderQueue": 2990}},
                    {
                        "key": "imp_mat_guide",
                        "type": T_FRESNEL_MAT,
                        "fields": {
                            "Exponent": 2.6,
                            "NearColor": [0.38, 0.82, 0.98, 0.04],
                            "FarColor": [0.38, 0.82, 0.98, 0.58],
                            "BlendMode": "Alpha",
                            "Sidedness": "Front",
                            "ZWrite": "Off",
                            "RenderQueue": 3008,
                        },
                    },
                    {"key": "imp_mat_orbit", "type": T_UNLIT_MAT, "fields": {"TintColor": [0.38, 0.82, 0.98, 0.65], "BlendMode": "Alpha", "Sidedness": "Front", "RenderQueue": 3006}},
                ],
                "children": [
                    {
                        "slot": {"key": "imp_3d_mats_ring", "name": "RingMat"},
                        "components": [
                            {"key": "imp_mat_ring", "type": T_PBS, "fields": {"AlbedoColor": [0.38, 0.82, 0.98, 0.90], "BlendMode": "Alpha", "EmissiveColor": [0.06, 0.14, 0.18, 1.0], "Smoothness": 0.82, "Metallic": 0.20, "RenderQueue": 2995}},
                        ],
                    },
                ],
            },
        ]
    )

    return {
        "slot": {"key": "pnl_tpl_fig_imp_dock", "name": "ImportDockTemplate"},
        "components": [
            {"key": "imp_or", "type": T_OBJ_ROOT},
            {"key": "imp_grab", "type": T_GRABBABLE, "fields": {"Scalable": True}},
            {"key": "imp_space", "type": T_DV_SPACE, "fields": {"SpaceName": "FigImp", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
        ],
        "children": [
            imp_assets,
            {
                "slot": {"key": "imp_state", "name": "State"},
                "components": [
                    {"key": "imp_chrid_dv", "type": t_dvv("string"), "fields": {"VariableName": "FigImp/ChrId", "Value": "", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "imp_has_id_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "imp_has_id_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:imp_chrid_dv.Value", "Reference": "", "Invert": True, "Target": "$member:imp_has_id_vf.Value"}},
                    {"key": "imp_pnl_ref_dr", "type": t_dr(SLOT_T), "fields": {"VariableName": "FigImp/PanelRoot", "TargetReference": "$member:imp_btn_close_trig.Target", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "imp_st_vf", "type": t_vf("int"), "initialFields": {"Value": 0}},
                    {"key": "imp_st_df", "type": t_df("int"), "fields": {"VariableName": "FigImp/StatusState", "TargetField": "$member:imp_st_vf.Value", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                ],
                "children": [
                    {
                        "slot": {"key": "imp_st_ok", "name": "IsOkState"},
                        "components": [
                            {"key": "imp_is_ok_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                            {"key": "imp_is_ok_eq", "type": t_eq_drv("int"), "fields": {"TargetValue": "$member:imp_st_vf.Value", "Reference": 1, "Target": "$member:imp_is_ok_vf.Value"}},
                        ],
                    },
                    {
                        "slot": {"key": "imp_st_err", "name": "IsErrState"},
                        "components": [
                            {"key": "imp_is_err_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                            {"key": "imp_is_err_eq", "type": t_eq_drv("int"), "fields": {"TargetValue": "$member:imp_st_vf.Value", "Reference": 2, "Target": "$member:imp_is_err_vf.Value"}},
                        ],
                    },
                    {
                        "slot": {"key": "imp_bind_name", "name": "BindName"},
                        "components": [
                            {"key": "imp_cname_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
                            {"key": "imp_cname_drv", "type": t_dvv_drv("string"), "fields": {"Target": "$member:imp_cname_vf.Value", "DefaultValue": ""}},
                            {"key": "imp_cname_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:imp_chrid_dv.Value"], "Text": "$member:imp_cname_drv.VariableName"}},
                            {"key": "imp_cname_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Name", "TargetField": "$member:imp_cname_fmt.Format"}},
                            {"key": "imp_cname_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:imp_has_id_vf.Value", "Target": "$member:imp_cname_gate.State", "WriteBack": False}},
                        ],
                        "children": [
                            {
                                "slot": {"key": "imp_bind_title", "name": "TitleFormat"},
                                "components": [
                                    {"key": "imp_title_fmt", "type": T_FMT, "fields": {"Format": "3Dインポート: {0}", "Sources": ["$member:imp_cname_vf.Value"], "Text": "$member:imp_title_lbl_txt.Content"}, "identityFields": ["Format"]},
                                ],
                            }
                        ],
                    },
                    {
                        "slot": {"key": "imp_bind_col", "name": "BindStatusColors"},
                        "components": [
                            {"key": "imp_col_ne_vf", "type": t_vf("colorX"), "initialFields": {"Value": STYLE["Hero.Cyan"]}},
                            {"key": "imp_col_ne_drv", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Hero.Green"], "FalseValue": STYLE["Hero.Cyan"], "TargetField": "$member:imp_col_ne_vf.Value"}},
                            {"key": "imp_col_ne_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:imp_is_ok_vf.Value", "Target": "$member:imp_col_ne_drv.State", "WriteBack": False}},
                        ],
                        "children": [
                            {
                                "slot": {"key": "imp_bind_col_fin", "name": "FinalColor"},
                                "components": [
                                    {"key": "imp_col_fin_vf", "type": t_vf("colorX"), "initialFields": {"Value": STYLE["Hero.Cyan"]}},
                                    {"key": "imp_col_fin_drv", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Hero.Red"], "FalseValue": STYLE["Hero.Cyan"], "TargetField": "$member:imp_col_fin_vf.Value"}},
                                    {"key": "imp_col_fin_fv", "type": t_val_copy("colorX"), "fields": {"Source": "$member:imp_col_ne_vf.Value", "Target": "$member:imp_col_fin_drv.FalseValue", "WriteBack": False}},
                                    {"key": "imp_col_fin_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:imp_is_err_vf.Value", "Target": "$member:imp_col_fin_drv.State", "WriteBack": False}},
                                ],
                                "children": [
                                    {"slot": {"key": "imp_col_t2", "name": "DriveRing"}, "components": [{"key": "imp_col_ring_cp", "type": t_val_copy("colorX"), "fields": {"Source": "$member:imp_col_fin_vf.Value", "Target": "$member:imp_mat_ring.AlbedoColor", "WriteBack": False}}]},
                                    {"slot": {"key": "imp_col_t3", "name": "DriveOrbit"}, "components": [{"key": "imp_col_orb_cp", "type": t_val_copy("colorX"), "fields": {"Source": "$member:imp_col_fin_vf.Value", "Target": "$member:imp_mat_orbit.TintColor", "WriteBack": False}}]},
                                    {"slot": {"key": "imp_col_t4", "name": "DriveGuide"}, "components": [{"key": "imp_col_gfar_cp", "type": t_val_copy("colorX"), "fields": {"Source": "$member:imp_col_fin_vf.Value", "Target": "$member:imp_mat_guide.FarColor", "WriteBack": False}}]},
                                ],
                            },
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "imp_stage", "name": "DockStage", "position": [0.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                "children": [
                    {
                        "slot": {"key": "imp_base_slot", "name": "DockBase", "position": [0.0, 0.007, 0.0]},
                        "components": [
                            {"key": "imp_base_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:imp_mesh_base", "Materials": ["$component:imp_mat_base"]}},
                            {"key": "imp_base_col", "type": T_CYL_COL, "fields": {"Radius": 0.095, "Height": 0.024, "Type": "NoCollision", "CharacterCollider": False}},
                        ],
                    },
                    {
                        "slot": {"key": "imp_ring_slot", "name": "DockRing", "position": [0.0, 0.009, 0.0]},
                        "components": [
                            {"key": "imp_ring_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:imp_mesh_ring", "Materials": ["$component:imp_mat_ring"]}},
                        ],
                    },
                    {
                        "slot": {"key": "imp_guide_vis", "name": "GuideVisual", "position": [0.0, 0.115, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                        "children": [
                            {
                                "slot": {"key": "imp_guide_sph", "name": "GuideSphere"},
                                "components": [
                                    {"key": "imp_guide_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:imp_mesh_guide_sph", "Materials": ["$component:imp_mat_guide"], "ShadowCastMode": "Off"}},
                                ],
                            },
                            {
                                "slot": {"key": "imp_orbit_1", "name": "OrbitRingA", "rotation": [0.173648, 0.0, 0.0, 0.984808]},
                                "components": [
                                    {"key": "imp_orbit_1_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:imp_mesh_orbit", "Materials": ["$component:imp_mat_orbit"], "ShadowCastMode": "Off"}},
                                ],
                            },
                            {
                                "slot": {"key": "imp_orbit_2", "name": "OrbitRingB", "rotation": [-0.173648, 0.0, 0.173648, 0.969846]},
                                "components": [
                                    {"key": "imp_orbit_2_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:imp_mesh_orbit", "Materials": ["$component:imp_mat_orbit"], "ShadowCastMode": "Off"}},
                                ],
                            },
                        ],
                    },
                    # Dedicated empty SnapZone: ONLY snapped TRPGFigureOrb items ever become children of this slot
                    {
                        "slot": {"key": "imp_snap_zone", "name": "SnapZone", "position": [0.0, 0.115, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                        "components": [
                            {
                                "key": "imp_snap_proxy_col",
                                "type": T_SPH_COL,
                                "initialFields": {"Radius": 0.115},
                                "fields": {"Type": "Trigger", "CharacterCollider": False},
                            },
                            {
                                "key": "imp_snap_target",
                                "type": T_SNAP_TARGET,
                                "fields": {
                                    "SnapperKeywordWhitelist": ["TRPGFigureOrb"],
                                    "Capacity": 1,
                                    "Mode": "CountAll",
                                    "DirectSnapOnly": False,
                                    "MaximumSnapDistance": 0.115,
                                    "MaximumAngleDeviation": 360.0,
                                    "AnimationTime": 0.15,
                                    "AutoSnap": True,
                                    "proxySphere": "$component:imp_snap_proxy_col",
                                },
                            },
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "imp_ui_canvas", "name": "ControlPanel", "position": [0.0, -0.052, -0.108], "rotation": [0.156434, 0.0, 0.0, 0.987688], "scale": [1.0, 1.0, 1.0]},
                "components": [
                    {"key": "imp_ui_canvas_c", "type": T_CANVAS, "fields": {"Size": [0.276, 0.044], "UnitScale": 1000.0, "PixelScale": 1.0, "AcceptRemoteTouch": True, "IgnoreTouchesFromBehind": True}},
                ],
                "children": [
                    {
                        "slot": {"key": "imp_ui_root", "name": "Root"},
                        "components": [
                            rect_comp("imp_ui_root_rect"),
                            {"key": "imp_ui_root_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 8, "PaddingBottom": 8, "PaddingLeft": 8, "PaddingRight": 8, "Spacing": 0, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                        ],
                        "children": [
                            *build_backdrop_nodes("figimp", "figimp_sprite_lg", [0.07, 0.08, 0.11, 0.96]),
                            {
                                "slot": {"key": "imp_ui_top", "name": "TopBar"},
                                "components": [
                                    rect_comp("imp_ui_top_rect"),
                                    layout_elem("imp_ui_top_le", MinHeight=28, PreferredHeight=28),
                                    {"key": "imp_ui_top_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 6, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                                ],
                                "children": [
                                    text_slot("imp_title_lbl", "Title", content="3Dインポート", size=13.5, color=STYLE["Hero.Cyan"], layout={"MinWidth": 120, "FlexibleWidth": 1.0}, clip=True),
                                    button_slot(
                                        "imp_btn_close",
                                        "BtnClose",
                                        "×",
                                        "figimp_sprite_sm",
                                        STYLE["Sub.Red"],
                                        text_color=STYLE["Hero.Red"],
                                        text_size=15.0,
                                        layout={"MinWidth": 28, "PreferredWidth": 28},
                                        extra_comps=[{"key": "imp_btn_close_trig", "type": T_BTN_TRIG, "fields": {"PressedTag": "Panel/Cmd.ImportClose", "ExcludeDisabled": False}}],
                                    ),
                                ],
                            },
                        ],
                    }
                ],
            },
        ],
    }


def build_templates_slot(
    group_editable: bool = True,
    chr_editable: bool = True,
    close_picker_key: str | None = None,
    include_chr_actions: bool = True,
) -> dict:
    return {
        "slot": {"key": "pnl_templates", "name": "Templates"},
        "components": [
            {"key": "pnl_tpl_world_blk", "type": T_DV_SPACE, "fields": {"SpaceName": "World", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
            {"key": "pnl_tpl_panel_blk", "type": T_DV_SPACE, "fields": {"SpaceName": "Panel", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
        ],
        "children": [
            build_tpl_group_row(editable=group_editable),
            build_tpl_chr_row(editable=chr_editable, close_picker_key=close_picker_key),
            build_tpl_stat_group_row(),
            build_tpl_stat_numeric("int", "int", 1, 10),
            build_tpl_stat_numeric("float", "float", 1.0, 10.0),
            build_tpl_stat_string("string", multiline=False),
            build_tpl_stat_string("text", multiline=True),
            build_tpl_stat_bool(),
            build_tpl_cmd_row(),
            build_tpl_chr_header(include_chr_actions=include_chr_actions),
            build_tpl_chr_memo(),
            build_tpl_variant_chip(),
            build_tpl_chr_standing(),
            build_tpl_hdr_pl_chip(),
            build_tpl_hdr_apl_chip(),
            build_tpl_fig_isolator(),
            build_tpl_fig_staging(),
            build_tpl_fig_mirror(),
            build_tpl_fig_booth(),
            build_tpl_fig_offset_editor(),
            build_tpl_fig_orb(),
            build_tpl_fig_imp_dock(),
            build_tpl_icon_crop_booth(),
            build_tpl_icon_crop_editor(),
        ],
    }
