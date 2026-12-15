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
                          [--status UNIT_PDF_STATUS.md]
      text layer carries the scene list UNIT-JSON recomputes from: one whole line
      `scene: <scene_id>` per scene, at least one, no duplicate ids (same line rule as
      instance_checks.pdf_scene_ids); --expect-count pins the exact scene count,
      --expect-count-from derives it from segments.json (one scene per segment),
      --status binds the bytes: sha256(file) must equal the status file's single
      final_pdf_sha256 line.
  apply-diff <file.pdf> --before-sha SHA --item ID [--before-file old.pdf --allowed-pages 2,3]
      file is a real PDF whose sha256 differs from --before-sha (the apply changed
      something); with --before-file, every page outside --allowed-pages must be
      byte-identical in extracted text to the before PDF (only allowed panels moved).
Exit 0 = pass, 1 = findings (printed). --selftest plants failures."""
import sys, re, json, argparse, os, tempfile, hashlib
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
        if cap and len(s.get("panels", [])) > cap: errs.append(f"segment {i}: {len(s['panels'])} panels > {cap}")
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

def pdf_pages(path):
    """(page_texts, errors). Uses pypdf/PyPDF2 when present, else raw stream scan."""
    data = open(path, "rb").read()
    if not data.startswith(b"%PDF-"): return [], ["not a PDF (no %PDF header)"]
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
    n = len(re.findall(rb"/Type\s*/Page[^s]", data))
    if n == 0: return [], ["PDF has no pages"]
    streams = re.findall(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S)
    pages = []
    for st in streams:
        tj = [t.decode("latin-1", "ignore") for t in re.findall(rb"\(([^)]*)\)\s*Tj", st)]
        # n-1808: joining Tj strings with spaces merged two scene lines on one
        # page into one non-whole line (fallback false-fail, selftest masked
        # it one-per-page). Each Tj string is its own text line.
        if tj: pages.append("\n".join(tj))
    if len(pages) != n:
        pages = (pages + [""] * n)[:n]
    return pages, []

def assembled(path, pages, require_page1):
    texts, errs = pdf_pages(path)
    if errs: return errs
    if len(texts) != pages: errs.append(f"page count {len(texts)} != expected {pages}")
    for w in [x for x in (require_page1 or "").split(",") if x]:
        if w.lower() not in texts[0].lower(): errs.append(f"page 1 missing marker: {w}")
    return errs

SCENE_LINE = re.compile(r"^\s*scene:\s*(\S+)\s*$", re.M)
def scene_lines(path, expect_count=None, expect_count_from=None, status=None):
    errs = []
    if status:
        stxt = open(status).read()
        hits = re.findall(r"^final_pdf_sha256:.*$", stxt, re.M)
        m = re.search(r"^final_pdf_sha256:\s*([0-9a-f]{64})\s*$", stxt, re.M)
        if len(hits) != 1 or not m:
            errs.append(f"status {status}: want exactly one final_pdf_sha256 line, found {len(hits)}")
        elif hashlib.sha256(open(path, "rb").read()).hexdigest() != m.group(1):
            errs.append("scene-lines PDF bytes do not hash to status final_pdf_sha256 (proof not bound to approved bytes)")
    if expect_count_from:
        seg = json.load(open(expect_count_from))
        rows = seg.get("segments", seg) if isinstance(seg, dict) else seg
        derived = len(rows)
        if expect_count is not None and expect_count != derived:
            errs.append(f"--expect-count {expect_count} != segments.json count {derived}")
        expect_count = derived
    texts, perrs = pdf_pages(path)
    if perrs: return errs + perrs
    ids = SCENE_LINE.findall("\n".join(texts))
    if not ids: errs.append("text layer has no `scene: <scene_id>` scene-list lines (one whole line per scene required)")
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup: errs.append(f"duplicate scene ids in scene list: {dup}")
    if expect_count is not None and len(ids) != expect_count:
        errs.append(f"scene list has {len(ids)} scene lines, expected {expect_count}")
    return errs

def apply_diff(path, before_sha, item, before_file=None, allowed_pages=""):
    texts, errs = pdf_pages(path)
    if errs: return errs
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if sha == before_sha: errs.append("sha256 unchanged from before-sha: apply changed nothing")
    if before_file:
        old, oerrs = pdf_pages(before_file)
        if oerrs: return errs + [f"before-file: {e}" for e in oerrs]
        if len(old) != len(texts): errs.append(f"page count changed {len(old)} -> {len(texts)}")
        allowed = {int(x) for x in allowed_pages.split(",") if x.strip()}
        for i, (a, b) in enumerate(zip(old, texts), 1):
            if i not in allowed and a != b:
                errs.append(f"page {i} changed but is not in allowed-pages {sorted(allowed)}")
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
    assert any("> 4" in e for e in segments(j("p.json", {"segments": [{"beats": ["B001", "B002", "B003"], "panels": [1, 2, 3, 4, 5]}]}), tx, st)); ok += 1
    assert any("order" in e for e in segments(j("o.json", {"segments": [{"beats": ["B002", "B001", "B003"], "panels": [1]}]}), tx, st)); ok += 1
    assert any("standard_missing" in e for e in segments(good, tx, j("e.json", {"standards": {}}))); ok += 1
    c = os.path.join(d, "c.md"); open(c, "w").write("- tighten balloon p3 [S:visual.balloons]\n- new sky\n")
    assert len(changes(c)) == 1; ok += 1
    def mkpdf(name, page_texts):
        objs = []; pages_kids = []
        content_ids = []
        for i, t in enumerate(page_texts):
            stream = f"BT /F1 12 Tf 72 720 Td ({t}) Tj ET".encode()
            content_ids.append(4 + 2 * i)
            objs.append((4 + 2 * i, b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream"))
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
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    assert apply_diff(pdf, sha, "i1") != []; ok += 1
    pdf2 = mkpdf("b.pdf", ["score 80 changes gaps", "panel two fixed"])
    assert apply_diff(pdf2, sha, "i1", pdf, "2") == []; ok += 1
    pdf3 = mkpdf("c.pdf", ["score 99 changes gaps", "panel two"])
    assert apply_diff(pdf3, sha, "i1", pdf, "2") != []; ok += 1
    sp = mkpdf("s.pdf", ["scene: s1", "scene: s2"])
    assert scene_lines(sp) == [] and scene_lines(sp, 2) == []; ok += 1
    assert any("no `scene:" in e for e in scene_lines(mkpdf("n.pdf", ["panel one", "panel two"]))); ok += 1
    assert any("duplicate" in e for e in scene_lines(mkpdf("dup.pdf", ["scene: s1", "scene: s1"]))); ok += 1
    assert any("expected 3" in e for e in scene_lines(sp, 3)); ok += 1
    # n-1808: two scene lines on ONE page (two Tj strings, one stream)
    def mkpdf_tj(name, tj_texts):
        stream = ("BT /F1 12 Tf 72 720 Td " + " ".join(f"({t}) Tj" for t in tj_texts) + " ET").encode()
        objs = [(1, b"<< /Type /Catalog /Pages 2 0 R >>"),
                (2, b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>"),
                (3, b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >> >>"),
                (4, b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream")]
        out = b"%PDF-1.4\n"; offsets = {}
        for num, body in sorted(objs):
            offsets[num] = len(out); out += f"{num} 0 obj\n".encode() + body + b"\nendobj\n"
        xref = len(out); n = max(offsets) + 1
        out += f"xref\n0 {n}\n0000000000 65535 f \n".encode()
        for i in range(1, n): out += f"{offsets[i]:010d} 00000 n \n".encode()
        out += f"trailer\n<< /Size {n} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
        fp = os.path.join(d, name); open(fp, "wb").write(out); return fp
    two = mkpdf_tj("two.pdf", ["scene: s1", "scene: s2"])
    assert scene_lines(two, 2) == []; ok += 1
    segf = j("seg.json", {"segments": [{"beats": ["B001"]}, {"beats": ["B002"]}]})
    assert scene_lines(two, expect_count_from=segf) == []; ok += 1
    seg3 = j("seg3.json", {"segments": [{}, {}, {}]})
    assert any("expected 3" in e for e in scene_lines(two, expect_count_from=seg3)); ok += 1
    stf = os.path.join(d, "STATUS.md")
    real = hashlib.sha256(open(two, "rb").read()).hexdigest()
    open(stf, "w").write(f"unit: 7\nfinal_pdf_sha256: {real}\n")
    assert scene_lines(two, 2, status=stf) == []; ok += 1
    open(stf, "w").write(f"unit: 7\nfinal_pdf_sha256: {'a' * 64}\n")
    assert any("do not hash" in e for e in scene_lines(two, 2, status=stf)); ok += 1
    open(stf, "w").write(f"final_pdf_sha256: {real}\nfinal_pdf_sha256: {'b' * 64}\n")
    assert any("exactly one" in e for e in scene_lines(two, 2, status=stf)); ok += 1
    print(f"pdf_checks selftest PASS {ok}/25")

if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest(); sys.exit(0)
    ap = argparse.ArgumentParser(); s = ap.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("segments"); x.add_argument("file"); x.add_argument("--transcript", required=True); x.add_argument("--standards", required=True)
    x = s.add_parser("changes"); x.add_argument("file"); x.add_argument("--each-cited", action="store_true")
    x = s.add_parser("assembled"); x.add_argument("file"); x.add_argument("--pages", type=int, required=True); x.add_argument("--require-page1", default="")
    x = s.add_parser("scene-lines"); x.add_argument("file"); x.add_argument("--expect-count", type=int, default=None)
    x.add_argument("--expect-count-from", default=None); x.add_argument("--status", default=None)
    x = s.add_parser("apply-diff"); x.add_argument("file"); x.add_argument("--before-sha", required=True); x.add_argument("--item", required=True)
    x.add_argument("--before-file", default=None); x.add_argument("--allowed-pages", default="")
    a = ap.parse_args()
    e = (segments(a.file, a.transcript, a.standards) if a.cmd == "segments" else
         changes(a.file) if a.cmd == "changes" else
         assembled(a.file, a.pages, a.require_page1) if a.cmd == "assembled" else
         scene_lines(a.file, a.expect_count, a.expect_count_from, a.status) if a.cmd == "scene-lines" else
         apply_diff(a.file, a.before_sha, a.item, a.before_file, a.allowed_pages))
    print("\n".join(e) or "PASS"); sys.exit(1 if e else 0)
