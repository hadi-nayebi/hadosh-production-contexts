#!/usr/bin/env python3
"""Unit 4 on-screen text spelling/case/format audit (read-only prep).

Census universe: every key in unit4-build/dump v3. FONT keys are
row-judged (drawn span reported beside the verdict; a never-drawn
body is still judged because GEN must not carry it silently); every
non-FONT key is named unjudged, texty-named ones counted apart as
near-misses so a text member cannot hide behind a mesh/empty type.
Body from dump-v3.json source object (#n stripped, refusal if
missing). Drawn = pres>0 and max world basis norm > 1e-3
(story-order definition).

Vocabulary (no general dictionary exists on this machine, so the
dictionary is the film's own, from sources that predate Unit 4):
locked Unit 3 GEN spec bodies (unit3-build/spec/layout.json),
Unit 3 source dump bodies (unit3-build/dump/dump-v6.json), kit
style.BOATS names, and the axis words of the label standard
(SIZE/SPEED/HISTORY/EARLIER/RECENT/SMALLER). A Unit 4 alphabetic
token outside that vocabulary is FAIL-SPELLING: either a misspelling
or a new word GEN must declare, never silently carried.
Case (label standard, Hadi Dec 23): axis/sign/title CAPITALS, boat
lowercase, prop lettering as printed (single CAPS letter / digit,
cover CAPS or spaced CAPS), terminal exact (LLM, Google), readout
digits/punctuation only. Name/body agreement: the word in the
object name must be the body, case aside. Number format: readout
bodies must match a declared format (single digit, zero-padded
pair, bracket/comma/question punctuation, digit list with ellipsis,
circa year, bracketed digit, unicode-minus digit).
Duplicate-variant check: bodies grouped by casefolded,
space-stripped form; a group with more than one distinct raw body
is a spelling variant group, named with its members.
Named limits: spelling is vocabulary membership, not a general
English dictionary (a correctly spelt new word flags for
declaration, by design); glyph rendering/legibility is the
font/label audits' scope; bodies animated mid-span are not in the
dump (static body only).
  audit.py --known-bad  plants through classify()+judge() together,
                        locked Unit 3 spec bodies as reference
  audit.py --u4         census + texts.csv
"""
import argparse, csv, json, os, re, sys
from collections import Counter, defaultdict
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "kit"))
import style as kit_style

BOATS = set(kit_style.BOATS)
AXIS_WORDS = {"SIZE", "SPEED", "HISTORY", "EARLIER", "RECENT",
              "SMALLER"}
READOUT_FORMATS = [
    ("single-digit", re.compile(r"^[0-9]$")),
    ("zero-padded-pair", re.compile(r"^0[0-9]$")),
    ("punctuation", re.compile(r"^[\[\],?]$")),
    ("digit-list-ellipsis", re.compile(r"^[0-9](, [0-9])+…$")),
    ("circa-year", re.compile(r"^c\. [0-9]{4}$")),
    ("bracketed-digit", re.compile(r"^\[[0-9]\]$")),
    ("unicode-minus-digit", re.compile(r"^−[0-9]$")),
]


def vocabulary():
    """Film vocabulary from pre-Unit-4 sources only."""
    vocab = {b.lower() for b in BOATS}
    vocab |= {w.lower() for w in AXIS_WORDS}
    spec = json.load(open(os.path.join(
        PROJ, "unit3-build/spec/layout.json")))

    def walk(x):
        if isinstance(x, dict):
            if isinstance(x.get("body"), str):
                for tok in re.findall(r"[A-Za-z]+", x["body"]):
                    vocab.add(tok.lower())
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(spec)
    src = json.load(open(os.path.join(
        PROJ, "unit3-build/dump/dump-v6.json")))
    for o in src["objects"]:
        if o["type"] == "FONT":
            for tok in re.findall(r"[A-Za-z]+", o["data"]["body"]):
                vocab.add(tok.lower())
    return vocab


VOCAB = vocabulary()


def classify(name, body):
    """Anchored, case-insensitive name patterns + body. Returns
    (class, name_word). Anything unmatched is near-miss, named.
    A misspelt body still classifies by its name word, so the
    spelling judge sees it (never near-miss-and-skipped)."""
    if not isinstance(body, str):
        return "near-miss", ""
    base = re.sub(r"#\d+$", "", name)
    m = re.match(r"^(?:Ink|Clear plate \| Ink) \| ([A-Za-z]+)"
                 r"(\.\d+)?$", base, re.I)
    if m:
        w = m.group(1)
        if w.upper() in AXIS_WORDS:
            return "axis", w
        if w.lower() in BOATS:
            return "boat", w
        return "near-miss", w
    if re.match(r"^Ink \| .+$", base):
        return "readout", base[len("Ink | "):]
    if re.match(r"^B001 \| LLM$", base) or \
            re.match(r"^B007 \| Google$", base):
        return "terminal", base.split("| ")[1]
    if re.match(r"^B007 \| LANGUAGE MODELS$", base):
        return "sign", "LANGUAGE MODELS"
    if re.match(r"^B00[123] \| (Words|Numbers|English|First numbers)"
                 r" \| (brass lip|enamel|sides)$", base):
        return "title", base.split("| ")[1]
    if re.match(r"^Print \| [A-Za-z0-9]$", base):
        return "prop", base[len("Print | "):]
    if re.match(r"^Cover \| (Dictionary|English)$", base):
        return "prop", base.split("| ")[1]
    return "near-miss", ""


def judge(cls, name_word, body, vocab=VOCAB):
    """Spelling/case/format/agreement verdict. Returns
    (verdict, reasons). Every dimension printed is judged."""
    if not isinstance(body, str):
        return "FAIL-NONSTRING", ["body is %s" % type(body).__name__]
    bad = []
    if body == "":
        bad.append("empty body")
    if body != body.strip():
        bad.append("leading/trailing whitespace %r" % body)
    if "  " in body:
        bad.append("double space %r" % body)
    for tok in re.findall(r"[A-Za-z]+", body):
        if len(tok) > 1 and tok.lower() not in vocab:
            bad.append("token %r not in film vocabulary" % tok)
    if cls in ("axis", "sign", "title") and body != body.upper():
        bad.append("body not CAPITALS: %r" % body)
    if cls == "boat" and body != body.lower():
        bad.append("body not lowercase: %r" % body)
    if cls == "prop":
        if not (re.match(r"^[A-Z0-9]$", body)
                or re.match(r"^[A-Z]+$", body)
                or re.match(r"^[A-Z]( [A-Z])+$", body)):
            bad.append("prop body not printed CAPS form: %r" % body)
    if cls == "terminal" and body != name_word:
        bad.append("terminal body %r != %r" % (body, name_word))
    if cls == "readout":
        if not any(rx.match(body) for _, rx in READOUT_FORMATS):
            bad.append("readout format undeclared: %r" % body)
    if cls in ("axis", "boat") and name_word and body:
        if body.replace(" ", "").lower() != name_word.lower():
            bad.append("body %r != name word %r" % (body, name_word))
    if cls == "near-miss":
        # a near-miss whose body is not even film vocabulary is a
        # misspelling hiding behind an unmatched name: fail it
        if any("vocabulary" in b for b in bad):
            return "FAIL-SPELLING", bad
        return "NEAR-MISS", bad
    if bad:
        spell = any("vocabulary" in b or "!= name word" in b
                    for b in bad)
        return ("FAIL-SPELLING" if spell else "FAIL"), bad
    return "PASS", []


def variant_groups(bodies):
    """Distinct raw bodies sharing a casefolded, space-stripped
    form: spelling/case/spacing variants of one word."""
    groups = defaultdict(set)
    for b in bodies:
        if isinstance(b, str):
            groups[b.replace(" ", "").lower()].add(b)
    return {k: sorted(v) for k, v in groups.items() if len(v) > 1}


def known_bad():
    rows = [
        # label, name, body, want class, want verdict
        ("reference axis", "Ink | SPEED", "SPEED", "axis", "PASS"),
        ("reference boat", "Ink | CANOE.001", "canoe", "boat",
         "PASS"),
        ("reference readout", "Ink | 6", "6", "readout", "PASS"),
        ("reference zero-padded", "Ink | 02", "02", "readout",
         "PASS"),
        ("reference digit list", "B003 | First numbers | enamel",
         "1, 2, 3…", "title", "PASS"),
        ("reference sign", "B007 | LANGUAGE MODELS",
         "LANGUAGE MODELS", "sign", "PASS"),
        ("reference terminal", "B007 | Google", "Google",
         "terminal", "PASS"),
        ("reference prop", "Print | A", "A", "prop", "PASS"),
        ("reference spaced cover", "Cover | English",
         "E N G L I S H", "prop", "PASS"),
        ("planted misspelt boat", "Ink | CANOE.001", "canoee",
         "boat", "FAIL-SPELLING"),
        ("planted transposed boat", "Ink | GALLEON.001", "galeon",
         "boat", "FAIL-SPELLING"),
        ("planted wrong-case axis", "Ink | speed", "speed",
         "axis", "FAIL"),
        ("planted CAPS boat", "Ink | CANOE.001", "CANOE",
         "boat", "FAIL"),
        ("planted unknown title word", "B002 | English | enamel",
         "ENGLSIH", "title", "FAIL-SPELLING"),
        ("planted trailing space", "Ink | SIZE", "SIZE ",
         "axis", "FAIL"),
        ("planted empty body", "Ink | SIZE", "", "axis", "FAIL"),
        ("planted nonstring body", "Ink | SIZE", float("nan"),
         "near-miss", "FAIL-NONSTRING"),
        ("planted readout decimal", "Ink | 2.0", "2.0",
         "readout", "FAIL"),
        ("planted readout word", "Ink | six", "six",
         "near-miss", "FAIL-SPELLING"),
        ("planted misspelt axis name+body", "Ink | SPEDE", "SPEDE",
         "near-miss", "FAIL-SPELLING"),
        ("planted terminal case", "B007 | Google", "google",
         "terminal", "FAIL"),
        ("unseen synonym label", "Label | canoe", "canoe",
         "near-miss", "NEAR-MISS"),
        ("unseen caption axis", "Caption | SPEED", "SPEED",
         "near-miss", "NEAR-MISS"),
        ("extra axis member", "Ink | SPEED.099", "SPEED",
         "axis", "PASS"),
        ("extra boat member", "Clear plate | Ink | YACHT#2",
         "yacht", "boat", "PASS"),
    ]
    ok = True
    for label, name, body, want_cls, want in rows:
        cls, nw = classify(name, body)
        verdict, bad = judge(cls, nw, body)
        good = cls == want_cls and verdict == want
        print("%s: class %s verdict %s (want %s/%s) %s"
              % (label, cls, verdict, want_cls, want,
                 "; ".join(bad)))
        ok &= good
    # duplicate-variant plant: same word, two spellings/cases
    vg = variant_groups(["canoe", "Canoe", "yacht", "E N G L I S H",
                         "ENGLISH"])
    print("variant plant groups", vg)
    ok &= vg == {"canoe": ["Canoe", "canoe"],
                 "english": ["E N G L I S H", "ENGLISH"]}
    # locked Unit 3 GEN spec bodies through the same path
    spec = json.load(open(os.path.join(
        PROJ, "unit3-build/spec/layout.json")))
    ref = []

    def walk(x):
        if isinstance(x, dict):
            if isinstance(x.get("body"), str) \
                    and isinstance(x.get("name"), str):
                ref.append((x["name"], x["body"]))
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(spec)
    verdicts = Counter()
    for name, body in ref:
        cls, nw = classify(name, body)
        verdict, bad = judge(cls, nw, body)
        verdicts[verdict] += 1
        if verdict != "PASS":
            print("reference non-PASS", name, repr(body), cls,
                  verdict, "; ".join(bad))
    print("locked Unit 3 spec bodies", len(ref), dict(verdicts))
    ok &= verdicts == Counter({"PASS": len(ref)})
    print("vocabulary size", len(VOCAB), sorted(VOCAB))
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def spans(frames):
    if not len(frames):
        return "never"
    out, s, p = [], frames[0], frames[0]
    for f in frames[1:]:
        if f == p + 1:
            p = f
        else:
            out.append((s, p)); s = p = f
    out.append((s, p))
    return ",".join("f%d" % a if a == b else "f%d-%d" % (a, b)
                    for a, b in out)


def u4(out_csv):
    dump = os.path.join(PROJ, "unit4-build/dump")
    meta = json.load(open(os.path.join(dump, "v3.json")))
    dumpv3 = json.load(open(os.path.join(dump, "dump-v3.json")))
    src = {o["name"]: o for o in dumpv3["objects"]}
    keys, types = meta["keys"], meta["types"]
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dump, "v3.mw.f32"), dtype="<f4",
                   mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dump, "v3.pres.u8"), dtype="u1",
                     mode="r").reshape(nf, nk)
    kidx = {k: i for i, k in enumerate(keys)}
    font_keys = [k for k in keys if types[k] == "FONT"]
    texty = re.compile(r"(?i)\b(ink|print|label|text|sign|cover|"
                       r"letter|word|title|caption|tag|heading)\b")
    near_nonfont = [k for k in keys if types[k] != "FONT"
                    and texty.search(k)]
    rows = []
    for name in font_keys:
        i = kidx[name]
        base = re.sub(r"#\d+$", "", name)
        if base not in src or src[base]["type"] != "FONT":
            raise SystemExit("REFUSED by name: no FONT source for %s"
                             % name)
        body = src[base]["data"]["body"]
        cls, nw = classify(name, body)
        verdict, bad = judge(cls, nw, body)
        m = np.asarray(mw[:, i], dtype=np.float64)
        smax = np.linalg.norm(m[:, :, :3], axis=2).max(axis=1)
        drawn = np.where((np.asarray(pres[:, i]) > 0)
                         & (smax > 1e-3))[0]
        rows.append(dict(
            object=name, body=body, cls=cls, name_word=nw,
            verdict=verdict,
            drawn_span=spans([int(f) + 1 for f in drawn]),
            drawn_frames=len(drawn), reasons="; ".join(bad)))
    with open(out_csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print("census keys", len(keys), "judged FONT rows", len(rows),
          "named unjudged non-FONT", len(keys) - len(rows),
          "sum check", len(rows) + (len(keys) - len(rows)))
    print("texty non-FONT near-miss named", len(near_nonfont),
          dict(Counter(types[k] for k in near_nonfont)))
    print("classes", dict(Counter(r["cls"] for r in rows)))
    print("verdicts", dict(Counter(r["verdict"] for r in rows)))
    drawn_rows = [r for r in rows if r["drawn_frames"]]
    print("drawn FONT rows", len(drawn_rows),
          "drawn verdicts",
          dict(Counter(r["verdict"] for r in drawn_rows)))
    never = [r for r in rows if not r["drawn_frames"]]
    print("never-drawn FONT rows", len(never),
          dict(Counter(r["cls"] for r in never)),
          dict(Counter(r["verdict"] for r in never)))
    bodies = Counter(r["body"] for r in rows)
    print("distinct bodies", len(bodies))
    for b, c in sorted(bodies.items()):
        print("body", c, repr(b))
    vg = variant_groups([r["body"] for r in rows])
    print("variant groups", len(vg), vg)
    for r in rows:
        if r["verdict"] != "PASS":
            print(r["verdict"], r["object"], repr(r["body"]),
                  r["cls"], r["drawn_span"], r["reasons"])
    # readout format census
    fmt = Counter()
    for r in rows:
        if r["cls"] == "readout":
            for fname, rx in READOUT_FORMATS:
                if rx.match(r["body"]):
                    fmt[fname] += 1
                    break
            else:
                fmt["undeclared"] += 1
    print("readout formats", dict(fmt))
    # boat/axis name coverage vs the standard lists
    boat_bodies = {r["body"] for r in rows if r["cls"] == "boat"}
    axis_bodies = {r["body"] for r in rows if r["cls"] == "axis"}
    print("boat bodies", sorted(boat_bodies),
          "missing from kit BOATS", sorted(BOATS - boat_bodies),
          "extra", sorted(boat_bodies - BOATS))
    print("axis bodies", sorted(axis_bodies),
          "missing from standard", sorted(AXIS_WORDS - axis_bodies),
          "extra", sorted(axis_bodies - AXIS_WORDS))
    # synonym census: boat/axis words in non-FONT key names outside
    # the judged FONT rows (substring, case-insensitive)
    words = sorted(BOATS) + sorted(w.lower() for w in AXIS_WORDS)
    outside = [k for k in keys if types[k] != "FONT"
               and any(w in k.lower() for w in words)]
    print("boat/axis-word non-FONT keys named unjudged",
          len(outside), dict(Counter(types[k] for k in outside)))
    print("vocabulary size", len(VOCAB))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    if a.known_bad:
        sys.exit(known_bad())
    if a.u4:
        sys.exit(u4(os.path.join(here, "texts.csv")))
    ap.print_help(); sys.exit(2)
