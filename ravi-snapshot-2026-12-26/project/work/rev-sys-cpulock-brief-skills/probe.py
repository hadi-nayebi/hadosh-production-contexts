"""Enumerate cpu.lock/cpulock sentences in custom skills; fail on known-bads.
Usage: probe.py [skills_root]  (default live custom-skills)"""
import pathlib, re, sys
root = pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/home/hatch/workspace/custom-skills")
bad = []
rows = []
for p in sorted(root.glob("*/SKILL.md")):
    for i, line in enumerate(p.read_text().splitlines(), 1):
        if "cpu.lock" in line or "cpulock" in line:
            rows.append((p.parent.name, i, line.strip()[:160]))
            low = line.lower()
            if "cpu-heavy or writing work" in low:
                bad.append(f"{p.parent.name}:{i} superseded 05:43 sentence")
            if re.search(r"(wrap|flock|cpulock)[^;]*kit/ci\.py", low) and "never" not in low and "self-serial" not in low:
                bad.append(f"{p.parent.name}:{i} tells workers to wrap kit/ci.py")
            if re.search(r"(flock|cpulock)[^;]*jobsdb", low) and "never" not in low:
                bad.append(f"{p.parent.name}:{i} tells workers to lock jobsdb")
            if re.search(r"blender[^;]*(under|through|via)[^;]*cpulock", low) and "never" not in low and "non-blender" not in low:
                bad.append(f"{p.parent.name}:{i} puts Blender under cpulock")
for name, i, text in rows:
    print(f"{name}:{i}: {text}")
print(f"rows={len(rows)} skills={len({r[0] for r in rows})}")
# one-home assertions on live shape
build = (root/"worker_build/SKILL.md").read_text() if (root/"worker_build/SKILL.md").exists() else ""
for needle in ["Heavy steps (one home for the cpu.lock rule",
               "jobsdb.py calls, reads and short probes (under ~5 s) never take cpu.lock",
               "never wrap kit/ci.py", "Blender takes blender.lock only"]:
    if needle not in build:
        bad.append(f"worker_build missing: {needle}")
for skill in ["worker_review", "worker_ops", "worker_research"]:
    t = (root/skill/"SKILL.md").read_text() if (root/skill/"SKILL.md").exists() else ""
    if "SYS-CPULOCK-BRIEF-SKILLS" not in t:
        bad.append(f"{skill} missing SYS-CPULOCK-BRIEF-SKILLS line/pointer")
if bad:
    print("FAIL"); [print(" -", b) for b in bad]; sys.exit(1)
print("PASS")
