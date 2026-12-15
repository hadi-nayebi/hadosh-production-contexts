#!/usr/bin/env python3
"""pdf_checks.py — deterministic proof commands for PDF job types (video-agnostic).
  segments <segments.json> --transcript <TRANSCRIPT_LOCKED.md> --standards <video.json|standards.json>
      every beat id in the transcript appears in exactly one segment, in transcript order;
      each segment has <= standards.visual.panels_per_page panels; each consolidation has a non-empty why.
  changes <RAISE10_x.md> --each-cited
      every change line ("- ...") cites a standard id [S:...], a Hadi message [H:...] or a neighbour page [N:...].
Exit 0 = pass, 1 = findings (printed). --selftest plants failures."""
import sys, re, json, argparse, os, tempfile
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
    print(f"pdf_checks selftest PASS {ok}/8")

if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest(); sys.exit(0)
    ap = argparse.ArgumentParser(); s = ap.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("segments"); x.add_argument("file"); x.add_argument("--transcript", required=True); x.add_argument("--standards", required=True)
    x = s.add_parser("changes"); x.add_argument("file"); x.add_argument("--each-cited", action="store_true")
    a = ap.parse_args()
    e = segments(a.file, a.transcript, a.standards) if a.cmd == "segments" else changes(a.file)
    print("\n".join(e) or "PASS"); sys.exit(1 if e else 0)
