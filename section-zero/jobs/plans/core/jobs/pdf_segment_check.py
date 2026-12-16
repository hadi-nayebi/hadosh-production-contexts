#!/usr/bin/env python3
"""pdf_segment_check.py — proof command for PDF-SEGMENT (video-agnostic; Noema review PDF-SEGMENT r1).

  pdf_segment_check.py <segments.json> --transcript <TRANSCRIPT_LOCKED.md> --standards <video.json|standards.json>
                       [--note <submit.md>] [--unit-from <unit-NN.json>]
  --unit-from (v12): the unit name is read from that compartment's .unit.id and
          segments.json `unit` must equal it exactly (no typed spelling, no regex).
          v13 (Noema r14): the submit note's `unit:` line must also equal .unit.id,
          and --transcript must be context/units/<.unit.id>/TRANSCRIPT_LOCKED.md,
          so the compartment and the transcript cannot be paired across units.
  --note: the submit note's single `segments: N` line must equal the real segment count
          (Noema PDF-SEGMENT r3: segments: 999 sealed exit 0 on a two-segment file).

segments.json shape:
  {"transcript_sha": "<sha read>",
   "segments": [{"id": "S1", "beats": ["B001", "B002"],
                 "panels": [{"id": "P1", "beats": ["B001", "B002"]}],
                 "consolidations": [{"panel": "P1", "beats": ["B001", "B002"], "why": "one idea"}]},
                {"id": "S2", "beats": ["B003"], "panels": [{"id": "P2", "beats": ["B003"]}],
                 "boundary_reason": {"criterion": "place", "beat": "B003", "why": "the scene moves indoors here"}}]}
  boundary_reason (D13, queueR143/R157): every non-first segment MAY carry
  one, validated strictly when present; --require-boundary-reason makes
  presence required on every non-first segment. The flag binds only when the
  PDF-SEGMENT type bump names it in the deliverable check, so instances
  minted on earlier versions keep their contract. criterion in place|time|subject|argument, beat = the
  segment's first beat, why >=3 distinct words. The first segment carries none
  (no boundary precedes it). --compare <other.json> classifies two sides'
  boundaries by beat + criterion so agreement is judged on reasons, not counts.

Refuses (exit 1, one line per finding):
  - panels_per_page missing, non-numeric, zero or negative  -> standard_missing (job STOPs; v14: validated as
    the page-layout standard downstream jobs read, never used as a cap on panels per segment)
  - transcript without beat-id lines (a line starting with a beat id) -> nothing to segment
  - malformed shapes (segments / beats / panels not lists, panel not an object) -> clean refusal, never a crash
  - empty segment; beat not in the transcript; beat in two segments; beat missing; order differs
  - segment with no panel (v14: no upper bound; panel count follows the scene, never panels_per_page)
  - panel with no beats, beat outside its segment, segment beat in no panel or in two panels, duplicate panel id
  - a panel holding two or more beats without a consolidation naming that panel and exactly its beats, with a why
  - consolidation naming an unknown panel, beats that differ from the panel, or an empty why
  - a segment boundary that splits a sentence (last beat of a non-final segment does not end a sentence)
Balloons per panel are not in segments.json; they are checked downstream at draft time (reviewer-only here).
Exit 0 = pass. --selftest plants every refusal above plus one good file.
"""
import sys, re, json, argparse, os, tempfile, unicodedata

BEAT_ID = r"B\d{3}(?:\.\d+)?[a-z]?(?:\s?s\d)?"
BEAT_LINE = re.compile(r"^(" + BEAT_ID + r")\s+(\S.*)$")
# table row form used by locked transcripts: | B057 | text | ... |  (id cell may carry an upper-case tag: "B049a NEW")
BEAT_ROW = re.compile(r"^\|\s*(" + BEAT_ID + r")(?:\s+[A-Z][A-Z ]*)?\s*\|\s*([^|]*[^\s|])\s*\|")  # 2350: \S ate the pipe on empty-visual rows, period read as non-sentence
# r8 lowercase b005; r9 markdown forms (bullet/heading/blockquote/bold/
# bracket/checkbox/indented table row) hid a B005 assigned to no segment.
# r10: code-span, html, bold-table-cell and footnote forms hid one too;
# any run of those wrappers before a beat id is a beat-like line.
BEAT_CAND = re.compile(r"^\s*(?:\s*(?:>\s*|#{1,6}\s+|[-*+]\s+(?:\[[ xX]\]\s+)?|\d+[.)]\s+|\[[ xX]\]\s+|\[\^[^\]]+\]:\s*|<!--\s*|<[^>]+>|\*\*|__|~~|\*|_|`+|\[|\(|\|))*\s*[Bb]\d|^\s*\[\^[Bb]\d|^\s*(?:[-*+]\s+|>\s*)?<!--.*\b[Bb]\d")  # wake1758: beat inside html comment dropped
WORD = re.compile(r"[A-Za-z][A-Za-z']+")


def distinct_words(t):
    return len({w.lower() for w in WORD.findall(str(t))})
END_SENT = re.compile(r"[.!?\u2026][\"'\u201d\u2019)\]*_]*\s*$")
# PDF-SEGMENT r6: a boundary after "Mr." passed as a sentence end.
ABBREV_END = re.compile(r"(?:\b(?:Mr|Mrs|Ms|Dr|Prof|Sr|Jr|St|vs|etc|approx|Fig|Figs|No|Nos|Vol|Vols|pp|ed|eds|al|cf|viz|Dept|Univ|Assn|Bros|Inc|Ltd|Corp|Co|Capt|Lt|ca|ibid|p|Gen|Sen|Rep|Gov|Rev|Hon|Sgt|Col|Maj|Adm|Eq|Ref|Sec|Ch|Art|est|incl|cont|Ave|Mt|Ft|min|Blvd|Rd|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|Mon|Tue|Tues|Wed|Thu|Thur|Thurs|Fri|Sat|Sun|a\.m|p\.m|e\.g|i\.e|U\.S|U\.K|Ph\.D|M\.D|B\.A|M\.A)|\b[A-Za-z])\.[\"\'\u201d\u2019)\]*_]*\s*$", re.I)  # r8: fig./no./mr./dr./j. split sentences
BEAT_ID_EXACT = re.compile(r"^B\d{3}(?:\.\d+)?[a-z]?(?:s\d)?$")
# r9: zero-width/space/newline ids passed; ids are a plain charset only.
PLAIN_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

def ends_sentence(text):
    return bool(END_SENT.search(text)) and not ABBREV_END.search(text)


def load_json_no_dup(path):
    """json.load refusing duplicate keys at every level (r7: last-wins hid a wrong first value)."""
    dups = []
    def hook(pairs):
        seen = set(); out = {}
        for k, v in pairs:
            if k in seen: dups.append(k)
            seen.add(k); out[k] = v
        return out
    with open(path, encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=hook), dups


def unit_id_from(path):
    """v12 (Hadi 2026-12-15 20:55: names tied to the JSON field, never typed):
    return (id, errors) where id is `.unit.id` of the unit compartment file."""
    try:
        U, dups = load_json_no_dup(path)
    except Exception as e:
        return None, [f"--unit-from {path}: unreadable ({e})"]
    errs = [f"--unit-from {path}: duplicate JSON keys {sorted(set(dups))}"] if dups else []
    uid = U.get("unit", {}).get("id") if isinstance(U, dict) and isinstance(U.get("unit"), dict) else None
    if not isinstance(uid, str) or not uid.strip() or uid != uid.strip() or not PLAIN_ID.match(uid):
        return None, errs + [f"--unit-from {path}: no usable .unit.id (got {uid!r}); the unit name is read from this field, never typed"]
    return uid, errs


def norm(b):
    return re.sub(r"\s+", "", str(b))


UNPARSED = []
# watchdog0423: locked transcripts carry version-changelog sections after the
# beat table ("## v4 \u2192 v5 changes", bullets like "- B099.2 objective fix: ...").
# Those bullets REFERENCE defined beats; refusing them blocked PDF-SEGMENT
# production for unit-12/13/14. A beat-like line is a changelog reference only
# when BOTH hold: it sits under a version-changes heading AND its first beat
# id is already defined above. Either alone still refuses, so a hidden new
# beat (r9/r10 plants) cannot hide in a changelog or as a known-id bullet.
CHANGELOG_HEADING = re.compile(r"^#{1,6}\s+.*(?:\bv\d+\s*(?:\u2192|->|\u2013|-)\s*v\d+\b|\bchange ?log\b)", re.I)
HEADING = re.compile(r"^#{1,6}\s+")
CAND_ID = re.compile(r"[Bb]\d{3}(?:\.\d+)?[a-z]?")


def transcript_beats(path):
    """ordered [(beat_id, text)] from lines that start with a beat id or table rows whose first cell is a beat id.
    A line that looks like a beat line but does not parse is recorded in UNPARSED (refused by check),
    except a changelog reference: under a version-changes heading, naming an already-defined beat."""
    out = []; UNPARSED.clear(); in_changelog = False
    for n, line in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
        line = line.rstrip("\n")
        m = BEAT_LINE.match(line) or BEAT_ROW.match(line)
        if m:
            out.append((norm(m.group(1)), m.group(2).strip()))
        elif BEAT_CAND.match(line):
            cid = CAND_ID.search(line)
            if not (in_changelog and cid and norm(cid.group(0)).upper() in {b for b, _ in out}):
                UNPARSED.append(f"line {n}: {line[:40]!r}")
        if HEADING.match(line):
            in_changelog = bool(CHANGELOG_HEADING.match(line))
    return out


def std_panels(path):
    try:
        d, dups = load_json_no_dup(path)
    except Exception as e:
        return None, f"standards unreadable: {e}"
    if dups:
        return None, f"standard_missing: duplicate JSON keys {sorted(set(dups))} in standards (defined exactly once) — job must STOP"
    if not isinstance(d, dict):
        return None, "standards not an object"
    d = d.get("standards", d)
    if not isinstance(d, dict):
        return None, "standards not an object"
    # r7: a visual-only standards file passed; transcript+structure groups are named standards too.
    for g in ("transcript", "visual", "structure"):
        gv = d.get(g)
        # r8: transcript "banana" / structure true passed; a group is an
        # object or a non-empty entry list of objects, never a scalar.
        if not ((isinstance(gv, dict) and gv) or
                (isinstance(gv, list) and gv and all(isinstance(x, dict) for x in gv))):
            return None, f"standard_missing: standards group {g!r} missing, empty or not a group shape (object/entry list) — job must STOP"
    # panels_per_page defined exactly once, in the visual group (r7: duplicate keys/list entries passed).
    # r9: capitalised Panels_Per_Page beside panels_per_page defined the
    # cap twice; count definitions case/hyphen-insensitively, dict+list.
    def canon_key(k):
        # r10: camelCase panelsPerPage, zero-width and fullwidth
        # spellings defined the cap twice beside panels_per_page.
        t = unicodedata.normalize("NFKC", str(k))
        t = "".join("_" if unicodedata.category(c) == "Cf" else c for c in t)  # wake1758: zwsp replacing _
        t = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", t)
        t = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", "_", t)
        return re.sub(r"[-_ ]+", "_", t.casefold())
    defs = []
    for g, gv in d.items():
        if isinstance(gv, dict):
            for k, v in gv.items():
                if canon_key(k) == "panels_per_page":
                    defs.append((g, v))
        elif isinstance(gv, list):
            for x in gv:
                if isinstance(x, dict) and canon_key(x.get("key", "")) == "panels_per_page":
                    defs.append((g, x.get("value")))
    if len(defs) != 1 or defs[0][0] != "visual":
        return None, f"standard_missing: panels_per_page must be defined exactly once in the visual group, found {[(g, v) for g, v in defs]} — job must STOP"
    val = defs[0][1]
    if isinstance(val, bool) or not isinstance(val, int) or val < 1:
        return None, f"standard_missing: panels_per_page={val!r} is not a positive integer — job must STOP"
    return val, None

def check(seg_path, tx_path, std_path, note=None, unit=None, unit_from=None, require_boundary=False):
    pre = []
    if unit_from is not None:
        uid, pre = unit_id_from(unit_from)
        if uid is None:
            return pre
        if unit is not None and unit != uid:
            pre.append(f"--unit {unit!r} disagrees with .unit.id {uid!r} in {unit_from} (the field wins; drop --unit)")
        unit = uid
        # v13 (Noema r14-2): bind compartment to transcript. The locked
        # transcript for a unit lives at context/units/<.unit.id>/
        # TRANSCRIPT_LOCKED.md; any other pairing segments one unit's
        # name over another unit's beats and the sha pin cannot catch it.
        parts = [p for p in str(tx_path).replace("\\", "/").split("/") if p not in ("", ".")]
        if parts[-3:] != ["units", uid, "TRANSCRIPT_LOCKED.md"]:
            pre.append(f"--transcript {tx_path!r} is not context/units/{uid}/TRANSCRIPT_LOCKED.md "
                       f"(.unit.id {uid!r} from {unit_from}; compartment and transcript must name the same unit)")
    errs = list(pre)
    cap, e = std_panels(std_path)
    if e: errs.append(e)
    tx = transcript_beats(tx_path)
    if not tx:
        errs.append("transcript has no beat-id lines: nothing to segment (refused, not vacuous pass)")
        return errs
    if UNPARSED:
        errs.append(f"transcript beat lines that do not parse as a beat id (refused, never ignored): {UNPARSED[:5]}")
    order = [b for b, _ in tx]; text = dict(tx)
    dtx = sorted({b for b in order if order.count(b) > 1})
    if dtx: errs.append(f"transcript has duplicate beat lines: {dtx}")
    try:
        S, dups = load_json_no_dup(seg_path)
    except Exception as e:
        return errs + [f"segments file unreadable: {e}"]
    if dups:
        errs.append(f"duplicate JSON keys {sorted(set(dups))} in segments.json (refused at every level, never last-wins)")
    # r6: extra top-level keys including unit 999 were ignored.
    # r7: missing unit and integer unit passed; unit is present and exactly the minted unit (string).
    if isinstance(S, dict):
        extra = sorted(set(S) - {"transcript_sha", "segments", "unit"})
        if extra: errs.append(f"unknown top-level keys {extra} (shape is transcript_sha/segments/unit)")
        for k in ("transcript_sha", "unit", "segments"):
            if k not in S: errs.append(f"missing top-level key {k!r} (shape is transcript_sha/segments/unit)")
        if "unit" in S and (not isinstance(S["unit"], str) or S["unit"] != S["unit"].strip() or not S["unit"].strip()
                            or (unit is not None and S["unit"] != unit)):
            errs.append(f"unit field {S.get('unit')!r} is not exactly the minted unit {unit!r}")
        # r12 (job-1 divergence, r-873): canonical spelling is unit-NN; the
        # v11 pin was instance_fill prose only and job 1 itself minted U6
        # on one side and sealed. Refuse any non-canonical unit field or
        # --unit argument here, so the pin holds in code, not prose.
        # v12: with --unit-from the unit name is the compartment's .unit.id
        # (read, never typed) and segments.json must equal it exactly; the
        # unit-NN regex is only the legacy fallback when no unit file is named.
        if unit_from is None:
            for label, val in (("unit field", S.get("unit")), ("--unit", unit)):
                if val is not None and not (isinstance(val, str) and re.fullmatch(r"unit-\d{2}", val)):
                    errs.append(f"{label} {val!r} is not canonical unit-NN (two digits, e.g. unit-06)")
    else:
        errs.append("segments.json top level is not an object (shape is transcript_sha/segments/unit)")
    segs = S.get("segments") if isinstance(S, dict) else S
    if not isinstance(segs, list) or not segs:
        return errs + ["segments is not a non-empty list"]
    seen, panel_ids, seg_last, seg_ids = [], set(), [], set()
    for i, s in enumerate(segs):
        tag = f"segment {i}" + (f" ({s.get('id')})" if isinstance(s, dict) and s.get("id") else "")
        if not isinstance(s, dict):
            errs.append(f"{tag}: not an object"); continue
        extra_s = sorted(set(s) - {"id", "beats", "panels", "consolidations", "boundary_reason"})
        if extra_s: errs.append(f"{tag}: unknown segment keys {extra_s} (shape is id/beats/panels/consolidations/boundary_reason)")
        if not isinstance(s.get("id"), str):
            errs.append(f"{tag}: segment id {s.get('id')!r} is not a string id"); sid = ""
        else:
            sid = s["id"].strip()
            if s["id"] != sid: errs.append(f"{tag}: segment id {s['id']!r} has surrounding whitespace (ids exactly as named)")
            elif not PLAIN_ID.match(sid): errs.append(f"{tag}: segment id {s['id']!r} is not a plain id (zero-width/space/newline refuse)")
        if not sid: errs.append(f"{tag}: no segment id")
        elif sid in seg_ids: errs.append(f"{tag}: duplicate segment id {sid}")
        seg_ids.add(sid)
        beats = s.get("beats")
        if not isinstance(beats, list) or not all(isinstance(b, str) for b in beats):
            errs.append(f"{tag}: beats is not a list of beat ids"); continue
        bad_ids = [b for b in beats if not BEAT_ID_EXACT.match(b)]
        if bad_ids: errs.append(f"{tag}: beat ids not exact (whitespace-normalized ids refuse): {bad_ids}")
        if not beats:
            errs.append(f"{tag}: empty segment"); continue
        # D13 boundary_reason: strict when present (see docstring).
        br = s.get("boundary_reason")
        if br is None and require_boundary and i > 0:
            errs.append(f"{tag}: boundary_reason missing (required on every non-first segment: criterion/beat/why, D13)")
        if br is not None:
            if i == 0:
                errs.append(f"{tag}: boundary_reason on the first segment (no boundary precedes it)")
            if not isinstance(br, dict):
                errs.append(f"{tag}: boundary_reason is not an object")
            else:
                extra_b = sorted(set(br) - {"criterion", "beat", "why"})
                if extra_b: errs.append(f"{tag}: boundary_reason unknown keys {extra_b} (shape is criterion/beat/why)")
                if br.get("criterion") not in ("place", "time", "subject", "argument"):
                    errs.append(f"{tag}: boundary_reason criterion {br.get('criterion')!r} not in place/time/subject/argument")
                if br.get("beat") != beats[0]:
                    errs.append(f"{tag}: boundary_reason beat {br.get('beat')!r} != segment first beat {beats[0]!r} (cite the beat the boundary precedes)")
                if not isinstance(br.get("why"), str) or distinct_words(br.get("why")) < 3:
                    errs.append(f"{tag}: boundary_reason why has <3 distinct words (not a reason)")
        unknown = [b for b in beats if b not in text]
        if unknown: errs.append(f"{tag}: beats not in transcript {unknown}")
        seen += beats; seg_last.append((tag, beats[-1]))
        panels = s.get("panels")
        if not isinstance(panels, list):
            errs.append(f"{tag}: panels is not a list"); continue
        if not panels: errs.append(f"{tag}: no panels")
        # v14 (Hadi 2026-12-15 21:07): layout numbers never shape the story. A segment
        # holds as many panels as its scene needs; panels_per_page only flows panels
        # onto pages downstream (PDF-SEG-IMAGE / PDF-ASSEMBLE), so no upper bound here.
        in_panel = []
        pmap = {}
        for j, p in enumerate(panels):
            if not isinstance(p, dict) or not isinstance(p.get("beats"), list):
                errs.append(f"{tag} panel {j}: not an object with a beats list"); continue
            extra_p = sorted(set(p) - {"id", "beats"})
            if extra_p: errs.append(f"{tag} panel {j}: unknown panel keys {extra_p} (shape is id/beats)")
            if not isinstance(p.get("id"), str):
                errs.append(f"{tag} panel {j}: panel id {p.get('id')!r} is not a string id"); pid = ""
            else:
                pid = p["id"].strip()
                if p["id"] != pid: errs.append(f"{tag} panel {j}: panel id {p['id']!r} has surrounding whitespace (ids exactly as named)")
                elif not PLAIN_ID.match(pid): errs.append(f"{tag} panel {j}: panel id {p['id']!r} is not a plain id (zero-width/space/newline refuse)")
            if not pid: errs.append(f"{tag} panel {j}: no id")
            elif pid in panel_ids: errs.append(f"{tag} panel {pid}: duplicate panel id")
            panel_ids.add(pid)
            pb = list(p["beats"])
            bad_pb = [b for b in pb if not isinstance(b, str) or not BEAT_ID_EXACT.match(b)]
            if bad_pb: errs.append(f"{tag} panel {pid or j}: beat ids not exact: {bad_pb}")
            if not pb: errs.append(f"{tag} panel {pid or j}: no beats")
            out = [b for b in pb if b not in beats]
            if out: errs.append(f"{tag} panel {pid or j}: beats outside its segment {out}")
            in_panel += pb; pmap[pid] = pb
        dupp = sorted({b for b in in_panel if in_panel.count(b) > 1})
        if dupp: errs.append(f"{tag}: beats in more than one panel {dupp}")
        nop = [b for b in beats if b not in in_panel]
        if nop: errs.append(f"{tag}: beats in no panel {nop}")
        if not dupp and not nop and in_panel != beats:
            errs.append(f"{tag}: panel order {in_panel} differs from segment beat order {beats}")
        cons = s.get("consolidations", [])
        if not isinstance(cons, list):
            errs.append(f"{tag}: consolidations is not a list"); cons = []
        covered = set()
        for c in cons:
            if not isinstance(c, dict):
                errs.append(f"{tag}: consolidation not an object"); continue
            extra_c = sorted(set(c) - {"panel", "beats", "why"})
            if extra_c: errs.append(f"{tag}: unknown consolidation keys {extra_c} (shape is panel/beats/why)")
            if not isinstance(c.get("panel"), str):
                errs.append(f"{tag}: consolidation panel {c.get('panel')!r} is not a string id")
            pid = str(c.get("panel", "")).strip() if isinstance(c.get("panel"), str) else ""
            if isinstance(c.get("panel"), str) and c["panel"] != pid:
                errs.append(f"{tag}: consolidation panel {c['panel']!r} has surrounding whitespace (ids exactly as named)")
            elif isinstance(c.get("panel"), str) and not PLAIN_ID.match(pid):
                errs.append(f"{tag}: consolidation panel {c['panel']!r} is not a plain id (zero-width/space/newline refuse)")
            cb = list(c.get("beats", [])) if isinstance(c.get("beats"), list) else None
            if pid not in pmap: errs.append(f"{tag}: consolidation names unknown panel {pid!r}"); continue
            # r6: duplicate consolidation, single-beat consolidation and
            # reversed beats all passed (sorted-set comparison).
            if pid in covered:
                errs.append(f"{tag}: second consolidation naming panel {pid} (duplicate refuses)")
            if len(pmap[pid]) < 2:
                errs.append(f"{tag}: consolidation on single-beat panel {pid} (spurious refuses)")
            if cb is None or cb != pmap[pid]:
                errs.append(f"{tag}: consolidation for {pid} beats {cb} differ from the panel's {pmap[pid]} in panel order")
            if not isinstance(c.get("why"), str):
                errs.append(f"{tag}: consolidation for {pid} why {c.get('why')!r} is not a string (list/dict refuse)")
            elif not c["why"].strip(): errs.append(f"{tag}: consolidation for {pid} without why")
            elif distinct_words(c.get("why")) < 3:
                errs.append(f"{tag}: consolidation for {pid} why has <3 distinct words (not a reason)")
            covered.add(pid)
        for pid, pb in pmap.items():
            if len(pb) >= 2 and pid not in covered:
                errs.append(f"{tag}: panel {pid} holds {len(pb)} beats with no consolidation + why")
    dup = sorted({b for b in seen if seen.count(b) > 1})
    if dup: errs.append(f"beats in more than one segment: {dup}")
    miss = [b for b in order if b not in seen]
    if miss: errs.append(f"beats missing: {miss}")
    known = [b for b in seen if b in text]
    if not dup and known != [b for b in order if b in known]:
        errs.append("segment order differs from transcript order")
    for tag, last in seg_last[:-1]:
        if last in text and not ends_sentence(text[last]):
            errs.append(f"{tag}: boundary after {last} splits a sentence (beat text does not end a sentence)")
    if note is not None:
        try:
            counts = re.findall(r"^segments:\s*(\d+)\s*$", open(note).read(), re.M)
        except Exception as e:
            errs.append(f"submit note unreadable: {e}"); counts = []
        # r8: "Segments: 999" / indented " segments: 999" / "Unit: WRONG" /
        # "Result: FAILED..." beside bound values passed both checks.
        try: note_text = open(note).read()
        except Exception: note_text = ""
        # r9: heading/table/checkbox repeats, hyphenated transcript-sha
        # and extra winner/banana keys sealed; exact known key set, every
        # markdown form, keys folded case/hyphen/space. Negated results
        # ("not written", "nothing segmented", "segments missing") seal
        # no longer: negation around the positive verb refuses.
        bound = ("instance", "unit", "segments", "transcript_sha", "result")
        key_re = re.compile(r"^\s*(?:>\s*)*(?:#{1,6}\s+)?(?:[-*+]\s+(?:\[[ xX]\]\s+)?|\d+[.)]\s+|\[[ xX]\]\s+)?\s*(?:\*\*|__|~~|\*|_|`|\"|'|\[)?([A-Za-z_][\w-]*(?: [A-Za-z_][\w-]*)*)(?:\*\*|__|~~|\*|_|`|\"|'|\])?\s*[:=\uff1a]\s*(.*?)\s*$")
        table_re = re.compile(r"^\s*(?:>\s*)*\|\s*(?:\*\*|__|~~|\*|_|`|\"|'|\[)?([A-Za-z_][\w-]*(?: [A-Za-z_][\w-]*)*)(?:\*\*|__|~~|\*|_|`|\"|'|\])?\s*\|\s*(.*?)\s*\|?\s*$")
        seen_keys = {}
        for line in note_text.splitlines():
            if not line.strip(): continue
            m = key_re.match(line) or table_re.match(line)
            if not m:
                errs.append(f"submit note non-key line {line.strip()[:40]!r} (exact key set {list(bound)})")
                continue
            k = re.sub(r"[- ]+", "_", m.group(1).casefold()).strip("_")
            if k not in bound:
                errs.append(f"submit note extra key {m.group(1)!r} outside exact key set {list(bound)} (status/winner/banana refuse)")
                continue
            if k in seen_keys or m.group(1) != k or not line.startswith(k + ":"):
                errs.append(f"submit note bound key {m.group(1)!r} repeated/capitalised/indented/markdown (exactly one column-0 lowercase {k}: line)")
            seen_keys[k] = m.group(2)
            if k == "result":
                # r10: hardly / written?-no / curly wasn\u2019t sealed.
                val = m.group(2).replace("\u2019", "'").replace("\u2018", "'")
                pos = r"(written|segmented|checked|done|complete|completed|submitted|created|added|sealed|verified|ready|ok|passed|success)"
                neg = re.search(r"(?i)\b(not|no|never|nothing|none|without|hardly|scarcely|barely|isn't|wasn't|aren't|weren't|hasn't|haven't|didn't|doesn't|don't|cannot|can't)\b[\s,]+(?:\w+\s+){0,3}?" + pos + r"\b", val) or \
                    re.search(r"(?i)\b" + pos + r"\s*\?\s*(no|not|never)\b", val)
                if re.search(r"(?i)\b(failed|fail|failure|blocked)\b|\b(missing entirely|segments? missing|\w+ (is|are|was|were) missing)\b", val) or neg:
                    errs.append(f"submit note result {val!r} reports failure/negation on a submit note")
        if len(counts) != 1:
            errs.append(f"submit note needs exactly one 'segments: N' line, has {len(counts)}")
        elif int(counts[0]) != len(segs):
            errs.append(f"note segments: {counts[0]} != real segment count {len(segs)} in segments.json")
        # v13 (Noema r14-1): the note's unit line joins downstream, so it
        # must equal the same name segments.json was checked against
        # (.unit.id under --unit-from), never a typed spelling beside it.
        if unit is not None and seen_keys.get("unit") != unit:
            errs.append(f"submit note unit {seen_keys.get('unit')!r} != unit {unit!r} "
                        f"(the .unit.id name; a typed spelling in the note refuses)")
    return errs



def boundaries(path):
    """{first_beat: criterion|None} for non-first segments; raises on bad shape."""
    S, dups = load_json_no_dup(path)
    if dups: raise ValueError(f"{path}: duplicate JSON keys {sorted(set(dups))}")
    segs = S.get("segments") if isinstance(S, dict) else None
    if not isinstance(segs, list) or not segs: raise ValueError(f"{path}: segments is not a non-empty list")
    out = {}
    for s in segs[1:]:
        beats = s.get("beats") if isinstance(s, dict) else None
        if not isinstance(beats, list) or not beats: raise ValueError(f"{path}: segment without beats")
        br = s.get("boundary_reason") if isinstance(s, dict) else None
        out[beats[0]] = br.get("criterion") if isinstance(br, dict) else None
    return out


def compare(a_path, b_path):
    """D13: classify two sides' boundaries. Returns (lines, agree_bool).
    Agreement = same boundary beats AND same criterion at each; a boundary
    both sides cut for different stated reasons is divergence, named as such."""
    A, B = boundaries(a_path), boundaries(b_path)
    lines = []
    for beat in sorted(set(A) | set(B), key=lambda b: (len(b), b)):
        if beat in A and beat in B:
            lines.append(f"both cut before {beat}: criterion {A[beat]!r} vs {B[beat]!r}" +
                         ("" if A[beat] == B[beat] and A[beat] else "  DIVERGE (reason)"))
        elif beat in A:
            lines.append(f"only A cuts before {beat}: criterion {A[beat]!r}  DIVERGE (cut)")
        else:
            lines.append(f"only B cuts before {beat}: criterion {B[beat]!r}  DIVERGE (cut)")
    agree = A == B and all(A.values())
    lines.append(f"boundaries A={len(A)} B={len(B)} agree={agree}")
    return lines, agree


def selftest():
    d = tempfile.mkdtemp(); n = 0
    def j(name, o):
        p = os.path.join(d, name); open(p, "w").write(o if isinstance(o, str) else json.dumps(o)); return p
    tx = j("t.md", "# header mentions B999 in prose\nB001  Hello there.\nB002  World is big.\nB003  More words\nB004  end of it.\n")
    st = j("std.json", {"standards": {"transcript": {"locked": True}, "visual": {"panels_per_page": 4}, "structure": {"segmentation": "segments.json"}}})
    good = {"transcript_sha": "abc123", "unit": "unit-01", "segments": [
        {"id": "S1", "beats": ["B001", "B002"], "panels": [{"id": "P1", "beats": ["B001", "B002"]}],
         "consolidations": [{"panel": "P1", "beats": ["B001", "B002"], "why": "one idea carried across both lines"}]},
        {"id": "S2", "beats": ["B003", "B004"], "panels": [{"id": "P2", "beats": ["B003"]}, {"id": "P3", "beats": ["B004"]}]}]}
    assert check(j("g.json", good), tx, st) == [], check(j("g.json", good), tx, st); n += 1
    assert check(j("g.json", good), tx, j("l.json", {"transcript": [{"id": "T1", "key": "locked", "value": True}], "visual": [{"id": "V7", "key": "panels_per_page", "value": 4}], "structure": [{"id": "S1", "key": "segmentation", "value": "segments.json"}]}), unit="unit-01") == []; n += 1
    def bad(name, obj, want, txp=tx, stp=st):
        nonlocal n
        e = check(j(name, obj) if not isinstance(obj, str) or not obj.startswith("/") else obj, txp, stp)
        assert any(want in x for x in e), (name, want, e); n += 1
    one = lambda segs: {"segments": segs}
    allb = ["B001", "B002", "B003", "B004"]
    # review deliverable 1: panels [] / single panel for all beats without consolidation
    bad("p0.json", one([{"beats": allb, "panels": []}]), "no panels")
    bad("p1.json", one([{"beats": allb, "panels": [{"id": "P1", "beats": allb}]}]), "no consolidation")
    bad("p2.json", one([{"beats": allb, "panels": [{"id": "P1", "beats": ["B001"]}]}]), "in no panel")
    # review deliverable 1b
    bad("x1.json", one([{"beats": allb + ["B999"], "panels": [{"id": "P%d" % i, "beats": [b]} for i, b in enumerate(allb + ["B999"])]}]), "not in transcript")
    bad("x2.json", one([{"beats": [], "panels": []}, good["segments"][0], good["segments"][1]]), "empty segment")
    g3 = json.loads(json.dumps(good)); g3["segments"][0]["consolidations"] = [{"panel": "P1", "beats": ["B001", "B999"], "why": "x"}]
    bad("x3.json", g3, "differ from the panel")
    g4 = json.loads(json.dumps(good)); del g4["segments"][0]["consolidations"]
    bad("x4.json", g4, "no consolidation")
    g5 = json.loads(json.dumps(good)); g5["segments"][0]["consolidations"][0]["why"] = " "
    bad("x5.json", g5, "without why")
    # review deliverable 1c
    five = one([{"beats": allb, "panels": [{"id": "P%d" % i, "beats": [b]} for i, b in enumerate(allb)] + [{"id": "P9", "beats": []}]}])
    bad("c0.json", five, "standard_missing", stp=j("z.json", {"standards": {"visual": {"panels_per_page": 0}}}))
    bad("c1.json", good, "standard_missing", stp=j("neg.json", {"standards": {"visual": {"panels_per_page": -2}}}))
    bad("c2.json", good, "standard_missing", stp=j("e.json", {"standards": {}}))
    bad("c3.json", good, "no beat-id lines", txp=j("nob.md", "just prose, no beats\n"))
    bad("c4.json", one([{"beats": allb, "panels": 5}]), "panels is not a list")
    bad("c5.json", {"segments": "S1"}, "not a non-empty list")
    # v14 (Hadi 21:07): panel count follows the scene, not the page grid. Four
    # single-beat panels under panels_per_page 3 pass, and a six-panel segment
    # under panels_per_page 4 passes (a segment may span pages).
    s3 = j("s3.json", {"standards": {"transcript": {"locked": True}, "visual": {"panels_per_page": 3}, "structure": {"segmentation": "x"}}})
    c6 = {"transcript_sha": "abc123", "unit": "unit-01", "segments": [{"id": "S1", "beats": allb, "panels": [{"id": "P%d" % i, "beats": [b]} for i, b in enumerate(allb)]}]}
    assert check(j("c6.json", c6), tx, s3) == [], check(j("c6.json", c6), tx, s3); n += 1
    # 2350 run-exposed: table row with EMPTY visual cell — boundary after it
    # must judge the narration period, not a captured trailing pipe.
    txe = j("te.md", "| B001 | Hello there. | | note |\n| B002 | World is big. | visual | note |\n")
    assert transcript_beats(txe) == [("B001", "Hello there."), ("B002", "World is big.")], transcript_beats(txe); n += 1
    ge = {"transcript_sha": "abc123", "unit": "unit-01", "segments": [
        {"id": "S1", "beats": ["B001"], "panels": [{"id": "P1", "beats": ["B001"]}]},
        {"id": "S2", "beats": ["B002"], "panels": [{"id": "P2", "beats": ["B002"]}]}]}
    assert check(j("ge.json", ge), txe, st) == [], check(j("ge.json", ge), txe, st); n += 1
    # same empty visual cell, narration mid-sentence: boundary still refused
    txm = j("tm.md", "| B001 | Hello there and | | note |\n| B002 | World is big. | visual | note |\n")
    bad("gem.json", ge, "splits a sentence", txp=txm)
    tx6 = j("t6.md", "B001  One.\nB002  Two.\nB003  Three.\nB004  Four.\nB005  Five.\nB006  Six.\n")
    b6 = ["B00%d" % i for i in range(1, 7)]
    six = {"transcript_sha": "abc123", "unit": "unit-01", "segments": [{"id": "S1", "beats": b6, "panels": [{"id": "P%d" % i, "beats": [b]} for i, b in enumerate(b6)]}]}
    assert check(j("six.json", six), tx6, st) == [], check(j("six.json", six), tx6, st); n += 1
    # empty panel still refuses (every panel holds at least one beat)
    emp = json.loads(json.dumps(six)); emp["segments"][0]["panels"].append({"id": "P9", "beats": []})
    bad("emp.json", emp, "no beats", txp=tx6)
    # coverage / order / duplicates / sentence split
    bad("m.json", one([good["segments"][0]]), "beats missing")
    bad("o.json", {"segments": [good["segments"][1], good["segments"][0]]}, "order differs")
    # D17 (wake0218): beat ids are non-monotonic by design; transcript array
    # order is story order. Segments following transcript order pass even
    # when ids descend; segments re-sorted by beat id refuse.
    txnm = j("tnm.md", "B076  First in story.\nB073  Second in story.\nB075  Third in story.\n")
    nm = {"transcript_sha": "abc123", "unit": "unit-01", "segments": [
        {"id": "S1", "beats": ["B076", "B073"], "panels": [{"id": "P1", "beats": ["B076"]}, {"id": "P2", "beats": ["B073"]}]},
        {"id": "S2", "beats": ["B075"], "panels": [{"id": "P3", "beats": ["B075"]}]}]}
    assert check(j("nm.json", nm), txnm, st) == [], check(j("nm.json", nm), txnm, st); n += 1
    nmsorted = {"transcript_sha": "abc123", "unit": "unit-01", "segments": [
        {"id": "S1", "beats": ["B073", "B075"], "panels": [{"id": "P1", "beats": ["B073"]}, {"id": "P2", "beats": ["B075"]}]},
        {"id": "S2", "beats": ["B076"], "panels": [{"id": "P3", "beats": ["B076"]}]}]}
    bad("nms.json", nmsorted, "order differs", txp=txnm)
    bad("d.json", {"segments": [good["segments"][0], {"beats": ["B002", "B003", "B004"], "panels": [{"id": "Q%d" % i, "beats": [b]} for i, b in enumerate(["B002", "B003", "B004"])]}]}, "more than one segment")
    split = one([{"beats": ["B001", "B002", "B003"], "panels": [{"id": "P%d" % i, "beats": [b]} for i, b in enumerate(["B001", "B002", "B003"])]},
                 {"beats": ["B004"], "panels": [{"id": "P9", "beats": ["B004"]}]}])
    bad("s.json", split, "splits a sentence")
    # Noema PDF-SEGMENT r2 planted cases
    rev = one([{"id": "S1", "beats": ["B001", "B002"], "panels": [{"id": "P1", "beats": ["B002"]}, {"id": "P2", "beats": ["B001"]}]},
               good["segments"][1]])
    bad("r2a.json", rev, "panel order")
    dsid = json.loads(json.dumps(good)); dsid["segments"][1]["id"] = "S1"
    bad("r2b.json", dsid, "duplicate segment id")
    nosid = json.loads(json.dumps(good)); del nosid["segments"][1]["id"]
    bad("r2c.json", nosid, "no segment id")
    w1 = json.loads(json.dumps(good)); w1["segments"][0]["consolidations"][0]["why"] = "x"
    bad("r2d.json", w1, "distinct words")
    w2 = json.loads(json.dumps(good)); w2["segments"][0]["consolidations"][0]["why"] = "banana banana banana banana"
    bad("r2e.json", w2, "distinct words")
    tx4 = j("t4.md", "B001  Hello there.\nB0010  Hidden four digit beat.\nB002  World is big.\nB003  More words\nB004  end of it.\n")
    bad("r2f.json", good, "do not parse", txp=tx4)
    bad("r2g.json", good, "duplicate beat lines", txp=j("tdup.md", "B001  Hello there.\nB001  Hello there.\nB002  World is big.\nB003  More words\nB004  end of it.\n"))
    # table-row transcripts (the locked-transcript format of later units) parse; tagged id cells parse
    ttab = j("ttab.md", "| Beat | Line | Note |\n|---|---|---|\n| B001 | Hello there. | kept |\n| B002 NEW | World is big. | new |\n| B003 | More words | kept |\n| B004 | end of it. | kept |\n")
    assert check(j("gt.json", good), ttab, st) == [], check(j("gt.json", good), ttab, st); n += 1
    bad("r2h.json", good, "do not parse", txp=j("tbad.md", "| B001 | Hello there. |\n| B0010 | four digits |\n| B002 | World is big. |\n| B003 | More words |\n| B004 | end of it. |\n"))
    # Noema r3: note segment count compared with segments.json (999 on a 2-segment file)
    gpath = j("g2.json", good)
    assert check(gpath, tx, st, note=j("n-ok.md", "instance: X\nsegments: 2\n")) == []; n += 1
    e = check(gpath, tx, st, note=j("n-999.md", "instance: X\nsegments: 999\n"))
    assert any("!= real segment count 2" in x for x in e), e; n += 1
    e = check(gpath, tx, st, note=j("n-none.md", "instance: X\n"))
    assert any("exactly one 'segments: N'" in x for x in e), e; n += 1
    # Noema PDF-SEGMENT r6 plants
    gd = json.loads(json.dumps(good))
    gd["segments"][0]["consolidations"].append({"panel": "P1", "beats": ["B001", "B002"], "why": "contradictory second reason here"})
    bad("r6a.json", gd, "second consolidation")
    gr = json.loads(json.dumps(good)); gr["segments"][0]["consolidations"][0]["beats"] = ["B002", "B001"]
    bad("r6b.json", gr, "in panel order")
    gs = json.loads(json.dumps(good))
    gs["segments"][1]["consolidations"] = [{"panel": "P2", "beats": ["B003"], "why": "spurious single beat reason"}]
    bad("r6c.json", gs, "single-beat panel")
    gw = json.loads(json.dumps(good)); gw["segments"][0]["beats"] = ["B 001", "B002"]
    bad("r6d.json", gw, "not exact")
    gx = json.loads(json.dumps(good)); gx["unit"] = 999; gx["surprise"] = True
    e = check(j("r6e.json", gx), tx, st, unit="unit-01")
    assert any("unknown top-level" in x for x in e) and any("not exactly the minted unit" in x for x in e), e; n += 1
    bad("r6f.json", good, "standard_missing", stp=j("struct.json", {"standards": {"structure": {"panels_per_page": 4}}}))
    bad("r6g.json", good, "not a positive integer", stp=j("float.json", {"standards": {"transcript": {"locked": True}, "visual": {"panels_per_page": 4.0}, "structure": {"segmentation": "x"}}}))
    txmr = j("tmr.md", "B001  He met Mr.\nB002  Smith at dawn.\nB003  More words\nB004  end of it.\n")
    bad("r6h.json", {"segments": [
        {"id": "S1", "beats": ["B001"], "panels": [{"id": "P1", "beats": ["B001"]}]},
        {"id": "S2", "beats": ["B002", "B003", "B004"],
         "panels": [{"id": "P2", "beats": ["B002"]}, {"id": "P3", "beats": ["B003"]}, {"id": "P4", "beats": ["B004"]}]}]},
        "splits a sentence", txp=txmr)
    # Noema PDF-SEGMENT r7 plants
    import copy as _cp
    raw_dup_sha = json.dumps(good).replace('"transcript_sha": "abc123"', '"transcript_sha": "wrong", "transcript_sha": "abc123"')
    bad("r7a.json", raw_dup_sha, "duplicate JSON keys")
    raw_dup_seg = '{"transcript_sha": "abc123", "unit": "unit-01", "segments": [], "segments": ' + json.dumps(good["segments"]) + '}'
    bad("r7b.json", raw_dup_seg, "duplicate JSON keys")
    gmiss = _cp.deepcopy(good); del gmiss["unit"]
    e = check(j("r7c.json", gmiss), tx, st, unit="unit-01"); assert any("missing top-level key 'unit'" in x for x in e), e; n += 1
    gint = _cp.deepcopy(good); gint["unit"] = 1
    e = check(j("r7d.json", gint), tx, st, unit="1"); assert any("not exactly the minted unit" in x for x in e), e; n += 1
    for k, bad_unit in enumerate(["U6", "unit-6", "unit-006", "06", "unit_06"]):
        gbad = _cp.deepcopy(good); gbad["unit"] = bad_unit
        e = check(j(f"r12{k}.json", gbad), tx, st, unit=bad_unit)
        assert any("not canonical unit-NN" in x for x in e), (bad_unit, e); n += 1  # planted r12: job-1 U6 spelling refuses even when minted so
    for k, ending in enumerate(["approx.", "Fig.", "No.", "J."]):
        txa = j(f"tab{k}.md", f"B001  It ended {ending}\nB002  Smith at dawn.\nB003  More words\nB004  end of it.\n")
        bad(f"r7e{k}.json", {"transcript_sha": "x", "unit": "unit-01", "segments": [
            {"id": "S1", "beats": ["B001"], "panels": [{"id": "P1", "beats": ["B001"]}]},
            {"id": "S2", "beats": ["B002", "B003", "B004"],
             "panels": [{"id": "P2", "beats": ["B002"]}, {"id": "P3", "beats": ["B003"]}, {"id": "P4", "beats": ["B004"]}]}]},
            "splits a sentence", txp=txa)
    gev = _cp.deepcopy(good); gev["segments"][0]["evil"] = 1
    bad("r7f.json", gev, "unknown segment keys")
    gba = _cp.deepcopy(good); gba["segments"][0]["panels"][0]["balloons"] = 3
    bad("r7g.json", gba, "unknown panel keys")
    gex = _cp.deepcopy(good); gex["segments"][0]["consolidations"][0]["extra"] = 1
    bad("r7h.json", gex, "unknown consolidation keys")
    gnum = _cp.deepcopy(good); gnum["segments"][0]["id"] = 7
    bad("r7i.json", gnum, "not a string id")
    gpnum = _cp.deepcopy(good); gpnum["segments"][0]["panels"][0]["id"] = 7; gpnum["segments"][0]["consolidations"][0]["panel"] = 7
    bad("r7j.json", gpnum, "not a string id")
    bad("r7k.json", good, "standards group 'transcript'", stp=j("visonly.json", {"standards": {"visual": {"panels_per_page": 4}}}))
    bad("r7l.json", good, "duplicate JSON keys", stp=j("dupstd.json", '{"standards": {"transcript": {"locked": true}, "visual": {"panels_per_page": 1, "panels_per_page": 4}, "structure": {"segmentation": "x"}}}'))
    bad("r7m.json", good, "exactly once", stp=j("duplist.json", {"standards": {"transcript": {"locked": True}, "visual": [{"key": "panels_per_page", "value": 1}, {"key": "panels_per_page", "value": 4}], "structure": {"segmentation": "x"}}}))
    # Noema PDF-SEGMENT r8 plants
    seg2 = {"transcript_sha": "x", "unit": "unit-01", "segments": [
        {"id": "S1", "beats": ["B001"], "panels": [{"id": "P1", "beats": ["B001"]}]},
        {"id": "S2", "beats": ["B002", "B003", "B004"],
         "panels": [{"id": "P2", "beats": ["B002"]}, {"id": "P3", "beats": ["B003"]}, {"id": "P4", "beats": ["B004"]}]}]}
    for k, ending in enumerate(["fig.", "no.", "mr.", "dr.", "p.", "Capt.", "Lt.", "ca.", "ibid.", "j."]):
        txa = j(f"r8ab{k}.md", f"B001  It ended {ending}\nB002  Smith at dawn.\nB003  More words\nB004  end of it.\n")
        bad(f"r8ab{k}.json", seg2, "splits a sentence", txp=txa)
    bad("r8lc.json", good, "do not parse", txp=j("r8lc.md", "B001  Hello there.\nB002  World is big.\nb005  Hidden lower beat.\nB003  More words\nB004  end of it.\n"))
    bad("r8lr.json", good, "do not parse", txp=j("r8lr.md", "| B001 | Hello there. |\n| B002 | World is big. |\n| b005 | Hidden lower row. |\n| B003 | More words |\n| B004 | end of it. |\n"))
    for k, stds in enumerate([
            {"transcript": "banana", "visual": {"panels_per_page": 4}, "structure": "banana"},
            {"transcript": 123, "visual": {"panels_per_page": 4}, "structure": True},
            {"transcript": {"locked": True}, "visual": {"panels_per_page": 4}, "structure": "banana"},
            {"transcript": {"locked": True}, "visual": "banana", "structure": {"segmentation": "x"}}]):
        bad(f"r8std{k}.json", good, "not a group shape", stp=j(f"r8std{k}s.json", {"standards": stds}))
    gpad = _cp.deepcopy(good); gpad["segments"][0]["id"] = " S1 "
    bad("r8pad1.json", gpad, "surrounding whitespace")
    gpad2 = _cp.deepcopy(good); gpad2["segments"][0]["panels"][0]["id"] = " P1 "
    bad("r8pad2.json", gpad2, "surrounding whitespace")
    honest_note = "instance: I-1\nunit: unit-01\nsegments: 2\ntranscript_sha: abc123\nresult: segments written and checked\n"
    assert check(gpath, tx, st, note=j("r8n-ok.md", honest_note)) == []; n += 1
    for k, extra in enumerate(["Segments: 999\n", " segments: 999\n", "Unit: WRONG\n", " unit: WRONG\n",
                               "Transcript_sha: wrong\n", "Result: FAILED nothing segmented\n", "Instance: I-2\n"]):
        e = check(gpath, tx, st, note=j(f"r8n{k}.md", honest_note + extra))
        assert any("bound key" in x for x in e), (extra, e); n += 1
    e = check(gpath, tx, st, note=j("r8n-fail.md", honest_note.replace("segments written and checked", "FAILED nothing segmented today")))
    assert any("reports failure" in x for x in e), e; n += 1

    # Noema PDF-SEGMENT r9 plants
    for k, extra in enumerate(["## segments: 999\n", "| segments | 999 |\n", "- [ ] segments: 999\n",
                               "## result: FAILED nothing done\n", "| result | FAILED nothing |\n",
                               "- [ ] result: FAILED nothing\n", "## status: FAILED\n",
                               "transcript-sha: wrong\n", "winner: me\n", "banana: split\n",
                               "status: done and checked\n"]):
        e = check(gpath, tx, st, note=j(f"r9n{k}.md", honest_note + extra))
        assert e, (extra, e); n += 1
    for k, res in enumerate(["not written, nothing segmented today", "no segments were written today",
                             "segments not written and checked", "written but nothing segmented today",
                             "not done, segments missing entirely"]):
        e = check(gpath, tx, st, note=j(f"r9neg{k}.md", honest_note.replace("segments written and checked", res)))
        assert any("failure/negation" in x for x in e), (res, e); n += 1
    bad("r9cap.json", good, "exactly once", stp=j("r9caps.json", {"standards": {"transcript": {"locked": True}, "visual": {"panels_per_page": 4, "Panels_Per_Page": 1}, "structure": {"segmentation": "x"}}}))
    bad("r9capl.json", good, "exactly once", stp=j("r9capls.json", {"standards": {"transcript": {"locked": True}, "visual": [{"key": "panels_per_page", "value": 4}, {"key": "Panels_Per_Page", "value": 1}], "structure": {"segmentation": "x"}}}))
    for k, (where, val) in enumerate([("seg", "S\u200b1"), ("panel", "P\u200b1"), ("panel", "P 1"),
                                      ("panel", "P1\nFAIL injected line here"), ("seg", "S 1")]):
        g = _cp.deepcopy(good)
        if where == "seg": g["segments"][0]["id"] = val
        else:
            g["segments"][0]["panels"][0]["id"] = val
            g["segments"][0]["consolidations"][0]["panel"] = val
        bad(f"r9id{k}.json", g, "not a plain id")
    for k, why in enumerate([["one", "idea", "here"], {"reason": "one idea here"}]):
        g = _cp.deepcopy(good); g["segments"][0]["consolidations"][0]["why"] = why
        bad(f"r9why{k}.json", g, "is not a string")
    for k, hidden in enumerate(["- B005  Hidden beat.\n", "## B005  Hidden beat.\n", "> B005  Hidden beat.\n",
                                "**B005** Hidden beat.\n", "[B005] Hidden beat.\n", "- [ ] B005  Hidden beat.\n",
                                "  | B005 | Hidden beat. |\n"]):
        bad(f"r9tx{k}.json", good, "do not parse",
            txp=j(f"r9tx{k}.md", "B001  Hello there.\nB002  World is big.\n" + hidden + "B003  More words\nB004  end of it.\n"))
    for k, ending in enumerate(["Gen.", "Sen.", "Rep.", "Gov.", "Rev.", "Hon.", "Sgt.", "Col.", "Maj.", "Adm.",
                                "Eq.", "Ref.", "Sec.", "Ch.", "Art.", "est.", "incl.", "cont."]):
        txa = j(f"r9ab{k}.md", f"B001  It ended {ending}\nB002  Smith at dawn.\nB003  More words\nB004  end of it.\n")
        bad(f"r9ab{k}.json", seg2, "splits a sentence", txp=txa)
    # Noema PDF-SEGMENT r10 plants
    for k, ending in enumerate(["Ave.", "Mt.", "Ft.", "min."]):
        txa = j(f"r10ab{k}.md", f"B001  It ended {ending}\nB002  Smith at dawn.\nB003  More words\nB004  end of it.\n")
        bad(f"r10ab{k}.json", seg2, "splits a sentence", txp=txa)
    for k, hidden in enumerate(["`B005` Hidden beat.\n", "<p>B005 Hidden beat.</p>\n",
                                "| **B005** | Hidden beat. |\n", "[^1]: B005 Hidden beat.\n"]):
        bad(f"r10tx{k}.json", good, "do not parse",
            txp=j(f"r10tx{k}.md", "B001  Hello there.\nB002  World is big.\n" + hidden + "B003  More words\nB004  end of it.\n"))
    for k, dupkey in enumerate(["panelsPerPage", "panels\u200b_per_page",
                                "\uff50\uff41\uff4e\uff45\uff4c\uff53\uff3f\uff50\uff45\uff52\uff3f\uff50\uff41\uff47\uff45"]):
        bad(f"r10std{k}.json", good, "exactly once", stp=j(f"r10std{k}s.json",
            {"standards": {"transcript": {"locked": True},
                           "visual": {"panels_per_page": 4, dupkey: 1},
                           "structure": {"segmentation": "x"}}}))
        bad(f"r10stdl{k}.json", good, "exactly once", stp=j(f"r10stdl{k}s.json",
            {"standards": {"transcript": {"locked": True},
                           "visual": [{"key": "panels_per_page", "value": 4},
                                      {"key": dupkey, "value": 1}],
                           "structure": {"segmentation": "x"}}}))
    for k, res in enumerate(["hardly written, segments checked today",
                             "written? no, segments checked today",
                             "wasn\u2019t written, segments checked today"]):
        e = check(gpath, tx, st, note=j(f"r10neg{k}.md",
                  honest_note.replace("segments written and checked", res)))
        assert any("failure/negation" in x for x in e), (res, e); n += 1
    # wake1758 HARDENING plants
    for k, ending in enumerate(["Blvd.", "Rd."]):
        txa = j(f"w1758ab{k}.md", f"B001  It ended {ending}\nB002  Smith at dawn.\nB003  More words\nB004  end of it.\n")
        bad(f"w1758ab{k}.json", seg2, "splits a sentence", txp=txa)
    for k, hidden in enumerate(["<!-- B005  Hidden beat. -->\n", "<!--B005 Hidden beat.-->\n",
                                "<!-- hidden B005 beat. -->\n", "- <!-- B005  Hidden beat. -->\n"]):
        bad(f"w1758tx{k}.json", good, "do not parse",
            txp=j(f"w1758tx{k}.md", "B001  Hello there.\nB002  World is big.\n" + hidden + "B003  More words\nB004  end of it.\n"))
    for k, dupkey in enumerate(["panels_per\u200bpage", "panels\u200bper_page"]):
        bad(f"w1758std{k}.json", good, "exactly once", stp=j(f"w1758std{k}s.json",
            {"standards": {"transcript": {"locked": True},
                           "visual": {"panels_per_page": 4, dupkey: 1},
                           "structure": {"segmentation": "x"}}}))
        bad(f"w1758stdl{k}.json", good, "exactly once", stp=j(f"w1758stdl{k}s.json",
            {"standards": {"transcript": {"locked": True},
                           "visual": [{"key": "panels_per_page", "value": 4},
                                      {"key": dupkey, "value": 1}],
                           "structure": {"segmentation": "x"}}}))
    # v12 unit-from-field plants (Hadi 2026-12-15 20:55: names tied to the JSON field)
    # v13 (Noema r14): transcript path and note unit line bind to .unit.id too,
    # so the honest fixture transcript lives at units/<id>/TRANSCRIPT_LOCKED.md.
    def txat(uid):
        dd = os.path.join(d, "context", "units", uid); os.makedirs(dd, exist_ok=True)
        pp = os.path.join(dd, "TRANSCRIPT_LOCKED.md"); open(pp, "w").write(open(tx).read()); return pp
    tx1 = txat("unit-01")
    uf = j("unit06.json", {"schema": 1, "unit": {"id": "unit-01", "beats": []}})
    assert check(j("v12ok.json", good), tx1, st, unit_from=uf) == [], check(j("v12ok.json", good), tx1, st, unit_from=uf); n += 1
    gU = json.loads(json.dumps(good)); gU["unit"] = "U1"
    e = check(j("v12U.json", gU), tx1, st, unit_from=uf)
    assert any("not exactly the minted unit" in x for x in e), e; n += 1
    e = check(j("v12miss.json", good), tx1, st, unit_from=j("noid.json", {"unit": {"beats": []}}))
    assert any("no usable .unit.id" in x for x in e), e; n += 1
    e = check(j("v12blank.json", good), tx1, st, unit_from=j("blank.json", {"unit": {"id": " unit-01"}}))
    assert any("no usable .unit.id" in x for x in e), e; n += 1
    e = check(j("v12dis.json", good), tx1, st, unit="unit-02", unit_from=uf)
    assert any("disagrees with .unit.id" in x for x in e), e; n += 1
    # field mode follows whatever spelling the compartment holds (no regex), still exact
    ufU = j("unitU.json", {"unit": {"id": "U1"}})
    assert check(j("v12U2.json", gU), txat("U1"), st, unit_from=ufU) == [], check(j("v12U2.json", gU), txat("U1"), st, unit_from=ufU); n += 1
    e = check(j("v12U3.json", good), txat("U1"), st, unit_from=ufU)
    assert any("not exactly the minted unit" in x for x in e), e; n += 1
    # r14-1: note unit line must equal .unit.id (U1 note beside unit-01 segments refused)
    note_ok = "instance: I-1\nunit: unit-01\nsegments: 2\ntranscript_sha: abc123\nresult: segments written and checked\n"
    assert check(j("v13ok.json", good), tx1, st, note=j("v13n-ok.md", note_ok), unit_from=uf) == []; n += 1
    e = check(j("v13n1.json", good), tx1, st, note=j("v13n-U1.md", note_ok.replace("unit: unit-01", "unit: U1")), unit_from=uf)
    assert any("submit note unit" in x for x in e), e; n += 1
    e = check(j("v13n2.json", good), tx1, st, note=j("v13n-none.md", note_ok.replace("unit: unit-01\n", "")), unit_from=uf)
    assert any("submit note unit" in x for x in e), e; n += 1
    # r14-2: another unit's transcript beside this compartment refused
    e = check(j("v13tx.json", good), txat("unit-02"), st, unit_from=uf)
    assert any("compartment and transcript must name the same unit" in x for x in e), e; n += 1
    e = check(j("v13tx2.json", good), tx, st, unit_from=uf)
    assert any("compartment and transcript must name the same unit" in x for x in e), e; n += 1

    # D13 boundary_reason plants (queueR143)
    brg = _cp.deepcopy(good)
    brg["segments"][1]["boundary_reason"] = {"criterion": "subject", "beat": "B003", "why": "a new subject takes over here"}
    assert check(j("br-ok.json", brg), tx, st) == [], check(j("br-ok.json", brg), tx, st); n += 1
    for k, (mut, want) in enumerate([
        ({"criterion": "vibes", "beat": "B003", "why": "a new subject takes over"}, "criterion"),
        ({"criterion": "place", "beat": "B004", "why": "the scene moves indoors"}, "first beat"),
        ({"criterion": "place", "beat": "B003", "why": "moves"}, "<3 distinct words"),
        ({"criterion": "place", "beat": "B003", "why": "the scene moves indoors", "extra": 1}, "unknown keys"),
        ("place", "not an object")]):
        brb = _cp.deepcopy(good); brb["segments"][1]["boundary_reason"] = mut
        bad(f"br-bad{k}.json", brb, want)
    brf = _cp.deepcopy(good)
    brf["segments"][0]["boundary_reason"] = {"criterion": "place", "beat": "B001", "why": "the scene opens indoors here"}
    bad("br-first.json", brf, "first segment")
    # D13 presence flag (queueR157): missing refuses only under the flag
    e = check(j("br-req-missing.json", good), tx, st, require_boundary=True)
    assert any("boundary_reason missing" in x for x in e), e; n += 1
    assert check(j("br-req-ok.json", brg), tx, st, require_boundary=True) == []; n += 1
    assert check(j("br-req-off.json", good), tx, st) == []; n += 1
    pa, pb = j("cmp-a.json", brg), j("cmp-b.json", brg)
    lines, agree = compare(pa, pb); assert agree and "agree=True" in lines[-1], lines; n += 1
    brc = _cp.deepcopy(brg); brc["segments"][1]["boundary_reason"]["criterion"] = "time"
    lines, agree = compare(pa, j("cmp-c.json", brc))
    assert not agree and any("DIVERGE (reason)" in x for x in lines), lines; n += 1
    lines, agree = compare(pa, j("cmp-d.json", {"transcript_sha": "x", "unit": "unit-01", "segments": [
        {"id": "S1", "beats": allb, "panels": [{"id": "P%d" % i, "beats": [b]} for i, b in enumerate(allb)]}]}))
    assert not agree and any("only A cuts" in x for x in lines), lines; n += 1
    lines, agree = compare(pa, j("cmp-e.json", good))  # same cut, no reason on B
    assert not agree, lines; n += 1
    # watchdog0423 changelog-reference plants: defined-beat bullets under a
    # version-changes heading pass; unknown id there, known id outside a
    # changelog, and a later non-changelog section all still refuse.
    txbase = "B001  Hello there.\nB002  World is big.\nB003  More words\nB004  end of it.\n"
    txok = j("wd0423-ok.md", txbase + "## v1 \u2192 v2 changes\n- B002 objective fix: wording.\n- B003\u2013B004 replace v1 split.\n")
    assert check(j("wd0423-ok.json", good), txok, st) == [], check(j("wd0423-ok.json", good), txok, st); n += 1
    bad("wd0423-unknown.json", good, "do not parse",
        txp=j("wd0423-unknown.md", txbase + "## v1 \u2192 v2 changes\n- B005  Hidden beat.\n"))
    bad("wd0423-outside.json", good, "do not parse",
        txp=j("wd0423-outside.md", txbase + "- B002  Shadow narration.\n"))
    bad("wd0423-reset.json", good, "do not parse",
        txp=j("wd0423-reset.md", txbase + "## v1 \u2192 v2 changes\n- B002 objective fix: wording.\n## Decisions\n- B003  Shadow narration.\n"))
    bad("wd0423-before.json", good, "do not parse",
        txp=j("wd0423-before.md", "## v1 \u2192 v2 changes\n- B002 objective fix: wording.\n" + txbase))
    print(f"pdf_segment_check selftest PASS {n}/{n}")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest(); sys.exit(0)
    ap = argparse.ArgumentParser()
    ap.add_argument("file"); ap.add_argument("--transcript"); ap.add_argument("--standards")
    ap.add_argument("--note"); ap.add_argument("--unit"); ap.add_argument("--compare", help="other segments.json: classify boundaries by beat+criterion (D13), exit 0 only on full agreement")
    ap.add_argument("--unit-from", help="unit compartment JSON; the unit name is its .unit.id (v12)")
    ap.add_argument("--require-boundary-reason", action="store_true", help="every non-first segment must carry boundary_reason (D13 presence; binds at PDF-SEGMENT next bump)")
    a = ap.parse_args()
    if a.compare:
        try:
            lines, agree = compare(a.file, a.compare)
        except Exception as ex:
            print(f"compare refused: {ex}"); sys.exit(2)
        print("\n".join(lines)); sys.exit(0 if agree else 1)
    if not a.transcript or not a.standards:
        ap.error("--transcript and --standards are required unless --compare")
    e = check(a.file, a.transcript, a.standards, note=a.note, unit=a.unit, unit_from=a.unit_from, require_boundary=a.require_boundary_reason)
    print("\n".join(e) or "PASS"); sys.exit(1 if e else 0)
