#!/usr/bin/env python3
"""font_pin_check.py — A-138/FONT-0110: the lettering font PDF-ASSEMBLE mints (standards
caption_font, V44) must never be in the default-sans set PDF-LEGIBILITY bans (V5), or every
assembled PDF fails legibility by construction (U10 R8: 25/25 panels failed on DejaVuSans).
Usage: font_pin_check.py [STANDARDS.draft.json] [PDF-LEGIBILITY.md] | --selftest
Exit 0 consistent, 1 conflict/missing, 2 usage."""
import json, re, sys, os, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(os.path.dirname(HERE))
DEF_STD = os.path.join(P, "context", "STANDARDS.draft.json")
DEF_LEG = os.path.join(P, "job_types", "pdf", "PDF-LEGIBILITY.md")

def caption_font(std_path):
    d = json.load(open(std_path))
    rows = d if isinstance(d, list) else [e for g in d.values() if isinstance(g, list) for e in g]
    v = [e for e in rows if isinstance(e, dict) and e.get("key") == "caption_font"]
    return v[0]["value"] if v else None

def banned_default(leg_path):
    t = open(leg_path).read()
    m = re.search(r"banned_fonts minted containing at least the default-sans set \[([^\]]+)\]", t)
    return [x.strip() for x in m.group(1).split(",")] if m else None

def check(std_path, leg_path):
    cf = caption_font(std_path); bd = banned_default(leg_path)
    if cf is None: return 1, "REFUSE: no standards row with key caption_font (V44)"
    if bd is None: return 1, "REFUSE: PDF-LEGIBILITY default-sans banned set not found"
    if cf in bd: return 1, f"REFUSE: caption_font {cf} is in LEGIBILITY banned default-sans {bd} — every assembled PDF fails by construction"
    return 0, f"OK caption_font {cf} not in banned {bd}"

def selftest():
    d = tempfile.mkdtemp(); ok = 0
    leg = os.path.join(d, "L.md"); open(leg, "w").write("x banned_fonts minted containing at least the default-sans set [Helvetica, Helvetica-Bold, DejaVuSans, Arial, LiberationSans] y")
    for val, want in (("DejaVuSans", 1), ("Helvetica", 1), ("PatrickHand-Regular", 0)):
        s = os.path.join(d, "S.json"); json.dump({"visual": [{"id": "V44", "key": "caption_font", "value": val}]}, open(s, "w"))
        rc, _ = check(s, leg); assert rc == want, (val, rc); ok += 1
    s = os.path.join(d, "S0.json"); json.dump({"visual": []}, open(s, "w")); assert check(s, leg)[0] == 1; ok += 1  # missing pin refuses
    open(leg, "w").write("no list"); assert check(os.path.join(d, "S.json"), leg)[0] == 1; ok += 1  # missing banned list refuses
    print(f"font_pin_check selftest {ok}/{ok}"); return 0

if __name__ == "__main__":
    if sys.argv[1:2] == ["--selftest"]: sys.exit(selftest())
    a = sys.argv[1:]
    rc, msg = check(a[0] if a else DEF_STD, a[1] if len(a) > 1 else DEF_LEG); print(msg); sys.exit(rc)
