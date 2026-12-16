#!/usr/bin/env python3
"""types_lint.py — validate job type files against the script contract (generic, video-agnostic).

  types_lint.py [TYPES_DIR]      default plans/job_types (env JOBS_TYPES_DIR)
  types_lint.py --selftest

Checks every job_types/<group>/*.md except README/INDEX/*PROPOSAL*/TEMPLATE/ASSIGNMENT and _writer/.
Exit 0 = no findings, 1 = findings (one line each: <file>: <CODE> <detail>), 2 = usage.
"""
import os, re, sys, glob, tempfile, shutil
import yaml

BUCKETS = (5, 10, 20, 30, 60)
SKIP = re.compile(r"(README|INDEX|PROPOSAL|TEMPLATE|ASSIGNMENT)", re.I)
REQ = {  # field: type(s) — read by jobs.py / lane_wake.py / orch_wake.py, or needed for filtering
    "type_id": str, "title": str, "group": str, "subgroup": str, "version": int, "status": str,
    "kind": str, "children": list, "owner": str, "default_lane": str, "side_chats": list,
    "filter_tags": list, "ready_when": str, "pick_when": str, "do_not_pick_when": str,
    "inputs": list, "output": str, "estimated_minutes": int, "size_bucket": int, "kill_at_minutes": int,
    "reviewer": str, "review_method": str, "film_or_system": str, "skills_to_load": list,
    "standards_groups": list,  # whole groups (transcript|audio|visual|structure) injected at claim, STOP if missing (Hadi 2026-12-15 02:05)
}
INSTANCE = ["instance_id", "type_version", "lifecycle", "held_on", "objective", "source", "target_files",
            "target_paths", "may_create_paths", "depends_on_instances", "parent_instance", "redo_of",
            "deadline", "claimed_by", "claimed_at", "done_at", "own_minutes"]
SECTIONS = [("Start", r"^##\s*(\d+\.\s*)?Start\b"), ("Context gathering", r"^##.*Context gathering"),
            ("Steps", r"^##\s*(\d+\.\s*)?Steps\b"), ("Done-check", r"^##.*Done-check"),
            ("Report", r"^##.*(Report|stamp)"), ("Failure", r"^##.*Failure")]
ALIASES = {"id": "type_id", "category": "group", "owner_role": "owner", "depends_on": "depends_on_instances(?)",
           "own_minutes": "estimated_minutes", "lane": "default_lane", "outputs": "output", "instance_targeting": "instance fields"}

def lint_file(path):
    out = []; f = os.path.relpath(path)
    t = open(path).read()
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", t, re.S)
    if not m: return [f"{f}: NO_FRONT_MATTER"]
    try: fm = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as e: return [f"{f}: BAD_YAML {str(e).splitlines()[0]}"]
    body = m.group(2)
    for k, v in ALIASES.items():
        if k in fm and v.split("(")[0] not in fm: out.append(f"{f}: ALIAS_FIELD '{k}' (contract name: {v})")
    for k, ty in REQ.items():
        if k not in fm: out.append(f"{f}: MISSING {k}"); continue
        if not isinstance(fm[k], ty) or (ty is int and isinstance(fm[k], bool)):
            out.append(f"{f}: TYPE {k} is {type(fm[k]).__name__}, want {ty.__name__}")
    tid = fm.get("type_id")
    if isinstance(tid, str) and os.path.splitext(os.path.basename(path))[0] != tid:
        out.append(f"{f}: FILENAME != type_id {tid} (jobs.type_path globs <TYPE_ID>.md)")
    est = fm.get("estimated_minutes")
    if isinstance(est, int) and not isinstance(est, bool):
        if est > 60 or est <= 0: out.append(f"{f}: ESTIMATE {est} not in 1..60 (split first)")
        else:
            b = next(x for x in BUCKETS if est <= x)
            if fm.get("size_bucket") != b: out.append(f"{f}: BUCKET {fm.get('size_bucket')} want {b} for {est} min")
            if fm.get("kill_at_minutes") != 2 * b: out.append(f"{f}: KILL_AT {fm.get('kill_at_minutes')} want {2*b}")
    kind = fm.get("kind")
    if kind not in ("atomic", "composite"): out.append(f"{f}: KIND '{kind}' not atomic|composite")
    if kind == "composite" and not fm.get("children"): out.append(f"{f}: COMPOSITE_NO_CHILDREN")
    if kind == "atomic" and fm.get("children"): out.append(f"{f}: ATOMIC_WITH_CHILDREN")
    if "side_chats" in fm and isinstance(fm["side_chats"], list) and not fm["side_chats"]: out.append(f"{f}: SIDE_CHATS_EMPTY")
    dl = fm.get("default_lane")
    if isinstance(dl, str) and (dl.startswith("<") or not dl): out.append(f"{f}: DEFAULT_LANE placeholder '{dl}' (orch_wake counts queue by default_lane)")
    if isinstance(dl, str) and isinstance(fm.get("side_chats"), list) and fm["side_chats"] and dl not in fm["side_chats"] and not dl.startswith("<"):
        out.append(f"{f}: DEFAULT_LANE '{dl}' not in side_chats")
    if isinstance(fm.get("filter_tags"), list) and not fm["filter_tags"]: out.append(f"{f}: FILTER_TAGS_EMPTY")
    if fm.get("film_or_system") not in (None, "film", "system"): out.append(f"{f}: FILM_OR_SYSTEM '{fm.get('film_or_system')}'")
    if fm.get("owner") not in (None, "lane", "main", "adhoc"): out.append(f"{f}: OWNER '{fm.get('owner')}' not lane|main|adhoc")
    for k in INSTANCE:
        if k not in fm: out.append(f"{f}: INSTANCE_FIELD_MISSING {k}")
        elif fm[k] not in ("", [], None, 0): out.append(f"{f}: INSTANCE_FIELD_FILLED {k} (types leave instance fields empty)")
    for name, rx in SECTIONS:
        if not re.search(rx, body, re.M | re.I): out.append(f"{f}: SECTION_MISSING {name}")
    return out

def lint_dir(root):
    files = [p for p in sorted(glob.glob(os.path.join(root, "*", "*.md")))
             if "/_writer/" not in p and "/lanes/" not in p and not SKIP.search(os.path.basename(p))]
    findings = []; ids = {}
    for p in files:
        findings += lint_file(p)
        try:
            fm = yaml.safe_load(re.match(r"^---\n(.*?)\n---", open(p).read(), re.S).group(1)) or {}
            tid = fm.get("type_id") or fm.get("id")
            if tid in ids: findings.append(f"{os.path.relpath(p)}: DUPLICATE type_id {tid} (also {ids[tid]})")
            ids[tid] = os.path.relpath(p)
        except Exception: pass
    return files, findings

GOOD = """---
type_id: T-OK
title: "ok"
group: json
subgroup: audio-line
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: context
side_chats: ["context"]
filter_tags: ["json"]
ready_when: "x"
pick_when: "x"
do_not_pick_when: "x"
inputs: ["x"]
output: "x"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "x"
film_or_system: film
skills_to_load: []
standards_groups: []
instance_id: ""
type_version: ""
lifecycle: ""
held_on: ""
objective: ""
source: []
target_files: []
target_paths: []
may_create_paths: []
depends_on_instances: []
parent_instance: ""
redo_of: ""
deadline: ""
claimed_by: ""
claimed_at: ""
done_at: ""
own_minutes: ""
---
## 1. Start
## 2. Context gathering
## 3. Steps
## 4. Done-check
## 5. Report + git stamp
## 6. Failure
"""

def selftest():
    d = tempfile.mkdtemp(); g = os.path.join(d, "json"); os.makedirs(g); ok = 0
    def run(name, text, expect):
        p = os.path.join(g, name + ".md"); open(p, "w").write(text)
        r = lint_file(p); os.remove(p)
        hit = [x for x in r if expect in x] if expect else r
        assert (bool(hit) if expect else not r), f"{name}: expected {expect or 'clean'}, got {r}"
        return 1
    ok += run("T-OK", GOOD, None)
    ok += run("T-OK", GOOD.replace("estimated_minutes: 8", "estimated_minutes: {min: 5, peak: 8, max: 10}"), "TYPE estimated_minutes")
    ok += run("T-OK", GOOD.replace("estimated_minutes: 8\nsize_bucket: 10\nkill_at_minutes: 20", "estimated_minutes: 75\nsize_bucket: 60\nkill_at_minutes: 120"), "ESTIMATE 75")
    ok += run("T-OK", GOOD.replace("kill_at_minutes: 20", "kill_at_minutes: 16"), "KILL_AT")
    ok += run("T-OK", GOOD.replace("size_bucket: 10", "size_bucket: 5"), "BUCKET")
    ok += run("T-OK", GOOD.replace("kind: atomic", "kind: composite"), "COMPOSITE_NO_CHILDREN")
    ok += run("T-OK", GOOD.replace("kind: atomic", "kind: leaf"), "KIND")
    ok += run("T-OK", GOOD.replace('side_chats: ["context"]', "side_chats: []"), "SIDE_CHATS_EMPTY")
    ok += run("T-OK", GOOD.replace('objective: ""', 'objective: "do it"'), "INSTANCE_FIELD_FILLED objective")
    ok += run("T-OK", GOOD.replace("## 6. Failure\n", ""), "SECTION_MISSING Failure")
    ok += run("T-OK", GOOD.replace("type_id: T-OK", "id: T-OK"), "ALIAS_FIELD 'id'")
    ok += run("T-BAD", GOOD, "FILENAME")
    ok += run("T-OK", GOOD.replace("default_lane: context", "default_lane: <lane>"), "DEFAULT_LANE placeholder")
    ok += run("T-OK", "no front matter", "NO_FRONT_MATTER")
    shutil.rmtree(d); print(f"selftest PASS {ok}/{ok}")

if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest(); sys.exit(0)
    root = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("JOBS_TYPES_DIR", "plans/job_types")
    if not os.path.isdir(root): print(f"usage: types_lint.py [TYPES_DIR]  ({root} not found)"); sys.exit(2)
    files, findings = lint_dir(root)
    for x in findings: print(x)
    bad = len({x.split(":")[0] for x in findings})
    print(f"# {len(files)} type files, {len(findings)} findings, {bad} files with findings, {len(files)-bad} clean")
    sys.exit(1 if findings else 0)
