"""Offline review only. Keep suggestions outside the edit and viewer package.

Prepare the acoustic model before staging private media. Use the immutable
helper revision in the production guide. No speech, text or reports are sent.
"""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import sys

from ingest09 import SR, align, decode, digest, read, require, script, split_points, write
from split_session09 import PICKUP, edit_points

BLOBS = {"sound_r3": "b620f68aca3200edca9dac8d4f97e84b7600cc57",
         "auto_marks": "a45983042ca417ed526636dbf1e3cd4a7503020f"}


def helpers(root):
    """Load just the two reviewed, read-only helper sources at their Git blob IDs."""
    for name, expected in BLOBS.items():
        src = root/(name+".py")
        require(src.is_file() and not src.is_symlink() and name not in sys.modules,
                "Use a fresh process and the two pinned helper files")
        body = src.read_bytes()
        git = hashlib.sha1(b"blob %d\0" % len(body) + body).hexdigest()
        require(git == expected, "Wrong acoustic helper "+name)
        spec = importlib.util.spec_from_file_location(name, src)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        exec(compile(body, str(src), 'exec'), module.__dict__)
    return sys.modules["auto_marks"]


def expand(lines, year):
    """Keep one source token for a multi-word spoken year, and two pickup clauses."""
    rows, groups = [], []
    for key, line in lines.items():
        parts = [line.split()]
        if key == "pickup07":
            parts = [parts[0][:8], parts[0][8:]]
        for j, part in enumerate(parts):
            spoken = []
            for printed in part:
                numeric = any(c.isdigit() for c in printed)
                if numeric:
                    require(printed.strip(".,:?!") == "2017" and year in (
                        "twenty seventeen", "two thousand seventeen",
                        "two thousand and seventeen"), "Check the actual spoken year")
                words = year.split() if numeric else [printed]
                groups.append((printed, len(words)))
                spoken.extend(words)
            rows.append(dict(id=key+"-"+str(j), line=" ".join(spoken)))
    return rows, groups


def regroup(words, groups):
    result, i = [], 0
    for printed, size in groups:
        run = words[i:i+size]
        require(len(run)==size, "Incomplete suggestion")
        flags = {f for item in run for f in item["flags"]}
        if size > 1:
            flags.add("listen_to_year")
        result.append(dict(word=printed, start=run[0]["start"], end=run[-1]["end"],
                           flags=sorted(flags), confidence=min(w["confidence"] for w in run)))
        i += size
    require(i==len(words), "Extra suggestion")
    return result


def tail_matches(greedy, expected):
    # Check the last Unit 9 words followed by the complete pickup. A matching
    # suffix still needs listening. A global similarity score can hide a lost tail.
    return greedy[-len(expected):] == expected


def review(ac, lock, master, out, cache, year):
    require(not out.exists() and out.resolve() not in (master.resolve(),lock.resolve()),
            "Use a new private report")
    source, text = digest(master), digest(lock)
    lines = script(read(lock))
    require(sum(len(v.split()) for v in lines.values())==204, "Check approved cue version")
    lines["pickup07"] = PICKUP
    rows, groups = expand(lines, year)
    require(len(groups)==225, "Check word count")
    x = decode(master, 0)
    labels, infer = ac.acoustic(cache)
    scores = infer(master)
    require(source==digest(master) and text==digest(lock), "Input changed during analysis")
    greedy = ac.decoded(scores, labels)
    expected = [ac.token(w) for w, size in groups[-24:]]
    report = dict(mode="unverified_review", master_sha256=source, lock_sha256=text,
                  model_sha256=ac.WEIGHTS, duration_seconds=len(x)/SR, greedy=greedy,
                  independent_tail_exact=tail_matches(greedy, expected),
                  listen_to_entire_recording=True, candidate_spans=[],
                  silence_check="not evaluated")
    try:
        draft = ac.suggest(rows, x.astype(float)/8388608, scores, labels, source)
        words = regroup(draft["words"], groups)
        report.update(candidate_spans=words, inspect_edges=bool(draft["inspect_edges"]),
                      inspect_positions=[i for i,w in enumerate(words,1) if w["flags"]])
        # Check only the numerical intervals. No word file, split or audio is written.
        spans = list(align(lines, {"words":[{k:w[k] for k in ("word","start","end")}
                                               for w in words]}, len(x)))
        cut, _, _, _, _ = edit_points(x, spans)
        split_points(x[:cut], spans[:-1])
        report["silence_check"] = "passed"
    except ValueError as exc:
        report["review_error"] = str(exc)
    write(out, report)
    print("Private suggestion report saved. Listen to both sections before editing.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("helpers", "lock", "master", "out", "cache"):
        p.add_argument(field, type=Path)
    p.add_argument("--year", required=True, help="Year as heard in the recording")
    args = p.parse_args()
    review(helpers(args.helpers), args.lock, args.master, args.out, args.cache, args.year)
