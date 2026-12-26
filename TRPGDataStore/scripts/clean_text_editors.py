#!/usr/bin/env python3
"""Remove unused auto-attached duplicate TextEditors and enforce consistent TextEditor settings.

FrooxEngine.UIX.TextField.OnAttach() automatically attaches a second unreferenced TextEditor
on the same slot when resoloop creates TextEditor + TextField. Run this after `resoloop apply`
to keep strictly one active TextEditor per slot across templates and live instances:
- Regular text inputs: Undo=True, FinishHandling=NullOnWhitespace
- Numeric inputs (with IntTextEditorParser / FloatTextEditorParser): Undo=False, FinishHandling=LeaveAsIs
  so remote ParsedValue syncs do not pollute every client's Undo history.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent


def resolve_url() -> str:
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


URL = resolve_url()


NODE_CLEAN = r'''
const url = process.env.RESONITE_LINK_URL || "ws://localhost:4242";
const ws = new WebSocket(url);
let idc = 1;
const req = (m) => new Promise((res, rej) => {
  const mid = "m" + (idc++);
  m.messageId = mid;
  const timer = setTimeout(() => {
    ws.removeEventListener("message", h);
    rej(new Error(`Timeout waiting for ${m.$type} (${mid})`));
  }, 30000);
  const h = (ev) => {
    const d = JSON.parse(ev.data);
    if (d.sourceMessageId === mid) {
      clearTimeout(timer);
      ws.removeEventListener("message", h);
      res(d);
    }
  };
  ws.addEventListener("message", h);
  ws.send(JSON.stringify(m));
});

const connectTimer = setTimeout(() => {
  console.error(`Failed to connect to ResoniteLink at ${url} within 15s`);
  process.exit(1);
}, 15000);

ws.addEventListener("error", (ev) => {
  clearTimeout(connectTimer);
  console.error(`WebSocket error connecting to ${url}:`, ev.message || ev.type);
  process.exit(1);
});

async function runBatch(ops, chunkSize = 64) {
  const responses = [];
  for (let i = 0; i < ops.length; i += chunkSize) {
    const chunk = ops.slice(i, i + chunkSize);
    const r = await req({$type: "dataModelOperationBatch", operations: chunk});
    if (!r.success || !Array.isArray(r.responses)) {
      throw new Error(`dataModelOperationBatch failed: ${r.errorInfo || "no responses"}`);
    }
    responses.push(...r.responses);
  }
  return responses;
}

async function fetchFullTree(slotId, depth = 32) {
  const r = await req({$type: "getSlot", slotId, depth, includeComponentData: true});
  if (!r.success || !r.data) return null;
  return r.data;
}

async function collectOps(slot, ops, verifyTargets, stats) {
  if (!slot) return;
  if (slot.isReferenceOnly && slot.id) {
    slot = await fetchFullTree(slot.id, 32);
    if (!slot) return;
  }
  const slotName = (slot.name && slot.name.value) || "";
  // ProtoFlux containers never hold UIX TextField/TextEditor pairs.
  if (slotName === "Flux" || slotName.endsWith(".pg")) return;

  const comps = slot.components || [];
  const editors = comps.filter(c => c.componentType === "[FrooxEngine]FrooxEngine.TextEditor");
  const fields = comps.filter(c => c.componentType === "[FrooxEngine]FrooxEngine.UIX.TextField");
  const hasNumParser = comps.some(
    c => c.componentType === "[FrooxEngine]FrooxEngine.IntTextEditorParser"
      || c.componentType === "[FrooxEngine]FrooxEngine.FloatTextEditorParser"
  );

  if (editors.length > 0) {
    const usedIds = new Set();
    for (const tf of fields) {
      const edRef = tf.members && tf.members.Editor && tf.members.Editor.targetId;
      if (edRef) usedIds.add(edRef);
    }
    const wantUndo = !hasNumParser;
    const wantFinish = hasNumParser ? "LeaveAsIs" : "NullOnWhitespace";
    for (const ed of editors) {
      const hasText = Boolean(ed.members && ed.members.Text && ed.members.Text.targetId);
      const isUsed = usedIds.has(ed.id);
      if (editors.length > 1 && !isUsed && !hasText) {
        ops.push({kind: "remove", op: {$type: "removeComponent", componentId: ed.id}, id: ed.id});
        continue;
      }
      stats.kept++;
      const curUndo = ed.members && ed.members.Undo && ed.members.Undo.value;
      const curFinish = ed.members && ed.members.FinishHandling && ed.members.FinishHandling.value;
      if (curUndo !== wantUndo || curFinish !== wantFinish) {
        ops.push({
          kind: "update",
          id: ed.id,
          op: {
            $type: "updateComponent",
            data: {
              id: ed.id,
              members: {
                Undo: {$type: "bool", value: wantUndo},
                FinishHandling: {$type: "enum", value: wantFinish, enumType: "FinishAction"}
              }
            }
          }
        });
      }
    }
    if (editors.length > 1) {
      verifyTargets.push({slotId: slot.id, name: slotName});
    }
  }
  for (const ch of slot.children || []) {
    await collectOps(ch, ops, verifyTargets, stats);
  }
}

async function cleanRoot(rootId) {
  const stats = {removed: 0, updated: 0, kept: 0, multiRemaining: [], errors: []};
  const rootSlot = await fetchFullTree(rootId, 32);
  if (!rootSlot) return stats;
  const ops = [];
  const verifyTargets = [];
  await collectOps(rootSlot, ops, verifyTargets, stats);
  if (ops.length > 0) {
    const responses = await runBatch(ops.map(x => x.op));
    for (let i = 0; i < ops.length; i++) {
      const item = ops[i];
      const resp = responses[i];
      if (resp && resp.success) {
        if (item.kind === "remove") stats.removed++;
        else stats.updated++;
      } else {
        stats.errors.push(`${item.kind} ${item.id}: ${(resp && resp.errorInfo) || "failed"}`);
      }
    }
  }
  if (verifyTargets.length > 0) {
    const verifyResps = await runBatch(
      verifyTargets.map(t => ({$type: "getSlot", slotId: t.slotId, depth: 0, includeComponentData: false}))
    );
    for (let i = 0; i < verifyTargets.length; i++) {
      const t = verifyTargets[i];
      const check = verifyResps[i];
      if (!check || !check.success || !check.data) {
        stats.errors.push(`verify ${t.slotId}: ${(check && check.errorInfo) || "getSlot failed"}`);
      } else {
        const rem = (check.data.components || []).filter(c => c.componentType === "[FrooxEngine]FrooxEngine.TextEditor").length;
        if (rem !== 1) stats.multiRemaining.push({slot: t.name, id: t.slotId, count: rem});
      }
    }
  }
  return stats;
}

ws.addEventListener("open", async () => {
  clearTimeout(connectTimer);
  try {
    const roots = JSON.parse(process.env.TARGET_ROOTS);
    const out = {};
    for (const [name, rootId] of Object.entries(roots)) {
      out[name] = await cleanRoot(rootId);
    }
    console.log(JSON.stringify(out, null, 2));
    for (const s of Object.values(out)) {
      if (s.errors.length > 0 || s.multiRemaining.length > 0) {
        process.exitCode = 1;
      }
    }
  } catch (e) {
    console.error(e);
    process.exitCode = 1;
  } finally {
    ws.close();
  }
});
'''


def main():
    # Only items containing UIX.TextField need duplicate TextEditor cleanup
    state_map = {
        "TRPGCharacterPanel": (BASE / ".resoloop/state/trpg_character_panel.json", "pnl_root"),
        "TRPGCharacterSheet": (BASE / ".resoloop/state/trpg_character_sheet.json", "pnl_root"),
        "TRPGCharacterToken": (BASE / ".resoloop/state/trpg_character_token.json", "tok_root"),
        "TRPGInitiativeTracker": (BASE / ".resoloop/state/trpg_initiative_tracker.json", "ini_root"),
        "TRPGDesktopHud": (BASE / ".resoloop/state/trpg_desktop_hud.json", "root"),
    }
    roots = {}
    for name, (st_path, key) in state_map.items():
        if st_path.exists():
            data = json.loads(st_path.read_text(encoding="utf-8"))
            if key in data.get("slots", {}):
                roots[name] = data["slots"][key]["id"]
    if not roots:
        print("Error: no applied ResoLoop state files found under .resoloop/state/", file=sys.stderr)
        sys.exit(1)
    env = {**os.environ, "RESONITE_LINK_URL": URL, "TARGET_ROOTS": json.dumps(roots)}
    p = subprocess.run(["node", "-e", NODE_CLEAN], env=env, text=True)
    sys.exit(p.returncode)


if __name__ == "__main__":
    main()
