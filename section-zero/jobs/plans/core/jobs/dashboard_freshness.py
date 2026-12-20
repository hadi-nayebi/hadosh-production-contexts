#!/usr/bin/env python3
"""Dashboard freshness gate (C463, A-1086; Hadi 2026-12-18 22:07 "This is
not up to date", 2026-12-19 14:03 two boards, 15:22 time series).

A board may print only numbers that still match their raw source files at
render time. This checker recomputes every headline number the boards
print from its source and names every differing field:

  beats_passed / beats_built (per unit U1-U7 + total)
      board census units[U].json.passed/built
      vs hidden_files/video_build/STATUS.json beats_reviewed_pass/beats_built
  workers
      board ravi_total vs len(workers) vs sum(by_type n)
  PDF stamps (U6+ verdicts)
      board units[U].pdf.state vs competition/verdicts.jsonl latest verdict
      (accepted-final/approved/final-100 -> approved, stamp-80 -> stamped)
  PDF blind scores
      board units[U].pdf.blind vs blind_scores.json genuine-blind row for
      that unit+version (description-check rows never count)
  deviation (only when the board prints one)
      board deviation vs plan/glossary.json PARTIAL+DESCRIBED-ONLY count
  source age
      a source file older than board_ts - max_age (default 60 min, the
      census STALE_MIN) is named STALE: the board claims a time its
      sources never reached.

Mismatch, missing source, or stale source -> not fresh, every differing
field named. The draw path (hidden_files/dashboard/ts_boards.py render())
watermarks both boards STALE with these fields, and --strict refuses to
render at all. A stale board is never printed as current.

Usage:
  dashboard_freshness.py [--census FILE] [--max-age-min N] [--json]
      default census = newest census/census-*.json; exit 0 fresh, 1 STALE
  dashboard_freshness.py --selftest   planted stale beats refused etc.
"""
import glob
import json
import os
import sys
import time

HOME = os.path.expanduser("~")
GOAL = f"{HOME}/workspace/goals/section-zero-polish-through-language-space"
HF = f"{GOAL}/hidden_files"
PLANS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

DEFAULT_SOURCES = {
    "status": f"{HF}/video_build/STATUS.json",
    "verdicts": f"{HF}/competition/verdicts.jsonl",
    "blind": f"{HF}/dashboard/blind_scores.json",
    "glossary": os.path.join(PLANS, "plan", "glossary.json"),
}
VERDICT_STATE = {"accepted-final": "approved", "approved": "approved",
                 "final-100": "approved", "stamp-80": "stamped",
                 "stamp80": "stamped"}


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _is_blind_row(r):
    txt = f"{r.get('by', '')} {r.get('kind', '')} {r.get('score_kind', '')}".lower()
    if "not blind" in txt or "description" in txt:
        return False
    return "blind" in txt or "non-maker" not in txt


def check(board, sources=None, now=None, max_age_min=60):
    """board = census dict about to be drawn. Returns (fresh, problems[]).
    Each problem names the differing field: 'STALE beats_passed: board 38
    != STATUS.json 39'."""
    src = dict(DEFAULT_SOURCES)
    if sources:
        src.update(sources)
    problems = []
    board_ts = board.get("ts") or now or int(time.time())
    units = board.get("units") or {}

    def source_age(name, age_gate=False):
        # age gate only for continuously-updated sources (STATUS): verdicts
        # and blind scores are event ledgers, legitimately old when nothing
        # new was stamped/scored -- their mismatch check is the gate.
        try:
            mtime = os.path.getmtime(src[name])
        except OSError:
            problems.append(f"STALE {name}: source missing {src[name]}")
            return None
        age_before_board = (board_ts - mtime) / 60
        if age_gate and age_before_board > max_age_min:
            problems.append(
                f"STALE {name}: source {age_before_board:.0f} min older than "
                f"board time (limit {max_age_min}) {src[name]}")
        return mtime

    # beats passed/built vs STATUS.json
    if source_age("status", age_gate=True) is not None:
        try:
            status = _load(src["status"]).get("units", {})
        except Exception as e:
            problems.append(f"STALE status: unreadable {src['status']}: {e}")
            status = {}
        for field, sfield in (("beats_passed", "beats_reviewed_pass"),
                              ("beats_built", "beats_built")):
            board_total = src_total = 0
            for u in range(1, 8):
                k = f"U{u}"
                b = (units.get(k, {}).get("json") or {}).get(
                    "passed" if field == "beats_passed" else "built")
                s = (status.get(k) or {}).get(sfield)
                if isinstance(b, (int, float)):
                    board_total += b
                if isinstance(s, (int, float)):
                    src_total += s
                if b is not None and s is not None and b != s:
                    problems.append(
                        f"STALE {field} {k}: board {b} != STATUS.json {s}")
            if board_total != src_total:
                problems.append(
                    f"STALE {field}: board {board_total} != STATUS.json {src_total}")

    # workers: headline vs roster vs by_type
    total = board.get("ravi_total")
    roster = len(board.get("workers") or [])
    by_type = sum((v or {}).get("n", 0) for v in (board.get("by_type") or {}).values())
    if total is not None and total != roster:
        problems.append(f"STALE workers: board ravi_total {total} != roster {roster}")
    if total is not None and board.get("by_type") and total != by_type:
        problems.append(f"STALE workers: board ravi_total {total} != by_type sum {by_type}")

    # PDF stamps vs verdicts.jsonl (latest verdict per unit wins)
    if source_age("verdicts") is not None:
        latest = {}
        try:
            for line in open(src["verdicts"], encoding="utf-8"):
                try:
                    v = json.loads(line)
                except Exception:
                    continue
                unit = v.get("unit")
                key = unit if isinstance(unit, str) else f"U{unit}"
                latest[key] = v
        except OSError as e:
            problems.append(f"STALE verdicts: unreadable {src['verdicts']}: {e}")
        for k, v in sorted(latest.items()):
            want = VERDICT_STATE.get(v.get("verdict"))
            if want is None or k not in units:
                continue
            got = (units[k].get("pdf") or {}).get("state")
            if got != want:
                problems.append(
                    f"STALE pdf_stamp {k}: board state {got} != verdicts.jsonl "
                    f"{v.get('verdict')} ({v.get('version')}) -> {want}")

    # PDF blind scores vs blind_scores.json
    if source_age("blind") is not None:
        try:
            rows = _load(src["blind"]).get("scores", [])
        except Exception as e:
            problems.append(f"STALE blind: unreadable {src['blind']}: {e}")
            rows = []
        blind = {}
        for r in rows:
            if _is_blind_row(r):
                blind[(r.get("unit"), r.get("version"))] = r.get("score")
        for k, cell in sorted(units.items()):
            pdf = cell.get("pdf") or {}
            if pdf.get("blind") is None or pdf.get("version") is None:
                continue
            want = blind.get((int(k[1:]), pdf["version"]))
            if want is not None and pdf["blind"] != want:
                problems.append(
                    f"STALE pdf_blind {k} v{pdf['version']}: board {pdf['blind']} "
                    f"!= blind_scores.json {want}")

    # deviation, only when the board prints one
    if board.get("deviation") is not None and source_age("glossary") is not None:
        try:
            g = _load(src["glossary"])
            concepts = g if isinstance(g, list) else g.get("concepts", [])
            want = sum(1 for c in concepts
                       if c.get("status") in ("PARTIAL", "DESCRIBED-ONLY"))
            if board["deviation"] != want:
                problems.append(
                    f"STALE deviation: board {board['deviation']} != glossary.json {want}")
        except Exception as e:
            problems.append(f"STALE glossary: unreadable {src['glossary']}: {e}")

    return (not problems), problems


def latest_census():
    files = sorted(glob.glob(f"{HF}/dashboard/census/census-*.json"))
    return files[-1] if files else None


def selftest():
    import tempfile
    cases = []

    def fixture(tmp, board_beats=39, status_beats=39, workers=2, roster=2,
                u8_state="stamped", blind_board=78, deviation=None,
                status_age_min=0):
        ts = int(time.time())
        units = {}
        for u in range(1, 15):
            units[f"U{u}"] = {"pdf": {"state": "approved", "pct": 100},
                              "json": {"passed": 0, "built": 0}}
        units["U3"]["json"] = {"passed": board_beats, "built": board_beats}
        units["U8"]["pdf"] = {"state": u8_state, "pct": 80, "label": "v31 80"}
        units["U9"]["pdf"] = {"state": "below80", "pct": 62, "version": 9,
                              "blind": blind_board}
        board = {"ts": ts, "ravi_total": workers, "units": units,
                 "workers": [{"agent_id": str(i)} for i in range(roster)],
                 "by_type": {"Other": {"n": workers}}}
        if deviation is not None:
            board["deviation"] = deviation
        status = {"units": {f"U{u}": {"beats_reviewed_pass": 0, "beats_built": 0}
                            for u in range(1, 8)}}
        status["units"]["U3"] = {"beats_reviewed_pass": status_beats,
                                 "beats_built": status_beats}
        paths = {}
        for name, data in (("status", status),
                           ("blind", {"scores": [
                               {"unit": 9, "version": 9, "score": 78,
                                "by": "blind gates-first"},
                               {"unit": 9, "version": 9, "score": 56,
                                "by": "non-maker description-checked (NOT blind)"}]}),
                           ("glossary", {"concepts": [
                               {"status": "PARTIAL"}, {"status": "DESCRIBED-ONLY"},
                               {"status": "IMPLEMENTED"}]})):
            paths[name] = os.path.join(tmp, name + ".json")
            json.dump(data, open(paths[name], "w"))
        paths["verdicts"] = os.path.join(tmp, "verdicts.jsonl")
        with open(paths["verdicts"], "w") as f:
            f.write(json.dumps({"unit": "U8", "version": "v31",
                                "verdict": "stamp-80"}) + "\n")
        if status_age_min:
            old = ts - status_age_min * 60
            os.utime(paths["status"], (old, old))
        return board, paths

    with tempfile.TemporaryDirectory() as tmp:
        fresh, probs = check(*fixture(tmp))
        cases.append(fresh and not probs)                                   # 1 matching board passes
        fresh, probs = check(*fixture(tmp, board_beats=38, status_beats=39))
        cases.append(not fresh and any("beats_passed" in p and "38" in p
                                       and "39" in p for p in probs))       # 2 planted stale beats 38 vs 39 refused, field named
        fresh, probs = check(*fixture(tmp, workers=19, roster=18))
        cases.append(not fresh and any("workers" in p for p in probs))      # 3 workers mismatch
        fresh, probs = check(*fixture(tmp, u8_state="below80"))
        cases.append(not fresh and any("pdf_stamp U8" in p for p in probs)) # 4 stamp mismatch
        fresh, probs = check(*fixture(tmp, blind_board=56))
        cases.append(not fresh and any("pdf_blind U9" in p for p in probs)) # 5 description score printed as blind
        fresh, probs = check(*fixture(tmp, deviation=327))
        cases.append(not fresh and any("deviation" in p for p in probs))    # 6 deviation mismatch
        fresh, probs = check(*fixture(tmp, deviation=2))
        cases.append(fresh)                                                 # 7 matching deviation passes
        fresh, probs = check(*fixture(tmp, status_age_min=180))
        cases.append(not fresh and any("status" in p and "older" in p
                                       for p in probs))                     # 8 source older than board refused
        board, paths = fixture(tmp)
        paths["status"] = os.path.join(tmp, "missing.json")
        fresh, probs = check(board, paths)
        cases.append(not fresh and any("missing" in p for p in probs))      # 9 missing source refused
    ok = all(cases)
    print(f"dashboard_freshness selftest {sum(cases)}/{len(cases)} "
          f"{'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    census_path, max_age, as_json = None, 60, False
    it = iter(argv)
    for a in it:
        if a == "--census":
            census_path = next(it, None)
        elif a == "--max-age-min":
            max_age = int(next(it, "60"))
        elif a == "--json":
            as_json = True
        else:
            print(__doc__)
            return 2
    census_path = census_path or latest_census()
    if not census_path:
        print("STALE census: no census file found")
        return 1
    board = _load(census_path)
    fresh, problems = check(board, max_age_min=max_age)
    if as_json:
        print(json.dumps({"fresh": fresh, "census": census_path,
                          "problems": problems}))
    elif fresh:
        print(f"dashboard fresh: {os.path.basename(census_path)} headline "
              f"numbers match STATUS/verdicts/blind sources")
    else:
        for p in problems:
            print(p)
    return 0 if fresh else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
