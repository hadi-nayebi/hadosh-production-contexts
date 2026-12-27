#!/usr/bin/env python3
"""Unit 4 label audit vs style B (read-only prep).

Census: every FONT key in unit4-build/dump v3 (evaluated, incl.
instance duplicates #2). Body/font/size/material from dump-v3.json
source object (suffix #n stripped, refusal if missing). Drawn =
pres>0 and max world basis norm > 1e-3 (story-order definition).
Cap px per drawn frame: project origin and origin + local-Y *
data.size * CAP_RATIO[font] through dump camera; settled = median over drawn frames (max explodes in the end camera
rush; max reported beside it). Colour: source material diffuse
(linear -> sRGB hex); col.f32 is object colour, white, not judged.
Roles (anchored name+body): axis / boat / readout judged vs style B
(kit/style.py LABEL_ROLES, Hadi Dec 23 16:30); prop lettering,
signs and titles named OTHER with reason, not role-judged. Extent
(named unjudged): dump stores no text geometry; G7 in GEN build.
  audit.py --known-bad  planted lowercase axis + 12 px boat flagged,
                        style-B reference rows pass, same judge()
  audit.py --u4         census + labels.csv
"""
import argparse, csv, json, math, os, re, sys
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "kit"))
import style as kit_style
W, H = 1280.0, 720.0
CAP_RATIO = {"Oswald Bold": 0.484, "Lora Bold": 0.479,
             "DM Mono Regular": 0.566}   # kit/labels.py measured
BOATS = {"canoe","carrack","coracle","cutter","galleon","houseboat",
         "hovercraft","kayak","longship","runabout","speedboat",
         "trireme","yacht"}
AXIS_WORDS = {"SIZE","SPEED","HISTORY","EARLIER","RECENT","SMALLER",
              "BIGGER","LATER"}
FLOOR = {"axis": 16.0, "boat": 18.0, "readout": 24.0}
TARGET = {"axis": 16.0, "boat": 20.0, "readout": 24.0}

def classify(name, body, font):
    base = re.sub(r"#\d+$", "", name)
    if re.match(r"^Ink \| [A-Za-z]+(\.\d+)?$", base) and body in AXIS_WORDS:
        return "axis", ""
    if body in BOATS and font == "Lora Bold" and \
       re.match(r"^(Ink|Clear plate \| Ink) \| [A-Z]+(\.\d+)?$", base):
        return "boat", ""
    if re.match(r"^Ink \| ", base) and font in ("DM Mono Regular",
                                               "Oswald Bold"):
        return "readout", ""
    if base.startswith("Print |"):
        return "other", "keyboard prop lettering"
    if "LANGUAGE MODELS" in base:
        return "other", "permanent workshop sign"
    return "other", "title/sign/prop lettering, no style-B role"

def srgb_hex(rgba):
    out = []
    for c in rgba[:3]:
        c = min(max(float(c), 0.0), 1.0)
        s = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1/2.4) - 0.055
        out.append(round(255 * s))
    return "#%02X%02X%02X" % tuple(out)

def luminance(hexcol):
    rgb = [int(hexcol[i:i+2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
           for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

def judge(role, body, font, cap_px, hexcol):
    """Style-B verdict for one label row. Returns (verdict, reasons)."""
    if role == "other":
        return "OTHER", []
    bad = []
    want_font = {"axis": "Oswald Bold", "boat": "Lora Bold",
                 "readout": None}[role]
    if want_font and font != want_font:
        bad.append("font %s != %s" % (font, want_font))
    if role == "axis" and body != body.upper():
        bad.append("axis body not CAPITALS: %r" % body)
    if role == "boat" and body != body.lower():
        bad.append("boat body not lowercase: %r" % body)
    if cap_px is None:
        bad.append("cap px unjudged (no measured CAP_RATIO)")
    elif cap_px < FLOOR[role]:
        bad.append("settled cap %.1f px < floor %.0f" % (cap_px,
                                                         FLOOR[role]))
    lum = luminance(hexcol)
    if role == "boat" and lum > 0.05:
        bad.append("boat text not dark ink: %s lum %.3f" % (hexcol, lum))
    if role == "axis" and lum < 0.5:
        bad.append("axis text not PAPER on reserved pill: %s" % hexcol)
    return ("FAIL" if bad else "PASS"), bad

def known_bad():
    rows = [
        ("planted lowercase axis", "axis", "speed", "Oswald Bold",
         16.0, kit_style.PAPER, "FAIL"),
        ("planted 12 px boat", "boat", "canoe", "Lora Bold",
         12.0, kit_style.LABEL_INK, "FAIL"),
        ("reference axis SPEED", "axis", "SPEED", "Oswald Bold",
         float(kit_style.LABEL_ROLES["axis"]["cap_px"]),
         kit_style.PAPER, "PASS"),
        ("reference boat canoe", "boat", "canoe", "Lora Bold",
         float(kit_style.LABEL_ROLES["focus_boat"]["cap_px"]),
         kit_style.LABEL_INK, "PASS"),
        ("reference readout", "readout", "6", "DM Mono Regular",
         24.0, kit_style.PAPER, "PASS"),
        ("planted CAPS boat", "boat", "CANOE", "Lora Bold",
         20.0, kit_style.LABEL_INK, "FAIL"),
        ("planted pale boat ink", "boat", "canoe", "Lora Bold",
         20.0, "#F5E7C9", "FAIL"),
    ]
    ok = True
    for label, role, body, font, cap, hexcol, want in rows:
        verdict, bad = judge(role, body, font, cap, hexcol)
        print("%s: %s (want %s) %s" % (label, verdict, want,
                                       "; ".join(bad)))
        ok &= verdict == want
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
    materials = dumpv3["materials"]
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dump, "v3.mw.f32"), dtype="<f4",
                   mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dump, "v3.pres.u8"), dtype="u1",
                     mode="r").reshape(nf, nk)
    col = np.memmap(os.path.join(dump, "v3.col.f32"), dtype="<f4",
                    mode="r").reshape(nf, nk, 4)
    ch = np.memmap(os.path.join(dump, "v3.ch.f32"), dtype="<f4",
                   mode="r").reshape(tuple(meta["shapes"]["ch.f32"]))
    keys, chans = meta["keys"], meta["channels"]
    cam = np.asarray(mw[:, keys.index(meta["camera_key_exact"])],
                     dtype=np.float64)
    cam4 = np.concatenate([cam, np.tile([0, 0, 0, 1.0], (nf, 1, 1))],
                          axis=1)
    cam_inv = np.linalg.inv(cam4)
    lens = np.asarray(ch[:, chans.index("camera|lens")], dtype=float)
    sensor = np.asarray(ch[:, chans.index("camera|sensor_width")],
                        dtype=float)
    if (np.asarray(ch[:, chans.index("camera|shift_x")]) != 0).any() or \
       (np.asarray(ch[:, chans.index("camera|shift_y")]) != 0).any():
        raise SystemExit("REFUSED by name: nonzero camera shift")
    story = {r["object"]: r for r in csv.DictReader(open(os.path.join(
        PROJ, "work/u4-story-order-audit/table.csv")))}
    font_keys = [k for k in keys if meta["types"][k] == "FONT"]
    rows = []
    for name in font_keys:
        i = keys.index(name)
        base = re.sub(r"#\d+$", "", name)
        if base not in src or src[base]["type"] != "FONT":
            raise SystemExit("REFUSED by name: no FONT source for %s"
                             % name)
        o = src[base]
        body, font = o["data"]["body"], o["data"]["font"]
        role, why = classify(name, body, font)
        m = np.asarray(mw[:, i], dtype=np.float64)
        smax = np.linalg.norm(m[:, :, :3], axis=2).max(axis=1)
        drawn = np.where((np.asarray(pres[:, i]) > 0) & (smax > 1e-3))[0]
        cap_settled = cap_median = None
        settled_frame = None
        hexcol = ""
        if len(drawn) and font in CAP_RATIO:
            up = m[drawn, :, 1] * (o["data"]["size"] * CAP_RATIO[font])
            org = m[drawn, :, 3]
            def proj(p):
                rel = np.einsum("fij,fj->fi", cam_inv[drawn, :3, :3], p) \
                    + cam_inv[drawn, :3, 3]
                depth = -rel[:, 2]
                fpx = lens[drawn] / sensor[drawn] * W
                with np.errstate(divide="ignore", invalid="ignore"):
                    px = np.stack([W/2 + fpx * rel[:, 0] / depth,
                                   H/2 - fpx * rel[:, 1] / depth], axis=1)
                return px, depth
            px0, d0 = proj(org)
            px1, d1 = proj(org + up)
            cap = np.linalg.norm(px1 - px0, axis=1)
            cap[(d0 <= 0.1) | (d1 <= 0.1) | ~np.isfinite(cap)] = np.nan
            if np.isfinite(cap).any():
                cap_settled = float(np.nanmedian(cap))
                cap_median = float(np.nanmax(cap))
                settled_frame = int(drawn[int(np.nanargmax(cap))]) + 1
        mat = materials.get(o["materials"][0]) if o["materials"] else None
        if mat:
            hexcol = srgb_hex(mat["diffuse"])
        if len(drawn):
            verdict, bad = judge(role, body, font, cap_settled,
                                 hexcol or "#000000")
        else:
            verdict, bad = "NEVER-DRAWN", []
        srow = story.get(name, {})
        rows.append(dict(
            object=name, body=body, font=font, role=role,
            role_reason=why, drawn_span=spans([int(f) + 1
                                               for f in drawn]),
            drawn_frames=len(drawn),
            intro_beat=srow.get("beat", "not in story table"),
            cap_px_settled="" if cap_settled is None
            else round(cap_settled, 2),
            cap_px_max="" if cap_median is None
            else round(cap_median, 1),
            settled_frame=settled_frame or "",
            colour_srgb=hexcol, material=";".join(o["materials"]),
            verdict=verdict, reasons="; ".join(bad)))
    with open(out_csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    from collections import Counter
    print("FONT keys", len(font_keys), "rows", len(rows),
          "difference", len(font_keys) - len(rows))
    print("roles", dict(Counter(r["role"] for r in rows)))
    print("verdicts", dict(Counter(r["verdict"] for r in rows)))
    for r in rows:
        if r["verdict"] == "FAIL":
            print("FAIL", r["object"], r["role"], repr(r["body"]),
                  r["cap_px_settled"], r["colour_srgb"], r["reasons"])
    print("csv", out_csv)
    return 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    ap.add_argument("--csv", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "labels.csv"))
    a = ap.parse_args()
    sys.exit(known_bad() if a.known_bad else u4(a.csv))
