#!/usr/bin/env python3
"""OPS-LANE-RESPOND v10 lesson/exit binding (Hadi 2026-12-16 12:40, DESIGN_LOG D30; Noema n-2193;
one-sided bias Hadi 13:22, D32).

  lesson_exit_check.py RESP            exit 0 = the response's exit lines are well formed
  lesson_exit_check.py --selftest      planted pass/fail cases

Rules (decision vocabulary unchanged so the three commit gates keep working):
  decision accept  <=> exit: pass  -> exactly one lesson: line
        lesson: none
        lesson: <what the run taught> | L×I=<n> | landed skill <path> | tag: floor|decision   (n >= 9, craft)
        lesson: <...> | L×I=<n> | landed owner-request <job_types/_later/T.md>              (n >= 9, mechanical)
        lesson: <...> | L×I=<n> | landed _later <job_types/_later/T.md>                     (n <  9, parked)
        optional trailing `| repeat: <k>`; k >= 2 must be landed owner-request (escalated major).
  decision rerun   <=> exit: fail  -> exactly one diagnosis: input|type|lane — <what>, no lesson: line;
        diagnosis type refuses flow redo/reactivated (no unchanged rerun of a type fault).
  decision blocked <=> exit: none  -> no lesson:, no diagnosis: line.
  A landed path must exist in the (materialized) tree; a skill path must be job_types/_skills/*.skill.md
  and must contain a line starting with the tag (`floor:` / `decision:`): skill lines may only forbid a
  defect or carry a sourced decision, never narrow legitimate variation (D32).
"""
import os, re, sys

LESSON = re.compile(r"(?P<text>.{10,}?) \| L[x×]I=(?P<n>[0-9]{1,2}) \| landed (?P<kind>skill|owner-request|_later) "
                    r"(?P<path>\S+)(?: \| tag: (?P<tag>floor|decision))?(?: \| repeat: (?P<rep>[0-9]+))?")


def check(text, exists=os.path.isfile, readf=lambda p: open(p).read()):
    L = text.splitlines()
    get = lambda k: [x[len(k) + 2:] for x in L if x.startswith(k + ": ")]
    errs = []
    dec, ex, les, dia, flow = get("decision"), get("exit"), get("lesson"), get("diagnosis"), get("flow")
    if len(ex) != 1:
        return [f"need exactly one exit: line, got {len(ex)}"]
    d = dec[0] if len(dec) == 1 else ""
    want = "pass" if d == "accept" else "fail" if d.startswith("rerun") else "none" if d.startswith("blocked") else "?"
    if ex[0] != want:
        errs.append(f"exit: {ex[0]} does not match decision {d!r} (accept=pass, rerun=fail, blocked=none)")
    if want == "pass":
        if dia: errs.append("pass exit carries a diagnosis: line")
        if len(les) != 1:
            errs.append(f"pass exit needs exactly one lesson: line (lesson: none is valid), got {len(les)}")
        elif les[0] != "none":
            m = LESSON.fullmatch(les[0])
            if not m:
                errs.append(f"lesson shape refuses: {les[0]!r}")
            else:
                n, kind, path = int(m["n"]), m["kind"], m["path"]
                rep = int(m["rep"] or 0)
                if not 1 <= n <= 25: errs.append(f"L×I={n} outside 1..25")
                if kind in ("skill", "owner-request") and n < 9: errs.append(f"landed {kind} needs L×I>=9, got {n}")
                if kind == "_later" and n >= 9: errs.append(f"L×I={n} >= 9 must land (skill or owner-request), not _later")
                if rep >= 2 and kind != "owner-request":
                    errs.append(f"repeat {rep} with no landed change must escalate as owner-request (major)")
                if kind == "skill":
                    if not re.fullmatch(r"(plans/)?job_types/_skills/[A-Z0-9-]+\.skill\.md", path):
                        errs.append(f"skill path {path} is not job_types/_skills/<TYPE>.skill.md")
                    if not m["tag"]:
                        errs.append("skill lesson needs | tag: floor|decision (D32 one-sided bias)")
                elif not re.fullmatch(r"(plans/)?job_types/_later/[A-Z0-9-]+\.md", path):
                    errs.append(f"{kind} path {path} is not job_types/_later/<TYPE>.md")
                if not exists(path):
                    errs.append(f"landed path {path} not in tree")
                elif kind == "skill" and m["tag"] and not re.search(r"^\s*[-*]?\s*" + m["tag"] + r":", readf(path), re.M):
                    errs.append(f"skill file {path} has no {m['tag']}: line")
    elif want == "fail":
        if les: errs.append("fail exit carries a lesson: line")
        if len(dia) != 1 or not re.fullmatch(r"(input|type|lane) — .{5,}", dia[0]):
            errs.append(f"fail exit needs exactly one diagnosis: input|type|lane — <what>, got {dia}")
        elif dia[0].startswith("type") and flow and re.match(r"(redo|reactivated) ", flow[0]):
            errs.append("diagnosis type with flow redo/reactivated = unchanged rerun of a type fault")
    elif want == "none":
        if les or dia: errs.append("blocked (exit none) carries lesson:/diagnosis:")
    return errs


def selftest():
    files = {"job_types/_skills/PDF-SEG-DRAFT.skill.md": "- floor: no typed captions under panels (U12 R1)\n",
             "job_types/_later/PDF-SEG-DRAFT.md": "x\n"}
    ex, rd = (lambda p: p in files), (lambda p: files[p])
    base = "decision: accept\nflow: none\nexit: pass\n"
    sk = "lesson: worker re-read the whole PDF twice | L×I=12 | landed skill job_types/_skills/PDF-SEG-DRAFT.skill.md | tag: floor\n"
    cases = [
        ("pass + lesson none", base + "lesson: none\n", 0),
        ("pass + skill floor lesson", base + sk, 0),
        ("pass + owner request", base + "lesson: check slow on big pdfs | L×I=9 | landed owner-request job_types/_later/PDF-SEG-DRAFT.md\n", 0),
        ("pass + parked", base + "lesson: minor wording drift | L×I=4 | landed _later job_types/_later/PDF-SEG-DRAFT.md\n", 0),
        ("fail + input diagnosis + redo", "decision: rerun — source sha moved\nflow: redo X-R\nexit: fail\ndiagnosis: input — pinned sha stale\n", 0),
        ("blocked", "decision: blocked — git unreachable now\nflow: escalated lead\nexit: none\n", 0),
        # planted fails
        ("PLANT pass without lesson", base, 1),
        ("PLANT missing exit", "decision: accept\nflow: none\nlesson: none\n", 1),
        ("PLANT exit mismatch", "decision: accept\nflow: none\nexit: fail\nlesson: none\n", 1),
        ("PLANT skill lesson without tag", base + sk.replace(" | tag: floor", ""), 1),
        ("PLANT skill tag not in file", base + sk.replace("tag: floor", "tag: decision"), 1),
        ("PLANT skill lesson below 9", base + sk.replace("L×I=12", "L×I=6"), 1),
        ("PLANT high lesson parked", base + "lesson: big gap in check | L×I=16 | landed _later job_types/_later/PDF-SEG-DRAFT.md\n", 1),
        ("PLANT landed path missing", base + "lesson: big gap in check | L×I=16 | landed owner-request job_types/_later/NOPE.md\n", 1),
        ("PLANT repeat not escalated", base + sk.rstrip("\n") + " | repeat: 2\n", 1),
        ("PLANT fail without diagnosis", "decision: rerun — output wrong shape\nflow: redo X-R\nexit: fail\n", 1),
        ("PLANT type fault unchanged rerun", "decision: rerun — step 3 ambiguous\nflow: redo X-R\nexit: fail\ndiagnosis: type — step 3 leaves font open\n", 1),
        ("PLANT fail with lesson", "decision: rerun — output wrong shape\nflow: redo X-R\nexit: fail\ndiagnosis: input — bad pdf\nlesson: none\n", 1),
    ]
    bad = 0
    for name, text, want in cases:
        got = 1 if check(text, ex, rd) else 0
        if got != want:
            bad += 1; print(f"FAIL {name}: {check(text, ex, rd)}")
    print(f"lesson_exit_check selftest {len(cases) - bad}/{len(cases)}")
    return 1 if bad else 0


if __name__ == "__main__":
    if "--selftest" in sys.argv: sys.exit(selftest())
    if len(sys.argv) != 2: sys.exit(__doc__)
    e = check(open(sys.argv[1]).read())
    for x in e: print("REFUSE", x)
    if not e: print("lesson-exit OK")
    sys.exit(1 if e else 0)
