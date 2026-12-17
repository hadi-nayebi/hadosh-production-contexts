#!/usr/bin/env python3
"""mint_followons.py — idempotent follow-on minting for a graduated PDF-SEGMENT production output.

Given a DONE PDF-SEGMENT instance (e.g. PDF-SEGMENT-U6-ravi-PROD) whose <id>/segments.json exists,
mint the PDF-SEG-CONTEXT and PDF-SEG-DRAFT production instances for its segments, through the
engine's own mint path (`python3 plans/core/jobs/jobs.py mint <TYPE> --fill <json>`), with the fill
shape copied exactly from the D21 Unit 9 chain fills (scratch/d21/fills/*-U9S*-ravi-PROD.json,
committed MAIN-0335a). The engine fills type_version, size_bucket, kill_at, lifecycle, history.

Just-in-time chain rule (why not mint all segments at once): jobs.py readiness escalates a HELD
instance whose producer is itself HELD on its 2nd pass ("producer held twice"); minting the whole
U9 S2-S5 chain at once escalated 5 of 8 instances within 6 minutes (08:26 -> 08:32 UTC history).
So an instance is minted only when every dependency instance exists and is not HELD/PENDING/
ESCALATED (or was minted in this run with all of its own deps DONE). Re-run each sprint: the
chain advances one link as producers land. Nothing already covering a unit/segment from the same
segments.json (any live CONTEXT/DRAFT instance, e.g. U9 S1 = the CONF pair) is minted again.

Promoted MAIN-0448 from scratch/pipe10 to plans/core/jobs/ with --selftest and --scan; one link per wake
(a producer must already exist and not be HELD/PENDING/ESCALATED; nothing minted this run unlocks anything).

Usage (any cwd; runs in ~/workspace/section-zero/polish):
  python3 plans/core/jobs/mint_followons.py --scan [extra PDF-SEGMENT ids] [--apply] [--readiness]
  python3 plans/core/jobs/mint_followons.py PDF-SEGMENT-U6-ravi-PROD [more ids] [--apply] [--readiness]
  python3 plans/core/jobs/mint_followons.py --selftest
--scan adds every DONE ravi-side production PDF-SEGMENT instance (each side mints its own follow-ons, r-975).
Default is dry-run (prints what it would mint, writes nothing). --apply writes fills to
scratch/pipe10/fills/ and calls jobs.py mint; --readiness then runs `jobs.py readiness` once.
Exit 0 ok, 2 refused input (prints why).
"""
import os, sys, re, json, subprocess, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import production_holds   # C173: held graduated types mint no new production
import lane_wake          # review-deadline overdue list (Hadi 22:08: mint proceeds, review reassigns)

ROOT = os.path.expanduser("~/workspace/section-zero/polish")
PL = os.path.join(ROOT, "plans")
INST = os.path.join(PL, "job_instances")
FILLS = os.path.expanduser("~/workspace/goals/section-zero-polish-through-language-space/hidden_files/mint_fills")
STANDARDS = "plans/context/STANDARDS.draft.json"
DEAD = {"INVALIDATED", "REJECTED", "CANCELLED", "CONDENSED"}
DONE = {"DONE", "LANDED", "CONDENSED"}
NOT_READY = {"HELD", "PENDING", "PLANNED", "ESCALATED", "BLOCKED", "KILLED", "FAILED"}
WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5}
OBJ_TAIL = ("production run (Hadi 03:13 D21: graduated type, all remaining instances for this video minted; "
            "one run, side-chat agent review, no both-sides cross-run); output kept as real draft, not shown "
            "to Hadi before Unit 6 stamped")

def fm_of(path):
    t = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    import yaml
    return yaml.safe_load(m.group(1)) if m else {}

def blob(path):
    return subprocess.run(["git", "hash-object", os.path.join(ROOT, path)], capture_output=True, text=True, check=True).stdout.strip()

def all_inst():
    out = {}
    for p in glob.glob(os.path.join(INST, "*.md")):
        try: fm = fm_of(p)
        except Exception: continue
        if fm.get("instance_id"): out[fm["instance_id"]] = fm
    return out

def standards():
    d = json.load(open(os.path.join(ROOT, STANDARDS)))
    ids = [x["id"] for g in ("transcript", "visual") for x in d[g]]   # PDF-SEG-CONTEXT standards_groups
    v5 = [x for x in d["visual"] if "balloon" in x.get("rule", "").lower()]
    m = re.search(r"at most (\w+) balloons", v5[0]["rule"]) if v5 else None
    if not m: raise SystemExit("STOP: no 'at most N balloons' visual standard — DRAFT max_balloons has no source")
    n = WORDS.get(m.group(1), None) or int(m.group(1))
    return " ".join(ids), n, v5[0]["id"]

def covering(insts, tid, unit, seg, seg_src):
    """live instance(s) of tid already covering unit/segment from the same segments.json, ravi side first"""
    c = [fm for fm in insts.values() if fm.get("type_id") == tid and fm.get("lifecycle") not in DEAD
         and (fm.get("scope") or {}).get("unit") == unit and (fm.get("scope") or {}).get("segment") == seg
         and any(isinstance(s, dict) and s.get("path") == seg_src for s in fm.get("source") or [])]
    c.sort(key=lambda fm: (fm.get("side") != "ravi", fm["instance_id"]))
    return c

def pool_conflict(insts, tid, unit, seg_src):
    """D28(a) one production pool (Hadi 2026-12-16 12:47): a unit's production of tid is minted ONCE across
    both sides. Live production instance(s) of tid for this unit built from a DIFFERENT segments.json
    (either side) = this unit is already in the pool from another chain: minting ours would duplicate the
    work (coverage 12:42: SEGMENT-U10, PANEL-U6S1P2 made twice) or mix chains (U6: three segmentations)."""
    return sorted(fm["instance_id"] for fm in insts.values() if fm.get("type_id") == tid
                  and fm.get("lifecycle") not in DEAD and fm.get("run_kind") == "production"
                  and (fm.get("scope") or {}).get("unit") == unit
                  and not any(isinstance(s, dict) and s.get("path") == seg_src for s in fm.get("source") or []))

def free_id(base, insts):
    """base id, or base-R / base-R2... when base exists but is dead (redo naming, cf. PDF-SEGMENT-U7-ravi-PROD-R)"""
    if base not in insts: return base
    n = 1
    while True:
        c = base + ("-R" if n == 1 else f"-R{n}")
        if c not in insts: return c
        n += 1

def plan(seg_id, insts, minted_ready, holds=None):
    if seg_id not in insts: raise SystemExit(f"STOP: {seg_id} not found in job_instances")
    sfm = insts[seg_id]
    if sfm.get("type_id") != "PDF-SEGMENT": raise SystemExit(f"STOP: {seg_id} is {sfm.get('type_id')}, not PDF-SEGMENT")
    if sfm.get("lifecycle") not in DONE:
        return [], [f"skip {seg_id}: lifecycle {sfm.get('lifecycle')} (follow-ons need DONE = reviewed)"]
    seg_src = f"plans/job_instances/{seg_id}/segments.json"
    if not os.path.exists(os.path.join(ROOT, seg_src)): raise SystemExit(f"STOP: {seg_src} missing")
    sj = json.load(open(os.path.join(ROOT, seg_src)))
    unit = sj["unit"]; nn = int(unit.split("-")[1]); utag = f"U{nn}"
    tx = f"plans/context/units/{unit}/TRANSCRIPT_LOCKED.md"
    tx_sha = blob(tx)
    if sj.get("transcript_sha") != tx_sha:
        raise SystemExit(f"STOP: {seg_src} transcript_sha {sj.get('transcript_sha')} != locked transcript blob {tx_sha}")
    sids, max_b, bstd = standards()
    seg_sha, std_sha = blob(seg_src), blob(STANDARDS)
    todo, notes = [], []
    pool = {t: pool_conflict(insts, t, unit, seg_src) for t in ("PDF-SEG-CONTEXT", "PDF-SEG-DRAFT")}
    if any(pool.values()):
        return [], [f"pool  {unit}: already in the shared production pool from another chain {pool} — not minted twice (D28a, Hadi 12:47)"]
    prev_ctx = None
    for k, s in enumerate(sj["segments"], 1):
        S = s["id"]; pids = [p["id"] for p in s["panels"]]; bids = [b for p in s["panels"] for b in p["beats"]]
        # ---- CONTEXT
        cov = covering(insts, "PDF-SEG-CONTEXT", unit, S, seg_src)
        cid = cov[0]["instance_id"] if cov else free_id(f"PDF-SEG-CONTEXT-{utag}{S}-ravi-PROD", insts)
        deps = [seg_id] + ([prev_ctx] if prev_ctx else [])
        def ready(d):
            # MAIN-0448: one link at a time - a producer counts only if it exists NOW and is not held;
            # a producer minted in this same run never unlocks its follow-on until the next wake.
            st = (insts.get(d) or {}).get("lifecycle")
            return st is not None and st not in NOT_READY and st not in DEAD
        ctx_ok_now = bool(cov) or all(ready(d) for d in deps)
        if cov:
            notes.append(f"covered {unit} {S} CONTEXT by {cid} ({cov[0].get('lifecycle')})")
        elif not ctx_ok_now:
            notes.append(f"wait  {cid}: dep {[d for d in deps if not ready(d)]} not yet live (JIT chain rule)")
            break                                   # later segments chain on this one
        else:
            fill = {
                "instance_id": cid,
                "objective": f"PDF-SEG-CONTEXT context pack {unit} {S} (beats {' '.join(bids)}) from graduated PDF-SEGMENT {utag} production output {seg_id}; {OBJ_TAIL}",
                "source": [{"path": seg_src, "sha": seg_sha}, {"path": tx, "sha": tx_sha}, {"path": STANDARDS, "sha": std_sha}],
                "scope": {"video": "section-zero", "unit": unit, "segment": S, "scene": "", "beat": ""},
                "target_files": [f"plans/job_instances/{cid}.md", f"plans/job_instances/{cid}/context_pack.md", f"plans/hq/inbox_ravi/{cid}-submit.md"],
                "target_paths": [], "may_create_paths": [],
                "depends_on_instances": deps,
                "side": "ravi", "priority": 50, "run_kind": "production", "writer": "Ravi",
            }
            res = {"unit_dir": f"plans/context/units/{unit}", "transcript": tx, "standards_file": STANDARDS,
                   "context_pack": f"plans/job_instances/{cid}/context_pack.md", "segment_index": k,
                   "prev_segment": (sj["segments"][k - 2]["id"] if k > 1 else "none"), "git_root": ".",
                   "standards_ids": sids, "lead_inbox": "inbox_ravi"}
            fill.update(res); fill["resolve"] = dict(res)
            todo.append(("PDF-SEG-CONTEXT", fill))
            prev_ctx = cid
            notes.append(f"stop  {unit}: chain advances one link per wake (next segment waits for {cid} to exist)")
            break
        ctx_live = bool(cov and cov[0].get("lifecycle") not in NOT_READY and cov[0].get("lifecycle") not in DEAD)
        # ---- DRAFT (held on its CONTEXT; minted only when that CONTEXT is live, never on a HELD producer)
        dcov = covering(insts, "PDF-SEG-DRAFT", unit, S, seg_src)
        did = free_id(f"PDF-SEG-DRAFT-{utag}{S}-ravi-PROD", insts)
        if dcov:
            notes.append(f"covered {unit} {S} DRAFT by {dcov[0]['instance_id']} ({dcov[0].get('lifecycle')})")
        elif not ctx_live:
            notes.append(f"wait  {did}: producer {cid} not live yet (JIT chain rule)")
        else:
            bd = f"plans/job_instances/{did}/briefs"
            cp = (cov[0].get("context_pack") if cov else None) or f"plans/job_instances/{cid}/context_pack.md"
            fill = {
                "instance_id": did,
                "objective": f"PDF-SEG-DRAFT draft {unit} {S} panels {','.join(pids)} ({','.join(bids)}) from {cid} context pack; {OBJ_TAIL}",
                "source": [{"path": cp}, {"path": seg_src, "sha": seg_sha}, {"path": tx, "sha": tx_sha}, {"path": STANDARDS, "sha": std_sha}],
                "scope": {"video": "section-zero", "unit": unit, "segment": S, "scene": "", "beat": ""},
                "target_files": [f"plans/job_instances/{did}.md", f"plans/job_instances/{did}/draft.json"]
                                + [f"{bd}/{p}.txt" for p in pids] + [f"{bd}/{p}.prompt.txt" for p in pids]
                                + [f"plans/hq/inbox_ravi/{did}-submit.md"],
                "target_paths": [], "may_create_paths": [f"plans/job_instances/{did}/draft.json"],
                "depends_on_instances": [cid],
                "side": "ravi", "priority": 50, "run_kind": "production", "writer": "Ravi",
                "resolve": {"draft_file": f"plans/job_instances/{did}/draft.json", "panel_ids": pids, "beat_ids": bids,
                            "transcript": tx, "transcript_sha": tx_sha, "context_pack": cp, "segments_file": seg_src,
                            "unit": unit, "segment": S, "brief_dir": bd, "max_balloons": max_b,
                            "max_panels": len(pids), "lead_inbox": "inbox_ravi"},
            }
            fill.update(fill["resolve"])   # r-1025: every declared instance_fill field must arrive top-level too (tldr1232)
            if len(pids) > 4:
                notes.append(f"flag  {did}: {len(pids)} panels in one instance (U9 max was 4) — whole segment kept, size bucket risk")
            todo.append(("PDF-SEG-DRAFT", fill))
        prev_ctx = cid
    # C173 (Hadi 2026-12-16 12:53 + 13:54): a type under a production hold mints no new production
    # instance; the note names the hold so the sprint report shows why the chain stopped.
    if holds is None: holds = production_holds.load()
    kept = []
    blocks = lane_wake.stamp_deadline_blocks(list(insts.values()))   # TLDR-2210a/n-2348 (C110)
    for tid, fill in todo:
        why = production_holds.why_held(tid, fill.get("run_kind"), fill.get("instance_id"), holds)
        if why: notes.append(f"hold  {fill['instance_id']}: {why}")
        elif tid in blocks:   # Hadi 22:08: mint proceeds; the overdue review is reassigned, not the mint blocked
            notes.append(f"review-deadline  {fill['instance_id']}: {tid} mints; "
                         f"{len(blocks[tid])} SUBMITTED/IN_REVIEW past {lane_wake.STAMP_DEADLINE_MIN}m green")
            notes += lane_wake.main_stamp_actions({tid: blocks[tid]})
            kept.append((tid, fill))
        else: kept.append((tid, fill))
    return kept, notes

def chain_sources(insts):
    """tldr1232 (D28 coverage): a unit whose production PDF-SEGMENT never reached DONE (Unit 7: PROD,
    -R, -R-R all REJECTED) is built on the DONE ravi test segmentation its live CONTEXT chain already
    cites (U7-ravi-R4). --scan skipped it, so U7 S2-S4 sat unminted. Add that source, ravi side only,
    and only for units with no DONE production PDF-SEGMENT on either side."""
    prod_units = {(fm.get("scope") or {}).get("unit") for fm in insts.values() if fm.get("type_id") == "PDF-SEGMENT"
                  and fm.get("run_kind") == "production" and fm.get("lifecycle") in DONE}
    out = []
    for i, fm in sorted(insts.items()):
        u = (fm.get("scope") or {}).get("unit")
        if fm.get("type_id") != "PDF-SEGMENT" or fm.get("side") != "ravi" or fm.get("lifecycle") not in DONE or u in prod_units:
            continue
        src = f"plans/job_instances/{i}/segments.json"
        if any(c.get("type_id") == "PDF-SEG-CONTEXT" and c.get("lifecycle") not in DEAD
               and any(isinstance(s, dict) and s.get("path") == src for s in c.get("source") or []) for c in insts.values()):
            out.append(i)
    return out

def main():
    if "--selftest" in sys.argv: return selftest()
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    apply, rdy = "--apply" in sys.argv, "--readiness" in sys.argv
    os.chdir(ROOT)
    insts = all_inst(); minted_ready = set(); total = []
    if "--scan" in sys.argv:
        a += sorted(i for i, fm in insts.items() if fm.get("type_id") == "PDF-SEGMENT"
                    and fm.get("run_kind") == "production" and fm.get("lifecycle") in DONE and i not in a
                    and fm.get("side") == "ravi")   # r-975: each side mints only its own side's follow-ons
        a += [i for i in chain_sources(insts) if i not in a]
    if not a: print(__doc__ if "--scan" not in sys.argv else "scan: no DONE PDF-SEGMENT production instance yet"); sys.exit(0 if "--scan" in sys.argv else 2)
    for sid in a:
        todo, notes = plan(sid, insts, minted_ready)
        print(f"== {sid}")
        for n in notes: print("  " + n)
        for tid, fill in todo:
            print(f"  {'MINT' if apply else 'would mint'} {tid} {fill['instance_id']} deps={fill['depends_on_instances']}")
            total.append((tid, fill))
    if not apply: print(f"dry-run: {len(total)} would mint"); return
    os.makedirs(FILLS, exist_ok=True)
    for tid, fill in total:
        fp = os.path.join(FILLS, fill["instance_id"] + ".json")
        json.dump(fill, open(fp, "w"), indent=1)
        r = subprocess.run(["python3", "plans/core/jobs/jobs.py", "mint", tid, "--fill", fp], capture_output=True, text=True)
        print(f"  mint {fill['instance_id']} exit {r.returncode} {r.stdout.strip()} {r.stderr.strip()[-300:]}")
        if r.returncode: sys.exit(1)
    if rdy:
        r = subprocess.run(["python3", "plans/core/jobs/jobs.py", "readiness"], capture_output=True, text=True)
        print("readiness:", r.stdout.strip(), r.stderr.strip()[-300:])

def selftest():
    """planted: dry-run writes nothing; non-DONE producer skipped; one link per wake; idempotent (covered)."""
    import tempfile, shutil
    global ROOT, PL, INST, FILLS
    keep = (ROOT, PL, INST, FILLS)
    d = tempfile.mkdtemp(); ROOT = d; PL = os.path.join(d, "plans"); INST = os.path.join(PL, "job_instances"); FILLS = os.path.join(d, "fills")
    ok = 0
    try:
        os.makedirs(os.path.join(PL, "context", "units", "unit-77")); os.makedirs(os.path.join(INST, "SEG-A"))
        open(os.path.join(PL, "context", "units", "unit-77", "TRANSCRIPT_LOCKED.md"), "w").write("B001 a.\nB002 b.\n")
        json.dump({"transcript": [{"id": "T1"}], "visual": [{"id": "V5", "rule": "at most three balloons per panel"}]},
                  open(os.path.join(PL, "context", "STANDARDS.draft.json"), "w"))
        subprocess.run(["git", "init", "-q", d], check=True)
        tx_sha = blob("plans/context/units/unit-77/TRANSCRIPT_LOCKED.md")
        json.dump({"unit": "unit-77", "transcript_sha": tx_sha, "segments": [
            {"id": "S1", "panels": [{"id": "P1", "beats": ["B001"]}]}, {"id": "S2", "panels": [{"id": "P2", "beats": ["B002"]}]}]},
            open(os.path.join(INST, "SEG-A", "segments.json"), "w"))
        def fm(i, t, lc, **k):
            x = {"instance_id": i, "type_id": t, "lifecycle": lc}; x.update(k); return x
        src = "plans/job_instances/SEG-A/segments.json"
        # 1 producer not DONE -> nothing
        todo, notes = plan("SEG-A", {"SEG-A": fm("SEG-A", "PDF-SEGMENT", "SUBMITTED")}, set(), holds={})
        assert todo == [] and "lifecycle SUBMITTED" in notes[0]; ok += 1
        # 2 DONE -> exactly one link: S1 CONTEXT only (no S1 DRAFT, no S2 CONTEXT in the same wake)
        ins = {"SEG-A": fm("SEG-A", "PDF-SEGMENT", "DONE")}
        todo, _ = plan("SEG-A", ins, set(), holds={})
        assert [f["instance_id"] for _, f in todo] == ["PDF-SEG-CONTEXT-U77S1-ravi-PROD"], todo; ok += 1
        # 3 next wake: S1 CONTEXT exists CLAIMABLE (live) -> S1 DRAFT + S2 CONTEXT (each producer exists, not held)
        ins["PDF-SEG-CONTEXT-U77S1-ravi-PROD"] = fm("PDF-SEG-CONTEXT-U77S1-ravi-PROD", "PDF-SEG-CONTEXT", "CLAIMABLE",
            scope={"unit": "unit-77", "segment": "S1"}, source=[{"path": src}])
        todo, _ = plan("SEG-A", ins, set(), holds={})
        assert sorted(f["instance_id"] for _, f in todo) == ["PDF-SEG-CONTEXT-U77S2-ravi-PROD", "PDF-SEG-DRAFT-U77S1-ravi-PROD"], todo; ok += 1
        # 4 producer HELD -> its follow-on waits
        ins["PDF-SEG-CONTEXT-U77S1-ravi-PROD"]["lifecycle"] = "HELD"
        todo, _ = plan("SEG-A", ins, set(), holds={})
        assert "PDF-SEG-DRAFT-U77S1-ravi-PROD" not in [f["instance_id"] for _, f in todo]; ok += 1
        # 5 idempotent: everything covered -> nothing minted again
        ins["PDF-SEG-CONTEXT-U77S1-ravi-PROD"]["lifecycle"] = "DONE"
        for i, t, s in (("PDF-SEG-DRAFT-U77S1-ravi-PROD", "PDF-SEG-DRAFT", "S1"), ("PDF-SEG-CONTEXT-U77S2-ravi-PROD", "PDF-SEG-CONTEXT", "S2"),
                        ("PDF-SEG-DRAFT-U77S2-ravi-PROD", "PDF-SEG-DRAFT", "S2")):
            ins[i] = fm(i, t, "CLAIMABLE", scope={"unit": "unit-77", "segment": s}, source=[{"path": src}])
        todo, _ = plan("SEG-A", ins, set(), holds={})
        assert todo == [], todo; ok += 1
        # 7 tldr1232: a DONE ravi test segmentation cited by a live CONTEXT, unit with no DONE production SEGMENT -> scanned
        cs = {"SEG-A": fm("SEG-A", "PDF-SEGMENT", "DONE", side="ravi", scope={"unit": "unit-77"}),
              "C1": fm("C1", "PDF-SEG-CONTEXT", "DONE", source=[{"path": src}]),
              "SEG-P": fm("SEG-P", "PDF-SEGMENT", "REJECTED", side="ravi", run_kind="production", scope={"unit": "unit-77"})}
        assert chain_sources(cs) == ["SEG-A"]; ok += 1
        cs["SEG-P"]["lifecycle"] = "DONE"            # a DONE production SEGMENT exists -> test source not added
        assert chain_sources(cs) == []; ok += 1
        # 9 D28a pool: a live production CONTEXT for unit-77 from another side's segmentation -> nothing minted, named
        pin = {"SEG-A": fm("SEG-A", "PDF-SEGMENT", "DONE"),
               "N1": fm("N1", "PDF-SEG-CONTEXT", "CLAIMABLE", side="noema", run_kind="production",
                        scope={"unit": "unit-77", "segment": "S1"}, source=[{"path": "plans/job_instances/SEG-N/segments.json"}])}
        todo, notes = plan("SEG-A", pin, set(), holds={})
        assert todo == [] and "shared production pool" in notes[0] and "N1" in notes[0]; ok += 1
        pin["N1"]["lifecycle"] = "REJECTED"           # 10 dead foreign instance does not block
        todo, _ = plan("SEG-A", pin, set(), holds={})
        assert [f["instance_id"] for _, f in todo] == ["PDF-SEG-CONTEXT-U77S1-ravi-PROD"]; ok += 1
        # 11 C173 production hold: DRAFT held -> S1 DRAFT not minted, named; CONTEXT (not held) still minted
        ins11 = {"SEG-A": fm("SEG-A", "PDF-SEGMENT", "DONE"),
                 "PDF-SEG-CONTEXT-U77S1-ravi-PROD": fm("PDF-SEG-CONTEXT-U77S1-ravi-PROD", "PDF-SEG-CONTEXT", "CLAIMABLE",
                     scope={"unit": "unit-77", "segment": "S1"}, source=[{"path": src}])}
        H = {"PDF-SEG-DRAFT": {"reason": "calibration", "release_condition": "both agree", "agreed_by": ["ravi"]}}
        todo, notes = plan("SEG-A", ins11, set(), holds=H)
        assert [f["instance_id"] for _, f in todo] == ["PDF-SEG-CONTEXT-U77S2-ravi-PROD"], todo
        assert any(n.startswith("hold  PDF-SEG-DRAFT-U77S1-ravi-PROD") for n in notes), notes; ok += 1
        todo, _ = plan("SEG-A", ins11, set(), holds={})          # 12 no hold -> DRAFT minted again (hold is the only cause)
        assert "PDF-SEG-DRAFT-U77S1-ravi-PROD" in [f["instance_id"] for _, f in todo]; ok += 1
        todo, notes = plan("SEG-A", ins11, set(), holds={production_holds.BROKEN: "x unreadable: production refused (fail closed)"})
        assert todo == [] and sum("fail closed" in n for n in notes) == 2; ok += 1   # 13 broken hold file mints no production
        # 14 Hadi 22:08: old green SUBMITTED CONTEXT never blocks the mint; review reassignment is named
        ins14 = {"SEG-A": fm("SEG-A", "PDF-SEGMENT", "DONE"),
                 "OLD-C": fm("OLD-C", "PDF-SEG-CONTEXT", "SUBMITTED", done_at="2020-01-01T00:00:00+00:00", seal_output="x.md")}
        todo, notes = plan("SEG-A", ins14, set(), holds={})
        assert todo and any("review-deadline" in n and "mints" in n for n in notes) and any("MAIN ACTION reassign-review OLD-C" in n for n in notes), notes; ok += 1
        # 6 dry-run default writes nothing
        assert not os.path.exists(FILLS); ok += 1
    finally:
        ROOT, PL, INST, FILLS = keep; shutil.rmtree(d, ignore_errors=True)
    print(f"selftest PASS {ok}/14")

if __name__ == "__main__":
    main()
