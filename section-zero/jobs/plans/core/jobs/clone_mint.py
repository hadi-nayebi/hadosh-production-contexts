#!/usr/bin/env python3
"""clone_mint.py -- remint a test round from a live sibling instance through jobs.py mint.

MINTCRIT (Hadi 2026-12-17 01:30 create -> criticize -> update): critique passes
find rounds pinned to dead/stale inputs; the fix is a new instance minted
through the engine (never a hand edit of lifecycle/source).  This takes the
fill of an existing instance (instance-level keys only: type-file keys and
runtime/lifecycle keys are dropped, mint re-derives them), applies literal
text substitutions and key overrides, re-hashes every `source` path that
exists, and calls `jobs.py mint <TYPE> --fill`.

  clone_mint.py <template_id> <new_id> [--sub OLD=>NEW ...] [--set key=json ...] [--apply]

Substitutions run over the JSON text of the fill (so paths, ids and objective
move together); --set overrides afterwards.  Dry run prints the fill path.
"""
import argparse, glob, json, os, re, subprocess, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.dirname(PLANS)
INST = os.path.join(PLANS, "job_instances")
FILLS = os.path.expanduser("~/workspace/scratch/mintcrit/fills")

RUNTIME = {"lifecycle", "held_on", "held_since", "held_minutes", "held_count", "history", "attempt_history",
           "changes", "claimed_by", "claimed_at", "kill_at", "done_at", "own_minutes", "attempts", "maker_run",
           "side_review", "side_reviews", "review", "reviewed_at", "reviewed_by_fallback", "review_wait_minutes",
           "reassigned_from", "reassigned_to", "reassign_reason", "reassigned_at", "seal_output", "input_sha",
           "chain_strikes", "skill_sha", "style_sha", "critique", "run_by_other_side", "paired_makers",
           "type_version", "redo_of", "deadline", "reassign_check_evidence", "check_evidence", "review_deadline_at", "claim_deadline_at"}

def fm_of(path):
    t = open(path, encoding="utf-8").read()
    return yaml.safe_load(t.split("\n---\n")[0][4:]) or {}

def type_fm(tid):
    for p in glob.glob(os.path.join(PLANS, "job_types", "*", tid + ".md")):
        if "/_later/" in p or "/_reviews/" in p:
            continue
        return fm_of(p)
    raise SystemExit(f"type file for {tid} not found")

def gitsha(p):
    return subprocess.run(["git", "hash-object", p], capture_output=True, text=True, cwd=ROOT).stdout.strip()

def build(template, new_id, subs, sets):
    fm = fm_of(os.path.join(INST, template + ".md"))
    tid = fm["type_id"]
    tf = type_fm(tid)
    # keep instance values; drop keys copied verbatim from the type file (mint re-derives them)
    declared = {k if isinstance(k, str) else list(k)[0] for k in (tf.get("instance_fill") or [])}
    fill = {k: v for k, v in fm.items() if k in declared or k == "instance_id" or
            (k not in RUNTIME and not (k in tf and tf[k] == v))}
    txt = json.dumps(fill, default=str)
    txt = txt.replace(template, new_id)
    for old, new in subs:
        txt = txt.replace(old, new)
    fill = json.loads(txt)
    for k, v in sets:
        fill[k] = v
    fill["instance_id"] = new_id
    # re-hash sources that exist; a missing source refuses (mint-on-unrunnable-input, Hadi 01:24 audit)
    missing = []
    for s in fill.get("source") or []:
        if isinstance(s, dict) and s.get("path"):
            p = os.path.join(ROOT, s["path"])
            if os.path.exists(p):
                s["sha"] = gitsha(p)
            else:
                prod = re.search(r"job_instances/([^/]+)/", s["path"])
                if not (prod and os.path.exists(os.path.join(INST, prod.group(1) + ".md"))):
                    missing.append(s["path"])
    for k in [k for k in fill if k.endswith("_sha") and k[:-4] in fill and isinstance(fill[k[:-4]], str)]:
        p = os.path.join(ROOT, fill[k[:-4]])
        if os.path.exists(p) and len(str(fill[k])) == 40:
            fill[k] = gitsha(p)
    return tid, fill, missing

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("template"); ap.add_argument("new_id")
    ap.add_argument("--sub", action="append", default=[])
    ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    subs = [tuple(s.split("=>", 1)) for s in a.sub]
    sets = [(s.split("=", 1)[0], json.loads(s.split("=", 1)[1])) for s in a.set]
    if os.path.exists(os.path.join(INST, a.new_id + ".md")):
        print("EXISTS", a.new_id); return 0
    tid, fill, missing = build(a.template, a.new_id, subs, sets)
    if missing:
        print("REFUSE missing inputs with no producer:", missing); return 3
    os.makedirs(FILLS, exist_ok=True)
    fp = os.path.join(FILLS, a.new_id + ".json")
    json.dump(fill, open(fp, "w"), indent=1)
    if not a.apply:
        print("DRY", tid, a.new_id, fp); return 0
    r = subprocess.run([sys.executable, "plans/core/jobs/jobs.py", "mint", tid, "--fill", fp],
                       capture_output=True, text=True, cwd=ROOT)
    print("MINT", a.new_id, "exit", r.returncode, (r.stdout + r.stderr).strip()[-600:])
    return r.returncode

if __name__ == "__main__":
    sys.exit(main())
