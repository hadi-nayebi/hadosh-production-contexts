#!/usr/bin/env python3
"""Generic palette/line-weight check (VISUAL_GRAMMAR_STANDARD.md, Hadi 2026-12-14 14:26 item 3).

Reads a palette JSON, no episode names:
  {"concept_radius": r,
   "axis": {"color": [R,G,B], "radius": x},
   "grid": {"color": [R,G,B], "radius": x},
   "concepts": [{"name": "...", "color": [R,G,B]}, ...]}
Colours are 0-1 sRGB triples. Rules: radius ratios concept:axis:grid =
1 : 0.4 : 0.12 (+-15%); axis/grid HSV saturation <= 0.2; concept saturation
>= 0.45; pairwise CIE76 deltaE >= 20 between axis, grid and every concept.
Prints the measured ratios/saturations/min deltaE; exit 0 pass, 1 fail.
Usage: palette_check.py <palette.json> | --test (planted bad palette must fail)
"""
import colorsys, json, math, sys

def lab(rgb):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in rgb)
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    fx, fy, fz = f(x), f(y), f(z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))

def delta_e(a, b):
    la, lb = lab(a), lab(b)
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(la, lb)))

def sat(rgb):
    return colorsys.rgb_to_hsv(*rgb)[1]

def check(pal):
    fails, lines = [], []
    r = pal["concept_radius"]
    for name, want in (("axis", 0.4), ("grid", 0.12)):
        ratio = pal[name]["radius"] / r
        lines.append(f"{name} radius ratio {ratio:.3f} (want {want} +-15%)")
        if abs(ratio - want) > 0.15 * want:
            fails.append(f"{name} ratio {ratio:.3f} outside {want}+-15%")
        s = sat(pal[name]["color"])
        lines.append(f"{name} saturation {s:.3f} (want <=0.2)")
        if s > 0.2:
            fails.append(f"{name} saturation {s:.3f} > 0.2")
    named = [("axis", pal["axis"]["color"]), ("grid", pal["grid"]["color"])] + \
            [(c["name"], c["color"]) for c in pal["concepts"]]
    for name, col in named[2:]:
        s = sat(col)
        if s < 0.45:
            fails.append(f"concept {name} saturation {s:.3f} < 0.45")
    lines.append("concept saturation min %.3f (want >=0.45)" %
                 min(sat(c["color"]) for c in pal["concepts"]))
    worst = None
    for i, (na, ca) in enumerate(named):
        for nb, cb in named[i + 1:]:
            if na not in ("axis", "grid") and nb not in ("axis", "grid"):
                continue  # rule: axis/grid vs each other and every concept
            d = delta_e(ca, cb)
            if worst is None or d < worst[0]:
                worst = (d, na, nb)
            if d < 20:
                fails.append(f"deltaE {na}/{nb} {d:.1f} < 20")
    lines.append(f"min deltaE axis/grid-vs-concept {worst[0]:.1f} ({worst[1]}/{worst[2]}, want >=20)")
    return lines, fails

def main(argv):
    if argv == ["--test"]:
        bad = {"concept_radius": 0.03,
               "axis": {"color": [0.75, 0.8, 0.9], "radius": 0.03},
               "grid": {"color": [0.35, 0.37, 0.42], "radius": 0.0035},
               "concepts": [{"name": "pale", "color": [0.95, 0.95, 0.6]},
                            {"name": "axis-twin", "color": [0.72, 0.79, 0.9]}]}
        _, fails = check(bad)
        print("planted bad palette fails:", "; ".join(fails))
        ok = len(fails) >= 3
        print("TEST PASS" if ok else "TEST FAIL")
        return 0 if ok else 1
    if len(argv) != 1:
        print(__doc__); return 2
    pal = json.load(open(argv[0]))
    lines, fails = check(pal)
    print("\n".join(lines))
    for f in fails:
        print("FAIL", f)
    print("PALETTE PASS" if not fails else "PALETTE FAIL")
    return 0 if not fails else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
