#!/usr/bin/env python3
"""Validate written job-type files against TEMPLATE.md (Hadi 2026-12-15 01:53/01:59).

Checks, per file with `type_id:` front matter:
- required type fields present (incl. standards_groups: keys only, never values)
- estimated_minutes <= size_bucket in {5,10,20,30,60}; kill_at_minutes == 2*bucket
- body sections 1..5 present (Start/Context/Steps/Done-check/Report)
- instance fields empty in the type file
- video-agnostic: no video names/numbers (Section Zero, beat ids, 13-arrow)
Exit 1 with one line per defect. --test runs planted bad/good cases.
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).parent
REQUIRED = ["type_id","title","group","version","status","kind","owner","default_lane",
            "ready_when","pick_when","do_not_pick_when","inputs","output",
            "estimated_minutes","size_bucket","kill_at_minutes","reviewer",
            "review_method","film_or_system","side_chats","standards_groups","instance_fill"]
SECTIONS = ["## 1. Start","## 2. Context","## 3. Steps","## 4. Done-check","## 5. Report"]
VIDEO_SPECIFIC = [r"section zero", r"\bB0\d\d\b", r"13[- ]arrow", r"slot[- ]machine"]
BUCKETS = {5,10,20,30,60}
LANE_ROLES = {"builder","reviewer","condenser","lead"}  # roles only; lanes.yaml maps role -> each lead's side chats (Noema review 2026-12-15)
TEAM_LANES = {"execute","context","learning","reviews","teamwork","dashboard","converge","dispatcher","storage","noema","ravi"}
GROUPS = {"transcript","audio","visual","structure"}
FLOWS = {"conversation->standards","transcript","transcript->PDF","PDF->assets","assets->JSON","assets+PDF->JSON",
         "JSON->live","A/B","review","ops","transcript->assets","assets->assets"}   # agreed list; assets+PDF->JSON added r-686; transcript->assets + assets->assets added queueQ2 (O5 pack A D1)
COMPARTMENTS = {"video","unit","segment","scene","beat","none"}
CMD_PREFIX = ("python3 ","test ","bash ","sh ","jq ","git ","cmp ","diff ","ffprobe ","grep ")  # a check is a command, never prose

def deliverable_errs(name, raw):
    """n-1654 follow-up: parse deliverables as YAML (flow or JSON style) instead of regex; every deliverable
    carries a runnable `check` that proves the deliverable itself (not the type file), with its operands."""
    import shlex, yaml
    errs = []
    try:
        ds = yaml.safe_load(raw) if raw.strip() else None
    except yaml.YAMLError as e:
        return [f"{name}: deliverables not parseable: {str(e).splitlines()[0]}"]
    if not isinstance(ds, list) or not ds:
        return [f"{name}: no deliverables"]
    for i, d in enumerate(ds):
        chk = d.get("check") if isinstance(d, dict) else None
        if not isinstance(chk, str) or not chk.strip():
            errs.append(f"{name}: deliverable {i} has no check command" + (" (has 'prove' instead)" if isinstance(d, dict) and "prove" in d else "")); continue
        c = chk.strip()
        if not c.startswith(CMD_PREFIX):
            errs.append(f"{name}: deliverable {i} check is prose, not a command: '{c[:50]}'"); continue
        if "check_types.py" in c:
            errs.append(f"{name}: deliverable {i} check proves the type file, not the deliverable"); continue
        try: argv = shlex.split(c)
        except ValueError: argv = c.split()
        ops = [a for a in argv[1:] if not a.startswith("-")]
        if argv[0] == "test" and not ops:
            errs.append(f"{name}: deliverable {i} check '{c}' has no operand")
        if argv[0] == "grep" and len(ops) < 2:
            errs.append(f"{name}: deliverable {i} check '{c[:50]}' greps no file")
    return errs

def check_text(name, text):
    errs = []
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return [f"{name}: no front matter"]
    fm, body = m.group(1), text[m.end():]
    keys = re.findall(r"^([a-z_]+):", fm, re.M)
    dup = sorted({k for k in keys if keys.count(k) > 1})
    if dup: errs.append(f"{name}: duplicate front-matter keys {dup} (stale line beside its replacement)")
    fields = dict(re.findall(r"^([a-z_]+):\s*(.*)$", fm, re.M))
    if "type_id" not in fields:
        return []  # proposal/draft in another shape; not a written type yet
    for f in REQUIRED:
        if f not in fields:
            errs.append(f"{name}: missing {f}")
    try:
        est, bucket, kill = (int(fields[k]) for k in
                             ("estimated_minutes","size_bucket","kill_at_minutes"))
        if bucket not in BUCKETS: errs.append(f"{name}: bucket {bucket} not in {sorted(BUCKETS)}")
        if est > bucket: errs.append(f"{name}: estimated {est} > bucket {bucket}")
        if kill != 2*bucket: errs.append(f"{name}: kill {kill} != 2x bucket {bucket}")
    except (KeyError, ValueError):
        pass  # missing-field errors above already name it
    for g in re.findall(r'"([^"]+)"', fields.get("standards_groups","").split("#")[0]):
        if g not in GROUPS: errs.append(f"{name}: standards group '{g}' not in {sorted(GROUPS)}")
    flow = fields.get("info_flow","").split("#")[0].strip().strip('"')
    if flow and flow not in FLOWS: errs.append(f"{name}: info_flow '{flow}' not in agreed list")
    comp = fields.get("compartment","").split("#")[0].strip().strip('"')
    if comp and comp not in COMPARTMENTS: errs.append(f"{name}: compartment '{comp}' not in {sorted(COMPARTMENTS)}")
    errs += deliverable_errs(name, fields.get("deliverables", ""))
    for s in SECTIONS:
        if s not in body: errs.append(f"{name}: missing section {s}")
    for f in ("instance_id","lifecycle","claimed_by"):
        if fields.get(f, '""') not in ('""', "''", ""):
            errs.append(f"{name}: instance field {f} not empty in type")
    if fields.get("group") != "tldr":  # phase-2 TLDR types are per-lead; catalog types are team-agnostic
        lane = fields.get("default_lane","").strip().strip('"').split("#")[0].strip()
        if lane and lane not in LANE_ROLES:
            errs.append(f"{name}: default_lane '{lane}' is not a role {sorted(LANE_ROLES)}")
        bad = TEAM_LANES & set(re.findall(r"[a-z_]+", fields.get("side_chats","").lower()))
        if bad:
            errs.append(f"{name}: side_chats names team lanes {sorted(bad)}; use roles")
    kinds = [k for k in ("claim","blocked","checkpoint","submit","review","killed",
                         "reactivate","invalidate","condense")
             if re.search(rf"^\s+{k}:", fm, re.M)]
    if len(kinds) >= 4:  # one default git_schema in TEMPLATE; types list only overrides (r-676)
        errs.append(f"{name}: git_schema repeats default kinds {kinds}; overrides only")
    for pat in VIDEO_SPECIFIC:
        if re.search(pat, text, re.I):
            errs.append(f"{name}: video-specific token /{pat}/ (types are video-agnostic)")
    return errs

def main():
    if "--test" in sys.argv:
        good = "---\n" + "\n".join(f"{f}: x" for f in REQUIRED) + \
               "\n" + \
               'instance_id: ""\nlifecycle: ""\nclaimed_by: ""\n---\n' + \
               "\n".join(SECTIONS) + "\n"
        good = good.replace("estimated_minutes: x","estimated_minutes: 4").replace("size_bucket: x","size_bucket: 5").replace("kill_at_minutes: x","kill_at_minutes: 10").replace("default_lane: x","default_lane: builder").replace(
              "group: x","group: json")
        good = re.sub(r"^deliverables: .*$", 'deliverables: [{kind: file, path: "a", check: "test -f plans/a.md"}]', good, flags=re.M) if "deliverables: " in good else good.replace("group: json", 'group: json\ndeliverables: [{kind: file, path: "a", check: "test -f plans/a.md"}]')
        bad = good.replace('instance_id: ""',
              'git_schema:\n  claim: {}\n  blocked: {}\n  submit: {}\n  review: {}\ninstance_id: ""').replace("standards_groups: x\n","").replace(
              "kill_at_minutes: 10","kill_at_minutes: 15").replace(
              "default_lane: builder","default_lane: context") + "\nSection Zero B035\n"
        assert check_text("good", good) == [], check_text("good", good)
        dup = good.replace("group: json", "group: json\ngroup: pdf")
        assert any("duplicate" in e for e in check_text("dup", dup)), check_text("dup", dup)
        got = check_text("bad", bad)
        assert len(got) >= 3, got
        b2 = good.replace('deliverables: [{kind: file, path: "a", check: "test -f plans/a.md"}]', '').replace("group: json", 'group: json\ninfo_flow: "JSON container"\ncompartment: scenes\ndeliverables: [{kind: file, path: "x", check: "pointer resolves"}, {kind: file, path: "y", check: "test -f"}]')
        got2 = check_text("bad2", b2)
        assert sum("info_flow" in e for e in got2) == 1 and sum("compartment" in e for e in got2) == 1 and sum("prose" in e for e in got2) == 1, got2
        assert sum("no operand" in e for e in got2) == 1, got2
        b3 = good.replace('deliverables: [{kind: file, path: "a", check: "test -f plans/a.md"}]', '').replace("group: json", 'group: json\ndeliverables: [{name: output, prove: "check_types.py exit 0"}, {"kind": "file", "path": "s", "check": "grep -q abc"}, {kind: f, path: z, check: "python3 plans/job_types/check_types.py"}, {kind: f, path: ok, check: "test -f plans/x.md"}]')
        got3 = check_text("bad3", b3)
        assert sum("no check" in e for e in got3) == 1 and sum("greps no file" in e for e in got3) == 1 and sum("type file" in e for e in got3) == 1 and len(got3) == 3, got3
        print(f"check_types --test PASS (good clean, bad refused x{len(got)})")
        return 0
    files = sorted(p for p in ROOT.rglob("*.md") if "_writer" not in p.parts)
    errs, checked = [], 0
    for p in files:
        text = p.read_text(errors="replace")
        if re.search(r"^written_by:", text, re.M):  # template-shape written types only; older drafts are starting material
            checked += 1
            errs += check_text(str(p.relative_to(ROOT)), text)
    for e in errs: print("DEFECT", e)
    print(f"check_types: {checked} written type files, {len(errs)} defects")
    return 1 if errs else 0

if __name__ == "__main__":
    sys.exit(main())
