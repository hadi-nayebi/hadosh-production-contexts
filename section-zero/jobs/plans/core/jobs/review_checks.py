#!/usr/bin/env python3
"""Deterministic verdict checks for the REV-* review types (video-agnostic).

Exit 0 = proven, 3 = refused, 2 = usage. Every value that decides the
verdict is pinned at mint and passed as an argument; the verdict file must
match those pins exactly, so a reviewer cannot shrink the span, the check
count, the threshold or the maker list after the fact.

  review_checks.py cut-check <file> --sha S --reference-sha S --beats b1,b2
      --catalog plans/job_types --score-cap N --reviewer-run R --maker-runs r1,r2
  review_checks.py gate-build --tool F --gate-name NAME --bad-case LABEL
      --good-case LABEL --bad-cmd CMD --good-cmd CMD --gate-message TEXT
      --before-input F --lesson-file F --lesson-ids L-1,L-2 --min-selftest-count N
  review_checks.py frame-proof <file> --asset-id A --panel-cite C --frame-at-s S
      --threshold V --panel-min N --reviewer-run R --maker-run R --catalog DIR
  review_checks.py row-verdict <file> --reviewed-instance ID --submitted-sha S
      --deliverable-count N --reviewer-run R --maker-run R --catalog DIR
  review_checks.py --selftest   planted good/bad cases (Noema REV-* r1 fakes)
"""
import os, re, subprocess, sys, tempfile

def catalog_ids(root):
    ids = set()
    for group in os.listdir(root):
        d = os.path.join(root, group)
        if not os.path.isdir(d) or group.startswith("_"):
            continue
        for f in os.listdir(d):
            stem = f[:-3] if f.endswith(".md") else ""
            if re.fullmatch(r"[A-Z][A-Z0-9-]+", stem):
                ids.add(stem)
    return ids

def lines(path):
    if not os.path.isfile(path):
        return None
    return [l.rstrip("\n") for l in open(path, encoding="utf-8")]

def fields(ls, key):
    return [m.group(1).strip() for l in ls
            if (m := re.match(rf"^{re.escape(key)}:\s*(.*?)\s*$", l))]

def one(ls, key, want=None):
    v = fields(ls, key)
    if len(v) != 1 or not v[0]:
        return f"exactly one non-empty '{key}:' line required, found {len(v)}"
    if want is not None and v[0] != want:
        return f"{key} {v[0]!r} != pinned {want!r}"
    return None

def words(s):
    return len(set(re.findall(r"[A-Za-z0-9]+", s.lower())))

def fix_ok(t, catalog, forbid):
    if t == forbid:
        return f"fix type {t} is this review type itself"
    if t not in catalog:
        return f"fix type {t} not in catalog"
    return None

def cut_check(path, sha, ref_sha, beats, catalog, score_cap, reviewer, makers):
    ls = lines(path)
    if ls is None:
        return False, f"missing {path}"
    for key, want in (("sha", sha), ("reference_sha", ref_sha), ("reviewer_run", reviewer)):
        if e := one(ls, key, want):
            return False, e
    if reviewer in makers:
        return False, f"reviewer_run {reviewer} is a maker on this stretch"
    if e := one(ls, "verdict"):
        return False, e
    verdict = fields(ls, "verdict")[0]
    if verdict not in ("at-parity", "below-cut"):
        return False, f"verdict {verdict!r} not at-parity|below-cut"
    seen = {}
    for l in ls:
        if l.startswith("beat "):
            m = re.fullmatch(r"beat ([A-Za-z0-9.]+): (at-parity|below-cut) "
                             r"live_at_s: (\d+(?:\.\d+)?) ref_at_s: (\d+(?:\.\d+)?)", l)
            if not m:
                return False, f"unparseable beat line: {l!r}"
            if m.group(1) in seen:
                return False, f"duplicate beat line {m.group(1)}"
            seen[m.group(1)] = m.group(2)
    if set(seen) != set(beats):
        return False, (f"beat coverage {sorted(seen)} != pinned span {sorted(beats)}")
    below = {b for b, v in seen.items() if v == "below-cut"}
    gaps = {}
    for l in ls:
        if l.startswith("gap:"):
            m = re.fullmatch(r"gap: beat ([A-Za-z0-9.]+) (.+) fix: ([A-Z][A-Z0-9-]+)", l)
            if not m or words(m.group(2)) < 3:
                return False, f"unparseable gap line (needs beat, 3+ word gap, fix type): {l!r}"
            if m.group(1) in gaps:
                return False, f"duplicate gap for beat {m.group(1)}"
            if e := fix_ok(m.group(3), catalog, "REV-CUT-CHECK"):
                return False, e
            gaps[m.group(1)] = m.group(3)
    if set(gaps) != below:
        return False, f"gap beats {sorted(gaps)} != below-cut beats {sorted(below)}"
    for l in ls:
        if l.startswith("wrong_cut:"):
            m = re.fullmatch(r"wrong_cut: beat ([A-Za-z0-9.]+) cite: (.+)", l)
            if not m or words(m.group(2)) < 3 or m.group(1) not in seen:
                return False, f"unparseable wrong_cut line: {l!r}"
            if seen[m.group(1)] == "below-cut":
                return False, f"beat {m.group(1)} both wrong_cut exception and below-cut"
    if below and verdict != "below-cut":
        return False, "verdict at-parity with below-cut beats"
    if not below and verdict != "at-parity":
        return False, "verdict below-cut with no below-cut beat"
    caps = fields(ls, "score_cap")
    if below:
        if caps != [str(score_cap)]:
            return False, f"below-cut requires exactly 'score_cap: {score_cap}'"
    elif caps:
        return False, "score_cap present on an at-parity verdict"
    return True, f"{verdict}: {len(seen)} beats covered, {len(below)} below-cut, gaps catalog-checked"

def gate_build(tool, gate, bad_case, good_case, bad_cmd, good_cmd, gate_msg,
               before_input, lesson_file, lesson_ids, min_count):
    if len(set(lesson_ids)) < 2:
        return False, "gate needs at least two distinct lesson ids (seen twice)"
    if not os.path.isfile(tool):
        return False, f"missing tool {tool}"
    src = open(tool, encoding="utf-8", errors="replace").read()
    for label in (bad_case, good_case):
        if label not in src:
            return False, f"planted case {label!r} not in tool source"
    if not os.path.isfile(before_input) or os.path.getsize(before_input) == 0:
        return False, f"captured before-input {before_input} missing or empty"
    if before_input not in bad_cmd:
        return False, "bad-cmd does not run on the captured before-input"
    r = subprocess.run([sys.executable, tool, "--selftest"],
                       capture_output=True, text=True, timeout=180)
    out = r.stdout + r.stderr
    if r.returncode != 0:
        return False, f"tool selftest exit {r.returncode}"
    if re.search(r"^FAIL ", out, re.M):
        return False, "tool selftest has FAIL lines"
    for label in (bad_case, good_case):
        if not re.search(rf"^PASS .*{re.escape(label)}", out, re.M):
            return False, f"selftest output has no PASS line for planted case {label!r}"
    counts = re.findall(r"(\d+)/(\d+)", out)
    if not counts:
        return False, "selftest output has no ok/total count"
    ok, total = (int(x) for x in counts[-1])
    if ok != total:
        return False, f"selftest {ok}/{total} not all passing"
    if total < min_count:
        return False, f"selftest count {total} < pinned minimum {min_count} (cases deleted?)"
    r = subprocess.run(bad_cmd, shell=True, capture_output=True, text=True, timeout=120)
    if r.returncode == 0:
        return False, "fresh bad input (captured before-input) still passes: no gate"
    if gate_msg not in (r.stdout + r.stderr):
        return False, f"bad input refused without the gate message {gate_msg!r}"
    r = subprocess.run(good_cmd, shell=True, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return False, f"good input refused (exit {r.returncode}): gate over-refuses"
    ls = lines(lesson_file)
    if ls is None:
        return False, f"missing lesson file {lesson_file}"
    text = "\n".join(ls)
    for lid in lesson_ids:
        if not re.search(rf"\b{re.escape(lid)}\b", text):
            return False, f"lesson {lid} not in {lesson_file}"
    if not any(gate in l and any(re.search(rf"\b{re.escape(i)}\b", l) for i in lesson_ids)
               for l in ls):
        return False, f"no lesson line names gate {gate!r} beside a lesson id"
    return True, f"gate {gate}: selftest {ok}/{total}, bad refused with gate message, good passes"

def frame_proof(path, asset_id, panel_cite, frame_at_s, threshold, panel_min,
                reviewer, maker, catalog):
    ls = lines(path)
    if ls is None:
        return False, f"missing {path}"
    for key, want in (("asset_id", asset_id), ("panel_cite", panel_cite),
                      ("reviewer_run", reviewer), ("maker_run", maker)):
        if e := one(ls, key, want):
            return False, e
    if reviewer == maker:
        return False, "reviewer_run equals maker_run"
    for key in ("frame_at_s", "clip_sha", "ref_sha", "threshold", "ssim",
                "panel_score", "extract_cmd", "verdict"):
        if e := one(ls, key):
            return False, e
    try:
        at = float(fields(ls, "frame_at_s")[0])
        thr = float(fields(ls, "threshold")[0])
        ssim = float(fields(ls, "ssim")[0])
        score = float(fields(ls, "panel_score")[0])
    except ValueError:
        return False, "frame_at_s/threshold/ssim/panel_score not numeric"
    if abs(at - float(frame_at_s)) > 1e-9:
        return False, f"frame_at_s {at} != pinned {frame_at_s}"
    if abs(thr - float(threshold)) > 1e-9:
        return False, f"threshold {thr} != pinned {threshold}"
    for key in ("clip_sha", "ref_sha"):
        if not re.fullmatch(r"[0-9a-f]{64}", fields(ls, key)[0]):
            return False, f"{key} is not a full 64-hex sha256"
    if words(fields(ls, "extract_cmd")[0]) < 3:
        return False, "extract_cmd does not record the extraction command"
    if not 0 <= ssim <= 1:
        return False, f"ssim {ssim} outside 0..1"
    if not 0 <= score <= 10:
        return False, f"panel_score {score} outside 0..10"
    verdict = fields(ls, "verdict")[0]
    if verdict not in ("pass", "change"):
        return False, f"verdict {verdict!r} not pass|change"
    defects = []
    for l in ls:
        if l.startswith("defect:"):
            m = re.fullmatch(r"defect: (.+) fix: ([A-Z][A-Z0-9-]+)", l)
            if not m or words(m.group(1)) < 3:
                return False, f"unparseable defect line: {l!r}"
            if e := fix_ok(m.group(2), catalog, "REV-FRAME-PROOF"):
                return False, e
            defects.append(m.group(2))
    if verdict == "pass":
        if ssim < thr:
            return False, f"verdict pass with ssim {ssim} < threshold {thr}"
        if score < float(panel_min):
            return False, f"verdict pass with panel_score {score} < {panel_min}"
        if defects:
            return False, "verdict pass with defect lines"
    elif not defects:
        return False, "verdict change without a defect line"
    return True, f"{verdict}: ssim {ssim} vs threshold {thr}, panel {score}/10, {len(defects)} defects"

def row_verdict(path, reviewed, submitted_sha, count, reviewer, maker, catalog):
    ls = lines(path)
    if ls is None:
        return False, f"missing {path}"
    for key, want in (("reviewed_instance", reviewed), ("submitted_sha", submitted_sha),
                      ("reviewer_run", reviewer), ("maker_run", maker)):
        if e := one(ls, key, want):
            return False, e
    if reviewer == maker:
        return False, "reviewer_run equals reviewed maker_run (non-maker violated)"
    if e := one(ls, "verdict"):
        return False, e
    verdict = fields(ls, "verdict")[0]
    if verdict not in ("effective", "not-effective"):
        return False, f"verdict {verdict!r} not effective|not-effective"
    exits = {}
    for l in ls:
        if l.startswith("check "):
            m = re.fullmatch(r"check (\d+): exit (\d+) cmd: (.+)", l)
            if not m or words(m.group(3)) < 2:
                return False, f"unparseable check line (needs index, exit, command): {l!r}"
            i = int(m.group(1))
            if i in exits:
                return False, f"duplicate check line {i}"
            exits[i] = int(m.group(2))
    if sorted(exits) != list(range(1, int(count) + 1)):
        return False, (f"check lines {sorted(exits)} != reviewed deliverable "
                       f"count {count} (1..{count})")
    defects = []
    for l in ls:
        if l.startswith("defect:"):
            m = re.fullmatch(r"defect: (.+) fix: ([A-Z][A-Z0-9-]+)", l)
            if not m or words(m.group(1)) < 3:
                return False, f"unparseable defect line: {l!r}"
            if e := fix_ok(m.group(2), catalog, "REV-ROW"):
                return False, e
            defects.append(m.group(2))
    failing = [i for i, x in exits.items() if x != 0]
    if verdict == "effective":
        if failing:
            return False, f"verdict effective with failing checks {failing}"
        if defects:
            return False, "verdict effective with defect lines"
    else:
        if not failing:
            return False, "verdict not-effective with every check exit 0"
        if not defects:
            return False, "verdict not-effective without a defect line"
    return True, f"{verdict}: {count} checks re-run, failing {failing}, {len(defects)} defects"

def selftest():
    ok = n = 0
    def t(cond, label):
        nonlocal ok, n
        n += 1; ok += bool(cond)
        print(("PASS " if cond else "FAIL ") + label)
    with tempfile.TemporaryDirectory() as d:
        cat = os.path.join(d, "catalog"); os.makedirs(os.path.join(cat, "asset"))
        for tid in ("VID-BLENDER-RENDER", "BL-LIGHT-CAMERA", "UNIT-JSON"):
            open(os.path.join(cat, "asset", tid + ".md"), "w").write("x")
        catalog = catalog_ids(cat)
        def w(name, text):
            p = os.path.join(d, name); open(p, "w").write(text); return p
        # --- cut-check: Noema r1 fakes ---
        head = "sha: abc123\nreference_sha: def456\nreviewer_run: run-r\n"
        beats = ("beat b1: at-parity live_at_s: 1 ref_at_s: 2\n"
                 "beat b2: below-cut live_at_s: 3 ref_at_s: 4\n")
        gap = "gap: beat b2 camera flat no depth fix: VID-BLENDER-RENDER\n"
        args = dict(sha="abc123", ref_sha="def456", beats=["b1", "b2"],
                    catalog=catalog, score_cap=79, reviewer="run-r", makers=["run-m"])
        good = w("cut.md", head + "verdict: below-cut\nscore_cap: 79\n" + beats + gap)
        t(cut_check(good, **args)[0], "cut: honest below-cut accepted")
        t(not cut_check(w("c1.md", head + "verdict: at-parity\n" + beats + gap), **args)[0],
          "cut: at-parity beside below-cut beat refused (Noema r1)")
        t(not cut_check(w("c2.md", head.replace("abc123", "abcXYZ") +
                          "verdict: below-cut\nscore_cap: 79\n" + beats + gap), **args)[0],
          "cut: sha prefix fake refused (Noema r1)")
        t(not cut_check(w("c3.md", head + "verdict: below-cut\nscore_cap: 79\n" + beats +
                          gap.replace("VID-BLENDER-RENDER", "NOT-A-TYPE")), **args)[0],
          "cut: gap fix NOT-A-TYPE refused (Noema r1)")
        t(not cut_check(w("c4.md", head + "verdict: below-cut\nscore_cap: 79\n" +
                          beats.splitlines(True)[1] + gap), **args)[0],
          "cut: one beat line for a two-beat span refused (Noema r1)")
        t(not cut_check(w("c5.md", head + "verdict: below-cut\nscore_cap: 79\n" + beats), **args)[0],
          "cut: below-cut without gap per below beat refused")
        t(cut_check(w("c6.md", head + "verdict: at-parity\n" +
                      beats.replace("below-cut", "at-parity")), **args)[0],
          "cut: honest at-parity accepted")
        t(not cut_check(good, **{**args, "reviewer": "run-m"})[0],
          "cut: maker reviewing own stretch refused")
        # --- gate-build: Noema r1 fake tool ---
        before = w("before.txt", "BAD input\n")
        good_in = w("good.txt", "fine input\n")
        lessons = w("LESSONS.md", "L-001 first time\nL-002 second time, gate: refuse-bad\n")
        fake = w("fake.py", "print('selftest 1/1')\n")
        gargs = dict(gate="refuse-bad", bad_case="badcase", good_case="goodcase",
                     gate_msg="refuse-bad", before_input=before, lesson_file=lessons,
                     lesson_ids=["L-001", "L-002"], min_count=3)
        t(not gate_build(fake, bad_cmd=f"python3 {fake} {before}",
                         good_cmd=f"python3 {fake} {good_in}", **gargs)[0],
          "gate: fake tool printing selftest 1/1 refused (Noema r1)")
        tool = w("tool.py",
                 "import sys\n"
                 "if '--selftest' in sys.argv:\n"
                 "    print('PASS badcase refused')\n"
                 "    print('PASS goodcase accepted')\n"
                 "    print('PASS other case')\n"
                 "    print('selftest 3/3')\n"
                 "elif 'BAD' in open(sys.argv[1]).read():\n"
                 "    print('REFUSED refuse-bad'); sys.exit(3)\n"
                 "else:\n    print('OK')\n")
        t(gate_build(tool, bad_cmd=f"python3 {tool} {before}",
                     good_cmd=f"python3 {tool} {good_in}", **gargs)[0],
          "gate: real gate with planted bad+good accepted")
        t(not gate_build(tool, bad_cmd=f"python3 {tool} {good_in}",
                         good_cmd=f"python3 {tool} {good_in}",
                         **{**gargs, "before_input": good_in})[0],
          "gate: bad input that still passes refused")
        t(not gate_build(tool, bad_cmd=f"python3 {tool} {before}",
                         good_cmd=f"python3 {tool} {good_in}",
                         **{**gargs, "min_count": 9})[0],
          "gate: selftest count below pinned minimum refused (cases deleted)")
        t(not gate_build(tool, bad_cmd=f"python3 {tool} {before}",
                         good_cmd=f"python3 {tool} {good_in}",
                         **{**gargs, "lesson_ids": ["L-001"]})[0],
          "gate: single lesson id refused (not seen twice)")
        # --- frame-proof: Noema r1 fakes ---
        fhead = (f"asset_id: a1\npanel_cite: p3.2\nframe_at_s: 2.5\n"
                 f"clip_sha: {'a'*64}\nref_sha: {'b'*64}\nthreshold: 0.6\n"
                 "panel_score: 9\nextract_cmd: ffmpeg -ss 2.5 -i clip -frames:v 1 frame.png\n"
                 "reviewer_run: run-r\nmaker_run: run-m\n")
        fargs = dict(asset_id="a1", panel_cite="p3.2", frame_at_s="2.5", threshold="0.6",
                     panel_min=8, reviewer="run-r", maker="run-m", catalog=catalog)
        t(frame_proof(w("f.md", fhead + "ssim: 0.9\nverdict: pass\n"), **fargs)[0],
          "frame: honest pass accepted")
        t(not frame_proof(w("f1.md", fhead + "ssim: 999\nverdict: pass\n"), **fargs)[0],
          "frame: ssim 999 pass refused (Noema r1)")
        t(not frame_proof(w("f2.md", fhead + "ssim: 0.01\nverdict: pass\n"), **fargs)[0],
          "frame: ssim 0.01 pass refused (Noema r1)")
        t(frame_proof(w("f3.md", fhead + "ssim: 0.01\nverdict: change\n"
                        "defect: camera wrong side entirely fix: BL-LIGHT-CAMERA\n"), **fargs)[0],
          "frame: honest change with catalog fix accepted")
        t(not frame_proof(w("f4.md", fhead + "ssim: 0.01\nverdict: change\n"
                            "defect: camera wrong side entirely fix: FAKE-TYPE\n"), **fargs)[0],
          "frame: defect fix FAKE-TYPE refused")
        t(not frame_proof(w("f5.md", fhead.replace("panel_cite: p3.2\n", "") +
                            "ssim: 0.9\nverdict: pass\n"), **fargs)[0],
          "frame: proof without panel cite refused")
        # --- row-verdict: Noema r1 fakes ---
        rhead = ("reviewed_instance: X-1\nsubmitted_sha: abc123\n"
                 "reviewer_run: run-r\nmaker_run: run-m\n")
        checks = ("check 1: exit 0 cmd: python3 a.py x\n"
                  "check 2: exit 0 cmd: python3 b.py y\n")
        rargs = dict(reviewed="X-1", submitted_sha="abc123", count=2,
                     reviewer="run-r", maker="run-m", catalog=catalog)
        t(row_verdict(w("r.md", rhead + "verdict: effective\n" + checks), **rargs)[0],
          "row: honest effective accepted")
        t(not row_verdict(w("r1.md", rhead + "verdict: effective\n" +
                            checks.replace("check 2: exit 0", "check 2: exit 999")), **rargs)[0],
          "row: effective beside exit 999 refused (Noema r1)")
        t(not row_verdict(w("r2.md", rhead + "verdict: effective\nverdict: not-effective\n" +
                            checks + "defect: thing broken badly here fix: FAKE-TYPE\n"), **rargs)[0],
          "row: dual verdict + FAKE-TYPE refused (Noema r1)")
        t(not row_verdict(w("r3.md", rhead + "verdict: effective\n" +
                            checks.splitlines(True)[0]), **rargs)[0],
          "row: one check line for two deliverables refused (Noema r1)")
        t(not row_verdict(w("r4.md", rhead + "verdict: effective\n" + checks),
                          **{**rargs, "reviewer": "run-m"})[0],
          "row: maker reviewing own run refused")
        t(row_verdict(w("r5.md", rhead + "verdict: not-effective\n" +
                        checks.replace("check 2: exit 0", "check 2: exit 3") +
                        "defect: second check refuses input fix: UNIT-JSON\n"), **rargs)[0],
          "row: honest not-effective accepted")
    print(f"review_checks selftest {ok}/{n}")
    return 0 if ok == n else 3

def arg(a, name):
    return a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else None

def csv(s):
    return [x for x in (s or "").split(",") if x]

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__); sys.exit(2)
    if a[0] == "--selftest":
        sys.exit(selftest())
    cmd, rest = a[0], a[1:]
    try:
        if cmd == "cut-check":
            r = cut_check(rest[0], arg(rest, "--sha"), arg(rest, "--reference-sha"),
                          csv(arg(rest, "--beats")), catalog_ids(arg(rest, "--catalog")),
                          arg(rest, "--score-cap"), arg(rest, "--reviewer-run"),
                          csv(arg(rest, "--maker-runs")))
        elif cmd == "gate-build":
            r = gate_build(arg(rest, "--tool"), arg(rest, "--gate-name"),
                           arg(rest, "--bad-case"), arg(rest, "--good-case"),
                           arg(rest, "--bad-cmd"), arg(rest, "--good-cmd"),
                           arg(rest, "--gate-message"), arg(rest, "--before-input"),
                           arg(rest, "--lesson-file"), csv(arg(rest, "--lesson-ids")),
                           int(arg(rest, "--min-selftest-count")))
        elif cmd == "frame-proof":
            r = frame_proof(rest[0], arg(rest, "--asset-id"), arg(rest, "--panel-cite"),
                            arg(rest, "--frame-at-s"), arg(rest, "--threshold"),
                            arg(rest, "--panel-min"), arg(rest, "--reviewer-run"),
                            arg(rest, "--maker-run"), catalog_ids(arg(rest, "--catalog")))
        elif cmd == "row-verdict":
            r = row_verdict(rest[0], arg(rest, "--reviewed-instance"),
                            arg(rest, "--submitted-sha"), arg(rest, "--deliverable-count"),
                            arg(rest, "--reviewer-run"), arg(rest, "--maker-run"),
                            catalog_ids(arg(rest, "--catalog")))
        else:
            print(__doc__); sys.exit(2)
    except Exception as e:  # malformed invocation refuses, never tracebacks as proof
        print(f"REFUSED {cmd}: {e}"); sys.exit(3)
    print(("OK " if r[0] else "REFUSED ") + r[1])
    sys.exit(0 if r[0] else 3)
