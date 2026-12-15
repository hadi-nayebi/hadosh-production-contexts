#!/usr/bin/env python3
"""json_review_check.py — proof commands for JSON-REVIEW (Noema r4: grep checks
passed duplicate verdict/sha, sha extension, pass+defects, garbage defect
lines, fix FAKE-TYPE/BANANA, cite banana, duplicate note keys, and a note
verdict matching either of two review verdicts).

  verdict <json_review_<sha>.md> --sha <40-hex> --unit-file <unit.json>
          --unit-id <id> --config <video_config> --pdf <final_pdf>
          --standards-file <standards.json> --catalog plans/job_types
      Exactly one `sha: <sha>` line (exact, anchored), exactly one
      `verdict: pass|change|reject`, exactly one `coverage: scenes A/A
      beats B/B` recomputed from the unit file (every scene and beat
      walked; a non-empty unit whose internal id equals unit-id, r6:
      coverage 0/0 on an empty or id-mismatched unit sealed a pass),
      exactly one `standards: ID,...` naming real ids from the
      injected groups and including S2 (audio is the only stored time).
      pass = zero defect lines; change/reject = >=1 defect and EVERY
      defect line is `defect: scene=<id|none> beat=<id|none>
      path=/unit/<pointer> cite: p<page> <3+ words> fix: <TYPE>` with the
      scene/beat existing in the unit file (beat's scene_id matching),
      the JSON pointer resolving AND bound to the scene/beat it names
      (r6: a path into the other scene sealed; r7: a unit-level path
      naming a scene/beat, a leading-zero pointer index and duplicate
      defect lines sealed — a unit-level defect names scene=none
      beat=none; scene/beat ids must be canonical, no padding or
      format characters, and standards ids unique inside each group),
      the page inside the final PDF, and TYPE a catalog type other
      than JSON-REVIEW. The
      config must list unit-id pointing at unit-file, so check_all
      gates this unit.
  note <instance-review.md> --review <json_review_<sha>.md>
       --instance <id> --sha <40-hex>
      Exactly one instance/sha/verdict/result line each (duplicates
      refuse, no first/last-wins), sha exact, verdict in the set and
      exactly equal to the review file's sole verdict, result 3+
      distinct words and not a FAILED or negated result (r6: "review
      not done at all" sealed; r7: a negation anywhere before the
      reviewing verb — hardly/barely/did-not-happen/curly-apostrophe
      contractions — sealed, while "no defects found" stays honest).
      Run
      note_check.py first for header/body proof; this binds the keys.
  claim <instance.md> --worker <worker> [--instances-dir plans/job_instances]
      Reviewer-not-maker at claim: chain_makers is a non-empty list,
      worker/claimed_by/maker_run is none of them, and the registry
      check refuses omission: every non-dead JSON-maker instance for the
      same scope.unit must have its maker_run/claimed_by in chain_makers.
      Registry front matter is parsed with a strict YAML loader refusing
      duplicate keys at any level in any spelling (quoted, space-before-
      colon, nested, flow-mapping; r6), .markdown instances count, and
      non-canonical maker identity in every form refuses instead of
      hiding the maker (r7: padding, zero-width/format characters and
      homoglyphs are stripped/folded before type_id, scope.unit,
      worker, claimed_by, maker_run and chain_makers comparison; a
      non-string type_id or a non-mapping scope refuses with a named
      reason, never a crash).
Exit 0 = pass, 1 = refused with reason. --selftest plants r4+r5+r6+r7.
"""
import json, os, re, subprocess, sys, tempfile, unicodedata

VERDICTS = ("pass", "change", "reject")
MAKER_TYPES = {
    "UNIT-CREATE", "UNIT-FILL-PDF", "UNIT-SYNC-PDF", "UNIT-TRANSITION",
    "UNIT-APPLY", "UNIT-AUDIO-POLISH", "UNIT-AUDIO-FEEL", "UNIT-AUDIO-PASS",
    "UNIT-FINAL100", "SCENE-CREATE", "SCENE-FILL",
    "BEAT-CREATE", "BEAT-TEXT-FILL", "BEAT-AUDIO-LINK", "BEAT-VISUAL-ADD",
    "BEAT-CHOREO-ADD", "ASSET-RELINK", "SCHEMA-MIGRATE",
}
# a defect fix must be a type that can change the unit JSON (or the PDF gap)
FIX_TYPES = MAKER_TYPES | {"UNIT-JSON", "PDF-RAISE10"}
STD_GROUPS = ("transcript", "audio", "visual", "structure")
DEFECT = re.compile(
    r"^defect: scene=(\S+) beat=(\S+) path=(/unit(?:/[A-Za-z0-9_~.-]+)*) "
    r"cite: p(\d+) (.+) fix: ([A-Z][A-Z0-9-]*)$")
# r7: Cyrillic/Greek letters that look exactly like Latin ones hid a
# maker ("run-mаker" with Cyrillic а); fold them before comparison.
HOMOGLYPH = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x",
    "у": "y", "і": "i", "ј": "j", "ѕ": "s", "һ": "h", "ԁ": "d",
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H",
    "О": "O", "Р": "P", "С": "C", "Т": "T", "Х": "X", "І": "I",
    "Ј": "J", "Ѕ": "S", "α": "a", "ε": "e", "ο": "o", "ρ": "p",
    "τ": "t", "υ": "u", "χ": "x", "ι": "i", "κ": "k", "ν": "v",
    "Α": "A", "Β": "B", "Ε": "E", "Η": "H", "Ι": "I", "Κ": "K",
    "Μ": "M", "Ν": "N", "Ο": "O", "Ρ": "P", "Τ": "T", "Χ": "X",
    "Ζ": "Z",
})


def canon(s):
    """Canonical identity: NFKC, format characters (zero-width space,
    joiners, BOM, soft hyphen) removed, homoglyphs folded, surrounding
    whitespace stripped. A value differing from its canon is
    non-canonical and refuses wherever identity is compared."""
    s = unicodedata.normalize("NFKC", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Cf"
                and c not in "︎️")
    return s.translate(HOMOGLYPH).strip()


def lines(path):
    return [l.rstrip("\n") for l in open(path, encoding="utf-8", errors="replace")]


def strict_json(path):
    def hook(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                raise ValueError(f"duplicate JSON key {k!r}")
            d[k] = v
        return d
    return json.load(open(path), object_pairs_hook=hook)


def key_only(ls, allowed, errs, header=None):
    """Every non-empty line must be an allowed anchored key line (exact
    case, no indent); indented/capitalised duplicates and prose refuse."""
    for l in ls:
        if header is not None and l == header:
            continue
        if not any(re.match(rf"^{k}:", l) for k in allowed):
            errs.append(f"line is not an allowed key line {allowed}: {l[:80]!r}")


def key_lines(ls, key):
    return [l for l in ls if re.match(rf"^{key}:", l)]


def one(ls, key, errs):
    got = key_lines(ls, key)
    if len(got) != 1:
        errs.append(f"{key}: {len(got)} lines, want exactly 1")
        return None
    return got[0][len(key) + 1:].strip()


def catalog_ids(root):
    ids = set()
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith("_")]
        for f in files:
            if f.endswith(".md"):
                m = re.search(r"^type_id:\s*(\S+)", open(os.path.join(dirpath, f),
                              encoding="utf-8", errors="replace").read(), re.M)
                if m:
                    ids.add(m.group(1))
    return ids


def std_ids(path):
    """({group: {ids}}, [errors]) for the four injected groups, strict
    JSON. r7: duplicate id entries inside one group sealed a pass."""
    d = strict_json(path)
    d = d.get("standards", d) if isinstance(d, dict) else {}
    out, errs = {}, []
    for g in STD_GROUPS:
        v = d.get(g) if isinstance(d, dict) else None
        ids = []
        if isinstance(v, list):
            ids = [str(x["id"]) for x in v if isinstance(x, dict) and x.get("id")]
        elif isinstance(v, dict):
            ids = [str(k) for k in v]
        dup = sorted({i for i in ids if ids.count(i) > 1})
        if dup:
            errs.append(f"standards group {g} carries duplicate id "
                        f"entries {dup}")
        out[g] = set(ids)
    return out, errs


def pdf_pages(path):
    try:
        out = subprocess.run(["pdfinfo", path], capture_output=True, text=True,
                             timeout=30).stdout
        m = re.search(r"^Pages:\s+(\d+)", out, re.M)
        if m:
            return int(m.group(1))
    except Exception:
        pass
    data = open(path, "rb").read()
    counts = [int(m) for m in re.findall(
        rb"/Type\s*/Pages\b[^>]*?/Count\s+(\d+)", data, re.S)]
    counts += [int(m) for m in re.findall(
        rb"/Count\s+(\d+)[^>]*?/Type\s*/Pages\b", data, re.S)]
    if counts:
        return max(counts)  # page-tree count; orphan /Type/Page ignored
    n = len(re.findall(rb"/Type\s*/Page(?![sA-Za-z])", data))
    return n or None


def resolve_ptr(doc, ptr):
    cur = doc
    for part in ptr.split("/")[1:]:
        part = part.replace("~1", "/").replace("~0", "~")
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
            cur = cur[int(part)]
        else:
            return False
    return True


def sha_bound(repo, sha, paths):
    """Each input's bytes must equal the blob at <sha> in repo (paths are
    repo-relative, or absolute inside repo); swapped bytes refuse."""
    errs = []
    for path in paths:
        rel = path
        if os.path.isabs(path):
            rel = os.path.relpath(path, os.path.abspath(repo))
        rel = os.path.normpath(rel)
        if rel.startswith(".."):
            errs.append(f"input {path} is outside repo {repo}: not sha-bound")
            continue
        r = subprocess.run(["git", "-C", repo, "show", f"{sha}:{rel}"],
                           capture_output=True, timeout=30)
        if r.returncode != 0:
            errs.append(f"input {rel} not in sha tree {sha[:12]} (git show failed)")
            continue
        try:
            cur = open(path, "rb").read()
        except Exception as e:
            errs.append(f"input {path} unreadable: {e}")
            continue
        if cur != r.stdout:
            errs.append(f"input {rel} bytes differ from sha tree {sha[:12]} "
                        f"(swapped bytes under the same sha line)")
    return errs


def verdict(path, sha, unit_file, unit_id, config, pdf, standards_file, catalog, repo=None):
    errs = []
    if not re.fullmatch(r"[0-9a-f]{40}", sha or ""):
        return [f"--sha {sha!r} is not a 40-hex sha"]
    ls = [l for l in lines(path) if l.strip()]
    key_only(ls, ("sha", "verdict", "coverage", "standards", "defect"), errs)
    if repo:
        errs += sha_bound(repo, sha, (unit_file, pdf, config, standards_file))
    got_sha = one(ls, "sha", errs)
    if got_sha is not None and got_sha != sha:
        errs.append(f"sha {got_sha!r} != {sha!r} (exact, no extension/trailing words)")
    v = one(ls, "verdict", errs)
    if v is not None and v not in VERDICTS:
        errs.append(f"verdict {v!r} not in {VERDICTS}")
    try:
        doc = strict_json(unit_file)
    except Exception as e:
        return errs + [f"unit file unreadable/strict-JSON refused: {e}"]
    unit = doc.get("unit", doc) if isinstance(doc, dict) else {}
    if not isinstance(unit, dict):
        errs.append("unit file has no /unit object")
        unit = {}
    # r6: an empty unit (scenes [] beats [], or no scenes/beats keys at
    # all) with coverage 0/0 sealed verdict pass, and internal id banana
    # against unit_id unit-07 sealed: walking nothing is not a review.
    if unit.get("id") != unit_id:
        errs.append(f"unit internal id {unit.get('id')!r} != unit_id {unit_id!r}")
    scenes = unit.get("scenes")
    beats = unit.get("beats")
    if not isinstance(scenes, list) or not scenes:
        errs.append("unit scenes missing or empty: at least one scene must be walked")
    if not isinstance(beats, list) or not beats:
        errs.append("unit beats missing or empty: at least one beat must be walked")
    scenes = scenes if isinstance(scenes, list) else []
    beats = beats if isinstance(beats, list) else []
    if not all(isinstance(x, dict) and isinstance(x.get("id"), str)
               and x["id"].strip() for x in scenes + beats):
        # r6: bool/int scene ids 1 and true (bool==int) sealed.
        errs.append("unit scenes/beats must be lists of objects each with a "
                    "non-empty string id (bool/int ids refuse)")
        scenes = [x for x in scenes if isinstance(x, dict)]
        beats = [x for x in beats if isinstance(x, dict)]
    for name, rows in (("scene", scenes), ("beat", beats)):
        ids = [str(x.get("id")) for x in rows]
        if len(ids) != len(set(ids)):
            errs.append(f"duplicate {name} ids in unit file: "
                        f"{sorted({i for i in ids if ids.count(i) > 1})}")
    # r7: scene ids padded with spaces and matching padded beat
    # scene_ids sealed a pass; ids must be canonical (no leading or
    # trailing whitespace, no format characters, no homoglyphs).
    for name, rows in (("scene", scenes), ("beat", beats)):
        for x in rows:
            xid = x.get("id")
            if isinstance(xid, str) and xid != canon(xid):
                errs.append(f"{name} id {xid!r} is non-canonical "
                            "(padding or format characters refuse)")
    scene_id_set = {x.get("id") for x in scenes if isinstance(x.get("id"), str)}
    for b in beats:
        if isinstance(b.get("scene_id"), str) \
                and b["scene_id"] != canon(b["scene_id"]):
            errs.append(f"beat {b.get('id')} scene_id {b['scene_id']!r} "
                        "is non-canonical (padding or format characters)")
        if not isinstance(b.get("scene_id"), str) or b["scene_id"] not in scene_id_set:
            errs.append(f"beat {b.get('id')} scene_id {b.get('scene_id')!r} "
                        f"is a ghost (no such scene)")
    cov = one(ls, "coverage", errs)
    want_cov = f"scenes {len(scenes)}/{len(scenes)} beats {len(beats)}/{len(beats)}"
    if cov is not None and cov != want_cov:
        errs.append(f"coverage {cov!r} != {want_cov!r} (every scene and beat walked)")
    std = one(ls, "standards", errs)
    if std is not None:
        named = [s.strip() for s in std.split(",") if s.strip()]
        try:
            by_group, std_errs = std_ids(standards_file)
            errs += std_errs
        except Exception as e:
            by_group, errs = {}, errs + [f"standards file unreadable: {e}"]
        real = set().union(*by_group.values()) if by_group else set()
        # r6: one id planted in every group satisfied the group test;
        # an id belongs to exactly one injected group.
        for sid in sorted(real):
            where = [g for g in STD_GROUPS if sid in by_group.get(g, set())]
            if len(where) > 1:
                errs.append(f"standards id {sid} planted in groups {where}: "
                            "an id belongs to exactly one injected group")
        if not real:
            errs.append("standards file names no ids in the injected groups (STOP)")
        for g in STD_GROUPS:
            if not (set(named) & by_group.get(g, set())):
                errs.append(f"standards names no id from injected group {g}")
        bad = [s for s in named if s not in real]
        if bad:
            errs.append(f"standards ids not in injected groups: {bad}")
        if "S2" not in named or "S2" not in by_group.get("structure", set()):
            errs.append("standards must include S2 from the structure group "
                        "(audio is the only stored time)")
        if len(named) != len(set(named)):
            errs.append("standards ids duplicated")
    try:
        cfg = strict_json(config)
        entry = [u for u in cfg.get("units", []) if isinstance(u, dict)
                 and str(u.get("id")) == unit_id]
        if len(entry) != 1:
            errs.append(f"config lists {len(entry)} units with id {unit_id!r}, want 1")
        else:
            ef = str(entry[0].get("file") or "")
            cfg_dir = os.path.dirname(os.path.abspath(config))
            base = cfg.get("base") or "."
            cands = {os.path.normpath(ef),
                     os.path.normpath(os.path.join(cfg_dir, base, ef)),
                     os.path.normpath(os.path.join(cfg_dir, ef))}
            want = {os.path.normpath(unit_file), os.path.abspath(unit_file)}
            if not (cands & want):
                errs.append(f"config unit {unit_id} file {ef!r} is not exactly "
                            f"unit file {unit_file!r} (same basename is not enough)")
    except Exception as e:
        errs.append(f"config unreadable: {e}")
    defects = [l for l in ls if l.startswith("defect:")]
    if len(defects) != len(set(defects)):
        # r7: two identical defect lines sealed.
        errs.append("duplicate defect lines refuse")
    if v == "pass" and defects:
        errs.append(f"verdict pass with {len(defects)} defect lines")
    if v in ("change", "reject") and not defects:
        errs.append(f"verdict {v} with no defect lines")
    if defects:
        cat = catalog_ids(catalog)
        pages = pdf_pages(pdf)
        if pages is None:
            errs.append("final PDF page count unreadable")
        scene_ids = {str(s.get("id")) for s in scenes if isinstance(s, dict)}
        beat_by_id = {str(b.get("id")): b for b in beats if isinstance(b, dict)}
        for l in defects:
            m = DEFECT.match(l)
            if not m:
                errs.append(f"defect line not 'defect: scene=<id|none> beat=<id|none> "
                            f"path=/unit/... cite: p<page> <words> fix: <TYPE>': {l[:80]}")
                continue
            scene, beat, ptr, page, cite_words, fix = m.groups()
            if scene != "none" and scene not in scene_ids:
                errs.append(f"defect scene {scene!r} not in unit file")
            if beat != "none":
                if beat not in beat_by_id:
                    errs.append(f"defect beat {beat!r} not in unit file")
                elif scene != "none" and beat_by_id[beat].get("scene_id") not in (None, scene):
                    errs.append(f"defect beat {beat} scene_id "
                                f"{beat_by_id[beat].get('scene_id')!r} != scene {scene!r}")
            if len([x for x in ptr.split("/") if x]) < 2:
                errs.append(f"defect path {ptr} pinpoints nothing below /unit")
            elif not resolve_ptr(doc, ptr):
                errs.append(f"defect path {ptr} does not resolve in unit file")
            else:
                # r6: defect scene=S1 beat=B001 path=/unit/scenes/1/id
                # pointing into the other scene sealed. A scenes/beats
                # pointer must pinpoint the named scene/beat (and the
                # other named side must agree with it).
                # r7: path=/unit/id naming S1/B001 pinpointed neither,
                # and /unit/scenes/01/id, /unit/beats/00/id sealed: a
                # unit-level path requires scene=none beat=none, and
                # pointer indexes are canonical (no leading zero).
                parts = ptr.split("/")[1:]
                cur = doc
                for part in parts:
                    key = part.replace("~1", "/").replace("~0", "~")
                    if isinstance(cur, list):
                        if key.isdigit() and len(key) > 1 \
                                and key.startswith("0"):
                            errs.append(f"defect path {ptr} carries a "
                                        f"leading-zero pointer index {key!r}")
                        cur = cur[int(key)] if key.isdigit() \
                            and int(key) < len(cur) else None
                    elif isinstance(cur, dict):
                        cur = cur.get(key)
                    else:
                        cur = None
                if not (len(parts) >= 2 and parts[1] in ("scenes", "beats")):
                    if scene != "none" or beat != "none":
                        errs.append(f"defect path {ptr} pinpoints neither "
                                    "a scene nor a beat element but names "
                                    f"scene={scene} beat={beat} (a "
                                    "unit-level path requires scene=none "
                                    "beat=none)")
                elif len(parts) >= 2 and parts[1] in ("scenes", "beats"):
                    rows = scenes if parts[1] == "scenes" else beats
                    named = scene if parts[1] == "scenes" else beat
                    if len(parts) < 3 or not parts[2].isdigit() \
                            or int(parts[2]) >= len(rows):
                        errs.append(f"defect path {ptr} pinpoints no "
                                    f"{parts[1][:-1]} element (index required)")
                    else:
                        el = rows[int(parts[2])]
                        el_id = el.get("id") if isinstance(el, dict) else None
                        if named == "none" or el_id != named:
                            errs.append(f"defect path {ptr} is {parts[1][:-1]} "
                                        f"{el_id!r}, not the named {parts[1][:-1]} "
                                        f"{named!r} (path bound to scene/beat)")
                        if parts[1] == "scenes" and beat != "none" \
                                and beat in beat_by_id \
                                and beat_by_id[beat].get("scene_id") != el_id:
                            errs.append(f"defect path {ptr} scene {el_id!r} does "
                                        f"not contain named beat {beat!r}")
                        if parts[1] == "beats" and scene != "none" \
                                and isinstance(el, dict) \
                                and el.get("scene_id") != scene:
                            errs.append(f"defect path {ptr} beat {el_id!r} is in "
                                        f"scene {el.get('scene_id')!r}, not the "
                                        f"named scene {scene!r}")
            if pages is not None and not (1 <= int(page) <= pages):
                errs.append(f"defect cite p{page} outside final PDF 1..{pages}")
            if len({w.lower() for w in re.findall(r"[A-Za-z][A-Za-z'-]+", cite_words)}) < 3:
                errs.append(f"defect cite needs 3+ distinct words after p<page>: {l[:80]}")
            if fix not in cat or fix not in FIX_TYPES:
                errs.append(f"defect fix {fix!r} is not a catalog type that can "
                            f"change the unit JSON (or PDF-RAISE10)")
    return errs


def negated_result(text):
    text = canon(text).replace("’", "'").replace("‘", "'").lower()
    if re.search(r"\b(failed|fail|failure|failing|error|blocked|aborted|"
                 r"incomplete|unfinished|unsuccessful|unreviewed|unchecked|"
                 r"skipped|omitted)\b", text):
        return True
    toks = re.findall(r"[a-z]+(?:'[a-z]+)?", text)
    negators = {"not", "never", "no", "nothing", "none", "hardly",
                "barely", "scarcely", "without", "wasnt", "didnt",
                "hasnt", "havent", "isnt", "arent", "dont", "doesnt",
                "couldnt", "wouldnt", "cant", "wont"}
    verbs = {"review", "reviews", "reviewed", "reviewing", "done",
             "complete", "completed", "completing", "finish", "finished",
             "finishing", "check", "checked", "checking", "perform",
             "performed", "performing", "happen", "happened", "happening",
             "walk", "walked", "walking", "start", "started", "starting",
             "begun", "conducted", "examined", "inspected", "verified",
             "assessed", "carried"}
    governed = {"defect", "defects", "error", "errors", "issue",
                "issues", "problem", "problems", "finding", "findings",
                "fault", "faults", "change", "changes", "fix", "fixes",
                "action", "wrong", "amiss", "discrepancy", "discrepancies"}
    for i, tok in enumerate(toks):
        if tok not in negators and not tok.endswith("n't"):
            continue
        # "no defects found reviewing…" / "not a single defect in
        # review": the negation governs the defect noun, which comes
        # before any reviewing verb — honest, keep scanning.
        after = toks[i + 1:]
        first_verb = next((j for j, t in enumerate(after) if t in verbs),
                          None)
        if any(t in governed for t in after[:4]) and (
                first_verb is None
                or min(j for j, t in enumerate(after[:4])
                       if t in governed) < first_verb):
            continue
        if first_verb is not None:
            return True
        # "unit reviewed hardly at all": hardly/barely right after
        # the verb negates it too.
        if tok in ("hardly", "barely", "scarcely") and any(
                t in verbs for t in toks[max(0, i - 2):i]):
            return True
    return False


def note(path, review, instance, sha):
    errs = []
    if not re.fullmatch(r"[0-9a-f]{40}", sha or ""):
        return [f"--sha {sha!r} is not a 40-hex sha"]
    ls = [l for l in lines(path) if l.strip()]
    key_only(ls, ("instance", "sha", "verdict", "result"), errs,
             header=f"# {instance}-review")
    vals = {k: one(ls, k, errs) for k in ("instance", "sha", "verdict", "result")}
    if vals["instance"] is not None and vals["instance"] != instance:
        errs.append(f"instance {vals['instance']!r} != {instance!r}")
    if vals["sha"] is not None and vals["sha"] != sha:
        errs.append(f"note sha {vals['sha']!r} != {sha!r}")
    if vals["verdict"] is not None and vals["verdict"] not in VERDICTS:
        errs.append(f"note verdict {vals['verdict']!r} not in {VERDICTS}")
    rerrs = []
    rls = [l for l in lines(review) if l.strip()]
    key_only(rls, ("sha", "verdict", "coverage", "standards", "defect"), rerrs)
    rv = one(rls, "verdict", rerrs)
    if rerrs:
        errs.append(f"review file verdict not sole: {rerrs}")
    elif vals["verdict"] is not None and vals["verdict"] != rv:
        errs.append(f"note verdict {vals['verdict']!r} != review verdict {rv!r} (exact)")
    if vals["result"] is not None:
        if len({w.lower() for w in vals["result"].split()}) < 3:
            errs.append("result needs 3+ distinct words")
        # r6: "review not done at all" sealed. r7: the negation
        # patterns allowed at most two words between negator and verb,
        # so "review was not in any way done", "nothing at all was
        # reviewed", "review did not happen", "unit hardly reviewed"
        # and a curly-apostrophe "wasn’t reviewed" all sealed. A
        # negation anywhere before the reviewing verb refuses, while
        # "no defects found" stays honest: a negation governing a
        # defect noun (no defects/errors/changes…) is not negating
        # the reviewing itself.
        if negated_result(vals["result"]):
            errs.append("result is a FAILED or negated result on a submit note "
                        "(no review happened)")
    return errs


def fm_of(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not m:
        return {}, ["no front matter"]
    try:
        import yaml

        class StrictLoader(yaml.SafeLoader):
            """r6: duplicate detection scanned only plain column-0 keys,
            so quoted "type_id":, space-before-colon type_id :, quoted
            "lifecycle":, nested scope duplicates and flow-mapping scope
            duplicates hid a maker under YAML last-wins. Refuse duplicate
            keys at any mapping level in any spelling."""

            def construct_mapping(self, node, deep=False):
                self.flatten_mapping(node)
                seen = []
                for key_node, _ in node.value:
                    key = self.construct_object(key_node, deep=True)
                    if any(key == s and type(key) is type(s) or key is s
                           for s in seen) or key in seen:
                        raise ValueError(
                            f"duplicate front-matter key {key!r} "
                            "(any spelling, any level)")
                    seen.append(key)
                return super().construct_mapping(node, deep=deep)

        fm = yaml.load(m.group(1), Loader=StrictLoader) or {}
    except Exception as e:
        return {}, [f"front matter unreadable: {e}"]
    if not isinstance(fm, dict):
        return {}, ["front matter is not a mapping"]
    return fm, []


def claim(path, worker, instances_dir=None):
    fm, errs = fm_of(path)
    chain = fm.get("chain_makers")
    if not isinstance(chain, list) or not chain or \
            not all(isinstance(x, str) and x.strip() for x in chain):
        errs.append("chain_makers missing or empty: reviewer-not-maker cannot be enforced")
        chain = []
    # r7: padding, zero-width/format characters and homoglyphs in any
    # identity hid the maker; compare canonical forms and refuse a
    # value that differs from its canon.
    for c in chain:
        if c != canon(c):
            errs.append(f"chain_makers entry {c!r} is non-canonical "
                        "maker identity (padding/format/homoglyph refuses)")
    chain = {canon(c) for c in chain}
    if len({c.casefold() for c in chain}) != len(chain):
        errs.append("chain_makers carries case-variant duplicates "
                    "(non-canonical maker identity refuses)")
    for k in ("claimed_by", "maker_run"):
        if fm.get(k) not in (None, "") and not isinstance(fm.get(k), str):
            errs.append(f"{k} {fm.get(k)!r} is not a string maker identity")
        elif isinstance(fm.get(k), str) and fm[k] and fm[k] != canon(fm[k]):
            errs.append(f"{k} {fm[k]!r} is non-canonical maker identity "
                        "(padding/format/homoglyph refuses)")
    if worker != canon(worker):
        errs.append(f"--worker {worker!r} is non-canonical maker identity "
                    "(padding/format/homoglyph refuses)")
    who = {canon(worker),
           canon(fm["claimed_by"]) if isinstance(fm.get("claimed_by"), str) else "",
           canon(fm["maker_run"]) if isinstance(fm.get("maker_run"), str) else ""
           } - {""}
    if not canon(worker):
        errs.append("--worker empty")
    hit = sorted(who & chain)
    if hit:
        errs.append(f"reviewer {hit} made part of this unit's JSON (chain_makers)")
    # r6: worker RUN-MAKER against chain_makers run-maker sealed; a case
    # variant of a maker is the maker, non-canonical identity refuses.
    folded = {c.casefold(): c for c in chain}
    variant = sorted(w for w in who if w.casefold() in folded and w not in chain)
    if variant:
        errs.append(f"reviewer {variant} is a case variant of chain_makers "
                    f"{[folded[w.casefold()] for w in variant]} "
                    "(non-canonical maker identity refuses)")
    scope = fm.get("scope")
    if not isinstance(scope, dict):
        errs.append(f"scope {scope!r} is not a mapping: chain_makers "
                    "cannot be verified against registry")
        unit = ""
    elif not isinstance(scope.get("unit"), str) or not canon(scope["unit"]):
        errs.append(f"scope.unit {scope.get('unit')!r} is not a non-empty "
                    "string: chain_makers cannot be verified")
        unit = ""
    else:
        if scope["unit"] != canon(scope["unit"]):
            errs.append(f"scope.unit {scope['unit']!r} is non-canonical "
                        "identity (padding/format/homoglyph refuses)")
        unit = canon(scope["unit"])
    reg = instances_dir or os.path.dirname(os.path.abspath(path))
    if not unit:
        pass  # named scope refusal above
    elif not os.path.isdir(reg):
        errs.append(f"instances registry {reg} missing")
    else:
        dead = {"CANCELLED", "INVALIDATED", "REJECTED", "FAILED", "KILLED"}
        registry = set()
        for dirpath, _dirs, files in os.walk(reg):
            for f in sorted(files):
                # r6: a maker instance named .markdown was invisible.
                if not f.lower().endswith((".md", ".markdown")):
                    continue
                opath = os.path.join(dirpath, f)
                if os.path.abspath(opath) == os.path.abspath(path):
                    continue
                ofm, oerrs = fm_of(opath)
                if oerrs:
                    # duplicate type_id/lifecycle can hide a maker: refuse,
                    # never discard registry front-matter errors
                    errs.append(f"registry instance {f} front matter refused "
                                f"{oerrs}: maker cannot be ruled out")
                    continue
                tid = ofm.get("type_id")
                if not isinstance(tid, str):
                    # r7: integer type_id 42 hid the maker and a list
                    # type_id crashed with a traceback; a non-string
                    # type_id cannot rule out a maker, refuse named.
                    errs.append(f"registry instance {f} type_id {tid!r} "
                                "is not a string: maker cannot be ruled out")
                    continue
                if canon(tid).upper() in MAKER_TYPES \
                        and tid not in MAKER_TYPES:
                    # r6 lowercase; r7 trailing-space / zero-width /
                    # homoglyph BEAT-CREATE hid the maker.
                    errs.append(f"registry instance {f} type_id {tid!r} is a "
                                "non-canonical maker type (padding/format/"
                                "homoglyph/case variant refuses)")
                    continue
                if tid not in MAKER_TYPES:
                    continue
                life = ofm.get("lifecycle")
                if isinstance(life, str) and life.strip().upper() in dead \
                        and life.strip() not in dead:
                    errs.append(f"registry instance {f} lifecycle {life!r} is "
                                "non-canonical (case variant refuses)")
                    continue
                if str(life or "").strip() in dead:
                    continue
                oscope = ofm.get("scope")
                if not isinstance(oscope, dict):
                    # r7: bare-string scope "unit-07" hid the maker.
                    errs.append(f"registry instance {f} scope {oscope!r} "
                                "is not a mapping: maker unit cannot be "
                                "ruled out")
                    continue
                ou = oscope.get("unit")
                if not isinstance(ou, str) or not canon(ou):
                    errs.append(f"registry instance {f} scope.unit {ou!r} "
                                "is not a non-empty string: maker unit "
                                "cannot be ruled out")
                    continue
                if canon(ou).casefold() != unit.casefold():
                    continue  # a different unit's maker
                if ou != unit:
                    # r7: zero-width/padded/homoglyph/case scope.unit.
                    errs.append(f"registry instance {f} scope.unit {ou!r} "
                                f"is a non-canonical form of {unit!r} "
                                "(padding/format/homoglyph/case refuses)")
                    continue
                for k in ("maker_run", "claimed_by"):
                    if ofm.get(k) not in (None, "") \
                            and not isinstance(ofm.get(k), str):
                        errs.append(f"registry instance {f} {k} {ofm.get(k)!r} "
                                    "is not a string maker identity")
                    elif isinstance(ofm.get(k), str) and ofm[k] \
                            and ofm[k] != canon(ofm[k]):
                        errs.append(f"registry instance {f} {k} {ofm[k]!r} "
                                    "is non-canonical maker identity "
                                    "(padding/format/homoglyph refuses)")
                maker_raw = ofm.get("maker_run") or ofm.get("claimed_by") or ""
                maker = canon(maker_raw) if isinstance(maker_raw, str) else ""
                if not maker:
                    errs.append(f"anonymous maker instance {f} ({ofm.get('type_id')}) "
                                f"for {unit}: empty maker_run and claimed_by")
                else:
                    registry.add(maker)
        omitted = sorted(registry - chain)
        if omitted:
            errs.append(f"chain_makers omits registry JSON makers {omitted} for {unit}")
    return errs


def selftest():
    d = tempfile.mkdtemp(prefix="json_review_check_")
    sha = "a" * 40
    unit = {"schema": "compartments/3", "unit": {"id": "unit-07",
            "scenes": [{"id": "S1", "background": None}],
            "beats": [{"id": "B001", "scene_id": "S1", "audio": {}},
                      {"id": "B002", "scene_id": "S1", "audio": {}}]}}
    uf = os.path.join(d, "unit-07.json"); json.dump(unit, open(uf, "w"))
    cfg = os.path.join(d, "config.json")
    json.dump({"units": [{"id": "unit-07", "file": uf}]}, open(cfg, "w"))
    std = os.path.join(d, "standards.json")
    json.dump({"transcript": [{"id": "T1"}], "audio": [{"id": "A2"}],
               "visual": [{"id": "V6"}], "structure": [{"id": "S2"}, {"id": "S3"}]},
              open(std, "w"))
    pdf = os.path.join(d, "final.pdf")
    open(pdf, "wb").write(b"%PDF-1.4\n1 0 obj<</Type /Page>>endobj\n"
                          b"2 0 obj<</Type /Page>>endobj\n%%EOF\n")
    cat = os.path.join(d, "catalog"); os.makedirs(os.path.join(cat, "json"))
    open(os.path.join(cat, "json", "SCENE-FILL.md"), "w").write(
        "---\ntype_id: SCENE-FILL\n---\n")
    open(os.path.join(cat, "json", "JSON-REVIEW.md"), "w").write(
        "---\ntype_id: JSON-REVIEW\n---\n")
    good_defect = ("defect: scene=S1 beat=B001 path=/unit/beats/0/scene_id "
                   "cite: p2 panel shows void background fix: SCENE-FILL")
    base = [f"sha: {sha}", "coverage: scenes 1/1 beats 2/2",
            "standards: T1,A2,V6,S2,S3"]

    def w(name, text):
        p = os.path.join(d, name); open(p, "w").write(text); return p

    def V(name, ls):
        return verdict(w(name, "\n".join(ls) + "\n"), sha, uf, "unit-07",
                       cfg, pdf, std, cat)

    cases = [
        ("honest pass", V("v1.md", base + ["verdict: pass"]), True),
        ("honest change", V("v2.md", base + ["verdict: change", good_defect]), True),
        ("dup verdict pass+change", V("v3.md", base + ["verdict: pass", "verdict: change"]), False),
        ("dup verdict change+pass no defect", V("v4.md", base + ["verdict: change", "verdict: pass"]), False),
        ("dup sha good+banana", V("v5.md", base + [f"sha: {'b'*40}", "verdict: pass"]), False),
        ("sha prefix-extension", V("v6.md", [f"sha: {sha}x"] + base[1:] + ["verdict: pass"]), False),
        ("sha trailing words", V("v7.md", [f"sha: {sha} reviewed"] + base[1:] + ["verdict: pass"]), False),
        ("empty sha", V("v8.md", ["sha:"] + base[1:] + ["verdict: pass"]), False),
        ("pass plus defect", V("v9.md", base + ["verdict: pass", good_defect]), False),
        ("good plus garbage defect", V("v10.md", base + ["verdict: change", good_defect, "defect: garbage"]), False),
        ("fix FAKE-TYPE", V("v11.md", base + ["verdict: change", good_defect.replace("SCENE-FILL", "FAKE-TYPE")]), False),
        ("fix BANANA", V("v12.md", base + ["verdict: change", good_defect.replace("SCENE-FILL", "BANANA")]), False),
        ("cite banana", V("v13.md", base + ["verdict: change", good_defect.replace("cite: p2 panel shows void background", "cite: banana")]), False),
        ("cite page outside pdf", V("v14.md", base + ["verdict: change", good_defect.replace("p2", "p99")]), False),
        ("reject without defect", V("v15.md", base + ["verdict: reject"]), False),
        ("coverage short", V("v16.md", [base[0], "coverage: scenes 1/1 beats 1/2", base[2], "verdict: pass"]), False),
        ("standards missing S2", V("v17.md", [base[0], base[1], "standards: T1,A2", "verdict: pass"]), False),
        ("standards invented id", V("v18.md", [base[0], base[1], "standards: S2,V99", "verdict: pass"]), False),
        ("defect beat invented", V("v19.md", base + ["verdict: change", good_defect.replace("B001", "B999")]), False),
        ("defect path unresolved", V("v20.md", base + ["verdict: change", good_defect.replace("/unit/beats/0/scene_id", "/unit/beats/9/scene_id")]), False),
    ]
    # config pointing elsewhere
    cfg2 = os.path.join(d, "config2.json")
    json.dump({"units": [{"id": "unit-07", "file": "elsewhere/unit-99.json"}]},
              open(cfg2, "w"))
    cases.append(("config lists other file",
                  verdict(w("v21.md", "\n".join(base + ["verdict: pass"]) + "\n"),
                          sha, uf, "unit-07", cfg2, pdf, std, cat), False))
    # note cases
    rev = w("rev.md", "\n".join(base + ["verdict: change", good_defect]) + "\n")
    rev_dup = w("revdup.md", "\n".join(base + ["verdict: pass", "verdict: change"]) + "\n")
    rev_banana = w("revbanana.md", "\n".join(base + ["verdict: banana"]) + "\n")

    def N(name, ls, review=rev):
        return note(w(name, "\n".join(ls) + "\n"), review, "JR-1", sha)

    nb = ["# JR-1-review", "instance: JR-1", f"sha: {sha}",
          "verdict: change", "result: unit json reviewed against pdf"]
    cases += [
        ("honest note", N("n1.md", nb), True),
        ("note dup verdict", N("n2.md", nb + ["verdict: pass"]), False),
        ("note extra result FAILED", N("n3.md", nb + ["result: FAILED"]), False),
        ("note dup sha", N("n4.md", nb + [f"sha: {sha}"]), False),
        ("note verdict mismatch", N("n5.md", [l.replace("change", "pass") for l in nb]), False),
        ("dup review verdict, note pass", N("n6.md", [l.replace("change", "pass") for l in nb], rev_dup), False),
        ("dup review verdict, note change", N("n7.md", nb, rev_dup), False),
        ("verdict banana both", N("n8.md", [l.replace("change", "banana") for l in nb], rev_banana), False),
        ("note sha extension", N("n9.md", [l + "x" if l.startswith("sha:") else l for l in nb]), False),
    ]
    # claim cases
    reg = os.path.join(d, "instances"); os.makedirs(reg)
    open(os.path.join(reg, "maker1.md"), "w").write(
        "---\ntype_id: SCENE-FILL\nlifecycle: DONE\nmaker_run: run-maker\n"
        "scope: {unit: unit-07}\n---\n")
    def I(name, chain, claimed=""):
        return w(name, "---\ntype_id: JSON-REVIEW\nlifecycle: CLAIMABLE\n"
                 f"claimed_by: {claimed}\nscope: {{unit: unit-07}}\n"
                 f"chain_makers: {chain}\n---\n")
    cases += [
        ("honest claim", claim(I("i1.md", "[run-maker]"), "run-reviewer", reg), True),
        ("worker is maker", claim(I("i2.md", "[run-maker]"), "run-maker", reg), False),
        ("chain omits registry maker", claim(I("i3.md", "[run-other]"), "run-reviewer", reg), False),
        ("empty chain", claim(I("i4.md", "[]"), "run-reviewer", reg), False),
        ("claimed_by is maker", claim(I("i5.md", "[run-maker]", "run-maker"), "run-reviewer", reg), False),
    ]

    # ---- r5 plants ----
    open(os.path.join(cat, "json", "OPS-COMMS.md"), "w").write(
        "---\ntype_id: OPS-COMMS\n---\n")
    cfg_same = os.path.join(d, "config_same.json")
    json.dump({"units": [{"id": "unit-07", "file": "elsewhere/unit-07.json"}]},
              open(cfg_same, "w"))
    pdf_orphan = os.path.join(d, "orphan.pdf")
    open(pdf_orphan, "wb").write(
        b"%PDF-1.4\n1 0 obj<</Type /Pages /Count 2>>endobj\n"
        b"2 0 obj<</Type /Page>>endobj\n3 0 obj<</Type /Page>>endobj\n"
        b"4 0 obj<</Type /Page>>endobj\n%%EOF\n")
    uf_dup = w("unit_dup.json",
               '{"unit": {"id": "x", "scenes": [], "beats": []},'
               ' "unit": {"id": "unit-07", "scenes": [{"id": "S1"}],'
               ' "beats": [{"id": "B001", "scene_id": "S1"},'
               ' {"id": "B002", "scene_id": "S1"}]}}')
    cfg_dup = os.path.join(d, "config_dup.json")
    json.dump({"units": [{"id": "unit-07", "file": uf_dup}]}, open(cfg_dup, "w"))
    ghost = json.loads(json.dumps(unit))
    ghost["unit"]["scenes"].append({"id": "S1"})
    ghost["unit"]["beats"][0]["scene_id"] = "GHOST"
    uf_ghost = os.path.join(d, "unit_ghost.json"); json.dump(ghost, open(uf_ghost, "w"))
    cfg_ghost = os.path.join(d, "config_ghost.json")
    json.dump({"units": [{"id": "unit-07", "file": uf_ghost}]}, open(cfg_ghost, "w"))
    cases += [
        ("indented dup verdict", V("r5a.md", base + ["verdict: pass", "  verdict: change"]), False),
        ("capital Defect under pass", V("r5b.md", base + ["verdict: pass", "Defect: scene=S1"]), False),
        ("banana FAILED prose", V("r5c.md", base + ["verdict: pass", "banana FAILED nothing"]), False),
        ("standards S2 alone", V("r5d.md", [base[0], base[1], "standards: S2", "verdict: pass"]), False),
        ("defect path=/unit", V("r5e.md", base + ["verdict: change", good_defect.replace("/unit/beats/0/scene_id", "/unit")]), False),
        ("defect fix OPS-COMMS", V("r5f.md", base + ["verdict: change", good_defect.replace("SCENE-FILL", "OPS-COMMS")]), False),
        ("config same basename elsewhere",
         verdict(w("r5g.md", "\n".join(base + ["verdict: pass"]) + "\n"),
                 sha, uf, "unit-07", cfg_same, pdf, std, cat), False),
        ("orphan page cite p3 on 2-page pdf",
         verdict(w("r5h.md", "\n".join(base + ["verdict: change",
                 good_defect.replace("cite: p2", "cite: p3")]) + "\n"),
                 sha, uf, "unit-07", cfg, pdf_orphan, std, cat), False),
        ("duplicate unit JSON keys",
         verdict(w("r5i.md", "\n".join(base + ["verdict: pass"]) + "\n"),
                 sha, uf_dup, "unit-07", cfg_dup, pdf, std, cat), False),
        ("duplicate scene ids + ghost scene_id",
         verdict(w("r5j.md", "\n".join(base + ["verdict: pass"]) + "\n"),
                 sha, uf_ghost, "unit-07", cfg_ghost, pdf, std, cat), False),
        ("note lowercase failed result",
         N("r5k.md", nb[:-1] + ["result: failed nothing reviewed at all"]), False),
        ("note FAILED prose line",
         N("r5l.md", nb + ["the verdict is pass and this FAILED"]), False),
    ]
    # sha-bound inputs: real git repo, honest then swapped unit bytes
    repo = os.path.join(d, "repo"); os.makedirs(repo)
    for src, name in ((uf, "unit-07.json"), (pdf, "final.pdf"), (std, "standards.json")):
        open(os.path.join(repo, name), "wb").write(open(src, "rb").read())
    json.dump({"units": [{"id": "unit-07", "file": "unit-07.json"}]},
              open(os.path.join(repo, "config.json"), "w"))
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    subprocess.run(["git", "-C", repo, "init", "-q"], check=True, env=env)
    subprocess.run(["git", "-C", repo, "add", "-A"], check=True, env=env)
    subprocess.run(["git", "-C", repo, "commit", "-qm", "x"], check=True, env=env)
    sha2 = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"],
                          capture_output=True, text=True, env=env).stdout.strip()
    def VR(name):
        ls = [f"sha: {sha2}", base[1], base[2], "verdict: pass"]
        return verdict(w(name, "\n".join(ls) + "\n"), sha2,
                       os.path.join(repo, "unit-07.json"), "unit-07",
                       os.path.join(repo, "config.json"),
                       os.path.join(repo, "final.pdf"),
                       os.path.join(repo, "standards.json"), cat, repo)
    cases.append(("sha-bound honest", VR("r5m.md"), True))
    swapped = json.loads(json.dumps(unit)); swapped["unit"]["scenes"][0]["background"] = "x"
    json.dump(swapped, open(os.path.join(repo, "unit-07.json"), "w"))
    cases.append(("swapped unit bytes under same sha", VR("r5n.md"), False))
    # claim r5 plants, each in its own registry
    def regcase(name, maker_text, chain="[run-maker]", worker="run-reviewer",
                fname="maker.md"):
        rd = os.path.join(d, "reg_" + name); os.makedirs(rd)
        open(os.path.join(rd, fname), "w").write(maker_text)
        return claim(I("i_" + name + ".md", chain), worker, rd)
    cases += [
        ("UNIT-AUDIO-FEEL maker is reviewer",
         regcase("feel", "---\ntype_id: UNIT-AUDIO-FEEL\nlifecycle: DONE\n"
                 "maker_run: run-feel\nscope: {unit: unit-07}\n---\n",
                 worker="run-feel"), False),
        ("UNIT-FINAL100 maker omitted",
         regcase("final", "---\ntype_id: UNIT-FINAL100\nlifecycle: DONE\n"
                 "maker_run: run-final\nscope: {unit: unit-07}\n---\n"), False),
        ("UNIT-AUDIO-PASS maker omitted",
         regcase("pass", "---\ntype_id: UNIT-AUDIO-PASS\nlifecycle: DONE\n"
                 "maker_run: run-pass\nscope: {unit: unit-07}\n---\n"), False),
        ("duplicate type_id hides BEAT-CREATE maker",
         regcase("duptype", "---\ntype_id: BEAT-CREATE\ntype_id: OPS-COMMS\n"
                 "lifecycle: DONE\nmaker_run: run-beat\nscope: {unit: unit-07}\n---\n"), False),
        ("duplicate lifecycle KILLED hides maker",
         regcase("duplife", "---\ntype_id: BEAT-CREATE\nlifecycle: DONE\n"
                 "lifecycle: KILLED\nmaker_run: run-beat\nscope: {unit: unit-07}\n---\n"), False),
        ("anonymous maker",
         regcase("anon", "---\ntype_id: BEAT-CREATE\nlifecycle: DONE\n"
                 "maker_run: \nclaimed_by: \nscope: {unit: unit-07}\n---\n"), False),
    ]
    # ---- r6 plants ----
    def unit_case(name, doc, cov, extra=()):
        p = os.path.join(d, name + ".json"); json.dump(doc, open(p, "w"))
        c = os.path.join(d, name + "_cfg.json")
        json.dump({"units": [{"id": "unit-07", "file": p}]}, open(c, "w"))
        ls = [base[0], cov, base[2], "verdict: pass" if not extra else "verdict: change"] + list(extra)
        return verdict(w(name + ".md", "\n".join(ls) + "\n"),
                       sha, p, "unit-07", c, pdf, std, cat)
    two = json.loads(json.dumps(unit))
    two["unit"]["scenes"].append({"id": "S2", "background": None})
    boolids = {"schema": "compartments/3", "unit": {"id": "unit-07",
               "scenes": [{"id": 1}, {"id": True}],
               "beats": [{"id": "B001", "scene_id": 1},
                         {"id": "B002", "scene_id": True}]}}
    std_planted = os.path.join(d, "standards_planted.json")
    json.dump({g: [{"id": "T1"}] for g in
               ("transcript", "audio", "visual")} |
              {"structure": [{"id": "T1"}, {"id": "S2"}]},
              open(std_planted, "w"))
    cases += [
        ("empty unit coverage 0/0 pass",
         unit_case("r6empty", {"schema": "compartments/3", "unit":
                   {"id": "unit-07", "scenes": [], "beats": []}},
                   "coverage: scenes 0/0 beats 0/0"), False),
        ("unit with no scenes/beats keys",
         unit_case("r6nokeys", {"schema": "compartments/3",
                   "unit": {"id": "unit-07"}},
                   "coverage: scenes 0/0 beats 0/0"), False),
        ("internal unit id banana",
         unit_case("r6banana", {"schema": "compartments/3", "unit":
                   {"id": "banana", "scenes": [{"id": "S1"}],
                    "beats": [{"id": "B001", "scene_id": "S1"}]}},
                   "coverage: scenes 1/1 beats 1/1"), False),
        ("bool/int scene ids",
         unit_case("r6bool", boolids, "coverage: scenes 2/2 beats 2/2"), False),
        ("defect path into other scene",
         unit_case("r6other", two, "coverage: scenes 2/2 beats 2/2",
                   [good_defect.replace("/unit/beats/0/scene_id",
                                        "/unit/scenes/1/id")]), False),
        ("defect path into other beat",
         unit_case("r6otherbeat", two, "coverage: scenes 2/2 beats 2/2",
                   [good_defect.replace("/unit/beats/0/scene_id",
                                        "/unit/beats/1/scene_id")]), False),
        ("defect scene path naming no scene",
         unit_case("r6noscene", two, "coverage: scenes 2/2 beats 2/2",
                   [good_defect.replace("scene=S1", "scene=none")
                    .replace("/unit/beats/0/scene_id", "/unit/scenes/0/id")]), False),
        ("defect path bound to named scene passes",
         unit_case("r6bound", two, "coverage: scenes 2/2 beats 2/2",
                   [good_defect.replace("/unit/beats/0/scene_id",
                                        "/unit/scenes/0/id")]), True),
        ("standards id planted in all groups",
         verdict(w("r6std.md", "\n".join(
             [base[0], base[1], "standards: T1,S2", "verdict: pass"]) + "\n"),
             sha, uf, "unit-07", cfg, pdf, std_planted, cat), False),
        ("note result review not done",
         N("r6a.md", nb[:-1] + ["result: review not done at all"]), False),
        ("note result nothing reviewed",
         N("r6b.md", nb[:-1] + ["result: nothing reviewed here today"]), False),
        ("note result no defects found passes",
         N("r6c.md", nb[:-1] + ["result: no defects found reviewing unit"]), True),
        ("quoted duplicate type_id hides maker",
         regcase("qtype", '---\ntype_id: BEAT-CREATE\n"type_id": OPS-COMMS\n'
                 "lifecycle: DONE\nmaker_run: run-beat\n"
                 "scope: {unit: unit-07}\n---\n"), False),
        ("space-before-colon duplicate type_id",
         regcase("stype", "---\ntype_id: BEAT-CREATE\ntype_id : OPS-COMMS\n"
                 "lifecycle: DONE\nmaker_run: run-beat\n"
                 "scope: {unit: unit-07}\n---\n"), False),
        ("quoted duplicate lifecycle KILLED",
         regcase("qlife", '---\ntype_id: BEAT-CREATE\nlifecycle: DONE\n'
                 '"lifecycle": KILLED\nmaker_run: run-beat\n'
                 "scope: {unit: unit-07}\n---\n"), False),
        ("nested scope unit duplicate",
         regcase("nscope", "---\ntype_id: BEAT-CREATE\nlifecycle: DONE\n"
                 "maker_run: run-beat\nscope:\n  unit: unit-07\n"
                 "  unit: other-unit\n---\n"), False),
        ("flow-mapping scope unit duplicate",
         regcase("fscope", "---\ntype_id: BEAT-CREATE\nlifecycle: DONE\n"
                 "maker_run: run-beat\n"
                 "scope: {unit: unit-07, unit: other-unit}\n---\n"), False),
        ("lowercase maker type_id",
         regcase("lowtype", "---\ntype_id: beat-create\nlifecycle: DONE\n"
                 "maker_run: run-beat\nscope: {unit: unit-07}\n---\n"), False),
        ("maker instance .markdown extension",
         regcase("mdext", "---\ntype_id: BEAT-CREATE\nlifecycle: DONE\n"
                 "maker_run: run-beat\nscope: {unit: unit-07}\n---\n",
                 fname="maker.markdown"), False),
        ("worker case variant of maker",
         regcase("wcase", "---\ntype_id: SCENE-FILL\nlifecycle: DONE\n"
                 "maker_run: run-maker\nscope: {unit: unit-07}\n---\n",
                 worker="RUN-MAKER"), False),
    ]
    # ---- r7 plants ----
    padded = {"schema": "compartments/3", "unit": {"id": "unit-07",
              "scenes": [{"id": " S1 "}],
              "beats": [{"id": "B001", "scene_id": " S1 "},
                        {"id": "B002", "scene_id": " S1 "}]}}
    zwbeat = json.loads(json.dumps(unit))
    zwbeat["unit"]["beats"][0]["id"] = "B001​"
    std_dup = os.path.join(d, "standards_dup.json")
    json.dump({"transcript": [{"id": "T1"}, {"id": "T1"}],
               "audio": [{"id": "A2"}], "visual": [{"id": "V6"}],
               "structure": [{"id": "S2"}, {"id": "S3"}]}, open(std_dup, "w"))
    unit_defect = ("defect: scene=none beat=none path=/unit/id "
                   "cite: p2 panel shows void background fix: SCENE-FILL")
    cases += [
        ("defect unit path naming scene/beat",
         V("r7a.md", base + ["verdict: change",
           good_defect.replace("/unit/beats/0/scene_id", "/unit/id")]), False),
        ("defect unit-level none/none passes",
         V("r7b.md", base + ["verdict: change", unit_defect]), True),
        ("defect leading-zero scenes index",
         unit_case("r7lz1", two, "coverage: scenes 2/2 beats 2/2",
                   [good_defect.replace("scene=S1 beat=B001",
                                        "scene=S2 beat=none")
                    .replace("/unit/beats/0/scene_id",
                             "/unit/scenes/01/id")]), False),
        ("defect leading-zero beats index",
         V("r7c.md", base + ["verdict: change",
           good_defect.replace("/unit/beats/0/scene_id",
                               "/unit/beats/00/scene_id")]), False),
        ("duplicate defect lines",
         V("r7d.md", base + ["verdict: change", good_defect, good_defect]),
         False),
        ("padded scene ids with padded scene_id",
         unit_case("r7pad", padded, "coverage: scenes 1/1 beats 2/2"), False),
        ("zero-width beat id",
         unit_case("r7zw", zwbeat, "coverage: scenes 1/1 beats 2/2"), False),
        ("duplicate standards id inside group",
         verdict(w("r7std.md", "\n".join(base + ["verdict: pass"]) + "\n"),
                 sha, uf, "unit-07", cfg, pdf, std_dup, cat), False),
        ("note review was not in any way done",
         N("r7n1.md", nb[:-1] + ["result: review was not in any way done today"]), False),
        ("note nothing at all was reviewed",
         N("r7n2.md", nb[:-1] + ["result: nothing at all was reviewed today"]), False),
        ("note no review at all happened",
         N("r7n3.md", nb[:-1] + ["result: no review at all happened today"]), False),
        ("note review did not happen",
         N("r7n4.md", nb[:-1] + ["result: review did not happen at all today"]), False),
        ("note unit hardly reviewed",
         N("r7n5.md", nb[:-1] + ["result: unit hardly reviewed against pdf today"]), False),
        ("note unit barely checked",
         N("r7n6.md", nb[:-1] + ["result: unit barely checked against pdf today"]), False),
        ("note curly-apostrophe wasnt reviewed",
         N("r7n7.md", nb[:-1] + ["result: unit wasn’t reviewed against pdf"]), False),
        ("note review done no defects found passes",
         N("r7n8.md", nb[:-1] + ["result: review done no defects found today"]), True),
        ("maker type_id trailing space",
         regcase("tspace", '---\ntype_id: "BEAT-CREATE "\nlifecycle: DONE\n'
                 "maker_run: run-beat\nscope: {unit: unit-07}\n---\n"), False),
        ("maker type_id zero-width",
         regcase("tzw", '---\ntype_id: "BEAT-CREATE​"\nlifecycle: DONE\n'
                 "maker_run: run-beat\nscope: {unit: unit-07}\n---\n"), False),
        ("maker type_id integer 42",
         regcase("tint", "---\ntype_id: 42\nlifecycle: DONE\n"
                 "maker_run: run-beat\nscope: {unit: unit-07}\n---\n"), False),
        ("maker type_id list no crash",
         regcase("tlist", "---\ntype_id: [BEAT-CREATE]\nlifecycle: DONE\n"
                 "maker_run: run-beat\nscope: {unit: unit-07}\n---\n"), False),
        ("maker bare-string scope",
         regcase("sscope", "---\ntype_id: BEAT-CREATE\nlifecycle: DONE\n"
                 "maker_run: run-beat\nscope: unit-07\n---\n"), False),
        ("maker zero-width scope.unit",
         regcase("szw", '---\ntype_id: BEAT-CREATE\nlifecycle: DONE\n'
                 'maker_run: run-beat\nscope: {unit: "unit-07​"}\n---\n'),
         False),
        ("worker zero-width is maker",
         regcase("wzw", "---\ntype_id: SCENE-FILL\nlifecycle: DONE\n"
                 "maker_run: run-maker\nscope: {unit: unit-07}\n---\n",
                 worker="run-maker​"), False),
        ("worker homoglyph is maker",
         regcase("whom", "---\ntype_id: SCENE-FILL\nlifecycle: DONE\n"
                 "maker_run: run-maker\nscope: {unit: unit-07}\n---\n",
                 worker="run-mаker"), False),
        ("chain zero-width maker, worker is maker",
         claim(I("i_r7chain.md", '["run-maker​"]'), "run-maker", reg),
         False),
        ("claimed_by zero-width maker",
         claim(I("i_r7claimed.md", "[run-maker]", "run-maker​"),
               "run-reviewer", reg), False),
    ]
    ok = 0
    for name, errs, want_pass in cases:
        good = (not errs) == want_pass
        ok += good
        print(("PASS " if good else "FAIL ") + name +
              ("" if good else f" errs={errs}"))
    print(f"json_review_check selftest {ok}/{len(cases)}")
    return 0 if ok == len(cases) else 1


def arg(a, name, default=None):
    return a[a.index(name) + 1] if name in a else default


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--selftest"]:
        sys.exit(selftest())
    if not a:
        print(__doc__); sys.exit(2)
    cmd, rest = a[0], a[1:]
    if cmd == "verdict":
        errs = verdict(rest[0], arg(rest, "--sha"), arg(rest, "--unit-file"),
                       arg(rest, "--unit-id"), arg(rest, "--config"),
                       arg(rest, "--pdf"), arg(rest, "--standards-file"),
                       arg(rest, "--catalog", "plans/job_types"), arg(rest, "--repo"))
    elif cmd == "note":
        errs = note(rest[0], arg(rest, "--review"), arg(rest, "--instance"),
                    arg(rest, "--sha"))
    elif cmd == "claim":
        errs = claim(rest[0], arg(rest, "--worker", ""),
                     arg(rest, "--instances-dir"))
    else:
        print(__doc__); sys.exit(2)
    for e in errs:
        print("REFUSED", e)
    print("OK json_review_check " + cmd if not errs else
          f"REFUSED json_review_check {cmd}: {len(errs)} findings")
    sys.exit(0 if not errs else 1)
