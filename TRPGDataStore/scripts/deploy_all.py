#!/usr/bin/env python3
"""Parallel deployment helper for the TRPGDataStore suite.

Runs ResoLoop `apply` and `flux deploy-manifest` across independent items in parallel
while respecting cross-item dependencies (workspace -> apply -> clean_text_editors ->
core Flux -> view Flux -> final clean_text_editors).
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import subprocess
import sys
import time

BASE = Path(__file__).resolve().parent.parent

ALL_ITEMS = [
    "store",
    "player-config",
    "panel",
    "character-sheet",
    "token",
    "initiative",
    "desktop-hud",
]

GEN_SCRIPTS = {
    "workspace": "scripts/gen_workspace.py",
    "store": "scripts/gen_store.py",
    "player-config": "scripts/gen_player_config.py",
    "panel": "scripts/gen_panel.py",
    "character-sheet": "scripts/gen_character_sheet.py",
    "token": "scripts/gen_token.py",
    "initiative": "scripts/gen_initiative.py",
    "desktop-hud": "scripts/gen_desktop_hud.py",
}

CORE_FLUX_ITEMS = ["store", "player-config"]
VIEW_FLUX_ITEMS = ["panel", "character-sheet", "token", "initiative", "desktop-hud"]

DESKTOP_HUD_TPL_MANIFESTS = [
    "flux/desktop-hud-card.flux.json",
    "flux/desktop-hud-bar.flux.json",
    "flux/desktop-hud-text.flux.json",
    "flux/desktop-hud-badge.flux.json",
]


def _resolve_url() -> str:
    env_url = os.environ.get("RESONITE_LINK_URL")
    if env_url:
        return env_url
    cfg_path = BASE / ".resoloop.json"
    if cfg_path.exists():
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            if cfg.get("resoniteLinkUrl"):
                return str(cfg["resoniteLinkUrl"])
        except Exception:
            pass
    return "ws://localhost:4242"


def _run_cmd(label: str, cmd: list[str], env: dict[str, str]) -> tuple[str, float, int, str, str]:
    t0 = time.monotonic()
    p = subprocess.run(cmd, cwd=BASE, env=env, capture_output=True, text=True)
    dt = time.monotonic() - t0
    return label, dt, p.returncode, p.stdout, p.stderr


def _print_result(label: str, dt: float, rc: int, stdout: str, stderr: str) -> None:
    status = "OK" if rc == 0 else f"FAIL(rc={rc})"
    print(f"  [{status:10s}] {dt:6.2f}s  {label}", flush=True)
    if rc != 0:
        if stdout.strip():
            print(f"    stdout: {stdout.strip()[:600]}", file=sys.stderr, flush=True)
        if stderr.strip():
            print(f"    stderr: {stderr.strip()[:600]}", file=sys.stderr, flush=True)


def _run_parallel(tasks: list[tuple[str, list[str]]], jobs: int, env: dict[str, str]) -> list[tuple[str, float, int]]:
    results: list[tuple[str, float, int]] = []
    if not tasks:
        return results
    workers = max(1, min(jobs, len(tasks)))
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(_run_cmd, label, cmd, env) for label, cmd in tasks]
        for fut in as_completed(futs):
            label, dt, rc, stdout, stderr = fut.result()
            _print_result(label, dt, rc, stdout, stderr)
            results.append((label, dt, rc))
    failed = [r for r in results if r[2] != 0]
    if failed:
        names = ", ".join(r[0] for r in failed)
        raise RuntimeError(f"Failed tasks: {names}")
    return results


def _clean_workspace_and_state(env: dict[str, str]) -> None:
    """Remove Root/TRPGTools in Resonite and clear local deploy state files."""
    url = _resolve_url()
    node_code = r"""
const url = process.env.RESONITE_LINK_URL;
const ws = new WebSocket(url);
let idc = 1;
const req = (m) => new Promise((res, rej) => {
  const mid = "c" + (idc++);
  m.messageId = mid;
  const h = (ev) => {
    const d = JSON.parse(ev.data);
    if (d.sourceMessageId === mid) { ws.removeEventListener("message", h); res(d); }
  };
  ws.addEventListener("message", h);
  ws.send(JSON.stringify(m));
});
ws.addEventListener("open", async () => {
  try {
    const root = await req({$type: "getSlot", slotId: "Root", depth: 1, includeComponentData: false});
    const matches = (root.data && root.data.children || []).filter(c => c.name && c.name.value === "TRPGTools");
    for (const m of matches) {
      const rm = await req({$type: "removeSlot", slotId: m.id});
      console.log(`Removed TRPGTools (${m.id}): success=${rm.success}`);
    }
    if (matches.length === 0) console.log("No existing Root/TRPGTools slot found.");
  } finally {
    ws.close();
  }
});
ws.addEventListener("error", (e) => { console.error(e); process.exit(1); });
"""
    t0 = time.monotonic()
    p = subprocess.run(["node", "-e", node_code], env={**env, "RESONITE_LINK_URL": url}, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"Clean failed: {p.stderr or p.stdout}")
    for line in p.stdout.strip().splitlines():
        print(f"  {line}", flush=True)

    state_dir = BASE / ".resoloop" / "state"
    removed_files = 0
    if state_dir.is_dir():
        for f in state_dir.glob("*.json"):
            f.unlink()
            removed_files += 1
    flux_dir = BASE / "flux"
    for f in flux_dir.glob("*.deploy-state.json"):
        f.unlink()
        removed_files += 1
    print(f"  Cleared {removed_files} local state file(s) in {time.monotonic() - t0:.2f}s", flush=True)


def _deploy_desktop_hud_flux(jobs: int, env: dict[str, str]) -> list[tuple[str, float, int]]:
    """Deploy the 4 desktop-hud template manifests first, then the main DesktopHud manifest."""
    tpl_tasks = [
        (Path(m).name, ["resoloop", "flux", "deploy-manifest", m, "--json"])
        for m in DESKTOP_HUD_TPL_MANIFESTS
    ]
    res = _run_parallel(tpl_tasks, jobs=min(jobs, 4), env=env)
    label, dt, rc, stdout, stderr = _run_cmd(
        "desktop-hud.flux.json",
        ["resoloop", "flux", "deploy-manifest", "flux/desktop-hud.flux.json", "--json"],
        env,
    )
    _print_result(label, dt, rc, stdout, stderr)
    if rc != 0:
        raise RuntimeError("Failed task: desktop-hud.flux.json")
    res.append((label, dt, rc))
    return res


def main() -> int:
    parser = argparse.ArgumentParser(description="Deploy TRPGDataStore suite in parallel.")
    parser.add_argument("-j", "--jobs", type=int, default=3, help="Max concurrent ResoLoop processes (default: 3)")
    parser.add_argument("--clean", action="store_true", help="Remove Root/TRPGTools and local state files before deploying")
    parser.add_argument("--regenerate", action="store_true", help="Run scripts/gen_*.py before applying")
    parser.add_argument("--skip-apply", action="store_true", help="Skip resoloop apply phase")
    parser.add_argument("--skip-flux", action="store_true", help="Skip resoloop flux deploy-manifest phase")
    parser.add_argument("--skip-clean", action="store_true", help="Skip clean_text_editors.py passes")
    parser.add_argument("--items", type=str, default="", help=f"Comma-separated subset of items ({','.join(ALL_ITEMS)})")
    args = parser.parse_args()

    selected = [x.strip() for x in args.items.split(",") if x.strip()] if args.items else list(ALL_ITEMS)
    unknown = [x for x in selected if x not in ALL_ITEMS]
    if unknown:
        print(f"Unknown item(s): {', '.join(unknown)}. Valid: {', '.join(ALL_ITEMS)}", file=sys.stderr)
        return 2

    env = os.environ.copy()
    env.setdefault("DOTNET_ROLL_FORWARD", "Major")

    total_t0 = time.monotonic()
    timings: list[tuple[str, float]] = []

    if args.clean:
        print("== Phase 0: Clean Root/TRPGTools & local state ==", flush=True)
        t0 = time.monotonic()
        _clean_workspace_and_state(env)
        timings.append(("clean", time.monotonic() - t0))

    if args.regenerate:
        print("== Phase 1: Regenerate manifests ==", flush=True)
        t0 = time.monotonic()
        gen_targets = ["workspace"] + selected
        tasks = [(f"gen:{name}", [sys.executable, GEN_SCRIPTS[name]]) for name in gen_targets]
        _run_parallel(tasks, jobs=max(args.jobs, 4), env=env)
        timings.append(("regenerate", time.monotonic() - t0))

    if not args.skip_apply:
        print("== Phase 2: Apply workspace & item manifests ==", flush=True)
        t0 = time.monotonic()
        label, dt, rc, stdout, stderr = _run_cmd(
            "apply:workspace", ["resoloop", "apply", "content/workspace.json", "--brief", "--json"], env
        )
        _print_result(label, dt, rc, stdout, stderr)
        if rc != 0:
            return 1
        apply_tasks = [
            (f"apply:{item}", ["resoloop", "apply", f"content/{item}.json", "--brief", "--json"])
            for item in selected
        ]
        _run_parallel(apply_tasks, jobs=args.jobs, env=env)
        timings.append(("apply", time.monotonic() - t0))

    if not args.skip_clean and not args.skip_apply:
        print("== Phase 3: Clean duplicate TextEditors (pre-Flux) ==", flush=True)
        t0 = time.monotonic()
        label, dt, rc, stdout, stderr = _run_cmd(
            "clean_text_editors (pre)", [sys.executable, "scripts/clean_text_editors.py"], env
        )
        _print_result(label, dt, rc, stdout, stderr)
        if rc != 0:
            return 1
        timings.append(("clean_text_editors (pre)", time.monotonic() - t0))

    if not args.skip_flux:
        print("== Phase 4: Deploy Flux manifests ==", flush=True)
        t0 = time.monotonic()
        core_selected = [x for x in CORE_FLUX_ITEMS if x in selected]
        if core_selected:
            core_tasks = [
                (f"flux:{item}", ["resoloop", "flux", "deploy-manifest", f"flux/{item}.flux.json", "--json"])
                for item in core_selected
            ]
            _run_parallel(core_tasks, jobs=args.jobs, env=env)

        view_selected = [x for x in VIEW_FLUX_ITEMS if x in selected]
        if view_selected:
            regular_views = [x for x in view_selected if x != "desktop-hud"]
            has_hud = "desktop-hud" in view_selected
            workers = max(1, min(args.jobs, len(regular_views) + (1 if has_hud else 0)))
            with ThreadPoolExecutor(max_workers=workers) as ex:
                futs = []
                for item in regular_views:
                    futs.append(
                        ex.submit(
                            _run_cmd,
                            f"flux:{item}",
                            ["resoloop", "flux", "deploy-manifest", f"flux/{item}.flux.json", "--json"],
                            env,
                        )
                    )
                hud_fut = ex.submit(_deploy_desktop_hud_flux, args.jobs, env) if has_hud else None
                failures: list[str] = []
                for fut in as_completed(futs):
                    label, dt, rc, stdout, stderr = fut.result()
                    _print_result(label, dt, rc, stdout, stderr)
                    if rc != 0:
                        failures.append(label)
                if hud_fut is not None:
                    hud_fut.result()
                if failures:
                    raise RuntimeError(f"Failed Flux tasks: {', '.join(failures)}")
        timings.append(("flux", time.monotonic() - t0))

    if not args.skip_clean:
        print("== Phase 5: Clean duplicate TextEditors (post-Flux) ==", flush=True)
        t0 = time.monotonic()
        label, dt, rc, stdout, stderr = _run_cmd(
            "clean_text_editors (post)", [sys.executable, "scripts/clean_text_editors.py"], env
        )
        _print_result(label, dt, rc, stdout, stderr)
        if rc != 0:
            return 1
        timings.append(("clean_text_editors (post)", time.monotonic() - t0))

    total_dt = time.monotonic() - total_t0
    print("\n== Summary ==", flush=True)
    for name, dt in timings:
        print(f"  {name:28s}: {dt:6.2f}s")
    print(f"  {'TOTAL':28s}: {total_dt:6.2f}s ({total_dt / 60:.2f} min)", flush=True)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
