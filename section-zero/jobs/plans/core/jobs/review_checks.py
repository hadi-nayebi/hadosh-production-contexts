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
  review_checks.py schema-diagnosis <file> --head-sha S --reproduce-cmd CMD --fixture F
      --expected-refusal TEXT --catalog DIR [--run-reproduce]
      fields bound to mint pins, head-sha full hex, fixture exists, touched are catalog
      types, verdict line present; --run-reproduce runs the pinned command and requires
      non-zero exit with expected-refusal in output (SCHEMA-DIAGNOSE r3)
  review_checks.py schema-note <note> <diagnosis-file>
  review_checks.py --selftest   planted good/bad cases (Noema REV-* r1+r2 fakes)
"""
import json, os, re, shlex, subprocess, sys, tempfile, unicodedata


def _contract_note(note, iid):
    """MINTGATE: layer-contract submit path <iid>.files/submit.md binds the instance by its dir."""
    return os.path.basename(note) == "submit.md" and os.path.basename(os.path.dirname(os.path.abspath(note))) == f"{iid}.files"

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

_HOMOGLYPH = {"\u0430":"a","\u0435":"e","\u043e":"o","\u0440":"p",
              "\u0441":"c","\u0445":"x","\u0443":"y","\u0456":"i",
              "\u0458":"j","\u04bb":"h","\u043c":"m","\u0442":"t",
              "\u0432":"b","\u043a":"k","\u043d":"h","\u03bf":"o",
              "\u03b1":"a","\u03b5":"e","\u0455":"s","\u04ae":"y"}
def _fold_key_name(k):
    """Fold a key/identity for comparison: NFKC (fullwidth), strip
    format/zero-width and combining marks, homoglyphs to Latin, dash
    variants and underscore to hyphen, casefold (REV-CUT-CHECK r6 /
    REV-FRAME-PROOF r5: fullwidth, en-dash, run_m, Cyrillic-homoglyph
    and combining-accent reviewer ids sealed against maker run-m)."""
    x = unicodedata.normalize("NFKC", str(k or ""))
    x = unicodedata.normalize("NFKD", x)
    out = []
    for c in x:
        if unicodedata.category(c) in ("Cf", "Mn", "Me"):
            continue
        c = _HOMOGLYPH.get(c.casefold(), c)
        if c in "\u2010\u2011\u2012\u2013\u2014\u2015\u2212_":
            c = "-"
        out.append(c)
    return "".join(out).strip().casefold()

def _norm_id(x):
    return _fold_key_name(x)

_POSITIVE = (r"(?:done|submitted|complete|completed|ok|okay|pass|passed|"
             r"success|successful|accepted|approved|proven|proved|checked|"
             r"compared|verified|named|recorded|sealed|delivered|ready|"
             r"matches|matched|change|gaps|parity|below-cut|at-parity|reviewed|"
             r"diagnosed|tuned|filled|listened|effective)")
def _result_error(val):
    """Negation-aware positive result gate for submit notes
    (REV-CUT-CHECK r6 / REV-FRAME-PROOF r5: result not in any way
    checked, hardly checked, curly-apostrophe wasn\u2019t checked,
    rejected/killed/cancelled but checked, and a result embedding
    verdict:/gaps:/score_cap:/ssim:/asset_id: keys all sealed)."""
    v = str(val or "").replace("\u2019", "'").replace("\u2018", "'")
    if re.search(r"(?i)\b(verdict|gaps?|score_cap|ssim|asset_id|status|"
                 r"lifecycle|sha|instance)\s*[:=]", v):
        return f"result {v!r} embeds a bound key (contradictory record)"
    if re.search(r"(?i)\b(failed|fail|failure|failing|error|blocked|"
                 r"unsuccessful|nothing|rejected|killed|cancelled|canceled|"
                 r"refused|denied)\b", v):
        return f"result {v!r} reports failure on a submit note"
    pos = re.search(r"(?i)\b" + _POSITIVE + r"\b", v)
    if not pos:
        return f"result {v!r} is not a positive result line"
    if re.search(r"(?i)\b(not|no|never|without|hardly|scarcely|barely|"
                 r"isn't|wasn't|aren't|weren't|hasn't|haven't|didn't|"
                 r"doesn't|don't|cannot|can't|unable)\b",
                 v[:pos.start()]):
        return f"result {v!r} is a negated result on a submit note"
    return None

def _strict_lines(ls, patterns, what):
    """Every non-empty line must match one exact known form
    (REV-ROW r5 / SCENE-FILL r4 / SCHEMA-DIAGNOSE r4: heading, table,
    checkbox, bold, blockquote, equals, quoted, indented and
    capitalised duplicate/contradictory lines, extra keys, status
    FAILED and FAILED prose sealed beside the parsed record)."""
    for l in ls:
        if l.strip() and not any(re.fullmatch(p, l) for p in patterns):
            return f"{what} carries unknown/contradictory line: {l!r}"
    return None

def _note_strict(ls, keys, what="note"):
    return _strict_lines(ls, [rf"{k}: \S.*" for k in keys], what)

def _strict_json(path):
    """JSON with duplicate keys at any level and non-finite constants
    refused (SCENE-FILL r4 last-wins plants). Returns (obj, error)."""
    def no_dup(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"duplicate JSON key {k!r}")
            out[k] = v
        return out
    def no_const(c):
        raise ValueError(f"non-finite JSON constant {c}")
    try:
        return json.load(open(path, encoding="utf-8"),
                         object_pairs_hook=no_dup,
                         parse_constant=no_const), None
    except Exception as e:
        return None, str(e)


def catalog_meta(root):
    """id -> {group, kind, lane} from type front matter (REV-CUT-CHECK r4:
    composite JSON-VISUAL-UNIT and reviewer-lane UNIT-SCORE sealed as gap
    fixes when only the catalog group was checked)."""
    meta = {}
    for group in os.listdir(root):
        d = os.path.join(root, group)
        if not os.path.isdir(d) or group.startswith("_"):
            continue
        for f in os.listdir(d):
            stem = f[:-3] if f.endswith(".md") else ""
            if not re.fullmatch(r"[A-Z][A-Z0-9-]+", stem):
                continue
            head = open(os.path.join(d, f), encoding="utf-8", errors="replace").read(4000)
            kind = re.search(r"^kind:\s*(\S+)", head, re.M)
            lane = re.search(r"^default_lane:\s*(\S+)", head, re.M)
            meta[stem] = {"group": group, "kind": kind.group(1) if kind else "atomic",
                          "lane": lane.group(1) if lane else ""}
    return meta

def fix_ok(t, catalog, forbid, forbid_groups=()):
    if t == forbid:
        return f"fix type {t} is this review type itself"
    if t not in catalog:
        return f"fix type {t} not in catalog"
    info = catalog.get(t) if isinstance(catalog, dict) else None
    group = info.get("group") if isinstance(info, dict) else info
    if group in forbid_groups:
        return f"fix type {t} is in catalog group {group}, not a producing type"
    if isinstance(info, dict):
        if info.get("kind") != "atomic":
            return f"fix type {t} is kind {info.get('kind')}, not an atomic producing type"
        if info.get("lane") == "reviewer":
            return f"fix type {t} is a reviewer-lane type, not a producing type"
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
    # r4: indented score_cap and a contradictory verdict2 line were ignored,
    # score_cap never bound. Strict note format, known keys only.
    for l in nls:
        if not l.strip():
            continue
        m = re.match(r"^(instance|verdict|sha|gaps|result|score_cap):\s*(\S.*?)\s*$", l)
        if not m:
            return False, f"unknown/indented/contradictory note line: {l!r}"
    below = sum(1 for l in vls
                if re.fullmatch(r"beat [A-Za-z0-9._-]+: below-cut live_at_s: \S+ ref_at_s: \S+", l))
    if fields(nls, "verdict")[0] != fields(vls, "verdict")[0]:
        return False, "note verdict != verdict file verdict"
    if fields(nls, "gaps")[0] != str(below):
        return False, f"note gaps {fields(nls, 'gaps')[0]!r} != below-cut count {below}"
    vcaps, ncaps = fields(vls, "score_cap"), fields(nls, "score_cap")
    if vcaps:
        if ncaps != vcaps:
            return False, f"note score_cap {ncaps} != verdict score_cap {vcaps}"
    elif ncaps:
        return False, "note score_cap present on an at-parity verdict"
    res = fields(nls, "result")
    if res and words(res[0]) < 3:
        return False, "note result under 3 distinct words"
    # r5: result FAILED / negated / banana sealed; the note command
    # also gains --no-failed, and cut-note itself gates the result.
    if res:
        if e := _result_error(res[0]):
            return False, e
    return True, "note verdict/gaps/score_cap equal the verdict file, positive result"

def frame_note(note, proof_file):
    nls, pls = _note_fields(note), _note_fields(proof_file)
    if nls is None or pls is None:
        return False, "missing note or proof file"
    # r4: frame-note had no strict format — heading verdict change,
    # table ssim, checkbox/plain status FAILED, heading asset_id and
    # FAILED/negated/banana results all sealed. Known keys only, exact
    # column-0 form (the cut-note format), positive result gate.
    for l in nls:
        if l.strip() and not re.match(
                r"^(instance|asset_id|verdict|ssim|result): \S.*$", l):
            return False, f"unknown/indented/contradictory note line: {l!r}"
    for key in ("instance", "asset_id", "result"):
        if len(fields(nls, key)) > 1:
            return False, f"duplicate note key {key}"
    for ls, key in ((nls, "verdict"), (nls, "ssim"), (pls, "verdict"), (pls, "ssim")):
        if e := one(ls, key):
            return False, e
    if fields(nls, "asset_id") and fields(pls, "asset_id") and \
            fields(nls, "asset_id")[0] != fields(pls, "asset_id")[0]:
        return False, "note asset_id != proof asset_id"
    if fields(nls, "result"):
        if e := _result_error(fields(nls, "result")[0]):
            return False, e
    if fields(nls, "verdict")[0] != fields(pls, "verdict")[0]:
        return False, "note verdict != proof verdict"
    try:
        if abs(float(fields(nls, "ssim")[0]) - float(fields(pls, "ssim")[0])) > 0.0005:
            return False, "note ssim != proof ssim"
    except ValueError:
        return False, "note/proof ssim not numeric"
    return True, "note verdict/ssim equal the proof, strict known keys, positive result"

def row_note(note, verdict_file):
    nls, vls = _note_fields(note), _note_fields(verdict_file)
    if nls is None or vls is None:
        return False, "missing note or verdict file"
    # r5: strict known-key format (cut-note's), pinned filenames,
    # positive result gate; heading/table/checkbox verdict, heading
    # reviewed_instance, extra banana, status/prose FAILED and
    # FAILED/negated/banana results sealed before.
    if e := _note_strict(nls, ("instance", "verdict", "reviewed_instance",
                               "submitted_sha", "result"), "row note"):
        return False, e
    for key in ("instance", "verdict", "reviewed_instance", "submitted_sha", "result"):
        if e := one(nls, key):
            return False, f"note {e} (duplicate keys refuse, last-wins never seals)"
    if os.path.basename(note) != fields(nls, "instance")[0] + "-submit.md" and not _contract_note(note, fields(nls, "instance")[0]):
        return False, f"note filename {os.path.basename(note)!r} != <instance>-submit.md"
    if os.path.basename(verdict_file) != fields(nls, "reviewed_instance")[0] + "-verdict.md":
        return False, f"verdict filename {os.path.basename(verdict_file)!r} != <reviewed_instance>-verdict.md"
    if e := one(vls, "verdict"):
        return False, e
    if fields(nls, "verdict")[0] != fields(vls, "verdict")[0]:
        return False, "note verdict != verdict file verdict"
    if e := _result_error(fields(nls, "result")[0]):
        return False, e
    return True, "note verdict equals the verdict file, strict known keys, positive result"
def scene_note(note, unit_file, scene_id, beat_ids_pin=None):
    # Noema SCENE-FILL r2: note scene/range/background were unbound values.
    # r4: strict known-key note, pinned range, strict JSON, one exact
    # background shape {pointer, visible} shared with scene_check,
    # positive result gate, pinned note filename.
    nls = _note_fields(note)
    if nls is None or not os.path.isfile(unit_file):
        return False, "missing note or unit file"
    if e := _note_strict(nls, ("instance", "scene", "range", "background",
                               "result"), "scene note"):
        return False, e
    for key in ("instance", "scene", "range", "background", "result"):
        if e := one(nls, key):
            return False, e
    if os.path.basename(note) != fields(nls, "instance")[0] + "-submit.md" and not _contract_note(note, fields(nls, "instance")[0]):
        return False, f"note filename {os.path.basename(note)!r} != <instance>-submit.md"
    doc, err = _strict_json(unit_file)
    if err:
        return False, f"unit file strict JSON refused: {err}"
    try:
        unit = doc["unit"]
        scenes = [x for x in unit["scenes"] if isinstance(x, dict) and x.get("id") == scene_id]
        if len(scenes) != 1:
            return False, f"scene {scene_id} found {len(scenes)} times in unit file"
        scene = scenes[0]
        beat_ids = scene["beat_ids"]
        assigned = [b["id"] for b in unit["beats"] if isinstance(b, dict) and b.get("scene_id") == scene_id]
        all_ids = [b.get("id") for b in unit["beats"] if isinstance(b, dict)]
    except Exception as e:
        return False, f"unit file unreadable for scene note: {e}"
    if len(set(all_ids)) != len(all_ids):
        return False, f"duplicate beat records in unit file: {all_ids}"
    if assigned != beat_ids:
        return False, f"beats with scene_id {assigned} != scene beat_ids {beat_ids}"
    if beat_ids_pin:
        pin = [x for x in beat_ids_pin.split(",") if x]
        if beat_ids != pin:
            return False, f"scene beat_ids {beat_ids} != pinned range {pin}"
    bg = scene.get("background")
    if not isinstance(bg, dict) or set(bg) != {"pointer", "visible"}:
        return False, "scene background is not the exact {pointer, visible} shape"
    pointer, visible = bg["pointer"], bg["visible"]
    if not isinstance(pointer, str) or not pointer.strip() or not isinstance(visible, bool):
        return False, "scene background pointer/visible mistyped"
    if (pointer == "void") != (visible is False):
        return False, "void background must carry visible false, registered pointer visible true"
    if fields(nls, "scene")[0] != scene_id:
        return False, "note scene != pinned scene"
    if fields(nls, "range")[0] != ",".join(beat_ids):
        return False, "note range != scene beat_ids in unit file"
    if fields(nls, "background")[0] != pointer:
        return False, "note background != scene background pointer in unit file"
    if e := _result_error(fields(nls, "result")[0]):
        return False, e
    return True, "note scene/range/background equal the unit file, strict known keys, positive result"
def schema_diagnosis(path, head_sha=None, reproduce_cmd=None, fixture=None,
                     expected_refusal=None, catalog=None, run_reproduce=False):
    ls = _note_fields(path)
    if ls is None:
        return False, f"missing {path}"
    # r4: strict known-key format; duplicate keys in heading/table/
    # checkbox/bold/equals/indented/capitalised/quoted/zero-width
    # forms and unknown/status/prose lines sealed before.
    _diag_keys = ("symptom", "reproduce-cmd", "fixture", "expected-refusal",
                  "head-sha", "cause", "smallest-change", "touched",
                  "planted-test", "instance-count", "cost", "verdict")
    if e := _note_strict(ls, _diag_keys, "diagnosis"):
        return False, e
    for key in ("symptom", "reproduce-cmd", "fixture", "expected-refusal",
                "head-sha", "cause", "smallest-change", "touched", "planted-test",
                "instance-count", "cost", "verdict"):
        if e := one(ls, key):
            return False, e
        if fields(ls, key)[0].lower() in ("null", "none", "todo", "tbd", "?", "x") \
                and not (key == "smallest-change" and fields(ls, "verdict")
                         and fields(ls, "verdict")[0] == "no-change"):
            return False, f"{key} is a placeholder"
    for key, want in (("head-sha", head_sha), ("reproduce-cmd", reproduce_cmd),
                      ("fixture", fixture), ("expected-refusal", expected_refusal)):
        if want is not None and fields(ls, key)[0] != want:
            return False, f"{key} {fields(ls, key)[0]!r} != mint pin {want!r}"
    if not re.fullmatch(r"[0-9a-f]{40}", fields(ls, "head-sha")[0]):
        return False, "head-sha is not a full 40-hex commit sha"
    verdict_v = fields(ls, "verdict")[0]
    for key in ("symptom", "cause", "planted-test"):
        if words(fields(ls, key)[0]) < 6:
            return False, f"{key} needs 6+ distinct words of real content"
    sc = fields(ls, "smallest-change")[0]
    if verdict_v == "no-change":
        if sc.strip().lower() not in ("none", "no change"):
            return False, "verdict no-change beside a smallest-change (inconsistent record)"
    elif words(sc) < 6 or re.search(r"(?i)\b(do nothing|no change|leave it|ignore it)\b", sc):
        return False, "smallest-change needs 6+ distinct words naming a real change"
    if re.match(r"(?i)^(not|no|never)\b", fields(ls, "cause")[0]):
        return False, "cause is a negation, not a named cause"
    # r4: reproduction bound to the symptom: the command names the
    # pinned fixture and a checker/type path; the expected refusal
    # carries substance beyond one character (echo R sealed before).
    cmd_v, fx_v, exp_v = (fields(ls, "reproduce-cmd")[0], fields(ls, "fixture")[0],
                          fields(ls, "expected-refusal")[0])
    if fx_v not in cmd_v:
        return False, "reproduce-cmd does not name the pinned fixture"
    if not re.search(r"(?:core/(?:jobs|compartments)/[\w./-]+\.py|job_types/[\w./-]+\.md|"
                     r"[\w./-]*check[\w./-]*\.py)", cmd_v):
        return False, "reproduce-cmd names no checker or type path"
    if len(exp_v) < 8 or words(exp_v) < 2:
        return False, "expected-refusal carries no real substance"
    if fields(ls, "verdict")[0] not in ("schema-change", "type-fix", "no-change"):
        return False, "verdict must be schema-change|type-fix|no-change"
    fx = fields(ls, "fixture")[0]
    if not any(os.path.isfile(c) for c in (fx, fx[6:] if fx.startswith("plans/") else fx)):
        return False, f"fixture {fx!r} does not exist"
    touched_raw = fields(ls, "touched")[0]
    touched = [t.strip() for t in touched_raw.split(",")]
    # r4: duplicate touched, self in touched, trailing comma sealed.
    if not touched or any(not t for t in touched):
        return False, f"touched {touched_raw!r} has an empty entry"
    if len(set(touched)) != len(touched):
        return False, f"touched {touched} carries duplicates"
    if "SCHEMA-DIAGNOSE" in touched:
        return False, "touched names SCHEMA-DIAGNOSE itself"
    if catalog:
        ids = catalog_ids(catalog)
        bad = [t for t in touched if t not in ids]
        if bad:
            return False, f"touched {bad} are not catalog types"
        groups = {ids[t] for t in touched}
        if verdict_v == "schema-change" and "json" not in groups:
            return False, "verdict schema-change touches no json type (schema consumers unnamed)"
        if verdict_v == "type-fix" and not any(t in sc for t in touched):
            return False, "verdict type-fix smallest-change names no touched type"
    if verdict_v == "schema-change" and not re.search(r"(?i)schema|/\w", sc):
        return False, "verdict schema-change smallest-change names no schema or path"
    # r4: counts bounded and canonical; no-change carries zeros,
    # change verdicts positive (999999/999999 and 01/0.1 sealed).
    ic, cost = fields(ls, "instance-count")[0], fields(ls, "cost")[0]
    if not re.fullmatch(r"0|[1-9]\d*", ic) or not re.fullmatch(r"0|[1-9]\d*", cost):
        return False, "instance-count/cost must be canonical integers (cost in minutes)"
    if verdict_v == "no-change":
        if int(ic) != 0 or int(cost) != 0:
            return False, "verdict no-change beside positive instance-count/cost"
    elif not (1 <= int(ic) <= 10000 and 1 <= int(cost) <= 10000):
        return False, "instance-count/cost outside 1..10000 for a change verdict"
    if run_reproduce:
        import subprocess
        try:
            r = subprocess.run(fields(ls, "reproduce-cmd")[0], shell=True,
                               capture_output=True, text=True, timeout=60)
        except Exception as e:
            return False, f"reproduce-cmd could not run: {e}"
        if r.returncode == 0:
            return False, "reproduce-cmd exits 0: symptom not reproduced"
        if fields(ls, "expected-refusal")[0] not in (r.stdout + r.stderr):
            return False, f"reproduce output lacks expected-refusal {fields(ls, 'expected-refusal')[0]!r} (exit {r.returncode})"
    return True, "diagnosis bound to mint pins, fixture/touched/verdict proven"

def schema_note(note, diagnosis):
    nls, dls = _note_fields(note), _note_fields(diagnosis)
    if nls is None or dls is None:
        return False, "missing note or diagnosis file"
    # r4: strict known-key note, pinned filenames, positive result;
    # heading/table/checkbox/zero-width duplicate verdict/diagnosis,
    # FAILED/negated/banana results, status FAILED, extra banana sealed.
    if e := _note_strict(nls, ("instance", "diagnosis", "verdict", "result"),
                         "schema note"):
        return False, e
    for key in ("instance", "diagnosis", "verdict", "result"):
        if e := one(nls, key):
            return False, e
    if os.path.basename(note) != fields(nls, "instance")[0] + "-submit.md" and not _contract_note(note, fields(nls, "instance")[0]):
        return False, f"note filename {os.path.basename(note)!r} != <instance>-submit.md"
    if os.path.basename(fields(nls, "diagnosis")[0]) != fields(nls, "instance")[0] + "-diagnosis.md":
        return False, "note diagnosis path is not <instance>-diagnosis.md"
    if os.path.basename(diagnosis) != fields(nls, "instance")[0] + "-diagnosis.md":
        return False, f"diagnosis filename {os.path.basename(diagnosis)!r} != <instance>-diagnosis.md"
    if e := one(dls, "verdict"):
        return False, e
    if fields(nls, "verdict")[0] != fields(dls, "verdict")[0]:
        return False, f"note verdict {fields(nls, 'verdict')[0]!r} != diagnosis verdict {fields(dls, 'verdict')[0]!r}"
    if e := _result_error(fields(nls, "result")[0]):
        return False, e
    return True, "note verdict equals diagnosis verdict, strict known keys, positive result"
def _strict_fm(text):
    """Front matter as a strict YAML mapping: duplicate keys at any
    level refuse in block, flow and quoted spellings (REV-CUT-CHECK
    r5). Returns (dict, error)."""
    m = re.match(r"^---\n(.*?)\n---", text or "", re.S)
    if not m:
        return None, "no front matter"
    try:
        import yaml
    except Exception as e:
        return None, f"yaml unavailable: {e}"
    dupes = []
    def walk(node):
        if isinstance(node, yaml.MappingNode):
            seen = set()
            for k, v in node.value:
                kv = getattr(k, "value", None)
                # r6: capital/fullwidth/zero-width key variants and YAML
                # merge keys (<<) beside the honest key sealed.
                if kv == "<<":
                    dupes.append("<<merge-key")
                folded = _fold_key_name(kv).replace("-", "_")
                if folded in seen:
                    dupes.append(kv)
                seen.add(folded)
                walk(k); walk(v)
        elif isinstance(node, yaml.SequenceNode):
            for v in node.value:
                walk(v)
    try:
        node = yaml.compose(m.group(1))
        if node is not None:
            walk(node)
        fm = yaml.safe_load(m.group(1)) or {}
    except Exception as e:
        return None, f"front matter unparseable: {e}"
    if dupes:
        return None, f"duplicate front-matter keys {dupes}"
    if not isinstance(fm, dict):
        return None, "front matter is not a mapping"
    return fm, None

def _structured_beats(fm):
    """Beat ids from exactly the structured resolve.beat_ids list the
    type claims (REV-CUT-CHECK r6: beat_ids "not b1, not b2" and
    "missing b1 b2 entirely", top-level beats, resolve.beats and
    scope.beat substitutes all sealed). Returns (ids, error)."""
    res = fm.get("resolve") if isinstance(fm.get("resolve"), dict) else None
    if res is None or "beat_ids" not in res:
        return [], "no structured resolve.beat_ids (substitutes never cover)"
    v = res["beat_ids"]
    toks = []
    if isinstance(v, (list, tuple)):
        for x in v:
            if not isinstance(x, str) or not x.strip():
                return [], f"resolve.beat_ids entry {x!r} is not a beat id string"
            toks.extend(t for t in re.split(r"[,\s]+", x.strip()) if t)
    elif isinstance(v, str):
        toks = [t for t in re.split(r"[,\s]+", v.strip()) if t]
    else:
        return [], f"resolve.beat_ids {v!r} is not a list or csv string"
    bad = [t for t in toks if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", t)
           or t.casefold() in ("not", "no", "never", "missing", "entirely",
                               "without", "none", "absent", "uncovered")]
    if bad or not toks:
        return [], f"resolve.beat_ids {toks} carries non-beat/negated tokens {bad}"
    if len(set(toks)) != len(toks):
        return [], f"resolve.beat_ids {toks} carries duplicates"
    return toks, None

def _producer_ok(instances_dir, iid, unit, beats=None, catalog=None,
                 want_type=None):
    """Reference/PDF producer instance strictly DONE, same unit,
    covering the span (REV-CUT-CHECK r4 pins read by no command; r5:
    SUBMITTED/IN_REVIEW producers, duplicate lifecycle/scope keys in
    block/flow/quoted forms, body-prose scope/beat mentions and an
    ops-type producer all sealed by whole-file regex). Front matter
    parses strictly, exactly one lifecycle DONE, exactly one scope
    with one unit, producer type checked, span coverage from a
    structured field."""
    p = os.path.join(instances_dir or "", f"{iid}.md")
    if not iid or not os.path.isfile(p):
        return f"producer instance {iid!r} not in registry {instances_dir!r}"
    if not str(unit or "").strip():
        return f"producer {iid} unit pin is empty (scope-unit compare skipped)"
    text = open(p, encoding="utf-8", errors="replace").read()
    fm, err = _strict_fm(text)
    if err:
        return f"producer {iid} {err}"
    # r6: exact folded key set over the whole file — capital/fullwidth/
    # zero-width variants of bound keys, merge keys, a second
    # front-matter block or a bound-key line in the body all refuse.
    bound = {"lifecycle", "scope", "type_id", "instance_id", "resolve"}
    def _key_walk(node, where):
        if isinstance(node, dict):
            for k, v in node.items():
                folded = _fold_key_name(k).replace("-", "_")
                if k == "<<" or (folded in bound | {"unit", "beat_ids"}
                                 and str(k) != folded):
                    return (f"producer {iid} {where} key {k!r} is a "
                            "respelling/merge of a bound key")
                if e := _key_walk(v, where):
                    return e
        elif isinstance(node, (list, tuple)):
            for v in node:
                if e := _key_walk(v, where):
                    return e
        return None
    if e := _key_walk(fm, "front-matter"):
        return e
    body = re.split(r"^---\s*$", text, flags=re.M)
    body_text = "\n".join(body[2:]) if len(body) > 2 else ""
    for l in body_text.splitlines():
        m = re.match(r"^\s*(?:[-#>|*]+\s*)?\[?([^\s:=\]]+)\]?\s*[:=]", l)
        if m and _fold_key_name(m.group(1)).replace("-", "_") in bound:
            return (f"producer {iid} body carries bound-key line {l!r} "
                    "(second front-matter/lifecycle in body refused)")
    if fm.get("instance_id") != iid:
        return f"producer {iid} instance_id {fm.get('instance_id')!r} != {iid!r} (missing instance_id refused)"
    if fm.get("lifecycle") != "DONE":
        return (f"producer {iid} lifecycle {fm.get('lifecycle')!r} is not "
                "DONE only (SUBMITTED/IN_REVIEW refuse)")
    ptype = fm.get("type_id")
    if not ptype or not isinstance(ptype, str):
        return f"producer {iid} carries no type_id (producer type unchecked)"
    if want_type and ptype != want_type:
        return f"producer {iid} type {ptype!r} != {want_type!r}"
    if catalog is not None:
        info = catalog.get(ptype) if isinstance(catalog, dict) else None
        group = info.get("group") if isinstance(info, dict) else info
        if group is None:
            return f"producer {iid} type {ptype!r} not in catalog"
        if group in ("review", "ops", "system"):
            return (f"producer {iid} type {ptype} is in catalog group "
                    f"{group}, not a producing type")
        # r6: composite UNIT-JSON and reviewer-lane UNIT-SCORE sealed as
        # reference producers; atomic builder-lane producing type only.
        if isinstance(info, dict) and want_type is None:
            if info.get("kind") != "atomic":
                return (f"producer {iid} type {ptype} is kind "
                        f"{info.get('kind')}, not an atomic producing type")
            if info.get("lane") == "reviewer":
                return (f"producer {iid} type {ptype} is reviewer-lane, "
                        "not a producing type")
    scope = fm.get("scope")
    if not isinstance(scope, dict):
        return f"producer {iid} scope is not a structured mapping"
    if unit and str(scope.get("unit") or "") != str(unit):
        return f"producer {iid} scope.unit {scope.get('unit')!r} != {unit!r}"
    if beats:
        covered, cover_err = _structured_beats(fm)
        if cover_err:
            return f"producer {iid} {cover_err}"
        missing = [b for b in beats if b not in covered]
        if missing:
            return (f"producer {iid} structured beat_ids {covered} do not "
                    f"cover span beats {missing} (prose mentions never cover)")
    return None

def cut_check(path, sha, ref_sha, beats, catalog, score_cap, reviewer, makers,
              live_duration=None, ref_duration=None, reference_producer=None,
              pdf_producer=None, instances_dir=None, unit=None):
    ls = lines(path)
    if ls is None:
        return False, f"missing {path}"
    # r4 strict format: indented verdict/score_cap lines and contradictory
    # prose beside an at-parity verdict were ignored.
    known = re.compile(r"^(sha|reference_sha|reviewer_run|verdict|score_cap): |^beat |^gap: |^wrong_cut: ")
    for l in ls:
        if l.strip() and not known.match(l):
            return False, f"unknown/indented line in verdict file: {l!r}"
    if str(score_cap) != "79":
        return False, f"score_cap {score_cap!r} != type-fixed 79 (below-cut cap rule)"
    for label, v in (("sha", sha), ("reference_sha", ref_sha)):
        if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", str(v or "")):
            return False, f"{label} {v!r} is not a full-length sha (40 or 64 hex)"
    beats = list(beats or [])
    if not 1 <= len(beats) <= 4 or len(set(beats)) != len(beats):
        return False, f"pinned span {beats} is not 1..4 unique beats"
    for label, dur in (("live_duration_s", live_duration), ("ref_duration_s", ref_duration)):
        try:
            if dur is None or float(dur) <= 0:
                return False, f"{label} pin {dur!r} missing or not positive"
        except (TypeError, ValueError):
            return False, f"{label} pin {dur!r} is not a number"
    if reference_producer or pdf_producer or instances_dir:
        for label, iid, cover, want in (
                ("reference_producer", reference_producer, beats, None),
                ("pdf_producer", pdf_producer, None, "UNIT-PDF")):
            if e := _producer_ok(instances_dir, iid, unit, cover,
                                 catalog=catalog, want_type=want):
                return False, f"{label}: {e}"
    for key, want in (("sha", sha), ("reference_sha", ref_sha), ("reviewer_run", reviewer)):
        if e := one(ls, key, want):
            return False, e
    if _norm_id(reviewer) in {_norm_id(m) for m in makers}:
        return False, f"reviewer_run {reviewer} is a maker on this stretch (normalized compare)"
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
        if ts and (ts[0] < 0 or ts[-1] >= float(dur)):
            return False, f"{label} timestamp at/beyond duration {dur}: {ts}"
    below = {b for b, v in seen.items() if v == "below-cut"}
    gaps = {}
    for l in ls:
        if l.startswith("gap:"):
            m = re.fullmatch(r"gap: beat ([A-Za-z0-9._-]+) (.+) fix: ([A-Z][A-Z0-9-]+)", l)
            if not m or words(m.group(2)) < 3:
                return False, f"unparseable gap line (needs beat, 3+ word gap, fix type): {l!r}"
            if m.group(1) in gaps:
                return False, f"duplicate gap for beat {m.group(1)}"
            if re.search(r"(?i)\b(verdict|score_cap|gaps?|status|lifecycle|"
                         r"sha)\s*[:=]|\bFAILED\b", m.group(2)):
                return False, f"gap free text embeds a bound key/FAILED: {l!r}"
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
            if re.search(r"(?i)\b(verdict|score_cap|gaps?|status|lifecycle|"
                         r"sha)\s*[:=]|\bFAILED\b", m.group(2)):
                return False, f"wrong_cut free text embeds a bound key/FAILED: {l!r}"
            wrong.add(m.group(1))
            if seen[m.group(1)] == "below-cut":
                return False, f"beat {m.group(1)} both wrong_cut exception and below-cut"
    if wrong and wrong == set(seen):
        return False, "wrong_cut on every beat excuses the whole span into an uncapped at-parity"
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

def _visual_std(path):
    # r4: duplicate JSON keys (nested, top-level standards) sealed
    # last-wins, lowering the bound bar; duplicate list-form key
    # entries did the same. Strict parser refuses both.
    def no_dupes(pairs):
        out = {}
        for k, val in pairs:
            if k in out:
                raise ValueError(f"duplicate JSON key {k!r} in standards")
            out[k] = val
        return out
    d = json.load(open(path), object_pairs_hook=no_dupes)
    d = d.get("standards", d) if isinstance(d, dict) else {}
    v = d.get("visual") if isinstance(d, dict) else None
    out = {}
    if isinstance(v, dict):
        out.update(v)
    elif isinstance(v, list):
        for x in v:
            if isinstance(x, dict) and x.get("key"):
                if x["key"] in out:
                    raise ValueError(
                        f"duplicate list-form standards key {x['key']!r}")
                out[x["key"]] = x.get("value")
    return out

def frame_proof(path, asset_id, panel_cite, frame_at_s, threshold, panel_min,
                reviewer, maker, catalog, frame=None, ref_still=None, clip_file=None,
                standards=None, producer_kind=None, image_min_std=None,
                producer_instance=None, instances_dir=None, registry=None,
                plan=None, unit=None):
    ls = lines(path)
    if ls is None:
        return False, f"missing {path}"
    # r4: proof was not strict-format — heading/table/checkbox/bold/
    # blockquote/equals/quoted/indented/hyphenated duplicate bound keys,
    # status FAILED, extra banana/winner keys and FAILED prose sealed
    # beside verdict pass. Exact known key set, column-0 only.
    for l in ls:
        if l.strip() and not re.match(
                r"^(asset_id|panel_cite|panel_score|threshold|ssim|"
                r"reviewer_run|maker_run|frame_at_s|clip_sha|ref_sha|"
                r"extract_cmd|verdict): \S.*$|^defect: \S.*$", l):
            return False, f"unknown/indented/contradictory proof line: {l!r}"
    for key, want in (("asset_id", asset_id), ("panel_cite", panel_cite),
                      ("reviewer_run", reviewer), ("maker_run", maker)):
        if e := one(ls, key, want):
            return False, e
    if _norm_id(reviewer) == _norm_id(maker):
        return False, "reviewer_run equals maker_run (normalized compare)"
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
    # r5: frame_at_s -1 with -ss -1 sealed (ssim --at -1 measured a
    # frame outside the clip). Negative frame time refuses outright.
    try:
        pin_at = float(frame_at_s)
    except (TypeError, ValueError):
        return False, f"frame_at_s pin {frame_at_s!r} is not numeric"
    if at < 0 or pin_at < 0:
        return False, f"frame_at_s {at} / pin {pin_at} is negative (outside the clip)"
    if abs(at - pin_at) > 1e-9:
        return False, f"frame_at_s {at} != pinned {frame_at_s}"
    if abs(thr - float(threshold)) > 1e-9:
        return False, f"threshold {thr} != pinned {threshold}"
    # r3 zero-bar plant: threshold 0 / panel_min 0 sealed a pass. Sane ranges
    # always; standards file binding when given (type always passes it).
    if not 0 < thr <= 1:
        return False, f"threshold {thr} outside sane range (0,1]"
    if not 0 < float(panel_min) <= 10:
        return False, f"panel_min {panel_min} outside sane range (0,10]"
    if image_min_std is not None and not float(image_min_std) > 0:
        return False, f"image_min_std {image_min_std} is not positive (zero min-std passes a black frame)"
    if standards is not None:
        try:
            vs = _visual_std(standards)
        except Exception as e:
            return False, f"standards unreadable: {e}"
        for key, pin in (("render_ref_min_ssim", thr),
                         ("panel_min_score", float(panel_min)),
                         ("image_min_std", None if image_min_std is None else float(image_min_std))):
            if pin is None:
                continue
            if vs.get(key) is None:
                return False, f"standard_missing: visual {key} absent — job must STOP"
            if isinstance(vs[key], bool) or not isinstance(vs[key], (int, float)):
                return False, f"visual {key} standard {vs[key]!r} is not a number (boolean refused, r4)"
            if abs(float(vs[key]) - pin) > 1e-9:
                return False, f"{key} pin {pin} != standards.visual.{key} {vs[key]}"
    for key in ("clip_sha", "ref_sha"):
        if not re.fullmatch(r"[0-9a-f]{64}", fields(ls, key)[0]):
            return False, f"{key} is not a full 64-hex sha256"
    if words(fields(ls, "extract_cmd")[0]) < 3:
        return False, "extract_cmd does not record the extraction command"
    if clip_file is not None:
        # Noema r2: extract_cmd 'banana split sundae' passed. r3: an echo
        # command naming the tokens passed too — parse as extraction argv.
        try:
            toks = shlex.split(fields(ls, "extract_cmd")[0])
        except ValueError:
            return False, "extract_cmd is not parseable argv"
        kind = producer_kind or "clip"
        if kind not in ("clip", "still"):
            return False, f"producer_kind {kind!r} not clip|still"
        # r5: the reference still re-entered as a filter input
        # (-vf movie=ref, -filter_complex movie=ref overlay,
        # -filter_complex_script), an extra output before frame_file
        # and /tmp/evil/ffmpeg as argv0 all sealed. Exact allowlisted
        # argv only: bare ffmpeg/cp on PATH, -ss/-i/-frames:v/-y in
        # extraction positions, frame_file the sole output token.
        if ref_still is not None and any(ref_still in t for t in toks):
            return False, "extract_cmd names the reference still (filter input refused)"
        if any("movie=" in t or "filter" in t for t in toks):
            return False, "extract_cmd carries a filter input (exact argv refused)"
        if toks and toks[0] == "cp":
            if kind != "still":
                return False, "cp extract_cmd for producer_kind clip refused"
            if len(toks) != 3 or toks[1] != clip_file or \
                    (frame is not None and toks[2] != frame):
                return False, "still cp extract_cmd is not exactly cp <still> <frame_file>"
        elif toks and toks[0] == "ffmpeg":
            rest, seen = toks[1:], set()
            if not rest:
                return False, "extract_cmd ffmpeg carries no extraction argv"
            out, i = rest[-1], 0
            if frame is not None and out != frame:
                return False, f"extract_cmd output token {out!r} != frame_file {frame}"
            body = rest[:-1]
            while i < len(body):
                t = body[i]
                if t == "-y":
                    seen.add("y"); i += 1
                elif t in ("-ss", "-i", "-frames:v", "-vframes") and t not in seen \
                        and i + 1 < len(body):
                    seen.add(t)
                    val = body[i + 1]
                    if t == "-i" and val != clip_file:
                        return False, f"extract_cmd -i does not name clip_file {clip_file}"
                    if t == "-ss":
                        try:
                            if abs(float(val) - pin_at) > 1e-9 or float(val) < 0:
                                return False, f"extract_cmd -ss {val} != frame_at_s {frame_at_s}"
                        except ValueError:
                            return False, f"extract_cmd -ss {val!r} is not numeric"
                    if t in ("-frames:v", "-vframes") and val != "1":
                        return False, "extract_cmd frames count is not exactly 1"
                    i += 2
                else:
                    return False, (f"extract_cmd token {t!r} is outside the exact "
                                   "extraction argv allowlist (filter/extra-output refused)")
            if "-i" not in seen:
                return False, "extract_cmd carries no -i clip_file input"
            if kind == "clip" and "-ss" not in seen:
                return False, "clip extract_cmd carries no -ss frame_at_s"
            if kind == "still" and pin_at != 0:
                return False, f"producer_kind still with frame_at_s {frame_at_s} != 0"
        else:
            return False, (f"extract_cmd argv[0] {toks[:1]} is not bare ffmpeg/cp "
                           "on PATH (path argv0 refused)")
    # r3: proof/frame filename clip_sha12 segment bound to recorded clip_sha
    clip_sha = fields(ls, "clip_sha")[0]
    # r4: non-prefixed names (banana.md/png) skipped the sha12 check and
    # sha12 buried as a substring sealed. Exact patterns, sha12 as its
    # own segment, refused otherwise — never skipped.
    for label, pth, pat in (
            ("proof", path, rf"frame_proof_{re.escape(str(asset_id))}_{clip_sha[:12]}\.md"),
            ("frame", frame, rf"frame_{re.escape(str(asset_id))}_{clip_sha[:12]}\.png")):
        if pth and not re.fullmatch(pat, os.path.basename(pth)):
            return False, (f"{label} filename {os.path.basename(pth)} does not match "
                           f"the exact {label} pattern with clip_sha12 "
                           f"{clip_sha[:12]} as its own segment")
    # r5: no deliverable read the producer instance, asset registry
    # or plan row — the honest proof sealed with no producer instance
    # file in existence. When the type pins them (it always does),
    # all three bind: producer DONE of the kind's producing type in
    # this unit with maker_run equal to the pin, registry entries
    # registered for clip and reference still at the recorded shas
    # naming that producer, plan row id/cite/producer equal to pins.
    if producer_instance is not None or registry is not None or plan is not None:
        if not (producer_instance and instances_dir and registry and plan and unit):
            return False, "producer/registry/plan/unit pins incomplete (binding never skipped)"
        want_type = ("VID-BLENDER-RENDER" if (producer_kind or "clip") == "clip"
                     else "BL-STILL")
        if e := _producer_ok(instances_dir, producer_instance, unit,
                             catalog=catalog, want_type=want_type):
            return False, f"producer binding: {e}"
        pfm, _e = _strict_fm(open(os.path.join(
            instances_dir, f"{producer_instance}.md"), encoding="utf-8").read())
        if str((pfm or {}).get("maker_run") or "") != str(maker):
            return False, (f"producer maker_run {(pfm or {}).get('maker_run')!r} "
                           f"!= pinned maker_run {maker!r}")
        reg, err = _strict_json(registry)
        if err or not isinstance(reg, dict) or not isinstance(reg.get("entries"), list):
            return False, f"asset registry unreadable/not entries-shaped: {err or registry}"
        for label, want_id, want_path, want_sha in (
                ("clip", str(asset_id), clip_file, fields(ls, "clip_sha")[0]),
                ("reference still", None, ref_still, fields(ls, "ref_sha")[0])):
            hits = [e for e in reg["entries"] if isinstance(e, dict) and
                    (e.get("id") == want_id if want_id else e.get("asset_path") == want_path)]
            if len(hits) != 1:
                return False, f"registry {label} entry found {len(hits)} times (exactly one required)"
            e0 = hits[0]
            if e0.get("status") != "registered" or e0.get("asset_path") != want_path \
                    or e0.get("asset_sha256") != want_sha:
                return False, (f"registry {label} entry not registered at pinned "
                               f"path/sha: {e0.get('status')!r} {e0.get('asset_path')!r}")
            if label == "clip" and e0.get("producer_instance") != producer_instance:
                return False, (f"registry clip producer_instance "
                               f"{e0.get('producer_instance')!r} != {producer_instance!r}")
        pl, err = _strict_json(plan)
        if err or not isinstance(pl, dict) or not isinstance(pl.get("assets"), list):
            return False, f"asset plan unreadable/not assets-shaped: {err or plan}"
        if str(pl.get("unit") or "") != str(unit):
            return False, f"plan unit {pl.get('unit')!r} != pinned unit {unit!r}"
        rows = [r for r in pl["assets"] if isinstance(r, dict)
                and r.get("id") == str(asset_id)]
        if len(rows) != 1:
            return False, f"plan row {asset_id!r} found {len(rows)} times (exactly one required)"
        if rows[0].get("cite") != panel_cite or rows[0].get("producer") != want_type:
            return False, (f"plan row cite/producer {rows[0].get('cite')!r}/"
                           f"{rows[0].get('producer')!r} != {panel_cite!r}/{want_type!r}")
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

def _fm(text):
    m = re.match(r"^---\n(.*?)\n---", text or "", re.S)
    if not m: return {}
    try:
        import yaml
        return yaml.safe_load(m.group(1)) or {}
    except Exception:
        return {}


def row_verdict(path, reviewed, submitted_sha, count, reviewer, maker, catalog,
                expected_checks=None, instance_file=None, type_file=None):
    ls = lines(path)
    if ls is None:
        return False, f"missing {path}"
    # r5: strict known-key verdict file + pinned filename; heading/
    # table/checkbox/bold/blockquote/equals/quoted/indented/capitalised
    # duplicate verdict/defect/check/pin lines, extra banana/winner,
    # status FAILED and FAILED prose sealed beside verdict effective.
    if os.path.basename(path) != f"{reviewed}-verdict.md":
        return False, f"verdict filename {os.path.basename(path)!r} != {reviewed}-verdict.md"
    if e := _strict_lines(ls, (
            r"reviewed_instance: \S.*", r"submitted_sha: \S.*",
            r"reviewer_run: \S.*", r"maker_run: \S.*", r"verdict: \S.*",
            r"check \d+: exit \d+ cmd: .+",
            r"defect: .+ fix: [A-Z][A-Z0-9-]+"), "verdict file"):
        return False, e
    for key, want in (("reviewed_instance", reviewed), ("submitted_sha", submitted_sha),
                      ("reviewer_run", reviewer), ("maker_run", maker)):
        if e := one(ls, key, want):
            return False, e
    if _norm_id(reviewer) == _norm_id(maker):
        return False, "reviewer_run equals reviewed maker_run normalized (non-maker violated)"
    if not re.fullmatch(r"[0-9a-f]{40}", submitted_sha or "") or set(submitted_sha) == {"0"}:
        return False, f"submitted_sha {submitted_sha!r} is not full 40-hex"
    try:
        count = int(count)
    except (TypeError, ValueError):
        return False, f"deliverable-count {count!r} is not an integer"
    if not 1 <= count <= 6:
        return False, f"deliverable-count {count} outside 1..6 (zero checks or over-cap review refuses)"
    if instance_file is not None:
        ils = lines(instance_file)
        if ils is None:
            return False, f"reviewed instance file {instance_file} missing (ghost instance refused)"
        ifm, _err = _strict_fm("\n".join(ils))
        if _err:
            return False, f"reviewed instance {_err} (duplicate keys refuse)"
        if ifm.get("instance_id") != reviewed:
            return False, f"instance file id {ifm.get('instance_id')!r} != reviewed {reviewed!r}"
        if str(ifm.get("lifecycle") or "") not in ("SUBMITTED", "DONE-unreviewed"):
            return False, f"reviewed instance lifecycle {ifm.get('lifecycle')!r} not SUBMITTED/DONE-unreviewed"
        if str(ifm.get("maker_run") or "") != maker:
            return False, f"instance maker_run {ifm.get('maker_run')!r} != pinned maker_run {maker!r} (invented maker refused)"
        # r5: submitted_sha binds to the instance record when the
        # instance carries a seal sha; all-zero already refused above.
        for _k in ("submitted_sha", "seal_sha", "head_sha"):
            if ifm.get(_k) and str(ifm[_k]) != submitted_sha:
                return False, f"instance {_k} {ifm[_k]!r} != pinned submitted_sha"
        ideliv = ifm.get("deliverables")
        if not isinstance(ideliv, list) or len(ideliv) != count:
            return False, f"instance deliverable count {len(ideliv) if isinstance(ideliv, list) else ideliv!r} != pinned count {count}"
        if not all(isinstance(d, dict) and isinstance(d.get("check"), str)
                   and d["check"].strip() for d in ideliv):
            return False, "instance deliverables are not records carrying check commands"
    type_checks = None
    if type_file is not None:
        tls = lines(type_file)
        if tls is None:
            return False, f"reviewed type file {type_file} missing"
        tfm, _err = _strict_fm("\n".join(tls))
        if _err:
            return False, f"reviewed type {_err} (duplicate keys refuse)"
        if instance_file is not None and tfm.get("type_id") != ifm.get("type_id"):
            return False, "type file type_id != reviewed instance type_id"
        tdeliv = tfm.get("deliverables")
        if not isinstance(tdeliv, list) or len(tdeliv) != count:
            return False, f"type deliverable count {len(tdeliv) if isinstance(tdeliv, list) else tdeliv!r} != pinned count {count}"
        type_checks = [str(d.get("check") or "") for d in tdeliv if isinstance(d, dict)]
        if len(type_checks) != count or not all(type_checks):
            return False, "type deliverables carry no check commands"
    if e := one(ls, "verdict"):
        return False, e
    verdict = fields(ls, "verdict")[0]
    if verdict not in ("effective", "not-effective"):
        return False, f"verdict {verdict!r} not effective|not-effective"
    exits, cmds = {}, {}
    for l in ls:
        if l[:1].isspace() and l.strip().startswith(("check ", "defect:")):
            return False, f"indented check/defect line refused (unparseable lines never ignored): {l!r}"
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
        if len(set(want)) != len(want):
            return False, "expected-checks lines are not distinct (duplicate command counted twice)"
        if type_checks is not None:
            # r5: token values bind to the reviewed pins, never any
            # non-space token: WRONG-999 instance, another unit file,
            # a semicolon payload and --help sealed before. The
            # expected line must equal the reviewed instance's own
            # resolved deliverable check, and each token value must
            # join its pin (instance/sha/numeric) with no shell
            # metacharacters or leading dash.
            inst_checks = None
            if instance_file is not None:
                inst_checks = [d["check"].strip() for d in ideliv]
            for i, (got, tmpl) in enumerate(zip(want, type_checks), 1):
                if inst_checks is not None and got != inst_checks[i - 1]:
                    return False, (f"expected-checks line {i} != reviewed instance "
                                   "deliverable check (token values unbound)")
                names = re.findall(r"<([^>]+)>", tmpl)
                rx = "^" + "(.+?)".join(re.escape(p) for p in re.split(r"<[^>]+>", tmpl)) + "$"
                m = re.fullmatch(rx, got)
                if not m:
                    return False, f"expected-checks line {i} != reviewed type deliverable check (tokens resolved)"
                for name, val in zip(names, m.groups()):
                    val = val.strip().strip("'\"")
                    if not val or re.search(r"[;|&$`\\<>\n]", val) or val.startswith("-"):
                        return False, f"expected-checks line {i} token <{name}> value {val!r} is not a bound pin value"
                    if "instance" in name and val != reviewed:
                        return False, f"expected-checks line {i} token <{name}> {val!r} != reviewed instance {reviewed!r}"
                    if name.endswith("_sha") or name == "sha":
                        if not re.fullmatch(r"[0-9a-f]{40}", val) or set(val) == {"0"}:
                            return False, f"expected-checks line {i} token <{name}> {val!r} is not a bound sha"
                    if re.search(r"(count|index|_n|num|minutes|seconds|_s$|_px$)", name) \
                            and not re.fullmatch(r"\d+(\.\d+)?", val):
                        return False, f"expected-checks line {i} token <{name}> {val!r} is not numeric"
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
            if e := fix_ok(m.group(2), catalog, "REV-ROW", forbid_groups=("review", "ops", "tldr")):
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
        if len(defects) < len(failing):
            return False, f"verdict not-effective with {len(defects)} defect(s) for {len(failing)} failing check(s) (one defect per failure)"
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
                         ("review", "REV-ROW"), ("review", "REV-SAMPLE"),
                         ("ops", "OPS-TLDR"), ("system", "SYS-LENS"), ("tldr", "TLDR-NOEMA"),
                         ("asset", "VID-EDIT"), ("pdf", "UNIT-PDF")):
            os.makedirs(os.path.join(cat, grp), exist_ok=True)
            open(os.path.join(cat, grp, tid + ".md"), "w").write("x")
        catalog = catalog_ids(cat)
        def w(name, text):
            p = os.path.join(d, name); open(p, "w").write(text); return p
        # --- cut-check: Noema r1 fakes ---
        SHA40, REF40 = "a" * 40, "b" * 40
        head = f"sha: {SHA40}\nreference_sha: {REF40}\nreviewer_run: run-r\n"
        beats = ("beat b1: at-parity live_at_s: 1 ref_at_s: 2\n"
                 "beat b2: below-cut live_at_s: 3 ref_at_s: 4\n")
        gap = "gap: beat b2 camera flat no depth fix: VID-BLENDER-RENDER\n"
        args = dict(sha=SHA40, ref_sha=REF40, beats=["b1", "b2"],
                    catalog=catalog, score_cap=79, reviewer="run-r", makers=["run-m"],
                    live_duration=10, ref_duration=10)
        good = w("cut.md", head + "verdict: below-cut\nscore_cap: 79\n" + beats + gap)
        t(cut_check(good, **args)[0], "cut: honest below-cut accepted")
        t(not cut_check(w("c1.md", head + "verdict: at-parity\n" + beats + gap), **args)[0],
          "cut: at-parity beside below-cut beat refused (Noema r1)")
        t(not cut_check(w("c2.md", head.replace(SHA40, "abcXYZ") +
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
        note = w("cut-note.md", "verdict: below-cut\ngaps: 1\nscore_cap: 79\n")
        t(cut_note(note, good)[0], "cut-note: honest note accepted")
        t(not cut_note(w("cn1.md", "verdict: at-parity\ngaps: 99\n"), good)[0],
          "cut-note: contradicting note refused (Noema r2)")
        # --- cut-check: Noema r4 fakes ---
        t(not cut_check(good, **{**args, "score_cap": 100})[0],
          "cut: score_cap 100 refused, cap is type-fixed 79 (r4)")
        t(not cut_check(good, **{**args, "sha": "abc", "ref_sha": "def"})[0],
          "cut: short sha/reference_sha refused (r4)")
        t(not cut_check(w("c13.md", head + "verdict: at-parity\n"), **{**args, "beats": []})[0],
          "cut: empty span refused (r4)")
        five = "".join(f"beat b{i}: at-parity live_at_s: {i} ref_at_s: {i}\n" for i in range(1, 6))
        t(not cut_check(w("c14.md", head + "verdict: at-parity\n" + five),
                        **{**args, "beats": [f"b{i}" for i in range(1, 6)]})[0],
          "cut: five-beat span refused (r4)")
        t(not cut_check(good, **{**args, "live_duration": None})[0],
          "cut: omitted duration pin refused (r4)")
        t(not cut_check(w("c15.md", head + "verdict: at-parity\n" +
                          beats.replace("below-cut", "at-parity").replace("live_at_s: 3", "live_at_s: 10")), **args)[0],
          "cut: timestamp at duration refused (r4)")
        wc_all = ("wrong_cut: beat b1 cite: banana potato zebra\n"
                  "wrong_cut: beat b2 cite: banana potato zebra\n")
        t(not cut_check(w("c16.md", head + "verdict: at-parity\n" +
                          beats.replace("below-cut", "at-parity") + wc_all), **args)[0],
          "cut: wrong_cut on every beat refused (r4)")
        for grp, tid, kind, lane in (("json", "JSON-VISUAL-UNIT", "composite", "builder"),
                                     ("json", "UNIT-SCORE", "atomic", "reviewer")):
            open(os.path.join(cat, grp, tid + ".md"), "w").write(
                f"---\ntype_id: {tid}\nkind: {kind}\ndefault_lane: {lane}\n---\n")
        meta = catalog_meta(cat)
        for fix in ("JSON-VISUAL-UNIT", "UNIT-SCORE"):
            t(not cut_check(w("c17.md", head + "verdict: below-cut\nscore_cap: 79\n" + beats +
                              gap.replace("VID-BLENDER-RENDER", fix)),
                            **{**args, "catalog": meta})[0],
              f"cut: gap fix {fix} refused, not atomic producing (r4)")
        t(not cut_check(good, **{**args, "reviewer": "RUN-M"})[0],
          "cut: maker compare normalized case (r4)")
        t(not cut_check(w("c18.md", head + "verdict: at-parity\n  score_cap: 100\n" +
                          "every beat is far below the cut\n" +
                          beats.replace("below-cut", "at-parity")), **args)[0],
          "cut: indented/contradictory extra lines refused (r4)")
        # producer pins verified against the registry
        reg = os.path.join(d, "instances"); os.makedirs(reg, exist_ok=True)
        for iid, life, extra in (("REF-1", "DONE", "beats b1 b2"), ("PDF-1", "DONE", "approved"),
                                 ("REF-2", "RUNNING", "beats b1 b2")):
            ptype = "UNIT-PDF" if iid.startswith("PDF") else "VID-EDIT"
            beats_fm = 'resolve: {beat_ids: "b1,b2"}\n' if iid.startswith("REF") else ""
            open(os.path.join(reg, iid + ".md"), "w").write(
                f"---\ninstance_id: {iid}\ntype_id: {ptype}\nlifecycle: {life}\n"
                f"scope: {{unit: unit-07}}\n{beats_fm}---\n{extra}\n")
        pargs = {**args, "reference_producer": "REF-1", "pdf_producer": "PDF-1",
                 "instances_dir": reg, "unit": "unit-07"}
        t(cut_check(good, **pargs)[0], "cut: DONE producers covering span accepted (r4)")
        t(not cut_check(good, **{**pargs, "reference_producer": "REF-2"})[0],
          "cut: unsealed reference producer refused (r4)")
        t(not cut_check(good, **{**pargs, "pdf_producer": "NOPE-1"})[0],
          "cut: missing pdf producer refused (r4)")
        t(not cut_note(w("cn2.md", "verdict: below-cut\ngaps: 1\n  score_cap: 100\n"
                                   "verdict2: at-parity\nresult: banana potato zebra\n"), good)[0],
          "cut-note: indented score_cap + verdict2 refused (r4)")
        t(not cut_note(w("cn3.md", "verdict: below-cut\ngaps: 1\nscore_cap: 100\n"), good)[0],
          "cut-note: score_cap mismatch refused (r4)")
        t(cut_note(w("cn4.md", "verdict: below-cut\ngaps: 1\nscore_cap: 79\n"
                               "result: cut checked gaps named done\n"), good)[0],
          "cut-note: bound score_cap accepted (r4)")
        # --- cut-check: Noema r5 fakes ---
        t(not cut_check(good, **{**args, "reviewer": "run-m\u200b"})[0],
          "cut: maker compare strips zero-width (r5)")
        for res in ("FAILED nothing checked at all",
                    "not checked not compared not done",
                    "banana orange grape"):
            t(not cut_note(w("cn5.md", "verdict: below-cut\ngaps: 1\n"
                                       "score_cap: 79\n"
                                       f"result: {res}\n"), good)[0],
              f"cut-note: result {res!r} refused (r5)")
        def producer(iid, fm_text, body=""):
            open(os.path.join(reg, iid + ".md"), "w").write(
                f"---\n{fm_text}---\n{body}")
            return {**pargs, "reference_producer": iid}
        ref_fm = ('instance_id: {iid}\ntype_id: VID-EDIT\nlifecycle: DONE\n'
                  'scope: {{unit: unit-07}}\nresolve: {{beat_ids: "b1,b2"}}\n')
        for iid, fm_text, body, label in (
                ("REF-SUB", ref_fm.replace("DONE", "SUBMITTED"), "", "SUBMITTED producer"),
                ("REF-INR", ref_fm.replace("DONE", "IN_REVIEW"), "", "IN_REVIEW producer"),
                ("REF-DUP", ref_fm + "lifecycle: CANCELLED\n", "", "duplicate lifecycle"),
                ("REF-DUPQ", ref_fm + '"lifecycle": CANCELLED\n', "", "quoted duplicate lifecycle"),
                ("REF-DUPS", ref_fm + "scope: {unit: unit-08}\n", "", "duplicate scope"),
                ("REF-DUPU", ref_fm.replace("{unit: unit-07}",
                                            "{unit: unit-07, unit: unit-08}"),
                 "", "flow duplicate unit"),
                ("REF-OPS", ref_fm.replace("VID-EDIT", "OPS-COMMS")
                 .replace('resolve: {{beat_ids: "b1,b2"}}\n', ""),
                 "does NOT cover b1 or b2\n", "ops producer prose non-cover"),
                ("REF-PROSE", ref_fm.replace('resolve: {{beat_ids: "b1,b2"}}\n', ""),
                 "scope unit-07 beats b1 b2 covered\n", "prose-only coverage"),
                ("REF-BODYDUP", ref_fm, "lifecycle: CANCELLED\n", "body lifecycle line")):
            pp = producer(iid, fm_text.replace("{iid}", iid).replace("{{","{").replace("}}","}"), body)
            if label is None:
                t(cut_check(good, **pp)[0],
                  "cut: honest producer accepted")
            else:
                t(not cut_check(good, **pp)[0],
                  f"cut: {label} refused (r5)")
        # pdf producer wrong type
        open(os.path.join(reg, "PDF-2.md"), "w").write(
            "---\ninstance_id: PDF-2\ntype_id: VID-EDIT\nlifecycle: DONE\n"
            "scope: {unit: unit-07}\n---\n")
        t(not cut_check(good, **{**pargs, "pdf_producer": "PDF-2"})[0],
          "cut: pdf producer not UNIT-PDF refused (r5)")
        # --- cut-check: Noema r6 fakes ---
        meta2 = catalog_meta(cat)
        # catalog fixtures: VID-EDIT atomic builder, UNIT-JSON composite,
        # UNIT-SCORE reviewer-lane, UNIT-PDF atomic builder
        for grp, tid, kind, lane in (("asset","VID-EDIT","atomic","builder"),
                                     ("json","UNIT-JSON","composite","builder"),
                                     ("pdf","UNIT-PDF","atomic","builder")):
            open(os.path.join(cat, grp, tid + ".md"), "w").write(
                f"---\ntype_id: {tid}\nkind: {kind}\ndefault_lane: {lane}\n---\n")
        meta2 = catalog_meta(cat)
        pargs2 = {**pargs, "catalog": meta2}
        t(cut_check(good, **pargs2)[0], "cut r6: honest producers accepted (meta catalog)")
        base_fm = ('instance_id: {iid}\ntype_id: VID-EDIT\nlifecycle: DONE\n'
                   'scope: {unit: unit-07}\nresolve: {beat_ids: "b1,b2"}\n')
        for iid, fm_text, body, label in (
                ("REF-CAP", base_fm + "Lifecycle: CANCELLED\n", "", "capital Lifecycle"),
                ("REF-FW", base_fm + "\uff4cifecycle: CANCELLED\n", "", "fullwidth lifecycle key"),
                ("REF-ZW", base_fm + "life\u200bcycle: CANCELLED\n", "", "zero-width lifecycle key"),
                ("REF-CAPS", base_fm + "Scope: {unit: unit-08}\n", "", "capital Scope unit 2"),
                ("REF-CAPT", base_fm.replace("type_id: VID-EDIT", "type_id: VID-EDIT\nType_Id: OPS-COMMS"), "", "Type_Id OPS-COMMS"),
                ("REF-MERGE", base_fm + "<<: {lifecycle: CANCELLED}\n", "", "merge-key lifecycle"),
                ("REF-MERGES", base_fm + "<<: {scope: {unit: unit-08}}\n", "", "merge-key scope"),
                ("REF-SECOND", base_fm, "---\nlifecycle: CANCELLED\n---\n", "second front-matter block"),
                ("REF-NOID", base_fm.replace("instance_id: {iid}\n", ""), "", "missing instance_id"),
                ("REF-NEG", base_fm.replace('"b1,b2"', '"not b1, not b2"'), "", "negated beat_ids"),
                ("REF-MISS", base_fm.replace('"b1,b2"', '"missing b1 b2 entirely"'), "", "missing-word beat_ids"),
                ("REF-TOPB", base_fm.replace('resolve: {beat_ids: "b1,b2"}\n', 'beats: "b1,b2"\n'), "", "top-level beats substitute"),
                ("REF-RESB", base_fm.replace("beat_ids", "beats"), "", "resolve.beats substitute"),
                ("REF-SCOPEB", base_fm.replace('resolve: {beat_ids: "b1,b2"}\n', "").replace("{unit: unit-07}", "{unit: unit-07, beat: b1}"), "", "scope.beat substitute"),
                ("REF-COMP", base_fm.replace("VID-EDIT", "UNIT-JSON"), "", "composite reference producer"),
                ("REF-REVL", base_fm.replace("VID-EDIT", "UNIT-SCORE"), "", "reviewer-lane reference producer")):
            pp = producer(iid, fm_text.replace("{iid}", iid), body)
            t(not cut_check(good, **{**pp, "catalog": meta2})[0],
              f"cut r6: {label} refused")
        t(not cut_check(good, **{**pargs2, "unit": ""})[0],
          "cut r6: empty unit pin refused")
        for who in ("\uff52un-m", "run\u2013m", "run_m", "run-\u043c", "ru\u0301n-m"):
            t(not cut_check(good, **{**args, "reviewer": who})[0],
              f"cut r6: reviewer {who!r} is maker folded")
        t(not cut_check(w("c19.md", head + "verdict: below-cut\nscore_cap: 79\n" + beats +
                          "gap: beat b2 verdict: at-parity score_cap: 100 status FAILED fix: VID-BLENDER-RENDER\n"),
                        **args)[0],
          "cut r6: gap embedding bound keys/FAILED refused")
        for res in ("not in any way checked compared done",
                    "hardly checked compared done",
                    "wasn\u2019t checked compared done",
                    "rejected killed cancelled but checked done",
                    "verdict: at-parity gaps: 0 score_cap: 100 checked done"):
            t(not cut_note(w("cn6.md", "verdict: below-cut\ngaps: 1\n"
                                       "score_cap: 79\n"
                                       f"result: {res}\n"), good)[0],
              f"cut-note r6: result {res!r} refused")
        t(cut_note(w("cn7.md", "verdict: below-cut\ngaps: 1\nscore_cap: 79\n"
                               "result: cut checked gaps named done\n"), good)[0],
          "cut-note r6: honest result accepted")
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
        t(frame_proof(w(f"frame_proof_a1_{'a'*12}.md", fhead + "ssim: 0.9\nverdict: pass\n"), **fargs)[0],
          "frame: honest pass accepted")
        t(not frame_proof(w(f"frame_proof_a1_{'a'*12}.md", fhead + "ssim: 999\nverdict: pass\n"), **fargs)[0],
          "frame: ssim 999 pass refused (Noema r1)")
        t(not frame_proof(w(f"frame_proof_a1_{'a'*12}.md", fhead + "ssim: 0.01\nverdict: pass\n"), **fargs)[0],
          "frame: ssim 0.01 pass refused (Noema r1)")
        t(frame_proof(w(f"frame_proof_a1_{'a'*12}.md", fhead + "ssim: 0.01\nverdict: change\n"
                        "defect: camera wrong side entirely fix: BL-LIGHT-CAMERA\n"), **fargs)[0],
          "frame: honest change with catalog fix accepted")
        t(not frame_proof(w(f"frame_proof_a1_{'a'*12}.md", fhead + "ssim: 0.01\nverdict: change\n"
                            "defect: camera wrong side entirely fix: FAKE-TYPE\n"), **fargs)[0],
          "frame: defect fix FAKE-TYPE refused")
        t(not frame_proof(w(f"frame_proof_a1_{'a'*12}.md", fhead.replace("panel_cite: p3.2\n", "") +
                            "ssim: 0.9\nverdict: pass\n"), **fargs)[0],
          "frame: proof without panel cite refused")
        # --- frame-proof: Noema r2 fakes ---
        t(not frame_proof(w(f"frame_proof_a1_{'a'*12}.md", fhead + "ssim: 0.01\nverdict: change\n"
                            "defect: camera wrong side entirely fix: OPS-COMMS\n"), **fargs)[0],
          "frame: defect fix OPS-COMMS refused (Noema r2)")
        frame_png = os.path.join(d, f"frame_a1_{'a'*12}.png"); ref_png = os.path.join(d, "ref.png")
        clip = os.path.join(d, "clip.mp4"); open(clip, "wb").write(b"junk")
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                        "gradients=s=320x180:c0=red:c1=blue", "-frames:v", "1",
                        "-y", frame_png], check=True)
        open(ref_png, "wb").write(open(frame_png, "rb").read())
        fhead2 = fhead.replace(
            "extract_cmd: ffmpeg -ss 2.5 -i clip -frames:v 1 frame.png",
            f"extract_cmd: ffmpeg -ss 2.5 -i {clip} -frames:v 1 {frame_png}")
        f2 = {**fargs, "frame": frame_png, "ref_still": ref_png, "clip_file": clip}
        os.makedirs(os.path.join(d, "proofdir"), exist_ok=True)
        proof = w(f"proofdir/frame_proof_a1_{'a'*12}.md", fhead2 + "ssim: 1.0\nverdict: pass\n")
        t(frame_proof(proof, **f2)[0],
          "frame: recorded ssim equals measured, extract tokens named, accepted")
        t(not frame_proof(w(f"frame_proof_a1_{'a'*12}.md", fhead2 + "ssim: 0.01\nverdict: change\n"
                            "defect: camera wrong side entirely fix: BL-LIGHT-CAMERA\n"),
                          **f2)[0],
          "frame: recorded ssim 0.01 vs measured 1.0 refused (Noema r2)")
        t(not frame_proof(w(f"frame_proof_a1_{'a'*12}.md", fhead2.replace(
                            f"ffmpeg -ss 2.5 -i {clip} -frames:v 1 {frame_png}",
                            "banana split sundae") + "ssim: 1.0\nverdict: pass\n"), **f2)[0],
          "frame: extract_cmd banana split sundae refused (Noema r2)")
        fnote = w("frame-note.md", "verdict: pass\nssim: 1.0\n")
        t(frame_note(fnote, proof)[0], "frame-note: honest note accepted")
        t(not frame_note(w("fn1.md", "verdict: pass\nssim: 0.01\n"), proof)[0],
          "frame-note: contradicting note refused (Noema r2)")
        # --- frame-proof: Noema r3 fakes ---
        vstd = w("vstd.json", json.dumps({"standards": {"visual": [
            {"key": "render_ref_min_ssim", "value": 0.6},
            {"key": "panel_min_score", "value": 8},
            {"key": "image_min_std", "value": 8}]}}))
        t(frame_proof(proof, **{**f2, "standards": vstd, "producer_kind": "clip",
                                "image_min_std": 8})[0],
          "frame: standards-bound bars accepted (r3)")
        t(not frame_proof(w(f"frame_proof_a1_{'a'*12}.md", fhead2.replace("threshold: 0.6", "threshold: 0")
                            + "ssim: 0.01\nverdict: pass\n"),
                          **{**f2, "threshold": "0", "panel_min": 0})[0],
          "frame: zero threshold/panel_min bar refused (r3)")
        t(not frame_proof(proof, **{**f2, "standards": vstd, "threshold": "0.1"})[0],
          "frame: threshold pin != standards render_ref_min_ssim refused (r3)")
        t(not frame_proof(proof, **{**f2, "standards": vstd, "image_min_std": 0})[0],
          "frame: zero image_min_std refused (r3)")
        echo_cmd = fhead2.replace(f"ffmpeg -ss 2.5 -i {clip} -frames:v 1 {frame_png}",
                                  f"echo {clip} 2.5 {frame_png}")
        t(not frame_proof(w(f"frame_proof_a1_{'a'*12}.md", echo_cmd + "ssim: 1.0\nverdict: pass\n"), **f2)[0],
          "frame: echo extract_cmd refused (r3)")
        still_head = (fhead.replace("frame_at_s: 2.5", "frame_at_s: 0")
                      .replace("extract_cmd: ffmpeg -ss 2.5 -i clip -frames:v 1 frame.png",
                               f"extract_cmd: cp {clip} {frame_png}"))
        t(frame_proof(w(f"frame_proof_a1_{'a'*12}.md", still_head + "ssim: 1.0\nverdict: pass\n"),
                      **{**f2, "frame_at_s": "0", "producer_kind": "still"})[0],
          "frame: still producer_kind cp extract accepted (r3)")
        t(not frame_proof(w(f"frame_proof_a1_{'a'*12}.md", fhead2 + "ssim: 1.0\nverdict: pass\n"),
                          **{**f2, "producer_kind": "still"})[0],
          "frame: still kind with clip extraction refused (r3)")
        t(not frame_proof(w("frame_proof_a1_000000000000.md", fhead2 + "ssim: 1.0\nverdict: pass\n"),
                          **f2)[0],
          "frame: proof filename clip_sha12 mismatch refused (r3)")
        t(frame_proof(w(f"frame_proof_a1_{'a' * 12}.md", fhead2 + "ssim: 1.0\nverdict: pass\n"),
                      **f2)[0],
          "frame: proof filename clip_sha12 bound accepted (r3)")
        # --- frame-proof: Noema r4 fakes ---
        honest_proof = fhead2 + "ssim: 1.0\nverdict: pass\n"
        for extra in ("## verdict: change\n", "| verdict | change |\n",
                      "- [ ] verdict: change\n", "**verdict**: change\n",
                      "> verdict: change\n", "verdict = change\n",
                      "'verdict': change\n", "  panel_score: 0\n",
                      "panel-score: 0\n", "status: FAILED\n",
                      "banana: split\n", "winner: me\n",
                      "the frame is black and the proof FAILED\n",
                      "## clip_sha: " + "0"*64 + "\n",
                      "## ref_sha: " + "0"*64 + "\n"):
            t(not frame_proof(w(f"frame_proof_a1_{'a'*12}.md",
                                honest_proof + extra), **f2)[0],
              f"frame: strict proof refuses extra line {extra.strip()!r} (r4)")
        for who in ("RUN-M", "run-m\u200b", " run-m "):
            t(not frame_proof(proof, **{**f2, "reviewer": who,
                                        "maker": "run-m"})[0] if False else
              not frame_proof(w(f"frame_proof_a1_{'a'*12}.md",
                                honest_proof.replace("reviewer_run: run-r",
                                                     f"reviewer_run: {who}")),
                              **{**f2, "reviewer": who})[0],
              f"frame: reviewer {who!r} is maker normalized (r4)")
        for cmd in (f"ffmpeg -ss 2.5 -i {clip} -i {ref_png} -frames:v 1 {frame_png}",
                    f"ffmpeg -ss 2.5 -i {clip} -ss 2.5 -frames:v 1 {frame_png}"):
            t(not frame_proof(w(f"frame_proof_a1_{'a'*12}.md",
                                honest_proof.replace(
                                    f"ffmpeg -ss 2.5 -i {clip} -frames:v 1 {frame_png}",
                                    cmd)), **f2)[0],
              f"frame: extract second -i/-ss refused (r4): {cmd.split()[1]}")
        t(not frame_proof(w("banana.md", honest_proof), **f2)[0],
          "frame: proof banana.md refused, not skipped (r4)")
        t(not frame_proof(proof, **{**f2, "frame": os.path.join(d, "banana.png")})[0],
          "frame: frame banana.png refused, not skipped (r4)")
        t(not frame_proof(w(f"xframe_proof_a1_{'a'*12}x.md", honest_proof), **f2)[0],
          "frame: sha12 buried as substring refused (r4)")
        for label, std_text in (
                ("dup nested", '{"standards":{"visual":{"render_ref_min_ssim":0.99,"render_ref_min_ssim":0.6,"panel_min_score":8,"image_min_std":8}}}'),
                ("dup top", '{"standards":{"visual":{"render_ref_min_ssim":0.6,"panel_min_score":8,"image_min_std":8}},"standards":{"visual":{"render_ref_min_ssim":0.6,"panel_min_score":8,"image_min_std":8}}}'),
                ("dup list", '{"standards":{"visual":[{"key":"render_ref_min_ssim","value":0.99},{"key":"render_ref_min_ssim","value":0.6},{"key":"panel_min_score","value":8},{"key":"image_min_std","value":8}]}}'),
                ("bool", '{"standards":{"visual":{"render_ref_min_ssim":true,"panel_min_score":8,"image_min_std":8}}}')):
            t(not frame_proof(proof, **{**f2, "standards": w("vstd_bad.json", std_text),
                                        "producer_kind": "clip",
                                        "image_min_std": 8,
                                        "threshold": "1" if label == "bool" else "0.6"})[0]
              if label != "bool" else
              not frame_proof(w(f"frame_proof_a1_{'a'*12}.md",
                                honest_proof.replace("threshold: 0.6", "threshold: 1")),
                              **{**f2, "standards": w("vstd_bad.json", std_text),
                                 "producer_kind": "clip", "image_min_std": 8,
                                 "threshold": "1"})[0],
              f"frame: standards {label} refused (r4)")
        fnote_good = ("instance: I-1\nasset_id: a1\nverdict: pass\n"
                      "ssim: 1.0\nresult: frame proven matches panel\n")
        t(frame_note(w("fn-good.md", fnote_good), proof)[0],
          "frame-note: strict honest note accepted (r4)")
        for extra in ("## verdict: change\n", "| ssim | 0.01 |\n",
                      "- [ ] status: FAILED\n", "status: FAILED\n",
                      "## asset_id: ZZ9\n", "banana: split\n"):
            t(not frame_note(w("fn-bad.md", fnote_good + extra), proof)[0],
              f"frame-note: strict refuses {extra.strip()!r} (r4)")
        for res in ("FAILED nothing proven at all",
                    "not proven not checked not done",
                    "banana orange grape"):
            t(not frame_note(w("fn-bad.md", fnote_good.replace(
                "frame proven matches panel", res)), proof)[0],
              f"frame-note: result {res!r} refused (r4)")
        # --- frame-proof: Noema r5 fakes ---
        honest_cmd = f"ffmpeg -ss 2.5 -i {clip} -frames:v 1 {frame_png}"
        for cmd in (f"ffmpeg -i {clip} -ss 2.5 -vf movie={ref_png} {frame_png}",
                    f"ffmpeg -i {clip} -ss 2.5 -filter_complex movie={ref_png} {frame_png}",
                    f"ffmpeg -i {clip} -ss 2.5 -filter_complex_script script.txt {frame_png}",
                    f"ffmpeg -ss 2.5 -i {clip} -frames:v 1 extra.png {frame_png}",
                    f"/tmp/evil/ffmpeg -ss 2.5 -i {clip} -frames:v 1 {frame_png}",
                    f"ffmpeg -ss 2.5 -i {clip} -frames:v 1 -vf scale=2:2 {frame_png}"):
            t(not frame_proof(w(f"frame_proof_a1_{'a'*12}.md",
                                honest_proof.replace(honest_cmd, cmd)), **f2)[0],
              f"frame: extract argv outside allowlist refused (r5): {cmd.split()[1:3]}")
        t(frame_proof(w(f"frame_proof_a1_{'a'*12}.md",
                        honest_proof.replace(honest_cmd,
                            f"ffmpeg -y -ss 2.5 -i {clip} -frames:v 1 -y {frame_png}")),
                      **f2)[0],
          "frame: honest ffmpeg -y extraction argv accepted (r5)")
        neg = (honest_proof.replace("frame_at_s: 2.5", "frame_at_s: -1")
               .replace(honest_cmd, f"ffmpeg -ss -1 -i {clip} -frames:v 1 {frame_png}"))
        t(not frame_proof(w(f"frame_proof_a1_{'a'*12}.md", neg),
                          **{**f2, "frame_at_s": "-1"})[0],
          "frame: negative frame_at_s -1 refused (r5)")
        for who in ("\uff52un-m", "run\u2013m", "run_m", "run-\u043c"):
            t(not frame_proof(w(f"frame_proof_a1_{'a'*12}.md",
                                honest_proof.replace("reviewer_run: run-r",
                                                     f"reviewer_run: {who}")),
                              **{**f2, "reviewer": who})[0],
              f"frame: reviewer {who!r} is maker folded (r5)")
        for res in ("not in any way proven checked done",
                    "hardly proven checked done",
                    "wasn\u2019t proven checked done",
                    "rejected killed cancelled but proven done",
                    "proven done verdict: change ssim: 0.01 asset_id: ZZ9"):
            t(not frame_note(w("fn-bad.md", fnote_good.replace(
                "frame proven matches panel", res)), proof)[0],
              f"frame-note: result {res!r} refused (r5)")
        os.makedirs(os.path.join(d, "chgdir"), exist_ok=True)
        chg_proof = w(f"chgdir/frame_proof_a1_{'a'*12}.md",
                      fhead2 + "ssim: 0.01\nverdict: change\n"
                      "defect: camera wrong side entirely fix: BL-LIGHT-CAMERA\n")
        t(frame_note(w("fn-chg.md", "instance: I-1\nasset_id: a1\n"
                       "verdict: change\nssim: 0.01\n"
                       "result: frame proven compared panel\n"), chg_proof)[0],
          "frame-note: honest change note accepted (r5)")
        inst_dir = os.path.join(d, "instances"); os.makedirs(inst_dir, exist_ok=True)
        def prod_file(lifecycle="DONE", ptype="VID-BLENDER-RENDER", maker_run="run-m"):
            return w("instances/PROD-1.md",
                     f"---\ninstance_id: PROD-1\ntype_id: {ptype}\n"
                     f"lifecycle: {lifecycle}\nmaker_run: {maker_run}\n"
                     "scope: {unit: u1, scene: s1}\n---\n")
        reg_f = w("registry.json", json.dumps({"entries": [
            {"id": "a1", "status": "registered", "asset_path": clip,
             "asset_sha256": "a" * 64, "producer_instance": "PROD-1"},
            {"id": "ref1", "status": "registered", "asset_path": ref_png,
             "asset_sha256": "b" * 64, "producer_instance": "PROD-2"}]}))
        plan_f = w("plan.json", json.dumps({"unit": "u1", "assets": [
            {"id": "a1", "medium": "video", "role": "hero", "cite": "p3.2",
             "producer": "VID-BLENDER-RENDER"}]}))
        bind = {**f2, "frame": None, "producer_kind": "clip",
                "producer_instance": "PROD-1", "instances_dir": inst_dir,
                "registry": reg_f, "plan": plan_f, "unit": "u1"}
        prod_file()
        t(frame_proof(proof, **bind)[0],
          "frame: producer DONE + registry + plan bound accepted (r5)")
        os.remove(os.path.join(inst_dir, "PROD-1.md"))
        t(not frame_proof(proof, **bind)[0],
          "frame: ghost producer instance refused (r5)")
        prod_file(lifecycle="SUBMITTED")
        t(not frame_proof(proof, **bind)[0],
          "frame: producer not DONE refused (r5)")
        prod_file(maker_run="run-other")
        t(not frame_proof(proof, **bind)[0],
          "frame: producer maker_run != pin refused (r5)")
        prod_file()
        bad_reg = w("registry_bad.json", json.dumps({"entries": [
            {"id": "a1", "status": "registered", "asset_path": clip,
             "asset_sha256": "c" * 64, "producer_instance": "PROD-9"},
            {"id": "ref1", "status": "registered", "asset_path": ref_png,
             "asset_sha256": "b" * 64, "producer_instance": "PROD-2"}]}))
        t(not frame_proof(proof, **{**bind, "registry": bad_reg})[0],
          "frame: registry sha/producer mismatch refused (r5)")
        bad_plan = w("plan_bad.json", json.dumps({"unit": "u1", "assets": [
            {"id": "a1", "medium": "video", "role": "hero", "cite": "p9.9",
             "producer": "BL-STILL"}]}))
        t(not frame_proof(proof, **{**bind, "plan": bad_plan})[0],
          "frame: plan cite/producer mismatch refused (r5)")
        # --- row-verdict: Noema r1 fakes ---
        rhead = ("reviewed_instance: X-1\nsubmitted_sha: " + "a"*40 + "\n"
                 "reviewer_run: run-r\nmaker_run: run-m\n")
        inst_f = w("X-1.md", "---\ninstance_id: X-1\ntype_id: UNIT-JSON\nlifecycle: SUBMITTED\nmaker_run: run-m\n"
                             "deliverables: [{check: 'python3 a.py x'}, {check: 'python3 b.py y'}]\n---\n")
        type_f = w("UNIT-JSON.md", "---\ntype_id: UNIT-JSON\ndeliverables: [{check: 'python3 a.py <x>'}, {check: 'python3 b.py <y>'}]\n---\n")
        checks = ("check 1: exit 0 cmd: python3 a.py x\n"
                  "check 2: exit 0 cmd: python3 b.py y\n")
        exp = w("expected.txt", "python3 a.py x\npython3 b.py y\n")
        rargs = dict(reviewed="X-1", submitted_sha="a"*40, count=2,
                     reviewer="run-r", maker="run-m", catalog=catalog,
                     expected_checks=exp, instance_file=inst_f, type_file=type_f)
        t(row_verdict(w("X-1-verdict.md", rhead + "verdict: effective\n" + checks), **rargs)[0],
          "row: honest effective accepted")
        t(not row_verdict(w("X-1-verdict.md", rhead + "verdict: effective\n" +
                            checks.replace("check 2: exit 0", "check 2: exit 999")), **rargs)[0],
          "row: effective beside exit 999 refused (Noema r1)")
        t(not row_verdict(w("X-1-verdict.md", rhead + "verdict: effective\nverdict: not-effective\n" +
                            checks + "defect: thing broken badly here fix: FAKE-TYPE\n"), **rargs)[0],
          "row: dual verdict + FAKE-TYPE refused (Noema r1)")
        t(not row_verdict(w("X-1-verdict.md", rhead + "verdict: effective\n" +
                            checks.splitlines(True)[0]), **rargs)[0],
          "row: one check line for two deliverables refused (Noema r1)")
        t(not row_verdict(w("X-1-verdict.md", rhead + "verdict: effective\n" + checks),
                          **{**rargs, "reviewer": "run-m"})[0],
          "row: maker reviewing own run refused")
        verdict_file = w("X-1-verdict.md", rhead + "verdict: not-effective\n" +
                         checks.replace("check 2: exit 0", "check 2: exit 3") +
                         "defect: second check refuses input fix: UNIT-JSON\n")
        t(row_verdict(verdict_file, **rargs)[0],
          "row: honest not-effective accepted")
        # --- row-verdict: Noema r2 fakes ---
        invented = ("check 1: exit 0 cmd: true invented never run\n"
                    "check 2: exit 0 cmd: echo also invented\n")
        t(not row_verdict(w("X-1-verdict.md", rhead + "verdict: effective\n" + invented),
                          **rargs)[0],
          "row: invented commands refused (Noema r2)")
        verdict_file = w("X-1-verdict.md", rhead + "verdict: not-effective\n" +
                         checks.replace("check 2: exit 0", "check 2: exit 3") +
                         "defect: second check refuses input fix: UNIT-JSON\n")
        note_ok = ("instance: REV-1\nverdict: not-effective\nreviewed_instance: X-1\n"
                   "submitted_sha: " + "a"*40 + "\nresult: reviewed row against contract\n")
        t(row_note(w("REV-1-submit.md", note_ok), verdict_file)[0],
          "row-note: honest note accepted")
        os.makedirs(os.path.join(d, "REV-1.files"), exist_ok=True); os.makedirs(os.path.join(d, "REV-9.files"), exist_ok=True)
        t(row_note(w("REV-1.files/submit.md", note_ok), verdict_file)[0],
          "row-note: MINTGATE contract path REV-1.files/submit.md accepted")
        t(not row_note(w("REV-9.files/submit.md", note_ok), verdict_file)[0],
          "row-note: another instance's .files/submit.md refused")
        t(not row_note(w("REV-1-submit.md", note_ok.replace("not-effective", "effective")), verdict_file)[0],
          "row-note: contradicting note refused (Noema r2)")
        # --- row-verdict/row-note: Noema r4 plants ---
        t(not row_verdict(w("X-1-verdict.md", rhead + "verdict: effective\n"), **{**rargs, "count": 0})[0],
          "row: count 0 refused (r4)")
        t(not row_verdict(w("X-1-verdict.md", rhead + "verdict: effective\n" + checks), **{**rargs, "count": 7})[0],
          "row: count 7 over cap refused (r4)")
        t(not row_verdict(w("X-1-verdict.md", rhead.replace("a"*40, "banana") + "verdict: effective\n" + checks),
                          **{**rargs, "submitted_sha": "banana"})[0],
          "row: banana submitted_sha refused (r4)")
        t(not row_verdict(w("X-1-verdict.md", rhead + "verdict: effective\n" + checks),
                          **{**rargs, "instance_file": os.path.join(d, "GHOST-999.md")})[0],
          "row: ghost reviewed instance refused (r4)")
        t(not row_verdict(w("X-1-verdict.md", rhead.replace("run-m", "not-me-honest") + "verdict: effective\n" + checks),
                          **{**rargs, "maker": "not-me-honest"})[0],
          "row: invented maker_run refused (r4)")
        dup_exp = w("dup-exp.txt", "python3 a.py x\npython3 a.py x\n")
        t(not row_verdict(w("X-1-verdict.md", rhead + "verdict: effective\n" + checks),
                          **{**rargs, "expected_checks": dup_exp})[0],
          "row: duplicate expected command refused (r4)")
        t(not row_verdict(w("X-1-verdict.md", rhead + "verdict: effective\n" + checks + " defect: hidden defect line here fix: UNIT-JSON\n"),
                          **rargs)[0],
          "row: indented defect beside effective refused (r4)")
        two_fail = checks.replace("exit 0", "exit 3")
        t(not row_verdict(w("X-1-verdict.md", rhead + "verdict: not-effective\n" + two_fail +
                            "defect: only one defect named fix: UNIT-JSON\n"), **rargs)[0],
          "row: two failures one defect refused (r4)")
        for fix in ("REV-SAMPLE", "OPS-TLDR"):
            t(not row_verdict(w(f"r15-{fix}.md", rhead + "verdict: not-effective\n" +
                                checks.replace("check 2: exit 0", "check 2: exit 3") +
                                f"defect: second check refuses input fix: {fix}\n"), **rargs)[0],
              f"row: defect fix {fix} non-producing refused (r4)")
        t(not row_note(w("REV-1-submit.md", "instance: WRONG-1\n" + note_ok), verdict_file)[0],
          "row-note: duplicate instance key refused (r4)")
        # --- scene-note / schema-diagnosis: Noema r2 fakes ---
        unit = w("unit.json", json.dumps({"unit": {
            "scenes": [{"id": "S1", "beat_ids": ["b1", "b2"],
                        "background": {"pointer": "bg-1", "visible": True}}],
            "beats": [{"id": "b1", "scene_id": "S1"}, {"id": "b2", "scene_id": "S1"}]}}))
        snote = w("SF-1-submit.md", "instance: SF-1\nscene: S1\nrange: b1,b2\nbackground: bg-1\nresult: scene filled range checked done\n")
        t(scene_note(snote, unit, "S1", "b1,b2")[0], "scene-note: honest note accepted")
        t(not scene_note(w("SF-1-submit.md", "instance: SF-1\nscene: S99\nrange: banana\n"
                           "background: unregistered-thing\nresult: scene filled range checked\n"), unit, "S1", "b1,b2")[0],
          "scene-note: unbound note values refused (Noema r2)")
        fx = w("fixture.json", "{}")
        os.makedirs(os.path.join(d, "catalog", "json"), exist_ok=True)
        open(os.path.join(d, "catalog", "json", "SCENE-FILL.md"), "w").write("---\ntype_id: SCENE-FILL\n---\n")
        diag = ("symptom: checker refuses scene field x in unit file today\n"
                f"reproduce-cmd: python3 {os.path.abspath(__file__)} schema-diagnosis {fx} --head-sha {'a'*40}\n"
                f"fixture: {fx}\nexpected-refusal: REFUSED diagnosis carries\n"
                f"head-sha: {'a'*40}\ncause: schema lacks field x so scene fill cannot record it\n"
                "smallest-change: add x to scene schema record shape only\ntouched: SCENE-FILL\n"
                "planted-test: bad scene missing x refused by checker plant\ninstance-count: 3\ncost: 20\nverdict: schema-change\n")
        dargs = dict(head_sha="a"*40, fixture=fx, expected_refusal="REFUSED diagnosis carries",
                     catalog=os.path.join(d, "catalog"))
        t(schema_diagnosis(w("SD-1-diagnosis.md", diag), **dargs)[0], "schema-diagnosis: honest accepted")
        t(schema_diagnosis(w("SD-1-diagnosis.md", diag), run_reproduce=True, **dargs)[0],
          "schema-diagnosis: reproduce-cmd refuses as expected")
        banana = ("symptom: a\nreproduce-cmd: echo hi\nfixture: /nonexistent\n"
                  "expected-refusal: whatever\nhead-sha: banana\ncause: xx\n"
                  "smallest-change: zz\ntouched: banana\nplanted-test: zz\n"
                  "instance-count: 0\ncost: 0\nverdict: schema-change\n")
        t(not schema_diagnosis(w("diagb.md", banana), **dargs)[0],
          "schema-diagnosis: banana pins/fixture/touched/counts refused (r3)")
        t(not schema_diagnosis(w("diagc.md", diag.replace("REFUSED diagnosis carries", "REFUSED other-thing", 1)),
                               run_reproduce=True, **dargs)[0],
          "schema-diagnosis: reproduce output mismatch refused")
        snote_ok = ("instance: SD-1\ndiagnosis: plans/hq/schema/SD-1-diagnosis.md\n"
                    "verdict: schema-change\nresult: schema gap diagnosed cause named\n")
        t(schema_note(w("SD-1-submit.md", snote_ok), w("SD-1-diagnosis.md", diag))[0],
          "schema-note: honest verdict accepted")
        t(not schema_note(w("SD-1-submit.md", snote_ok.replace("schema-change", "type-fix")),
                          w("SD-1-diagnosis.md", diag))[0],
          "schema-note: contradicting verdict refused")
        t(not schema_diagnosis(w("diag1.md", diag.replace("cause: schema lacks field x so scene fill cannot record it", "cause:")))[0],
          "schema-diagnosis: empty heading refused (Noema r2)")
        t(not schema_diagnosis(w("diag2.md", diag.replace("instance-count: 3",
                                "instance-count: banana").replace("cost: 20", "cost: banana")))[0],
          "schema-diagnosis: banana counts refused (Noema r2)")

        # --- REV-ROW r5 / SCENE-FILL r4 / SCHEMA-DIAGNOSE r4 plants ---
        honest_v = rhead + "verdict: effective\n" + checks
        for extra in ("## verdict: not-effective\n", "| verdict | not-effective |\n",
                      "- [ ] verdict: not-effective\n", "**verdict:** not-effective\n",
                      "> verdict: not-effective\n", "verdict = not-effective\n",
                      "'verdict': not-effective\n", "  verdict: not-effective\n",
                      "Verdict: not-effective\n", "## defect: hidden defect line here fix: UNIT-JSON\n",
                      "## reviewed_instance: ZZ9\n", "## submitted_sha: " + "0"*40 + "\n",
                      "## check 1: exit 3\n", "banana: split\n", "winner: me\n",
                      "status: FAILED\n", "the row FAILED and is not effective\n"):
            t(not row_verdict(w("X-1-verdict.md", honest_v + extra), **rargs)[0],
              f"row r5: strict refuses {extra.strip()!r}")
        t(not row_verdict(w("banana.md", honest_v), **rargs)[0],
          "row r5: verdict banana.md refused")
        for who in ("RUN-M", "run-m\u200b"):
            t(not row_verdict(w("X-1-verdict.md", honest_v.replace("run-r", who)),
                              **{**rargs, "reviewer": who})[0],
              f"row r5: reviewer {who!r} is maker normalized")
        t(not row_verdict(w("X-1-verdict.md", honest_v.replace("a"*40, "0"*40)),
                          **{**rargs, "submitted_sha": "0"*40})[0],
          "row r5: all-zero submitted_sha refused")
        done_inst = w("X-1.md", open(inst_f).read().replace("SUBMITTED", "DONE"))
        t(not row_verdict(w("X-1-verdict.md", honest_v),
                          **{**rargs, "instance_file": done_inst})[0],
          "row r5: lifecycle DONE refused")
        dup_inst = w("X-1.md", open(inst_f).read().replace(
            "lifecycle: SUBMITTED", "lifecycle: SUBMITTED\nlifecycle: DONE"))
        t(not row_verdict(w("X-1-verdict.md", honest_v),
                          **{**rargs, "instance_file": dup_inst})[0],
          "row r5: duplicate YAML instance keys refused")
        dup_type = w("UNIT-JSON.md", open(type_f).read().replace(
            "type_id: UNIT-JSON", "type_id: UNIT-JSON\ntype_id: UNIT-JSON"))
        t(not row_verdict(w("X-1-verdict.md", honest_v),
                          **{**rargs, "type_file": dup_type})[0],
          "row r5: duplicate YAML type keys refused")
        str_inst = w("X-1.md", "---\ninstance_id: X-1\ntype_id: UNIT-JSON\nlifecycle: SUBMITTED\n"
                               "maker_run: run-m\ndeliverables: [banana, orange]\n---\n")
        t(not row_verdict(w("X-1-verdict.md", honest_v),
                          **{**rargs, "instance_file": str_inst})[0],
          "row r5: banana-string instance deliverables refused")
        for bad_exp in ("python3 a.py WRONG-999\npython3 b.py y\n",
                        "python3 a.py other-unit.json\npython3 b.py y\n",
                        "python3 a.py x;rm\npython3 b.py y\n",
                        "python3 a.py --help\npython3 b.py y\n"):
            t(not row_verdict(w("X-1-verdict.md", rhead + "verdict: effective\n" +
                                "".join(f"check {i}: exit 0 cmd: {l}\n" for i, l in
                                        enumerate(bad_exp.splitlines(), 1))),
                              **{**rargs, "expected_checks": w("bad-exp.txt", bad_exp)})[0],
              f"row r5: unbound expected token {bad_exp.splitlines()[0]!r} refused")
        t(not row_verdict(w("X-1-verdict.md", rhead + "verdict: not-effective\n" +
                            checks.replace("check 2: exit 0", "check 2: exit 3") +
                            "defect: second check refuses input fix: TLDR-NOEMA\n"), **rargs)[0],
          "row r5: defect fix TLDR-NOEMA refused")
        for extra in ("## verdict: effective\n", "| verdict | effective |\n",
                      "- [ ] verdict: effective\n", "## reviewed_instance: ZZ9\n",
                      "banana: split\n", "status: FAILED\n", "the row FAILED badly\n"):
            t(not row_note(w("REV-1-submit.md", note_ok + extra),
                           w("X-1-verdict.md", rhead + "verdict: not-effective\n" +
                             checks.replace("check 2: exit 0", "check 2: exit 3") +
                             "defect: second check refuses input fix: UNIT-JSON\n"))[0],
              f"row-note r5: strict refuses {extra.strip()!r}")
        for res in ("FAILED nothing reviewed", "not reviewed not checked not done",
                    "banana orange grape"):
            t(not row_note(w("REV-1-submit.md", note_ok.replace(
                "reviewed row against contract", res)),
                w("X-1-verdict.md", rhead + "verdict: not-effective\n" +
                  checks.replace("check 2: exit 0", "check 2: exit 3") +
                  "defect: second check refuses input fix: UNIT-JSON\n"))[0],
              f"row-note r5: result {res!r} refused")
        t(not row_note(w("banana.md", note_ok),
                       w("X-1-verdict.md", honest_v))[0],
          "row-note r5: note banana.md refused")
        # scene-note r4
        snote_txt = "instance: SF-1\nscene: S1\nrange: b1,b2\nbackground: bg-1\nresult: scene filled range checked done\n"
        for extra in ("## scene: ZZ9\n", "## range: b1,b3\n", "| background | other |\n",
                      "- [ ] range: b1,b3\n", "banana: split\n", "status: FAILED\n",
                      "the fill FAILED badly\n"):
            t(not scene_note(w("SF-1-submit.md", snote_txt + extra), unit, "S1", "b1,b2")[0],
              f"scene-note r4: strict refuses {extra.strip()!r}")
        for res in ("FAILED nothing filled", "not filled not checked not done",
                    "banana orange grape"):
            t(not scene_note(w("SF-1-submit.md", snote_txt.replace(
                "scene filled range checked done", res)), unit, "S1", "b1,b2")[0],
              f"scene-note r4: result {res!r} refused")
        t(not scene_note(snote, unit, "S1", "b1")[0],
          "scene-note r4: subset pinned range refused")
        t(not scene_note(w("banana.md", snote_txt), unit, "S1", "b1,b2")[0],
          "scene-note r4: note banana.md refused")
        void_unit = w("void-unit.json", json.dumps({"unit": {
            "scenes": [{"id": "S1", "beat_ids": ["b1", "b2"],
                        "background": {"pointer": "void", "visible": False}}],
            "beats": [{"id": "b1", "scene_id": "S1"}, {"id": "b2", "scene_id": "S1"}]}}))
        t(scene_note(w("SF-1-submit.md", snote_txt.replace("bg-1", "void")),
                     void_unit, "S1", "b1,b2")[0],
          "scene-note r4: honest void dict visible false accepted")
        dup_unit = w("dup-unit.json", '{"unit": {"scenes": [{"id": "S1", "beat_ids": ["b1"],'
                     ' "beat_ids": ["b1", "b2"], "background": {"pointer": "bg-1",'
                     ' "visible": true}}], "beats": [{"id": "b1", "scene_id": "S1"},'
                     ' {"id": "b2", "scene_id": "S1"}]}}')
        t(not scene_note(snote, dup_unit, "S1", "b1,b2")[0],
          "scene-note r4: duplicate JSON beat_ids refused")
        # schema r4
        for extra in ("## verdict: type-fix\n", "| verdict | type-fix |\n",
                      "- [ ] verdict: type-fix\n", "**verdict:** type-fix\n",
                      "verdict = type-fix\n", "  verdict: type-fix\n",
                      "Verdict: type-fix\n", "verdict : type-fix\n",
                      "'verdict': type-fix\n", "verdict\u200b: type-fix\n",
                      "- verdict: type-fix\n", "> verdict: type-fix\n",
                      "## cause: another cause entirely here now\n",
                      "banana: split\n", "status: FAILED\n", "result: FAILED\n"):
            t(not schema_diagnosis(w("SD-1-diagnosis.md", diag + extra), **dargs)[0],
              f"schema r4: strict refuses {extra.strip()!r}")
        fake = diag.replace(diag.splitlines()[1],
                            "reproduce-cmd: bash -c \"echo R; exit 1\"").replace(
                            "expected-refusal: REFUSED diagnosis carries", "expected-refusal: R")
        t(not schema_diagnosis(w("SD-1-diagnosis.md", fake),
                               **{**dargs, "expected_refusal": "R"})[0],
          "schema r4: fake echo reproduce refused")
        for touched in ("SCENE-FILL,SCENE-FILL", "SCHEMA-DIAGNOSE", "SCENE-FILL,"):
            t(not schema_diagnosis(w("SD-1-diagnosis.md",
                diag.replace("touched: SCENE-FILL", f"touched: {touched}")), **dargs)[0],
              f"schema r4: touched {touched!r} refused")
        t(not schema_diagnosis(w("SD-1-diagnosis.md",
            diag.replace("verdict: schema-change", "verdict: no-change")), **dargs)[0],
          "schema r4: no-change beside change counts refused")
        t(not schema_diagnosis(w("SD-1-diagnosis.md",
            diag.replace("instance-count: 3", "instance-count: 999999")
                .replace("cost: 20", "cost: 999999")), **dargs)[0],
          "schema r4: 999999 count/cost refused")
        t(not schema_diagnosis(w("SD-1-diagnosis.md",
            diag.replace("instance-count: 3", "instance-count: 01")
                .replace("cost: 20", "cost: 0.1")), **dargs)[0],
          "schema r4: leading-zero count and fractional cost refused")
        for extra in ("## verdict: type-fix\n", "| verdict | type-fix |\n",
                      "- [ ] verdict: type-fix\n", "verdict\u200b: type-fix\n",
                      "## diagnosis: plans/hq/schema/ZZ9-diagnosis.md\n",
                      "status: FAILED\n", "banana: split\n", "the work FAILED\n"):
            t(not schema_note(w("SD-1-submit.md", snote_ok + extra),
                              w("SD-1-diagnosis.md", diag))[0],
              f"schema-note r4: strict refuses {extra.strip()!r}")
        for res in ("FAILED nothing diagnosed today", "banana orange grape",
                    "not diagnosed not done not sealed"):
            t(not schema_note(w("SD-1-submit.md", snote_ok.replace(
                "schema gap diagnosed cause named", res)),
                w("SD-1-diagnosis.md", diag))[0],
              f"schema-note r4: result {res!r} refused")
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
                          csv(arg(rest, "--beats")), catalog_meta(arg(rest, "--catalog")),
                          arg(rest, "--score-cap"), arg(rest, "--reviewer-run"),
                          csv(arg(rest, "--maker-runs")),
                          arg(rest, "--live-duration-s"), arg(rest, "--ref-duration-s"),
                          arg(rest, "--reference-producer"), arg(rest, "--pdf-producer"),
                          arg(rest, "--instances-dir"), arg(rest, "--unit"))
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
                            arg(rest, "--maker-run"), catalog_meta(arg(rest, "--catalog")),
                            arg(rest, "--frame"), arg(rest, "--ref-still"),
                            arg(rest, "--clip-file"), arg(rest, "--standards"),
                            arg(rest, "--producer-kind"), arg(rest, "--image-min-std"),
                            arg(rest, "--producer-instance"), arg(rest, "--instances-dir"),
                            arg(rest, "--registry"), arg(rest, "--plan"),
                            arg(rest, "--unit"))
        elif cmd == "row-verdict":
            r = row_verdict(rest[0], arg(rest, "--reviewed-instance"),
                            arg(rest, "--submitted-sha"), arg(rest, "--deliverable-count"),
                            arg(rest, "--reviewer-run"), arg(rest, "--maker-run"),
                            catalog_meta(arg(rest, "--catalog")),
                            arg(rest, "--expected-checks"),
                            arg(rest, "--reviewed-instance-file"),
                            arg(rest, "--reviewed-type-file"))
        elif cmd == "cut-note":
            r = cut_note(rest[0], rest[1])
        elif cmd == "frame-note":
            r = frame_note(rest[0], rest[1])
        elif cmd == "row-note":
            r = row_note(rest[0], rest[1])
        elif cmd == "scene-note":
            r = scene_note(rest[0], rest[1], arg(rest, "--scene"), arg(rest, "--beat-ids"))
        elif cmd == "schema-diagnosis":
            r = schema_diagnosis(rest[0], arg(rest, "--head-sha"), arg(rest, "--reproduce-cmd"),
                                 arg(rest, "--fixture"), arg(rest, "--expected-refusal"),
                                 arg(rest, "--catalog"), "--run-reproduce" in rest)
        elif cmd == "schema-note":
            r = schema_note(rest[0], rest[1])
        else:
            print(__doc__); sys.exit(2)
    except Exception as e:  # malformed invocation refuses, never tracebacks as proof
        print(f"REFUSED {cmd}: {e}"); sys.exit(3)
    print(("OK " if r[0] else "REFUSED ") + r[1])
    sys.exit(0 if r[0] else 3)
