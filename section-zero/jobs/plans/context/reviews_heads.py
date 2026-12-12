#!/usr/bin/env python3
"""Reviews branch-head reader (Reviews 2026-12-11 23:27).

Why: the 23:12 rule said 'first 304 = stop', but a shell for-loop over
branches retried 3 more times at 23:27 (cli 15/15/h, core.remaining 4810).
A written rule does not bind a loop; this script does:
  1. Pre-checks ghbudget readers.json locally -- cli at cap = 0 API calls,
     prints LOCAL-ONLY and exits 0.
  2. Otherwise calls gh.py sequentially, per_page=3, and STOPS at the
     first 304/non-200. Never loops past a refusal.
Usage: reviews_heads.py [branch ...]   (default: the 4 review branches)
"""
import json, os, subprocess, sys, time

BRANCHES = ["muse/sz-jobs", "muse/section-zero-polish",
            "muse/sz-dashboard", "muse/sz-next"]
GH = os.path.expanduser(
    "~/workspace/custom-connectors/custom.github-pat/bin/gh.py")
STATE = os.path.expanduser(
    "~/workspace/goals/section-zero-polish-through-language-space/"
    "hidden_files/gitq/readers.json")
CLI_CAP = 15

def cli_calls():
    try:
        calls = json.load(open(STATE))["calls"]
    except Exception:
        return []
    # L-041: filter the window locally by each row's own timestamp.
    return sorted(ts for ts, g in calls
                  if g == "cli" and ts > time.time() - 3600)

def cli_used():
    return len(cli_calls())

def cli_expiry():
    """When the oldest in-window cli call leaves the hour (slot frees)."""
    c = cli_calls()
    return time.strftime("%H:%M:%S EST", time.localtime(c[0] + 3600)) if c else "?"

def main():
    branches = sys.argv[1:] or BRANCHES
    used = cli_used()
    if used >= CLI_CAP:
        print(f"LOCAL-ONLY cli {used}/{CLI_CAP}/h at cap; 0 calls made; "
              f"oldest cli call expires {cli_expiry()} (slot frees then); "
              "use ledger/jobstats, watermarks unchanged (unknown, not empty)")
        return 0
    for b in branches:
        if cli_used() >= CLI_CAP:
            print(f"STOP cli cap reached before {b}; remaining branches unread")
            break
        out = subprocess.run(
            ["python3", GH, "get",
             f"/repos/hadi-nayebi/hadosh-production-contexts/commits"
             f"?sha={b}&per_page=3"],
            capture_output=True, text=True, timeout=60).stdout
        try:
            d = json.loads(out)
        except Exception:
            print(f"{b} UNPARSEABLE (truncation?); stopping")
            break
        if d.get("status") != 200 or not isinstance(d.get("body"), list):
            print(f"{b} status={d.get('status')} "
                  f"{str(d.get('body'))[:160]}; STOP, no retry this run")
            break
        for c in d["body"]:
            print(b, c["sha"][:7], c["commit"]["author"]["name"],
                  c["commit"]["message"].split("\n")[0][:110])
    return 0

if __name__ == "__main__":
    sys.exit(main())
