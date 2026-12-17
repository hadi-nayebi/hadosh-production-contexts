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
import math
import re
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone


NOTE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")


def parse_iso(s):
    if not isinstance(s, str):
        raise ValueError(f"not an ISO8601 string: {s!r}")
    dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError(f"ISO8601 needs a timezone offset: {s!r}")
    return dt


def commit_time(repo, relpath):
    r = subprocess.run(
        ["git", "-C", repo, "log", "-1", "--format=%cI", "--", relpath],
        capture_output=True, text=True)
    out = r.stdout.strip()
    if r.returncode != 0 or not out:
        return None
    try:
        return parse_iso(out)
    except ValueError:
        return None


def check_sweep(sweep, repo, now, tolerance_min=1.0,
                inbox_glob="plans/hq/inbox_*/{note_id}*.md"):
    errs = []
    if isinstance(tolerance_min, bool) or not isinstance(tolerance_min, (int, float)) \
            or not math.isfinite(tolerance_min) or tolerance_min < 0:
        return [f"tolerance_min {tolerance_min!r} is not a finite number >= 0"]
    if not isinstance(now, datetime) or now.tzinfo is None:
        return ["now must be a timezone-aware datetime"]
    if not isinstance(inbox_glob, str) or inbox_glob.count("{note_id}") != 1 \
            or "{" in inbox_glob.replace("{note_id}", "") \
            or "}" in inbox_glob.replace("{note_id}", "") \
            or os.path.isabs(inbox_glob) \
            or ".." in inbox_glob.replace("\\", "/").split("/"):
        return [f"inbox_glob {inbox_glob!r} must be a repo-relative glob "
                "with exactly one {note_id} placeholder and no .."]
    channels = sweep.get("channels") if isinstance(sweep, dict) else None
    if not isinstance(channels, list) or not channels:
        return ["sweep has no channels list"]
    seen_questions = set()
    seen_channels = set()
    for ch in channels:
        name = ch.get("channel", "?") if isinstance(ch, dict) else "?"
        if not isinstance(ch, dict):
            errs.append(f"{name}: channel row is not an object")
            continue
        if not isinstance(name, str) or not name.strip():
            errs.append(f"channel {name!r} is not a non-empty string")
            continue
        if name.strip().casefold() in seen_channels:
            errs.append(f"{name}: duplicate channel row")
        seen_channels.add(name.strip().casefold())
        if "email" in re.sub(r"[^a-z]", "", name.lower()):
            errs.append(f"{name}: email is never a swept channel")
        questions = ch.get("open_questions", [])
        if not isinstance(questions, list):
            errs.append(f"{name}: open_questions is not a list")
            questions = []
        for q in questions:
            nid = q.get("note_id") if isinstance(q, dict) else None
            if not isinstance(nid, str) or not NOTE_ID.match(nid):
                errs.append(f"{name}: open-question note_id {nid!r} is not a note id")
                continue
            if nid in seen_questions:
                errs.append(f"{name}: duplicate open-question note_id {nid}")
            seen_questions.add(nid)
        if "minted_rows" in ch and not isinstance(ch["minted_rows"], list):
            errs.append(f"{name}: minted_rows is not a list")
        lag = ch.get("lag_minutes")
        if isinstance(lag, bool) or not isinstance(lag, (int, float)) \
                or not math.isfinite(lag) or lag < 0:
            errs.append(f"{name}: lag_minutes {lag!r} is not a number >= 0")
            continue
        oldest = ch.get("oldest_unanswered")
        if oldest is None:
            if lag != 0:
                errs.append(f"{name}: oldest_unanswered null but lag_minutes {lag} != 0")
            continue
        if not isinstance(oldest, str) or not NOTE_ID.match(oldest):
            errs.append(f"{name}: oldest_unanswered {oldest!r} is not a note id "
                        "(glob/traversal shapes refuse)")
            continue
        pattern = os.path.join(repo, inbox_glob.format(note_id=oldest))
        hits = sorted(glob.glob(pattern))
        if len(hits) != 1:
            errs.append(f"{name}: note {oldest} resolves to {len(hits)} files "
                        f"under {inbox_glob}, need exactly 1")
            continue
        repo_real = os.path.realpath(repo)
        if os.path.commonpath([repo_real, os.path.realpath(hits[0])]) != repo_real:
            errs.append(f"{name}: note {oldest} resolves outside the repo")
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

        def sweep(lag, oldest="r-900", questions=None, channel="inbox_ravi",
                  minted=None):
            return {"channels": [{"channel": channel,
                                  "oldest_unanswered": oldest,
                                  "lag_minutes": lag,
                                  "open_questions": [] if questions is None else questions,
                                  "minted_rows": [] if minted is None else minted}]}

        cases = [
            ("honest lag 30 passes", sweep(30), 0, {}),
            ("lag within tolerance passes", sweep(30.5), 0, {}),
            ("understated lag refused", sweep(5), 3, {}),
            ("overstated lag refused", sweep(90), 3, {}),
            ("null oldest with lag refused", sweep(12, oldest=None), 3, {}),
            ("null oldest lag 0 passes", sweep(0, oldest=None), 0, {}),
            ("missing note refused", sweep(30, oldest="r-999"), 3, {}),
            ("email channel refused", sweep(0, oldest=None, channel="email"), 3, {}),
            ("e-mail channel refused", sweep(0, oldest=None, channel="e-mail"), 3, {}),
            ("duplicate question refused",
             {"channels": sweep(30, questions=[{"note_id": "r-900"}])["channels"]
              + sweep(0, oldest=None, channel="inbox_noema",
                      questions=[{"note_id": "r-900"}])["channels"]}, 3, {}),
            ("NaN lag refused", sweep(float("nan")), 3, {}),
            ("inf lag refused", sweep(float("inf")), 3, {}),
            ("inf tolerance refused", sweep(5), 3, {"tolerance_min": float("inf")}),
            ("NaN tolerance refused", sweep(5), 3, {"tolerance_min": float("nan")}),
            ("negative tolerance refused", sweep(30), 3, {"tolerance_min": -1}),
            ("glob-star oldest refused", sweep(30, oldest="r-*"), 3, {}),
            ("traversal oldest refused", sweep(30, oldest="../../secret"), 3, {}),
            ("absolute inbox-glob refused", sweep(30), 3,
             {"inbox_glob": os.path.join(repo, "plans/hq/inbox_ravi/r-900.md")}),
            ("no-placeholder inbox-glob refused", sweep(30, oldest="anything"), 3,
             {"inbox_glob": "plans/hq/inbox_ravi/r-900.md"}),
            ("dotdot inbox-glob refused", sweep(30), 3,
             {"inbox_glob": "../{note_id}.md"}),
            ("question without note_id refused",
             sweep(30, questions=[{}]), 3, {}),
            ("open_questions not a list refused",
             sweep(30, questions="ab"), 3, {}),
            ("numeric channel refused", sweep(30, channel=123), 3, {}),
            ("duplicate channel refused",
             {"channels": sweep(30)["channels"] + sweep(30)["channels"]}, 3, {}),
            ("minted_rows not a list refused", sweep(30, minted="banana"), 3, {}),
        ]
        for label, sw, want, kw in cases:
            errs = check_sweep(sw, repo, now, **kw)
            got = 3 if errs else 0
            assert got == want, (label, errs)
        n = len(cases)
        # bool lag True would pass as 1 at now+1min on pristine code
        errs = check_sweep(sweep(True), repo,
                           parse_iso("2026-12-15T19:01:00+00:00"))
        assert errs, "bool lag"; n += 1
        # CLI exactness: --selftest anywhere must not hijack a sweep
        sweep_path = os.path.join(td, "sweep.json")
        with open(sweep_path, "w") as f:
            json.dump(sweep(5), f)
        cli_cases = [
            ["liaison_check.py", "--selftest", "extra"],
            ["liaison_check.py", "sweep", sweep_path, "--repo", repo, "--selftest"],
            ["liaison_check.py", "sweep", sweep_path, "--repo", repo, "--bogus", "x"],
            ["liaison_check.py", "sweep", sweep_path, "--repo", repo,
             "--repo", repo],
            ["liaison_check.py", "sweep", sweep_path, "--repo", repo,
             "--now", "garbage"],
            ["liaison_check.py", "sweep", sweep_path, "--repo", repo,
             "--now", "2026-12-15T19:30:00"],
            ["liaison_check.py", "sweep", sweep_path, "--repo", repo,
             "--tolerance-min", "inf"],
            ["liaison_check.py", "sweep", sweep_path, "--repo", repo,
             "--tolerance-min", "nan"],
            ["liaison_check.py", "sweep", sweep_path, "--repo"],
        ]
        for argv in cli_cases:
            assert main(argv) == 2, argv; n += 1
        # duplicate JSON keys in the sweep file refuse, last does not win
        dup_path = os.path.join(td, "dup.json")
        with open(dup_path, "w") as f:
            f.write('{"channels": [], "channels": ['
                    '{"channel": "inbox_ravi", "oldest_unanswered": null,'
                    ' "lag_minutes": 0, "open_questions": [],'
                    ' "minted_rows": []}]}')
        assert main(["liaison_check.py", "sweep", dup_path,
                     "--repo", repo]) == 2; n += 1
        print(f"liaison_check --selftest PASS ({n}/{n} planted)")
    return 0


def _no_dup_keys(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"duplicate JSON key {k!r}")
        obj[k] = v
    return obj


def main(argv):
    if argv[1:] == ["--selftest"]:
        return selftest()
    if len(argv) < 3 or argv[1] != "sweep" or argv[2].startswith("--"):
        print(__doc__)
        return 2
    sweep_path = argv[2]
    opts = {}
    i = 3
    while i < len(argv):
        key = argv[i]
        if key not in ("--repo", "--now", "--tolerance-min", "--inbox-glob") \
                or i + 1 >= len(argv) or key[2:] in opts:
            print(f"usage: unexpected or duplicate argument {key}")
            return 2
        opts[key[2:]] = argv[i + 1]
        i += 2
    if "repo" not in opts:
        print("usage: liaison_check.py sweep SWEEP_JSON --repo REPO [--now ISO] "
              "[--tolerance-min N] [--inbox-glob GLOB]")
        return 2
    try:
        with open(sweep_path, encoding="utf-8") as f:
            sweep = json.load(f, object_pairs_hook=_no_dup_keys)
    except (OSError, ValueError) as e:
        print(f"REFUSED sweep unreadable: {e}")
        return 2
    try:
        now = parse_iso(opts["now"]) if "now" in opts else datetime.now(timezone.utc)
        tolerance = float(opts.get("tolerance-min", 1.0))
    except ValueError as e:
        print(f"usage: {e}")
        return 2
    if not math.isfinite(tolerance) or tolerance < 0:
        print(f"usage: --tolerance-min {opts.get('tolerance-min')!r} "
              "is not a finite number >= 0")
        return 2
    errs = check_sweep(
        sweep, opts["repo"], now,
        tolerance_min=tolerance,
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
