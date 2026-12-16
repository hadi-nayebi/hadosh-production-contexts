#!/usr/bin/env python3
"""orch_wake.py — what the lead (Ravi-main, or Noema-main for her team) runs at the start of its TLDR wake.

  orch_wake.py --lanes context,learning,reviews,teamwork,dispatcher --throughput lanes.json [--high 120 --low 30]

Prints, per lane: claimable minutes in queue vs high/low water marks (minutes of that lane's measured
throughput), REFILL flags, and every lifecycle exception the lead must act on this wake:
KILLED (investigate + change + reactivate), ESCALATED, REJECTED without redo, HELD over 2h, SUBMITTED awaiting review.
Seesaw: lanes under LOW are refilled first (OPS-INSTANCE-CREATE); otherwise the lead spends the wake on SYS-LENS.
"""
import os, sys, json, argparse, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import jobs

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--lanes", required=True); ap.add_argument("--throughput")
    ap.add_argument("--high", type=float, default=120); ap.add_argument("--low", type=float, default=30); a = ap.parse_args()
    lanes = a.lanes.split(","); thr = json.load(open(a.throughput)) if a.throughput and os.path.exists(a.throughput) else {}
    jobs.ensure_root()  # queueR139 cwd trap: empty queues from plans/ were silent
    killed = jobs.kill_scan(); jobs.readiness(); now = jobs.now()
    q = {l: 0.0 for l in lanes}; exc = {"KILLED": [], "ESCALATED": [], "REJECTED": [], "HELD>2h": [], "SUBMITTED": []}
    for _, fm, _ in jobs.all_inst():
        s = fm.get("lifecycle"); iid = fm["instance_id"]
        if s == "CLAIMABLE":
            for l in lanes:
                if l == fm.get("default_lane"): q[l] += fm.get("estimated_minutes", 10)
        if s in ("KILLED", "ESCALATED", "SUBMITTED"): exc[s].append(iid)
        if s == "REJECTED" and not os.path.exists(jobs.inst_path(iid + "-R")) and not iid.endswith("-R"): exc["REJECTED"].append(iid)
        if s == "HELD":
            h = [x for x in fm.get("history", []) if "->HELD" in x]
            if h and (now - jobs.parse_t(h[-1].split()[0])).total_seconds() > 7200: exc["HELD>2h"].append(f"{iid} on {fm.get('held_on')}")
    print("LANE QUEUES (claimable own-minutes; water marks in minutes of measured throughput)")
    refill = []
    for l in lanes:
        rate = float(thr.get(l, 1.0))  # worker-minutes the lane completes per clock minute; 1.0 until measured
        hours = q[l] / rate
        flag = "REFILL" if hours < a.low else ("full" if hours >= a.high else "ok")
        if flag == "REFILL": refill.append(l)
        print(f"  {l:<12} {q[l]:>6.0f} min queued · {hours:>5.0f} min of throughput · {flag}")
    print("EXCEPTIONS (act on every one this wake)")
    for k, v in exc.items(): print(f"  {k:<10} {len(v):>3}  {', '.join(v[:8])}")
    print("NEXT: " + (f"refill {', '.join(refill)} first (OPS-INSTANCE-CREATE from the day plan)" if refill else "lanes full → run SYS-LENS / repairs"))

if __name__ == "__main__": main()
