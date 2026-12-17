#!/usr/bin/env python3
"""OPS-LANE-RESPOND v12 lesson/exit binding (Hadi 2026-12-16 12:40, DESIGN_LOG D30; Noema n-2193;
one-sided bias Hadi 13:22, D32; r8 owner fix dev1504; r9 owner fix manifesto1600).

  lesson_exit_check.py RESP            exit 0 = the response's exit lines are well formed
  lesson_exit_check.py --selftest      planted pass/fail cases

Experience (Hadi 2026-12-17 01:33, EXPERIENCE-0140): an accept (exit pass) on a run that picked a
real job (picked: <iid> (<TYPE>@vN)) must also carry exactly one experience line classifying what
the run taught ABOUT THE TYPE (lane plumbing stays in findings, never here):
  experience: none | type: <TYPE>
  experience: upgrade | type: <TYPE> | <what changed> | commit: <JOBID or sha>     (type/skill/check change landed or queued)
  experience: minor | type: <TYPE> | <text> | L×I=<n> | parked: plans/job_types/_later/<TYPE>.md   (n < 9)
  experience: later-feature | type: <TYPE> | <text> | L×I=<n> | parked: plans/job_types/_later/<TYPE>.md
     minor/later-feature: one line of the parked file carries the text verbatim + L×I=<n>;
     later-feature that line also carries the word feature.
  type must equal the picked type; a lesson landed _later must be minor|later-feature; a lesson
  landed skill/owner-request must be upgrade. Required for responses whose re: stem is at or after
  EXPERIENCE_FROM (in-flight responses written before the cutover keep the old shape).

Rules (decision vocabulary unchanged so the three commit gates keep working):
  decision accept  <=> exit: pass  -> exactly one lesson: line
        lesson: none
        lesson: <what the run taught> | L×I=<n> | landed skill <path> | tag: floor|decision   (n >= 9, craft)
        lesson: <...> | L×I=<n> | landed owner-request <plans/job_types/_later/T.md>        (n >= 9, mechanical)
        lesson: <...> | L×I=<n> | landed _later <plans/job_types/_later/T.md>               (n <  9, parked)
        optional trailing `| repeat: <k>`; k >= 2 must be landed owner-request (escalated major).
  decision rerun   <=> exit: fail  -> exactly one diagnosis: input|type|lane — <what>, no lesson: line;
        diagnosis type refuses flow redo/reactivated (no unchanged rerun of a type fault).
  decision blocked <=> exit: none  -> no lesson:, no diagnosis: line.
  A landed path must exist in the (materialized) tree. Canonical shape is plans/job_types/... (the
  deliverable check runs from the jobs root); the plans-relative job_types/... shape the v10 type
  wrote is resolved too, from either root (r8-1: the written shape refused every scored lesson).
  A skill path must be plans/job_types/_skills/*.skill.md and must contain the appended line
  `- floor: <lesson text verbatim> | L×I=<n> | run_evidence: <instance>` (or `decision:`):
  one line starting with the tag carries the lesson text verbatim and its score (r9-1: any
  older floor:/decision: line anywhere in the file used to seal a lesson never appended).
  Skill lines may only forbid a defect or carry a sourced decision, never narrow legitimate
  variation (D32).
  A landed _later / owner-request lesson must be IN the named file, not just claimed (r8-3):
  one line of that file carries the lesson text verbatim and its L×I=<n> score (owner-request
  lines also carry OWNER-REQUEST on that same line).
"""
import os, re, sys

LESSON = re.compile(r"(?P<text>.{10,}?) \| L[x×]I=(?P<n>[0-9]{1,2}) \| landed (?P<kind>skill|owner-request|_later) "
                    r"(?P<path>\S+)(?: \| tag: (?P<tag>floor|decision))?(?: \| repeat: (?P<rep>[0-9]+))?")


EXPERIENCE_FROM = "20261217-0300"   # local re: stem; EXPERIENCE-0140 set 0200, EXP2 moved to 0300 so OPS-LANE-RESPOND carries the line before any refusal (reviewers told first). RESPOND v15 landed 20261217-0158 EST (94c54eb28), BEFORE the announced 0300 cutover: gate stays 0300, resetting to 0158 would retroactively refuse the 15 accept+real-job responses at stems 0158-0255 that carry no experience line (checked 0338; first compliant stem 0301)
EXP = re.compile(r"(?P<kind>none|upgrade|minor|later-feature) \| type: (?P<type>[A-Z0-9-]+)(?P<rest>.*)")
EXP_UP = re.compile(r" \| (?P<text>.{10,}?) \| commit: (?P<commit>\S{4,})")
EXP_PARK = re.compile(r" \| (?P<text>.{10,}?) \| L[x×]I=(?P<n>[0-9]{1,2}) \| parked: (?P<path>\S+)")


def field_lines(text):
    """Lines outside fenced blocks: a quoted example is not the contract
    (objquest137: a fully fenced resp satisfied decision/exit/lesson)."""
    out, fence = [], None
    for line in text.splitlines():
        m = re.match(r"\s*(```+|~~~+)", line)
        if m:
            fence = None if fence else m.group(1)[:3]
            continue
        if fence is None:
            out.append(line)
    return out


def get_fields(L, k):
    """Bind case/indent/bold variants of a field line (objquest137: a second
    'Lesson:', '  exit:' or '**decision:**' line was invisible, so a
    duplicate contract line passed as if absent)."""
    pat = re.compile(r"^\s*(?:\*\*|__)?\s*" + re.escape(k).replace(r"\ ", r"\s+")
                     + r"\s*(?:\*\*|__)?:\s*(?:\*\*|__)?\s?(.*)$", re.I)
    vals = []
    for x in L:
        m = pat.match(x)
        if m:
            vals.append(re.sub(r"(?:\*\*|__)\s*$", "", m.group(1)).strip())
    return vals


def check_experience(L, lesson_kind, exists, readf):
    """Experience classification for an accept on a real picked job (EXPERIENCE-0140)."""
    get = lambda k: get_fields(L, k)
    pk = get("picked")
    if len(pk) > 1 or len(get("re")) > 1:
        return [f"exactly one picked:/re: line binds the experience type, got "
                f"picked={len(pk)} re={len(get('re'))}"]
    m = re.search(r"\(([A-Z0-9-]+)@v\d+\)", pk[0]) if pk else None
    if not m:
        return []                       # no job picked: lane-level wake, nothing to classify
    stem = (get("re") or [""])[0]
    exps = get("experience")
    stem_m = re.match(r"(\d{8}-\d{4})(?![0-9])", stem)
    if stem_m and stem_m.group(1) < EXPERIENCE_FROM and not exps:
        return []   # a garbage stem (re: 0) is not a pre-cutover response
    if len(exps) != 1:
        return [f"accept on {m.group(1)} needs exactly one experience: line "
                f"(experience: none|upgrade|minor|later-feature | type: {m.group(1)} ...), got {len(exps)}"]
    e = EXP.fullmatch(exps[0])
    if not e:
        return [f"experience shape refuses: {exps[0]!r}"]
    errs, kind, rest = [], e["kind"], e["rest"]
    if e["type"] != m.group(1):
        errs.append(f"experience type {e['type']} != picked type {m.group(1)}")
    if kind == "none":
        # EXP2 (Hadi 01:33 + 01:30 critique rule): a run that raised a finding about the job type
        # itself (type layers fm/body/check, or routed to _later/<TYPE>.md) cannot report experience none.
        fr = " ".join(get("findings routed"))
        if re.search(r"\[L:(fm|body|check)\b", fr) or ("_later/" + e["type"] + ".md") in fr:
            errs.append(f"experience none but findings routed raise a finding on {e['type']} "
                        "([L:fm|body|check] or _later/<TYPE>.md): classify it upgrade|minor|later-feature")
    elif kind == "upgrade":
        if not EXP_UP.fullmatch(rest):
            errs.append("upgrade needs | <what changed> | commit: <JOBID or sha>")
    else:
        pm = EXP_PARK.fullmatch(rest)
        if not pm:
            errs.append(f"{kind} needs | <text> | L×I=<n> | parked: plans/job_types/_later/<TYPE>.md")
        else:
            n, path = int(pm["n"]), pm["path"]
            if not 1 <= n <= 25: errs.append(f"L×I={n} outside 1..25")
            if kind == "minor" and n >= 9: errs.append(f"minor with L×I={n} >= 9 must be fixed (upgrade), not parked")
            if not re.fullmatch(r"(plans/)?job_types/_later/" + re.escape(e["type"]) + r"\.md", path):
                errs.append(f"parked path {path} is not job_types/_later/{e['type']}.md")
            real = resolve(path, exists)
            if real is None:
                errs.append(f"parked path {path} not in tree")
            else:
                nm = lambda s: " ".join(s.split())
                hit = any(nm(pm["text"]) in nm(line) and (f"L×I={n}" in line or f"LxI={n}" in line)
                          and (kind != "later-feature" or "feature" in line.lower())
                          for line in readf(real).splitlines())
                if not hit:
                    errs.append(f"{kind} not in {path}: append one line with the text verbatim and L×I={n}"
                                + (" and the word feature" if kind == "later-feature" else ""))
    if lesson_kind == "_later" and kind not in ("minor", "later-feature"):
        errs.append(f"lesson landed _later but experience is {kind} (must be minor|later-feature)")
    if lesson_kind in ("skill", "owner-request") and kind != "upgrade":
        errs.append(f"lesson landed {lesson_kind} but experience is {kind} (must be upgrade)")
    return errs


def resolve(path, exists):
    """r8-1: accept plans/job_types/... and job_types/... from either root."""
    cands = [path]
    if path.startswith("plans/"):
        cands.append(path[len("plans/"):])
    else:
        cands.append("plans/" + path)
    for c in cands:
        if exists(c):
            return c
    return None


def check(text, exists=os.path.isfile, readf=lambda p: open(p).read()):
    L = field_lines(text)
    get = lambda k: get_fields(L, k)
    errs = []
    dec, ex, les, dia, flow = get("decision"), get("exit"), get("lesson"), get("diagnosis"), get("flow")
    if len(ex) != 1:
        return [f"need exactly one exit: line, got {len(ex)}"]
    if len(dec) != 1:
        errs.append(f"need exactly one decision: line, got {len(dec)}")
    if len(flow) > 1:
        errs.append(f"need at most one flow: line, got {len(flow)}")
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
                real = resolve(path, exists)
                if real is None:
                    errs.append(f"landed path {path} not in tree")
                elif kind == "skill" and m["tag"]:
                    # r9-1: the skill lesson must be appended, not self-reported:
                    # one line starting with the tag carries the lesson text
                    # verbatim + its L×I score (same binding as _later, r8-3).
                    norm = lambda s: " ".join(s.split())
                    want_text, want_score = norm(m["text"]), f"L×I={n}"
                    hit = any(re.match(r"\s*[-*]?\s*" + m["tag"] + r":", line)
                              and want_text in norm(line)
                              and (want_score in line or f"LxI={n}" in line)
                              for line in readf(real).splitlines())
                    if not hit:
                        errs.append(f"landed skill {path} has no {m['tag']}: line with the lesson text "
                                    f"verbatim and {want_score} (append '- {m['tag']}: <lesson> | "
                                    f"{want_score} | run_evidence: <instance>'; an older {m['tag']}: "
                                    "line is not this lesson)")
                elif kind in ("_later", "owner-request"):
                    # r8-3: the lesson must be appended, not self-reported: one
                    # line carries the lesson text verbatim + its score
                    # (+ OWNER-REQUEST for an owner request).
                    norm = lambda s: " ".join(s.split())
                    want_text, want_score = norm(m["text"]), f"L×I={n}"
                    hit = any(want_text in norm(line) and (want_score in line or f"LxI={n}" in line)
                              and (kind != "owner-request" or "OWNER-REQUEST" in line)
                              for line in readf(real).splitlines())
                    if not hit:
                        errs.append(f"landed {kind} {path} has no line with the lesson text verbatim "
                                    f"and {want_score}" + (" and OWNER-REQUEST" if kind == "owner-request" else "")
                                    + " (append it; a claimed lesson is not a captured lesson)")
        lk = ""
        if len(les) == 1 and les[0] != "none":
            mm = LESSON.fullmatch(les[0]); lk = mm["kind"] if mm else ""
        errs += check_experience(L, lk, exists, readf)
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
    # r8-1: the materialized tree is keyed from the jobs root (plans/...);
    # both written shapes must resolve against it.
    files = {"plans/job_types/_skills/PDF-SEG-DRAFT.skill.md":
                 "- floor: an unrelated older floor line\n"
                 "- floor: worker re-read the whole PDF twice | L×I=12 | run_evidence: X\n",
             "plans/job_types/_later/PDF-SEG-DRAFT.md":
                 "- OWNER-REQUEST check slow on big pdfs | L×I=9 | run_evidence: X\n"
                 "- minor wording drift | L×I=4 | run_evidence: X\n",
             "plans/job_types/_later/PDF-SEGMENT.md": "# parked\n- unrelated older line | L×I=6\n"
                 "- hinge boundary wording could name the steering beat | L×I=4 | run_evidence: X\n"
                 "- feature: per-unit hinge preview strip for reviewers | L×I=6 | run_evidence: X\n"}
    ex, rd = (lambda p: p in files), (lambda p: files[p])
    base = "decision: accept\nflow: none\nexit: pass\n"
    PK = "re: 20261217-0300\npicked: PDF-SEGMENT-U6-ravi-REG2 (PDF-SEGMENT@v16)\n"
    sk = "lesson: worker re-read the whole PDF twice | L×I=12 | landed skill plans/job_types/_skills/PDF-SEG-DRAFT.skill.md | tag: floor\n"
    cases = [
        ("pass + lesson none", base + "lesson: none\n", 0),
        ("pass + skill floor lesson (canonical plans/ shape)", base + sk, 0),
        ("pass + skill floor lesson (v10 written job_types/ shape resolves, r8-1)",
         base + sk.replace("plans/job_types/", "job_types/"), 0),
        ("pass + owner request", base + "lesson: check slow on big pdfs | L×I=9 | landed owner-request plans/job_types/_later/PDF-SEG-DRAFT.md\n", 0),
        ("pass + parked", base + "lesson: minor wording drift | L×I=4 | landed _later plans/job_types/_later/PDF-SEG-DRAFT.md\n", 0),
        ("PLANT landed _later, lesson line absent from file (r8-3)",
         base + "lesson: segment captions drift sideways | L×I=6 | landed _later plans/job_types/_later/PDF-SEGMENT.md\n", 1),
        ("PLANT landed owner-request, no OWNER-REQUEST line with the text (r8-3)",
         base + "lesson: minor wording drift | L×I=9 | landed owner-request plans/job_types/_later/PDF-SEG-DRAFT.md\n", 1),
        ("PLANT landed skill, lesson text absent, only older floor line (r9-1)",
         base + "lesson: worker must re-read brief before generating | L×I=12 | landed skill plans/job_types/_skills/PDF-SEG-DRAFT.skill.md | tag: floor\n", 1),
        ("PLANT landed skill, floor line carries text but wrong score (r9-1)",
         base + sk.replace("L×I=12", "L×I=16"), 1),
        ("fail + input diagnosis + redo", "decision: rerun — source sha moved\nflow: redo X-R\nexit: fail\ndiagnosis: input — pinned sha stale\n", 0),
        ("blocked", "decision: blocked — git unreachable now\nflow: escalated lead\nexit: none\n", 0),
        # EXPERIENCE-0140 (Hadi 01:33): accept on a picked job classifies what the run taught the type
        ("exp none on picked job", PK + base + "lesson: none\nexperience: none | type: PDF-SEGMENT\n", 0),
        ("exp upgrade with commit", PK + base + "lesson: none\nexperience: upgrade | type: PDF-SEGMENT | step 3 pins hinge rule | commit: SEGFIX-0140\n", 0),
        ("exp minor parked verbatim", PK + base + "lesson: none\nexperience: minor | type: PDF-SEGMENT | hinge boundary wording could name the steering beat | L×I=4 | parked: plans/job_types/_later/PDF-SEGMENT.md\n", 0),
        ("exp later-feature parked with feature tag", PK + base + "lesson: none\nexperience: later-feature | type: PDF-SEGMENT | per-unit hinge preview strip for reviewers | L×I=6 | parked: plans/job_types/_later/PDF-SEGMENT.md\n", 0),
        ("no picked job: experience not required", "picked: none — NONE claimable\nre: 20261217-0300\n" + base + "lesson: none\n", 0),
        ("pre-cutover response keeps old shape", PK.replace("20261217-0300", "20261217-0130") + base + "lesson: none\n", 0),
        ("PLANT exp missing on picked job after cutover", PK + base + "lesson: none\n", 1),
        ("PLANT exp type != picked type", PK + base + "lesson: none\nexperience: none | type: PDF-SEG-DRAFT\n", 1),
        ("PLANT exp upgrade without commit", PK + base + "lesson: none\nexperience: upgrade | type: PDF-SEGMENT | step 3 pins hinge rule\n", 1),
        ("PLANT exp minor not in parked file", PK + base + "lesson: none\nexperience: minor | type: PDF-SEGMENT | captions drift sideways on page two | L×I=4 | parked: plans/job_types/_later/PDF-SEGMENT.md\n", 1),
        ("PLANT exp minor scored >=9", PK + base + "lesson: none\nexperience: minor | type: PDF-SEGMENT | hinge boundary wording could name the steering beat | L×I=12 | parked: plans/job_types/_later/PDF-SEGMENT.md\n", 1),
        ("PLANT exp later-feature line lacks feature tag", PK + base + "lesson: none\nexperience: later-feature | type: PDF-SEGMENT | hinge boundary wording could name the steering beat | L×I=4 | parked: plans/job_types/_later/PDF-SEGMENT.md\n", 1),
        ("PLANT exp parked in another type's file", PK + base + "lesson: none\nexperience: minor | type: PDF-SEGMENT | minor wording drift | L×I=4 | parked: plans/job_types/_later/PDF-SEG-DRAFT.md\n", 1),
        ("PLANT lesson skill but experience none", PK.replace("PDF-SEGMENT", "PDF-SEG-DRAFT") + base + sk + "experience: none | type: PDF-SEG-DRAFT\n", 1),
        ("exp none with only lane findings routed", PK + base + "findings routed: F1 [L:picker] NONE claimable -> lane_wake owner\nlesson: none\nexperience: none | type: PDF-SEGMENT\n", 0),
        ("PLANT exp none while a type-layer finding was routed", PK + base + "findings routed: F1 [L:check] check2 quotes wrong field -> owner\nlesson: none\nexperience: none | type: PDF-SEGMENT\n", 1),
        ("PLANT exp none while finding routed to the type's _later file", PK + base + "findings routed: F2 wording -> plans/job_types/_later/PDF-SEGMENT.md\nlesson: none\nexperience: none | type: PDF-SEGMENT\n", 1),
        ("lesson skill + experience upgrade", PK.replace("PDF-SEGMENT", "PDF-SEG-DRAFT") + base + sk + "experience: upgrade | type: PDF-SEG-DRAFT | skill floor line appended | commit: SKILL-0140\n", 0),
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
        # objquest137 field-shape: duplicate contract lines hid behind case/indent/bold/fence
        ("PLANT capital duplicate lesson", base + "lesson: none\nLesson: a second hidden lesson line here\n", 1),
        ("PLANT indented duplicate exit", base + "lesson: none\n  exit: fail\n", 1),
        ("PLANT bold duplicate decision", base + "lesson: none\n**decision:** rerun\n", 1),
        ("PLANT fenced example is not the contract", "```\n" + base + "lesson: none\n```\n", 1),
        ("PLANT garbage re stem does not exempt experience", "re: 0\npicked: PDF-SEGMENT-U6-ravi-REG2 (PDF-SEGMENT@v16)\n" + base + "lesson: none\n", 1),
        ("PLANT duplicate re old-first does not exempt experience", "re: 20261217-0130\nre: 20261217-0300\npicked: PDF-SEGMENT-U6-ravi-REG2 (PDF-SEGMENT@v16)\n" + base + "lesson: none\n", 1),
        ("PLANT duplicate picked binds two types", PK + "picked: PDF-SEG-DRAFT-U6-ravi-REG2 (PDF-SEG-DRAFT@v18)\n" + base + "lesson: none\nexperience: none | type: PDF-SEGMENT\n", 1),
        ("PLANT duplicate flow hides redo", "decision: rerun — x\nflow: escalated lead\nflow: redo X-R\nexit: fail\ndiagnosis: type — step 3 leaves font open\n", 1),
    ]
    bad = 0
    for name, text, want in cases:
        got = 1 if check(text, ex, rd) else 0
        if got != want:
            bad += 1; print(f"FAIL {name}: {check(text, ex, rd)}")
    cli = [("--selftest extra is usage", ["--selftest", "extra"], 2),
           ("unknown flag is usage", ["--bogus"], 2),
           ("missing resp refuses named", ["/nonexistent/resp.md"], 1)]
    for name, argv, want in cli:
        if main(argv) != want:
            bad += 1; print(f"FAIL {name}")
    total = len(cases) + len(cli)
    print(f"lesson_exit_check selftest {total - bad}/{total}")
    return 1 if bad else 0


def main(argv):
    """CLI is exact (objquest137): RESP | --selftest; --selftest extra used
    to print PASS, and a missing resp crashed with a traceback."""
    if argv == ["--selftest"]:
        return selftest()
    if len(argv) != 1 or argv[0].startswith("-"):
        print("usage: lesson_exit_check.py RESP | --selftest", file=sys.stderr)
        return 2
    try:
        with open(argv[0]) as f:
            text = f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"REFUSE unreadable resp {argv[0]}: {e}")
        return 1
    e = check(text)
    for x in e: print("REFUSE", x)
    if not e: print("lesson-exit OK")
    return 1 if e else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
