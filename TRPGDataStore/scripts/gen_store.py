#!/usr/bin/env python3
"""Generate ultra-lightweight content/store.json for TRPGDataStore (resoloop schema v1).

Each entity template uses only 3-4 Slots (Root + DV + WorldById + WorldByName [+ List]),
using DynamicValueVariable<T> (with unique VariableName identityFields) for local storage
and two DynamicField<T> bridges for dual-path WorldDV (ById immutable + Name readable).
"""
from __future__ import annotations

from pathlib import Path
from uix_helpers import (
    SLOT_T,
    SYNC_DICT_STR_SLOT_T,
    T_DV_SPACE,
    T_FMT,
    T_GRABBABLE,
    T_MULTI_BOOL,
    T_OBJ_ROOT,
    T_REF_DICT_STR_SLOT,
    T_STATIC_TEX,
    TEX_PROVIDER_T,
    t_bool_drv,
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
    workspace_parent,
    write_manifest,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT_DIR / "content" / "store.json"

T_BOX_MESH = "[FrooxEngine]FrooxEngine.BoxMesh"
T_MESH_RENDERER = "[FrooxEngine]FrooxEngine.MeshRenderer"
T_PBS = "[FrooxEngine]FrooxEngine.PBS_Metallic"
T_BOX_COLLIDER = "[FrooxEngine]FrooxEngine.BoxCollider"
T_TEXT_RENDERER = "[FrooxEngine]FrooxEngine.TextRenderer"
T_TEXT_MAT = "[FrooxEngine]FrooxEngine.TextUnlitMaterial"
T_BOOL_DRV_STR = t_bool_drv("string")
T_VAL_EQ_INT = t_eq_drv("int")
T_VAL_EQ_STR = t_eq_drv("string")
T_VAL_COPY_LONG = t_val_copy("long")
T_VAL_COPY_STR = t_val_copy("string")
T_VAL_COPY_BOOL = t_val_copy("bool")
T_VAL_LIST_INT = "[FrooxEngine]FrooxEngine.ValueList<int>"

USER_T = "[FrooxEngine]FrooxEngine.User"
SYNC_LIST_INT_T = "[FrooxEngine]FrooxEngine.SyncFieldList<int>"


class EntityBuilder:
    """Accumulates components into compact DV / WorldById / WorldByName buckets."""

    def __init__(self, prefix: str, local_space: str, root_key: str):
        self.p = prefix
        self.space = local_space
        self.root_key = root_key
        self.dv: list[dict] = []
        self.byid: list[dict] = []
        self.byname: list[dict] = []
        self.extra_children: list[dict] = []
        self.id_ref = f"$member:{prefix}_dv_id.Value"
        self.has_id_ref = f"$member:{prefix}_has_id.Value"
        self.safe_ref = f"$member:{prefix}_dv_safename.Value"
        self.path_ref = f"$member:{prefix}_dv_path.Value"
        self.order_ref = f"$member:{prefix}_dv_order.Value"

    def _add_gated_fmt(self, bucket: list[dict], key: str, true_fmt: str, source_ref: str, target_vn_ref: str):
        """Format VariableName only when HasId is True; keeps VariableName == '' on templates/staging."""
        bucket.extend(
            [
                {
                    "key": f"{key}_fmt",
                    "type": T_FMT,
                    "fields": {"Format": "", "Sources": [source_ref], "Text": target_vn_ref},
                },
                {
                    "key": f"{key}_gate",
                    "type": T_BOOL_DRV_STR,
                    "fields": {"FalseValue": "", "TrueValue": true_fmt, "TargetField": f"$member:{key}_fmt.Format"},
                },
                {
                    "key": f"{key}_gate_cp",
                    "type": T_VAL_COPY_BOOL,
                    "fields": {"Source": self.has_id_ref, "Target": f"$member:{key}_gate.State", "WriteBack": False},
                },
            ]
        )

    def add_field(
        self,
        name: str,
        ty: str,
        initial_val=None,
        is_ref: bool = False,
        driven: bool = False,
        expose_byname: bool = True,
    ) -> str:
        """Add DynamicValueVariable (or DynamicReferenceVariable) to DV + HasId-gated WorldDV bridges."""
        lname = name.lower()
        dv_key = f"{self.p}_dv_{lname}"
        member_prop = "Reference" if is_ref else "Value"
        target_prop = "TargetReference" if is_ref else "TargetField"

        dv_comp = {
            "key": dv_key,
            "type": t_drv(ty) if is_ref else t_dvv(ty),
            "fields": {
                "VariableName": f"{self.space}/{name}",
                "OverrideOnLink": False,
            },
            "identityFields": ["VariableName"],
        }
        if not driven and initial_val is not None:
            dv_comp["initialFields"] = {member_prop: initial_val}
        self.dv.append(dv_comp)

        member_ref = f"$member:{dv_key}.{member_prop}"
        bridge_t = t_dr(ty) if is_ref else t_df(ty)
        byid_k = f"{self.p}_bi_{lname}"
        self.byid.append(
            {
                "key": byid_k,
                "type": bridge_t,
                "fields": {target_prop: member_ref, "OverrideOnLink": False},
            }
        )
        self._add_gated_fmt(
            self.byid,
            byid_k,
            f"World/TRPG.Chr.ById.{{0}}.{name}",
            self.id_ref,
            f"$member:{byid_k}.VariableName",
        )

        if expose_byname:
            byname_k = f"{self.p}_bn_{lname}"
            self.byname.append(
                {
                    "key": byname_k,
                    "type": bridge_t,
                    "fields": {target_prop: member_ref, "OverrideOnLink": False},
                }
            )
            self._add_gated_fmt(
                self.byname,
                byname_k,
                f"{{0}}.{name}",
                self.path_ref,
                f"$member:{byname_k}.VariableName",
            )
        return member_ref

    def add_readonly_ref(
        self,
        name: str,
        ty: str,
        target_ref: str,
        byname_fmt: str | None = None,
        expose_byname: bool = True,
    ):
        lname = name.lower()
        drv_t = t_drv(ty)
        self.dv.append(
            {
                "key": f"{self.p}_ro_{lname}",
                "type": drv_t,
                "fields": {
                    "VariableName": f"{self.space}/{name}",
                    "Reference": target_ref,
                    "OverrideOnLink": False,
                },
                "identityFields": ["VariableName"],
            }
        )
        byid_k = f"{self.p}_robi_{lname}"
        self.byid.append(
            {
                "key": byid_k,
                "type": drv_t,
                "fields": {"Reference": target_ref, "OverrideOnLink": False},
            }
        )
        self._add_gated_fmt(
            self.byid,
            byid_k,
            f"World/TRPG.Chr.ById.{{0}}.{name}",
            self.id_ref,
            f"$member:{byid_k}.VariableName",
        )
        if expose_byname:
            byname_k = f"{self.p}_robn_{lname}"
            self.byname.append(
                {
                    "key": byname_k,
                    "type": drv_t,
                    "fields": {"Reference": target_ref, "OverrideOnLink": False},
                }
            )
            self._add_gated_fmt(
                self.byname,
                byname_k,
                byname_fmt if byname_fmt is not None else f"{{0}}.{name}",
                self.path_ref,
                f"$member:{byname_k}.VariableName",
            )

    def add_common(
        self,
        parent_path_var: str | None,
        default_name: str,
        default_color: list[float],
        list_slot_key: str | None,
    ):
        parent_path_ref = None
        if parent_path_var:
            pp_k = f"{self.p}_parent_path"
            self.dv.append(
                {
                    "key": pp_k,
                    "type": t_dvv("string"),
                    "fields": {"VariableName": parent_path_var, "OverrideOnLink": False},
                    "identityFields": ["VariableName"],
                }
            )
            parent_path_ref = f"$member:{pp_k}.Value"

        # HasId gate: templates start with Id == "" so WorldById/WorldByName stay unregistered until initialized
        self.dv.extend(
            [
                {"key": f"{self.p}_has_id", "type": t_vf("bool"), "initialFields": {"Value": False}},
                {
                    "key": f"{self.p}_has_id_eq",
                    "type": T_VAL_EQ_STR,
                    "fields": {"TargetValue": self.id_ref, "Reference": "", "Invert": True, "Target": self.has_id_ref},
                },
            ]
        )

        self.add_field("Id", "string", "", expose_byname=False)
        self.add_field("Name", "string", default_name)
        self.add_field("SafeName", "string", "", expose_byname=False)
        self.add_field("Path", "string", driven=True, expose_byname=False)
        self.add_field("Order", "long", 0, expose_byname=False)
        self.add_field("Color", "colorX", default_color)

        # Path format driver
        if parent_path_ref:
            self.dv.append(
                {
                    "key": f"{self.p}_path_fmt",
                    "type": T_FMT,
                    "fields": {
                        "Format": "{0}.List.{1}",
                        "Sources": [parent_path_ref, self.safe_ref],
                        "Text": self.path_ref,
                    },
                    "identityFields": ["Format"],
                }
            )
        else:
            self.dv.append(
                {
                    "key": f"{self.p}_path_fmt",
                    "type": T_FMT,
                    "fields": {
                        "Format": "World/TRPG.Chr.List.{0}",
                        "Sources": [self.safe_ref],
                        "Text": self.path_ref,
                    },
                    "identityFields": ["Format"],
                }
            )

        # Slot.OrderOffset driver (keep template Slot.Name static so resoloop path resolution stays exact)
        self.dv.append(
            {
                "key": f"{self.p}_order_copy",
                "type": T_VAL_COPY_LONG,
                "fields": {
                    "Source": self.order_ref,
                    "Target": f"$slot-member:{self.root_key}.OrderOffset",
                    "WriteBack": False,
                },
            }
        )

        # Self Slot & List Slot
        self.add_readonly_ref("Slot", SLOT_T, f"$slot:{self.root_key}", byname_fmt="{0}")
        if list_slot_key:
            self.add_readonly_ref("List", SLOT_T, f"$slot:{list_slot_key}", byname_fmt="{0}.List")

    def build(self, slot_name: str, list_slot_key: str | None = None) -> dict:
        children = [
            {"slot": {"key": f"{self.p}_dv", "name": "DV"}, "components": self.dv},
            {"slot": {"key": f"{self.p}_world_byid", "name": "WorldById"}, "components": self.byid},
            {"slot": {"key": f"{self.p}_world_byname", "name": "WorldByName"}, "components": self.byname},
        ]
        children.extend(self.extra_children)
        if list_slot_key:
            children.append({"slot": {"key": list_slot_key, "name": "List"}})
        return {
            "slot": {"key": self.root_key, "name": slot_name},
            "components": [
                {
                    "key": f"{self.p}_space",
                    "type": T_DV_SPACE,
                    "fields": {"SpaceName": self.space, "OnlyDirectBinding": True},
                    "identityFields": ["SpaceName"],
                }
            ],
            "children": children,
        }


def build_chr_group_template() -> dict:
    b = EntityBuilder("tpl_grp", "TRPGChrGroup", "tpl_chr_group")
    b.add_common(None, "Group", [0.38, 0.82, 0.98, 1.0], "tpl_grp_list")
    b.add_field("Template", SLOT_T, None, is_ref=True, expose_byname=False)
    return b.build("ChrGroup", "tpl_grp_list")


def _add_appearance_fields(b: EntityBuilder, expose_byname: bool = False) -> None:
    """Attach the 4 appearance-set elements (Icon, 4-view Standing, 3D Figure, StateColor) + GeneratedTex."""
    b.add_field("Image", TEX_PROVIDER_T, None, is_ref=True, expose_byname=expose_byname)
    b.add_field("StandingImage", TEX_PROVIDER_T, None, is_ref=True, expose_byname=expose_byname)
    b.add_field("StandingImageBack", TEX_PROVIDER_T, None, is_ref=True, expose_byname=expose_byname)
    b.add_field("StandingImageLeft", TEX_PROVIDER_T, None, is_ref=True, expose_byname=expose_byname)
    b.add_field("StandingImageRight", TEX_PROVIDER_T, None, is_ref=True, expose_byname=expose_byname)
    b.add_field("FigureSlot", SLOT_T, None, is_ref=True, expose_byname=False)
    b.add_field("FigurePreview", TEX_PROVIDER_T, None, is_ref=True, expose_byname=False)
    b.add_field("FigureRev", "int", 0, expose_byname=False)
    b.add_field("FigureHeight", "float", 0.28, expose_byname=False)
    b.add_field("FigureBoxSize", "float3", [0.16, 0.28, 0.16], expose_byname=False)
    b.add_field("FigureBoxCenter", "float3", [0.0, 0.14, 0.0], expose_byname=False)
    b.add_field("FigureOffset", "float3", [0.0, 0.0, 0.0], expose_byname=False)
    b.add_field("HasStateColor", "bool", False, expose_byname=False)
    b.add_field("StateColor", "colorX", [1.0, 1.0, 1.0, 1.0], expose_byname=False)

    # Built-in 2D StaticTexture2D slots for rendered figure preview, icon & 4-view standing images (pure 2D PNG, CanSave-safe)
    gen_tex_children = []
    for slug, slot_nm, dv_px in [
        ("prev", "TexPreview", "GenPreview"),
        ("icon", "TexIcon", "GenIcon"),
        ("front", "TexFront", "GenFront"),
        ("back", "TexBack", "GenBack"),
        ("left", "TexLeft", "GenLeft"),
        ("right", "TexRight", "GenRight"),
    ]:
        tk = f"{b.p}_gtex_{slug}"
        gen_tex_children.append(
            {
                "slot": {"key": f"{tk}_slot", "name": slot_nm},
                "components": [
                    {
                        "key": tk,
                        "type": T_STATIC_TEX,
                        "fields": {
                            "PreferredProfile": "sRGB",
                            "MipMaps": True,
                            "WrapModeU": "Clamp",
                            "WrapModeV": "Clamp",
                        },
                    },
                    {
                        "key": f"{tk}_url_df",
                        "type": t_df("Uri"),
                        "fields": {
                            "VariableName": f"{b.space}/{dv_px}Url",
                            "TargetField": f"$member:{tk}.URL",
                            "OverrideOnLink": False,
                        },
                        "identityFields": ["VariableName"],
                    },
                    {
                        "key": f"{tk}_ref_drv",
                        "type": t_drv(TEX_PROVIDER_T),
                        "fields": {
                            "VariableName": f"{b.space}/{dv_px}Tex",
                            "Reference": f"$component:{tk}",
                            "OverrideOnLink": False,
                        },
                        "identityFields": ["VariableName"],
                    },
                ],
            }
        )
    b.extra_children.append({"slot": {"key": f"{b.p}_gen_tex", "name": "GeneratedTex"}, "children": gen_tex_children})


def build_chr_template() -> dict:
    b = EntityBuilder("tpl_chr", "TRPGChr", "tpl_chr")
    b.add_common("TRPGChrGroup/Path", "Character", [0.35, 0.92, 0.36, 1.0], "tpl_chr_list")

    b.add_field("NameKana", "string", None)
    b.add_field("Url", "Uri", None)
    b.add_field("Memo", "string", None)

    # Default appearance set (Icon, 4-view Standing, 3D Figure, StateColor) + GeneratedTex
    _add_appearance_fields(b, expose_byname=True)

    # Turn state (0: None/Hidden, 1: Unacted/Blue, 2: ActiveTurn/Green, 3: Acted/Black)
    b.add_field("TurnState", "int", 0, expose_byname=False)

    # VariantList: priority-ordered child Slot container of TRPGChrVar entities (ascending Order = higher priority)
    b.extra_children.append({"slot": {"key": "tpl_chr_var_list", "name": "VariantList"}})
    b.add_readonly_ref("VariantList", SLOT_T, "$slot:tpl_chr_var_list", expose_byname=False)

    # Host-resolved effective appearance routing IDs & resolved StateColor (World/TRPG.Chr.ById.<id>.Eff*)
    b.add_field("EffIconId", "string", "", expose_byname=False)
    b.add_field("EffStandingId", "string", "", expose_byname=False)
    b.add_field("EffFigureId", "string", "", expose_byname=False)
    b.add_field("EffHasStateColor", "bool", False, expose_byname=False)
    b.add_field("EffStateColor", "colorX", [1.0, 1.0, 1.0, 1.0], expose_byname=False)
    b.add_field("EffVariantId", "string", "", expose_byname=False)
    b.add_field("EffVariantName", "string", "", expose_byname=False)

    # CommandList: child Slot container of TRPGChrCmd entities (split Command + Label)
    b.extra_children.append({"slot": {"key": "tpl_chr_cmd_list", "name": "CommandList"}})
    b.add_readonly_ref("CommandList", SLOT_T, "$slot:tpl_chr_cmd_list", expose_byname=False)

    # PlayerConfig link: PLNumber == -1 -> NPC, 0 -> GM (IsGM=True), >=1 -> PC (IsPC=True)
    plnum_ref = b.add_field("PLNumber", "int", -1)
    isgm_ref = b.add_field("IsGM", "bool", driven=True)
    ispc_ref = b.add_field("IsPC", "bool", driven=True)

    b.dv.extend(
        [
            {
                "key": "tpl_chr_isgm_eq",
                "type": T_VAL_EQ_INT,
                "fields": {"TargetValue": plnum_ref, "Reference": 0, "Target": isgm_ref, "Invert": False},
            },
            {
                "key": "tpl_chr_not_npc_eq",
                "type": T_VAL_EQ_INT,
                "fields": {"TargetValue": plnum_ref, "Reference": -1, "Target": "$member:tpl_chr_not_npc_vf.Value", "Invert": True},
            },
            {
                "key": "tpl_chr_ispc_cond",
                "type": T_MULTI_BOOL,
                "fields": {
                    "Mode": "All",
                    "Target": ispc_ref,
                    "Conditions": [
                        {"Field": "$member:tpl_chr_not_npc_vf.Value"},
                        {"Field": isgm_ref, "Invert": True},
                    ],
                },
            },
        ]
    )

    user_ref = b.add_field("User", USER_T, is_ref=True, driven=True)
    userid_ref = b.add_field("UserId", "string", driven=True)
    username_ref = b.add_field("UserName", "string", driven=True)
    usericon_ref = b.add_field("UserIconUrl", "Uri", driven=True)

    # Compact PlayerConfig auto-link helper slot (gated by PLNumber != -1 so NPCs never register World/TRPG.PL.-1.*)
    b.extra_children.append(
        {
            "slot": {"key": "tpl_chr_pl_link", "name": "PlayerConfigLink"},
            "components": [
                {"key": "tpl_chr_not_npc_vf", "type": t_vf("bool"), "initialFields": {"Value": False}},
                {"key": "tpl_chr_pl_sel_vf", "type": t_vf("string")},
                {
                    "key": "tpl_chr_pl_sel_drv",
                    "type": T_BOOL_DRV_STR,
                    "fields": {
                        "TrueValue": "World/TRPG.GM",
                        "TargetField": "$member:tpl_chr_pl_sel_vf.Value",
                    },
                },
                {
                    "key": "tpl_chr_pl_sel_st",
                    "type": T_VAL_COPY_BOOL,
                    "fields": {"Source": isgm_ref, "Target": "$member:tpl_chr_pl_sel_drv.State", "WriteBack": False},
                },
                {
                    "key": "tpl_chr_pl_n_fmt",
                    "type": T_FMT,
                    "fields": {
                        "Format": "",
                        "Sources": [plnum_ref],
                        "Text": "$member:tpl_chr_pl_sel_drv.FalseValue",
                    },
                },
                {
                    "key": "tpl_chr_pl_n_gate",
                    "type": T_BOOL_DRV_STR,
                    "fields": {"FalseValue": "", "TrueValue": "World/TRPG.PL.{0}", "TargetField": "$member:tpl_chr_pl_n_fmt.Format"},
                },
                {
                    "key": "tpl_chr_pl_n_gate_cp",
                    "type": T_VAL_COPY_BOOL,
                    "fields": {"Source": "$member:tpl_chr_not_npc_vf.Value", "Target": "$member:tpl_chr_pl_n_gate.State", "WriteBack": False},
                },
                # Drive User, UserId, UserName, UserIconUrl from resolved prefix (all gated when NPC)
                {
                    "key": "tpl_chr_drv_user",
                    "type": t_drv_drv(USER_T),
                    "fields": {"Target": user_ref},
                },
                {
                    "key": "tpl_chr_drv_user_vn",
                    "type": T_VAL_COPY_STR,
                    "fields": {
                        "Source": "$member:tpl_chr_pl_sel_vf.Value",
                        "Target": "$member:tpl_chr_drv_user.VariableName",
                        "WriteBack": False,
                    },
                },
                {
                    "key": "tpl_chr_drv_uid",
                    "type": t_dvv_drv("string"),
                    "fields": {"Target": userid_ref, "DefaultValue": ""},
                },
                {
                    "key": "tpl_chr_drv_uid_vn",
                    "type": T_FMT,
                    "fields": {
                        "Format": "",
                        "Sources": ["$member:tpl_chr_pl_sel_vf.Value"],
                        "Text": "$member:tpl_chr_drv_uid.VariableName",
                    },
                },
                {
                    "key": "tpl_chr_drv_uid_gate",
                    "type": T_BOOL_DRV_STR,
                    "fields": {"FalseValue": "", "TrueValue": "{0}.Id", "TargetField": "$member:tpl_chr_drv_uid_vn.Format"},
                },
                {
                    "key": "tpl_chr_drv_uid_gcp",
                    "type": T_VAL_COPY_BOOL,
                    "fields": {"Source": "$member:tpl_chr_not_npc_vf.Value", "Target": "$member:tpl_chr_drv_uid_gate.State", "WriteBack": False},
                },
                {
                    "key": "tpl_chr_drv_uname",
                    "type": t_dvv_drv("string"),
                    "fields": {"Target": username_ref, "DefaultValue": ""},
                },
                {
                    "key": "tpl_chr_drv_uname_vn",
                    "type": T_FMT,
                    "fields": {
                        "Format": "",
                        "Sources": ["$member:tpl_chr_pl_sel_vf.Value"],
                        "Text": "$member:tpl_chr_drv_uname.VariableName",
                    },
                },
                {
                    "key": "tpl_chr_drv_uname_gate",
                    "type": T_BOOL_DRV_STR,
                    "fields": {"FalseValue": "", "TrueValue": "{0}.Name", "TargetField": "$member:tpl_chr_drv_uname_vn.Format"},
                },
                {
                    "key": "tpl_chr_drv_uname_gcp",
                    "type": T_VAL_COPY_BOOL,
                    "fields": {"Source": "$member:tpl_chr_not_npc_vf.Value", "Target": "$member:tpl_chr_drv_uname_gate.State", "WriteBack": False},
                },
                {
                    "key": "tpl_chr_drv_uicon",
                    "type": t_dvv_drv("Uri"),
                    "fields": {"Target": usericon_ref},
                },
                {
                    "key": "tpl_chr_drv_uicon_vn",
                    "type": T_FMT,
                    "fields": {
                        "Format": "",
                        "Sources": ["$member:tpl_chr_pl_sel_vf.Value"],
                        "Text": "$member:tpl_chr_drv_uicon.VariableName",
                    },
                },
                {
                    "key": "tpl_chr_drv_uicon_gate",
                    "type": T_BOOL_DRV_STR,
                    "fields": {"FalseValue": "", "TrueValue": "{0}.IconUri", "TargetField": "$member:tpl_chr_drv_uicon_vn.Format"},
                },
                {
                    "key": "tpl_chr_drv_uicon_gcp",
                    "type": T_VAL_COPY_BOOL,
                    "fields": {"Source": "$member:tpl_chr_not_npc_vf.Value", "Target": "$member:tpl_chr_drv_uicon_gate.State", "WriteBack": False},
                },
            ],
        }
    )

    # Visibility, HideName, HideTokenHud & AllowedPLs
    vis_ref = b.add_field("Visibility", "int", 0)
    isgmonly_ref = b.add_field("IsGMOnly", "bool", driven=True)
    b.add_field("HideName", "bool", False)
    b.add_field("HideTokenHud", "bool", False)
    b.dv.append(
        {
            "key": "tpl_chr_isgmonly_eq",
            "type": T_VAL_EQ_INT,
            "fields": {"TargetValue": vis_ref, "Reference": 1, "Target": isgmonly_ref, "Invert": False},
        }
    )
    apl_k = "tpl_chr_allowedpls_list"
    b.dv.append({"key": apl_k, "type": T_VAL_LIST_INT})
    b.add_readonly_ref("AllowedPLs", SYNC_LIST_INT_T, f"$member:{apl_k}.Values", expose_byname=False)

    return b.build("Chr", "tpl_chr_list")


def build_cmd_template() -> dict:
    """Lightweight chat palette command entity: Id, Order, Command (expr), Label (【...】 title)."""
    b = EntityBuilder("tpl_cmd", "TRPGChrCmd", "tpl_chr_cmd")
    b.dv.extend(
        [
            {"key": f"{b.p}_has_id", "type": t_vf("bool"), "initialFields": {"Value": False}},
            {
                "key": f"{b.p}_has_id_eq",
                "type": T_VAL_EQ_STR,
                "fields": {"TargetValue": b.id_ref, "Reference": "", "Invert": True, "Target": b.has_id_ref},
            },
        ]
    )
    b.add_field("Id", "string", "", expose_byname=False)
    b.add_field("Order", "long", 0, expose_byname=False)
    b.add_field("Command", "string", None, expose_byname=False)
    b.add_field("Label", "string", None, expose_byname=False)
    b.add_readonly_ref("Slot", SLOT_T, f"$slot:{b.root_key}", expose_byname=False)
    b.dv.append(
        {
            "key": f"{b.p}_order_copy",
            "type": T_VAL_COPY_LONG,
            "fields": {"Source": b.order_ref, "Target": f"$slot-member:{b.root_key}.OrderOffset", "WriteBack": False},
        }
    )
    return {
        "slot": {"key": b.root_key, "name": "ChrCmd"},
        "components": [
            {
                "key": f"{b.p}_space",
                "type": T_DV_SPACE,
                "fields": {"SpaceName": b.space, "OnlyDirectBinding": True},
                "identityFields": ["SpaceName"],
            }
        ],
        "children": [
            {"slot": {"key": f"{b.p}_dv", "name": "DV"}, "components": b.dv},
            {"slot": {"key": f"{b.p}_byid", "name": "WorldById"}, "components": b.byid},
        ],
    }


def build_variant_template() -> dict:
    """Appearance variant set entity (Icon, 4-view Standing, 3D Figure, StateColor) with single auto-switch condition."""
    b = EntityBuilder("tpl_var", "TRPGChrVar", "tpl_chr_variant")
    b.dv.extend(
        [
            {"key": f"{b.p}_has_id", "type": t_vf("bool"), "initialFields": {"Value": False}},
            {
                "key": f"{b.p}_has_id_eq",
                "type": T_VAL_EQ_STR,
                "fields": {"TargetValue": b.id_ref, "Reference": "", "Invert": True, "Target": b.has_id_ref},
            },
        ]
    )
    b.add_field("Id", "string", "", expose_byname=False)
    b.add_field("Name", "string", "差分", expose_byname=False)
    b.add_field("Order", "long", 0, expose_byname=False)
    b.add_readonly_ref("Slot", SLOT_T, f"$slot:{b.root_key}", expose_byname=False)
    b.dv.append(
        {
            "key": f"{b.p}_order_copy",
            "type": T_VAL_COPY_LONG,
            "fields": {"Source": b.order_ref, "Target": f"$slot-member:{b.root_key}.OrderOffset", "WriteBack": False},
        }
    )

    # Single condition & Host evaluation status
    b.add_field("CondStatName", "string", "HP", expose_byname=False)
    b.add_field("CondOp", "int", 0, expose_byname=False)
    b.add_field("CondValue", "string", "", expose_byname=False)
    b.add_field("CondMatched", "bool", False, expose_byname=False)
    b.add_field("ResolvedStatType", "int", -1, expose_byname=False)

    # Identical 4-element appearance set + GeneratedTex
    _add_appearance_fields(b, expose_byname=False)

    return {
        "slot": {"key": b.root_key, "name": "ChrVariant"},
        "components": [
            {
                "key": f"{b.p}_space",
                "type": T_DV_SPACE,
                "fields": {"SpaceName": b.space, "OnlyDirectBinding": True},
                "identityFields": ["SpaceName"],
            }
        ],
        "children": [
            {"slot": {"key": f"{b.p}_dv", "name": "DV"}, "components": b.dv},
            {"slot": {"key": f"{b.p}_byid", "name": "WorldById"}, "components": b.byid},
            *b.extra_children,
        ],
    }


def build_stat_group_template() -> dict:
    b = EntityBuilder("tpl_sgrp", "TRPGChrStatGroup", "tpl_stat_group")
    b.add_common("TRPGChr/Path", "Status", [0.73, 0.39, 0.95, 1.0], "tpl_sgrp_list")
    b.add_field("IsGMOnly", "bool", False)
    return b.build("StatGroup", "tpl_sgrp_list")


def build_stat_template(kind: str, type_code: int, val_type: str, default_val, numeric: bool) -> dict:
    p = f"tpl_stat_{kind}"
    b = EntityBuilder(p, "TRPGChrStat", p)
    b.add_common("TRPGChrStatGroup/Path", f"Stat_{kind}", [0.90, 0.62, 0.31, 1.0], None)

    b.add_field("Type", "int", type_code)
    b.add_field("IsGMOnly", "bool", False)
    val_ref = b.add_field("Value", val_type, default_val)
    vtext_ref = b.add_field("ValueText", "string", driven=True)

    if numeric:
        min_def = 0 if val_type == "int" else 0.0
        max_def = 10 if val_type == "int" else 10.0
        b.add_field("Min", val_type, min_def)
        max_ref = b.add_field("Max", val_type, max_def)
        showmax_ref = b.add_field("ShowMax", "bool", True)
        b.add_field("IsStep10", "bool", False, expose_byname=False)
        b.add_field("IsMinStop", "bool", False, expose_byname=False)
        b.add_field("IsMaxStop", "bool", False, expose_byname=False)

        fmt_k = f"{p}_vtext_fmt"
        sel_k = f"{p}_vtext_sel"
        b.dv.append(
            {
                "key": fmt_k,
                "type": T_FMT,
                "fields": {"Sources": [val_ref, max_ref], "Text": vtext_ref},
            }
        )
        false_fmt = "{0:0.###}" if val_type == "float" else "{0}"
        true_fmt = "{0:0.###}/{1:0.###}" if val_type == "float" else "{0}/{1}"
        b.dv.append(
            {
                "key": sel_k,
                "type": T_BOOL_DRV_STR,
                "fields": {"FalseValue": false_fmt, "TrueValue": true_fmt, "TargetField": f"$member:{fmt_k}.Format"},
            }
        )
        b.dv.append(
            {
                "key": f"{p}_vtext_sel_st",
                "type": T_VAL_COPY_BOOL,
                "fields": {"Source": showmax_ref, "Target": f"$member:{sel_k}.State", "WriteBack": False},
            }
        )
    elif val_type == "bool":
        sel_k = f"{p}_vtext_bool"
        b.dv.append(
            {
                "key": sel_k,
                "type": T_BOOL_DRV_STR,
                "fields": {"FalseValue": "OFF", "TrueValue": "ON", "TargetField": vtext_ref},
            }
        )
        b.dv.append(
            {
                "key": f"{p}_vtext_bool_st",
                "type": T_VAL_COPY_BOOL,
                "fields": {"Source": val_ref, "Target": f"$member:{sel_k}.State", "WriteBack": False},
            }
        )
    else:
        b.dv.append(
            {
                "key": f"{p}_vtext_copy",
                "type": T_VAL_COPY_STR,
                "fields": {"Source": val_ref, "Target": vtext_ref, "WriteBack": False},
            }
        )

    return b.build(f"Stat_{kind}", None)


def build_manifest() -> dict:
    return {
        "schemaVersion": "1",
        "ownership": {"key": "trpg_data_store"},
        "slot": {
            "key": "store_root",
            "name": "TRPGDataStore",
            "parent": workspace_parent("store"),
            "position": [-2.75, 1.35, 4.6],
            "rotation": [0, 0, 0, 1],
            "scale": [1, 1, 1],
        },
        "components": [
            {"key": "store_obj_root", "type": T_OBJ_ROOT},
            {"key": "store_grabbable", "type": T_GRABBABLE, "fields": {"Scalable": True}},
            {
                "key": "store_space",
                "type": T_DV_SPACE,
                "fields": {"SpaceName": "TRPGChrStore", "OnlyDirectBinding": True},
                "identityFields": ["SpaceName"],
            },
        ],
        "children": [
            {
                "slot": {"key": "store_visual", "name": "Visual"},
                "components": [
                    {"key": "vis_box_mesh", "type": T_BOX_MESH, "fields": {"Size": [0.18, 0.18, 0.18]}},
                    {
                        "key": "vis_box_mat",
                        "type": T_PBS,
                        "fields": {
                            "AlbedoColor": [0.09, 0.12, 0.19, 1.0],
                            "EmissiveColor": [0.04, 0.12, 0.22, 1.0],
                            "Smoothness": 0.65,
                            "Metallic": 0.2,
                        },
                    },
                    {
                        "key": "vis_box_renderer",
                        "type": T_MESH_RENDERER,
                        "fields": {"Mesh": "$component:vis_box_mesh", "Materials": ["$component:vis_box_mat"]},
                    },
                    {"key": "vis_box_col", "type": T_BOX_COLLIDER, "fields": {"Size": [0.18, 0.18, 0.18]}},
                ],
                "children": [
                    {
                        "slot": {"key": "store_label", "name": "Label", "position": [0, 0.14, 0]},
                        "components": [
                            {"key": "label_mat", "type": T_TEXT_MAT, "fields": {"Sidedness": "Double"}},
                            {
                                "key": "label_text",
                                "type": T_TEXT_RENDERER,
                                "fields": {
                                    "Text": "TRPGDataStore",
                                    "Size": 0.045,
                                    "Color": [0.88, 0.92, 0.98, 1.0],
                                    "Materials": ["$component:label_mat"],
                                },
                            },
                        ],
                    }
                ],
            },
            {
                "slot": {"key": "store_state", "name": "State"},
                "children": [
                    {
                        "slot": {"key": "st_root_ref", "name": "WorldRootRef"},
                        "components": [
                            {
                                "key": "dv_world_root",
                                "type": t_drv(SLOT_T),
                                "fields": {
                                    "VariableName": "World/TRPG.Chr.Root",
                                    "Reference": "$slot:store_root",
                                    "OverrideOnLink": False,
                                },
                                "identityFields": ["VariableName"],
                            }
                        ],
                    },
                    {
                        "slot": {"key": "st_list_ref", "name": "WorldListRef"},
                        "components": [
                            {
                                "key": "dv_world_list",
                                "type": t_drv(SLOT_T),
                                "fields": {
                                    "VariableName": "World/TRPG.Chr.List",
                                    "Reference": "$slot:data_groups",
                                    "OverrideOnLink": False,
                                },
                                "identityFields": ["VariableName"],
                            }
                        ],
                    },
                    {
                        "slot": {"key": "st_revision", "name": "Revision"},
                        "components": [
                            {"key": "vf_revision", "type": t_vf("int"), "initialFields": {"Value": 1}},
                            {
                                "key": "df_world_revision",
                                "type": t_df("int"),
                                "fields": {
                                    "VariableName": "World/TRPG.Chr.Revision",
                                    "TargetField": "$member:vf_revision.Value",
                                    "OverrideOnLink": False,
                                },
                                "identityFields": ["VariableName"],
                            },
                        ],
                    },
                    {
                        "slot": {"key": "st_next_id", "name": "NextId"},
                        "components": [
                            {"key": "vf_next_id", "type": t_vf("int"), "initialFields": {"Value": 1}},
                            {
                                "key": "df_world_next_id",
                                "type": t_df("int"),
                                "fields": {
                                    "VariableName": "World/TRPG.Chr.NextId",
                                    "TargetField": "$member:vf_next_id.Value",
                                    "OverrideOnLink": False,
                                },
                                "identityFields": ["VariableName"],
                            },
                        ],
                    },
                    {
                        "slot": {"key": "st_list_rev", "name": "ListRevision"},
                        "components": [
                            {"key": "vf_list_rev", "type": t_vf("int"), "initialFields": {"Value": 1}},
                            {
                                "key": "df_world_list_rev",
                                "type": t_df("int"),
                                "fields": {
                                    "VariableName": "World/TRPG.Chr.ListRevision",
                                    "TargetField": "$member:vf_list_rev.Value",
                                    "OverrideOnLink": False,
                                },
                                "identityFields": ["VariableName"],
                            },
                            # Host-serialized clone queue trigger & null slot ref (DuplicateChr & custom ChrGroup/Template AddChr)
                            {"key": "rf_store_null_slot", "type": t_rf(SLOT_T)},
                            {"key": "vf_dup_req_cnt", "type": t_vf("int"), "initialFields": {"Value": 0}},
                            # Keep Templates & Staging inactive declaratively
                            {"key": "vf_store_false", "type": t_vf("bool"), "fields": {"Value": False}},
                            {"key": "cp_tpl_inactive", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_store_false.Value", "Target": "$slot-member:store_templates.IsActive", "WriteBack": False}},
                            {"key": "cp_stg_inactive", "type": T_VAL_COPY_BOOL, "fields": {"Source": "$member:vf_store_false.Value", "Target": "$slot-member:store_staging.IsActive", "WriteBack": False}},
                        ],
                    },
                    {
                        "slot": {"key": "st_last_created", "name": "LastCreated"},
                        "components": [
                            {"key": "rf_last_created", "type": t_rf(SLOT_T)},
                            {
                                "key": "uov_last_created",
                                "type": t_ruo(SLOT_T),
                                "fields": {
                                    "CreateOverrideOnWrite": True,
                                    "ClearOnUserLeave": True,
                                    "PersistentOverrides": False,
                                    "Target": "$member:rf_last_created.Reference",
                                },
                            },
                            {
                                "key": "dr_last_created",
                                "type": t_dr(SLOT_T),
                                "fields": {
                                    "VariableName": "TRPGChrStore/LastCreated",
                                    "TargetReference": "$member:rf_last_created.Reference",
                                    "OverrideOnLink": False,
                                },
                                "identityFields": ["VariableName"],
                            },
                        ],
                    },
                    {
                        "slot": {"key": "st_byid_map", "name": "ByIdMap"},
                        "components": [
                            {"key": "dict_byid", "type": T_REF_DICT_STR_SLOT},
                            {
                                "key": "drv_local_byid",
                                "type": t_drv(SYNC_DICT_STR_SLOT_T),
                                "fields": {
                                    "VariableName": "TRPGChrStore/Map.ById",
                                    "Reference": "$member:dict_byid.References",
                                    "OverrideOnLink": False,
                                },
                                "identityFields": ["VariableName"],
                            },
                            {
                                "key": "drv_world_byid",
                                "type": t_drv(SYNC_DICT_STR_SLOT_T),
                                "fields": {
                                    "VariableName": "World/TRPG.Chr.Map.ById",
                                    "Reference": "$member:dict_byid.References",
                                    "OverrideOnLink": False,
                                },
                                "identityFields": ["VariableName"],
                            },
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "store_data", "name": "Data"},
                "children": [{"slot": {"key": "data_groups", "name": "Groups"}}],
            },
            {
                "slot": {"key": "store_templates", "name": "Templates"},
                "components": [
                    {
                        "key": "tpl_world_blocker",
                        "type": T_DV_SPACE,
                        "fields": {"SpaceName": "World", "OnlyDirectBinding": True},
                        "identityFields": ["SpaceName"],
                    }
                ],
                "children": [
                    build_chr_group_template(),
                    build_chr_template(),
                    build_cmd_template(),
                    build_variant_template(),
                    build_stat_group_template(),
                    build_stat_template("int", 0, "int", 0, numeric=True),
                    build_stat_template("string", 1, "string", None, numeric=False),
                    build_stat_template("text", 2, "string", None, numeric=False),
                    build_stat_template("bool", 3, "bool", False, numeric=False),
                    build_stat_template("float", 4, "float", 0.0, numeric=True),
                    {
                        "slot": {"key": "tpl_dup_req", "name": "TplDupReq"},
                        "components": [
                            {"key": "tpl_dr_space", "type": T_DV_SPACE, "fields": {"SpaceName": "DupReq", "OnlyDirectBinding": True}, "identityFields": ["SpaceName"]},
                            {"key": "tpl_dr_src", "type": t_drv(SLOT_T), "fields": {"VariableName": "DupReq/Src", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                            {"key": "tpl_dr_par", "type": t_drv(SLOT_T), "fields": {"VariableName": "DupReq/Parent", "OverrideOnLink": False}, "identityFields": ["VariableName"]},
                        ],
                    },
                ],
            },
            {
                "slot": {"key": "store_staging", "name": "Staging"},
                "components": [
                    {
                        "key": "staging_world_blocker",
                        "type": T_DV_SPACE,
                        "fields": {"SpaceName": "World", "OnlyDirectBinding": True},
                        "identityFields": ["SpaceName"],
                    }
                ],
            },
            {"slot": {"key": "store_dup_queue", "name": "DupQueue"}},
            {"slot": {"key": "store_flux", "name": "Flux"}},
        ],
        "tests": [
            {
                "name": "store-structure",
                "assertions": [
                    {"target": "$slot:store_root", "exists": True},
                    {"target": "$slot:data_groups", "exists": True},
                    {"target": "$slot:store_templates", "exists": True},
                    {"target": "$member:dv_world_root.VariableName", "expected": "World/TRPG.Chr.Root"},
                    {"target": "$member:dv_world_list.VariableName", "expected": "World/TRPG.Chr.List"},
                    {"target": "$member:df_world_revision.VariableName", "expected": "World/TRPG.Chr.Revision"},
                    {"target": "$member:drv_world_byid.VariableName", "expected": "World/TRPG.Chr.Map.ById"},
                ],
            }
        ],
    }


def main():
    write_manifest(OUT_PATH, build_manifest())


if __name__ == "__main__":
    main()
