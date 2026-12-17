#!/usr/bin/env python3
"""lessons.py — every completed run leaves a lesson (Hadi 2026-12-16 12:29, DESIGN_LOG D28).

"any completed job will be condensed to learn from it and improve the skill, improve the instruction
layer, and improve any other aspects that lag… If it doesn't make you more effective, you haven't done it."

Sources (since a watermark, test AND production runs):
  1. lane TLDRs plans/hq/lane_tldr/<Lane>/<stamp>.md: the `findings:` line, split into F1..Fn, each with
     its [L:<layer>] tag; attributed to the type of the instance on the `picked:` line, or to
     OPS-LANE-TLDR when nothing was picked (a lane-level finding: starvation, picker, cron).
  2. instance history (job_instances/*.md): every ->REJECTED / ->KILLED / ->BLOCKED / ->ESCALATED reason.
Same lesson = same type + layer + normalized wording (ids, numbers, paths, hashes stripped; first 8 content words).
ACTION = a lesson seen >=2 times whose layer shows NO landed change since its first sighting:
  fm/body/check/tldr/respond -> the type file's version is still the version the first sighting ran
                                (tldr/respond read OPS-LANE-TLDR / OPS-LANE-RESPOND)
  picker/engine/mint          -> no git commit to lane_wake.py / jobs.py+jobcommit.py / mint_followons.py after it
  cron/input/unknown          -> no machine-readable change record: ACTION until a human closes it in LESSONS_DONE.json
Also per type: runs, redo rate (instances REJECTED or re-minted -R), kill rate (any ->KILLED).

Outputs: plans/plan/LESSONS_BY_TYPE.md (grouped per type) and plans/plan/strategy_inputs.json (dashboard S4/S5).
Usage: python3 plans/core/jobs/lessons.py [--since 2026-12-16T00:00:00Z] [--write] | --selftest
"""
import os, re, sys, json, glob, subprocess
from collections import defaultdict, Counter

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))
REPO = os.path.expanduser("~/workspace/section-zero/repo")
REPO_PREFIX = "section-zero/jobs/plans/"
TAG = re.compile(r"\[L:([a-z ]+?)\]")
LAYER_FILES = {"picker": ["core/jobs/lane_wake.py"], "engine": ["core/jobs/jobs.py", "context/jobcommit.py"],
               "mint": ["core/jobs/mint_followons.py"]}
TYPE_LAYERS = {"fm", "body", "check"}
LANE_TYPE = {"tldr": "OPS-LANE-WAKEUP", "wakeup": "OPS-LANE-WAKEUP", "respond": "OPS-LANE-RESPOND"}  # WAKEUP rename (D61): worker type renamed from OPS-LANE-TLDR
STOP = set("the a an of to in on at for and or is are was be by with from as it this that its into not no than then still per".split())
BAD_STATES = ("REJECTED", "KILLED", "BLOCKED", "ESCALATED")

def fm_of(path):
    import yaml
    t = open(path, encoding="utf-8", errors="replace").read()
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    try: return (yaml.safe_load(m.group(1)) or {}) if m else {}
    except Exception: return {}

def norm(text):
    t = text.lower()
    t = re.sub(r"\[l:[^\]]*\]", " ", t)
    t = re.sub(r"\b(f\d+|r-?\d+|n-?\d+|v\d+|u\d+(s\d+)?(p\d+)?|b\d+(\.\d+)?|p\d+|s\d+|tldr-\d+\w*|queuer\d+)\b", " ", t)
    t = re.sub(r"[0-9a-f]{7,}", " ", t)
    t = re.sub(r"\S*/\S*", " ", t)               # paths
    t = re.sub(r"[^a-z ]+", " ", t)
    w = [x for x in t.split() if x not in STOP and len(x) > 2]
    return " ".join(w[:8])

def stamp_iso(stem):
    m = re.match(r"(\d{4})(\d{2})(\d{2})-(\d{2})(\d{2})", stem)
    if not m: return ""
    # lane TLDR stamps are local EST wall time; convert to UTC (+5h, December = EST)
    from datetime import datetime, timedelta
    d = datetime(*map(int, m.groups())) + timedelta(hours=5)
    return d.strftime("%Y-%m-%dT%H:%M:%S+00:00")

def type_versions(plans):
    out = {}
    for p in glob.glob(os.path.join(plans, "job_types", "**", "*.md"), recursive=True):
        if "/_" in p.replace(plans, ""): continue
        f = fm_of(p)
        if f.get("type_id"): out[f["type_id"]] = int(f.get("version") or 0)
    return out

def last_commit_iso(rel, repo=REPO):
    try:
        r = subprocess.run(["git", "-C", repo, "log", "-1", "--format=%cI", "FETCH_HEAD", "--", REPO_PREFIX + rel],
                           capture_output=True, text=True, timeout=20)
        return r.stdout.strip()
    except Exception: return ""

def to_utc(iso):
    from datetime import datetime, timezone
    try: return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")
    except Exception: return ""

def collect(plans, since):
    insts = {}
    for p in glob.glob(os.path.join(plans, "job_instances", "*.md")):
        f = fm_of(p)
        if f.get("instance_id"): insts[f["instance_id"]] = f
    findings = []      # dict(type, layer, text, when, src, version)
    # 1 lane TLDRs
    for p in sorted(glob.glob(os.path.join(plans, "hq", "lane_tldr", "*", "*.md")) + glob.glob(os.path.join(plans, "hq", "lane_wakeup", "*", "*.md"))):  # WAKEUP rename: legacy lane_tldr + new lane_wakeup (Hadi 22:19-22:22)
        stem = os.path.basename(p)[:-3]
        if not re.fullmatch(r"\d{8}-\d{4}", stem): continue     # TLDR files only (resp/xreview carry routed copies)
        when = stamp_iso(stem)
        if when < since: continue
        text = open(p, errors="replace").read()
        pk = re.search(r"^picked:\s*(\S+)", text, re.M)
        iid = pk.group(1).strip() if pk else "none"
        inst = insts.get(iid)
        tid = ({"OPS-LANE-TLDR": "OPS-LANE-WAKEUP"}.get(inst.get("type_id"), inst.get("type_id"))) if inst else "OPS-LANE-WAKEUP"
        ver = int(inst.get("type_version") or 0) if inst else 0
        if not inst:                                   # lane-level finding: the TLDR names the OPS-LANE-TLDR version it ran
            mv = re.search(r"OPS-LANE-(?:WAKEUP|TLDR)\s+v(\d+)", text); ver = int(mv.group(1)) if mv else 0
        fl = re.search(r"^findings:\s*(.*)$", text, re.M)
        if not fl or fl.group(1).strip().lower().startswith("none"): continue
        for part in re.split(r";\s*(?=F\d+\b)", fl.group(1)):
            tags = TAG.findall(part)
            layer = (tags[0].strip().split()[0] if tags else "untagged")
            t2 = LANE_TYPE.get(layer, tid)
            v2 = ver if t2 == tid else 0
            mv = re.search(re.escape(t2) + r"\s+v(\d+)", part)
            if mv: v2 = int(mv.group(1))               # the finding names the version it saw
            findings.append({"type": t2, "layer": layer, "text": part.strip(), "when": when,
                             "src": os.path.relpath(p, plans), "version": v2, "instance": iid})
    # 2 instance history
    stats = defaultdict(lambda: Counter())
    for iid, f in insts.items():
        tid = f.get("type_id") or "?"
        hist = [h for h in f.get("history") or [] if isinstance(h, str)]
        last = hist[-1][:25] if hist else ""
        if (f.get("done_at") or last or "") < since and not any(h[:25] >= since for h in hist): continue
        stats[tid]["runs"] += 1
        if re.search(r"-R\d*$", iid) or "-R-" in iid or any("->REJECTED" in h for h in hist): stats[tid]["redo"] += 1
        if any("->KILLED" in h for h in hist): stats[tid]["kill"] += 1
        for h in hist:
            m = re.match(r"^(\S+)\s+\S+->(%s)\s*(.*)$" % "|".join(BAD_STATES), h)
            if m and m.group(1) >= since and m.group(3).strip():
                findings.append({"type": tid, "layer": "history:" + m.group(2).lower(), "text": m.group(3).strip()[:300],
                                 "when": m.group(1), "src": f"job_instances/{iid}.md", "version": int(f.get("type_version") or 0), "instance": iid})
    return findings, stats

def condense(findings, versions, commit_of=last_commit_iso, done=None):
    done = done or {}
    groups = defaultdict(list)
    for x in findings:
        groups[(x["type"], x["layer"], norm(x["text"]))].append(x)
    lessons = []
    for (tid, layer, sig), xs in groups.items():
        xs.sort(key=lambda x: x["when"])
        first = xs[0]
        base = layer.split(":")[0] if not layer.startswith("history") else "fm"
        changed, how = False, ""
        if base in TYPE_LAYERS or base in LANE_TYPE:
            cur = versions.get(tid, 0)
            if first["version"] and cur > first["version"]:
                changed, how = True, f"{tid} v{first['version']}->v{cur}"
            elif not first["version"]:
                how = "first sighting has no version pin"
        elif base in LAYER_FILES:
            for rel in LAYER_FILES[base]:
                c = to_utc(commit_of(rel))
                if c and c > first["when"]:
                    changed, how = True, f"{rel} committed {c}"
                    break
        key = f"{tid}|{layer}|{sig}"
        if key in done: changed, how = True, "closed: " + done[key]
        lessons.append({"type": tid, "layer": layer, "sig": sig, "count": len(xs), "first": first["when"],
                        "last": xs[-1]["when"], "example": first["text"][:240], "srcs": [x["src"] for x in xs][:6],
                        "changed": changed, "change": how, "action": len(xs) >= 2 and not changed and layer != "untagged", "key": key})
    lessons.sort(key=lambda l: (not l["action"], -l["count"], l["type"]))
    return lessons

def render(lessons, stats, since, now):
    out = [f"# LESSONS BY TYPE — generated {now} by core/jobs/lessons.py (do not hand-edit)", "",
           f"Hadi 2026-12-16 12:29 (D28): every completed run leaves a lesson that lands as a skill/instruction change. Since {since}.",
           "ACTION = seen >=2 times with no landed change on its layer since the first sighting. Close a cron/input lesson by adding its key to plan/LESSONS_DONE.json with the change.", ""]
    acts = [l for l in lessons if l["action"]]
    out += [f"## ACTION ({len(acts)})"] + [f"- **{l['type']}** [{l['layer']}] ×{l['count']} ({l['first'][:16]}→{l['last'][:16]}): {l['example']}  \n  key `{l['key']}`" for l in acts]
    roll = Counter(); rollact = Counter()
    for l in lessons:
        roll[(l["type"], l["layer"])] += l["count"]; rollact[(l["type"], l["layer"])] += l["count"] if l["action"] else 0
    out += ["", "## Where findings land (type × layer, sightings; open = in ACTION lessons)", "", "| type | layer | sightings | open |", "|---|---|---|---|"]
    out += [f"| {t} | {ly} | {n} | {rollact[(t, ly)]} |" for (t, ly), n in roll.most_common(25)]
    unt = sum(l["count"] for l in lessons if l["layer"] == "untagged")
    out += ["", f"Untagged findings: {unt} (the lane contract requires one [L:<layer>] per finding; untagged lines are never ACTION — tag them at source)."]
    out += ["", "## Per type", "", "| type | runs | redo | redo % | kill | kill % | lessons | open ACTION |", "|---|---|---|---|---|---|---|---|"]
    types = sorted(set(stats) | {l["type"] for l in lessons})
    for t in types:
        s = stats.get(t, Counter()); r = s["runs"] or 0
        ls = [l for l in lessons if l["type"] == t]
        out.append(f"| {t} | {r} | {s['redo']} | {round(100*s['redo']/r) if r else 0} | {s['kill']} | {round(100*s['kill']/r) if r else 0} | {len(ls)} | {sum(l['action'] for l in ls)} |")
    for t in types:
        ls = [l for l in lessons if l["type"] == t]
        if not ls: continue
        out += ["", f"### {t}"] + [f"- [{l['layer']}] ×{l['count']}{' **ACTION**' if l['action'] else ''}{(' — changed: ' + l['change']) if l['changed'] else ''}: {l['example']}" for l in ls[:15]]
    return "\n".join(out) + "\n"

def s3_coverage(c):
    """Dashboard S3 input from coverage.json. Held gaps (C173 production
    hold, agreed n-2210) ride as owed_after_calibration, never inside
    gaps: the 14:31 dashboard read SEG-IMAGE U7S2-S4 as ready-unminted
    RED because this input dropped the hold split coverage.py made."""
    summ = c.get("summary") or {}
    owed = [f"{r['type']} {r['unit']} {r.get('segment') or ''}{r.get('panel') or ''}"
            for r in c.get("rows") or [] if r.get("held")]
    return {"generated": c.get("generated"), "summary": summ,
            "gaps": sum(v["gaps"] for v in summ.values()),
            "held_gaps": sum(v.get("held_gaps", 0) for v in summ.values()),
            "owed_after_calibration": owed, "holds": c.get("holds") or [],
            "dups": sum(v["dups"] for v in summ.values())}

EXP_KINDS = ("upgrade", "minor", "later-feature", "none", "unknown")
EXP_LINE = re.compile(r"^experience:\s*(none|upgrade|minor|later-feature) \| type: ([A-Z0-9-]+)", re.M)


def experience(plans, since):
    """EXPERIENCE-0140 (Hadi 2026-12-17 01:33): per type, what each reviewed run taught the type.
    Live: `experience:` lines in lane responses (lesson_exit_check requires them on accept from
    EXPERIENCE_FROM). Older runs: plan/EXPERIENCE_BACKFILL.jsonl (honest: unknown where the
    finding was raised but never classified). Accept on a picked job with neither = unknown."""
    runs, finds, seen = defaultdict(Counter), defaultdict(Counter), set()
    for p in sorted(glob.glob(os.path.join(plans, "hq", "lane_wakeup", "*", "*-resp.md"))):
        stem = os.path.basename(p)[:13]
        if stamp_iso(stem) < since: continue
        t = open(p, errors="replace").read()
        m = EXP_LINE.search(t)
        if m:
            runs[m.group(2)][m.group(1)] += 1; seen.add(os.path.relpath(p, plans))
    bf = os.path.join(plans, "plan", "EXPERIENCE_BACKFILL.jsonl")
    if os.path.exists(bf):
        for line in open(bf):
            try: o = json.loads(line)
            except Exception: continue
            if o.get("kind") == "run" and o["src"] not in seen and stamp_iso(os.path.basename(o["src"])[:13]) >= since:
                if o["experience"] in EXP_KINDS: runs[o["type"]][o["experience"]] += 1
                else: runs[o["type"]]["not-accepted"] += 1
                seen.add(o["src"])
            elif o.get("kind") == "finding" and to_utc(o.get("ts", "")) >= since:
                finds[o["type"]][o["experience"]] += 1
    for p in sorted(glob.glob(os.path.join(plans, "hq", "lane_wakeup", "*", "*-resp.md"))):
        rel = os.path.relpath(p, plans)
        if rel in seen or stamp_iso(os.path.basename(p)[:13]) < since: continue
        t = open(p, errors="replace").read()
        pk = re.search(r"^picked:.*\(([A-Z0-9-]+)@v\d+\)", t, re.M)
        if not pk: continue
        acc = re.search(r"^decision:\s*accept\s*$", t, re.M)
        runs[pk.group(1)]["unknown" if acc else "not-accepted"] += 1
    return runs, finds


def render_experience(runs, finds, since):
    cols = EXP_KINDS + ("not-accepted",)
    out = [f"# EXPERIENCE by type since {since} (core/jobs/lessons.py --experience)", "",
           "Runs = reviewed lane runs of that type; findings = type-level problems raised from runs (lane plumbing excluded).",
           "", "| type | " + " | ".join(cols) + " | findings upgrade | findings minor | findings later | findings unknown |",
           "|---|" + "---|" * (len(cols) + 4)]
    tot = Counter(); ftot = Counter()
    for t in sorted(set(runs) | set(finds)):
        r, f = runs.get(t, Counter()), finds.get(t, Counter())
        tot.update(r); ftot.update(f)
        out.append(f"| {t} | " + " | ".join(str(r[c]) for c in cols) +
                   f" | {f['upgrade']} | {f['minor']} | {f['later-feature']} | {f['unknown']} |")
    out.append("| **total** | " + " | ".join(str(tot[c]) for c in cols) +
               f" | {ftot['upgrade']} | {ftot['minor']} | {ftot['later-feature']} | {ftot['unknown']} |")
    return "\n".join(out) + "\n"


def main():
    if "--selftest" in sys.argv: return selftest()
    if "--experience" in sys.argv:
        since = to_utc(sys.argv[sys.argv.index("--since") + 1]) if "--since" in sys.argv else "2026-12-17T04:38:00+00:00"
        runs, finds = experience(PLANS, since)
        md = render_experience(runs, finds, since)
        if "--write" in sys.argv:
            open(os.path.join(PLANS, "plan", "EXPERIENCE_BY_TYPE.md"), "w").write(md)
        print(md); return
    from datetime import datetime, timezone
    since = "2026-12-16T00:00:00+00:00"
    if "--since" in sys.argv: since = to_utc(sys.argv[sys.argv.index("--since") + 1])
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    findings, stats = collect(PLANS, since)
    try: done = json.load(open(os.path.join(PLANS, "plan", "LESSONS_DONE.json")))
    except Exception: done = {}
    lessons = condense(findings, type_versions(PLANS), done=done)
    md = render(lessons, stats, since, now)
    per = {t: {"runs": s["runs"], "redo": s["redo"], "kill": s["kill"],
               "redo_rate": round(s["redo"] / s["runs"], 3) if s["runs"] else 0,
               "kill_rate": round(s["kill"] / s["runs"], 3) if s["runs"] else 0} for t, s in stats.items()}
    si = {"generated": now, "since": since, "source": "core/jobs/lessons.py",
          "S5_lessons": {"findings": len(findings), "lessons": len(lessons), "action": sum(l["action"] for l in lessons),
                         "action_items": [{k: l[k] for k in ("type", "layer", "count", "first", "last", "example", "key")} for l in lessons if l["action"]]},
          "S4_rates": per}
    cov = os.path.join(PLANS, "plan", "coverage.json")
    if os.path.exists(cov):
        si["S3_coverage"] = s3_coverage(json.load(open(cov)))
    if "--write" in sys.argv:
        open(os.path.join(PLANS, "plan", "LESSONS_BY_TYPE.md"), "w").write(md)
        json.dump(si, open(os.path.join(PLANS, "plan", "strategy_inputs.json"), "w"), indent=1)
        print(f"wrote plan/LESSONS_BY_TYPE.md + plan/strategy_inputs.json: {len(findings)} findings, {len(lessons)} lessons, {si['S5_lessons']['action']} ACTION")
    else: print(md)

def selftest():
    """planted: a finding repeated twice with no type bump -> ACTION; repeated twice but type bumped -> not ACTION;
    seen once -> not ACTION; engine lesson with a later engine commit -> not ACTION; redo/kill counted."""
    import tempfile, shutil
    d = tempfile.mkdtemp(); ok = 0
    try:
        ji = os.path.join(d, "job_instances"); os.makedirs(ji); lt = os.path.join(d, "hq", "lane_tldr", "Ctx"); os.makedirs(lt)
        def inst(iid, tid, ver, hist):
            open(os.path.join(ji, iid + ".md"), "w").write(f"---\ninstance_id: {iid}\ntype_id: {tid}\ntype_version: {ver}\nhistory:\n"
                                                         + "".join(f"- '{h}'\n" for h in hist) + "---\n")
        inst("A-1", "T-A", 3, ["2026-12-16T10:00:00+00:00 CLAIMED->RUNNING", "2026-12-16T10:05:00+00:00 IN_REVIEW->REJECTED stale submit note segments 6 != real 7"])
        inst("A-1-R", "T-A", 3, ["2026-12-16T11:00:00+00:00 IN_REVIEW->REJECTED stale submit note segments 5 != real 7", "2026-12-16T11:09:00+00:00 RUNNING->KILLED kill_at"])
        inst("B-1", "T-B", 2, ["2026-12-16T10:00:00+00:00 RUNNING->SUBMITTED ok"])
        inst("B-2", "T-B", 2, ["2026-12-16T10:30:00+00:00 RUNNING->SUBMITTED ok"])
        for stem, iid, f in (("20261216-0500", "B-1", "F1 [L:fm] submit record names lead inbox instead of files submit"),
                             ("20261216-0530", "B-2", "F1 [L:fm] submit record names lead inbox instead of files submit"),
                             ("20261216-0540", "B-2", "F1 [L:engine] jobcommit refuses rowless deliverable path"),
                             ("20261216-0550", "B-2", "F1 [L:engine] jobcommit refuses rowless deliverable path"),
                             ("20261216-0600", "none", "F1 [L:body] once only odd thing")):
            open(os.path.join(lt, stem + ".md"), "w").write(f"[LANE TLDR] x\npicked: {iid}\nfindings: {f}\n")
        findings, stats = collect(d, "2026-12-16T00:00:00+00:00")
        commits = {"core/jobs/jobs.py": "2026-12-16T12:00:00+00:00"}
        L = {(l["type"], l["layer"]): l for l in condense(findings, {"T-A": 3, "T-B": 2}, commit_of=lambda r: commits.get(r, ""))}
        assert L[("T-A", "history:rejected")]["count"] == 2 and L[("T-A", "history:rejected")]["action"]; ok += 1   # same lesson, ids/numbers stripped
        assert L[("T-B", "fm")]["action"]; ok += 1                                                                 # x2, no bump
        L2 = {(l["type"], l["layer"]): l for l in condense(findings, {"T-A": 3, "T-B": 3}, commit_of=lambda r: "")}
        assert not L2[("T-B", "fm")]["action"] and "v2->v3" in L2[("T-B", "fm")]["change"]; ok += 1             # bump landed -> closed
        assert not L[("T-B", "engine")]["action"]; ok += 1                                                         # later engine commit -> closed
        assert L2[("T-B", "engine")]["action"]; ok += 1                                                            # no commit -> ACTION
        assert not L[("OPS-LANE-WAKEUP", "body")]["action"]; ok += 1                                                 # seen once
        assert stats["T-A"]["redo"] == 2 and stats["T-A"]["kill"] == 1 and stats["T-B"]["redo"] == 0; ok += 1
        # planted S3 hold split: SEG-IMAGE U7S2-S4 held -> owed-after-calibration, gaps stay 0
        cov = {"generated": "T", "holds": ["PDF-SEG-IMAGE"],
               "summary": {"PDF-SEG-IMAGE": {"owed": 3, "minted": 0, "done": 0, "gaps": 0, "held_gaps": 3, "dups": 0}},
               "rows": [{"type": "PDF-SEG-IMAGE", "unit": "unit-07", "segment": s, "panel": "", "held": True}
                        for s in ("S2", "S3", "S4")]}
        s3 = s3_coverage(cov)
        assert s3["gaps"] == 0 and s3["held_gaps"] == 3 and s3["holds"] == ["PDF-SEG-IMAGE"]; ok += 1
        assert s3["owed_after_calibration"] == ["PDF-SEG-IMAGE unit-07 S2", "PDF-SEG-IMAGE unit-07 S3",
                                                "PDF-SEG-IMAGE unit-07 S4"]; ok += 1
        cov2 = {"generated": "T", "holds": [], "summary": {"PDF-SEG-IMAGE": {"gaps": 3, "held_gaps": 0, "dups": 0}},
                "rows": [{"type": "PDF-SEG-IMAGE", "unit": "unit-07", "segment": s, "panel": "", "held": False}
                         for s in ("S2", "S3", "S4")]}
        s3b = s3_coverage(cov2)
        assert s3b["gaps"] == 3 and s3b["held_gaps"] == 0 and s3b["owed_after_calibration"] == []; ok += 1  # no hold -> plain gaps
        # EXPERIENCE-0140 planted: live experience line counted; backfill counted once; accept with no line = unknown
        lw = os.path.join(d, "hq", "lane_wakeup", "Ctx"); os.makedirs(lw); os.makedirs(os.path.join(d, "plan"), exist_ok=True)
        open(os.path.join(lw, "20261217-0300-resp.md"), "w").write("picked: X-1 (T-A@v3)\ndecision: accept\nexperience: minor | type: T-A | x | L×I=4 | parked: p\n")
        open(os.path.join(lw, "20261217-0303-resp.md"), "w").write("picked: X-2 (T-A@v3)\ndecision: accept\nlesson: none\n")
        open(os.path.join(lw, "20261217-0306-resp.md"), "w").write("picked: none — NONE claimable\ndecision: accept\n")
        open(os.path.join(lw, "20261216-2350-resp.md"), "w").write("picked: X-3 (T-B@v2)\ndecision: accept\nlesson: none\n")
        with open(os.path.join(d, "plan", "EXPERIENCE_BACKFILL.jsonl"), "w") as fh:
            fh.write(json.dumps({"kind": "run", "src": "hq/lane_wakeup/Ctx/20261216-2350-resp.md", "type": "T-B", "experience": "none"}) + "\n")
            fh.write(json.dumps({"kind": "finding", "type": "T-B", "experience": "upgrade", "ts": "2026-12-17T05:00:00Z"}) + "\n")
        runs, finds = experience(d, "2026-12-17T04:38:00+00:00")
        assert runs["T-A"]["minor"] == 1 and runs["T-A"]["unknown"] == 1; ok += 1     # live line + missing line
        assert runs["T-B"]["none"] == 1 and sum(runs["T-B"].values()) == 1; ok += 1   # backfill once, not double
        assert finds["T-B"]["upgrade"] == 1 and "T-C" not in runs; ok += 1   # finding counted, no phantom type
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print(f"selftest PASS {ok}/13")

if __name__ == "__main__":
    main()
