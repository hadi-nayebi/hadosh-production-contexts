#!/usr/bin/env python3
"""Unit 4 font audit vs style B / kit font contract (read-only prep).

Census universe: every key in unit4-build/dump v3 (1516). FONT keys
(193, incl. instance duplicates #n) are row-judged; every non-FONT
key is named unjudged (not a text object), with texty-named non-FONT
keys (Ink dish, Word | <boat> rigs, Cover gilt...) counted apart as
near-misses so a text member cannot hide behind a mesh/empty type.
Body/font from dump-v3.json source object (#n stripped, refusal if
missing). Font datablocks from dump-v3.json fonts[]: path, packed,
users; libraries[] is empty, so nothing is linked. Drawn = pres>0
and max world basis norm > 1e-3 (story-order definition), reported
beside the verdict; font is judged whether drawn or not, because
GEN carries the object either way.
Contract (kit/style.py FONTS + LABEL_ROLES, Hadi Dec 23 16:30):
axis Oswald Bold CAPITALS; boat Lora Bold lowercase; readout/terminal
DM Mono Regular; title Fraunces Bold (WORDS, 1, 2, 3) or Oswald Bold
CAPITALS (NUMBERS, LANGUAGE MODELS sign). Prop lettering (keyboard
Print, dictionary Cover) has no contract font: named PROP, its
actual font judged only for missing/builtin state.
Named limit: dump stores only the regular font slot. Bold/italic
slots are not in the dump; Bfont users 311 against 38 regular-slot
objects shows the default slots sit on Bfont (see README).
  audit.py --known-bad  planted wrong/missing font + case plants
                        through classify()+judge() together
  audit.py --u4         census + fonts.csv
"""
import argparse, csv, json, os, re, sys
from collections import Counter
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "kit"))
import style as kit_style

BOATS = {"canoe", "carrack", "coracle", "cutter", "galleon",
         "hovercraft", "houseboat", "kayak", "longship", "runabout",
         "speedboat",
         "trireme", "yacht"}
AXIS_WORDS = {"SIZE", "SPEED", "HISTORY", "EARLIER", "RECENT",
              "SMALLER"}
# class -> (wanted font datablock or None, wanted case or None)
CONTRACT = {
    "axis": ("Oswald Bold", "upper"),
    "boat": ("Lora Bold", "lower"),
    "readout": ("DM Mono Regular", None),
    "terminal": ("DM Mono Regular", None),
    "title": (None, None),       # Fraunces or Oswald, judged in judge()
    "sign": ("Oswald Bold", "upper"),
    "prop": (None, None),
    "near-miss": (None, None),
}
TITLE_FONTS = {"Fraunces Bold", "Oswald Bold"}


def classify(name, body):
    """Anchored, case-insensitive name patterns + body. Returns
    (class, reason). Anything unmatched is near-miss, named."""
    base = re.sub(r"#\d+$", "", name)
    m = re.match(r"^Ink \| ([A-Za-z]+)(\.\d+)?$", base, re.I)
    if m and body.upper() in AXIS_WORDS and \
            m.group(1).upper() == body.upper():
        return "axis", ""
    m = re.match(r"^(?:Ink|Clear plate \| Ink) \| ([A-Za-z]+)"
                 r"(\.\d+)?$", base, re.I)
    if m and body.lower() in BOATS and \
            m.group(1).lower() == body.lower():
        return "boat", ""
    if re.match(r"^Ink \| (?:[0-9]+|[,[\]?])(\.\d+)?$", base):
        return "readout", ""
    if re.match(r"^B001 \| LLM$", base) or \
            re.match(r"^B007 \| Google$", base):
        return "terminal", "CRT/terminal word"
    if re.match(r"^B007 \| LANGUAGE MODELS$", base):
        return "sign", "permanent workshop sign"
    if re.match(r"^B00[123] \| (Words|Numbers|English|First numbers)"
                 r" \| (brass lip|enamel|sides)$", base):
        return "title", "opening title word"
    if re.match(r"^Print \| [A-Za-z0-9]$", base):
        return "prop", "keyboard prop lettering"
    if re.match(r"^Cover \| (Dictionary|English)$", base):
        return "prop", "dictionary cover lettering"
    return "near-miss", "no anchored class pattern"


def judge(cls, body, font, datablocks):
    """Font/case/link-state verdict. datablocks: name -> {path,
    packed, users}. Returns (verdict, reasons)."""
    bad = []
    if not font or font not in datablocks:
        return "FAIL-MISSING-FONT", ["font %r not a datablock" % font]
    db = datablocks[font]
    want_font, want_case = CONTRACT[cls]
    if cls == "title" and font not in TITLE_FONTS:
        bad.append("title font %s not in %s"
                   % (font, sorted(TITLE_FONTS)))
    elif want_font and font != want_font:
        bad.append("font %s != %s" % (font, want_font))
    if want_case == "upper" and body != body.upper():
        bad.append("body not CAPITALS: %r" % body)
    if want_case == "lower" and body != body.lower():
        bad.append("body not lowercase: %r" % body)
    if cls == "prop":
        return ("PROP-BUILTIN" if db["path"] == "<builtin>"
                else "PROP"), bad
    if cls == "near-miss":
        return "NEAR-MISS", bad
    if db["path"] == "<builtin>":
        bad.append("builtin font, not a film font file")
    if bad:
        return "FAIL", bad
    return "PASS", []


DB = {  # contract datablocks for known-bad plants
    "Oswald Bold": {"path": "//../unit-01/fonts/Oswald_700Bold.ttf",
                    "packed": True, "users": 13},
    "Lora Bold": {"path": "//../unit-01/fonts/Lora_700Bold.ttf",
                  "packed": True, "users": 16},
    "DM Mono Regular": {"path": "//../unit-01/fonts/"
                                "DMMono_400Regular.ttf",
                        "packed": True, "users": 20},
    "Fraunces Bold": {"path": "//../unit-01/fonts/"
                              "Fraunces_700Bold.ttf",
                      "packed": True, "users": 4},
    "Bfont Regular": {"path": "<builtin>", "packed": False,
                      "users": 311},
}


def known_bad():
    # (label, name, body, font, want class, want verdict)
    rows = [
        ("reference axis", "Ink | SPEED", "SPEED", "Oswald Bold",
         "axis", "PASS"),
        ("reference boat", "Ink | CANOE.001", "canoe", "Lora Bold",
         "boat", "PASS"),
        ("reference readout", "Ink | 6", "6", "DM Mono Regular",
         "readout", "PASS"),
        ("reference title", "B001 | Words | enamel", "WORDS",
         "Fraunces Bold", "title", "PASS"),
        ("reference sign", "B007 | LANGUAGE MODELS",
         "LANGUAGE MODELS", "Oswald Bold", "sign", "PASS"),
        ("planted wrong font axis", "Ink | SPEED", "SPEED",
         "Lora Bold", "axis", "FAIL"),
        ("planted missing font", "Ink | SPEED", "SPEED", None,
         "axis", "FAIL-MISSING-FONT"),
        ("planted unknown font", "Ink | CANOE.001", "canoe",
         "Comic Sans", "boat", "FAIL-MISSING-FONT"),
        ("planted builtin boat", "Ink | CANOE.001", "canoe",
         "Bfont Regular", "boat", "FAIL"),
        ("planted lowercase axis", "Ink | speed", "speed",
         "Oswald Bold", "axis", "FAIL"),
        ("planted CAPS boat", "Ink | CANOE.001", "CANOE",
         "Lora Bold", "boat", "FAIL"),
        ("planted Lora CAPS title", "B002 | English | enamel",
         "ENGLISH", "Lora Bold", "title", "FAIL"),
        ("planted Oswald readout", "Ink | ?", "?", "Oswald Bold",
         "readout", "FAIL"),
        ("prop keyboard", "Print | A", "A", "Bfont Regular",
         "prop", "PROP-BUILTIN"),
        ("unseen synonym label", "Label | canoe", "canoe",
         "Lora Bold", "near-miss", "NEAR-MISS"),
        ("unseen two-char print", "Print | AA", "AA",
         "Bfont Regular", "near-miss", "NEAR-MISS"),
        ("extra axis member", "Ink | SPEED.099", "SPEED",
         "Oswald Bold", "axis", "PASS"),
    ]
    ok = True
    for label, name, body, font, want_cls, want in rows:
        cls, _ = classify(name, body)
        verdict, bad = judge(cls, body, font, DB)
        good = cls == want_cls and verdict == want
        print("%s: class %s verdict %s (want %s/%s) %s"
              % (label, cls, verdict, want_cls, want,
                 "; ".join(bad)))
        ok &= good
    # kit contract sanity: LABEL_ROLES fonts are the contract fonts
    assert kit_style.LABEL_ROLES["axis"]["font"] == "Oswald_700Bold"
    assert kit_style.LABEL_ROLES["focus_boat"]["font"] == \
        "Lora_700Bold"
    assert kit_style.FONTS["readout"] == "DMMono_400Regular"
    print("kit contract fonts match CONTRACT")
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
    datablocks = {f["name"]: f for f in dumpv3["fonts"]}
    keys, types = meta["keys"], meta["types"]
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dump, "v3.mw.f32"), dtype="<f4",
                   mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dump, "v3.pres.u8"), dtype="u1",
                     mode="r").reshape(nf, nk)
    font_keys = [k for k in keys if types[k] == "FONT"]
    texty = re.compile(r"(?i)\b(ink|print|label|text|sign|cover|"
                       r"letter|word|title)\b")
    near_nonfont = [k for k in keys if types[k] != "FONT"
                    and texty.search(k)]
    rows = []
    for name in font_keys:
        i = keys.index(name)
        base = re.sub(r"#\d+$", "", name)
        if base not in src or src[base]["type"] != "FONT":
            raise SystemExit("REFUSED by name: no FONT source for %s"
                             % name)
        o = src[base]
        body, font = o["data"]["body"], o["data"]["font"]
        cls, why = classify(name, body)
        verdict, bad = judge(cls, body, font, datablocks)
        m = np.asarray(mw[:, i], dtype=np.float64)
        smax = np.linalg.norm(m[:, :, :3], axis=2).max(axis=1)
        drawn = np.where((np.asarray(pres[:, i]) > 0)
                         & (smax > 1e-3))[0]
        db = datablocks.get(font, {})
        rows.append(dict(
            object=name, body=body, font=font,
            font_path=o["data"]["font_path"],
            packed=db.get("packed", ""), lib=o["lib"],
            cls=cls, cls_reason=why, verdict=verdict,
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
    print("near-miss rows", sum(1 for r in rows
                                if r["cls"] == "near-miss"))
    print("fonts eval keys", dict(Counter(r["font"] for r in rows)))
    src_fonts = [o for o in dumpv3["objects"] if o["type"] == "FONT"]
    print("source FONT objects", len(src_fonts),
          dict(Counter(o["data"]["font"] for o in src_fonts)))
    uniq = {o["data"]["name"] for o in src_fonts}
    print("unique text datablocks", len(uniq),
          "extra slots x3", len(uniq) * 3,
          "plus Bfont regular objects",
          sum(1 for o in src_fonts
              if o["data"]["font"] == "Bfont Regular"),
          "sum", len(uniq) * 3 + sum(
              1 for o in src_fonts
              if o["data"]["font"] == "Bfont Regular"))
    print("libraries", dumpv3["libraries"])
    for f in dumpv3["fonts"]:
        print("datablock", f["name"], "path", f["path"],
              "packed", f["packed"], "users", f["users"])
    never = [r for r in rows if r["drawn_frames"] == 0]
    print("never-drawn FONT rows", len(never),
          dict(Counter(r["cls"] for r in never)))
    for r in rows:
        if r["verdict"] in ("FAIL", "FAIL-MISSING-FONT",
                            "NEAR-MISS"):
            print(r["verdict"], r["object"], repr(r["body"]),
                  r["font"], r["drawn_span"], r["reasons"])
    prop = [r for r in rows if r["cls"] == "prop"]
    print("prop rows", len(prop),
          dict(Counter(r["font"] for r in prop)),
          "drawn", sum(1 for r in prop if r["drawn_frames"]))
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
        sys.exit(u4(os.path.join(here, "fonts.csv")))
    ap.print_help(); sys.exit(2)
