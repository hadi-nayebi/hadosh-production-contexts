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
import os, sys, argparse, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import jobs

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--lane", required=True); ap.add_argument("--worker", required=True)
    ap.add_argument("--tags"); ap.add_argument("--claim", action="store_true"); a = ap.parse_args()
    killed = jobs.kill_scan(); unlocked = jobs.readiness()
    mine = [(fm["instance_id"], fm["lifecycle"]) for _, fm, _ in jobs.all_inst()
            if fm.get("lifecycle") in ("CLAIMED", "RUNNING", "BLOCKED") and (fm.get("claimed_by") or "").startswith(a.lane)]
    print(f"[lane {a.lane}] killed now: {killed or 'none'} · unlocked: {len(unlocked)} · open own: {mine or 'none'}")
    if mine:
        print("FINISH OWN FIRST:", ", ".join(i for i, _ in mine)); sys.exit(0)
    n = jobs.next_for(a.lane, a.tags.split(",") if a.tags else None)
    if not n:
        subs = [fm["instance_id"] for _, fm, _ in jobs.all_inst() if fm.get("lifecycle") == "SUBMITTED"
                and not (fm.get("claimed_by") or "").startswith(a.lane)]
        print("NONE claimable." + (f" Review instead (non-maker): {subs[:5]}" if subs else "")); sys.exit(3)
    _, _, iid, p, fm, body = n
    if not a.claim: print(f"NEXT {iid} ({fm.get('type_id')}, {fm.get('estimated_minutes')}m)"); sys.exit(0)
    fm = jobs.claim(iid, a.worker)
    overlay = os.path.join(jobs.TYPES, "lanes", a.lane + ".md")
    print(f"CLAIMED {iid} · kill at {fm['kill_at']} ({fm['kill_at_minutes']} min)\n"
          f"OBJECTIVE: {fm.get('objective')}\nTARGET FILES: {fm.get('target_files')}\nTARGET PATHS: {fm.get('target_paths')}\n"
          f"MAY CREATE: {fm.get('may_create_paths')}\nSOURCE: {fm.get('source')}\n")
    if fm.get("redo_of"): print(f"REDO OF {fm['redo_of']} — reviewer cause: {fm.get('reviewer_cause')}\n")
    if os.path.exists(overlay): print("LANE OVERLAY:\n" + open(overlay).read())
    req = fm.get("standards_groups") or fm.get("requires_standards") or []
    if req:
        import json as _j
        vj = os.environ.get("JOBS_VIDEO_JSON") or fm.get("video_json") or "video.json"
        try: std = _j.load(open(vj)).get("standards", {})
        except Exception as e: print(f"STANDARDS: cannot read {vj}: {e} — STOP, do not run without them"); sys.exit(4)
        miss = [k for k in req if k not in std]
        if miss: print(f"STANDARDS MISSING in {vj}: {miss} — STOP, held_on standards"); sys.exit(4)
        print("PROJECT STANDARDS — defined for this project; apply them where relevant:")
        for k in req: print(f"--- {k} ---\n" + _j.dumps(std[k], indent=1, ensure_ascii=False))
    print("TYPE INSTRUCTIONS:\n" + body)

if __name__ == "__main__": main()
