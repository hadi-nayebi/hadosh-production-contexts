"""G5 check (U3-EXIT-PHRASE-CHECK): a label exit waits for its phrase.

Screenshot 4 (Dec 24): Unit 2 "Right means larger" grew f1621-1661, held
only f1661-1681 (0.67 s) and shrank while "larger" (onset f1680) was still
the subject. Root cause (SCREENSHOT-TRACE G5): the exit was authored right
after the growth, not held to the end of the phrase that names it.

Rule, per exit row:
  exit_start_frame >= phrase_end_frame                      (never leave
                                                             mid-phrase)
  exit_start_frame >= phrase_end_frame + hold_frames        (~1 s hold)
  ... unless the next subject replaces it: a replacement_frame inside
  [phrase_end_frame, exit_start_frame] excuses the hold, never the
  mid-phrase exit.

Input table (JSON), built from the locked word times + dump presence:
  {"fps": 30, "hold_frames": 30, "exit_count": 2,
   "exits": [{"object": str, "exit_start_frame": int,
              "phrase_words": str, "phrase_end_frame": int,
              "replaced_by": str, "replacement_frame": int}, ...]}
phrase_end_frame is the end of the last word of the naming phrase from the
locked alignment (onset + word duration), in the same frame numbering as
exit_start_frame. replaced_by/replacement_frame are optional, both or
neither.

Fail-closed: unknown or misspelled keys, missing fields (incl. a missing
phrase_end_frame), wrong types, empty exits and duplicate rows all fail
by name -- a row the check cannot read is never silently skipped.

CLI: python3 check_exit_phrase.py <table.json>   (exit 1 on any problem)
"""
import json
import sys

TOP_KEYS = {"fps", "hold_frames", "exit_count", "exits"}
ROW_REQUIRED = {"object", "exit_start_frame", "phrase_words", "phrase_end_frame"}
ROW_OPTIONAL = {"replaced_by", "replacement_frame"}


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def check_exit_phrase(table):
    """Return (ok, problems). Pure; never raises on malformed input."""
    problems = []
    if not isinstance(table, dict):
        return False, [f"table is {type(table).__name__}, not an object"]
    for k in sorted(set(table) - TOP_KEYS):
        problems.append(f"unknown top-level key {k!r} (misspelling?)")
    for k in sorted(TOP_KEYS - set(table)):
        problems.append(f"missing top-level key {k!r}")
    fps, hold, exits = table.get("fps"), table.get("hold_frames"), table.get("exits")
    count = table.get("exit_count")
    if not _is_int(count) or count <= 0:
        problems.append(f"exit_count {count!r} is not a positive integer "
                        f"(declared census of exits; a dropped row must fail)")
    if not _is_int(fps) or fps <= 0:
        problems.append(f"fps {fps!r} is not a positive integer")
    if not _is_int(hold) or hold < 0:
        problems.append(f"hold_frames {hold!r} is not a non-negative integer")
    if not isinstance(exits, list) or not exits:
        problems.append("exits is missing or empty: nothing was checked")
        return False, problems
    if _is_int(count) and len(exits) != count:
        problems.append(f"exits has {len(exits)} rows, exit_count declares {count}: "
                        f"a row was dropped or invented")
    seen = set()
    for i, row in enumerate(exits):
        where = f"exits[{i}]"
        if not isinstance(row, dict):
            problems.append(f"{where} is {type(row).__name__}, not an object")
            continue
        name = row.get("object")
        if isinstance(name, str) and name.strip():
            where = f"exits[{i}] {name!r}"
        for k in sorted(set(row) - ROW_REQUIRED - ROW_OPTIONAL):
            problems.append(f"{where}: unknown key {k!r} (misspelling?)")
        for k in sorted(ROW_REQUIRED - set(row)):
            problems.append(f"{where}: missing {k!r} -- exit not checked")
        if bool(ROW_OPTIONAL & set(row)) and not ROW_OPTIONAL <= set(row):
            problems.append(f"{where}: replaced_by/replacement_frame must come together")
        if not (isinstance(name, str) and name.strip()):
            problems.append(f"{where}: object {name!r} is not a non-empty string")
        words = row.get("phrase_words")
        if not (isinstance(words, str) and words.strip()):
            problems.append(f"{where}: phrase_words {words!r} is not a non-empty string")
        start, end = row.get("exit_start_frame"), row.get("phrase_end_frame")
        repl = row.get("replacement_frame")
        for label, v in (("exit_start_frame", start), ("phrase_end_frame", end),
                         ("replacement_frame", repl)):
            if label in row and (not _is_int(v) or v < 0):
                problems.append(f"{where}: {label} {v!r} is not a non-negative integer frame")
        if "replaced_by" in row and not (isinstance(row["replaced_by"], str)
                                         and row["replaced_by"].strip()):
            problems.append(f"{where}: replaced_by {row['replaced_by']!r} is not a non-empty string")
        if isinstance(name, str) and _is_int(start):
            if (name, start) in seen:
                problems.append(f"{where}: duplicate row for {name!r} exit at f{start}")
            seen.add((name, start))
        if not (_is_int(start) and _is_int(end) and _is_int(hold)):
            continue
        if start < end:
            problems.append(
                f"{where}: exit starts f{start}, before its phrase {words!r} "
                f"finishes f{end} ({end - start} frames early)")
        elif start < end + hold:
            replaced = _is_int(repl) and end <= repl <= start
            if not replaced:
                problems.append(
                    f"{where}: exit starts f{start}, only {start - end} frames after "
                    f"its phrase {words!r} finishes f{end}; hold is {hold} frames "
                    f"and no replacement subject arrives in between")
    return not problems, problems


def main(argv):
    if len(argv) != 2:
        print("usage: check_exit_phrase.py <table.json>", file=sys.stderr)
        return 2
    try:
        with open(argv[1]) as fh:
            table = json.load(fh)
    except (OSError, ValueError) as exc:
        print(f"FAIL: cannot read exit table {argv[1]!r}: {exc}")
        return 1
    ok, problems = check_exit_phrase(table)
    for p in problems:
        print(f"FAIL: {p}")
    if ok:
        print(f"PASS: {len(table['exits'])} exits wait for their naming phrase "
              f"(+{table['hold_frames']}f hold or replacement)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
