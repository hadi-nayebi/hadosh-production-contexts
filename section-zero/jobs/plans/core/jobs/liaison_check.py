#!/usr/bin/env python3
"""Liaison sweep lag proof (OPS-LIAISON-SWEEP deliverable 3, HARDENING plan job).

Recomputes each channel's lag from git log instead of trusting the sweep:
lag_minutes must equal (now - commit time of the oldest unanswered note)
within tolerance. Video-agnostic; no GitHub calls, local git only.

  liaison_check.py sweep SWEEP_JSON --repo REPO [--now ISO8601]
                   [--tolerance-min N] [--inbox-glob GLOB]
      exit 0 = every channel lag recomputes; exit 3 = refused (named);
      exit 2 = usage / unreadable input.
  liaison_check.py --selftest   planted cases in a temp git repo.

Sweep shape (OPS-LIAISON-SWEEP deliverable 1):
  {"channels": [{"channel": str, "oldest_unanswered": note_id|null,
                 "lag_minutes": number, "open_questions": [...],
                 "minted_rows": [...]}, ...]}
A note id resolves to exactly one file matching --inbox-glob (default
"plans/hq/inbox_*/<note_id>*.md") under --repo; zero or several matches
refuse (a lag claimed for a note git cannot see is not proof).
oldest_unanswered null requires lag_minutes == 0. Open-question note_ids
must be unique across channels. Email is never a swept channel.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone


def parse_iso(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def commit_time(repo, relpath):
    r = subprocess.run(
        ["git", "-C", repo, "log", "-1", "--format=%cI", "--", relpath],
        capture_output=True, text=True)
    out = r.stdout.strip()
    if r.returncode != 0 or not out:
        return None
    return parse_iso(out)


def check_sweep(sweep, repo, now, tolerance_min=1.0,
                inbox_glob="plans/hq/inbox_*/{note_id}*.md"):
    errs = []
    channels = sweep.get("channels") if isinstance(sweep, dict) else None
    if not isinstance(channels, list) or not channels:
        return ["sweep has no channels list"]
    seen_questions = set()
    for ch in channels:
        name = ch.get("channel", "?") if isinstance(ch, dict) else "?"
        if not isinstance(ch, dict):
            errs.append(f"{name}: channel row is not an object")
            continue
        if "email" in str(name).lower():
            errs.append(f"{name}: email is never a swept channel")
        for q in ch.get("open_questions") or []:
            nid = q.get("note_id") if isinstance(q, dict) else None
            if nid in seen_questions:
                errs.append(f"{name}: duplicate open-question note_id {nid}")
            seen_questions.add(nid)
        lag = ch.get("lag_minutes")
        if not isinstance(lag, (int, float)) or lag < 0:
            errs.append(f"{name}: lag_minutes {lag!r} is not a number >= 0")
            continue
        oldest = ch.get("oldest_unanswered")
        if oldest is None:
            if lag != 0:
                errs.append(f"{name}: oldest_unanswered null but lag_minutes {lag} != 0")
            continue
        if not isinstance(oldest, str) or not oldest:
            errs.append(f"{name}: oldest_unanswered {oldest!r} is not a note id")
            continue
        pattern = os.path.join(repo, inbox_glob.format(note_id=oldest))
        hits = sorted(glob.glob(pattern))
        if len(hits) != 1:
            errs.append(f"{name}: note {oldest} resolves to {len(hits)} files "
                        f"under {inbox_glob}, need exactly 1")
            continue
        rel = os.path.relpath(hits[0], repo)
        ct = commit_time(repo, rel)
        if ct is None:
            errs.append(f"{name}: note {oldest} ({rel}) has no git commit time")
            continue
        recomputed = (now - ct).total_seconds() / 60.0
        if recomputed < -tolerance_min:
            errs.append(f"{name}: note {oldest} commit time is after now "
                        f"({recomputed:.1f} min); clock or note is wrong")
        elif abs(recomputed - lag) > tolerance_min:
            errs.append(f"{name}: lag_minutes {lag} != recomputed "
                        f"{recomputed:.1f} from git log of {rel} "
                        f"(tolerance {tolerance_min} min)")
    return errs


def selftest():
    with tempfile.TemporaryDirectory() as td:
        repo = os.path.join(td, "repo")
        inbox = os.path.join(repo, "plans/hq/inbox_ravi")
        os.makedirs(inbox)
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
                   GIT_AUTHOR_DATE="2026-12-15T19:00:00+00:00",
                   GIT_COMMITTER_DATE="2026-12-15T19:00:00+00:00")
        subprocess.run(["git", "init", "-q", repo], check=True, env=env)
        with open(os.path.join(inbox, "r-900.md"), "w") as f:
            f.write("# r-900\n")
        subprocess.run(["git", "-C", repo, "add", "-A"], check=True, env=env)
        subprocess.run(["git", "-C", repo, "commit", "-qm", "note"],
                       check=True, env=env)
        now = parse_iso("2026-12-15T19:30:00+00:00")  # lag exactly 30

        def sweep(lag, oldest="r-900", questions=None, channel="inbox_ravi"):
            return {"channels": [{"channel": channel,
                                  "oldest_unanswered": oldest,
                                  "lag_minutes": lag,
                                  "open_questions": questions or [],
                                  "minted_rows": []}]}

        cases = [
            ("honest lag 30 passes", sweep(30), 0),
            ("lag within tolerance passes", sweep(30.5), 0),
            ("understated lag refused", sweep(5), 3),
            ("overstated lag refused", sweep(90), 3),
            ("null oldest with lag refused", sweep(12, oldest=None), 3),
            ("null oldest lag 0 passes", sweep(0, oldest=None), 0),
            ("missing note refused", sweep(30, oldest="r-999"), 3),
            ("email channel refused", sweep(0, oldest=None, channel="email"), 3),
            ("duplicate question refused",
             {"channels": sweep(30, questions=[{"note_id": "r-900"}])["channels"]
              + sweep(0, oldest=None, channel="inbox_noema",
                      questions=[{"note_id": "r-900"}])["channels"]}, 3),
        ]
        for label, sw, want in cases:
            errs = check_sweep(sw, repo, now)
            got = 3 if errs else 0
            assert got == want, (label, errs)
        print(f"liaison_check --selftest PASS ({len(cases)}/{len(cases)} planted)")
    return 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if len(argv) < 2 or argv[1] != "sweep":
        print(__doc__)
        return 2
    sweep_path = argv[2] if len(argv) > 2 else None
    opts = {}
    i = 3
    while i < len(argv):
        if argv[i].startswith("--") and i + 1 < len(argv):
            opts[argv[i][2:]] = argv[i + 1]
            i += 2
        else:
            print(f"usage: unexpected argument {argv[i]}")
            return 2
    if not sweep_path or "repo" not in opts:
        print("usage: liaison_check.py sweep SWEEP_JSON --repo REPO [--now ISO] "
              "[--tolerance-min N] [--inbox-glob GLOB]")
        return 2
    try:
        sweep = json.load(open(sweep_path, encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"REFUSED sweep unreadable: {e}")
        return 2
    now = parse_iso(opts["now"]) if "now" in opts else datetime.now(timezone.utc)
    errs = check_sweep(
        sweep, opts["repo"], now,
        tolerance_min=float(opts.get("tolerance-min", 1.0)),
        inbox_glob=opts.get("inbox-glob", "plans/hq/inbox_*/{note_id}*.md"))
    for e in errs:
        print("REFUSED", e)
    if errs:
        return 3
    print(f"OK liaison sweep lag recomputes from git log "
          f"({len(sweep['channels'])} channels)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
