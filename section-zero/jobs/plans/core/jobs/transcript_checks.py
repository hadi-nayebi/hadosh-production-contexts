#!/usr/bin/env python3
"""Transcript proof checks (video-agnostic). Exit 0 = proven, 3 = refused, 2 = usage.

  transcript_checks.py beat-text --transcript F --beat ID --unit F [--strip-parentheticals]
      The unit JSON beat ID's .text must equal the locked transcript's narration
      for that beat id, whitespace-normalized; with --strip-parentheticals,
      (...) stage directions are removed from BOTH sides before comparing.
      Non-empty is not exact: banana text refuses (BEAT-TEXT-FILL r3 plant).
      Transcript may be JSON ({beats:[{id,text|narration}]} or {unit:{beats:[...]}})
      or Markdown lines `ID: text` / `## ID` blocks. Unit JSON beats live at
      .unit.beats[] or .beats[]; beat id key is `id` or `beat_id`.
  transcript_checks.py --selftest   planted good/bad cases
"""
import json, re, sys, tempfile, os

def norm(s, strip_paren):
    if strip_paren:
        s = re.sub(r"\([^)]*\)", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def beats_of(data):
    if isinstance(data, dict):
        if isinstance(data.get("beats"), list): return data["beats"]
        u = data.get("unit")
        if isinstance(u, dict) and isinstance(u.get("beats"), list): return u["beats"]
    return None

def beat_id(b):
    return str(b.get("id") or b.get("beat_id") or "")

def transcript_text(path, bid):
    raw = open(path, encoding="utf-8").read()
    try:
        data = json.loads(raw)
    except ValueError:
        data = None
    if data is not None:
        beats = beats_of(data)
        if beats is None: return None, "transcript JSON has no beats[]"
        for b in beats:
            if isinstance(b, dict) and beat_id(b) == bid:
                t = b.get("text") or b.get("narration")
                return (t, None) if isinstance(t, str) and t.strip() else (None, f"beat {bid} has no text/narration in transcript")
        return None, f"beat {bid} not in transcript"
    # Markdown: `ID: text` line, or `## ID` heading followed by text lines
    lines = raw.splitlines()
    for i, ln in enumerate(lines):
        m = re.match(rf"^\s*(?:[-*]\s*)?{re.escape(bid)}\s*[:\-]\s*(.+)$", ln)
        if m: return m.group(1), None
        if re.match(rf"^#{{1,6}}\s+{re.escape(bid)}\s*$", ln):
            body = []
            for ln2 in lines[i+1:]:
                if re.match(r"^#{1,6}\s+", ln2) or re.match(r"^\s*(?:[-*]\s*)?[A-Za-z][\w-]*\s*[:\-]\s+\S", ln2) and body: break
                body.append(ln2)
            t = " ".join(body).strip()
            return (t, None) if t else (None, f"beat {bid} heading has no narration")
    return None, f"beat {bid} not in transcript"

def beat_text(transcript, bid, unit, strip_paren):
    want, err = transcript_text(transcript, bid)
    if err: return False, err
    try:
        data = json.load(open(unit, encoding="utf-8"))
    except Exception as e:
        return False, f"unit JSON unreadable: {e}"
    beats = beats_of(data)
    if beats is None: return False, "unit JSON has no beats[]"
    for b in beats:
        if isinstance(b, dict) and beat_id(b) == bid:
            got = b.get("text")
            if not isinstance(got, str) or not got.strip():
                return False, f"beat {bid} text empty/missing in unit"
            if norm(got, strip_paren) == norm(want, strip_paren):
                return True, f"beat {bid} text exact vs locked transcript"
            return False, f"beat {bid} text != locked transcript: got {norm(got, strip_paren)[:80]!r} want {norm(want, strip_paren)[:80]!r}"
    return False, f"beat {bid} not in unit"

def selftest():
    d = tempfile.mkdtemp()
    def w(name, obj):
        p = os.path.join(d, name)
        open(p, "w").write(obj if isinstance(obj, str) else json.dumps(obj))
        return p
    tx = w("tx.json", {"beats": [{"id": "B1", "text": "Hello (pause) world."}, {"id": "B2", "narration": "Second beat."}]})
    txmd = w("tx.md", "## B1\nHello (pause) world.\n\nB2: Second beat.\n")
    good = w("good.json", {"unit": {"beats": [{"id": "B1", "text": "Hello world."}]}})
    banana = w("banana.json", {"unit": {"beats": [{"id": "B1", "text": "banana banana"}]}})
    empty = w("empty.json", {"unit": {"beats": [{"id": "B1", "text": ""}]}})
    cases = [
        (beat_text(tx, "B1", good, True)[0], True, "parenthetical stripped, exact passes"),
        (beat_text(tx, "B1", good, False)[0], False, "without strip, missing (pause) refuses"),
        (beat_text(tx, "B1", banana, True)[0], False, "banana plant refuses"),
        (beat_text(tx, "B1", empty, True)[0], False, "empty text refuses"),
        (beat_text(tx, "B9", good, True)[0], False, "missing beat in transcript refuses"),
        (beat_text(txmd, "B1", good, True)[0], True, "markdown heading transcript passes"),
        (beat_text(txmd, "B2", w("g2.json", {"beats": [{"beat_id": "B2", "text": "Second beat."}]}), True)[0], True, "markdown ID: line + beat_id key passes"),
    ]
    bad = 0
    for got, want, label in cases:
        print(("OK  " if got == want else "FAIL"), label)
        bad += got != want
    print(f"selftest: {len(cases)-bad}/{len(cases)}")
    return 1 if bad else 0

def main(a):
    if a and a[0] == "--selftest": return selftest()
    if not a or a[0] != "beat-text":
        print(__doc__); return 2
    def arg(name):
        return a[a.index(name)+1] if name in a and a.index(name)+1 < len(a) else None
    tx, bid, unit = arg("--transcript"), arg("--beat"), arg("--unit")
    if not (tx and bid and unit):
        print("usage: beat-text --transcript F --beat ID --unit F [--strip-parentheticals]"); return 2
    ok, msg = beat_text(tx, bid, unit, "--strip-parentheticals" in a)
    print(("OK " if ok else "REFUSED ") + msg)
    return 0 if ok else 3

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
