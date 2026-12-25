#!/usr/bin/env python3
"""Generate content/workspace.json creating the Root/TRPGTools workspace container and per-item slots."""
from __future__ import annotations

from pathlib import Path
from uix_helpers import SLOT_T, WORKSPACE_CONTAINERS, WORKSPACE_NAME, t_drv, write_manifest

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT_DIR / "content" / "workspace.json"


def build_manifest() -> dict:
    children = []
    for slug, name in WORKSPACE_CONTAINERS.items():
        node: dict = {
            "slot": {
                "key": f"ws_{slug}",
                "name": name,
                "position": [0.0, 0.0, 0.0],
                "rotation": [0.0, 0.0, 0.0, 1.0],
                "scale": [1.0, 1.0, 1.0],
            }
        }
        if slug == "tokens":
            node["components"] = [
                {
                    "key": "ws_tokens_spawn_dv",
                    "type": t_drv(SLOT_T),
                    "fields": {
                        "VariableName": "World/TRPG.Token.SpawnRoot",
                        "Reference": "$slot:ws_tokens",
                        "OverrideOnLink": False,
                    },
                    "identityFields": ["VariableName"],
                }
            ]
        elif slug == "figures":
            node["components"] = [
                {
                    "key": "ws_figures_root_dv",
                    "type": t_drv(SLOT_T),
                    "fields": {
                        "VariableName": "World/TRPG.Figure.Root",
                        "Reference": "$slot:ws_figures",
                        "OverrideOnLink": False,
                    },
                    "identityFields": ["VariableName"],
                }
            ]
        children.append(node)

    return {
        "schemaVersion": "1",
        "ownership": {"key": "trpg_tools_workspace"},
        "slot": {
            "key": "ws_root",
            "name": WORKSPACE_NAME,
            "parent": "Root",
            "position": [0.0, 0.0, 0.0],
            "rotation": [0.0, 0.0, 0.0, 1.0],
            "scale": [1.0, 1.0, 1.0],
        },
        "children": children,
        "tests": [
            {
                "name": "workspace-structure",
                "assertions": [
                    {"target": "$slot:ws_root", "exists": True},
                    *[{"target": f"$slot:ws_{slug}", "exists": True} for slug in WORKSPACE_CONTAINERS],
                ],
            }
        ],
    }


def main():
    write_manifest(OUT_PATH, build_manifest())


if __name__ == "__main__":
    main()
