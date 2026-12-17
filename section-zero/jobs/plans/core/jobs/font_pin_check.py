#!/usr/bin/env python3
"""font_pin_check.py — A-138/FONT-0110: the lettering font PDF-ASSEMBLE mints (standards
caption_font, V44) must never be in the default-sans set PDF-LEGIBILITY bans (V5), or every
assembled PDF fails legibility by construction (U10 R8: 25/25 panels failed on DejaVuSans).
Usage: font_pin_check.py [STANDARDS.draft.json] [PDF-LEGIBILITY.md] | --selftest
       font_pin_check.py --glyphs <pdf> [--font <ttf>] [--overlay-ok]  (A-212 glyph coverage of a PDF text layer; strict unless --overlay-ok)
       font_pin_check.py --glyphs-text <file|-> [--font <ttf>] [--strict]  (same, on caption text before render/mint)
Exit 0 consistent, 1 conflict/missing, 2 usage.

A-212 (W2 2026-12-17): a pinned lettering font that lacks a caption character renders it BLANK
(matplotlib fonttype 42 embeds .notdef/empty) while the text layer still extracts it, so every text
check passes on a page a reader cannot read. Coverage = codepoint in the font cmap AND the glyph is
not empty (glyf contours != 0; composite -1 counts). Measured on PatrickHand-Regular.ttf
(sha256 0f173b3e...): U+2192 -> and U+2190 <- are MISSING; U+2264 <= IS covered (lessequal, 2 contours;
A-212's "<= blank" was wrong - rendered U11-ravi-REG4 p1 shows it, small). GLYPH_SUBST is the documented
render-time substitution: a missing char listed there is replaced by its ASCII form by safe_text()
(or drawn as a vector overlay by the renderer, core/pdf/build_unit_pdf.py draw_line) - any other
missing char is a hard fail naming the char. --strict also fails GLYPH_SUBST chars (use on PDFs that
claim ASCII substitution)."""
import json, re, sys, os, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(os.path.dirname(HERE))
DEF_STD = os.path.join(P, "context", "STANDARDS.draft.json")
DEF_LEG = os.path.join(P, "job_types", "pdf", "PDF-LEGIBILITY.md")

def _no_dup_keys(pairs):
    keys = [k for k, _ in pairs]
    if len(set(keys)) != len(keys):
        raise ValueError(f"duplicate JSON key in standards: {sorted({k for k in keys if keys.count(k) > 1})}")
    return dict(pairs)

def _caption_rows(std_path):
    with open(std_path, encoding="utf-8") as fh:
        d = json.load(fh, object_pairs_hook=_no_dup_keys)
    if isinstance(d, list):
        rows = d
    elif isinstance(d, dict):
        rows = [e for g in d.values() if isinstance(g, list) for e in g]
    else:
        raise ValueError("standards top level is not a list or object of row lists")
    # a case/pad variant of the key is the same pin spelled twice, not a second truth
    return [e for e in rows if isinstance(e, dict)
            and isinstance(e.get("key"), str) and e["key"].strip().casefold() == "caption_font"]

def caption_font(std_path):
    v = _caption_rows(std_path)
    if not v: return None
    if len(v) > 1: raise ValueError(f"{len(v)} caption_font rows: exactly one pin may exist")
    val = v[0].get("value")
    if not isinstance(val, str) or not val.strip():
        raise ValueError(f"caption_font value is not a non-empty string: {val!r}")
    return val.strip()

def banned_default(leg_path):
    with open(leg_path, encoding="utf-8") as fh:
        t = fh.read()
    t = re.sub(r"```.*?```", "", t, flags=re.S)  # a fenced example is not the banned set
    ms = re.findall(r"banned_fonts minted containing at least the default-sans set \[([^\]]+)\]", t)
    if not ms: return None
    if len(ms) > 1: raise ValueError(f"{len(ms)} default-sans banned sets: exactly one may exist")
    names = [x.strip().strip("'\"`").strip() for x in ms[0].split(",")]
    if not names or any(not n for n in names):
        raise ValueError("default-sans banned set has an empty entry")
    return names

def check(std_path, leg_path):
    try:
        cf = caption_font(std_path); bd = banned_default(leg_path)
    except (OSError, ValueError) as e:
        return 1, f"REFUSE: unreadable font pin input: {e}"
    if cf is None: return 1, "REFUSE: no standards row with key caption_font (V44)"
    if bd is None: return 1, "REFUSE: PDF-LEGIBILITY default-sans banned set not found"
    if cf.casefold() in {b.casefold() for b in bd}: return 1, f"REFUSE: caption_font {cf} is in LEGIBILITY banned default-sans {bd} — every assembled PDF fails by construction"
    return 0, f"OK caption_font {cf} not in banned {bd}"

GLYPH_SUBST = {"\u2192": "->", "\u2190": "<-"}   # A-212: absent in PatrickHand-Regular; ASCII form at render time

def font_file(std_path=DEF_STD):
    try:
        v = _caption_rows(std_path)
    except (OSError, ValueError):
        return None
    if len(v) != 1: return None
    f = v[0].get("file")
    if not isinstance(f, str) or not f.strip(): return None
    f = f.strip(); f = f[len("plans/"):] if f.startswith("plans/") else f
    return os.path.join(P, f)

def _covered(ttf):
    from fontTools.ttLib import TTFont
    t = TTFont(ttf); cmap = t.getBestCmap() or {}; glyf = t["glyf"] if "glyf" in t else None
    def ok(ch):
        n = cmap.get(ord(ch))
        if n is None: return False
        if glyf is None: return True   # CFF font: cmap presence is the test
        return glyf[n].numberOfContours != 0
    return ok

def missing_glyphs(text, ttf):
    ok = _covered(ttf)
    return sorted({ch for ch in text if not ch.isspace() and ord(ch) >= 32 and not ok(ch)})

def safe_text(s, ttf):
    """Caption text as it must be drawn in the pinned font: GLYPH_SUBST chars the font lacks become
    their ASCII form; any other missing char raises ValueError naming it (never a blank glyph)."""
    ok = _covered(ttf)
    out = "".join(GLYPH_SUBST[ch] if (ch in GLYPH_SUBST and not ok(ch)) else ch for ch in s)
    bad = missing_glyphs(out, ttf)
    if bad: raise ValueError("glyph missing in " + os.path.basename(ttf) + ": " + ", ".join(f"{c!r} U+{ord(c):04X}" for c in bad))
    return out

def glyph_check(text, ttf, strict=False):
    miss = missing_glyphs(text, ttf)
    hard = [c for c in miss if strict or c not in GLYPH_SUBST]
    soft = [c for c in miss if c not in hard]
    name = lambda cs: ", ".join(f"{c!r} U+{ord(c):04X}" for c in cs)
    if hard: return 1, f"REFUSE glyph coverage: {os.path.basename(ttf)} lacks {name(hard)} - renders blank (A-212)"
    if soft: return 0, f"OK glyph coverage with documented substitution {name(soft)} -> {[GLYPH_SUBST[c] for c in soft]} (A-212)"
    return 0, f"OK glyph coverage: every character in {os.path.basename(ttf)}"

def _glyph_cli(a):
    # PDF mode is strict by default: a GLYPH_SUBST char still in the text layer means it was drawn in
    # the pinned font (blank) unless the renderer overlaid a vector form, which pdftotext cannot see;
    # --overlay-ok accepts those chars for a renderer that overlays (build_unit_pdf.py draw_line).
    # Text mode (pre-render / mint) is lenient by default: safe_text() substitutes at render time.
    mode = a[0]
    flag = "--overlay-ok" if mode == "--glyphs" else "--strict"
    rest, ttf, seen_flag = a[1:], None, False
    if len(rest) < 1 or rest[0].startswith("--"):
        print(__doc__); return 2
    src, rest = rest[0], rest[1:]
    while rest:
        if rest[0] == flag and not seen_flag:
            seen_flag = True; rest = rest[1:]
        elif rest[0] == "--font" and ttf is None and len(rest) > 1 and not rest[1].startswith("--"):
            ttf = rest[1]; rest = rest[2:]
        else:
            print(f"usage: unexpected arg {rest[0]}", file=sys.stderr); return 2
    strict = seen_flag if mode == "--glyphs-text" else not seen_flag
    ttf = ttf if ttf is not None else font_file()
    if not ttf or not os.path.exists(ttf): print(f"REFUSE: font file {ttf!r} missing"); return 1
    if mode == "--glyphs":
        import subprocess
        try:
            r = subprocess.run(["pdftotext", "-enc", "UTF-8", src, "-"], capture_output=True, text=True)
        except OSError as e:
            print(f"REFUSE: pdftotext unavailable: {e}"); return 1
        if r.returncode != 0: print(f"REFUSE: pdftotext failed on {src}"); return 1
        text = r.stdout
    else:
        try:
            text = sys.stdin.read() if src == "-" else open(src, encoding="utf-8").read()
        except (OSError, ValueError) as e:
            print(f"REFUSE: unreadable glyph text {src}: {e}"); return 1
    try:
        rc, msg = glyph_check(text, ttf, strict)
    except Exception as e:
        print(f"REFUSE: unreadable font {ttf}: {e}"); return 1
    print(msg); return rc

def selftest_glyphs():
    if not os.path.exists(DEF_STD):
        print("glyph selftest SKIP: sparse checkout, no standards file"); return 0
    ttf = font_file(); ok = 0
    if not ttf or not os.path.exists(ttf): print("glyph selftest REFUSE: no V44 font file"); return 1
    assert glyph_check("score: 72.0 raw: 72.0 label: held ver: v2 scene: S1", ttf)[0] == 0; ok += 1          # plain text passes
    assert glyph_check("label: held\u226479", ttf)[0] == 0; ok += 1                                            # <= covered (A-212 correction)
    rc, m = glyph_check("visuals not stamped \u2192 cap 79", ttf, strict=True); assert rc == 1 and "U+2192" in m, m; ok += 1  # planted -> fails strict, names char
    rc, m = glyph_check("visuals not stamped \u2192 cap 79", ttf); assert rc == 0 and "substitution" in m, m; ok += 1          # -> documented substitution
    rc, m = glyph_check("done \u2603", ttf); assert rc == 1 and "U+2603" in m, m; ok += 1                        # planted undocumented missing char fails
    assert safe_text("not stamped \u2192 cap 79", ttf) == "not stamped -> cap 79"; ok += 1                      # render-time substitution
    try: safe_text("x \u2603", ttf); raise AssertionError("safe_text passed a missing glyph")
    except ValueError as e: assert "U+2603" in str(e); ok += 1
    assert glyph_check("visuals not stamped -> cap 79", ttf, strict=True)[0] == 0; ok += 1                       # substituted text passes strict
    import subprocess
    pdf = os.path.join(P, "job_instances", "PDF-ASSEMBLE-U11-ravi-REG4", "unit-11.pdf")
    if os.path.exists(pdf):   # real planted fail: U11 REG4 p1 carries a blank U+2192 (A-212 finding)
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--glyphs", pdf], capture_output=True, text=True)
        assert r.returncode == 1 and "U+2192" in r.stdout, r.stdout; ok += 1
    else: ok += 1
    print(f"font_pin_check glyph selftest {ok}/9"); return 0

def selftest():
    d = tempfile.mkdtemp(); ok = 0
    leg = os.path.join(d, "L.md"); open(leg, "w").write("x banned_fonts minted containing at least the default-sans set [Helvetica, Helvetica-Bold, DejaVuSans, Arial, LiberationSans] y")
    for val, want in (("DejaVuSans", 1), ("Helvetica", 1), ("PatrickHand-Regular", 0)):
        s = os.path.join(d, "S.json"); json.dump({"visual": [{"id": "V44", "key": "caption_font", "value": val}]}, open(s, "w"))
        rc, _ = check(s, leg); assert rc == want, (val, rc); ok += 1
    s = os.path.join(d, "S0.json"); json.dump({"visual": []}, open(s, "w")); assert check(s, leg)[0] == 1; ok += 1  # missing pin refuses
    open(leg, "w").write("no list"); assert check(os.path.join(d, "S.json"), leg)[0] == 1; ok += 1  # missing banned list refuses
    banned = "banned_fonts minted containing at least the default-sans set [Helvetica, DejaVuSans]"
    def plant(rows, leg_text=banned):
        json.dump({"visual": rows}, open(s, "w")); open(leg, "w").write(leg_text)
        return check(s, leg)[0]
    pin = lambda v: {"key": "caption_font", "value": v}
    assert plant([pin("PatrickHand-Regular"), pin("DejaVuSans")]) == 1; ok += 1  # duplicate pin, good first
    assert plant([pin(" DejaVuSans ")]) == 1; ok += 1                            # padded banned name
    assert plant([pin("dejavusans")]) == 1; ok += 1                              # case variant
    assert plant([pin("DejaVuSans")], "banned_fonts minted containing at least the default-sans set ['Helvetica', 'DejaVuSans']") == 1; ok += 1  # quoted banned list
    assert plant([pin("DejaVuSans")], "```\nbanned_fonts minted containing at least the default-sans set [ComicSans]\n```\n" + banned) == 1; ok += 1  # fenced fake set first
    assert plant([pin("DejaVuSans")], banned + "\n" + banned.replace("Helvetica, ", "")) == 1; ok += 1  # two banned sets
    assert plant([{"key": "caption_font"}]) == 1; ok += 1                        # missing value, no crash
    assert plant([pin(123)]) == 1; ok += 1                                        # numeric value
    open(s, "w").write('{"visual": [{"key": "caption_font", "value": "PatrickHand-Regular", "value": "DejaVuSans"}]}')
    open(leg, "w").write(banned); assert check(s, leg)[0] == 1; ok += 1           # duplicate JSON key
    assert main(["--selftest", "extra"]) == 2; ok += 1                           # CLI exact
    assert main([s, leg, "extra"]) == 2; ok += 1
    assert main(["--glyphs-text", "-", "--bogus"]) == 2; ok += 1
    assert main(["--glyphs-text", "-", "--font"]) == 2; ok += 1
    assert main(["--glyphs", "x.pdf", "--strict"]) == 2; ok += 1                 # flag belongs to other mode
    print(f"font_pin_check selftest {ok}/{ok}"); return 0

def main(a):
    if a == ["--selftest"]: return selftest() or selftest_glyphs()
    if a[:1] in (["--glyphs"], ["--glyphs-text"]): return _glyph_cli(a)
    if len(a) > 2 or any(x.startswith("--") for x in a):
        print(__doc__); return 2
    rc, msg = check(a[0] if a else DEF_STD, a[1] if len(a) > 1 else DEF_LEG); print(msg); return rc

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
