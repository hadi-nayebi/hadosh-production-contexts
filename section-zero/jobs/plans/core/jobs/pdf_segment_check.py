#!/usr/bin/env python3
"""pdf_segment_check.py — proof command for PDF-SEGMENT (video-agnostic; Noema review PDF-SEGMENT r1).

  pdf_segment_check.py <segments.json> --transcript <TRANSCRIPT_LOCKED.md> --standards <video.json|standards.json>
                       [--note <submit.md>]
  --note: the submit note's single `segments: N` line must equal the real segment count
          (Noema PDF-SEGMENT r3: segments: 999 sealed exit 0 on a two-segment file).

segments.json shape:
  {"transcript_sha": "<sha read>",
   "segments": [{"id": "S1", "beats": ["B001", "B002"],
                 "panels": [{"id": "P1", "beats": ["B001", "B002"]}],
                 "consolidations": [{"panel": "P1", "beats": ["B001", "B002"], "why": "one idea"}]}]}

Refuses (exit 1, one line per finding):
  - panels_per_page missing, non-numeric, zero or negative  -> standard_missing (job STOPs)
  - transcript without beat-id lines (a line starting with a beat id) -> nothing to segment
  - malformed shapes (segments / beats / panels not lists, panel not an object) -> clean refusal, never a crash
  - empty segment; beat not in the transcript; beat in two segments; beat missing; order differs
  - segment with no panel or more panels than the cap
  - panel with no beats, beat outside its segment, segment beat in no panel or in two panels, duplicate panel id
  - a panel holding two or more beats without a consolidation naming that panel and exactly its beats, with a why
  - consolidation naming an unknown panel, beats that differ from the panel, or an empty why
  - a segment boundary that splits a sentence (last beat of a non-final segment does not end a sentence)
Balloons per panel are not in segments.json; they are checked downstream at draft time (reviewer-only here).
Exit 0 = pass. --selftest plants every refusal above plus one good file.
"""
import sys, re, json, argparse, os, tempfile

BEAT_ID = r"B\d{3}(?:\.\d+)?[a-z]?(?:\s?s\d)?"
BEAT_LINE = re.compile(r"^(" + BEAT_ID + r")\s+(\S.*)$")
# table row form used by locked transcripts: | B057 | text | ... |  (id cell may carry an upper-case tag: "B049a NEW")
BEAT_ROW = re.compile(r"^\|\s*(" + BEAT_ID + r")(?:\s+[A-Z][A-Z ]*)?\s*\|\s*([^|]*\S)\s*\|")
BEAT_CAND = re.compile(r"^\|?\s*B\d")   # any line that looks like a beat line must parse, never vanish (Noema r2 1b)
WORD = re.compile(r"[A-Za-z][A-Za-z']+")


def distinct_words(t):
    return len({w.lower() for w in WORD.findall(str(t))})
END_SENT = re.compile(r"[.!?\u2026][\"'\u201d\u2019)\]*_]*\s*$")


def norm(b):
    return re.sub(r"\s+", "", str(b))


UNPARSED = []


def transcript_beats(path):
    """ordered [(beat_id, text)] from lines that start with a beat id or table rows whose first cell is a beat id.
    A line that looks like a beat line but does not parse is recorded in UNPARSED (refused by check)."""
    out = []; UNPARSED.clear()
    for n, line in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
        line = line.rstrip("\n")
        m = BEAT_LINE.match(line) or BEAT_ROW.match(line)
        if m:
            out.append((norm(m.group(1)), m.group(2).strip()))
        elif BEAT_CAND.match(line):
            UNPARSED.append(f"line {n}: {line[:40]!r}")
    return out


def std_panels(path):
    try:
        d = json.load(open(path))
    except Exception as e:
        return None, f"standards unreadable: {e}"
    if not isinstance(d, dict):
        return None, "standards not an object"
    d = d.get("standards", d)
    val = None
    for g in ("visual", "structure"):
        v = d.get(g) if isinstance(d, dict) else None
        if isinstance(v, dict) and "panels_per_page" in v:
            val = v["panels_per_page"]; break
        if isinstance(v, list):
            for x in v:
                if isinstance(x, dict) and x.get("key") == "panels_per_page":
                    val = x.get("value"); break
            if val is not None:
                break
    if val is None:
        return None, "standard_missing: panels_per_page (visual/structure group) — job must STOP"
    if isinstance(val, bool) or not isinstance(val, (int, float)) or int(val) != val or val < 1:
        return None, f"standard_missing: panels_per_page={val!r} is not a positive integer — job must STOP"
    return int(val), None


def check(seg_path, tx_path, std_path, note=None):
    errs = []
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
        S = json.load(open(seg_path))
    except Exception as e:
        return errs + [f"segments file unreadable: {e}"]
    segs = S.get("segments") if isinstance(S, dict) else S
    if not isinstance(segs, list) or not segs:
        return errs + ["segments is not a non-empty list"]
    seen, panel_ids, seg_last, seg_ids = [], set(), [], set()
    for i, s in enumerate(segs):
        tag = f"segment {i}" + (f" ({s.get('id')})" if isinstance(s, dict) and s.get("id") else "")
        if not isinstance(s, dict):
            errs.append(f"{tag}: not an object"); continue
        sid = str(s.get("id", "")).strip()
        if not sid: errs.append(f"{tag}: no segment id")
        elif sid in seg_ids: errs.append(f"{tag}: duplicate segment id {sid}")
        seg_ids.add(sid)
        beats = s.get("beats")
        if not isinstance(beats, list) or not all(isinstance(b, str) for b in beats):
            errs.append(f"{tag}: beats is not a list of beat ids"); continue
        beats = [norm(b) for b in beats]
        if not beats:
            errs.append(f"{tag}: empty segment"); continue
        unknown = [b for b in beats if b not in text]
        if unknown: errs.append(f"{tag}: beats not in transcript {unknown}")
        seen += beats; seg_last.append((tag, beats[-1]))
        panels = s.get("panels")
        if not isinstance(panels, list):
            errs.append(f"{tag}: panels is not a list"); continue
        if not panels: errs.append(f"{tag}: no panels")
        if cap is not None and len(panels) > cap: errs.append(f"{tag}: {len(panels)} panels > {cap}")
        in_panel = []
        pmap = {}
        for j, p in enumerate(panels):
            if not isinstance(p, dict) or not isinstance(p.get("beats"), list):
                errs.append(f"{tag} panel {j}: not an object with a beats list"); continue
            pid = str(p.get("id", "")).strip()
            if not pid: errs.append(f"{tag} panel {j}: no id")
            elif pid in panel_ids: errs.append(f"{tag} panel {pid}: duplicate panel id")
            panel_ids.add(pid)
            pb = [norm(b) for b in p["beats"]]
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
            pid = str(c.get("panel", "")).strip()
            cb = [norm(b) for b in c.get("beats", [])] if isinstance(c.get("beats"), list) else None
            if pid not in pmap: errs.append(f"{tag}: consolidation names unknown panel {pid!r}"); continue
            if cb is None or sorted(cb) != sorted(pmap[pid]):
                errs.append(f"{tag}: consolidation for {pid} beats {cb} differ from the panel's {pmap[pid]}")
            if not str(c.get("why", "")).strip(): errs.append(f"{tag}: consolidation for {pid} without why")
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
        if last in text and not END_SENT.search(text[last]):
            errs.append(f"{tag}: boundary after {last} splits a sentence (beat text does not end a sentence)")
    if note is not None:
        try:
            counts = re.findall(r"^segments:\s*(\d+)\s*$", open(note).read(), re.M)
        except Exception as e:
            errs.append(f"submit note unreadable: {e}"); counts = []
        if len(counts) != 1:
            errs.append(f"submit note needs exactly one 'segments: N' line, has {len(counts)}")
        elif int(counts[0]) != len(segs):
            errs.append(f"note segments: {counts[0]} != real segment count {len(segs)} in segments.json")
    return errs


def selftest():
    d = tempfile.mkdtemp(); n = 0
    def j(name, o):
        p = os.path.join(d, name); open(p, "w").write(o if isinstance(o, str) else json.dumps(o)); return p
    tx = j("t.md", "# header mentions B999 in prose\nB001  Hello there.\nB002  World is big.\nB003  More words\nB004  end of it.\n")
    st = j("std.json", {"standards": {"visual": {"panels_per_page": 4}}})
    good = {"segments": [
        {"id": "S1", "beats": ["B001", "B002"], "panels": [{"id": "P1", "beats": ["B001", "B002"]}],
         "consolidations": [{"panel": "P1", "beats": ["B001", "B002"], "why": "one idea carried across both lines"}]},
        {"id": "S2", "beats": ["B003", "B004"], "panels": [{"id": "P2", "beats": ["B003"]}, {"id": "P3", "beats": ["B004"]}]}]}
    assert check(j("g.json", good), tx, st) == [], check(j("g.json", good), tx, st); n += 1
    assert check(j("g.json", good), tx, j("l.json", {"visual": [{"id": "V7", "key": "panels_per_page", "value": 4}]})) == []; n += 1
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
    bad("c6.json", one([{"beats": allb, "panels": [{"id": "P%d" % i, "beats": [b]} for i, b in enumerate(allb)]}]), "> 3",
        stp=j("s3.json", {"standards": {"visual": {"panels_per_page": 3}}}))
    # coverage / order / duplicates / sentence split
    bad("m.json", one([good["segments"][0]]), "beats missing")
    bad("o.json", {"segments": [good["segments"][1], good["segments"][0]]}, "order differs")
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
    print(f"pdf_segment_check selftest PASS {n}/{n}")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest(); sys.exit(0)
    ap = argparse.ArgumentParser()
    ap.add_argument("file"); ap.add_argument("--transcript", required=True); ap.add_argument("--standards", required=True)
    ap.add_argument("--note")
    a = ap.parse_args()
    e = check(a.file, a.transcript, a.standards, note=a.note)
    print("\n".join(e) or "PASS"); sys.exit(1 if e else 0)
