#!/usr/bin/env python3
"""Generate content/token.json for TRPGCharacterToken (Acrylic Standee Linked Token)."""
from __future__ import annotations

from pathlib import Path
from uix_helpers import (
    SLOT_T,
    STYLE,
    T_BTN_TOGGLE,
    T_BTN_TRIG,
    T_CANVAS,
    T_DV_SPACE,
    T_FITTER,
    T_FMT,
    T_GRABBABLE,
    T_HLAYOUT,
    T_IMAGE,
    T_MULTI_BOOL,
    T_OBJ_ROOT,
    T_VLAYOUT,
    TEX_PROVIDER_T,
    build_backdrop_nodes,
    build_shared_assets,
    button_slot,
    icon_button_slot,
    layout_elem,
    rect_comp,
    t_bool_drv,
    t_btn_set,
    t_df,
    t_dr,
    t_drv,
    t_drv_drv,
    t_dvv_drv,
    t_eq_drv,
    t_rf,
    t_ruo,
    t_val_copy,
    t_vf,
    t_vuo,
    text_input_slot,
    text_slot,
    workspace_parent,
    write_manifest,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT_DIR / "content" / "token.json"

T_CYL_MESH = "[FrooxEngine]FrooxEngine.CylinderMesh"
T_CONE_MESH = "[FrooxEngine]FrooxEngine.ConeMesh"
T_TORUS_MESH = "[FrooxEngine]FrooxEngine.TorusMesh"
T_RING_MESH = "[FrooxEngine]FrooxEngine.RingMesh"
T_CIRCLE_MESH = "[FrooxEngine]FrooxEngine.CircleMesh"
T_BOX_MESH = "[FrooxEngine]FrooxEngine.BoxMesh"
T_QUAD_MESH = "[FrooxEngine]FrooxEngine.QuadMesh"
T_MESH_RENDERER = "[FrooxEngine]FrooxEngine.MeshRenderer"
T_UNLIT_MAT = "[FrooxEngine]FrooxEngine.UnlitMaterial"
T_PBS = "[FrooxEngine]FrooxEngine.PBS_Metallic"
T_CYL_COL = "[FrooxEngine]FrooxEngine.CylinderCollider"
T_BOX_COL = "[FrooxEngine]FrooxEngine.BoxCollider"
T_MESH_COL = "[FrooxEngine]FrooxEngine.MeshCollider"
T_BOX_ARRAY_MESH = "[FrooxEngine]FrooxEngine.BoxArrayMesh"
T_CAMERA = "[FrooxEngine]FrooxEngine.Camera"
T_LOOK_AT = "[FrooxEngine]FrooxEngine.LookAtUser"
T_STATIC_TEX = "[FrooxEngine]FrooxEngine.StaticTexture2D"
T_ASSET_LOADER_TEX2D = "[FrooxEngine]FrooxEngine.AssetLoader<[FrooxEngine]FrooxEngine.Texture2D>"
T_ITEX_META = "[FrooxEngine]FrooxEngine.ITexture2DAssetMetadata"
USER_T = "[FrooxEngine]FrooxEngine.User"
SYNC_ARRAY_F3_T = "[FrooxEngine]FrooxEngine.SyncArray<float3>"
T_REF_EQ_TEX = f"[FrooxEngine]FrooxEngine.ReferenceEqualityDriver<{TEX_PROVIDER_T}>"
T_BOOL_REF_DRV_TEX = f"[FrooxEngine]FrooxEngine.BooleanReferenceDriver<{TEX_PROVIDER_T}>"
T_REF_MULTI_TEX = f"[FrooxEngine]FrooxEngine.ReferenceMultiDriver<{TEX_PROVIDER_T}>"
T_TEX_SIZE_DRV = "[FrooxEngine]FrooxEngine.TextureSizeDriver"
T_VAL_MULTI_BOOL = "[FrooxEngine]FrooxEngine.ValueMultiDriver<bool>"
T_VAL_MULTI_F2 = "[FrooxEngine]FrooxEngine.ValueMultiDriver<float2>"
T_VAL_MULTI_F3 = "[FrooxEngine]FrooxEngine.ValueMultiDriver<float3>"
T_VAL_MULTI_FQ = "[FrooxEngine]FrooxEngine.ValueMultiDriver<floatQ>"
T_VAL_MULTI_COL = "[FrooxEngine]FrooxEngine.ValueMultiDriver<colorX>"
T_VAL_COPY_BOOL = t_val_copy("bool")

TOKEN_ASSETS = {
    "icon_settings": {"kind": "texture", "source": "../assets/icons/settings.png"},
}


def _stat_bar_node(slot_key: str, name: str, prefix: str, bar_color: list[float], label_txt: str) -> dict:
    """Compact horizontal HP/MP gauge bar row for Overhead HUD (with optional GM-only tag)."""
    return {
        "slot": {"key": slot_key, "name": name},
        "components": [
            rect_comp(f"{prefix}_rect"),
            layout_elem(f"{prefix}_le", MinHeight=24, PreferredHeight=24),
            {"key": f"{prefix}_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:tok_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.10, 0.11, 0.15, 0.94], "InteractionTarget": False}},
        ],
        "children": [
            {
                "slot": {"key": f"{prefix}_fill", "name": "BarFill"},
                "components": [
                    rect_comp(f"{prefix}_fill_rect", AnchorMin=[0.0, 0.0], AnchorMax=[1.0, 1.0], OffsetMin=[2, 2], OffsetMax=[-2, -2]),
                    {"key": f"{prefix}_fill_img", "type": T_IMAGE, "fields": {"Sprite": "$component:tok_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": bar_color, "InteractionTarget": False}},
                    {"key": f"{prefix}_fill_drv", "type": T_VAL_MULTI_F2, "fields": {"Value": [1.0, 1.0], "Drives": [f"$member:{prefix}_fill_rect.AnchorMax"]}},
                ],
            },
            {
                "slot": {"key": f"{prefix}_overlay", "name": "Overlay"},
                "components": [
                    rect_comp(f"{prefix}_ov_rect", OffsetMin=[5, 2], OffsetMax=[-5, -2]),
                    {"key": f"{prefix}_ov_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 3, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                ],
                "children": [
                    {
                        "slot": {"key": f"{prefix}_bgm", "name": "BadgeGM"},
                        "components": [
                            rect_comp(f"{prefix}_bgm_rect"),
                            layout_elem(f"{prefix}_bgm_le", MinWidth=24, PreferredWidth=24),
                            {"key": f"{prefix}_bgm_img", "type": T_IMAGE, "fields": {"Sprite": "$component:tok_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Purple"], "InteractionTarget": False}},
                        ],
                        "children": [text_slot(f"{prefix}_bgm_lbl", "Label", content="GM", size=10.0, color=STYLE["Hero.Purple"], h_align="Center")],
                    },
                    text_slot(f"{prefix}_lbl", "Label", content=label_txt, size=13.5, color=STYLE["Neutrals.Light"], layout={"MinWidth": 32, "FlexibleWidth": 0.6}, clip=True),
                    text_slot(f"{prefix}_val", "Value", content="0", size=14.5, color=[1.0, 1.0, 1.0, 1.0], h_align="Right", layout={"MinWidth": 44, "FlexibleWidth": 1.0}, clip=True),
                ],
            },
        ],
    }


def build_manifest() -> dict:
    # Shared UIX assets (drop unused RoundedSpriteLg to keep spawned tokens lean) + 3D standee meshes/materials + gear icon
    assets_slot = build_shared_assets("tok")
    assets_slot["children"] = [c for c in assets_slot["children"] if c["slot"]["key"] != "tok_asset_sprite_lg"]
    assets_slot["children"].extend(
        [
            {
                "slot": {"key": "tok_asset_icon_settings", "name": "Tex_icon_settings"},
                "components": [
                    {"key": "tok_tex_icon_settings", "type": T_STATIC_TEX, "fields": {"URL": "$asset:icon_settings", "PreferredProfile": "sRGB", "MipMaps": True}}
                ],
            },
            {
                "slot": {"key": "tok_3d_meshes", "name": "Meshes"},
                "components": [
                    {"key": "tok_mesh_base", "type": T_CYL_MESH, "fields": {"Radius": 0.095, "Height": 0.012, "Sides": 48, "FlatShading": False}},
                    {"key": "tok_mesh_ring", "type": T_TORUS_MESH, "fields": {"MajorRadius": 0.096, "MinorRadius": 0.0045, "MajorSegments": 48, "MinorSegments": 12}},
                    {"key": "tok_mesh_status_ring", "type": T_RING_MESH, "fields": {"Segments": 48, "Arc": 360.0, "InnerRadius": 0.064, "OuterRadius": 0.085, "Rotation": [0.7071068, 0.0, 0.0, 0.7071068]}},
                    {"key": "tok_mesh_turn_circle", "type": T_CIRCLE_MESH, "fields": {"Segments": 48, "Arc": 360.0, "Radius": 0.057, "Rotation": [0.7071068, 0.0, 0.0, 0.7071068]}},
                    {"key": "tok_mesh_front_marker", "type": T_CONE_MESH, "fields": {"Height": 0.022, "RadiusBase": 0.016, "RadiusTop": 0.0, "Sides": 16, "Caps": True, "FlatShading": False}},
                    {"key": "tok_mesh_frame", "type": T_BOX_MESH, "fields": {"Size": [0.164, 0.164, 0.004]}},
                    {"key": "tok_mesh_art", "type": T_QUAD_MESH, "fields": {"DualSided": False}, "initialFields": {"Size": [0.152, 0.152]}},
                ],
                "children": [
                    {
                        "slot": {"key": "tok_3d_mesh_art_bg", "name": "ArtBgMesh"},
                        "components": [
                            {"key": "tok_mesh_art_bg", "type": T_QUAD_MESH, "fields": {"Size": [0.148, 0.148], "DualSided": False}},
                        ],
                    },
                    {
                        "slot": {"key": "tok_3d_shape_mesh", "name": "ShapeColliderMesh"},
                        "components": [
                            {"key": "tok_mesh_art_shape", "type": T_BOX_ARRAY_MESH},
                        ],
                    },
                    {
                        "slot": {"key": "tok_3d_probe_assets", "name": "ProbeAssets"},
                        "components": [
                            {"key": "tok_mesh_probe", "type": T_QUAD_MESH, "fields": {"Size": [0.004, 0.004], "DualSided": True}},
                            {
                                "key": "tok_mat_probe",
                                "type": T_UNLIT_MAT,
                                "fields": {"TintColor": [1.0, 1.0, 1.0, 1.0], "BlendMode": "Cutout", "AlphaCutoff": 0.08, "Sidedness": "Double", "ZWrite": "On"},
                            },
                            {
                                "key": "tok_tex_probe",
                                "type": T_STATIC_TEX,
                                "fields": {
                                    "Readable": True,
                                    "MipMaps": False,
                                    "Uncompressed": True,
                                    "FilterMode": "Point",
                                    "MaxSize": 64,
                                    "PreferredProfile": "sRGB",
                                },
                            },
                            {
                                "key": "tok_tex_probe_loader",
                                "type": T_ASSET_LOADER_TEX2D,
                                "fields": {"Asset": "$component:tok_tex_probe"},
                            },
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "tok_3d_mats", "name": "Materials"},
                "components": [
                    {
                        "key": "tok_mat_base_pub",
                        "type": T_PBS,
                        "fields": {"AlbedoColor": [0.10, 0.13, 0.20, 0.45], "BlendMode": "Alpha", "Smoothness": 0.72, "Metallic": 0.20, "RenderQueue": 2990},
                    },
                    {
                        "key": "tok_mat_base_hid",
                        "type": T_UNLIT_MAT,
                        "fields": {"TintColor": [0.34, 0.82, 0.56, 0.36], "BlendMode": "Alpha", "Sidedness": "Double", "RenderQueue": 2990},
                    },
                    {
                        "key": "tok_mat_ring",
                        "type": T_PBS,
                        "fields": {"AlbedoColor": [0.38, 0.82, 0.98, 0.75], "BlendMode": "Alpha", "EmissiveColor": [0.04, 0.04, 0.05, 1.0], "Smoothness": 0.80, "Metallic": 0.20, "RenderQueue": 2995},
                    },
                    {
                        "key": "tok_mat_turn_circle",
                        "type": T_UNLIT_MAT,
                        "fields": {"TintColor": [0.24, 0.62, 1.0, 0.50], "BlendMode": "Alpha", "Sidedness": "Double", "RenderQueue": 2992},
                    },
                    {
                        "key": "tok_mat_status_ring",
                        "type": T_UNLIT_MAT,
                        "fields": {"TintColor": [1.0, 1.0, 1.0, 0.50], "BlendMode": "Alpha", "Sidedness": "Double", "RenderQueue": 2993},
                    },
                    {
                        "key": "tok_mat_front_marker",
                        "type": T_UNLIT_MAT,
                        "initialFields": {"TintColor": [0.34, 0.38, 0.46, 1.0]},
                        "fields": {"BlendMode": "Alpha", "Sidedness": "Front", "ZWrite": "On", "RenderQueue": 2997},
                    },
                    {
                        "key": "tok_mat_frame",
                        "type": T_UNLIT_MAT,
                        "fields": {"TintColor": STYLE["Hero.Cyan"], "BlendMode": "Alpha", "Sidedness": "Front", "RenderQueue": 2998},
                    },
                    {
                        "key": "tok_mat_art_bg",
                        "type": T_UNLIT_MAT,
                        "fields": {"TintColor": [0.09, 0.10, 0.14, 0.96], "BlendMode": "Alpha", "Sidedness": "Front", "RenderQueue": 2999, "OffsetFactor": -1.0, "OffsetUnits": -10.0},
                    },
                    {
                        "key": "tok_mat_art",
                        "type": T_UNLIT_MAT,
                        "fields": {"TintColor": [1.0, 1.0, 1.0, 1.0], "BlendMode": "Alpha", "Sidedness": "Front", "RenderQueue": -1, "OffsetFactor": -2.0, "OffsetUnits": -20.0},
                    },
                ],
            },
        ]
    )

    def _stat_gm_gate_comps(p: str, badge_slot_key: str | None = None) -> list[dict]:
        """Fail-closed per-stat + parent-StatGroup IsGMOnly live gating (0-RTT sync)."""
        comps: list[dict] = [
            {"key": f"{p}_sg_id_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
            {"key": f"{p}_sg_has_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
            {"key": f"{p}_sg_has_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": f"$member:{p}_sg_id_vf.Value", "Reference": "", "Invert": True, "Target": f"$member:{p}_sg_has_vf.Value"}},
            {"key": f"{p}_self_gm_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
            {"key": f"{p}_self_gm_drv", "type": t_dvv_drv("bool"), "fields": {"Target": f"$member:{p}_self_gm_vf.Value", "DefaultValue": True}},
            {"key": f"{p}_self_gm_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": [f"$member:{p}_id_vf.Value"], "Text": f"$member:{p}_self_gm_drv.VariableName"}},
            {"key": f"{p}_self_gm_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.IsGMOnly", "TargetField": f"$member:{p}_self_gm_fmt.Format"}},
            {"key": f"{p}_self_gm_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_has_vf.Value", "Target": f"$member:{p}_self_gm_gate.State", "WriteBack": False}},
            {"key": f"{p}_sg_gm_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
            {"key": f"{p}_sg_gm_drv", "type": t_dvv_drv("bool"), "fields": {"Target": f"$member:{p}_sg_gm_vf.Value", "DefaultValue": True}},
            {"key": f"{p}_sg_gm_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": [f"$member:{p}_sg_id_vf.Value"], "Text": f"$member:{p}_sg_gm_drv.VariableName"}},
            {"key": f"{p}_sg_gm_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.IsGMOnly", "TargetField": f"$member:{p}_sg_gm_fmt.Format"}},
            {"key": f"{p}_sg_gm_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_sg_has_vf.Value", "Target": f"$member:{p}_sg_gm_gate.State", "WriteBack": False}},
            {"key": f"{p}_is_gm_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
            {
                "key": f"{p}_is_gm_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "Any",
                    "Target": f"$member:{p}_is_gm_vf.Value",
                    "Conditions": [{"Field": f"$member:{p}_self_gm_vf.Value"}, {"Field": f"$member:{p}_sg_gm_vf.Value"}],
                },
            },
            {"key": f"{p}_gm_ok_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
            {
                "key": f"{p}_gm_ok_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "Any",
                    "Target": f"$member:{p}_gm_ok_vf.Value",
                    "Conditions": [{"Field": f"$member:{p}_is_gm_vf.Value", "Invert": True}, {"Field": "$member:tok_local_isgm_vf.Value"}],
                },
            },
            {"key": f"{p}_can_view_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
            {
                "key": f"{p}_can_view_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "All",
                    "Target": f"$member:{p}_can_view_vf.Value",
                    "Conditions": [{"Field": f"$member:{p}_has_vf.Value"}, {"Field": f"$member:{p}_gm_ok_vf.Value"}],
                },
            },
        ]
        if badge_slot_key is not None:
            comps.append(
                {
                    "key": f"{p}_gm_badge_cp",
                    "type": T_VAL_COPY_BOOL,
                    "fields": {"Source": f"$member:{p}_is_gm_vf.Value", "Target": f"$slot-member:{badge_slot_key}.IsActive", "WriteBack": False},
                }
            )
        return comps

    # Core State + DynamicVariable bindings (dedicated sub-slots for clean identity)
    def _stat_bind_slot(slot_k: str, nm: str, p: str, default_name: str, val_slot_key: str) -> dict:
        return {
            "slot": {"key": slot_k, "name": nm},
            "components": [
                {"key": f"{p}_name_vf", "type": t_vf("string"), "initialFields": {"Value": default_name}},
                {"key": f"{p}_name_df", "type": t_df("string"), "fields": {"VariableName": f"Token/{nm}Name", "TargetField": f"$member:{p}_name_vf.Value", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                {"key": f"{p}_id_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
                {"key": f"{p}_slot_rf", "type": t_rf(SLOT_T)},
                {"key": f"{p}_isflt_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                {"key": f"{p}_has_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                {"key": f"{p}_has_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": f"$member:{p}_id_vf.Value", "Reference": "", "Invert": True, "Target": f"$member:{p}_has_vf.Value"}},
                *_stat_gm_gate_comps(p, badge_slot_key=f"{val_slot_key}_bgm"),
                {"key": f"{p}_bar_vis", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_can_view_vf.Value", "Target": f"$slot-member:{val_slot_key}.IsActive", "WriteBack": False}},
                {"key": f"{p}_cfg_vis", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_can_view_vf.Value", "Target": f"$slot-member:{p}_cfg_row.IsActive", "WriteBack": False}},
                # Read live int/float/max/showmax/valuetext from World/TRPG.Chr.ById.<statId>.*
                {"key": f"{p}_ival_vf", "type": t_vf("int"), "initialFields": {"Value": 0}},
                {"key": f"{p}_ival_drv", "type": t_dvv_drv("int"), "fields": {"Target": f"$member:{p}_ival_vf.Value", "DefaultValue": 0}},
                {"key": f"{p}_ival_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": [f"$member:{p}_id_vf.Value"], "Text": f"$member:{p}_ival_drv.VariableName"}},
                {"key": f"{p}_ival_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Value", "TargetField": f"$member:{p}_ival_fmt.Format"}},
                {"key": f"{p}_ival_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_has_vf.Value", "Target": f"$member:{p}_ival_gate.State", "WriteBack": False}},
                {"key": f"{p}_imax_vf", "type": t_vf("int"), "initialFields": {"Value": 0}},
                {"key": f"{p}_imax_drv", "type": t_dvv_drv("int"), "fields": {"Target": f"$member:{p}_imax_vf.Value", "DefaultValue": 0}},
                {"key": f"{p}_imax_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": [f"$member:{p}_id_vf.Value"], "Text": f"$member:{p}_imax_drv.VariableName"}},
                {"key": f"{p}_imax_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Max", "TargetField": f"$member:{p}_imax_fmt.Format"}},
                {"key": f"{p}_imax_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_has_vf.Value", "Target": f"$member:{p}_imax_gate.State", "WriteBack": False}},
                {"key": f"{p}_fval_vf", "type": t_vf("float"), "initialFields": {"Value": 0.0}},
                {"key": f"{p}_fval_drv", "type": t_dvv_drv("float"), "fields": {"Target": f"$member:{p}_fval_vf.Value", "DefaultValue": 0.0}},
                {"key": f"{p}_fval_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": [f"$member:{p}_id_vf.Value"], "Text": f"$member:{p}_fval_drv.VariableName"}},
                {"key": f"{p}_fval_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Value", "TargetField": f"$member:{p}_fval_fmt.Format"}},
                {"key": f"{p}_fval_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_has_vf.Value", "Target": f"$member:{p}_fval_gate.State", "WriteBack": False}},
                {"key": f"{p}_fmax_vf", "type": t_vf("float"), "initialFields": {"Value": 0.0}},
                {"key": f"{p}_fmax_drv", "type": t_dvv_drv("float"), "fields": {"Target": f"$member:{p}_fmax_vf.Value", "DefaultValue": 0.0}},
                {"key": f"{p}_fmax_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": [f"$member:{p}_id_vf.Value"], "Text": f"$member:{p}_fmax_drv.VariableName"}},
                {"key": f"{p}_fmax_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Max", "TargetField": f"$member:{p}_fmax_fmt.Format"}},
                {"key": f"{p}_fmax_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_has_vf.Value", "Target": f"$member:{p}_fmax_gate.State", "WriteBack": False}},
                {"key": f"{p}_smax_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                {"key": f"{p}_smax_drv", "type": t_dvv_drv("bool"), "fields": {"Target": f"$member:{p}_smax_vf.Value", "DefaultValue": False}},
                {"key": f"{p}_smax_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": [f"$member:{p}_id_vf.Value"], "Text": f"$member:{p}_smax_drv.VariableName"}},
                {"key": f"{p}_smax_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.ShowMax", "TargetField": f"$member:{p}_smax_fmt.Format"}},
                {"key": f"{p}_smax_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_has_vf.Value", "Target": f"$member:{p}_smax_gate.State", "WriteBack": False}},
                {"key": f"{p}_vtxt_vf", "type": t_vf("string"), "initialFields": {"Value": "0"}},
                {"key": f"{p}_vtxt_drv", "type": t_dvv_drv("string"), "fields": {"Target": f"$member:{p}_vtxt_vf.Value", "DefaultValue": "0"}},
                {"key": f"{p}_vtxt_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": [f"$member:{p}_id_vf.Value"], "Text": f"$member:{p}_vtxt_drv.VariableName"}},
                {"key": f"{p}_vtxt_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.ValueText", "TargetField": f"$member:{p}_vtxt_fmt.Format"}},
                {"key": f"{p}_vtxt_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": f"$member:{p}_has_vf.Value", "Target": f"$member:{p}_vtxt_gate.State", "WriteBack": False}},
                # ValueText (already formatted as "{Value}/{Max}" when ShowMax=true) & Label display on HUD & Settings
                {"key": f"{p}_val_hud_cp", "type": t_val_copy("string"), "fields": {"Source": f"$member:{p}_vtxt_vf.Value", "Target": f"$member:{p}_bar_val_txt.Content", "WriteBack": False}},
                {"key": f"{p}_val_cfg_cp", "type": t_val_copy("string"), "fields": {"Source": f"$member:{p}_vtxt_vf.Value", "Target": f"$member:{p}_cfg_val_txt.Content", "WriteBack": False}},
                {"key": f"{p}_lbl_hud_cp", "type": t_val_copy("string"), "fields": {"Source": f"$member:{p}_name_vf.Value", "Target": f"$member:{p}_bar_lbl_txt.Content", "WriteBack": False}},
                {"key": f"{p}_lbl_cfg_cp", "type": t_val_copy("string"), "fields": {"Source": f"$member:{p}_name_vf.Value", "Target": f"$member:{p}_cfg_lbl_txt.Content", "WriteBack": False}},
                # Bidirectional name input binding in settings
                {"key": f"{p}_name_in_cp", "type": t_val_copy("string"), "fields": {"Source": f"$member:{p}_name_vf.Value", "Target": f"$member:{p}_cfg_name_in_txt.Content", "WriteBack": True}},
            ],
        }

    state_slot = {
        "slot": {"key": "tok_state", "name": "State"},
        "children": [
            {
                "slot": {"key": "tok_st_template", "name": "TemplateExport"},
                "components": [
                    {"key": "tok_is_tpl_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
                    {"key": "tok_is_tpl_df", "type": t_df("bool"), "fields": {"VariableName": "Token/IsTemplate", "TargetField": "$member:tok_is_tpl_vf.Value", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tok_tpl_ref", "type": t_drv(SLOT_T), "fields": {"VariableName": "World/TRPG.Token.Template", "Reference": "$slot:tok_root", "OverrideOnLink": False}},
                    {"key": "tok_tpl_vn_drv", "type": t_bool_drv("string"), "fields": {"TrueValue": "World/TRPG.Token.Template", "FalseValue": "", "TargetField": "$member:tok_tpl_ref.VariableName"}},
                    {"key": "tok_tpl_vn_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_is_tpl_vf.Value", "Target": "$member:tok_tpl_vn_drv.State", "WriteBack": False}},
                    # Delete button only active on spawned instances (never on template)
                    {"key": "tok_del_vis_drv", "type": t_bool_drv("bool"), "fields": {"TrueValue": False, "FalseValue": True, "TargetField": "$slot-member:tok_cfg_btn_del.IsActive"}},
                    {"key": "tok_del_vis_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_is_tpl_vf.Value", "Target": "$member:tok_del_vis_drv.State", "WriteBack": False}},
                ],
            },
            {
                "slot": {"key": "tok_st_core", "name": "CoreState"},
                "components": [
                    # World triggers
                    {"key": "tok_world_rev_vf", "type": t_vf("int"), "initialFields": {"Value": 0}},
                    {"key": "tok_world_rev_drv", "type": t_dvv_drv("int"), "fields": {"VariableName": "World/TRPG.Chr.Revision", "Target": "$member:tok_world_rev_vf.Value", "DefaultValue": 0}, "identityFields": ["VariableName"]},
                    {"key": "tok_list_rev_vf", "type": t_vf("int"), "initialFields": {"Value": 0}},
                    {"key": "tok_list_rev_drv", "type": t_dvv_drv("int"), "fields": {"VariableName": "World/TRPG.Chr.ListRevision", "Target": "$member:tok_list_rev_vf.Value", "DefaultValue": 0}, "identityFields": ["VariableName"]},
                    {"key": "tok_pl_rev_vf", "type": t_vf("int"), "initialFields": {"Value": 0}},
                    {"key": "tok_pl_rev_drv", "type": t_dvv_drv("int"), "fields": {"VariableName": "World/TRPG.LocalRolesRev", "Target": "$member:tok_pl_rev_vf.Value", "DefaultValue": 0}, "identityFields": ["VariableName"]},
                    {"key": "tok_local_isgm_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "tok_local_isgm_drv", "type": t_dvv_drv("bool"), "fields": {"VariableName": "World/TRPG.IsGM", "Target": "$member:tok_local_isgm_vf.Value", "DefaultValue": False}, "identityFields": ["VariableName"]},
                    # Linked character ID & resolved Slot
                    {"key": "tok_chr_id_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
                    {"key": "tok_chr_id_df", "type": t_df("string"), "fields": {"VariableName": "Token/ChrId", "TargetField": "$member:tok_chr_id_vf.Value", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tok_chr_slot_rf", "type": t_rf(SLOT_T)},
                    {"key": "tok_chr_slot_dr", "type": t_dr(SLOT_T), "fields": {"VariableName": "Token/ChrSlot", "TargetReference": "$member:tok_chr_slot_rf.Reference", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tok_null_slot_rf", "type": t_rf(SLOT_T)},
                    {"key": "tok_has_chr_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "tok_has_chr_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:tok_chr_id_vf.Value", "Reference": "", "Invert": True, "Target": "$member:tok_has_chr_vf.Value"}},
                    {"key": "tok_no_chr_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
                    {"key": "tok_no_chr_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:tok_chr_id_vf.Value", "Reference": "", "Invert": False, "Target": "$member:tok_no_chr_vf.Value"}},
                    # UI toggles (Billboard art rotation is driven by TokenCore StandeeRot for 4-view 90-deg snap + billboard; default OFF)
                    {"key": "tok_bb_art_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "tok_bb_art_df", "type": t_df("bool"), "fields": {"VariableName": "Token/BillboardArt", "TargetField": "$member:tok_bb_art_vf.Value", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tok_bb_btn_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Cyan"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": "$member:tok_cfg_btn_bb_btn.BaseColor"}},
                    {"key": "tok_bb_btn_tcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_bb_art_vf.Value", "Target": "$member:tok_bb_btn_tint.State", "WriteBack": False}},
                    {"key": "tok_bb_btn_lbl", "type": t_bool_drv("string"), "fields": {"TrueValue": "ビルボード: ON", "FalseValue": "ビルボード: OFF", "TargetField": "$member:tok_cfg_btn_bb_lbl_txt.Content"}},
                    {"key": "tok_bb_btn_lcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_bb_art_vf.Value", "Target": "$member:tok_bb_btn_lbl.State", "WriteBack": False}},
                    {"key": "tok_cfg_open_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {
                        "key": "tok_cfg_open_uov",
                        "type": t_vuo("bool"),
                        "fields": {"Default": False, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:tok_cfg_open_vf.Value"},
                    },
                    {"key": "tok_cfg_open_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_cfg_open_vf.Value", "Target": "$slot-member:tok_cfg_canvas.IsActive", "WriteBack": False}},
                    {"key": "tok_cfg_btn_tint", "type": t_bool_drv("colorX"), "fields": {"TrueValue": STYLE["Sub.Cyan"], "FalseValue": STYLE["Neutrals.Mid"], "TargetField": "$member:tok_hud_btn_cfg_btn.BaseColor"}},
                    {"key": "tok_cfg_btn_tcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_cfg_open_vf.Value", "Target": "$member:tok_cfg_btn_tint.State", "WriteBack": False}},
                    {"key": "tok_del_time_vf", "type": t_vf("double"), "initialFields": {"Value": 0.0}},
                    {
                        "key": "tok_del_time_uov",
                        "type": t_vuo("double"),
                        "fields": {"Default": 0.0, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:tok_del_time_vf.Value"},
                    },
                    # Character live bindings: Name (+ HideName masking), Color, Image, Visibility
                    {"key": "tok_raw_name_vf", "type": t_vf("string"), "initialFields": {"Value": "コマ見本"}},
                    {"key": "tok_name_drv", "type": t_dvv_drv("string"), "fields": {"Target": "$member:tok_raw_name_vf.Value", "DefaultValue": "コマ見本"}},
                    {"key": "tok_name_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_chr_id_vf.Value"], "Text": "$member:tok_name_drv.VariableName"}},
                    {"key": "tok_name_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Name", "TargetField": "$member:tok_name_fmt.Format"}},
                    {"key": "tok_name_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_has_chr_vf.Value", "Target": "$member:tok_name_gate.State", "WriteBack": False}},
                    {"key": "tok_hn_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "tok_hn_drv", "type": t_dvv_drv("bool"), "fields": {"Target": "$member:tok_hn_vf.Value", "DefaultValue": False}},
                    {"key": "tok_hn_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_chr_id_vf.Value"], "Text": "$member:tok_hn_drv.VariableName"}},
                    {"key": "tok_hn_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.HideName", "TargetField": "$member:tok_hn_fmt.Format"}},
                    {"key": "tok_hn_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_has_chr_vf.Value", "Target": "$member:tok_hn_gate.State", "WriteBack": False}},
                    {"key": "tok_mask_name_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {
                        "key": "tok_mask_name_cond",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "All",
                            "Target": "$member:tok_mask_name_vf.Value",
                            "Conditions": [
                                {"Field": "$member:tok_has_chr_vf.Value"},
                                {"Field": "$member:tok_hn_vf.Value"},
                                {"Field": "$member:tok_local_isgm_vf.Value", "Invert": True},
                            ],
                        },
                    },
                    {"key": "tok_name_mask_drv", "type": t_bool_drv("string"), "fields": {"TrueValue": "???", "FalseValue": "コマ見本", "TargetField": "$member:tok_hud_name_txt.Content"}},
                    {"key": "tok_name_mask_fv", "type": t_val_copy("string"), "fields": {"Source": "$member:tok_raw_name_vf.Value", "Target": "$member:tok_name_mask_drv.FalseValue", "WriteBack": False}},
                    {"key": "tok_name_mask_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_mask_name_vf.Value", "Target": "$member:tok_name_mask_drv.State", "WriteBack": False}},
                    {
                        "key": "tok_badge_hn_cond",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "All",
                            "Target": "$slot-member:tok_hud_bhn.IsActive",
                            "Conditions": [
                                {"Field": "$member:tok_has_chr_vf.Value"},
                                {"Field": "$member:tok_hn_vf.Value"},
                                {"Field": "$member:tok_local_isgm_vf.Value"},
                            ],
                        },
                    },
                    {"key": "tok_chr_col_vf", "type": t_vf("colorX"), "initialFields": {"Value": STYLE["Hero.Cyan"]}},
                    {"key": "tok_col_drv", "type": t_dvv_drv("colorX"), "fields": {"Target": "$member:tok_chr_col_vf.Value", "DefaultValue": STYLE["Hero.Cyan"]}},
                    {"key": "tok_col_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_chr_id_vf.Value"], "Text": "$member:tok_col_drv.VariableName"}},
                    {"key": "tok_col_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Color", "TargetField": "$member:tok_col_fmt.Format"}},
                    {"key": "tok_col_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_has_chr_vf.Value", "Target": "$member:tok_col_gate.State", "WriteBack": False}},
                    # Visibility (fail-closed when HasChr; template/unlinked stays visible so it's never lost)
                    {"key": "tok_vis_vf", "type": t_vf("int"), "initialFields": {"Value": -1}},
                    {"key": "tok_vis_drv", "type": t_dvv_drv("int"), "fields": {"Target": "$member:tok_vis_vf.Value", "DefaultValue": -1}},
                    {"key": "tok_vis_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_chr_id_vf.Value"], "Text": "$member:tok_vis_drv.VariableName"}},
                    {"key": "tok_vis_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Visibility", "TargetField": "$member:tok_vis_fmt.Format"}},
                    {"key": "tok_vis_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_has_chr_vf.Value", "Target": "$member:tok_vis_gate.State", "WriteBack": False}},
                    {"key": "tok_is_pub_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "tok_eq_pub", "type": t_eq_drv("int"), "fields": {"TargetValue": "$member:tok_vis_vf.Value", "Reference": 0, "Target": "$member:tok_is_pub_vf.Value"}},
                    {"key": "tok_is_gmo_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "tok_eq_gmo", "type": t_eq_drv("int"), "fields": {"TargetValue": "$member:tok_vis_vf.Value", "Reference": 1, "Target": "$member:tok_is_gmo_vf.Value"}},
                    {"key": "tok_is_res_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "tok_eq_res", "type": t_eq_drv("int"), "fields": {"TargetValue": "$member:tok_vis_vf.Value", "Reference": 2, "Target": "$member:tok_is_res_vf.Value"}},
                    {"key": "tok_loc_ok_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {
                        "key": "tok_loc_ok_uov",
                        "type": t_vuo("bool"),
                        "fields": {"Default": False, "CreateOverrideOnWrite": True, "ClearOnUserLeave": True, "PersistentOverrides": False, "Target": "$member:tok_loc_ok_vf.Value"},
                    },
                    {"key": "tok_res_ok_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {
                        "key": "tok_res_ok_cond",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "All",
                            "Target": "$member:tok_res_ok_vf.Value",
                            "Conditions": [{"Field": "$member:tok_is_res_vf.Value"}, {"Field": "$member:tok_loc_ok_vf.Value"}],
                        },
                    },
                    # Visual.IsActive = NoChr || IsPublic || LocalIsGM || (IsRestricted && LocalAllowed)
                    {"key": "tok_vis_active_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
                    {
                        "key": "tok_visual_vis",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "Any",
                            "Target": "$member:tok_vis_active_vf.Value",
                            "Conditions": [
                                {"Field": "$member:tok_no_chr_vf.Value"},
                                {"Field": "$member:tok_is_pub_vf.Value"},
                                {"Field": "$member:tok_local_isgm_vf.Value"},
                                {"Field": "$member:tok_res_ok_vf.Value"},
                            ],
                        },
                    },
                    {"key": "tok_vis_active_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_vis_active_vf.Value", "Target": "$slot-member:tok_visual.IsActive", "WriteBack": False}},
                    # Hidden visual feedback for GM/AllowedPL: IsHidden = HasChr && !IsPublic -> translucent base!
                    {"key": "tok_is_hidden_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {
                        "key": "tok_is_hidden_cond",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "All",
                            "Target": "$member:tok_is_hidden_vf.Value",
                            "Conditions": [{"Field": "$member:tok_has_chr_vf.Value"}, {"Field": "$member:tok_is_pub_vf.Value", "Invert": True}],
                        },
                    },
                    {"key": "tok_base_pub_drv", "type": t_bool_drv("bool"), "fields": {"TrueValue": False, "FalseValue": True, "TargetField": "$slot-member:tok_base_pub.IsActive"}},
                    {"key": "tok_base_pub_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_is_hidden_vf.Value", "Target": "$member:tok_base_pub_drv.State", "WriteBack": False}},
                    {"key": "tok_base_hid_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_is_hidden_vf.Value", "Target": "$slot-member:tok_base_hid.IsActive", "WriteBack": False}},
                    {"key": "tok_art_bg_col_drv", "type": t_bool_drv("colorX"), "fields": {"TrueValue": [0.09, 0.10, 0.14, 0.40], "FalseValue": [0.09, 0.10, 0.14, 0.96], "TargetField": "$member:tok_mat_art_bg.TintColor"}},
                    {"key": "tok_art_bg_col_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_is_hidden_vf.Value", "Target": "$member:tok_art_bg_col_drv.State", "WriteBack": False}},
                    {"key": "tok_fmk_col_drv", "type": t_bool_drv("colorX"), "fields": {"TrueValue": [0.34, 0.38, 0.46, 0.45], "FalseValue": [0.34, 0.38, 0.46, 1.0], "TargetField": "$member:tok_mat_front_marker.TintColor"}},
                    {"key": "tok_fmk_col_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_is_hidden_vf.Value", "Target": "$member:tok_fmk_col_drv.State", "WriteBack": False}},
                    # Badges on HUD (GM限定 / PL限定)
                    {
                        "key": "tok_badge_gm_cond",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "All",
                            "Target": "$slot-member:tok_hud_bgm.IsActive",
                            "Conditions": [{"Field": "$member:tok_has_chr_vf.Value"}, {"Field": "$member:tok_is_gmo_vf.Value"}],
                        },
                    },
                    {
                        "key": "tok_badge_res_cond",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "All",
                            "Target": "$slot-member:tok_hud_bres.IsActive",
                            "Conditions": [{"Field": "$member:tok_has_chr_vf.Value"}, {"Field": "$member:tok_is_res_vf.Value"}],
                        },
                    },
                    # Multi-driver for TokenCore FrameColor output (AcrylicFrame + HUD accent bar; BaseRing is driven separately by GroupColor)
                    {
                        "key": "tok_frame_col_drv",
                        "type": T_VAL_MULTI_COL,
                        "fields": {
                            "Value": STYLE["Hero.Cyan"],
                            "Drives": ["$member:tok_mat_frame.TintColor", "$member:tok_hud_acc_img.Tint"],
                        },
                    },
                ],
            },
            {
                "slot": {"key": "tok_st_art", "name": "ArtState"},
                "components": [
                    # StandingImage (preferred, frameless any-aspect) with fallback to square Image (framed)
                    # Note: tok_active_tex_md drives front-reference size/probe/meta (synced); visual tok_mat_art.Texture is driven client-locally by TokenCore via tok_view_tex_md
                    {"key": "tok_tex_sel_drv", "type": T_BOOL_REF_DRV_TEX, "fields": {"TargetReference": "$member:tok_active_tex_md.Reference"}},
                    {
                        "key": "tok_active_tex_md",
                        "type": T_REF_MULTI_TEX,
                        "fields": {
                            "Drives": [
                                "$member:tok_std_size_drv.Texture",
                                "$member:tok_mat_probe.Texture",
                                "$member:tok_std_meta.Texture",
                            ]
                        },
                    },
                    {"key": "tok_std_meta", "type": T_ITEX_META},
                    {"key": "tok_std_msz_vf", "type": t_vf("int2"), "initialFields": {"Value": [-1, -1]}},
                    {"key": "tok_std_msz_cp", "type": t_val_copy("int2"), "fields": {"Source": "$member:tok_std_meta.Size", "Target": "$member:tok_std_msz_vf.Value", "WriteBack": False}},
                    {"key": "tok_img_drv", "type": t_drv_drv(TEX_PROVIDER_T), "fields": {"Target": "$member:tok_tex_sel_drv.FalseTarget"}},
                    {"key": "tok_img_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_eff_icon_id_vf.Value"], "Text": "$member:tok_img_drv.VariableName"}},
                    {"key": "tok_img_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Image", "TargetField": "$member:tok_img_fmt.Format"}},
                    {"key": "tok_img_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_eff_icon_has_vf.Value", "Target": "$member:tok_img_gate.State", "WriteBack": False}},
                    {"key": "tok_std_drv", "type": t_drv_drv(TEX_PROVIDER_T), "fields": {"Target": "$member:tok_tex_sel_drv.TrueTarget"}},
                    {"key": "tok_std_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_eff_std_id_vf.Value"], "Text": "$member:tok_std_drv.VariableName"}},
                    {"key": "tok_std_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.StandingImage", "TargetField": "$member:tok_std_fmt.Format"}},
                    {"key": "tok_std_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_eff_std_has_vf.Value", "Target": "$member:tok_std_gate.State", "WriteBack": False}},
                    {"key": "tok_has_std_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "tok_has_std_eq", "type": T_REF_EQ_TEX, "fields": {"TargetReference": "$member:tok_tex_sel_drv.TrueTarget", "Target": "$member:tok_has_std_vf.Value", "Invert": True}},
                    {"key": "tok_use_std_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {
                        "key": "tok_use_std_cond",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "All",
                            "Target": "$member:tok_use_std_vf.Value",
                            "Conditions": [{"Field": "$member:tok_has_chr_vf.Value"}, {"Field": "$member:tok_has_std_vf.Value"}],
                        },
                    },
                    {"key": "tok_tex_sel_st", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_use_std_vf.Value", "Target": "$member:tok_tex_sel_drv.State", "WriteBack": False}},
                    # Hide AcrylicFrame & ArtBg when StandingImage is active; show them for square Icon fallback
                    {"key": "tok_show_frame_vf", "type": t_vf("bool"), "initialFields": {"Value": True}},
                    {"key": "tok_show_frame_drv", "type": t_bool_drv("bool"), "fields": {"TrueValue": False, "FalseValue": True, "TargetField": "$member:tok_show_frame_vf.Value"}},
                    {"key": "tok_show_frame_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_use_std_vf.Value", "Target": "$member:tok_show_frame_drv.State", "WriteBack": False}},
                    {
                        "key": "tok_frame_vis_md",
                        "type": T_VAL_MULTI_BOOL,
                        "fields": {
                            "Value": True,
                            "Drives": ["$slot-member:tok_frame_slot.IsActive", "$slot-member:tok_art_bg_f.IsActive", "$slot-member:tok_art_bg_b.IsActive"],
                        },
                    },
                    {"key": "tok_frame_vis_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_show_frame_vf.Value", "Target": "$member:tok_frame_vis_md.Value", "WriteBack": False}},
                    # Measure standing image aspect ratio (target height 0.28m, clamped max width/height 0.28m)
                    {"key": "tok_std_size_vf", "type": t_vf("float2"), "initialFields": {"Value": [0.152, 0.28]}},
                    {
                        "key": "tok_std_size_drv",
                        "type": T_TEX_SIZE_DRV,
                        "fields": {
                            "Target": "$member:tok_std_size_vf.Value",
                            "DriveMode": "UnitHeight",
                            "Premultiply": [1.0, 1.0],
                            "Ratio": [0.28, 0.28],
                            "MaxSize": [0.28, 0.28],
                        },
                    },
                    # Tighter Z separation (+/-0.5mm) for frameless standing art vs +/-2.4mm outside 4mm acrylic frame
                    {"key": "tok_art_f_pos_drv", "type": t_bool_drv("float3"), "fields": {"TrueValue": [0.0, 0.0, -0.0005], "FalseValue": [0.0, 0.0, -0.0024], "TargetField": "$slot-member:tok_art_front.Position"}},
                    {"key": "tok_art_f_pos_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_use_std_vf.Value", "Target": "$member:tok_art_f_pos_drv.State", "WriteBack": False}},
                    {"key": "tok_art_b_pos_drv", "type": t_bool_drv("float3"), "fields": {"TrueValue": [0.0, 0.0, 0.0005], "FalseValue": [0.0, 0.0, 0.0024], "TargetField": "$slot-member:tok_art_back.Position"}},
                    {"key": "tok_art_b_pos_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_use_std_vf.Value", "Target": "$member:tok_art_b_pos_drv.State", "WriteBack": False}},
                ],
                "children": [
                    *[
                        {
                            "slot": {"key": f"tok_st_art_{tag}", "name": f"Standing{nm}"},
                            "components": [
                                {"key": f"tok_std_{tag}_rf", "type": t_rf(TEX_PROVIDER_T)},
                                {"key": f"tok_std_{tag}_meta", "type": T_ITEX_META},
                                {
                                    "key": f"tok_std_{tag}_md",
                                    "type": T_REF_MULTI_TEX,
                                    "fields": {"Drives": [f"$member:tok_std_{tag}_rf.Reference", f"$member:tok_std_{tag}_meta.Texture"]},
                                },
                                {"key": f"tok_std_{tag}_drv", "type": t_drv_drv(TEX_PROVIDER_T), "fields": {"Target": f"$member:tok_std_{tag}_md.Reference"}},
                                {"key": f"tok_std_{tag}_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_eff_std_id_vf.Value"], "Text": f"$member:tok_std_{tag}_drv.VariableName"}},
                                {"key": f"tok_std_{tag}_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": f"World/TRPG.Chr.ById.{{0}}.StandingImage{nm}", "TargetField": f"$member:tok_std_{tag}_fmt.Format"}},
                                {"key": f"tok_std_{tag}_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_eff_std_has_vf.Value", "Target": f"$member:tok_std_{tag}_gate.State", "WriteBack": False}},
                            ],
                        }
                        for tag, nm in [("b", "Back"), ("l", "Left"), ("r", "Right")]
                    ],
                    {
                        "slot": {"key": "tok_st_view", "name": "MultiViewState"},
                        "components": [
                            {"key": "tok_look_rot_vf", "type": t_vf("floatQ"), "initialFields": {"Value": [0.0, 0.0, 0.0, 1.0]}},
                            {"key": "tok_look_rot_cp", "type": t_val_copy("floatQ"), "fields": {"Source": "$slot-member:tok_standee_look_ref.Rotation", "Target": "$member:tok_look_rot_vf.Value", "WriteBack": False}},
                            {
                                "key": "tok_standee_rot_drv",
                                "type": T_VAL_MULTI_FQ,
                                "initialFields": {"Value": [0.0, 0.0, 0.0, 1.0]},
                                "fields": {"Drives": ["$slot-member:tok_standee_pivot.Rotation"]},
                            },
                            {
                                "key": "tok_view_tex_md",
                                "type": T_REF_MULTI_TEX,
                                "fields": {"Drives": ["$member:tok_mat_art.Texture", "$member:tok_view_size_drv.Texture"]},
                            },
                            {"key": "tok_view_size_vf", "type": t_vf("float2"), "initialFields": {"Value": [0.152, 0.28]}},
                            {
                                "key": "tok_view_size_drv",
                                "type": T_TEX_SIZE_DRV,
                                "fields": {
                                    "Target": "$member:tok_view_size_vf.Value",
                                    "DriveMode": "UnitHeight",
                                    "Premultiply": [1.0, 1.0],
                                    "Ratio": [0.28, 0.28],
                                    "MaxSize": [0.28, 0.28],
                                },
                            },
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "tok_st_group", "name": "GroupColorState"},
                "components": [
                    {"key": "tok_grp_id_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
                    {"key": "tok_grp_has_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "tok_grp_has_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:tok_grp_id_vf.Value", "Reference": "", "Invert": True, "Target": "$member:tok_grp_has_vf.Value"}},
                    {"key": "tok_grp_col_vf", "type": t_vf("colorX"), "initialFields": {"Value": STYLE["Hero.Cyan"]}},
                    {"key": "tok_grp_col_drv", "type": t_dvv_drv("colorX"), "fields": {"Target": "$member:tok_grp_col_vf.Value", "DefaultValue": STYLE["Hero.Cyan"]}},
                    {"key": "tok_grp_col_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_grp_id_vf.Value"], "Text": "$member:tok_grp_col_drv.VariableName"}},
                    {"key": "tok_grp_col_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Color", "TargetField": "$member:tok_grp_col_fmt.Format"}},
                    {"key": "tok_grp_col_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_grp_has_vf.Value", "Target": "$member:tok_grp_col_gate.State", "WriteBack": False}},
                ],
            },
            {
                "slot": {"key": "tok_st_refresh", "name": "RefreshState"},
                "components": [
                    {"key": "tok_refresh_req_vf", "type": t_vf("int"), "initialFields": {"Value": 0}},
                ],
            },
            {
                "slot": {"key": "tok_st_hud", "name": "TokenHudState"},
                "components": [
                    {"key": "tok_hide_hud_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "tok_hide_hud_drv", "type": t_dvv_drv("bool"), "fields": {"Target": "$member:tok_hide_hud_vf.Value", "DefaultValue": False}},
                    {"key": "tok_hide_hud_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_chr_id_vf.Value"], "Text": "$member:tok_hide_hud_drv.VariableName"}},
                    {"key": "tok_hide_hud_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.HideTokenHud", "TargetField": "$member:tok_hide_hud_fmt.Format"}},
                    {"key": "tok_hide_hud_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_has_chr_vf.Value", "Target": "$member:tok_hide_hud_gate.State", "WriteBack": False}},
                    {
                        "key": "tok_show_hud_cond",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "Any",
                            "Target": "$slot-member:tok_overhead_pivot.IsActive",
                            "Conditions": [
                                {"Field": "$member:tok_no_chr_vf.Value"},
                                {"Field": "$member:tok_hide_hud_vf.Value", "Invert": True},
                            ],
                        },
                    },
                ],
            },
            {
                "slot": {"key": "tok_st_shape", "name": "ShapeColliderState"},
                "components": [
                    {"key": "tok_shape_built_tex_rf", "type": t_rf(TEX_PROVIDER_T)},
                    {"key": "tok_shape_ready_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "tok_shape_builder_rf", "type": t_rf(USER_T)},
                    {"key": "tok_shape_lock_t_vf", "type": t_vf("double"), "initialFields": {"Value": 0.0}},
                ],
                "children": [
                    {
                        "slot": {"key": "tok_st_shape_probe", "name": "ProbeState"},
                        "components": [
                            {"key": "tok_shape_probe_act_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                            {
                                "key": "tok_shape_probe_act_uov",
                                "type": t_vuo("bool"),
                                "fields": {
                                    "Default": False,
                                    "CreateOverrideOnWrite": True,
                                    "ClearOnUserLeave": True,
                                    "PersistentOverrides": False,
                                    "Target": "$member:tok_shape_probe_act_vf.Value",
                                },
                            },
                            {
                                "key": "tok_shape_probe_act_cp",
                                "type": T_VAL_COPY_BOOL,
                                "fields": {"Source": "$member:tok_shape_probe_act_vf.Value", "Target": "$slot-member:tok_probe_booth.IsActive", "WriteBack": False},
                            },
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_shape_fail", "name": "LocalFailState"},
                        "components": [
                            {"key": "tok_shape_fail_tex_rf", "type": t_rf(TEX_PROVIDER_T)},
                            {
                                "key": "tok_shape_fail_tex_uov",
                                "type": t_ruo(TEX_PROVIDER_T),
                                "fields": {
                                    "CreateOverrideOnWrite": True,
                                    "ClearOnUserLeave": True,
                                    "PersistentOverrides": False,
                                    "Target": "$member:tok_shape_fail_tex_rf.Reference",
                                },
                            },
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_shape_pts", "name": "PointsRef"},
                        "components": [
                            {"key": "tok_shape_pts_rf", "type": t_rf(SYNC_ARRAY_F3_T), "fields": {"Reference": "$member:tok_mesh_art_shape.Points"}},
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_shape_szs", "name": "SizesRef"},
                        "components": [
                            {"key": "tok_shape_szs_rf", "type": t_rf(SYNC_ARRAY_F3_T), "fields": {"Reference": "$member:tok_mesh_art_shape.Sizes"}},
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_shape_nulls", "name": "NullRefs"},
                        "components": [
                            {"key": "tok_shape_null_usr_rf", "type": t_rf(USER_T)},
                            {"key": "tok_shape_null_uri_vf", "type": t_vf("Uri")},
                            {"key": "tok_shape_null_tex_rf", "type": t_rf(TEX_PROVIDER_T)},
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "tok_st_variant", "name": "VariantAndTurnState"},
                "children": [
                    {
                        "slot": {"key": "tok_st_var_icon", "name": "EffIconId"},
                        "components": [
                            {"key": "tok_eff_icon_id_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
                            {"key": "tok_eff_icon_id_drv", "type": t_dvv_drv("string"), "fields": {"Target": "$member:tok_eff_icon_id_vf.Value", "DefaultValue": ""}},
                            {"key": "tok_eff_icon_id_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_chr_id_vf.Value"], "Text": "$member:tok_eff_icon_id_drv.VariableName"}},
                            {"key": "tok_eff_icon_id_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.EffIconId", "TargetField": "$member:tok_eff_icon_id_fmt.Format"}},
                            {"key": "tok_eff_icon_id_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_has_chr_vf.Value", "Target": "$member:tok_eff_icon_id_gate.State", "WriteBack": False}},
                            {"key": "tok_eff_icon_has_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                            {"key": "tok_eff_icon_has_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:tok_eff_icon_id_vf.Value", "Reference": "", "Invert": True, "Target": "$member:tok_eff_icon_has_vf.Value"}},
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_var_std", "name": "EffStandingId"},
                        "components": [
                            {"key": "tok_eff_std_id_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
                            {"key": "tok_eff_std_id_drv", "type": t_dvv_drv("string"), "fields": {"Target": "$member:tok_eff_std_id_vf.Value", "DefaultValue": ""}},
                            {"key": "tok_eff_std_id_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_chr_id_vf.Value"], "Text": "$member:tok_eff_std_id_drv.VariableName"}},
                            {"key": "tok_eff_std_id_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.EffStandingId", "TargetField": "$member:tok_eff_std_id_fmt.Format"}},
                            {"key": "tok_eff_std_id_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_has_chr_vf.Value", "Target": "$member:tok_eff_std_id_gate.State", "WriteBack": False}},
                            {"key": "tok_eff_std_has_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                            {"key": "tok_eff_std_has_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:tok_eff_std_id_vf.Value", "Reference": "", "Invert": True, "Target": "$member:tok_eff_std_has_vf.Value"}},
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_var_fig", "name": "EffFigureId"},
                        "components": [
                            {"key": "tok_eff_fig_id_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
                            {"key": "tok_eff_fig_id_drv", "type": t_dvv_drv("string"), "fields": {"Target": "$member:tok_eff_fig_id_vf.Value", "DefaultValue": ""}},
                            {"key": "tok_eff_fig_id_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_chr_id_vf.Value"], "Text": "$member:tok_eff_fig_id_drv.VariableName"}},
                            {"key": "tok_eff_fig_id_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.EffFigureId", "TargetField": "$member:tok_eff_fig_id_fmt.Format"}},
                            {"key": "tok_eff_fig_id_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_has_chr_vf.Value", "Target": "$member:tok_eff_fig_id_gate.State", "WriteBack": False}},
                            {"key": "tok_eff_fig_has_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                            {"key": "tok_eff_fig_has_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:tok_eff_fig_id_vf.Value", "Reference": "", "Invert": True, "Target": "$member:tok_eff_fig_has_vf.Value"}},
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_var_hsc", "name": "EffHasStateColor"},
                        "components": [
                            {"key": "tok_eff_has_scol_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                            {"key": "tok_eff_has_scol_drv", "type": t_dvv_drv("bool"), "fields": {"Target": "$member:tok_eff_has_scol_vf.Value", "DefaultValue": False}},
                            {"key": "tok_eff_has_scol_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_chr_id_vf.Value"], "Text": "$member:tok_eff_has_scol_drv.VariableName"}},
                            {"key": "tok_eff_has_scol_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.EffHasStateColor", "TargetField": "$member:tok_eff_has_scol_fmt.Format"}},
                            {"key": "tok_eff_has_scol_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_has_chr_vf.Value", "Target": "$member:tok_eff_has_scol_gate.State", "WriteBack": False}},
                            {"key": "tok_sring_vis_md", "type": T_VAL_MULTI_BOOL, "fields": {"Value": False, "Drives": ["$slot-member:tok_status_ring.IsActive"]}},
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_var_scol", "name": "EffStateColor"},
                        "components": [
                            {"key": "tok_eff_scol_vf", "type": t_vf("colorX"), "initialFields": {"Value": [1.0, 1.0, 1.0, 1.0]}},
                            {"key": "tok_eff_scol_drv", "type": t_dvv_drv("colorX"), "fields": {"Target": "$member:tok_eff_scol_vf.Value", "DefaultValue": [1.0, 1.0, 1.0, 1.0]}},
                            {"key": "tok_eff_scol_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_chr_id_vf.Value"], "Text": "$member:tok_eff_scol_drv.VariableName"}},
                            {"key": "tok_eff_scol_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.EffStateColor", "TargetField": "$member:tok_eff_scol_fmt.Format"}},
                            {"key": "tok_eff_scol_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_has_chr_vf.Value", "Target": "$member:tok_eff_scol_gate.State", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_turn", "name": "TurnState"},
                        "components": [
                            {"key": "tok_turn_st_vf", "type": t_vf("int"), "initialFields": {"Value": 0}},
                            {"key": "tok_turn_st_drv", "type": t_dvv_drv("int"), "fields": {"Target": "$member:tok_turn_st_vf.Value", "DefaultValue": 0}},
                            {"key": "tok_turn_st_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_chr_id_vf.Value"], "Text": "$member:tok_turn_st_drv.VariableName"}},
                            {"key": "tok_turn_st_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.TurnState", "TargetField": "$member:tok_turn_st_fmt.Format"}},
                            {"key": "tok_turn_st_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_has_chr_vf.Value", "Target": "$member:tok_turn_st_gate.State", "WriteBack": False}},
                            {"key": "tok_turn_badge_vis_md", "type": T_VAL_MULTI_BOOL, "fields": {"Value": False, "Drives": ["$slot-member:tok_hud_bact.IsActive"]}},
                        ],
                        "children": [
                            {
                                "slot": {"key": "tok_st_turn_vis", "name": "TurnCircleVis"},
                                "components": [
                                    {"key": "tok_tcirc_vis_md", "type": T_VAL_MULTI_BOOL, "fields": {"Value": False, "Drives": ["$slot-member:tok_turn_circle.IsActive"]}},
                                ],
                            },
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "tok_st_fig", "name": "FigureState"},
                "components": [
                    {"key": "tok_fig_has_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "tok_fig_h_vf", "type": t_vf("float"), "initialFields": {"Value": 0.28}},
                    {"key": "tok_fig_h_drv", "type": t_dvv_drv("float"), "fields": {"Target": "$member:tok_fig_h_vf.Value", "DefaultValue": 0.28}},
                    {"key": "tok_fig_h_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_eff_fig_id_vf.Value"], "Text": "$member:tok_fig_h_drv.VariableName"}},
                    {"key": "tok_fig_h_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.FigureHeight", "TargetField": "$member:tok_fig_h_fmt.Format"}},
                    {"key": "tok_fig_h_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_eff_fig_has_vf.Value", "Target": "$member:tok_fig_h_gate.State", "WriteBack": False}},
                    {
                        "key": "tok_fig_standee_md",
                        "type": T_VAL_MULTI_BOOL,
                        "fields": {
                            "Value": True,
                            "Drives": ["$slot-member:tok_standee_pivot.IsActive", "$slot-member:tok_cfg_btn_bb.IsActive"],
                        },
                    },
                    # Show base front-direction marker (-Z) when BillboardArt is OFF or when 3D figure is active
                    {
                        "key": "tok_fmk_vis_cond",
                        "type": T_MULTI_BOOL,
                        "fields": {
                            "Mode": "Any",
                            "Target": "$slot-member:tok_front_marker.IsActive",
                            "Conditions": [
                                {"Field": "$member:tok_bb_art_vf.Value", "Invert": True},
                                {"Field": "$member:tok_fig_has_vf.Value"},
                            ],
                        },
                    },
                ],
                "children": [
                    {
                        "slot": {"key": "tok_st_fig_master", "name": "MasterFigureSlot"},
                        "components": [
                            {"key": "tok_fig_master_rf", "type": t_rf(SLOT_T)},
                            {"key": "tok_fig_master_drv", "type": t_drv_drv(SLOT_T), "fields": {"Target": "$member:tok_fig_master_rf.Reference"}},
                            {"key": "tok_fig_master_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_eff_fig_id_vf.Value"], "Text": "$member:tok_fig_master_drv.VariableName"}},
                            {"key": "tok_fig_master_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.FigureSlot", "TargetField": "$member:tok_fig_master_fmt.Format"}},
                            {"key": "tok_fig_master_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_eff_fig_has_vf.Value", "Target": "$member:tok_fig_master_gate.State", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_fig_mrev", "name": "MasterFigureRev"},
                        "components": [
                            {"key": "tok_fig_mrev_vf", "type": t_vf("int"), "initialFields": {"Value": 0}},
                            {"key": "tok_fig_mrev_drv", "type": t_dvv_drv("int"), "fields": {"Target": "$member:tok_fig_mrev_vf.Value", "DefaultValue": 0}},
                            {"key": "tok_fig_mrev_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_eff_fig_id_vf.Value"], "Text": "$member:tok_fig_mrev_drv.VariableName"}},
                            {"key": "tok_fig_mrev_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.FigureRev", "TargetField": "$member:tok_fig_mrev_fmt.Format"}},
                            {"key": "tok_fig_mrev_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_eff_fig_has_vf.Value", "Target": "$member:tok_fig_mrev_gate.State", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_fig_bsz", "name": "MasterFigureBoxSize"},
                        "components": [
                            {"key": "tok_fig_bsz_drv", "type": t_dvv_drv("float3"), "fields": {"Target": "$member:tok_fig_col.Size", "DefaultValue": [0.16, 0.28, 0.16]}},
                            {"key": "tok_fig_bsz_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_eff_fig_id_vf.Value"], "Text": "$member:tok_fig_bsz_drv.VariableName"}},
                            {"key": "tok_fig_bsz_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.FigureBoxSize", "TargetField": "$member:tok_fig_bsz_fmt.Format"}},
                            {"key": "tok_fig_bsz_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_eff_fig_has_vf.Value", "Target": "$member:tok_fig_bsz_gate.State", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_fig_bctr", "name": "MasterFigureBoxCenter"},
                        "components": [
                            {"key": "tok_fig_bctr_drv", "type": t_dvv_drv("float3"), "fields": {"Target": "$member:tok_fig_col.Offset", "DefaultValue": [0.0, 0.14, 0.0]}},
                            {"key": "tok_fig_bctr_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_eff_fig_id_vf.Value"], "Text": "$member:tok_fig_bctr_drv.VariableName"}},
                            {"key": "tok_fig_bctr_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.FigureBoxCenter", "TargetField": "$member:tok_fig_bctr_fmt.Format"}},
                            {"key": "tok_fig_bctr_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_eff_fig_has_vf.Value", "Target": "$member:tok_fig_bctr_gate.State", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_fig_off", "name": "MasterFigureOffset"},
                        "components": [
                            {"key": "tok_fig_off_drv", "type": t_dvv_drv("float3"), "fields": {"Target": "$slot-member:tok_fig_off_pivot.Position", "DefaultValue": [0.0, 0.0, 0.0]}},
                            {"key": "tok_fig_off_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_eff_fig_id_vf.Value"], "Text": "$member:tok_fig_off_drv.VariableName"}},
                            {"key": "tok_fig_off_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.FigureOffset", "TargetField": "$member:tok_fig_off_fmt.Format"}},
                            {"key": "tok_fig_off_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_eff_fig_has_vf.Value", "Target": "$member:tok_fig_off_gate.State", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_fig_synced", "name": "SyncedFigureRef"},
                        "components": [
                            {"key": "tok_fig_slot_rf", "type": t_rf(SLOT_T)},
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_fig_iso", "name": "SyncedIsolatorRef"},
                        "components": [
                            {"key": "tok_fig_iso_rf", "type": t_rf(SLOT_T)},
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_fig_smaster", "name": "SyncedMasterRef"},
                        "components": [
                            {"key": "tok_fig_smaster_rf", "type": t_rf(SLOT_T)},
                        ],
                    },
                    {
                        "slot": {"key": "tok_st_fig_srev", "name": "SyncedRev"},
                        "components": [
                            {"key": "tok_fig_srev_vf", "type": t_vf("int"), "initialFields": {"Value": 0}},
                        ],
                    },
                ],
            },
            _stat_bind_slot("tok_st_stat1", "Stat1", "tok_s1", "HP", "tok_s1_bar"),
            _stat_bind_slot("tok_st_stat2", "Stat2", "tok_s2", "MP", "tok_s2_bar"),
            {
                "slot": {"key": "tok_st_cond", "name": "Condition"},
                "components": [
                    {"key": "tok_cnd_name_vf", "type": t_vf("string"), "initialFields": {"Value": "状態"}},
                    {"key": "tok_cnd_name_df", "type": t_df("string"), "fields": {"VariableName": "Token/CondName", "TargetField": "$member:tok_cnd_name_vf.Value", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                    {"key": "tok_cnd_id_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
                    {"key": "tok_cnd_has_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "tok_cnd_has_eq", "type": t_eq_drv("string"), "fields": {"TargetValue": "$member:tok_cnd_id_vf.Value", "Reference": "", "Invert": True, "Target": "$member:tok_cnd_has_vf.Value"}},
                    *_stat_gm_gate_comps("tok_cnd", badge_slot_key="tok_cnd_bgm"),
                    {"key": "tok_cnd_val_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
                    {"key": "tok_cnd_val_drv", "type": t_dvv_drv("string"), "fields": {"Target": "$member:tok_cnd_val_vf.Value", "DefaultValue": ""}},
                    {"key": "tok_cnd_val_fmt", "type": T_FMT, "fields": {"Format": "", "Sources": ["$member:tok_cnd_id_vf.Value"], "Text": "$member:tok_cnd_val_drv.VariableName"}},
                    {"key": "tok_cnd_val_gate", "type": t_bool_drv("string"), "fields": {"FalseValue": "", "TrueValue": "World/TRPG.Chr.ById.{0}.Value", "TargetField": "$member:tok_cnd_val_fmt.Format"}},
                    {"key": "tok_cnd_val_gcp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_cnd_has_vf.Value", "Target": "$member:tok_cnd_val_gate.State", "WriteBack": False}},
                    # Normalize null -> "" via FormatDriver for reliable non-empty check
                    {"key": "tok_cnd_norm_vf", "type": t_vf("string"), "initialFields": {"Value": ""}},
                    {"key": "tok_cnd_norm_fmt", "type": T_FMT, "fields": {"Format": "{0}", "Sources": ["$member:tok_cnd_val_vf.Value"], "Text": "$member:tok_cnd_norm_vf.Value"}, "identityFields": ["Format"]},
                    {"key": "tok_cnd_vis_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                    {"key": "tok_cnd_vis_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_cnd_vis_vf.Value", "Target": "$slot-member:tok_hud_cond.IsActive", "WriteBack": False}},
                    {"key": "tok_cnd_txt_cp", "type": t_val_copy("string"), "fields": {"Source": "$member:tok_cnd_norm_vf.Value", "Target": "$member:tok_hud_cond_lbl_txt.Content", "WriteBack": False}},
                    {"key": "tok_cnd_name_cp", "type": t_val_copy("string"), "fields": {"Source": "$member:tok_cnd_name_vf.Value", "Target": "$member:tok_cnd_cfg_name_in_txt.Content", "WriteBack": True}},
                ],
            },
        ],
    }

    # --- 3D Acrylic Standee Visuals ---
    base_group = {
        "slot": {"key": "tok_base_group", "name": "BaseGroup", "position": [0.0, 0.0, 0.0]},
        "children": [
            {
                "slot": {"key": "tok_base_pub", "name": "BaseOpaque", "position": [0.0, 0.006, 0.0]},
                "components": [
                    {"key": "tok_base_pub_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:tok_mesh_base", "Materials": ["$component:tok_mat_base_pub"]}},
                ],
            },
            {
                "slot": {"key": "tok_base_hid", "name": "BaseHidden", "position": [0.0, 0.006, 0.0]},
                "components": [
                    {"key": "tok_base_hid_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:tok_mesh_base", "Materials": ["$component:tok_mat_base_hid"]}},
                ],
            },
            {
                "slot": {"key": "tok_base_ring", "name": "BaseRing", "position": [0.0, 0.008, 0.0]},
                "components": [
                    {"key": "tok_base_ring_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:tok_mesh_ring", "Materials": ["$component:tok_mat_ring"]}},
                ],
            },
            {
                "slot": {"key": "tok_turn_circle", "name": "TurnCircle", "position": [0.0, 0.0122, 0.0]},
                "components": [
                    {"key": "tok_turn_circle_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:tok_mesh_turn_circle", "Materials": ["$component:tok_mat_turn_circle"], "ShadowCastMode": "Off"}},
                ],
            },
            {
                "slot": {"key": "tok_status_ring", "name": "StatusRing", "position": [0.0, 0.01225, 0.0]},
                "components": [
                    {"key": "tok_status_ring_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:tok_mesh_status_ring", "Materials": ["$component:tok_mat_status_ring"], "ShadowCastMode": "Off"}},
                ],
            },
            {
                "slot": {
                    "key": "tok_front_marker",
                    "name": "FrontMarker",
                    "position": [0.0, 0.0136, -0.070],
                    "rotation": [-0.7071068, 0.0, 0.0, 0.7071068],
                    "scale": [1.0, 1.0, 0.07],
                },
                "components": [
                    {"key": "tok_front_marker_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:tok_mesh_front_marker", "Materials": ["$component:tok_mat_front_marker"]}},
                ],
            },
            {
                "slot": {"key": "tok_base_col_slot", "name": "BaseCollider", "position": [0.0, 0.012, 0.0]},
                "components": [
                    {"key": "tok_base_col", "type": T_CYL_COL, "fields": {"Radius": 0.10, "Height": 0.025, "Type": "NoCollision", "CharacterCollider": False}},
                ],
            },
        ],
    }

    standee_look_ref = {
        "slot": {"key": "tok_standee_look_ref", "name": "StandeeLookRef", "position": [0.0, 0.096, 0.0]},
        "components": [
            {
                "key": "tok_standee_look",
                "type": T_LOOK_AT,
                "fields": {"TargetAtLocalUser": True, "Invert": True, "AroundAxis": True, "Axis": [0.0, 1.0, 0.0], "PositionSource": "View"},
            }
        ],
    }

    standee_pivot = {
        "slot": {"key": "tok_standee_pivot", "name": "StandeePivot"},
        "components": [
            {
                "key": "tok_pivot_pos_drv",
                "type": T_VAL_MULTI_F3,
                "initialFields": {"Value": [0.0, 0.0942, 0.0]},
                "fields": {"Drives": ["$slot-member:tok_standee_pivot.Position"]},
            }
        ],
        "children": [
            {
                "slot": {"key": "tok_art_col_slot", "name": "ArtCollider", "position": [0.0, 0.0, 0.0]},
                "components": [
                    {
                        "key": "tok_art_col",
                        "type": T_BOX_COL,
                        "initialFields": {"Size": [0.164, 0.164, 0.012], "Enabled": True},
                        "fields": {"Type": "NoCollision", "CharacterCollider": False},
                    },
                ],
            },
            {
                "slot": {"key": "tok_art_shape_col_slot", "name": "ArtShapeCollider", "position": [0.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0]},
                "components": [
                    {
                        "key": "tok_shape_scale_drv",
                        "type": T_VAL_MULTI_F3,
                        "initialFields": {"Value": [0.152, 0.28, 1.0]},
                        "fields": {"Drives": ["$slot-member:tok_art_shape_col_slot.Scale"]},
                    },
                    {
                        "key": "tok_art_shape_col",
                        "type": T_MESH_COL,
                        "initialFields": {"Enabled": False},
                        "fields": {"Mesh": "$component:tok_mesh_art_shape", "Sidedness": "Front", "Type": "NoCollision", "CharacterCollider": False},
                    },
                ],
            },
            {
                "slot": {"key": "tok_frame_slot", "name": "AcrylicFrame", "position": [0.0, 0.0, 0.0]},
                "components": [
                    {"key": "tok_frame_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:tok_mesh_frame", "Materials": ["$component:tok_mat_frame"]}},
                ],
            },
            {
                "slot": {"key": "tok_art_bg_f", "name": "ArtBgFront", "position": [0.0, 0.0, -0.0022]},
                "components": [
                    {"key": "tok_art_bg_f_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:tok_mesh_art_bg", "Materials": ["$component:tok_mat_art_bg"]}},
                ],
            },
            {
                "slot": {"key": "tok_art_bg_b", "name": "ArtBgBack", "position": [0.0, 0.0, 0.0022], "rotation": [0.0, 1.0, 0.0, 0.0]},
                "components": [
                    {"key": "tok_art_bg_b_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:tok_mesh_art_bg", "Materials": ["$component:tok_mat_art_bg"]}},
                ],
            },
            {
                "slot": {"key": "tok_art_front", "name": "ArtFront"},
                "components": [
                    {"key": "tok_art_f_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:tok_mesh_art", "Materials": ["$component:tok_mat_art"]}},
                    {"key": "tok_art_f_vis", "type": T_REF_EQ_TEX, "fields": {"TargetReference": "$member:tok_mat_art.Texture", "Target": "$member:tok_art_f_mr.Enabled", "Invert": True}},
                ],
            },
            {
                "slot": {"key": "tok_art_back", "name": "ArtBack", "rotation": [0.0, 1.0, 0.0, 0.0]},
                "components": [
                    {"key": "tok_art_b_mr", "type": T_MESH_RENDERER, "fields": {"Mesh": "$component:tok_mesh_art", "Materials": ["$component:tok_mat_art"]}},
                    {"key": "tok_art_b_vis", "type": T_REF_EQ_TEX, "fields": {"TargetReference": "$member:tok_mat_art.Texture", "Target": "$member:tok_art_b_mr.Enabled", "Invert": True}},
                ],
            },
        ],
    }

    # --- Overhead HUD Canvas (always billboarded towards LocalUser, card hugs visible rows from bottom up) ---
    hud_canvas = {
        "slot": {"key": "tok_hud_canvas", "name": "HudCanvas", "position": [0.0, 0.0, 0.0], "scale": [0.85, 0.85, 0.85]},
        "components": [
            {"key": "tok_hud_canvas_c", "type": T_CANVAS, "fields": {"Size": [0.195, 0.15], "UnitScale": 1000.0, "PixelScale": 1.0, "AcceptRemoteTouch": True, "IgnoreTouchesFromBehind": True}},
        ],
        "children": [
            {
                "slot": {"key": "tok_hud_card", "name": "HudCard"},
                "components": [
                    rect_comp("tok_hud_card_rect", AnchorMin=[0.0, 0.0], AnchorMax=[1.0, 0.0], Pivot=[0.5, 0.0]),
                    {"key": "tok_hud_card_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "PreferredSize"}},
                    {"key": "tok_hud_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 5, "PaddingBottom": 5, "PaddingLeft": 5, "PaddingRight": 5, "Spacing": 4, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                ],
                "children": [
                    *build_backdrop_nodes("tok", "tok_sprite_sm", [0.07, 0.08, 0.11, 0.92]),
                    {
                        "slot": {"key": "tok_hud_top", "name": "NameRow"},
                        "components": [
                            rect_comp("tok_ht_rect"),
                            layout_elem("tok_ht_le", MinHeight=26, PreferredHeight=26),
                            {"key": "tok_ht_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 3, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                        ],
                        "children": [
                            {
                                "slot": {"key": "tok_hud_acc", "name": "Accent"},
                                "components": [rect_comp("tok_hacc_rect"), layout_elem("tok_hacc_le", MinWidth=4, PreferredWidth=4), {"key": "tok_hud_acc_img", "type": T_IMAGE, "fields": {"Tint": STYLE["Hero.Cyan"], "InteractionTarget": False}}],
                            },
                            text_slot("tok_hud_name", "Name", content="コマ見本", size=17.0, color=STYLE["Neutrals.Light"], layout={"MinWidth": 44, "FlexibleWidth": 1.0}, clip=True),
                            {
                                "slot": {"key": "tok_hud_bact", "name": "BadgeActed"},
                                "components": [rect_comp("tok_ba_rect"), layout_elem("tok_ba_le", MinWidth=20, PreferredWidth=20), {"key": "tok_ba_img", "type": T_IMAGE, "fields": {"Sprite": "$component:tok_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Green"], "InteractionTarget": False}}],
                                "children": [text_slot("tok_ba_lbl", "Label", content="済", size=11.0, color=STYLE["Hero.Green"], h_align="Center")],
                            },
                            {
                                "slot": {"key": "tok_hud_bhn", "name": "BadgeHideName"},
                                "components": [rect_comp("tok_bhn_rect"), layout_elem("tok_bhn_le", MinWidth=26, PreferredWidth=26), {"key": "tok_bhn_img", "type": T_IMAGE, "fields": {"Sprite": "$component:tok_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Purple"], "InteractionTarget": False}}],
                                "children": [text_slot("tok_bhn_lbl", "Label", content="???", size=10.5, color=STYLE["Hero.Purple"], h_align="Center")],
                            },
                            {
                                "slot": {"key": "tok_hud_bgm", "name": "BadgeGM"},
                                "components": [rect_comp("tok_bgm_rect"), layout_elem("tok_bgm_le", MinWidth=26, PreferredWidth=26), {"key": "tok_bgm_img", "type": T_IMAGE, "fields": {"Sprite": "$component:tok_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Purple"], "InteractionTarget": False}}],
                                "children": [text_slot("tok_bgm_lbl", "Label", content="GM", size=10.5, color=STYLE["Hero.Purple"], h_align="Center")],
                            },
                            {
                                "slot": {"key": "tok_hud_bres", "name": "BadgeRes"},
                                "components": [rect_comp("tok_bres_rect"), layout_elem("tok_bres_le", MinWidth=26, PreferredWidth=26), {"key": "tok_bres_img", "type": T_IMAGE, "fields": {"Sprite": "$component:tok_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Orange"], "InteractionTarget": False}}],
                                "children": [text_slot("tok_bres_lbl", "Label", content="PL", size=10.5, color=STYLE["Hero.Orange"], h_align="Center")],
                            },
                            icon_button_slot(
                                "tok_hud_btn_cfg",
                                "BtnSettings",
                                "tok_sprite_sm",
                                STYLE["Neutrals.Mid"],
                                icon_tex_key="tok_tex_icon_settings",
                                icon_tint=STYLE["Neutrals.Light"],
                                icon_pad=4.0,
                                layout={"MinWidth": 26, "PreferredWidth": 26},
                                extra_comps=[{"key": "tok_hud_btn_cfg_tog", "type": T_BTN_TOGGLE, "fields": {"TargetValue": "$member:tok_cfg_open_vf.Value"}}],
                            ),
                        ],
                    },
                    {
                        "slot": {"key": "tok_hud_cond", "name": "CondRow"},
                        "components": [
                            rect_comp("tok_hc_rect"),
                            layout_elem("tok_hc_le", MinHeight=20, PreferredHeight=20),
                            {"key": "tok_hud_cond_bg", "type": T_IMAGE, "fields": {"Sprite": "$component:tok_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": [0.16, 0.18, 0.22, 0.90], "InteractionTarget": False}},
                            {"key": "tok_hc_hlay", "type": T_HLAYOUT, "fields": {"PaddingLeft": 6, "PaddingRight": 6, "PaddingTop": 1, "PaddingBottom": 1, "Spacing": 4, "ForceExpandWidth": False, "ForceExpandHeight": True}},
                        ],
                        "children": [
                            {
                                "slot": {"key": "tok_cnd_bgm", "name": "BadgeGM"},
                                "components": [
                                    rect_comp("tok_cbgm_rect"),
                                    layout_elem("tok_cbgm_le", MinWidth=26, PreferredWidth=26),
                                    {"key": "tok_cbgm_img", "type": T_IMAGE, "fields": {"Sprite": "$component:tok_sprite_sm", "NineSliceSizing": "FixedSize", "Tint": STYLE["Sub.Purple"], "InteractionTarget": False}},
                                ],
                                "children": [text_slot("tok_cbgm_lbl", "Label", content="GM", size=10.0, color=STYLE["Hero.Purple"], h_align="Center")],
                            },
                            text_slot("tok_hud_cond_lbl", "CondText", content="", size=13.0, color=[0.78, 0.82, 0.88, 1.0], h_align="Center", layout={"MinWidth": 40, "FlexibleWidth": 1.0}, clip=True),
                        ],
                    },
                    _stat_bar_node("tok_s1_bar", "Stat1Bar", "tok_s1_bar", STYLE["Sub.Green"], "HP"),
                    _stat_bar_node("tok_s2_bar", "Stat2Bar", "tok_s2_bar", STYLE["Sub.Cyan"], "MP"),
                ],
            }
        ],
    }

    # --- Compact Popover Settings & Quick Controls Canvas ---
    def _cfg_stat_row(p: str, row_name: str, dec_tag: str, inc_tag: str) -> dict:
        return {
            "slot": {"key": f"{p}_cfg_row", "name": row_name},
            "components": [
                rect_comp(f"{p}_cr_rect"),
                layout_elem(f"{p}_cr_le", MinHeight=32, PreferredHeight=32),
                {"key": f"{p}_cr_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4, "ForceExpandWidth": False, "ForceExpandHeight": True}},
            ],
            "children": [
                text_slot(f"{p}_cfg_lbl", "Label", content="", size=14.0, color=STYLE["Neutrals.Light"], layout={"MinWidth": 62, "FlexibleWidth": 0.8}, clip=True),
                button_slot(f"{p}_btn_dec", "BtnDec", "-1", "tok_sprite_sm", STYLE["Sub.Red"], text_size=14.0, layout={"MinWidth": 38, "PreferredWidth": 38}, extra_comps=[{"key": f"{p}_dec_tr", "type": T_BTN_TRIG, "fields": {"Target": "$slot:tok_root", "PressedTag": dec_tag, "ExcludeDisabled": False}}]),
                text_slot(f"{p}_cfg_val", "Value", content="0", size=15.0, color=STYLE["Hero.Cyan"], h_align="Center", layout={"MinWidth": 62, "FlexibleWidth": 1.0}, clip=True),
                button_slot(f"{p}_btn_inc", "BtnInc", "+1", "tok_sprite_sm", STYLE["Sub.Green"], text_size=14.0, layout={"MinWidth": 38, "PreferredWidth": 38}, extra_comps=[{"key": f"{p}_inc_tr", "type": T_BTN_TRIG, "fields": {"Target": "$slot:tok_root", "PressedTag": inc_tag, "ExcludeDisabled": False}}]),
            ],
        }

    settings_canvas = {
        "slot": {"key": "tok_cfg_canvas", "name": "SettingsCanvas", "position": [0.232, -0.04, 0.0], "scale": [0.85, 0.85, 0.85]},
        "components": [
            {"key": "tok_cfg_canvas_c", "type": T_CANVAS, "fields": {"Size": [0.31, 0.31], "UnitScale": 1000.0, "PixelScale": 1.0, "AcceptRemoteTouch": True, "IgnoreTouchesFromBehind": True}},
        ],
        "children": [
            {
                "slot": {"key": "tok_cfg_card", "name": "SettingsCard"},
                "components": [
                    rect_comp("tok_cfg_card_rect", AnchorMin=[0.0, 1.0], AnchorMax=[1.0, 1.0], Pivot=[0.5, 1.0]),
                    {"key": "tok_cfg_card_fit", "type": T_FITTER, "fields": {"HorizontalFit": "Disabled", "VerticalFit": "PreferredSize"}},
                    {"key": "tok_cfg_vlay", "type": T_VLAYOUT, "fields": {"PaddingTop": 8, "PaddingBottom": 8, "PaddingLeft": 8, "PaddingRight": 8, "Spacing": 6, "ForceExpandWidth": True, "ForceExpandHeight": False}},
                ],
                "children": [
                    *build_backdrop_nodes("tok_cfg", "tok_sprite_sm", [0.07, 0.08, 0.11, 0.96]),
                    {
                        "slot": {"key": "tok_cfg_hdr", "name": "Header"},
                        "components": [rect_comp("tok_ch_rect"), layout_elem("tok_ch_le", MinHeight=28, PreferredHeight=28), {"key": "tok_ch_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                        "children": [
                            text_slot("tok_cfg_title", "Title", content="コマ操作・設定", size=16.0, color=STYLE["Hero.Cyan"], layout={"FlexibleWidth": 1.0}),
                            button_slot("tok_cfg_refresh", "BtnRefresh", "更新", "tok_sprite_sm", STYLE["Neutrals.Mid"], text_size=12.5, layout={"MinWidth": 44, "PreferredWidth": 44}, extra_comps=[{"key": "tok_ref_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:tok_root", "PressedTag": "Token/Cmd.Refresh", "ExcludeDisabled": False}}]),
                            button_slot("tok_cfg_close", "BtnClose", "×", "tok_sprite_sm", STYLE["Neutrals.Mid"], text_size=16.0, layout={"MinWidth": 28, "PreferredWidth": 28}, extra_comps=[{"key": "tok_cfg_close_set", "type": t_btn_set("bool"), "fields": {"TargetValue": "$member:tok_cfg_open_vf.Value", "SetValue": False}}]),
                        ],
                    },
                    _cfg_stat_row("tok_s1", "Stat1QuickRow", "Token/Cmd.Stat1Dec", "Token/Cmd.Stat1Inc"),
                    _cfg_stat_row("tok_s2", "Stat2QuickRow", "Token/Cmd.Stat2Dec", "Token/Cmd.Stat2Inc"),
                    {
                        "slot": {"key": "tok_turn_cfg_row", "name": "TurnStateRow"},
                        "components": [
                            rect_comp("tok_tr_rect"),
                            layout_elem("tok_tr_le", MinHeight=30, PreferredHeight=30),
                            {"key": "tok_tr_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4, "ForceExpandWidth": True, "ForceExpandHeight": True}},
                            {"key": "tok_tr_vis_cp", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:tok_has_chr_vf.Value", "Target": "$slot-member:tok_turn_cfg_row.IsActive", "WriteBack": False}},
                        ],
                        "children": [
                            button_slot("tok_cfg_btn_t0", "BtnTurnNone", "なし", "tok_sprite_sm", STYLE["Neutrals.Mid"], text_color=STYLE["Neutrals.Light"], text_size=12.0, layout={"FlexibleWidth": 1.0}, extra_comps=[{"key": "tok_t0_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:tok_root", "PressedTag": "Token/Cmd.TurnNone", "ExcludeDisabled": False}}]),
                            button_slot("tok_cfg_btn_t1", "BtnTurnUnacted", "未行動", "tok_sprite_sm", STYLE["Neutrals.Mid"], text_color=STYLE["Neutrals.Light"], text_size=12.0, layout={"FlexibleWidth": 1.0}, extra_comps=[{"key": "tok_t1_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:tok_root", "PressedTag": "Token/Cmd.TurnUnacted", "ExcludeDisabled": False}}]),
                            button_slot("tok_cfg_btn_t2", "BtnTurnActive", "手番", "tok_sprite_sm", STYLE["Neutrals.Mid"], text_color=STYLE["Neutrals.Light"], text_size=12.0, layout={"FlexibleWidth": 1.0}, extra_comps=[{"key": "tok_t2_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:tok_root", "PressedTag": "Token/Cmd.TurnActive", "ExcludeDisabled": False}}]),
                            button_slot("tok_cfg_btn_t3", "BtnTurnActed", "行動済", "tok_sprite_sm", STYLE["Neutrals.Mid"], text_color=STYLE["Neutrals.Light"], text_size=12.0, layout={"FlexibleWidth": 1.0}, extra_comps=[{"key": "tok_t3_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:tok_root", "PressedTag": "Token/Cmd.TurnActed", "ExcludeDisabled": False}}]),
                        ],
                    },
                    button_slot("tok_cfg_btn_bb", "BtnBillboard", "ビルボード: OFF", "tok_sprite_sm", STYLE["Neutrals.Mid"], text_size=13.0, layout={"MinHeight": 28, "PreferredHeight": 28}, extra_comps=[{"key": "tok_bb_tog", "type": T_BTN_TOGGLE, "fields": {"TargetValue": "$member:tok_bb_art_vf.Value"}}]),
                    {
                        "slot": {"key": "tok_cfg_names1", "name": "RefNames1"},
                        "components": [rect_comp("tok_n1_rect"), layout_elem("tok_n1_le", MinHeight=28, PreferredHeight=28), {"key": "tok_n1_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                        "children": [
                            text_slot("tok_n1_l1", "L1", content="1:", size=12.0, color=STYLE["Neutrals.Sub"], layout={"MinWidth": 16, "PreferredWidth": 16}),
                            text_input_slot("tok_s1_cfg_name_in", "Stat1NameIn", "tok_sprite_sm", placeholder="HP", initial_text="HP", text_size=13.0, bg_color=STYLE["Neutrals.Mid"], layout={"MinWidth": 80, "FlexibleWidth": 1.0}),
                            text_slot("tok_n1_l2", "L2", content="2:", size=12.0, color=STYLE["Neutrals.Sub"], layout={"MinWidth": 16, "PreferredWidth": 16}),
                            text_input_slot("tok_s2_cfg_name_in", "Stat2NameIn", "tok_sprite_sm", placeholder="MP", initial_text="MP", text_size=13.0, bg_color=STYLE["Neutrals.Mid"], layout={"MinWidth": 80, "FlexibleWidth": 1.0}),
                        ],
                    },
                    {
                        "slot": {"key": "tok_cfg_names2", "name": "RefNames2"},
                        "components": [rect_comp("tok_n2_rect"), layout_elem("tok_n2_le", MinHeight=28, PreferredHeight=28), {"key": "tok_n2_hlay", "type": T_HLAYOUT, "fields": {"Spacing": 4, "ForceExpandWidth": False, "ForceExpandHeight": True}}],
                        "children": [
                            text_slot("tok_n2_l2", "L4", content="態:", size=12.0, color=STYLE["Neutrals.Sub"], layout={"MinWidth": 20, "PreferredWidth": 20}),
                            text_input_slot("tok_cnd_cfg_name_in", "CondNameIn", "tok_sprite_sm", placeholder="状態", initial_text="状態", text_size=13.0, bg_color=STYLE["Neutrals.Mid"], layout={"MinWidth": 80, "FlexibleWidth": 1.0}),
                        ],
                    },
                    button_slot("tok_cfg_btn_del", "BtnDeleteToken", "コマを削除 (2回押し)", "tok_sprite_sm", STYLE["Sub.Red"], text_color=STYLE["Hero.Red"], text_size=13.0, layout={"MinHeight": 28, "PreferredHeight": 28}, extra_comps=[{"key": "tok_del_trig", "type": T_BTN_TRIG, "fields": {"Target": "$slot:tok_root", "PressedTag": "Token/Cmd.DeleteSelf", "ExcludeDisabled": False}}]),
                ],
            }
        ],
    }

    # Reuse tok_mat_front / tok_mat_rear directly on SettingsCard backdrop so we don't duplicate materials
    settings_canvas["children"][0]["children"][0]["components"][2]["fields"]["Material"] = "$component:tok_mat_front"
    settings_canvas["children"][0]["children"][0]["children"][0]["components"][2]["fields"]["Material"] = "$component:tok_mat_rear"

    overhead_pivot = {
        "slot": {"key": "tok_overhead_pivot", "name": "OverheadPivot"},
        "components": [
            {
                "key": "tok_ov_pos_drv",
                "type": T_VAL_MULTI_F3,
                "initialFields": {"Value": [0.0, 0.2562, 0.0]},
                "fields": {"Drives": ["$slot-member:tok_overhead_pivot.Position"]},
            },
            {
                "key": "tok_overhead_look",
                "type": T_LOOK_AT,
                "fields": {"TargetAtLocalUser": True, "Invert": True, "AroundAxis": True, "Axis": [0.0, 1.0, 0.0], "PositionSource": "View"},
            },
        ],
        "children": [hud_canvas, settings_canvas],
    }

    # Offscreen micro-booth hidden inside the base (LocalUser-only active for a few frames during alpha capture)
    probe_booth = {
        "slot": {"key": "tok_probe_booth", "name": "ProbeBooth", "position": [0.0, 0.006, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
        "children": [
            {
                "slot": {"key": "tok_probe_quad", "name": "ProbeQuad", "position": [0.0, 0.0, 0.05], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                "components": [
                    {
                        "key": "tok_probe_quad_mr",
                        "type": T_MESH_RENDERER,
                        "fields": {"Mesh": "$component:tok_mesh_probe", "Materials": ["$component:tok_mat_probe"], "ShadowCastMode": "Off"},
                    },
                ],
            },
            {
                "slot": {"key": "tok_probe_cam_slot", "name": "ProbeCamera", "position": [0.0, 0.0, -0.05], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                "components": [
                    {
                        "key": "tok_probe_cam",
                        "type": T_CAMERA,
                        "fields": {
                            "Projection": "Orthographic",
                            "OrthographicSize": 0.002,
                            "NearClipping": 0.0001,
                            "FarClipping": 100.0,
                            "UseTransformScale": True,
                            "Clear": "Color",
                            "ClearColor": [0.0, 0.0, 0.0, 0.0],
                            "Postprocessing": False,
                            "ScreenSpaceReflections": False,
                            "MotionBlur": False,
                            "RenderShadows": False,
                            "SelectiveRender": ["$slot:tok_probe_quad"],
                        },
                    },
                ],
            },
        ],
    }

    # --- 3D Baked Avatar Figure Mount (per-token isolated with disposable ObjectRoot so SimpleAvatarProtection never harms the token) ---
    figure_mount = {
        "slot": {"key": "tok_fig_mount", "name": "FigureMount", "position": [0.0, 0.0124, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
        "children": [
            {
                "slot": {"key": "tok_fig_off_pivot", "name": "FigureOffsetPivot", "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                "children": [
                    {
                        "slot": {"key": "tok_fig_col_slot", "name": "FigureCollider", "position": [0.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                        "components": [
                            {
                                "key": "tok_fig_col",
                                "type": T_BOX_COL,
                                "initialFields": {"Size": [0.16, 0.28, 0.16], "Offset": [0.0, 0.14, 0.0], "Enabled": False},
                                "fields": {"Type": "NoCollision", "CharacterCollider": False},
                            },
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "tok_fig_iso_tpl", "name": "FigureIsolatorTemplate", "position": [0.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "scale": [1.0, 1.0, 1.0]},
                "components": [
                    {"key": "tok_fig_iso_tpl_or", "type": T_OBJ_ROOT},
                ],
            },
        ],
    }

    visual_slot = {
        "slot": {"key": "tok_visual", "name": "Visual"},
        "children": [base_group, standee_look_ref, standee_pivot, figure_mount, overhead_pivot, probe_booth],
    }

    return {
        "schemaVersion": "1",
        "ownership": {"key": "trpg_character_token"},
        "assets": TOKEN_ASSETS,
        "slot": {
            "key": "tok_root",
            "name": "TRPGCharacterToken",
            "parent": workspace_parent("token"),
            "position": [1.42, 1.00, 4.6],
            "rotation": [0.0, 0.0, 0.0, 1.0],
            "scale": [1.0, 1.0, 1.0],
        },
        "components": [
            {"key": "tok_obj_root", "type": T_OBJ_ROOT},
            {"key": "tok_grabbable", "type": T_GRABBABLE, "fields": {"Scalable": True}},
            {"key": "tok_space", "type": T_DV_SPACE, "fields": {"SpaceName": "Token", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
        ],
        "children": [
            assets_slot,
            state_slot,
            visual_slot,
            {"slot": {"key": "tok_flux", "name": "Flux"}},
        ],
        "tests": [
            {
                "name": "token-structure",
                "assertions": [
                    {"target": "$slot:tok_root", "exists": True},
                    {"target": "$slot:tok_visual", "exists": True},
                    {"target": "$slot:tok_hud_canvas", "exists": True},
                    {"target": "$slot:tok_cfg_canvas", "exists": True},
                    {"target": "$slot:tok_fig_mount", "exists": True},
                    {"target": "$slot:tok_fig_iso_tpl", "exists": True},
                    {"target": "$member:tok_mat_front.ZWrite", "expected": "On"},
                    {"target": "$member:tok_mat_rear.Sidedness", "expected": "Back"},
                ],
            }
        ],
    }


def main():
    write_manifest(OUT_PATH, build_manifest())


if __name__ == "__main__":
    main()
