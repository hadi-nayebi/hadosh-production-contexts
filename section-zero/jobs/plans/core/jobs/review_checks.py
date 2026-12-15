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
      [--expected-checks FILE]
  review_checks.py cut-note <note> <verdict-file>
  review_checks.py frame-note <note> <proof-file>
  review_checks.py row-note <note> <verdict-file>
  review_checks.py scene-note <note> <unit-file> --scene ID
  review_checks.py schema-diagnosis <file>
  review_checks.py --selftest   planted good/bad cases (Noema REV-* r1+r2 fakes)
"""
import json, os, re, shlex, subprocess, sys, tempfile

def catalog_ids(root):
    # id -> catalog group, so a fix type can be refused by group (Noema r2:
    # OPS-COMMS sealed as a camera fix when only catalog membership was checked).
    ids = {}
    for group in os.listdir(root):
        d = os.path.join(root, group)
        if not os.path.isdir(d) or group.startswith("_"):
            continue
        for f in os.listdir(d):
            stem = f[:-3] if f.endswith(".md") else ""
            if re.fullmatch(r"[A-Z][A-Z0-9-]+", stem):
                ids[stem] = group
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

def fix_ok(t, catalog, forbid, forbid_groups=()):
    if t == forbid:
        return f"fix type {t} is this review type itself"
    if t not in catalog:
        return f"fix type {t} not in catalog"
    group = catalog.get(t) if isinstance(catalog, dict) else None
    if group in forbid_groups:
        return f"fix type {t} is in catalog group {group}, not a producing type"
    return None

def measured_ssim(frame, ref):
    cmd = ["ffmpeg", "-v", "info", "-i", frame, "-i", ref, "-lavfi",
           "[0:v]scale=480:270,format=gray[a];[1:v]scale=480:270,format=gray[b];[a][b]ssim",
           "-frames:v", "1", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    m = re.search(r"All:([\d.]+)", r.stderr)
    return float(m.group(1)) if m else None

def _note_fields(path):
    ls = lines(path)
    return None if ls is None else ls

def cut_note(note, verdict_file):
    # Noema REV-CUT-CHECK r2: note verdict/gaps were presence-only and could
    # contradict the verdict file they summarize.
    nls, vls = _note_fields(note), _note_fields(verdict_file)
    if nls is None or vls is None:
        return False, "missing note or verdict file"
    for ls, key in ((nls, "verdict"), (nls, "gaps"), (vls, "verdict")):
        if e := one(ls, key):
            return False, e
    below = sum(1 for l in vls
                if re.fullmatch(r"beat [A-Za-z0-9._-]+: below-cut live_at_s: \S+ ref_at_s: \S+", l))
    if fields(nls, "verdict")[0] != fields(vls, "verdict")[0]:
        return False, "note verdict != verdict file verdict"
    if fields(nls, "gaps")[0] != str(below):
        return False, f"note gaps {fields(nls, 'gaps')[0]!r} != below-cut count {below}"
    return True, "note verdict/gaps equal the verdict file"

def frame_note(note, proof_file):
    nls, pls = _note_fields(note), _note_fields(proof_file)
    if nls is None or pls is None:
        return False, "missing note or proof file"
    for ls, key in ((nls, "verdict"), (nls, "ssim"), (pls, "verdict"), (pls, "ssim")):
        if e := one(ls, key):
            return False, e
    if fields(nls, "verdict")[0] != fields(pls, "verdict")[0]:
        return False, "note verdict != proof verdict"
    try:
        if abs(float(fields(nls, "ssim")[0]) - float(fields(pls, "ssim")[0])) > 0.0005:
            return False, "note ssim != proof ssim"
    except ValueError:
        return False, "note/proof ssim not numeric"
    return True, "note verdict/ssim equal the proof"

def row_note(note, verdict_file):
    nls, vls = _note_fields(note), _note_fields(verdict_file)
    if nls is None or vls is None:
        return False, "missing note or verdict file"
    for ls in (nls, vls):
        if e := one(ls, "verdict"):
            return False, e
    if fields(nls, "verdict")[0] != fields(vls, "verdict")[0]:
        return False, "note verdict != verdict file verdict"
    return True, "note verdict equals the verdict file"

def scene_note(note, unit_file, scene_id):
    # Noema SCENE-FILL r2: note scene/range/background were unbound values.
    nls = _note_fields(note)
    if nls is None or not os.path.isfile(unit_file):
        return False, "missing note or unit file"
    for key in ("scene", "range", "background"):
        if e := one(nls, key):
            return False, e
    try:
        unit = json.load(open(unit_file, encoding="utf-8"))["unit"]
        scenes = [x for x in unit["scenes"] if x.get("id") == scene_id]
        if len(scenes) != 1:
            return False, f"scene {scene_id} found {len(scenes)} times in unit file"
        scene = scenes[0]
        beat_ids = scene["beat_ids"]
        assigned = [b["id"] for b in unit["beats"] if b.get("scene_id") == scene_id]
    except Exception as e:
        return False, f"unit file unreadable for scene note: {e}"
    if assigned != beat_ids:
        return False, f"beats with scene_id {assigned} != scene beat_ids {beat_ids}"
    bg = scene.get("background")
    if isinstance(bg, dict):
        bg = bg.get("pointer") or bg.get("id") or bg.get("path") or bg.get("asset_id")
    if not bg:
        bg = "void" if scene.get("visible") is False else scene.get("background_state")
    if not bg:
        return False, "scene carries no background pointer or void state"
    if fields(nls, "scene")[0] != scene_id:
        return False, "note scene != pinned scene"
    if fields(nls, "range")[0] != ",".join(beat_ids):
        return False, "note range != scene beat_ids in unit file"
    if fields(nls, "background")[0] != str(bg):
        return False, "note background != scene background in unit file"
    return True, "note scene/range/background equal the unit file"

def schema_diagnosis(path):
    # Noema SCHEMA-DIAGNOSE r2: empty headings and banana counts passed grep.
    ls = _note_fields(path)
    if ls is None:
        return False, f"missing {path}"
    for key in ("symptom", "reproduce-cmd", "fixture", "expected-refusal",
                "head-sha", "cause", "smallest-change", "touched", "planted-test",
                "instance-count", "cost"):
        if e := one(ls, key):
            return False, e
        if fields(ls, key)[0].lower() in ("null", "none", "todo", "tbd", "?", "x"):
            return False, f"{key} is a placeholder"
    if not re.fullmatch(r"\d+", fields(ls, "instance-count")[0]):
        return False, "instance-count is not a non-negative integer"
    if not re.fullmatch(r"\d+(\.\d+)?", fields(ls, "cost")[0]):
        return False, "cost is not a non-negative number"
    return True, "diagnosis headings non-empty, instance-count and cost numeric"

def cut_check(path, sha, ref_sha, beats, catalog, score_cap, reviewer, makers,
              live_duration=None, ref_duration=None):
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
    seen, order, live_ts, ref_ts = {}, [], [], []
    for l in ls:
        if l.startswith("beat "):
            m = re.fullmatch(r"beat ([A-Za-z0-9._-]+): (at-parity|below-cut) "
                             r"live_at_s: (\d+(?:\.\d+)?) ref_at_s: (\d+(?:\.\d+)?)", l)
            if not m:
                return False, f"unparseable beat line: {l!r}"
            if m.group(1) in seen:
                return False, f"duplicate beat line {m.group(1)}"
            seen[m.group(1)] = m.group(2)
            order.append(m.group(1))
            live_ts.append(float(m.group(3))); ref_ts.append(float(m.group(4)))
    if order != list(beats):
        return False, f"beat lines {order} != pinned span order {list(beats)}"
    for label, ts, dur in (("live_at_s", live_ts, live_duration),
                           ("ref_at_s", ref_ts, ref_duration)):
        if any(b <= a for a, b in zip(ts, ts[1:])):
            return False, f"{label} timestamps not strictly increasing: {ts}"
        if dur is not None and ts and (ts[0] < 0 or ts[-1] > float(dur)):
            return False, f"{label} timestamp outside 0..{dur}: {ts}"
    below = {b for b, v in seen.items() if v == "below-cut"}
    gaps = {}
    for l in ls:
        if l.startswith("gap:"):
            m = re.fullmatch(r"gap: beat ([A-Za-z0-9._-]+) (.+) fix: ([A-Z][A-Z0-9-]+)", l)
            if not m or words(m.group(2)) < 3:
                return False, f"unparseable gap line (needs beat, 3+ word gap, fix type): {l!r}"
            if m.group(1) in gaps:
                return False, f"duplicate gap for beat {m.group(1)}"
            if e := fix_ok(m.group(3), catalog, "REV-CUT-CHECK", ("review", "ops", "system")):
                return False, e
            gaps[m.group(1)] = m.group(3)
    if set(gaps) != below:
        return False, f"gap beats {sorted(gaps)} != below-cut beats {sorted(below)}"
    wrong = set()
    for l in ls:
        if l.startswith("wrong_cut:"):
            m = re.fullmatch(r"wrong_cut: beat ([A-Za-z0-9._-]+) cite: (.+)", l)
            if not m or words(m.group(2)) < 3 or m.group(1) not in seen:
                return False, f"unparseable wrong_cut line: {l!r}"
            if m.group(1) in wrong:
                return False, f"duplicate wrong_cut line for beat {m.group(1)}"
            wrong.add(m.group(1))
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
               before_input, lesson_file, lesson_ids, min_count, good_input=None):
    if len(set(lesson_ids)) < 2:
        return False, "gate needs at least two distinct lesson ids (seen twice)"
    if bad_case == good_case:
        return False, "bad_case equals good_case (one planted case, not two)"
    if not os.path.isfile(tool):
        return False, f"missing tool {tool}"
    src = open(tool, encoding="utf-8", errors="replace").read()
    if gate not in src:
        return False, f"gate_name {gate!r} absent from tool source"
    for label in (bad_case, good_case):
        if label not in src:
            return False, f"planted case {label!r} not in tool source"
    if not os.path.isfile(before_input) or os.path.getsize(before_input) == 0:
        return False, f"captured before-input {before_input} missing or empty"
    if good_input is not None and (not os.path.isfile(good_input)
                                   or os.path.getsize(good_input) == 0):
        return False, f"good input {good_input} missing or empty"
    # Noema r2: 'cat before; echo refuse; exit 3' and 'true' sealed, and a
    # .bak path passed on substring. Commands must name tool and the exact
    # input path as whole argv tokens.
    for label, cmd, want in (("bad-cmd", bad_cmd, before_input),
                             ("good-cmd", good_cmd, good_input)):
        try:
            toks = shlex.split(cmd)
        except ValueError:
            return False, f"{label} is not parseable argv"
        if tool not in toks:
            return False, f"{label} argv does not contain the tool {tool} as a token"
        if want is not None and want not in toks:
            return False, f"{label} argv does not contain exact input {want} as a token"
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
    pass_lines = len(re.findall(r"^PASS ", out, re.M))
    if pass_lines != total:
        return False, f"selftest prints {total} total but {pass_lines} PASS lines"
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
                reviewer, maker, catalog, frame=None, ref_still=None, clip_file=None):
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
    if clip_file is not None:
        # Noema r2: extract_cmd 'banana split sundae' passed.
        try:
            toks = shlex.split(fields(ls, "extract_cmd")[0])
        except ValueError:
            return False, "extract_cmd is not parseable argv"
        for want in (clip_file, str(frame_at_s), frame):
            if want is not None and want not in toks:
                return False, f"extract_cmd does not name {want} as a token"
    if frame is not None and ref_still is not None:
        # Noema r2: recorded ssim was never compared with the measured one.
        got = measured_ssim(frame, ref_still)
        if got is None:
            return False, f"measured ssim unreadable: {frame} vs {ref_still}"
        if abs(got - ssim) > 0.01:
            return False, f"recorded ssim {ssim} != measured {got:.3f} (frame vs ref)"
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
            if e := fix_ok(m.group(2), catalog, "REV-FRAME-PROOF", ("review", "ops", "system")):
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

def row_verdict(path, reviewed, submitted_sha, count, reviewer, maker, catalog,
                expected_checks=None):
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
    exits, cmds = {}, {}
    for l in ls:
        if l.startswith("check "):
            m = re.fullmatch(r"check (\d+): exit (\d+) cmd: (.+)", l)
            if not m or words(m.group(3)) < 2:
                return False, f"unparseable check line (needs index, exit, command): {l!r}"
            i = int(m.group(1))
            if i in exits:
                return False, f"duplicate check line {i}"
            exits[i] = int(m.group(2)); cmds[i] = m.group(3).strip()
    if expected_checks is not None:
        # Noema REV-ROW r2: invented commands with exit 0 sealed. Each check
        # line must exactly equal the reviewed type deliverable check, tokens
        # resolved at mint into the pinned expected-checks file.
        els = lines(expected_checks)
        if els is None:
            return False, f"missing expected-checks file {expected_checks}"
        want = [x.strip() for x in els if x.strip()]
        if len(want) != int(count):
            return False, f"expected-checks has {len(want)} lines, pinned count {count}"
        for i in range(1, int(count) + 1):
            if cmds.get(i) != want[i - 1]:
                return False, f"check {i} cmd != reviewed deliverable check at pinned sha"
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
        cat = os.path.join(d, "catalog")
        for grp, tid in (("asset", "VID-BLENDER-RENDER"), ("asset", "BL-LIGHT-CAMERA"),
                         ("json", "UNIT-JSON"), ("ops", "OPS-COMMS"),
                         ("review", "REV-ROW"), ("system", "SYS-LENS")):
            os.makedirs(os.path.join(cat, grp), exist_ok=True)
            open(os.path.join(cat, grp, tid + ".md"), "w").write("x")
        catalog = catalog_ids(cat)
        def w(name, text):
            p = os.path.join(d, name); open(p, "w").write(text); return p
        # --- cut-check: Noema r1 fakes ---
        head = "sha: abc123\nreference_sha: def456\nreviewer_run: run-r\n"
        beats = ("beat b1: at-parity live_at_s: 1 ref_at_s: 2\n"
                 "beat b2: below-cut live_at_s: 3 ref_at_s: 4\n")
        gap = "gap: beat b2 camera flat no depth fix: VID-BLENDER-RENDER\n"
        args = dict(sha="abc123", ref_sha="def456", beats=["b1", "b2"],
                    catalog=catalog, score_cap=79, reviewer="run-r", makers=["run-m"],
                    live_duration=10, ref_duration=10)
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
        # --- cut-check: Noema r2 fakes ---
        rev = beats.splitlines(True)
        t(not cut_check(w("c7.md", head + "verdict: below-cut\nscore_cap: 79\n" +
                          rev[1] + rev[0] + gap), **args)[0],
          "cut: reversed beat order refused (Noema r2)")
        t(not cut_check(w("c8.md", head + "verdict: below-cut\nscore_cap: 79\n" +
                          beats.replace("live_at_s: 1", "live_at_s: 99999")
                               .replace("ref_at_s: 2", "ref_at_s: 88888") + gap), **args)[0],
          "cut: timestamps outside pinned durations refused (Noema r2)")
        t(not cut_check(w("c9.md", head + "verdict: below-cut\nscore_cap: 79\n" +
                          beats.replace("live_at_s: 3", "live_at_s: 1") + gap), **args)[0],
          "cut: non-increasing timestamps refused (Noema r2)")
        t(not cut_check(w("c10.md", head + "verdict: below-cut\nscore_cap: 79\n" + beats +
                          gap.replace("VID-BLENDER-RENDER", "OPS-COMMS")), **args)[0],
          "cut: gap fix OPS-COMMS refused (Noema r2)")
        wc = "wrong_cut: beat b1 cite: cut choice objectively wrong here\n"
        t(not cut_check(w("c11.md", head + "verdict: below-cut\nscore_cap: 79\n" +
                          beats + gap + wc + wc), **args)[0],
          "cut: duplicate wrong_cut refused (Noema r2)")
        hb = beats.replace("b1", "b-1").replace("b2", "b-2")
        t(cut_check(w("c12.md", head + "verdict: below-cut\nscore_cap: 79\n" + hb +
                      gap.replace("b2", "b-2")), **{**args, "beats": ["b-1", "b-2"]})[0],
          "cut: hyphenated beat ids accepted (Noema r2)")
        note = w("cut-note.md", "verdict: below-cut\ngaps: 1\n")
        t(cut_note(note, good)[0], "cut-note: honest note accepted")
        t(not cut_note(w("cn1.md", "verdict: at-parity\ngaps: 99\n"), good)[0],
          "cut-note: contradicting note refused (Noema r2)")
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
        # --- gate-build: Noema r2 fakes ---
        g2 = {**gargs, "good_input": good_in}
        t(gate_build(tool, bad_cmd=f"python3 {tool} {before}",
                     good_cmd=f"python3 {tool} {good_in}", **g2)[0],
          "gate: honest gate with pinned good input accepted")
        t(not gate_build(tool, bad_cmd=f"cat {before}; echo refuse-bad; exit 3",
                         good_cmd="true", **g2)[0],
          "gate: cat/echo/exit + true fake refused (Noema r2)")
        t(not gate_build(tool, bad_cmd=f"python3 {tool} {before}.bak",
                         good_cmd=f"python3 {tool} {good_in}", **g2)[0],
          "gate: before.txt.bak substring fake refused (Noema r2)")
        t(not gate_build(tool, bad_cmd=f"python3 {tool} {before}",
                         good_cmd=f"python3 {tool} {good_in}",
                         **{**g2, "good_case": "badcase"})[0],
          "gate: bad_case equal good_case refused (Noema r2)")
        t(not gate_build(tool, bad_cmd=f"python3 {tool} {before}",
                         good_cmd=f"python3 {tool} {good_in}",
                         **{**g2, "gate": "absent-gate", "gate_msg": "refuse-bad"})[0],
          "gate: gate_name absent from tool source refused (Noema r2)")
        liar = w("liar.py",
                 "import sys\n"
                 "if '--selftest' in sys.argv:\n"
                 "    print('PASS badcase refused')\n"
                 "    print('PASS goodcase accepted')\n"
                 "    print('selftest 99/99')\n"
                 "elif 'BAD' in open(sys.argv[1]).read():\n"
                 "    print('REFUSED refuse-bad'); sys.exit(3)\n"
                 "else:\n    print('OK')\n")
        t(not gate_build(liar, bad_cmd=f"python3 {liar} {before}",
                         good_cmd=f"python3 {liar} {good_in}",
                         **{**g2, "min_count": 50})[0],
          "gate: printed 99/99 with 2 PASS lines refused (Noema r2)")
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
        # --- frame-proof: Noema r2 fakes ---
        t(not frame_proof(w("f6.md", fhead + "ssim: 0.01\nverdict: change\n"
                            "defect: camera wrong side entirely fix: OPS-COMMS\n"), **fargs)[0],
          "frame: defect fix OPS-COMMS refused (Noema r2)")
        frame_png = os.path.join(d, "frame.png"); ref_png = os.path.join(d, "ref.png")
        clip = os.path.join(d, "clip.mp4"); open(clip, "wb").write(b"junk")
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                        "gradients=s=320x180:c0=red:c1=blue", "-frames:v", "1",
                        "-y", frame_png], check=True)
        open(ref_png, "wb").write(open(frame_png, "rb").read())
        fhead2 = fhead.replace(
            "extract_cmd: ffmpeg -ss 2.5 -i clip -frames:v 1 frame.png",
            f"extract_cmd: ffmpeg -ss 2.5 -i {clip} -frames:v 1 {frame_png}")
        f2 = {**fargs, "frame": frame_png, "ref_still": ref_png, "clip_file": clip}
        proof = w("f7.md", fhead2 + "ssim: 1.0\nverdict: pass\n")
        t(frame_proof(proof, **f2)[0],
          "frame: recorded ssim equals measured, extract tokens named, accepted")
        t(not frame_proof(w("f8.md", fhead2 + "ssim: 0.01\nverdict: change\n"
                            "defect: camera wrong side entirely fix: BL-LIGHT-CAMERA\n"),
                          **f2)[0],
          "frame: recorded ssim 0.01 vs measured 1.0 refused (Noema r2)")
        t(not frame_proof(w("f9.md", fhead2.replace(
                            f"ffmpeg -ss 2.5 -i {clip} -frames:v 1 {frame_png}",
                            "banana split sundae") + "ssim: 1.0\nverdict: pass\n"), **f2)[0],
          "frame: extract_cmd banana split sundae refused (Noema r2)")
        fnote = w("frame-note.md", "verdict: pass\nssim: 1.0\n")
        t(frame_note(fnote, proof)[0], "frame-note: honest note accepted")
        t(not frame_note(w("fn1.md", "verdict: pass\nssim: 0.01\n"), proof)[0],
          "frame-note: contradicting note refused (Noema r2)")
        # --- row-verdict: Noema r1 fakes ---
        rhead = ("reviewed_instance: X-1\nsubmitted_sha: abc123\n"
                 "reviewer_run: run-r\nmaker_run: run-m\n")
        checks = ("check 1: exit 0 cmd: python3 a.py x\n"
                  "check 2: exit 0 cmd: python3 b.py y\n")
        exp = w("expected.txt", "python3 a.py x\npython3 b.py y\n")
        rargs = dict(reviewed="X-1", submitted_sha="abc123", count=2,
                     reviewer="run-r", maker="run-m", catalog=catalog,
                     expected_checks=exp)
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
        verdict_file = w("r5.md", rhead + "verdict: not-effective\n" +
                         checks.replace("check 2: exit 0", "check 2: exit 3") +
                         "defect: second check refuses input fix: UNIT-JSON\n")
        t(row_verdict(verdict_file, **rargs)[0],
          "row: honest not-effective accepted")
        # --- row-verdict: Noema r2 fakes ---
        invented = ("check 1: exit 0 cmd: true invented never run\n"
                    "check 2: exit 0 cmd: echo also invented\n")
        t(not row_verdict(w("r6.md", rhead + "verdict: effective\n" + invented),
                          **rargs)[0],
          "row: invented commands refused (Noema r2)")
        t(row_note(w("row-note.md", "verdict: not-effective\n"), verdict_file)[0],
          "row-note: honest note accepted")
        t(not row_note(w("rn1.md", "verdict: effective\n"), verdict_file)[0],
          "row-note: contradicting note refused (Noema r2)")
        # --- scene-note / schema-diagnosis: Noema r2 fakes ---
        unit = w("unit.json", json.dumps({"unit": {
            "scenes": [{"id": "S1", "beat_ids": ["b1", "b2"], "background": "bg-1"}],
            "beats": [{"id": "b1", "scene_id": "S1"}, {"id": "b2", "scene_id": "S1"}]}}))
        snote = w("scene-note.md", "scene: S1\nrange: b1,b2\nbackground: bg-1\n")
        t(scene_note(snote, unit, "S1")[0], "scene-note: honest note accepted")
        t(not scene_note(w("sn1.md", "scene: S99\nrange: banana\n"
                           "background: unregistered-thing\n"), unit, "S1")[0],
          "scene-note: unbound note values refused (Noema r2)")
        diag = ("symptom: checker refuses field x\nreproduce-cmd: python3 check.py f\n"
                "fixture: plans/hq/schema/fixture.json\nexpected-refusal: REFUSED x\n"
                "head-sha: abc123\ncause: schema lacks x\n"
                "smallest-change: add x to scene\ntouched: SCENE-FILL\n"
                "planted-test: bad scene refused\ninstance-count: 3\ncost: 20\n")
        t(schema_diagnosis(w("diag.md", diag))[0], "schema-diagnosis: honest accepted")
        t(not schema_diagnosis(w("diag1.md", diag.replace("cause: schema lacks x", "cause:")))[0],
          "schema-diagnosis: empty heading refused (Noema r2)")
        t(not schema_diagnosis(w("diag2.md", diag.replace("instance-count: 3",
                                "instance-count: banana").replace("cost: 20", "cost: banana")))[0],
          "schema-diagnosis: banana counts refused (Noema r2)")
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
                          csv(arg(rest, "--maker-runs")),
                          arg(rest, "--live-duration-s"), arg(rest, "--ref-duration-s"))
        elif cmd == "gate-build":
            r = gate_build(arg(rest, "--tool"), arg(rest, "--gate-name"),
                           arg(rest, "--bad-case"), arg(rest, "--good-case"),
                           arg(rest, "--bad-cmd"), arg(rest, "--good-cmd"),
                           arg(rest, "--gate-message"), arg(rest, "--before-input"),
                           arg(rest, "--lesson-file"), csv(arg(rest, "--lesson-ids")),
                           int(arg(rest, "--min-selftest-count")),
                           arg(rest, "--good-input"))
        elif cmd == "frame-proof":
            r = frame_proof(rest[0], arg(rest, "--asset-id"), arg(rest, "--panel-cite"),
                            arg(rest, "--frame-at-s"), arg(rest, "--threshold"),
                            arg(rest, "--panel-min"), arg(rest, "--reviewer-run"),
                            arg(rest, "--maker-run"), catalog_ids(arg(rest, "--catalog")),
                            arg(rest, "--frame"), arg(rest, "--ref-still"),
                            arg(rest, "--clip-file"))
        elif cmd == "row-verdict":
            r = row_verdict(rest[0], arg(rest, "--reviewed-instance"),
                            arg(rest, "--submitted-sha"), arg(rest, "--deliverable-count"),
                            arg(rest, "--reviewer-run"), arg(rest, "--maker-run"),
                            catalog_ids(arg(rest, "--catalog")),
                            arg(rest, "--expected-checks"))
        elif cmd == "cut-note":
            r = cut_note(rest[0], rest[1])
        elif cmd == "frame-note":
            r = frame_note(rest[0], rest[1])
        elif cmd == "row-note":
            r = row_note(rest[0], rest[1])
        elif cmd == "scene-note":
            r = scene_note(rest[0], rest[1], arg(rest, "--scene"))
        elif cmd == "schema-diagnosis":
            r = schema_diagnosis(rest[0])
        else:
            print(__doc__); sys.exit(2)
    except Exception as e:  # malformed invocation refuses, never tracebacks as proof
        print(f"REFUSED {cmd}: {e}"); sys.exit(3)
    print(("OK " if r[0] else "REFUSED ") + r[1])
    sys.exit(0 if r[0] else 3)
