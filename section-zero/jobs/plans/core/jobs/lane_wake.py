#!/usr/bin/env python3
"""lane_wake.py — what a side chat runs at the start of its TLDR wake (generic, video-agnostic).

  lane_wake.py --lane context --worker context-0145 [--tags pdf] [--claim]

1. kill-scan     : anything past kill_at -> KILLED (reported, never silently continued)
2. readiness     : PENDING/HELD -> CLAIMABLE where inputs are ready
3. own state     : this lane's RUNNING/CLAIMED/BLOCKED instances (finish before picking new)
4. next          : the next CLAIMABLE instance for this lane (deadline, then smallest)
5. --claim       : claim it and print the INSTRUCTION INJECTION: instance objective, targets,
                   kill time, lane overlay (plans/job_types/lanes/<lane>.md if present), type body
Exit codes: 0 = job claimed/printed, 3 = nothing claimable (lane may review other lanes' SUBMITTED work), 2 = usage.
"""
import os, sys, argparse, subprocess, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import jobs, history, json as _j


def standards_for(fm):
    """(path, {group: value}) from env / instance fill / the instance's pinned STANDARDS source / video.json.
    Both shapes: {standards:{...}} and groups-at-top-level (Context 2340 BLOCKED on this, 2026-12-15 23:40)."""
    pinned = next((x["path"] for x in (fm.get("source") or []) if isinstance(x, dict) and "STANDARDS" in x.get("path", "")), None)
    vj = os.environ.get("JOBS_VIDEO_JSON") or fm.get("video_json") or pinned or "video.json"
    doc = _j.load(open(vj))
    return vj, doc.get("standards") or {k: v for k, v in doc.items() if not k.startswith("_")}


def skill_for(fm):
    """D18 injector source: (relpath, text, sha256) or None.
    Declared `skill:` in type/instance front matter must exist non-empty or
    raise (STOP before claim — a declared craft doc missing is a broken
    contract, never a silent no-skill run). Undeclared: the convention file
    _skills/<TYPE>.skill.md injects when present (graduated seeds), absent
    means no skill. Lines marked [contested ...] are parked out of the
    injection until settled (owner curates, either lead contests)."""
    declared = fm.get("skill")
    rel = None
    if declared:
        rel = str(declared)
        for pre in ("plans/job_types/", "job_types/"):
            if rel.startswith(pre): rel = rel[len(pre):]
    else:
        cand = os.path.join("_skills", f"{fm.get('type_id')}.skill.md")
        if os.path.exists(os.path.join(jobs.TYPES, cand)): rel = cand
    if not rel: return None
    path = os.path.join(jobs.TYPES, rel)
    text = open(path).read()  # declared-but-missing raises here, before claim
    if not text.strip(): raise ValueError(f"skill file empty: {path}")
    kept = [ln for ln in text.splitlines() if "[contested" not in ln.lower()]
    body = "\n".join(kept).strip() + "\n"
    return (os.path.join("plans/job_types", rel), body,
            hashlib.sha256(body.encode()).hexdigest())


def selftest():
    import tempfile
    d = tempfile.mkdtemp(); ok = 0
    bare = os.path.join(d, "STANDARDS.draft.json"); _j.dump({"transcript": [1], "visual": [2], "_about": "x"}, open(bare, "w"))
    wrap = os.path.join(d, "video.json"); _j.dump({"standards": {"transcript": [1]}}, open(wrap, "w"))
    fm = {"source": [{"path": "plans/context/compartments/unit-07.json"}, {"path": bare}]}
    vj, std = standards_for(fm); assert vj == bare and std["visual"] == [2] and "_about" not in std; ok += 1  # pinned bare shape (2340 F1)
    assert standards_for({"video_json": wrap})[1]["transcript"] == [1]; ok += 1                                # wrapped shape
    try: standards_for({"video_json": os.path.join(d, "nope.json")}); raise AssertionError
    except Exception: ok += 1                                                                                  # unreadable refuses
    # D18 skill injector plants
    import os as _os
    _t = jobs.TYPES; jobs.TYPES = _os.path.join(d, "types")
    _os.makedirs(_os.path.join(jobs.TYPES, "_skills"))
    open(_os.path.join(jobs.TYPES, "_skills", "T-JUDGE.skill.md"), "w").write(
        "# craft\n- weigh the turn [run x]\n- disputed line [contested by noema 2026-12-16]\n")
    got = skill_for({"type_id": "T-JUDGE"})
    assert got and "weigh the turn" in got[1] and "disputed" not in got[1] and len(got[2]) == 64; ok += 1
    assert skill_for({"type_id": "T-MECH"}) is None; ok += 1          # no seed, no skill
    try: skill_for({"type_id": "T-X", "skill": "_skills/NOPE.skill.md"}); raise AssertionError
    except Exception: ok += 1                                          # declared missing refuses
    open(_os.path.join(jobs.TYPES, "_skills", "T-EMPTY.skill.md"), "w").write("  \n")
    try: skill_for({"type_id": "T-EMPTY"}); raise AssertionError
    except Exception: ok += 1                                          # empty seed refuses
    jobs.TYPES = _t
    print(f"lane_wake selftest PASS {ok}/{ok}")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--lane", required=True); ap.add_argument("--worker", required=True)
    ap.add_argument("--tags"); ap.add_argument("--claim", action="store_true")
    ap.add_argument("--side", help="only pick instances minted for this side (ravi|noema); 2340 Ravi lane picked Noema instance")
    ap.add_argument("--top", type=int, default=0, help="also list the next N candidates with a history flag (Hadi 23:34)"); a = ap.parse_args()
    jobs.ensure_root()  # queueR139 cwd trap: never seal picked-none from plans/
    killed = jobs.kill_scan(); unlocked = jobs.readiness()
    mine = [(fm["instance_id"], fm["lifecycle"]) for _, fm, _ in jobs.all_inst()
            if fm.get("lifecycle") in ("CLAIMED", "RUNNING", "BLOCKED") and (fm.get("claimed_by") or "").startswith(a.lane)]
    print(f"[lane {a.lane}] killed now: {killed or 'none'} · unlocked: {len(unlocked)} {unlocked or '[]'} · open own: {mine or 'none'}")  # wake2333 F3: name unlocked ids, cap-HELD audit per wake
    if mine:
        print("FINISH OWN FIRST:", ", ".join(i for i, _ in mine)); sys.exit(0)
    n = jobs.next_for(a.lane, a.tags.split(",") if a.tags else None, side=a.side)
    if not n:
        subs = [fm["instance_id"] for _, fm, _ in jobs.all_inst() if fm.get("lifecycle") == "SUBMITTED"
                and not (fm.get("claimed_by") or "").startswith(a.lane)]
        print("NONE claimable." + (f" Review instead (non-maker): {subs[:5]}" if subs else "")); sys.exit(3)
    _, _, iid, p, fm, body = n
    if a.top:
        for c in jobs.next_for(a.lane, a.tags.split(",") if a.tags else None, top=a.top, side=a.side):
            own, typ = history.history_flags(c[4])   # r-913: HAS HISTORY saturated; own/redo is the signal
            print(f"CANDIDATE {c[2]} ({c[4].get('type_id')}, prio {c[4].get('priority', 50)})"
                  + (" · OWN HISTORY" if own else "") + (" · TYPE HISTORY" if typ else ""))
    if not a.claim: print(f"NEXT {iid} ({fm.get('type_id')}, {fm.get('estimated_minutes')}m)"); sys.exit(0)
    req = fm.get("standards_groups") or fm.get("requires_standards") or []
    vj = std = None
    if req:
        try: vj, std = standards_for(fm)
        except Exception as e: print(f"STANDARDS: cannot read: {e} — STOP, do not run without them (nothing claimed)"); sys.exit(4)
        miss = [k for k in req if k not in std]
        if miss: print(f"STANDARDS MISSING in {vj}: {miss} — STOP, held_on standards (nothing claimed)"); sys.exit(4)
    try: sk = skill_for(fm)
    except Exception as e: print(f"SKILL: {e} — STOP, do not run without the declared craft (nothing claimed)"); sys.exit(4)
    fm = jobs.claim(iid, a.worker, skill=(sk[0], sk[2]) if sk else None)
    overlay = os.path.join(jobs.TYPES, "lanes", a.lane + ".md")
    print(f"CLAIMED {iid} · kill at {fm['kill_at']} ({fm['kill_at_minutes']} min)\n"
          f"OBJECTIVE: {fm.get('objective')}\nTARGET FILES: {fm.get('target_files')}\nTARGET PATHS: {fm.get('target_paths')}\n"
          f"MAY CREATE: {fm.get('may_create_paths')}\nSOURCE: {fm.get('source')}\n")
    hb = history.history_block(fm)          # injected like the standards: past attempts, causes, session logs, parked problems
    if hb: print(hb)
    if os.path.exists(overlay): print("LANE OVERLAY:\n" + open(overlay).read())
    if req:
        print(f"PROJECT STANDARDS from {vj} — defined for this project; apply them where relevant:")
        for k in req: print(f"--- video · {k} ---\n" + _j.dumps(std[k], indent=1, ensure_ascii=False))
        # Unit (and rare beat) standards are APPENDED, never replace the video's (Hadi 2026-12-15 02:07).
        import re as _re
        vdir = os.path.dirname(os.path.abspath(vj))
        for uf in [f for f in (fm.get("target_files") or []) if f.endswith(".json")]:
            up = uf if os.path.isabs(uf) else os.path.join(vdir, uf)
            try: unit = _j.load(open(up))
            except Exception: continue
            ustd = unit.get("standards") or {}
            got = [k for k in req if ustd.get(k)]
            if got: print(f"UNIT STANDARDS for {unit.get('id', uf)} (added for this unit; apply with the video's):")
            for k in got: print(f"--- unit · {k} ---\n" + _j.dumps(ustd[k], indent=1, ensure_ascii=False))
            for tp in fm.get("target_paths") or []:
                m = _re.match(r"/beats/(\d+)", tp)
                if not m: continue
                beats = unit.get("beats") or []
                i = int(m.group(1))
                if i < len(beats):
                    bstd = beats[i].get("standards") or {}
                    for k in [k for k in req if bstd.get(k)]:
                        print(f"--- beat {beats[i].get('id', i)} · {k} (rare, this beat only) ---\n" + _j.dumps(bstd[k], indent=1, ensure_ascii=False))
    if sk:
        print(f"injected: skill {sk[0]} sha256:{sk[2]} (pinned in instance as skill_sha)")
        print("SKILL (craft, not contract — the type's checks still rule; Hadi lines outrank):\n" + sk[1])
    print("TYPE INSTRUCTIONS:\n" + body)

if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]: selftest()
    else: main()
