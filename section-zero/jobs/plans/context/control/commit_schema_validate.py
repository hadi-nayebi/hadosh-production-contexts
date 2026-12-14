#!/usr/bin/env python3
"""Commit-schema validator (v29 COMMIT-SCHEMA ENFORCEMENT, Hadi 2026-12-14 15:44 EST).

Single commit path: the jobcommit wrapper runs this BEFORE commit; CI/merge
re-validates as second gate. Non-conforming commits are REJECTED (exit nonzero)
with field-by-field reasons + the exact corrected template for that job type.
Direct `git commit` bypassing the wrapper is a named defect.

Usage:
  commit_schema_validate.py [MESSAGE_FILE|-] [--staged a.png,b.md] [--staged c.md]
  cat msg.txt | commit_schema_validate.py --staged still.png
  commit_schema_validate.py --selftest

Registry: job_schemas.json beside this script (override with --schema PATH).
Exit 0 = accept, 1 = rejected, 2 = usage/registry error.
"""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_registry(path):
    with open(path) as f:
        return json.load(f)


def parse_message(text):
    lines = text.strip("\n").splitlines()
    subject = lines[0].strip() if lines else ""
    trailers = {}
    for line in lines[1:]:
        m = re.match(r"^([A-Za-z][A-Za-z0-9-]*):\s*(.*?)\s*$", line)
        if m:
            trailers[m.group(1)] = m.group(2)
    return subject, trailers


def template_for(reg, job_type):
    spec = reg["types"].get(job_type, {})
    cat = spec.get("category_must_equal", "film|proof|review|hygiene")
    delta = {"claimed": "<one-sentence film-visible delta>",
             "none": "none", "any": "none|<one-sentence delta>"}.get(spec.get("film_delta", "any"), "none")
    out = ["<JOB-ID> <what>", "",
           f"Job-Type: {job_type}", f"Category: {cat}", f"Film-Delta: {delta}"]
    examples = {"Seal-Validator-Exit": "0", "Seal-Still": "plans/jobs/<JOB-ID>/still.png",
                "Seal-Player-Checked": "2026-12-14 15:44 EST", "Seal-Answered": "r-626",
                "Seal-Mailbox-File": "<drive-file-id>", "Seal-Readback-Union": "<int > 0>",
                "Seal-Legacy-Frozen": "<int >= 0>", "Seal-Verdict": "pass|fail",
                "Seal-Ok": "<int 0-5>", "Seal-Wrong": "<int 0-5>",
                "Seal-Flip-Target": "<path in staged set, or use Seal-Flip-Commit>",
                "Seal-Flip-Commit": "<7-40 hex sha, or use Seal-Flip-Target>",
                "Seal-Drive-Id": "<drive-file-id>", "Seal-Reached-Hadi": "2026-12-14 15:44 EST",
                "Seal-Cause": "<exact_cause_token>", "Seal-Retry": "<when>",
                "Seal-Owed-Age": "<e.g. 0.2h>"}
    for name, fs in spec.get("trailers", {}).items():
        req = "" if fs.get("required") else "  (one of the flip pair required)" if "Flip" in name else "  (optional)"
        out.append(f"{name}: {examples.get(name, '<value>')}{req}")
    out.append(f"Schema-Version: {reg['schema_version']}")
    return "\n".join(out)


def check_field(name, value, fs, errors):
    """Typed/enum/range/pattern check for one present trailer. Returns int value or None."""
    t = fs.get("type", "string")
    if t == "enum":
        if value not in fs["enum"]:
            errors.append(f"{name}: enum violation: {value!r} not in {fs['enum']}")
        return None
    if t == "int":
        if not re.fullmatch(r"-?[0-9]+", value):
            errors.append(f"{name}: wrong type: {value!r} is not an int")
            return None
        v = int(value)
        if "min" in fs and v < fs["min"]:
            errors.append(f"{name}: range violation: {v} < min {fs['min']}")
        if "max" in fs and v > fs["max"]:
            errors.append(f"{name}: range violation: {v} > max {fs['max']}")
        return v
    if not value:
        errors.append(f"{name}: missing value (empty)")
    elif "pattern" in fs and not re.fullmatch(fs["pattern"], value):
        errors.append(f"{name}: pattern violation: {value!r} does not match {fs['pattern']}")
    return None


def validate(reg, text, staged):
    errors = []
    subject, tr = parse_message(text)
    if not re.fullmatch(reg["commit_format"]["subject_pattern"], subject):
        errors.append(f"subject: pattern violation: {subject!r} must be '<JOB-ID> <what>' "
                      f"({reg['commit_format']['subject_description']})")
    ints = {}
    for name, fs in reg["common_trailers"].items():
        if name not in tr:
            if fs.get("required"):
                errors.append(f"{name}: missing required trailer")
        else:
            ints[name] = check_field(name, tr[name], fs, errors)
    job_type = tr.get("Job-Type")
    if job_type not in reg["types"]:
        if job_type is not None and job_type in reg["common_trailers"]["Job-Type"]["enum"]:
            errors.append(f"Job-Type: no schema entry for {job_type!r} in registry")
        return errors, job_type  # cannot check type-specific fields without a type
    spec = reg["types"][job_type]
    if "category_must_equal" in spec and tr.get("Category") not in (None, spec["category_must_equal"]):
        errors.append(f"Category: cross-check violation: Job-Type {job_type} requires "
                      f"Category: {spec['category_must_equal']}, got {tr['Category']!r}")
    delta = tr.get("Film-Delta")
    if delta is not None:
        rule = spec.get("film_delta", "any")
        if rule == "none" and delta not in ("none", "0"):
            errors.append(f"Film-Delta: cross-check violation: {job_type} cannot claim a film delta "
                          f"(v21 credit lock), got {delta!r}; must be none or 0")
        if rule == "claimed" and delta in ("none", "0", ""):
            errors.append(f"Film-Delta: cross-check violation: {job_type} must claim its film-visible "
                          f"delta in one sentence (v21 claim test), got {delta!r}")
    for name, fs in spec.get("trailers", {}).items():
        if name not in tr:
            if fs.get("required"):
                errors.append(f"{name}: missing required trailer for Job-Type {job_type}")
        else:
            ints[name] = check_field(name, tr[name], fs, errors)
    for cc in spec.get("cross_checks", []):
        kind = cc["kind"]
        if kind == "staged_contains":
            v = tr.get(cc["field"])
            if v is not None and v not in staged:
                errors.append(f"{cc['field']}: cross-check violation: {v!r} not in staged set "
                              f"{sorted(staged)} ({cc['reason']})")
        elif kind == "sum_lte":
            vals = [ints.get(f) for f in cc["fields"]]
            if all(v is not None for v in vals) and sum(vals) > cc["max"]:
                errors.append(f"{'+'.join(cc['fields'])}: cross-check violation: sum {sum(vals)} "
                              f"> {cc['max']} ({cc['reason']})")
        elif kind == "flip_target":
            tgt, sha = tr.get(cc["target_field"]), tr.get(cc["commit_field"])
            if tgt is None and sha is None:
                errors.append(f"{cc['target_field']}/{cc['commit_field']}: missing: one is required ({cc['reason']})")
            elif tgt is not None and tgt not in staged and sha is None:
                errors.append(f"{cc['target_field']}: cross-check violation: {tgt!r} not in staged set "
                              f"{sorted(staged)} and no {cc['commit_field']} given ({cc['reason']})")
    return errors, job_type


def report(reg, errors, job_type):
    if not errors:
        print("ACCEPT: commit message conforms to job_schemas.json "
              f"schema_version {reg['schema_version']}")
        return 0
    print(f"REJECTED: {len(errors)} schema violation(s), field by field:")
    for e in errors:
        print(f"  - {e}")
    jt = job_type if job_type in reg["types"] else "film"
    print(f"\nExact corrected template for Job-Type: {jt}"
          + ("" if job_type in reg["types"] else " (Job-Type missing/invalid; film shown as example)"))
    print(template_for(reg, jt))
    return 1


SELFTEST = [
    # (name, message, staged, expect_accept)
    ("valid film, still staged",
     "B099-FILM land beat with validator and still\n\nJob-Type: film\nCategory: film\n"
     "Film-Delta: B099 playable in player with checked still\nSeal-Validator-Exit: 0\n"
     "Seal-Still: plans/jobs/B099/still.png\nSeal-Player-Checked: 2026-12-14 15:44 EST\nSchema-Version: 1",
     ["plans/jobs/B099/still.png", "scenes/b099.json"], True),
    ("valid message with readback",
     "JOB-101 answer Ravi mailbox\n\nJob-Type: message\nCategory: proof\nFilm-Delta: none\n"
     "Seal-Answered: r-626\nSeal-Mailbox-File: 1AbC_dEf-123\nSeal-Readback-Union: 641\n"
     "Seal-Legacy-Frozen: 612\nSchema-Version: 1", [], True),
    ("valid review, flip target staged",
     "JOB-102 review B099 film job\n\nJob-Type: review\nCategory: review\nFilm-Delta: none\n"
     "Seal-Verdict: pass\nSeal-Ok: 5\nSeal-Wrong: 0\nSeal-Flip-Target: plans/jobs/ctx/B099.md\nSchema-Version: 1",
     ["plans/jobs/ctx/B099.md"], True),
    ("valid review via flip commit sha",
     "JOB-103 review B100 film job\n\nJob-Type: review\nCategory: review\nFilm-Delta: B100 flipped to done\n"
     "Seal-Verdict: fail\nSeal-Ok: 3\nSeal-Wrong: 2\nSeal-Flip-Commit: abc1234def\nSchema-Version: 1",
     [], True),
    ("valid blocked seal",
     "JOB-104 post mailbox reply\n\nJob-Type: blocked\nCategory: proof\nFilm-Delta: none\n"
     "Seal-Cause: connector_daily_requests_terminal\nSeal-Retry: first-Drive-available-wake\n"
     "Seal-Owed-Age: >0.2h\nSchema-Version: 1", [], True),
    ("valid pdf reached Hadi",
     "JOB-105 unit 7 pdf to Hadi\n\nJob-Type: pdf\nCategory: film\nFilm-Delta: Unit 7 PDF reached Hadi\n"
     "Seal-Drive-Id: 1XyZ_abc-9\nSeal-Reached-Hadi: 2026-12-14 16:00 EST\nSchema-Version: 1", [], True),
    ("valid hygiene, no delta claimed",
     "JOB-106 rotate lessons file\n\nJob-Type: hygiene\nCategory: hygiene\nFilm-Delta: none\nSchema-Version: 1",
     ["plans/LESSONS.md"], True),
    ("REJECT hygiene claiming film_delta",
     "JOB-107 rotate lessons file\n\nJob-Type: hygiene\nCategory: hygiene\n"
     "Film-Delta: B099 now playable\nSchema-Version: 1", ["plans/LESSONS.md"], False),
    ("REJECT film without still in staged set",
     "B099-FILM land beat\n\nJob-Type: film\nCategory: film\nFilm-Delta: B099 playable\n"
     "Seal-Validator-Exit: 0\nSeal-Still: plans/jobs/B099/still.png\n"
     "Seal-Player-Checked: 2026-12-14 15:44 EST\nSchema-Version: 1",
     ["scenes/b099.json"], False),
    ("REJECT message without readback",
     "JOB-108 answer Ravi\n\nJob-Type: message\nCategory: proof\nFilm-Delta: none\n"
     "Seal-Answered: r-626\nSeal-Mailbox-File: 1AbC_dEf-123\nSeal-Legacy-Frozen: 612\nSchema-Version: 1",
     [], False),
    ("REJECT enum violation verdict=maybe",
     "JOB-109 review B099\n\nJob-Type: review\nCategory: review\nFilm-Delta: none\n"
     "Seal-Verdict: maybe\nSeal-Ok: 5\nSeal-Wrong: 0\nSeal-Flip-Commit: abc1234\nSchema-Version: 1",
     [], False),
    ("REJECT range violation readback=0 and ok=9",
     "JOB-110 answer Ravi\n\nJob-Type: message\nCategory: proof\nFilm-Delta: none\n"
     "Seal-Answered: r-626\nSeal-Mailbox-File: 1AbC\nSeal-Readback-Union: 0\n"
     "Seal-Legacy-Frozen: 612\nSchema-Version: 1", [], False),
    ("REJECT film validator exit nonzero",
     "B099-FILM land beat\n\nJob-Type: film\nCategory: film\nFilm-Delta: B099 playable\n"
     "Seal-Validator-Exit: 1\nSeal-Still: plans/jobs/B099/still.png\n"
     "Seal-Player-Checked: 2026-12-14 15:44 EST\nSchema-Version: 1",
     ["plans/jobs/B099/still.png"], False),
    ("REJECT review with no flip target or commit",
     "JOB-111 review B099\n\nJob-Type: review\nCategory: review\nFilm-Delta: none\n"
     "Seal-Verdict: pass\nSeal-Ok: 4\nSeal-Wrong: 1\nSchema-Version: 1", [], False),
    ("REJECT bad subject and wrong type int",
     "landed the thing\n\nJob-Type: review\nCategory: review\nFilm-Delta: none\n"
     "Seal-Verdict: pass\nSeal-Ok: five\nSeal-Wrong: 0\nSeal-Flip-Commit: abc1234\nSchema-Version: 1",
     [], False),
]


def selftest(reg):
    passed = 0
    for name, msg, staged, expect in SELFTEST:
        errors, _ = validate(reg, msg, set(staged))
        ok = (not errors) == expect
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {name}: expected {'accept' if expect else 'reject'}, "
              f"got {'accept' if not errors else 'reject'}"
              + ("" if not errors else f" [{'; '.join(errors)}]"))
    print(f"selftest: {passed}/{len(SELFTEST)} cases correct")
    return 0 if passed == len(SELFTEST) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("message", nargs="?", help="commit message file, or - / omitted for stdin")
    ap.add_argument("--staged", action="append", default=[],
                    help="staged file list, comma-separated; repeatable")
    ap.add_argument("--schema", default=os.path.join(HERE, "job_schemas.json"))
    ap.add_argument("--selftest", action="store_true", help="run offline self-test and exit")
    a = ap.parse_args(argv)
    try:
        reg = load_registry(a.schema)
    except Exception as e:
        print(f"registry error: {e}", file=sys.stderr)
        return 2
    if a.selftest:
        return selftest(reg)
    text = sys.stdin.read() if a.message in (None, "-") else open(a.message).read()
    staged = {p.strip() for chunk in a.staged for p in chunk.split(",") if p.strip()}
    errors, job_type = validate(reg, text, staged)
    return report(reg, errors, job_type)


if __name__ == "__main__":
    sys.exit(main())
