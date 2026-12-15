#!/usr/bin/env python3
"""Validate written job-type files against TEMPLATE.md (Hadi 2026-12-15 01:53/01:59).

Checks, per file with `type_id:` front matter:
- required type fields present (incl. standards_groups: group names only, values live in video.json standards{})
- estimated_minutes <= size_bucket in {5,10,20,30,60}; kill_at_minutes == 2*bucket
- body sections 1..5 present (Start/Context/Steps/Done-check/Report)
- instance fields empty in the type file
- video-agnostic: no video names/numbers (Section Zero, beat ids, 13-arrow)
Exit 1 with one line per defect. --test runs planted bad/good cases.
"""
import re, sys
from pathlib import Path

ROOT = Path.home()/"workspace/section-zero/job-types"  # patched copy: point at live types
REQUIRED = ["type_id","group","version","status","kind","owner","default_lane",
            "ready_when","pick_when","do_not_pick_when","inputs","output",
            "estimated_minutes","size_bucket","kill_at_minutes","reviewer",
            "review_method","film_or_system","standards_groups","instance_fill"]
SECTIONS = ["## 1. Start","## 2. Context","## 3. Steps","## 4. Done-check","## 5. Report"]
VIDEO_SPECIFIC = [r"section zero", r"\bB0\d\d\b", r"13[- ]arrow", r"slot[- ]machine"]
BUCKETS = {5,10,20,30,60}

def check_text(name, text):
    errs = []
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return [f"{name}: no front matter"]
    fm, body = m.group(1), text[m.end():]
    fields = dict(re.findall(r"^([a-z_]+):\s*(.*)$", fm, re.M))
    if "type_id" not in fields:
        return []  # proposal/draft in another shape; not a written type yet
    for f in REQUIRED:
        if f not in fields:
            errs.append(f"{name}: missing {f}")
    if "standards_groups" in fields:
        groups = [g.strip() for g in fields["standards_groups"].strip("[]").split(",") if g.strip()]
        bad = [g for g in groups if g not in {"transcript","audio","visual","structure"}]
        if bad: errs.append(f"{name}: standards_groups unknown {bad}")
    try:
        est, bucket, kill = (int(fields[k]) for k in
                             ("estimated_minutes","size_bucket","kill_at_minutes"))
        if bucket not in BUCKETS: errs.append(f"{name}: bucket {bucket} not in {sorted(BUCKETS)}")
        if est > bucket: errs.append(f"{name}: estimated {est} > bucket {bucket}")
        if kill != 2*bucket: errs.append(f"{name}: kill {kill} != 2x bucket {bucket}")
    except (KeyError, ValueError):
        pass  # missing-field errors above already name it
    for s in SECTIONS:
        if s not in body: errs.append(f"{name}: missing section {s}")
    for f in ("instance_id","lifecycle","claimed_by"):
        if fields.get(f, '""') not in ('""', "''", ""):
            errs.append(f"{name}: instance field {f} not empty in type")
    for pat in VIDEO_SPECIFIC:
        if re.search(pat, text, re.I):
            errs.append(f"{name}: video-specific token /{pat}/ (types are video-agnostic)")
    return errs

def main():
    if "--test" in sys.argv:
        good = "---\n" + "\n".join(f"{f}: x" for f in REQUIRED if f != "standards_groups") + \
               "\nstandards_groups: [visual]" + \
               "\nestimated_minutes: 4\nsize_bucket: 5\nkill_at_minutes: 10\n" + \
               'instance_id: ""\nlifecycle: ""\nclaimed_by: ""\n---\n' + \
               "\n".join(SECTIONS) + "\n"
        bad = good.replace("standards_groups: x\n","").replace(
              "kill_at_minutes: 10","kill_at_minutes: 15") + "\nSection Zero B035\n"
        assert check_text("good", good) == [], check_text("good", good)
        got = check_text("bad", bad)
        assert len(got) >= 3, got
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
