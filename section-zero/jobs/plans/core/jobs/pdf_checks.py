#!/usr/bin/env python3
"""pdf_checks.py — deterministic proof commands for PDF job types (video-agnostic).
  segments <segments.json> --transcript <TRANSCRIPT_LOCKED.md> --standards <video.json|standards.json>
      every beat id in the transcript appears in exactly one segment, in transcript order;
      each segment has <= standards.visual.panels_per_page panels; each consolidation has a non-empty why.
  changes <RAISE10_x.md> --each-cited
      every change line ("- ...") cites a standard id [S:...], a Hadi message [H:...] or a neighbour page [N:...].
  assembled <file.pdf> --pages N [--require-page1 score,changes,gaps]
      file is a real PDF (header + parseable page tree), page count == N, page-1 text
      contains each required marker word.
  scene-lines <file.pdf> [--expect-count N] [--expect-count-from segments.json]
              [--status UNIT_PDF_STATUS.md] [--expect-ids-from segments.json]
      text layer carries the scene list UNIT-JSON recomputes from: one whole line
      `scene: <scene_id>` per scene, at least one, no duplicate ids (same line rule as
      instance_checks.pdf_scene_ids); --expect-count pins the exact scene count,
      --expect-count-from pins it to the segment count in segments.json (one scene
      per segment, read at check time), --status binds the PDF bytes to the single
      final_pdf_sha256: line in the status file. Both flags together must agree.
      --expect-ids-from binds the id LIST: scene lines must equal, in order, each segment's
      scene_id (else id) read from segments.json at check time (count follows; invented
      ids such as `scene: banana` refuse).
  apply-diff <file.pdf> --before-sha SHA --item ID [--before-file old.pdf --allowed-pages 2,3]
      file is a real PDF whose sha256 differs from --before-sha (full 64-hex, the apply
      changed something) and --item is non-empty; with --before-file, sha256(before-file)
      must equal --before-sha (same producer record) and every page outside --allowed-pages must be
      identical in extracted text AND per-page pdftoppm render hash to the before PDF
      (picture/vector-only changes outside allowed pages refuse; pdftoppm missing = refuse).
  context <pack.md> --unit U --segment S --segment-index N [--prev-segment S0] [--root DIR]
          [--standards-ids T1,T2,V5,V7]
      header unit/segment/segment_index equals scope; EVERY non-empty line is a named
      header line (unit/segment/segment_index/carry_in/standards, each at most once) or a
      "- " claim ending "cite: <repo-path> @<sha>" resolving in --root's git (uncited prose
      refuses, r4); carry_in: none only at index 1, else first token exactly
      "<unit>/<prev-segment>" (substring U10/seg-10 refuses for U1/seg-1); with
      --standards-ids the standards: line token set must equal it exactly; CRLF ok.
  panel-diff <diff_record.json> --old-map <old.json> --new-map <new.json>
             --old-sha SHA --new-sha SHA [--child-types A,B]
      UNIT-SYNC-PDF diff proof: both panel maps are non-empty {panel_id: sha256}
      objects (empty map / banana hash / duplicate key refuses), record old_sha/
      new_sha equal the minted shas and differ, changed_panels recomputes exactly
      as added+removed+hash-differing panels, minted is one entry per changed
      panel with unique instance_id and type_id in --child-types when given.
  panel-map <panel_map_<pdf_sha>.json> --segments <segments.json> --pages <pages1,pages2> --pdf <file.pdf> [--emit]
      PJ-PANELMAP-1 producer proof: map is exactly {panel_id: content_sha256} in PDF
      order, recomputed from segments.json panels (beat_ids) + pages_files (lettering
      words, panel_images image_sha) — hand-written/stale maps refuse; filename binds
      sha256(pdf). --emit writes the recomputed map instead of checking it.
  verbatim <draft.json> --transcript <TRANSCRIPT_LOCKED.md>
      every panel balloon's word sequence occurs contiguously in the transcript.
  version-claim <claim.json|claim.md> --git-repo DIR --git-path REPO/REL/PATH.pdf
                [--ref HEAD] [--prev-sha SHA256]
      C464/A-1087 same-sha-refusal gate (D99/D100 enforcement): a PDF version/score
      claim must carry pdf path + full 64-hex sha256 + page count, and the sha256
      must equal sha256 of the bytes in git at <ref>:<git-path> (local/unlanded
      bytes prove nothing; absent/short/mismatched sha refuses). With --prev-sha
      (the last version Hadi reviewed), a claim whose sha equals it refuses as a
      zero-change resend unless the claim is labelled `unchanged: true`.
Exit 0 = pass, 1 = findings (printed). --selftest plants failures."""
import sys, re, json, argparse, os, tempfile, hashlib, subprocess, unicodedata
BEAT = re.compile(r"\bB\d{3}(?:\.\d+)?(?:s\d)?\b")

def std_panels(path):
    d = json.load(open(path)); d = d.get("standards", d)
    for g in ("visual", "structure"):
        v = (d.get(g) or {})
        if isinstance(v, dict) and "panels_per_page" in v: return int(v["panels_per_page"])
        if isinstance(v, list):   # project standards: [{id, rule, key, value}]
            for x in v:
                if isinstance(x, dict) and x.get("key") == "panels_per_page": return int(x["value"])
    return None

def segments(seg, tx, stdp):
    errs = []; S = json.load(open(seg)); segs = S.get("segments", S)
    order = list(dict.fromkeys(BEAT.findall(open(tx).read())))
    cap = std_panels(stdp) if stdp else None
    if cap is None: errs.append("standard_missing: panels_per_page (visual/structure group) — job must STOP")
    seen = []
    for i, s in enumerate(segs):
        seen += s.get("beats", [])
        # PDF-SEGMENT v14 (Hadi 2026-12-15 21:07): no panels_per_page cap per segment; panel count follows the scene.
        for c in s.get("consolidations", []):
            if not str(c.get("why", "")).strip(): errs.append(f"segment {i}: consolidation without why")
    dup = {b for b in seen if seen.count(b) > 1}
    if dup: errs.append(f"beats in more than one segment: {sorted(dup)}")
    miss = [b for b in order if b not in seen]
    if miss: errs.append(f"beats missing: {miss}")
    if [b for b in seen if b in order] != [b for b in order if b in seen]: errs.append("segment order differs from transcript order")
    return errs

def changes(path):
    lines = [l for l in open(path) if l.lstrip().startswith("- ")]
    if not lines: return ["no change lines"]
    return [f"uncited change: {l.strip()[:80]}" for l in lines if not re.search(r"\[(S|H|N):[^\]]+\]", l)]

TEXT_OP = re.compile(rb"\((?P<s>(?:\\.|[^\\)])*)\)\s*(?:Tj|'|\")|\[(?P<a>[^\]]*)\]\s*TJ|(?P<nl>\bT\*|\bTd\b|\bTD\b|\bTm\b|\bBT\b|\bET\b)")
def _pdf_str(b):
    out = re.sub(rb"\\([nrtbf()\\])", lambda m: {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"", b"f": b""}.get(m.group(1), m.group(1)), b)
    return out.decode("latin-1", "ignore")
def _stream_text(st):
    """Text of one content stream: Tj/'/\"/TJ strings joined in order; every positioning or
    block operator (Td TD Tm T* BT ET, and the ' and \" next-line operators) starts a new
    line, so two `scene:` lines on one page stay two lines (Noema n-1808: the old scan joined
    every Tj on a page with spaces and turned them into one line that matched nothing)."""
    buf = []
    for m in TEXT_OP.finditer(st):
        if m.group("nl"): buf.append("\n"); continue
        if m.group("s") is not None:
            if m.group(0).rstrip().endswith((b"'", b'"')): buf.append("\n")
            buf.append(_pdf_str(m.group("s"))); continue
        buf.append("".join(_pdf_str(x) for x in re.findall(rb"\(((?:\\.|[^\\)])*)\)", m.group("a"))))
    return re.sub(r"\n{2,}", "\n", "".join(buf)).strip("\n")
def _raw_pages(data):
    import zlib
    n = len(re.findall(rb"/Type\s*/Page[^s]", data))
    if n == 0: return [], ["PDF has no pages"]
    pages = []
    for m in re.finditer(rb"<<(?P<d>(?:(?!>>\s*stream).)*)>>\s*stream\r?\n(?P<b>.*?)\r?\nendstream", data, re.S):
        body = m.group("b")
        if b"/FlateDecode" in m.group("d"):
            try: body = zlib.decompress(body)
            except zlib.error: continue
        t = _stream_text(body)
        if t: pages.append(t)
    if len(pages) != n:
        pages = (pages + [""] * n)[:n]
    return pages, []
def _pdftotext_pages(path):
    r = subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True)
    if r.returncode: return None
    pages = r.stdout.split("\f")
    if pages and pages[-1].strip() == "": pages = pages[:-1]
    return pages
def pdf_pages(path):
    """(page_texts, errors). Backend order: pypdf/PyPDF2, then pdftotext (the reader
    instance_checks.pdf_scene_ids uses, so both see the same lines), then a raw stream scan
    (Flate-decoded, one line per positioning operator). PDF_CHECKS_BACKEND=pypdf|pdftotext|raw
    forces one (selftest plants every backend)."""
    data = open(path, "rb").read()
    if not data.startswith(b"%PDF-"): return [], ["not a PDF (no %PDF header)"]
    force = os.environ.get("PDF_CHECKS_BACKEND", "")
    PdfReader = None
    if force in ("", "pypdf"):
        try:
            from pypdf import PdfReader
        except ImportError:
            try:
                from PyPDF2 import PdfReader
            except ImportError:
                PdfReader = None
    if PdfReader:
        try:
            r = PdfReader(path)
            return [(pg.extract_text() or "") for pg in r.pages], []
        except Exception as e:
            return [], [f"PDF does not parse: {e}"]
    if force in ("", "pdftotext"):
        import shutil
        if shutil.which("pdftotext"):
            pages = _pdftotext_pages(path)
            if pages is None: return [], ["PDF does not parse (pdftotext failed)"]
            n = len(re.findall(rb"/Type\s*/Page[^s]", data))
            if n and len(pages) != n: pages = (pages + [""] * n)[:n]
            return pages, []
    return _raw_pages(data)

def assembled(path, pages, require_page1, refuse_maker_score=False):
    texts, errs = pdf_pages(path)
    if errs: return errs
    if len(texts) != pages: errs.append(f"page count {len(texts)} != expected {pages}")
    for w in [x for x in (require_page1 or "").split(",") if x]:
        if w.lower() not in texts[0].lower(): errs.append(f"page 1 missing marker: {w}")
    if refuse_maker_score:   # ENGFIX2-1528 / PDF-ASSEMBLE v15: no maker score rendered into the PDF (blind FRESH input)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from pdf_fresh_check import maker_score_hits
        for i, t in enumerate(texts):
            h = maker_score_hits(t)
            if h: errs.append(f"page {i + 1} renders a maker score {sorted(set(h))[:4]} (blind FRESH input; values belong in record_file score_source)")
    return errs

SCENE_LINE = re.compile(r"^\s*scene:\s*(\S+)\s*$", re.M)
def _strict_json(path):
    """PDF-FINAL100 r8: duplicate JSON keys (id banana-then-S1) passed
    last-wins. Refuse any duplicate key at any level."""
    def hook(pairs):
        d = {}
        for k, v in pairs:
            if k in d: raise ValueError(f"duplicate JSON key {k!r}")
            d[k] = v
        return d
    return json.load(open(path), object_pairs_hook=hook)

def _segment_scene_ids(seg_path):
    """Expected scene ids, in order, from segments.json: one scene per segment, scene id =
    the segment's `scene_id` when present, else its `id`. Missing/duplicate ids refuse.
    r8: ids must be non-empty strings; JSON true / numeric 1 were stringified
    and matched 'scene: True' / 'scene: 1' lines."""
    S = _strict_json(seg_path); segs = S.get("segments", S) if isinstance(S, dict) else S
    if not isinstance(segs, list) or not segs: raise ValueError("no segments list")
    ids = []
    for i, g in enumerate(segs, 1):
        if not isinstance(g, dict): raise ValueError(f"segment {i} is not an object")
        v = g["scene_id"] if "scene_id" in g else g.get("id")
        if not isinstance(v, str) or not v.strip() or v != v.strip() or len(v.split()) != 1:
            raise ValueError(f"segment {i} has no id/scene_id: {v!r} is not a non-empty string id")
        ids.append(v)
    if len(set(ids)) != len(ids): raise ValueError(f"duplicate segment scene ids {sorted({x for x in ids if ids.count(x) > 1})}")
    return ids

def scene_lines(path, expect_count=None, expect_count_from=None, status=None, expect_ids_from=None):
    texts, errs = pdf_pages(path)
    if errs: return errs
    errs = []
    want_ids = None
    if expect_ids_from is not None:
        try: want_ids = _segment_scene_ids(expect_ids_from)
        except Exception as e: return [f"expect-ids-from unreadable: {expect_ids_from}: {e}"]
        if expect_count is not None and expect_count != len(want_ids):
            errs.append(f"expect-count {expect_count} disagrees with {len(want_ids)} segment scene ids in {expect_ids_from}")
        expect_count = len(want_ids)
    if expect_count_from is not None:
        try:
            S = _strict_json(expect_count_from); segs = S.get("segments", S) if isinstance(S, dict) else S
            if not isinstance(segs, list) or not segs: raise ValueError("no segments list")
            from_count = len(segs)
        except Exception as e:
            return [f"expect-count-from unreadable: {expect_count_from}: {e}"]
        if expect_count is not None and expect_count != from_count:
            errs.append(f"expect-count {expect_count} disagrees with segment count {from_count} in {expect_count_from}")
        expect_count = from_count
    if status is not None:
        try: lines = open(status, encoding="utf-8", errors="replace").read().splitlines()
        except OSError as e: return errs + [f"status unreadable: {status}: {e}"]
        # UNIT-PDF r8: decorated duplicate final_pdf_sha256 status lines
        # (**final_pdf_sha256:**, > final_pdf_sha256:) were invisible.
        for l in lines:
            if re.match(r"^\s*[>#\-*+~\s]*[*_~`]*final_pdf_sha256[*_~`]*\s*[:=]", l) \
                    and not re.fullmatch(r"final_pdf_sha256: [0-9a-f]{64}", l):
                errs.append(f"decorated/malformed final_pdf_sha256 status line refused: {l.strip()[:60]!r}")
        hits = [l.split(":", 1)[1].strip() for l in lines if re.match(r"^final_pdf_sha256\s*:", l)]
        # r8: status unit vs segments unit unbound (segments unit: 8 sealed)
        seg_unit = None
        for src in (expect_ids_from, expect_count_from):
            if src:
                try:
                    S = _strict_json(src)
                    if isinstance(S, dict) and "unit" in S: seg_unit = S["unit"]
                except Exception:
                    pass
        st_unit = [l.split(":", 1)[1].strip() for l in lines
                   if re.fullmatch(r"unit: \S+", l)]
        if seg_unit is not None and st_unit and \
                str(seg_unit).lstrip("0") != st_unit[0].lstrip("0"):
            errs.append(f"segments unit {seg_unit!r} != status unit {st_unit[0]!r}")
        if len(hits) != 1:
            errs.append(f"status must carry exactly one final_pdf_sha256: line, found {len(hits)}")
        elif not re.fullmatch(r"[0-9a-f]{64}", hits[0]):
            errs.append(f"status final_pdf_sha256 not a full sha256: {hits[0][:80]!r}")
        elif hashlib.sha256(open(path, "rb").read()).hexdigest() != hits[0]:
            errs.append("pdf sha256 != status final_pdf_sha256 (scene list not on the approved bytes)")
    # r8: extra 'Scene: banana' / 'SCENE: potato' lines were ignored by the
    # lowercase regex. Any scene-key line that is not the exact lowercase
    # form refuses.
    for ln in "\n".join(texts).splitlines():
        # UNIT-PDF r8: **scene:** banana, - scene: potato, not scene: zebra
        # beside the exact list sealed; decorated/list/negated scene-key
        # lines refuse, only exact 'scene: <id>' may name a scene.
        if SCENE_LINE.match(ln):
            continue
        # PDF-FINAL100 r9: table/checkbox/link/flow scene claims and
        # colon-less Scene banana were still invisible. Normalise
        # (NFKC + zero-width strip) and see through the wrappers.
        _zw = dict.fromkeys(map(ord, "\ufeff\u200b\u200c\u200d\u2060\u00ad"), None)
        _c = unicodedata.normalize("NFKC", ln).translate({**_zw, 0x2018: 96, 0x2019: 96, 0x201c: 34, 0x201d: 34})  # pdftotext renders ` as \u2018
        _c = re.sub(r"^\s*(?:>\s*)*(?:#{1,6}\s+)?"
                    r"(?:[-*+]\s+(?:\[[ xX]\]\s+)?|\d+[.)]\s+|\[[ xX]\]\s+)?\s*"
                    r"(?:\{\s*|\|\s*|\[\s*|(?:<[^>]+>\s*)+)?"
                    r"(?:\*\*|__|~~|\*|_|\"|'|`)?", "", _c)
        if re.match(r"scene(?:\s*[:=]|\s+\S|\s*\||\s*\])", _c, re.I) or \
                re.match(r"^\s*[>#\-*+~\s]*?(?:not|no|never)?\s*[*_~`]*scene[*_~`]*\s*[:=]",
                    ln, re.I):
            errs.append(f"capitalised/malformed scene line refused (exact 'scene: <id>' only): {ln.strip()[:60]!r}")
    ids = SCENE_LINE.findall("\n".join(texts))
    if not ids: return errs + ["text layer has no `scene: <scene_id>` scene-list lines (one whole line per scene required)"]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup: errs.append(f"duplicate scene ids in scene list: {dup}")
    if expect_count is not None and len(ids) != expect_count:
        errs.append(f"scene list has {len(ids)} scene lines, expected {expect_count}")
    if want_ids is not None and ids != want_ids:
        errs.append(f"scene ids {ids} != segment scene ids {want_ids} from {expect_ids_from} (same ids, same order; invented ids refuse)")
    return errs

def panel_diff(record, old_map, new_map, old_sha, new_sha, child_types=""):
    """UNIT-SYNC-PDF r6-2: the diff step's checker. Maps are panel_id -> content
    sha256; the record must recompute from them, never merely claim a diff.
    Empty maps refuse (r6-1: an empty sync must not seal vacuously)."""
    errs = []
    def load_map(path, label):
        try: m = _strict_json(path)
        except Exception as e: errs.append(f"{label} unreadable: {path}: {e}"); return None
        if not isinstance(m, dict) or not m:
            errs.append(f"{label} must be a non-empty panel_id -> sha256 object"); return None
        for k, v in m.items():
            if not isinstance(k, str) or not k.strip() or k != k.strip():
                errs.append(f"{label} panel id {k!r} is not a clean non-empty string")
            if not isinstance(v, str) or not re.fullmatch(r"[0-9a-f]{64}", v):
                errs.append(f"{label}[{k!r}] is not a full sha256 content hash: {str(v)[:40]!r}")
        return m
    old = load_map(old_map, "old panel map"); new = load_map(new_map, "new panel map")
    try: rec = _strict_json(record)
    except Exception as e: return errs + [f"diff record unreadable: {record}: {e}"]
    if not isinstance(rec, dict): return errs + ["diff record is not a JSON object"]
    if set(rec) != {"old_sha", "new_sha", "changed_panels", "minted"}:
        errs.append(f"diff record keys {sorted(rec)} != [changed_panels, minted, new_sha, old_sha]")
    if rec.get("old_sha") != old_sha: errs.append("diff record old_sha != minted old sha")
    if rec.get("new_sha") != new_sha: errs.append("diff record new_sha != minted new sha")
    if old_sha == new_sha: errs.append("old and new PDF sha are identical: nothing to sync")
    changed = rec.get("changed_panels"); minted = rec.get("minted")
    if not isinstance(changed, list) or not all(isinstance(x, str) and x for x in changed):
        errs.append("changed_panels must be a list of panel id strings"); changed = []
    if len(set(changed)) != len(changed): errs.append("changed_panels has duplicates")
    if old is not None and new is not None:
        want = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
        if sorted(changed) != want:
            errs.append(f"changed_panels {sorted(changed)} != recomputed panel diff {want} (added/removed/hash-differing)")
    if not isinstance(minted, list):
        errs.append("minted must be a list"); minted = []
    types = [x for x in child_types.split(",") if x]
    panels, insts = [], []
    for i, m in enumerate(minted):
        if not isinstance(m, dict) or set(m) != {"panel_id", "instance_id", "type_id"}:
            errs.append(f"minted[{i}] must carry exactly panel_id/instance_id/type_id"); continue
        panels.append(m["panel_id"]); insts.append(m["instance_id"])
        if not isinstance(m["instance_id"], str) or not m["instance_id"].strip():
            errs.append(f"minted[{i}] instance_id is empty")
        if types and m["type_id"] not in types:
            errs.append(f"minted[{i}] type_id {m['type_id']!r} not in child types {types}")
    if sorted(panels) != sorted(changed):
        errs.append("minted panel_ids do not equal changed_panels (one child per changed panel)")
    if len(set(insts)) != len(insts): errs.append("minted instance_ids are not unique")
    return errs

def _panel_map_expected(segments_path, pages_csv):
    """Recompute {panel_id: content_sha256} in PDF order from producer truth:
    segments.json panel order + beat_ids, pages_files lettering + image_sha.
    Content hash covers words AND picture (r-868 pick 2). Raises ValueError."""
    S = _strict_json(segments_path); segs = S.get("segments", S) if isinstance(S, dict) else S
    if not isinstance(segs, list) or not segs: raise ValueError("no segments list")
    seg_panels = []  # (segment_id, panel_id, beat_ids)
    for sg in segs:
        if not isinstance(sg, dict) or not sg.get("id"): raise ValueError("segment without id")
        panels = sg.get("panels")
        if not isinstance(panels, list) or not panels: raise ValueError(f"segment {sg['id']} has no panels")
        for pn in panels:
            if not isinstance(pn, dict) or not pn.get("id"): raise ValueError(f"segment {sg['id']} panel without id")
            beats = pn.get("beats", [])
            if not isinstance(beats, list) or not all(isinstance(b, str) and b for b in beats):
                raise ValueError(f"panel {pn['id']} beats not a list of beat ids")
            seg_panels.append((sg["id"], pn["id"], beats))
    ids = [x[1] for x in seg_panels]
    if len(set(ids)) != len(ids): raise ValueError("duplicate panel id in segments.json")
    page_files = [x for x in pages_csv.split(",") if x]
    if len(page_files) != len(segs):
        raise ValueError(f"{len(page_files)} pages_files for {len(segs)} segments")
    lettering, image_sha = {}, {}
    for (sg, pf) in zip(segs, page_files):
        doc = _strict_json(pf)
        if not isinstance(doc, dict): raise ValueError(f"{pf} is not a pages object")
        if doc.get("segment") != sg["id"]:
            raise ValueError(f"{pf} segment {doc.get('segment')!r} != segments order {sg['id']!r}")
        want = [pn["id"] for pn in sg["panels"]]
        if doc.get("panel_ids") != want:
            raise ValueError(f"{pf} panel_ids {doc.get('panel_ids')} != segment {sg['id']} panels {want}")
        pi = doc.get("panel_images")
        if not isinstance(pi, list) or [x.get("panel_id") if isinstance(x, dict) else None for x in pi] != want:
            raise ValueError(f"{pf} panel_images do not label {want} in order")
        for x in pi:
            if not re.fullmatch(r"[0-9a-f]{64}", str(x.get("image_sha", ""))):
                raise ValueError(f"{pf} panel {x.get('panel_id')} image_sha not full sha256")
            image_sha[x["panel_id"]] = x["image_sha"]
        for pg in doc.get("pages", []):
            for b in (pg.get("balloons") or []):
                if not isinstance(b, dict) or b.get("panel_id") not in want or not isinstance(b.get("lettering"), str):
                    raise ValueError(f"{pf} balloon for unknown/malformed panel {b!r:.60}")
                lettering.setdefault(b["panel_id"], []).append(b["lettering"].replace("**", ""))
    out = {}
    for _sid, pid, beats in seg_panels:
        canon = json.dumps({"panel_id": pid, "beat_ids": beats,
                            "balloons": lettering.get(pid, []), "image_sha": image_sha[pid]},
                           sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        out[pid] = hashlib.sha256(canon.encode()).hexdigest()
    return out

def panel_map(map_path, segments_path, pages_csv, pdf_path, emit=False, map_name="", record_path=""):
    errs = []
    try: want = _panel_map_expected(segments_path, pages_csv)
    except Exception as e: return [f"panel-map inputs refuse: {e}"]
    try: pdf_sha = hashlib.sha256(open(pdf_path, "rb").read()).hexdigest()
    except Exception as e: return [f"pdf unreadable: {pdf_path}: {e}"]
    want_name = map_name or f"panel_map_{pdf_sha}.json"
    if os.path.basename(map_path) != want_name:
        errs.append(f"map filename {os.path.basename(map_path)} != {want_name} — map not bound to these PDF bytes")
    if record_path:
        try: rec = open(record_path).read()
        except Exception as e: errs.append(f"record unreadable: {record_path}: {e}"); rec = ""
        m = re.findall(r"(?m)^pdf_sha:\s*([0-9a-f]{64})\s*$", rec)
        if m != [pdf_sha]:
            errs.append(f"record pdf_sha {m} != sha256(pdf) {pdf_sha} — map/record not bound to these PDF bytes")
    if emit:
        if errs: return errs
        with open(map_path, "w") as f: json.dump(want, f, indent=1); f.write("\n")
        return []
    try: got = _strict_json(map_path)
    except Exception as e: return errs + [f"panel map unreadable: {map_path}: {e}"]
    if not isinstance(got, dict) or not got:
        return errs + ["panel map must be a non-empty {panel_id: content_sha256} object"]
    if list(got) != list(want):
        errs.append(f"panel map panel order {list(got)} != PDF order {list(want)}")
    for pid in want:
        if got.get(pid) != want[pid]:
            errs.append(f"panel {pid} content hash != recomputed from segments+pages (hand-written or stale map)")
    for pid in got:
        if pid not in want: errs.append(f"panel {pid} in map but not in segments.json")
    return errs


def apply_diff(path, before_sha, item, before_file=None, allowed_pages=""):
    texts, errs = pdf_pages(path)
    if errs: return errs
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if sha == before_sha: errs.append("sha256 unchanged from before-sha: apply changed nothing")
    if not re.fullmatch(r"[0-9a-f]{64}", before_sha or ""):
        errs.append("before-sha is not a full 64-hex sha256")
    if not (item or "").strip():
        errs.append("item id empty: apply is not bound to a feedback item")
    if before_file:
        bsha = hashlib.sha256(open(before_file, "rb").read()).hexdigest()
        if bsha != before_sha:
            errs.append(f"sha256(before-file) {bsha} != --before-sha {before_sha}: before file is not the producer record's PDF")
        old, oerrs = pdf_pages(before_file)
        if oerrs: return errs + [f"before-file: {e}" for e in oerrs]
        if len(old) != len(texts): errs.append(f"page count changed {len(old)} -> {len(texts)}")
        allowed = {int(x) for x in allowed_pages.split(",") if x.strip()}
        for i, (a, b) in enumerate(zip(old, texts), 1):
            if i not in allowed and a != b:
                errs.append(f"page {i} changed but is not in allowed-pages {sorted(allowed)}")
        # non-text payload: per-page render hashes outside allowed_pages must match
        # (comic panel pictures are the content; text-only compare sealed picture swaps)
        ro, rerr = _render_hashes(before_file); rn, rerr2 = _render_hashes(path)
        if rerr or rerr2:
            errs.append(f"render compare unavailable: {rerr or rerr2} (refusing, not passing)")
        elif len(ro) != len(rn):
            errs.append(f"render page count changed {len(ro)} -> {len(rn)}")
        else:
            for i, (a, b) in enumerate(zip(ro, rn), 1):
                if i not in allowed and a != b:
                    errs.append(f"page {i} render changed (non-text content) but is not in allowed-pages {sorted(allowed)}")
    return errs

def _render_hashes(path):
    """sha256 of each page rendered by pdftoppm at 72dpi, in page order."""
    import shutil, glob
    if not shutil.which("pdftoppm"): return [], "pdftoppm not found"
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run(["pdftoppm", "-png", "-r", "72", path, os.path.join(d, "pg")],
                           capture_output=True, text=True)
        if r.returncode: return [], f"pdftoppm failed: {r.stderr.strip()[:200]}"
        files = sorted(glob.glob(os.path.join(d, "pg-*.png")),
                       key=lambda f: int(re.search(r"-(\d+)\.png$", f).group(1)))
        if not files: return [], "pdftoppm produced no pages"
        return [hashlib.sha256(open(f, "rb").read()).hexdigest() for f in files], None

CITE = re.compile(r"\bcite:\s*(\S+)\s+@([0-9a-f]{7,40})\s*$")
def _git_root(root, pack):
    """queueR159: minted --root may name a minter-machine path absent on
    the picking lane. Resolve: given root if it is a git repo, else
    $SZ_GIT_ROOT, else .git ancestors of cwd then of the pack. None =
    no repo provisioned (caller errors naming the provision, never a
    silent cite pass)."""
    cands = [root, os.environ.get("SZ_GIT_ROOT", "")]
    # TLDR-0522 [L:cron]: lane workers repeatedly hand-set SZ_GIT_ROOT to
    # the sibling mirror (section-zero/repo beside polish/). Derive it
    # from the pack's own ancestors so the minted check runs as written.
    d = os.path.dirname(os.path.abspath(pack))
    while True:
        cands.append(os.path.join(os.path.dirname(d), "repo"))
        if os.path.dirname(d) == d: break
        d = os.path.dirname(d)
    for start in (os.getcwd(), os.path.dirname(os.path.abspath(pack))):
        d = start
        while True:
            cands.append(d)
            if os.path.dirname(d) == d: break
            d = os.path.dirname(d)
    for c in cands:
        if c and os.path.exists(os.path.join(c, ".git")): return c  # dir or worktree file (r11-2)
    return None

def context(path, unit, segment, index, prev_segment=None, root=".", standards_ids=None):
    raw = open(path, "rb").read().decode("utf-8", "replace").replace("\r\n", "\n").replace("\r", "\n")
    lines = [l.rstrip() for l in raw.split("\n")]
    errs = []
    hdr = {}
    for l in lines:
        if not l.strip(): continue
        m = re.match(r"^(unit|segment|segment_index|carry_in|standards):\s*(.*)$", l)
        if m:
            if m.group(1) in hdr: errs.append(f"duplicate header line: {m.group(1)}")
            else: hdr[m.group(1)] = m.group(2).strip()
        elif l.lstrip().startswith("- "):
            pass
        else:
            errs.append(f"non-claim prose line refused: {l.strip()[:80]}")
    if not re.fullmatch(r"unit-\d{2}", unit or ""): errs.append(f"scope unit {unit!r} not canonical unit-NN")
    if not re.fullmatch(r"unit-\d{2}", hdr.get("unit") or ""): errs.append(f"header unit {hdr.get('unit')!r} not canonical unit-NN")
    if hdr.get("unit") != unit: errs.append(f"header unit {hdr.get('unit')!r} != scope unit {unit!r}")
    if hdr.get("segment") != segment: errs.append(f"header segment {hdr.get('segment')!r} != scope segment {segment!r}")
    if hdr.get("segment_index") != str(index): errs.append(f"header segment_index {hdr.get('segment_index')!r} != {index}")
    if standards_ids:
        want = [x for x in re.split(r"[,\s]+", standards_ids) if x]
        got = [x for x in re.split(r"[,\s]+", hdr.get("standards", "")) if x]
        if sorted(got) != sorted(want) or len(got) != len(set(got)):
            errs.append(f"standards ids {got} != injected {want}")
    ci = hdr.get("carry_in", "")
    if not ci: errs.append("carry_in empty or missing")
    elif index == 1 and ci != "none": errs.append("carry_in must be exactly 'none' at segment_index 1")
    elif index > 1:
        if ci == "none": errs.append("carry_in none refused after segment_index 1")
        if not prev_segment: errs.append("prev-segment fill required when segment_index > 1")
        elif ci.split()[0] != f"{unit}/{prev_segment}":
            errs.append(f"carry_in first token {ci.split()[0]!r} != exact {unit}/{prev_segment}")
    claims = [l for l in lines if l.lstrip().startswith("- ")]
    if not claims: errs.append("no claim lines")
    # Whole-group bind (n-3159/n-3160/n-3161): noema packs omitted the
    # three whole-group standards claims the ravi twin carries (REG37
    # 10 vs 13 claims, REG38 9 vs 14) and passed every gate -- the
    # standards header named whole groups while no claim carried them.
    # A standards-bound pack (the type check always passes
    # --standards-ids) must carry all three as cited claims.
    if standards_ids:
        _wg = [("13-arrows local-space claim", r"\b13\s+arrows\b"),
               ("narration-adds-meaning claim", r"narration adds meaning"),
               ("apply-groups-whole claim", r"groups whole|never cherry-picked")]
        for _name, _rx in _wg:
            if not any(re.search(_rx, l, re.I) for l in claims):
                errs.append(f"whole-group standards claim missing: {_name} — pack must carry the 13-arrows, narration-adds-meaning and apply-groups-whole claims, each cited to the standards file (n-3161)")
    for l in claims:
        m = CITE.search(l)
        if not m: errs.append(f"uncited claim: {l.strip()[:80]}"); continue
        src, sha = m.groups()
        groot = _git_root(root, path)
        if groot is None:
            errs.append(f"cite root unprovisioned: --root {root!r} is not a git repo here and no SZ_GIT_ROOT/.git ancestor — lane sync must provision the cited repo"); continue
        r = subprocess.run(["git", "-C", groot, "cat-file", "-e", f"{sha}:{src}"],
                           capture_output=True, text=True)
        if r.returncode != 0: errs.append(f"cite does not resolve: {src} @{sha}")
    return errs

def _words(t): return re.findall(r"[a-z0-9']+", t.lower())
def verbatim(path, transcript):
    errs = []; tw = " " + " ".join(_words(open(transcript, encoding="utf-8", errors="replace").read())) + " "
    D = json.load(open(path)); panels = D.get("panels", [])
    if not panels: return ["no panels"]
    for i, p in enumerate(panels):
        for b in p.get("balloons", []):
            text = b.get("text", "") if isinstance(b, dict) else str(b)
            bw = _words(text)
            if not bw: errs.append(f"panel {i}: empty balloon")
            elif (" " + " ".join(bw) + " ") not in tw:
                errs.append(f"panel {i}: balloon not verbatim in transcript: {text[:60]!r}")
    return errs



def _claim_fields(path):
    """Claim fields from STATUS.json-style JSON or `key: value` markdown lines.
    Duplicate keys refuse (a second sha line must not hide the first)."""
    text = open(path, encoding="utf-8").read()
    fields, errs = {}, []
    if text.lstrip().startswith("{"):
        try:
            d = json.loads(text, object_pairs_hook=lambda pairs: (_ for _ in ()).throw(
                ValueError("duplicate key")) if len({k for k, _ in pairs}) != len(pairs)
                else dict(pairs))
        except Exception as e:
            return {}, [f"claim is not strict JSON: {e}"]
        if not isinstance(d, dict): return {}, ["claim JSON is not an object"]
        for k, v in d.items():
            if isinstance(v, (str, int, float, bool)):
                fields[str(k).strip().lower()] = str(v).strip()
        return fields, errs
    for line in text.splitlines():
        m = re.match(r"^\s*[*_~`>\- ]*([A-Za-z_][A-Za-z0-9_]*)[*_~`]*\s*[:=]\s*(\S.*?)\s*$", line)
        if not m: continue
        k = m.group(1).lower()
        if k in fields: errs.append(f"duplicate claim field {k!r} (ambiguous claim refuses)")
        fields[k] = m.group(2).strip(" \"'`")
    return fields, errs


def _ver_num(v):
    m = re.fullmatch(r"v?([1-9][0-9]*)", (v or "").strip().lower())
    return int(m.group(1)) if m else None


def version_claim(claim, git_repo, git_path, ref="HEAD", prev_sha="", prev_claim=""):
    """C464/A-1087 + D100: refuse a version/score claim not bound to bytes
    in git; a version bump whose sha equals the previous claim's sha is a
    zero-change resend and refuses; an unscored claim is WIP and must say
    so in the claim and in the pdf filename. --prev-claim derives the
    previous sha/version from the previous claim file itself, so no caller
    hand-copies a sha (the copy is where a same-sha resend slips through)."""
    try:
        f, errs = _claim_fields(claim)
    except OSError as e:
        return [f"claim unreadable: {e}"]
    prev_ver = None
    if prev_claim:
        try:
            pf, perrs = _claim_fields(prev_claim)
        except OSError as e:
            return errs + [f"prev claim unreadable: {e}"]
        errs += [f"prev claim: {e}" for e in perrs]
        psha = next((pf[k] for k in ("sha256", "pdf_sha256", "final_pdf_sha256", "sha")
                     if pf.get(k)), "")
        if not re.fullmatch(r"[0-9a-f]{64}", psha or ""):
            errs.append("prev claim carries no full sha256 (cannot prove this version changed)")
        elif prev_sha and prev_sha != psha:
            errs.append("--prev-sha disagrees with --prev-claim sha256 (ambiguous previous version refuses)")
        else:
            prev_sha = psha
        prev_ver = _ver_num(pf.get("version", ""))
    ver = _ver_num(f.get("version", ""))
    if f.get("version") and ver is None:
        errs.append(f"claim version {f['version']!r} is not v<N> (version bump cannot be checked)")
    if prev_ver is not None and ver is not None and ver <= prev_ver \
            and f.get("unchanged", "").lower() not in ("true", "yes"):
        errs.append(f"version v{ver} does not bump previous v{prev_ver} "
                    "(relabelled old version refused; `unchanged: true` if honest)")
    wip = f.get("wip", "").lower() in ("true", "yes")
    if not f.get("score") and not wip:
        errs.append("unscored claim without `wip: true` (D100: WIP unscored, labelled, "
                    "never presented as the candidate)")
    if wip and "wip" not in os.path.basename(
            next((f[k] for k in ("pdf", "pdf_path", "path") if f.get(k)), "")).lower():
        errs.append("wip claim pdf filename carries no WIP label (D100: labelled in filename)")
    claimed = next((f[k] for k in ("sha256", "pdf_sha256", "final_pdf_sha256", "sha") if f.get(k)), "")
    pdf_field = next((f[k] for k in ("pdf", "pdf_path", "path") if f.get(k)), "")
    pages_field = next((f[k] for k in ("pages", "page_count") if f.get(k)), "")
    if not any(f.get(k) for k in ("version", "score")):
        errs.append("claim carries neither version nor score (nothing to bind)")
    if not pdf_field:
        errs.append("claim carries no pdf path (D100: path + sha + page count required)")
    if not claimed:
        errs.append("claim carries no sha256 (absent sha refuses: unbound version/score)")
    elif not re.fullmatch(r"[0-9a-f]{64}", claimed):
        errs.append(f"claimed sha {claimed[:16]!r} is not a full lower-case 64-hex sha256 (short sha refuses)")
    if not re.fullmatch(r"[1-9][0-9]*", pages_field or ""):
        errs.append(f"claim page count {pages_field!r} is not a positive integer (D100: page count required)")
    if prev_sha:
        if not re.fullmatch(r"[0-9a-f]{64}", prev_sha):
            errs.append("--prev-sha is not a full lower-case 64-hex sha256")
        elif claimed == prev_sha and f.get("unchanged", "").lower() not in ("true", "yes"):
            errs.append("same sha as previous reviewed version: zero-change resend refused "
                        "(label `unchanged: true` if that is the honest claim)")
    if not git_path or git_path.startswith("/") or ".." in git_path.split("/"):
        errs.append(f"--git-path {git_path!r} must be a repo-relative path")
        return errs
    if pdf_field and os.path.basename(pdf_field) != os.path.basename(git_path):
        errs.append(f"claim pdf {pdf_field!r} basename != --git-path {git_path!r} basename")
    r = subprocess.run(["git", "-C", git_repo, "cat-file", "-p", f"{ref}:{git_path}"],
                       capture_output=True)
    if r.returncode != 0:
        errs.append(f"pdf bytes absent in git at {ref}:{git_path} (unlanded version refuses)")
        return errs
    data = r.stdout
    if not data.startswith(b"%PDF-"):
        errs.append(f"git bytes at {ref}:{git_path} are not a PDF (no %PDF header)")
    real = hashlib.sha256(data).hexdigest()
    if re.fullmatch(r"[0-9a-f]{64}", claimed or "") and real != claimed:
        errs.append(f"claimed sha256 {claimed[:12]} != sha256(git bytes {ref}:{git_path}) {real[:12]}")
    if re.fullmatch(r"[1-9][0-9]*", pages_field or ""):
        n = len(re.findall(rb"/Type\s*/Page[^s]", data))
        if n and n != int(pages_field):
            errs.append(f"claimed page count {pages_field} != git PDF page count {n}")
    return errs


def selftest():
    d = tempfile.mkdtemp(); ok = 0
    j = lambda n, o: json.dump(o, open(os.path.join(d, n), "w")) or os.path.join(d, n)
    tx = os.path.join(d, "t.md"); open(tx, "w").write("B001 hello. B002 world. B003 end.")
    st = j("std.json", {"standards": {"visual": {"panels_per_page": 4}}})
    good = j("g.json", {"segments": [{"beats": ["B001", "B002"], "panels": [1, 2], "consolidations": [{"why": "one idea"}]}, {"beats": ["B003"], "panels": [1]}]})
    assert segments(good, tx, st) == []; ok += 1
    assert segments(good, tx, j("l.json", {"visual": [{"id": "V7", "key": "panels_per_page", "value": 4}]})) == []; ok += 1
    assert any("missing" in e for e in segments(j("m.json", {"segments": [{"beats": ["B001"], "panels": [1]}]}), tx, st)); ok += 1
    assert any("more than one" in e for e in segments(j("d.json", {"segments": [{"beats": ["B001", "B002"], "panels": [1]}, {"beats": ["B002", "B003"], "panels": [1]}]}), tx, st)); ok += 1
    # PDF-SEGMENT v14: five panels in one segment under panels_per_page 4 is no longer a cap finding
    assert not any("panels >" in e for e in segments(j("p.json", {"segments": [{"beats": ["B001", "B002", "B003"], "panels": [1, 2, 3, 4, 5]}]}), tx, st)); ok += 1
    assert any("order" in e for e in segments(j("o.json", {"segments": [{"beats": ["B002", "B001", "B003"], "panels": [1]}]}), tx, st)); ok += 1
    assert any("standard_missing" in e for e in segments(good, tx, j("e.json", {"standards": {}}))); ok += 1
    c = os.path.join(d, "c.md"); open(c, "w").write("- tighten balloon p3 [S:visual.balloons]\n- new sky\n")
    assert len(changes(c)) == 1; ok += 1
    def mkpdf(name, page_texts, flate=False):
        import zlib
        objs = []; pages_kids = []
        content_ids = []
        for i, t in enumerate(page_texts):
            lines = t if isinstance(t, list) else [t]   # list = several text lines on one page
            txt = [x for x in lines if not x.startswith("!")]
            raw = " ".join(x[1:] for x in lines if x.startswith("!"))
            stream = ("BT /F1 12 Tf 72 720 Td " + " 0 -16 Td ".join(f"({x}) Tj" for x in txt) + " ET " + raw).encode()
            filt = b""
            if flate: stream = zlib.compress(stream); filt = b" /Filter /FlateDecode"
            content_ids.append(4 + 2 * i)
            objs.append((4 + 2 * i, b"<< /Length " + str(len(stream)).encode() + filt + b" >>\nstream\n" + stream + b"\nendstream"))
            pages_kids.append(f"{3 + 2 * i} 0 R")
            objs.append((3 + 2 * i, f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents {4 + 2 * i} 0 R /Resources << /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >> >>".encode()))
        objs += [(1, b"<< /Type /Catalog /Pages 2 0 R >>"),
                 (2, f"<< /Type /Pages /Kids [{' '.join(pages_kids)}] /Count {len(page_texts)} >>".encode())]
        out = b"%PDF-1.4\n"; offsets = {}
        for num, body in sorted(objs):
            offsets[num] = len(out); out += f"{num} 0 obj\n".encode() + body + b"\nendobj\n"
        xref = len(out); n = max(offsets) + 1
        out += f"xref\n0 {n}\n0000000000 65535 f \n".encode()
        for i in range(1, n): out += f"{offsets[i]:010d} 00000 n \n".encode()
        out += f"trailer\n<< /Size {n} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
        fp = os.path.join(d, name); open(fp, "wb").write(out); return fp
    pdf = mkpdf("a.pdf", ["score 80 changes gaps", "panel two"])
    assert assembled(pdf, 2, "score,changes,gaps") == []; ok += 1
    assert assembled(pdf, 3, "") != []; ok += 1
    assert assembled(pdf, 2, "score,missing") != []; ok += 1
    fake = os.path.join(d, "f.pdf"); open(fake, "w").write("not a pdf")
    assert assembled(fake, 1, "") != []; ok += 1
    _lk = mkpdf("lk.pdf", ["score: 66.0 raw: 66.0 label: held 79 cap 79 changes gaps", "panel two"])
    assert assembled(_lk, 2, "score,changes,gaps") == [] and any("maker score" in e for e in assembled(_lk, 2, "score,changes,gaps", True)); ok += 1  # ENGFIX2-1528 leak refused only with the flag
    _wh = mkpdf("wh.pdf", ["score: withheld changes: withheld gaps: withheld", "panel two"])
    assert assembled(_wh, 2, "score,changes,gaps", True) == []; ok += 1  # ENGFIX2-1528 withheld cover passes
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    assert apply_diff(pdf, sha, "i1") != []; ok += 1
    pdf2 = mkpdf("b.pdf", ["score 80 changes gaps", "panel two fixed"])
    assert apply_diff(pdf2, sha, "i1", pdf, "2") == []; ok += 1
    pdf3 = mkpdf("c.pdf", ["score 99 changes gaps", "panel two"])
    assert apply_diff(pdf3, sha, "i1", pdf, "2") != []; ok += 1
    assert any("before-file" in e for e in apply_diff(pdf2, "0" * 64, "i1", pdf2, "2")); ok += 1  # copy-of-after + fake sha
    assert any("64-hex" in e for e in apply_diff(pdf2, "deadbeef", "i1", pdf, "2")); ok += 1
    assert any("item" in e for e in apply_diff(pdf2, sha, "", pdf, "2")); ok += 1
    # picture-only change outside allowed_pages: same text, vector rect colour flips on page 3
    pic_b = mkpdf("picb.pdf", ["p1", "p2", ["p3", "!1 0 0 rg 100 100 200 200 re f"]])
    pic_a = mkpdf("pica.pdf", ["p1", "p2 fixed", ["p3", "!0 0 1 rg 100 100 200 200 re f"]])
    pic_ok = mkpdf("picok.pdf", ["p1", "p2 fixed", ["p3", "!1 0 0 rg 100 100 200 200 re f"]])
    psha = hashlib.sha256(open(pic_b, "rb").read()).hexdigest()
    assert any("render changed" in e for e in apply_diff(pic_a, psha, "i1", pic_b, "2")); ok += 1
    assert apply_diff(pic_ok, psha, "i1", pic_b, "2") == []; ok += 1
    sp = mkpdf("s.pdf", ["scene: s1", "scene: s2"])
    assert scene_lines(sp) == [] and scene_lines(sp, 2) == []; ok += 1
    assert any("no `scene:" in e for e in scene_lines(mkpdf("n.pdf", ["panel one", "panel two"]))); ok += 1
    assert any("duplicate" in e for e in scene_lines(mkpdf("dup.pdf", ["scene: s1", "scene: s1"]))); ok += 1
    assert any("expected 3" in e for e in scene_lines(sp, 3)); ok += 1
    seg2 = j("seg2.json", {"segments": [{"beats": ["B001"]}, {"beats": ["B002"]}]})
    seg3 = j("seg3.json", {"segments": [{}, {}, {}]})
    assert scene_lines(sp, expect_count_from=seg2) == []; ok += 1
    assert any("expected 3" in e for e in scene_lines(sp, expect_count_from=seg3)); ok += 1
    assert any("disagrees" in e for e in scene_lines(sp, 3, seg2)); ok += 1
    assert any("unreadable" in e for e in scene_lines(sp, expect_count_from=j("seg0.json", {"segments": []}))); ok += 1
    spsha = hashlib.sha256(open(sp, "rb").read()).hexdigest()
    def statusf(name, body):
        q = os.path.join(d, name); open(q, "w").write(body); return q
    assert scene_lines(sp, expect_count_from=seg2, status=statusf("st.md", f"unit: 7\nfinal_pdf_sha256: {spsha}\n")) == []; ok += 1
    assert any("!= status" in e for e in scene_lines(sp, status=statusf("st2.md", "final_pdf_sha256: " + "a" * 64 + "\n"))); ok += 1
    assert any("exactly one" in e for e in scene_lines(sp, status=statusf("st3.md", f"final_pdf_sha256: {spsha}\nfinal_pdf_sha256: {spsha}\n"))); ok += 1
    assert any("exactly one" in e for e in scene_lines(sp, status=statusf("st4.md", "unit: 7\n"))); ok += 1
    assert any("not a full sha256" in e for e in scene_lines(sp, status=statusf("st5.md", "final_pdf_sha256: deadbeef\n"))); ok += 1

    # Noema n-1808 / r4 plants: two scene lines on ONE page (every backend), Flate stream, id-set binding
    two = mkpdf("two.pdf", [["scene: S1", "scene: S2"]]); twoz = mkpdf("twoz.pdf", [["scene: S1", "scene: S2"]], flate=True)
    for be in ("raw", "pdftotext", ""):
        os.environ["PDF_CHECKS_BACKEND"] = be
        assert scene_lines(two, 2) == [], (be, scene_lines(two, 2)); ok += 1
    os.environ["PDF_CHECKS_BACKEND"] = "raw"
    assert scene_lines(twoz, 2) == []; ok += 1                       # compressed stream read, not skipped
    os.environ.pop("PDF_CHECKS_BACKEND", None)
    sids = j("sids.json", {"segments": [{"id": "S1", "beats": ["B001"]}, {"id": "S2", "beats": ["B002"]}]})
    assert scene_lines(two, expect_ids_from=sids) == []; ok += 1
    bp = mkpdf("bp.pdf", [["scene: banana", "scene: potato"]])
    assert any("!= segment scene ids" in e for e in scene_lines(bp, 2, expect_ids_from=sids)); ok += 1    # invented ids, right count
    assert any("!= segment scene ids" in e for e in scene_lines(mkpdf("rev.pdf", [["scene: S2", "scene: S1"]]), expect_ids_from=sids)); ok += 1  # order
    assert any("expected 2" in e for e in scene_lines(mkpdf("one.pdf", ["scene: S1"]), expect_ids_from=sids)); ok += 1
    assert any("disagrees" in e for e in scene_lines(two, 3, expect_ids_from=sids)); ok += 1
    assert any("no id" in e for e in scene_lines(two, expect_ids_from=j("noid.json", {"segments": [{"id": "S1"}, {"beats": ["B2"]}]}))); ok += 1
    assert any("duplicate segment" in e for e in scene_lines(two, expect_ids_from=j("dupid.json", {"segments": [{"id": "S1"}, {"id": "S1"}]}))); ok += 1
    assert scene_lines(mkpdf("sc.pdf", [["scene: sc-a", "scene: sc-b"]]), expect_ids_from=j("scid.json", {"segments": [{"id": "S1", "scene_id": "sc-a"}, {"id": "S2", "scene_id": "sc-b"}]})) == []; ok += 1
    # PDF-FINAL100 r8 plants: capitalised Scene lines, duplicate JSON keys,
    # bool/numeric segment ids stringified to match a scene line
    assert any("capitalised" in e for e in scene_lines(mkpdf("cap.pdf", [["scene: S1", "scene: S2", "Scene: banana"]]), expect_ids_from=sids)); ok += 1
    assert any("capitalised" in e for e in scene_lines(mkpdf("cap2.pdf", [["scene: S1", "scene: S2", "SCENE: potato"]]), expect_ids_from=sids)); ok += 1
    dupj = os.path.join(d, "dupkey.json"); open(dupj, "w").write('{"segments": [{"id": "banana", "id": "S1"}, {"id": "S2"}]}')
    assert any("duplicate JSON key" in e for e in scene_lines(two, expect_ids_from=dupj)); ok += 1
    assert any("not a non-empty string" in e for e in scene_lines(mkpdf("true.pdf", [["scene: True", "scene: S2"]]),
               expect_ids_from=j("boolid.json", {"segments": [{"id": True}, {"id": "S2"}]}))); ok += 1
    assert any("not a non-empty string" in e for e in scene_lines(mkpdf("num.pdf", [["scene: 1", "scene: S2"]]),
               expect_ids_from=j("numid.json", {"segments": [{"id": 1}, {"id": "S2"}]}))); ok += 1
    assert any("not a non-empty string" in e for e in scene_lines(two,
               expect_ids_from=j("emptyid.json", {"segments": [{"id": ""}, {"id": "S2"}]}))); ok += 1

    # UNIT-PDF r8 plants: decorated/list/negated scene lines, decorated
    # status sha, segments unit mismatch
    dec = mkpdf("dec.pdf", [["scene: S1", "scene: S2", "**scene:** banana",
                             "- scene: potato", "not scene: zebra"]])
    assert any("capitalised" in e for e in scene_lines(dec, expect_ids_from=sids)); ok += 1
    assert scene_lines(two, expect_ids_from=sids) == []; ok += 1
    twosha = hashlib.sha256(open(two, "rb").read()).hexdigest()
    assert any("decorated" in e for e in scene_lines(
        two, expect_ids_from=sids,
        status=statusf("stdec.md", f"unit: 7\nfinal_pdf_sha256: {twosha}\n"
                                   f"**final_pdf_sha256:** {'b' * 64}\n"))); ok += 1
    assert any("segments unit" in e for e in scene_lines(
        two, status=statusf("stu.md", f"unit: 7\nfinal_pdf_sha256: {twosha}\n"),
        expect_ids_from=j("segu8.json", {"unit": 8, "segments":
                                         [{"id": "S1"}, {"id": "S2"}]}))); ok += 1
    assert scene_lines(two, status=statusf(
        "stu7.md", f"unit: 7\nfinal_pdf_sha256: {twosha}\n"),
        expect_ids_from=j("segu7.json", {"unit": 7, "segments":
                                         [{"id": "S1"}, {"id": "S2"}]})) == []; ok += 1


    # PDF-FINAL100 r9 plants: wrapped/colon-less scene claims beside
    # the honest list refuse (bold/heading/table/checkbox/code/
    # italic/link/flow, scene=, Scene without colon)
    for i, form in enumerate(("**scene: banana**", "# scene: banana",
            "| scene: banana |", "| scene | banana |", "- [ ] scene: banana",
            "`scene: banana`", "*scene: banana*", "[scene: banana] x",
            "{scene: banana}", "scene=banana", "Scene banana")):
        assert scene_lines(mkpdf(f"wrap{i}.pdf",
            [["scene: S1", "scene: S2", form]]), expect_ids_from=sids) != [], form
        ok += 1
    assert scene_lines(two, expect_ids_from=sids) == []; ok += 1  # honest still passes

    # context + verbatim plants (r3 fake/uncited/CRLF/invented)
    g = os.path.join(d, "gitroot"); os.makedirs(g)
    run = lambda *a: subprocess.run(["git", "-C", g, *a], capture_output=True, text=True)
    run("init", "-q"); run("config", "user.email", "t@t"); run("config", "user.name", "t")
    open(os.path.join(g, "src.md"), "w").write("locked words here")
    run("add", "."); run("commit", "-qm", "x")
    gsha = run("rev-parse", "HEAD").stdout.strip()[:12]
    def pack(name, body, crlf=False):
        p = os.path.join(d, name)
        open(p, "wb").write(body.replace("\n", "\r\n" if crlf else "\n").encode()); return p
    good_pack = pack("pack.md", f"unit: unit-01\nsegment: seg-2\nsegment_index: 2\ncarry_in: unit-01/seg-1 state\n- claim one cite: src.md @{gsha}\n")
    assert context(good_pack, "unit-01", "seg-2", 2, "seg-1", g) == []; ok += 1
    assert context(pack("packc.md", f"unit: unit-01\nsegment: seg-1\nsegment_index: 1\ncarry_in: none\n- c cite: src.md @{gsha}\n", crlf=True), "unit-01", "seg-1", 1, None, g) == []; ok += 1
    assert any("does not resolve" in e for e in context(pack("fake.md", "unit: unit-01\nsegment: seg-2\nsegment_index: 2\ncarry_in: unit-01/seg-7 wrong\n- c cite: NOPE_2099.md @deadbeefcafe\n"), "unit-01", "seg-2", 2, "seg-1", g)); ok += 1
    assert any("uncited" in e for e in context(pack("unc.md", "unit: unit-01\nsegment: seg-1\nsegment_index: 1\ncarry_in: \n- invented claim\n- another\n"), "unit-01", "seg-1", 1, None, g)); ok += 1
    assert any("!= scope segment" in e for e in context(good_pack, "unit-01", "seg-9", 2, "seg-1", g)); ok += 1
    assert any("carry_in" in e for e in context(pack("ci.md", f"unit: unit-01\nsegment: seg-2\nsegment_index: 2\ncarry_in: none\n- c cite: src.md @{gsha}\n"), "unit-01", "seg-2", 2, "seg-1", g)); ok += 1
    assert any("prose" in e for e in context(pack("prose.md", f"unit: unit-01\nsegment: seg-2\nsegment_index: 2\ncarry_in: unit-01/seg-1 state\n- c cite: src.md @{gsha}\ninvented uncited paragraph\n"), "unit-01", "seg-2", 2, "seg-1", g)); ok += 1
    assert any("exact" in e for e in context(pack("sub.md", f"unit: unit-01\nsegment: seg-2\nsegment_index: 2\ncarry_in: unit-10/seg-10 state\n- c cite: src.md @{gsha}\n"), "unit-01", "seg-2", 2, "seg-1", g)); ok += 1
    assert any("standards" in e for e in context(pack("std.md", f"unit: unit-01\nsegment: seg-2\nsegment_index: 2\nstandards: X9 Z9\ncarry_in: unit-01/seg-1 state\n- c cite: src.md @{gsha}\n"), "unit-01", "seg-2", 2, "seg-1", g, "T1,T2,V5,V7")); ok += 1
    # queueR159: absent machine root falls back to SZ_GIT_ROOT; no repo anywhere refuses named
    os.environ["SZ_GIT_ROOT"] = g
    assert context(good_pack, "unit-01", "seg-2", 2, "seg-1", "/nonexistent/machine/repo") == []; ok += 1
    del os.environ["SZ_GIT_ROOT"]
    assert any("unprovisioned" in e for e in context(good_pack, "unit-01", "seg-2", 2, "seg-1", "/nonexistent/machine/repo")); ok += 1
    # TLDR-0522: sibling mirror of a pack ancestor resolves with no env
    sib = os.path.join(d, "sz", "polish", "plans", "job_instances", "X")
    os.makedirs(sib)
    run2 = lambda *a: subprocess.run(["git", "-C", os.path.join(d, "sz", "repo"), *a], check=True, capture_output=True)
    os.makedirs(os.path.join(d, "sz", "repo")); run2("init", "-q")
    open(os.path.join(d, "sz", "repo", "src.md"), "w").write("x\n")
    run2("add", "."); run2("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "x")
    sib_pack = os.path.join(sib, "pack.md")
    open(sib_pack, "w").write(f"unit: unit-01\nsegment: seg-1\nsegment_index: 1\ncarry_in: none\n- c cite: src.md @{subprocess.run(['git','-C',os.path.join(d,'sz','repo'),'rev-parse','HEAD'],capture_output=True,text=True).stdout.strip()}\n")
    assert context(sib_pack, "unit-01", "seg-1", 1, None, "/nonexistent/machine/repo") == []; ok += 1
    # r11-2: worktree root (.git is a file) resolves
    wt = os.path.join(d, "wt"); run("worktree", "add", "-q", wt)
    assert os.path.isfile(os.path.join(wt, ".git")) and _git_root(wt, good_pack) == wt; ok += 1
    _wgclaims = (f"- Every local space is an object with 13 arrows cite: src.md @{gsha}\n"
                 f"- Narration adds meaning; the picture carries motion; no repetition cite: src.md @{gsha}\n"
                 f"- Apply the transcript and visual standards groups whole, never cherry-picked single standards cite: src.md @{gsha}\n")
    assert context(pack("stdok.md", f"unit: unit-01\nsegment: seg-2\nsegment_index: 2\nstandards: T1 T2 V5 V7\ncarry_in: unit-01/seg-1 state\n- c cite: src.md @{gsha}\n" + _wgclaims), "unit-01", "seg-2", 2, "seg-1", g, "T1,T2,V5,V7") == []; ok += 1
    # n-3161 whole-group omission plant: standards-bound pack without the
    # three whole-group claims refuses, naming each missing claim
    _omit = context(pack("wgomit.md", f"unit: unit-01\nsegment: seg-2\nsegment_index: 2\nstandards: T1 T2 V5 V7\ncarry_in: unit-01/seg-1 state\n- c cite: src.md @{gsha}\n"), "unit-01", "seg-2", 2, "seg-1", g, "T1,T2,V5,V7")
    assert sum("whole-group" in e for e in _omit) == 3, _omit; ok += 1
    _part = context(pack("wgpart.md", f"unit: unit-01\nsegment: seg-2\nsegment_index: 2\nstandards: T1 T2 V5 V7\ncarry_in: unit-01/seg-1 state\n- Every local space is an object with 13 arrows cite: src.md @{gsha}\n"), "unit-01", "seg-2", 2, "seg-1", g, "T1,T2,V5,V7")
    assert sum("whole-group" in e for e in _part) == 2, _part; ok += 1  # partial omission still refuses
    for bad in ("U6", "unit-6", "unit-006"):
        assert any("canonical" in e for e in context(pack(f"bad{bad}.md", f"unit: {bad}\nsegment: seg-1\nsegment_index: 1\ncarry_in: none\n- c cite: src.md @{gsha}\n"), bad, "seg-1", 1, None, g)); ok += 1
    assert any("duplicate header" in e for e in context(pack("dup.md", f"unit: unit-01\nunit: unit-09\nsegment: seg-2\nsegment_index: 2\ncarry_in: unit-01/seg-1 state\n- c cite: src.md @{gsha}\n"), "unit-01", "seg-2", 2, "seg-1", g)); ok += 1
    tx2 = os.path.join(d, "tx2.md"); open(tx2, "w").write("The purple door opens slowly today.")
    assert verbatim(j("vd.json", {"panels": [{"balloons": ["purple door opens"]}]}), tx2) == []; ok += 1
    assert any("not verbatim" in e for e in verbatim(j("vi.json", {"panels": [{"balloons": ["purple elephant dances"]}]}), tx2)); ok += 1
    assert any("empty balloon" in e for e in verbatim(j("ve.json", {"panels": [{"balloons": [""]}]}), tx2)); ok += 1
    # panel-diff (UNIT-SYNC-PDF r6-2): good diff passes, every fake refuses
    ha, hb, hc = "a" * 64, "b" * 64, "c" * 64
    om = j("om.json", {"p1": ha, "p2": hb}); nm = j("nm.json", {"p1": ha, "p2": hc, "p3": hb})
    rec = lambda ch, mi, o="old1", n="new2": j("rec.json", {"old_sha": o, "new_sha": n, "changed_panels": ch, "minted": mi})
    good_mi = [{"panel_id": "p2", "instance_id": "SYNC-1", "type_id": "SCENE-CREATE"},
               {"panel_id": "p3", "instance_id": "SYNC-2", "type_id": "UNIT-FILL-PDF"}]
    assert panel_diff(rec(["p2", "p3"], good_mi), om, nm, "old1", "new2", "SCENE-CREATE,UNIT-FILL-PDF") == []; ok += 1
    assert panel_diff(rec([], []), om, nm, "old1", "new2") != []; ok += 1  # empty claim vs differing maps
    assert panel_diff(rec(["p2", "p3"], good_mi), j("em.json", {}), nm, "old1", "new2") != []; ok += 1  # empty old map
    assert panel_diff(rec(["p2", "p3"], good_mi), om, j("em2.json", {}), "old1", "new2") != []; ok += 1  # empty new map
    assert panel_diff(rec(["p2", "p3"], good_mi[:1]), om, nm, "old1", "new2") != []; ok += 1  # missing child
    dup_mi = [dict(good_mi[0]), dict(good_mi[1], instance_id="SYNC-1")]
    assert panel_diff(rec(["p2", "p3"], dup_mi), om, nm, "old1", "new2") != []; ok += 1  # duplicate instance
    assert panel_diff(rec(["p2", "p3"], good_mi), j("bm.json", {"p1": "banana", "p2": hb}), nm, "old1", "new2") != []; ok += 1
    assert panel_diff(rec(["p2", "p3"], good_mi, o="same", n="same"), om, nm, "same", "same") != []; ok += 1
    bad_mi = [dict(good_mi[0], type_id="BANANA"), good_mi[1]]
    assert panel_diff(rec(["p2", "p3"], bad_mi), om, nm, "old1", "new2", "SCENE-CREATE,UNIT-FILL-PDF") != []; ok += 1
    assert panel_diff(rec([], []), om, om, "old1", "new2") == []; ok += 1  # identical maps, empty diff seals

    # panel-map (PJ-PANELMAP-1): recomputed map passes, hand-written/stale refuse
    segf = j("segs.json", {"segments": [{"id": "S1", "panels": [{"id": "P1", "beats": ["B001"]}, {"id": "P2", "beats": ["B002"]}]}]})
    pgf = j("pages.json", {"segment": "S1", "panel_ids": ["P1", "P2"], "panel_count": 2,
        "panel_images": [{"panel_id": "P1", "image_sha": ha}, {"panel_id": "P2", "image_sha": hb}],
        "pages": [{"panel_ids": ["P1", "P2"], "balloons": [{"panel_id": "P1", "lettering": "**Hello** there"}]}]})
    pdff = os.path.join(d, "u.pdf"); open(pdff, "wb").write(b"%PDF-fake")
    mapf = os.path.join(d, "panel_map_" + hashlib.sha256(b"%PDF-fake").hexdigest() + ".json")
    assert panel_map(mapf, segf, pgf, pdff, emit=True) == []; ok += 1
    assert panel_map(mapf, segf, pgf, pdff) == []; ok += 1
    good_map = json.load(open(mapf))
    assert list(good_map) == ["P1", "P2"] and all(re.fullmatch(r"[0-9a-f]{64}", v) for v in good_map.values()); ok += 1
    hand = dict(good_map); hand["P1"] = hc
    j(os.path.basename(mapf), hand)
    assert any("hand-written" in e for e in panel_map(mapf, segf, pgf, pdff)); ok += 1
    j(os.path.basename(mapf), {"P2": good_map["P2"], "P1": good_map["P1"]})
    assert any("order" in e for e in panel_map(mapf, segf, pgf, pdff)); ok += 1
    j(os.path.basename(mapf), {})
    assert panel_map(mapf, segf, pgf, pdff) != []; ok += 1
    wrong_name = j("panel_map_deadbeef.json", good_map)
    assert any("not bound" in e for e in panel_map(wrong_name, segf, pgf, pdff)); ok += 1
    fixed = os.path.join(d, "panel_map.json"); j("panel_map.json", good_map)
    recf = os.path.join(d, "record.md"); open(recf, "w").write("pdf_sha: " + hashlib.sha256(b"%PDF-fake").hexdigest() + "\n")
    assert panel_map(fixed, segf, pgf, pdff, map_name="panel_map.json", record_path=recf) == []; ok += 1
    open(recf, "w").write("pdf_sha: " + "0"*64 + "\n")
    assert any("not bound" in e for e in panel_map(fixed, segf, pgf, pdff, map_name="panel_map.json", record_path=recf)); ok += 1
    assert panel_map(fixed, segf, pgf, pdff) != []; ok += 1  # fixed name without --map-name still refuses
    pg_bad = j("pages_bad.json", {"segment": "S1", "panel_ids": ["P1", "P2"],
        "panel_images": [{"panel_id": "P1", "image_sha": "banana"}, {"panel_id": "P2", "image_sha": hb}], "pages": []})
    assert panel_map(mapf, segf, pg_bad, pdff) != []; ok += 1
    # C464/A-1087 same-sha-refusal plants: claim bound to bytes IN GIT, not local files
    gr = os.path.join(d, "claimrepo"); os.makedirs(gr)
    grun = lambda *a: subprocess.run(["git", "-C", gr, *a], capture_output=True, text=True)
    grun("init", "-q"); grun("config", "user.email", "t@t"); grun("config", "user.name", "t")
    gpdf = mkpdf("unit-08-ravi-v6.pdf", ["panel one", "panel two"])
    gbytes = open(gpdf, "rb").read(); gsha = hashlib.sha256(gbytes).hexdigest()
    open(os.path.join(gr, "unit-08-ravi-v6.pdf"), "wb").write(gbytes)
    grun("add", "."); grun("commit", "-qm", "v6")
    def claimf(name, obj):
        q = os.path.join(d, name)
        open(q, "w").write(obj if isinstance(obj, str) else json.dumps(obj)); return q
    good_claim = {"version": 6, "score": 60, "pdf": "unit-08-ravi-v6.pdf",
                  "sha256": gsha, "pages": 2}
    assert version_claim(claimf("claim_good.json", good_claim), gr, "unit-08-ravi-v6.pdf") == []; ok += 1
    assert any("!=" in e for e in version_claim(
        claimf("claim_bad.json", dict(good_claim, sha256="a" * 64)), gr, "unit-08-ravi-v6.pdf")); ok += 1
    no_sha = {k: v for k, v in good_claim.items() if k != "sha256"}
    assert any("absent sha" in e for e in version_claim(
        claimf("claim_nosha.json", no_sha), gr, "unit-08-ravi-v6.pdf")); ok += 1
    assert any("short sha" in e for e in version_claim(
        claimf("claim_short.json", dict(good_claim, sha256=gsha[:8])), gr, "unit-08-ravi-v6.pdf")); ok += 1
    assert any("absent in git" in e for e in version_claim(
        claimf("claim_unlanded.json", dict(good_claim, pdf="unit-08-ravi-v7.pdf")),
        gr, "unit-08-ravi-v7.pdf")); ok += 1
    assert any("zero-change resend" in e for e in version_claim(
        claimf("claim_resend.json", dict(good_claim, version=7)), gr,
        "unit-08-ravi-v6.pdf", prev_sha=gsha)); ok += 1
    assert version_claim(claimf("claim_unchanged.json",
        dict(good_claim, version=7, unchanged=True)), gr,
        "unit-08-ravi-v6.pdf", prev_sha=gsha) == []; ok += 1
    assert any("page count" in e for e in version_claim(
        claimf("claim_pages.json", dict(good_claim, pages=3)), gr, "unit-08-ravi-v6.pdf")); ok += 1
    md_claim = claimf("claim.md", f"version: v6\nscore: 60\npdf: unit-08-ravi-v6.pdf\n"
                                  f"sha256: {gsha}\npages: 2\n")
    assert version_claim(md_claim, gr, "unit-08-ravi-v6.pdf") == []; ok += 1
    # D100 completion plants (TLDR-0637f): prev-claim derivation, version
    # bump, WIP labelling -- the parts of the D100 gate shape the first
    # landing left to caller memory.
    prevf = claimf("claim_prev.json", good_claim)
    assert any("zero-change resend" in e for e in version_claim(
        claimf("claim_resend2.json", dict(good_claim, version=7)), gr,
        "unit-08-ravi-v6.pdf", prev_claim=prevf)); ok += 1
    assert any("disagrees" in e for e in version_claim(
        claimf("claim_disagree.json", dict(good_claim, version=7)), gr,
        "unit-08-ravi-v6.pdf", prev_sha="b" * 64, prev_claim=prevf)); ok += 1
    v7pdf = mkpdf("unit-08-ravi-v7.pdf", ["panel one changed", "panel two"])
    v7bytes = open(v7pdf, "rb").read(); v7sha = hashlib.sha256(v7bytes).hexdigest()
    wippdf = mkpdf("unit-08-ravi-v8-WIP.pdf", ["panel wip", "panel two"])
    wipbytes = open(wippdf, "rb").read(); wipsha = hashlib.sha256(wipbytes).hexdigest()
    open(os.path.join(gr, "unit-08-ravi-v7.pdf"), "wb").write(v7bytes)
    open(os.path.join(gr, "unit-08-ravi-v8-WIP.pdf"), "wb").write(wipbytes)
    grun("add", "."); grun("commit", "-qm", "v7+wip")
    assert any("does not bump" in e for e in version_claim(
        claimf("claim_nobump.json", dict(good_claim, pdf="unit-08-ravi-v7.pdf",
               sha256=v7sha)), gr, "unit-08-ravi-v7.pdf", prev_claim=prevf)); ok += 1
    assert version_claim(
        claimf("claim_v7.json", dict(good_claim, version=7, pdf="unit-08-ravi-v7.pdf",
               sha256=v7sha)), gr, "unit-08-ravi-v7.pdf", prev_claim=prevf) == []; ok += 1
    unscored = {k: v for k, v in good_claim.items() if k != "score"}
    assert any("wip: true" in e for e in version_claim(
        claimf("claim_unscored.json", dict(unscored, version=7,
               pdf="unit-08-ravi-v7.pdf", sha256=v7sha)), gr,
        "unit-08-ravi-v7.pdf", prev_claim=prevf)); ok += 1
    assert any("no WIP label" in e for e in version_claim(
        claimf("claim_wipnolabel.json", dict(unscored, version=7, wip=True,
               pdf="unit-08-ravi-v7.pdf", sha256=v7sha)), gr,
        "unit-08-ravi-v7.pdf", prev_claim=prevf)); ok += 1
    assert version_claim(
        claimf("claim_wip.json", dict(unscored, version=8, wip=True,
               pdf="unit-08-ravi-v8-WIP.pdf", sha256=wipsha)), gr,
        "unit-08-ravi-v8-WIP.pdf", prev_claim=prevf) == []; ok += 1
    print(f"pdf_checks selftest PASS {ok}/{ok}")

if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest(); sys.exit(0)
    ap = argparse.ArgumentParser(); s = ap.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("segments"); x.add_argument("file"); x.add_argument("--transcript", required=True); x.add_argument("--standards", required=True)
    x = s.add_parser("changes"); x.add_argument("file"); x.add_argument("--each-cited", action="store_true")
    x = s.add_parser("assembled"); x.add_argument("file"); x.add_argument("--pages", type=int, required=True); x.add_argument("--require-page1", default=""); x.add_argument("--refuse-maker-score", action="store_true")
    x = s.add_parser("scene-lines"); x.add_argument("file"); x.add_argument("--expect-count", type=int, default=None)
    x.add_argument("--expect-count-from", default=None); x.add_argument("--status", default=None)
    x.add_argument("--expect-ids-from", default=None)
    x = s.add_parser("apply-diff"); x.add_argument("file"); x.add_argument("--before-sha", required=True); x.add_argument("--item", required=True)
    x.add_argument("--before-file", default=None); x.add_argument("--allowed-pages", default="")
    x = s.add_parser("context"); x.add_argument("file"); x.add_argument("--unit", required=True)
    x.add_argument("--segment", required=True); x.add_argument("--segment-index", type=int, required=True)
    x.add_argument("--prev-segment", default=None); x.add_argument("--root", default="."); x.add_argument("--standards-ids", default=None)
    x = s.add_parser("panel-map"); x.add_argument("file")
    x.add_argument("--segments", required=True); x.add_argument("--pages", required=True)
    x.add_argument("--pdf", required=True); x.add_argument("--emit", action="store_true"); x.add_argument("--map-name", default=""); x.add_argument("--record", default="")
    x = s.add_parser("verbatim"); x.add_argument("file"); x.add_argument("--transcript", required=True)
    x = s.add_parser("version-claim"); x.add_argument("file")
    x.add_argument("--git-repo", required=True); x.add_argument("--git-path", required=True)
    x.add_argument("--ref", default="HEAD"); x.add_argument("--prev-sha", default="")
    x.add_argument("--prev-claim", default="")
    x = s.add_parser("panel-diff"); x.add_argument("file")
    x.add_argument("--old-map", required=True); x.add_argument("--new-map", required=True)
    x.add_argument("--old-sha", required=True); x.add_argument("--new-sha", required=True)
    x.add_argument("--child-types", default="")
    a = ap.parse_args()
    e = (segments(a.file, a.transcript, a.standards) if a.cmd == "segments" else
         changes(a.file) if a.cmd == "changes" else
         assembled(a.file, a.pages, a.require_page1, a.refuse_maker_score) if a.cmd == "assembled" else
         scene_lines(a.file, a.expect_count, a.expect_count_from, a.status, a.expect_ids_from) if a.cmd == "scene-lines" else
         apply_diff(a.file, a.before_sha, a.item, a.before_file, a.allowed_pages) if a.cmd == "apply-diff" else
         context(a.file, a.unit, a.segment, a.segment_index, a.prev_segment, a.root, a.standards_ids) if a.cmd == "context" else
         panel_diff(a.file, a.old_map, a.new_map, a.old_sha, a.new_sha, a.child_types) if a.cmd == "panel-diff" else
         panel_map(a.file, a.segments, a.pages, a.pdf, a.emit, a.map_name, a.record) if a.cmd == "panel-map" else
         version_claim(a.file, a.git_repo, a.git_path, a.ref, a.prev_sha, a.prev_claim) if a.cmd == "version-claim" else
         verbatim(a.file, a.transcript))
    print("\n".join(e) or "PASS"); sys.exit(1 if e else 0)
