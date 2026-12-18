#!/usr/bin/env python3
"""Unit-PDF build entry (standard S9 pdf_build_entries).

Video-agnostic: every value comes from the PDF-ASSEMBLE instance fills and the
standards file, never from this script. It is the committed form of what
PDF-ASSEMBLE workers did by hand (first: ~/workspace/scratch/assemble_u6_reg3.py,
TestB-0104, PDF-ASSEMBLE-U6-ravi-REG3), so RAISE10 can rebuild the exact PDF
Hadi stamps after editing its caption text.

Inputs (all from the instance front matter unless overridden):
  pages_files        PDF-SEG-IMAGE pages.json per segment, story order
  segments_file      PDF-SEGMENT segments.json (scene id per segment)
  score_source_json  page-1 score pin (sha256 must equal score_source_sha256)
  caption_font       must equal standards key caption_font (V44); the font
                     file is the standard's `file`, sha256-checked against its
                     `file_sha256` (refuses on mismatch)
  panels_per_page    standards key panels_per_page (V7); STOP if missing
  --captions JSON    optional {panel_id: caption} override (RAISE10 edits
                     captions, then rebuilds through this entry)

Outputs: <out-dir>/<basename of pdf_file>, <out-dir>/record.txt (pdf_sha,
segment_ids, panel_count, expected_pages, score_source lines) and a build log
in the exact PDF-RAISE10 shape: one `command:` line whose first word is this
entry, one `new_pdf_sha:` line. Metadata dates are fixed, so the same inputs
give the same bytes.

Usage (cwd = repo root that contains plans/):
  plans/core/pdf/build_unit_pdf.py --instance <instance_id> [--out-dir D]
      [--captions F.json] [--standards plans/context/STANDARDS.draft.json]
      [--log D/build.log]
  build_unit_pdf.py --selftest
"""
import argparse, hashlib, json, math, os, shlex, sys, textwrap

ENTRY = "plans/core/pdf/build_unit_pdf.py"
A4 = (8.27, 11.69)


def sha256_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def front_matter(path):
    import yaml
    t = open(path).read()
    if not t.startswith("---"):
        raise SystemExit(f"STOP: {path} has no front matter")
    return yaml.safe_load(t.split("\n---", 2)[0].lstrip("-\n")) or {}


def std_entries(stdp):
    d = json.load(open(stdp))
    out = {}
    for g, rows in d.items():
        if isinstance(rows, list):
            for e in rows:
                if isinstance(e, dict) and e.get("key"):
                    out[e["key"]] = e
    return out


def resolve_inputs(fills, stds, captions_override=None):
    """Validate and gather everything the build needs. Raises SystemExit('STOP: ...')."""
    errs = []
    for k in ("pages_files", "segments_file", "score_source_json", "score_source_sha256",
              "caption_font", "unit_num", "pdf_file"):
        if fills.get(k) in (None, "", []):
            errs.append(f"fill {k} missing")
    if errs:
        raise SystemExit("STOP: " + "; ".join(errs))
    sj = fills["score_source_json"]
    if hashlib.sha256(sj.encode()).hexdigest() != fills["score_source_sha256"]:
        raise SystemExit("STOP: score_source_json sha256 != score_source_sha256 (pin altered)")
    fe = stds.get("caption_font")
    if not fe:
        raise SystemExit("STOP: standard caption_font (V44) missing")
    if fe.get("value") != fills["caption_font"]:
        raise SystemExit(f"STOP: caption_font fill {fills['caption_font']!r} != standard {fe.get('value')!r}")
    ff = fe.get("file")
    if not ff or not os.path.isfile(ff):
        raise SystemExit(f"STOP: caption_font file {ff!r} missing")
    if sha256_file(ff) != fe.get("file_sha256"):
        raise SystemExit("STOP: caption_font file sha256 != standard file_sha256")
    ppp = (stds.get("panels_per_page") or {}).get("value")
    if not isinstance(ppp, int) or ppp < 1:
        raise SystemExit("STOP: standard panels_per_page missing")
    segs = json.load(open(fills["segments_file"]))
    segs = segs.get("segments", segs) if isinstance(segs, dict) else segs
    scene_ids = [s.get("scene_id") or s["id"] for s in segs]
    panels = []
    for pf in fills["pages_files"]:
        d = json.load(open(pf))
        caps = {}
        for pg in d.get("pages", []):
            for b in pg.get("balloons", []):
                caps.setdefault(b["panel_id"], []).append(b["lettering"].replace("**", ""))
        for pi in d["panel_images"]:
            img = pi["image_file"]
            if not os.path.isfile(img):
                raise SystemExit(f"STOP: panel image {img} missing")
            if pi.get("image_sha") and sha256_file(img) != pi["image_sha"]:
                raise SystemExit(f"STOP: panel image {img} sha != pages.json image_sha")
            panels.append([pi["panel_id"], img, " ".join(caps.get(pi["panel_id"], []))])
    seg_panels = [p["id"] for s in segs for p in s.get("panels", [])]
    if seg_panels and [p[0] for p in panels] != seg_panels:
        raise SystemExit(f"STOP: panel order {[p[0] for p in panels]} != segments_file {seg_panels}")
    if captions_override:
        unknown = set(captions_override) - {p[0] for p in panels}
        if unknown:
            raise SystemExit(f"STOP: --captions names unknown panels {sorted(unknown)}")
        for p in panels:
            if p[0] in captions_override:
                p[2] = captions_override[p[0]]
    return dict(score=json.loads(sj), score_json=sj, font_file=ff, font_name=fe["value"],
                ppp=ppp, scene_ids=scene_ids, segment_ids=[s["id"] for s in segs],
                panels=panels, unit_num=fills["unit_num"])


COVER_LINES = ("score: withheld from the PDF (blind input; pinned value in record_file score_source)",
               "changes: withheld (record_file score_source why[])",
               "gaps: withheld (record_file score_source why[], fresh, stamped)")


def cover_lines(sc):
    """Page-1 marker lines (ENGFIX2-1528). `sc` (the pinned score JSON) is deliberately not
    rendered; the self-check STOPs if any cover line would carry a maker score."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jobs"))
    from pdf_fresh_check import maker_score_hits
    hits = [h for line in COVER_LINES for h in maker_score_hits(line)]
    if hits: raise SystemExit(f"STOP: cover would render a maker score {hits} (blind FRESH input)")
    return list(COVER_LINES)


def build(inp, pdf_path):
    import matplotlib
    matplotlib.use("Agg")
    matplotlib.rcParams["pdf.fonttype"] = 42
    from matplotlib import font_manager as fm
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    import matplotlib.pyplot as plt
    import matplotlib.image as mpimg

    fm.fontManager.addfont(inp["font_file"])
    fam = FontProperties(fname=inp["font_file"]).get_name()
    W, H = A4

    def text_w_in(s, size):
        return TextPath((0, 0), s, size=size, prop=FontProperties(family=fam)).get_extents().width / 72.0

    def draw_line(fig, x, y, s, size):
        # Hand-lettering fonts can lack U+2192: keep the glyph in the text layer
        # (verbatim extraction) and overlay a vector arrow where it would sit.
        fig.text(x / W, y / H, s, family=fam, fontsize=size, va="baseline")
        if "\u2192" in s:
            pre = s.split("\u2192", 1)[0]
            w_pre = text_w_in(pre, size)
            w_arrow = text_w_in("\u2192", size) or size / 72.0
            ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
            x0 = x + w_pre + 0.01; x1 = x + w_pre + max(w_arrow, 0.16) - 0.01
            ym = y + size * 0.32 / 72.0
            ax.annotate("", xy=(x1, ym), xytext=(x0, ym),
                        arrowprops=dict(arrowstyle="->", lw=1.1, color="black"))

    sc = inp["score"]
    ppp = inp["ppp"]
    cols = max(1, math.ceil(math.sqrt(ppp)))
    rows = max(1, math.ceil(ppp / cols))
    col_pitch, row_pitch = 7.7 / cols, 11.1 / rows
    img_w = col_pitch - 0.3
    img_h = min(round(img_w * 9 / 16, 2), row_pitch - 1.2)  # 16:9 panels, 0.01 in grid
    wrap = max(12, round(38 * 2 / cols))
    meta = {"Creator": ENTRY, "Producer": "matplotlib pdf backend", "CreationDate": None}
    with PdfPages(pdf_path, metadata=meta) as pdf:
        fig = plt.figure(figsize=A4)
        draw_line(fig, 0.7, 10.9, f"Unit {inp['unit_num']}", 22)
        # ENGFIX2-1528 (PDF-ASSEMBLE v15): the cover never renders the score pin. v<=14 drew
        # "score: 66.0 raw: 66.0 label: held<=79" and why[] lines ("cap 79") here, so the blind
        # PDF-FRESH-CHECK read the maker-side score on page 1. The pinned JSON (score, raw,
        # label, why, fresh, stamped) stays whole in record_file `score_source:`; page 1 keeps
        # only the markers. cover_lines() refuses any line matching MAKER_SCORE_RX.
        y = 10.35
        for line in cover_lines(sc):
            draw_line(fig, 0.7, y, line, 13); y -= 0.32
        y -= 0.18
        y -= 0.3
        for sid in inp["scene_ids"]:
            draw_line(fig, 0.7, y, f"scene: {sid}", 13); y -= 0.32
        pdf.savefig(fig); plt.close(fig)
        panels = inp["panels"]
        for start in range(0, len(panels), ppp):
            fig = plt.figure(figsize=A4)
            for i, (pid, img, cap) in enumerate(panels[start:start + ppp]):
                col, row = i % cols, i // cols
                x = 0.45 + col * col_pitch
                top = 11.25 - row * row_pitch
                draw_line(fig, x, top - 0.28, pid, 13)
                ax = fig.add_axes([x / W, (top - 0.45 - img_h) / H, img_w / W, img_h / H])
                ax.imshow(mpimg.imread(img)); ax.axis("off")
                yy = top - 0.75 - img_h
                for line in textwrap.wrap(cap, wrap):
                    draw_line(fig, x, yy, line, 12); yy -= 0.27
            pdf.savefig(fig); plt.close(fig)
    return sha256_file(pdf_path)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance")
    ap.add_argument("--out-dir")
    ap.add_argument("--captions")
    ap.add_argument("--standards", default="plans/context/STANDARDS.draft.json")
    ap.add_argument("--log")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.instance:
        ap.error("--instance required")
    fills = front_matter(f"plans/job_instances/{a.instance}.md")
    # A-747: builder rerun overwrote reviewed DONE output (8a423921 -> 5322e136)
    if str(fills.get("lifecycle") or "").upper() in ("DONE", "LANDED") and not a.out_dir:
        raise SystemExit(f"build refused: {a.instance} lifecycle {fills.get('lifecycle')} - DONE output dir is sealed; "
                         f"mint a new instance or pass --out-dir for a scratch rebuild (A-747)")
    caps = json.load(open(a.captions)) if a.captions else None
    inp = resolve_inputs(fills, std_entries(a.standards), caps)
    out_dir = a.out_dir or os.path.dirname(fills["pdf_file"])
    os.makedirs(out_dir, exist_ok=True)
    pdf_path = os.path.join(out_dir, os.path.basename(fills["pdf_file"]))
    sha = build(inp, pdf_path)
    n = len(inp["panels"])
    with open(os.path.join(out_dir, "record.txt"), "w") as f:
        f.write(f"instance: {a.instance}\n")
        f.write(f"pdf_sha: {sha}\n")
        f.write("segment_ids: " + json.dumps(inp["segment_ids"], separators=(",", ":")) + "\n")
        f.write(f"panel_count: {n}\n")
        f.write(f"expected_pages: {1 + math.ceil(n / inp['ppp'])}\n")
        f.write(f"score_source: {inp['score_json']}\n")
    cmd = [ENTRY, "--instance", a.instance]
    if a.out_dir: cmd += ["--out-dir", a.out_dir]
    if a.captions: cmd += ["--captions", a.captions]
    if a.standards != "plans/context/STANDARDS.draft.json": cmd += ["--standards", a.standards]
    log = a.log or os.path.join(out_dir, "build.log")
    with open(log, "w") as f:
        f.write("command: " + " ".join(shlex.quote(c) for c in cmd) + "\n")
        f.write(f"new_pdf_sha: {sha}\n")
    print(f"pdf {pdf_path} sha {sha} log {log}")
    return 0


def selftest():
    import tempfile
    ok = fail = 0
    def check(name, cond):
        nonlocal ok, fail
        if cond: ok += 1
        else: fail += 1; print("FAIL", name)
    def stops(fn):
        try: fn(); return None
        except SystemExit as e: return str(e)
    tmp = tempfile.mkdtemp()
    cwd = os.getcwd(); os.chdir(tmp)
    try:
        os.makedirs("f"); open("f/font.ttf", "wb").write(b"fontbytes")
        fsha = sha256_file("f/font.ttf")
        import struct, zlib
        def png(path):
            raw = b"\x00\xff\x00\x00"
            def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
            open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
        png("p1.png"); png("p2.png")
        json.dump({"segments": [{"id": "S1", "panels": [{"id": "P1"}, {"id": "P2"}]}]}, open("seg.json", "w"))
        json.dump({"panel_images": [{"panel_id": "P1", "image_file": "p1.png", "image_sha": sha256_file("p1.png")},
                                    {"panel_id": "P2", "image_file": "p2.png", "image_sha": sha256_file("p2.png")}],
                   "pages": [{"balloons": [{"panel_id": "P1", "lettering": "hello **x**"}]}]}, open("pages.json", "w"))
        sj = '{"score":null,"why":[]}'
        fills = dict(pages_files=["pages.json"], segments_file="seg.json", score_source_json=sj,
                     score_source_sha256=hashlib.sha256(sj.encode()).hexdigest(), caption_font="Hand",
                     unit_num=9, pdf_file="out/u.pdf")
        stds = {"caption_font": {"key": "caption_font", "value": "Hand", "file": "f/font.ttf", "file_sha256": fsha},
                "panels_per_page": {"key": "panels_per_page", "value": 4}}
        inp = resolve_inputs(fills, stds)
        check("good resolves", inp["panels"][0][2] == "hello x" and inp["scene_ids"] == ["S1"])
        check("caption override", resolve_inputs(fills, stds, {"P2": "new"})["panels"][1][2] == "new")
        check("unknown override panel", "unknown panels" in (stops(lambda: resolve_inputs(fills, stds, {"P9": "x"})) or ""))
        bad = dict(fills, caption_font="DejaVuSans")
        check("font pin != standard", "!= standard" in (stops(lambda: resolve_inputs(bad, stds)) or ""))
        s2 = json.loads(json.dumps(stds)); s2["caption_font"]["file_sha256"] = "0" * 64
        check("font file sha mismatch", "file sha256" in (stops(lambda: resolve_inputs(fills, s2)) or ""))
        s3 = {"caption_font": stds["caption_font"]}
        check("panels_per_page missing", "panels_per_page" in (stops(lambda: resolve_inputs(fills, s3)) or ""))
        b2 = dict(fills, score_source_json=sj.replace("null", "80"))
        check("score pin altered", "pin altered" in (stops(lambda: resolve_inputs(b2, stds)) or ""))
        png("p2.png"); open("p2.png", "ab").write(b"x")
        check("image sha drift", "image_sha" in (stops(lambda: resolve_inputs(fills, stds)) or ""))
        png("p2.png")
        json.dump({"segments": [{"id": "S1", "panels": [{"id": "P2"}, {"id": "P1"}]}]}, open("seg.json", "w"))
        check("panel order mismatch", "panel order" in (stops(lambda: resolve_inputs(fills, stds)) or ""))
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jobs"))
        from pdf_fresh_check import maker_score_hits as _msh
        _cov = cover_lines({"score": 66.0, "raw": 66.0, "label": "held\u226479", "why": ["visuals not stamped \u2192 cap 79"]})
        check("cover renders no maker score (ENGFIX2-1528)", not any(_msh(x) for x in _cov) and _cov[0].startswith("score:"))
        check("leak regex catches the v14 cover line", bool(_msh("score: 66.0 raw: 66.0 label: held\u226479 ver: v9")))
        b3 = dict(fills); b3.pop("caption_font")
        check("missing fill", "caption_font missing" in (stops(lambda: resolve_inputs(b3, stds)) or ""))
        os.makedirs("plans/job_instances", exist_ok=True)
        open("plans/job_instances/DONE1.md", "w").write("---\nlifecycle: DONE\npdf_file: out/u.pdf\n---\n")
        check("builder refuses DONE dir (A-747)", "DONE output dir is sealed" in (stops(lambda: main(["--instance", "DONE1"])) or ""))
    finally:
        os.chdir(cwd)
    print(f"selftest {'PASS' if not fail else 'FAIL'} {ok}/{ok + fail}")
    return 0 if not fail else 1


if __name__ == "__main__":
    sys.exit(main())
