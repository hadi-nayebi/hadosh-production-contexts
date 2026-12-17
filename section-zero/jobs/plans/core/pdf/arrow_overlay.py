#!/usr/bin/env python3
"""arrow_overlay.py — draw a counted arrow fan as recorded vector geometry over a panel plate.

Why (A-209, 2026-12-17): an image generator cannot place an exact count. Approved Section
Zero arrow panels (U5 v7 p7/p8/p11) show exactly 13 rendered arrowheads from one origin;
generated plates drew 15/16/17/20. So the counted element is drawn deterministically here,
recorded in an overlay JSON beside the panel, and its count is checked by code from that
record, never by eye.

Video-agnostic: the count comes from a standards file key (e.g. rig_arrow_count in the
video's STANDARDS json), origin/camera/length from a per-panel spec. Nothing here names a
video, unit or colour scheme beyond a generic palette the spec may override.

Arrows are 3D direction vectors from one origin, projected through a pitched camera with
foreshortening, depth-sorted, shaded cone heads (standard V2: real 3D geometry, no flat fan).

Commands
  draw  --plate P --spec S --standards J --count-key K --out IMG --record REC
  check --record REC [--image IMG] [--plate P] --standards J --count-key K
  --selftest
Exit 0 ok, 2 refused (reason printed).
"""
import argparse, hashlib, json, math, os, sys, tempfile

from PIL import Image, ImageDraw, ImageFilter

TOOL = "plans/core/pdf/arrow_overlay.py"
VERSION = 1
SS = 2  # supersampling factor (deterministic)
PALETTE = ["#f2f2f2", "#ff8fb1", "#6fe3e0", "#b9a3ff", "#7fb6ff", "#ffb35c", "#ffe27a",
           "#a8e66b", "#ff9a6b", "#d59cf5", "#5fd6c2", "#9fc4ff", "#ffc9a3"]


class Refuse(Exception):
    pass


def sha256f(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def std_value(standards, key):
    d = json.load(open(standards))
    rows = []
    if isinstance(d, dict):
        for v in d.values():
            if isinstance(v, list):
                rows += [r for r in v if isinstance(r, dict)]
    elif isinstance(d, list):
        rows = [r for r in d if isinstance(r, dict)]
    hits = [r for r in rows if r.get("key") == key]
    if len(hits) != 1:
        raise Refuse(f"standard key {key!r}: {len(hits)} rows in {standards} (need exactly 1)")
    v = hits[0].get("value")
    if not isinstance(v, int) or v < 1:
        raise Refuse(f"standard key {key!r} value {v!r} is not a positive integer")
    return hits[0].get("id", ""), v


def default_dirs(n, zmin=0.12):
    """n deterministic unit directions spread over the upper hemisphere (golden angle)."""
    out, ga = [], math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = zmin + (1 - zmin) * (i + 0.5) / n * 0.85
        r = math.sqrt(max(0.0, 1 - z * z))
        a = i * ga
        out.append([round(r * math.cos(a), 6), round(r * math.sin(a), 6), round(z, 6)])
    return out


def norm(v):
    m = math.sqrt(sum(c * c for c in v))
    if m == 0:
        raise Refuse("zero-length direction")
    return [c / m for c in v]


def project(o, d, L, pitch):
    """world: x right, y away from camera on the floor, z up; camera pitched down by `pitch`."""
    cp, sp = math.cos(pitch), math.sin(pitch)
    sx = o[0] + L * d[0]
    sy = o[1] - L * (d[2] * cp + d[1] * sp)
    depth = d[1] * cp - d[2] * sp  # larger = farther
    return sx, sy, depth


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def shade(rgb, f):
    return tuple(max(0, min(255, int(c * f))) for c in rgb)


def build_record(spec, count, std_id, key, standards):
    origin = spec.get("origin")
    if not (isinstance(origin, list) and len(origin) == 2):
        raise Refuse("spec.origin must be [x, y] in plate pixels")
    pitch_deg = float(spec.get("pitch_deg", 25))
    L = float(spec.get("length_px", 300))
    dirs = spec.get("directions") or default_dirs(count)
    if len(dirs) != count:
        raise Refuse(f"spec gives {len(dirs)} directions; standard {key}={count}")
    cols = spec.get("colors") or PALETTE
    arrows = []
    for i, d in enumerate(dirs):
        d = norm(d)
        tx, ty, dep = project(origin, d, L, math.radians(pitch_deg))
        arrows.append({"i": i, "dir": [round(c, 6) for c in d], "tail_px": list(origin),
                       "tip_px": [round(tx, 2), round(ty, 2)], "depth": round(dep, 6),
                       "color": cols[i % len(cols)]})
    return {"tool": TOOL, "tool_version": VERSION, "element": spec.get("element", "arrow"),
            "standard": {"file": standards, "file_sha256": sha256f(standards), "id": std_id,
                         "key": key, "value": count},
            "origin_px": list(origin), "pitch_deg": pitch_deg, "length_px": L,
            "shaft_px": float(spec.get("shaft_px", 5)), "head_px": float(spec.get("head_px", 30)),
            "glow": bool(spec.get("glow", True)), "count": len(arrows), "arrows": arrows}


def render(plate_path, rec):
    base = Image.open(plate_path).convert("RGB")
    W, H = base.size
    layer = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    dr = ImageDraw.Draw(layer)
    ox, oy = rec["origin_px"]
    for a in sorted(rec["arrows"], key=lambda a: -a["depth"]):  # far first
        rgb = hex2rgb(a["color"])
        tx, ty = a["tip_px"]
        persp = 1.0 - 0.35 * a["depth"]  # nearer = thicker
        shaft = max(1.0, rec["shaft_px"] * persp) * SS
        head = rec["head_px"] * persp * SS
        dx, dy = tx - ox, ty - oy
        m = math.hypot(dx, dy) or 1.0
        ux, uy = dx / m, dy / m
        px, py = -uy, ux
        hl = min(head, m * SS * 0.45)
        bx, by = tx * SS - ux * hl, ty * SS - uy * hl
        dr.line([(ox * SS, oy * SS), (bx, by)], fill=rgb + (235,), width=int(round(shaft)))
        hw = hl * 0.42
        tip = (tx * SS, ty * SS)
        left = (bx + px * hw, by + py * hw)
        right = (bx - px * hw, by - py * hw)
        mid = (bx, by)
        dr.polygon([tip, left, mid], fill=shade(rgb, 1.08) + (255,))
        dr.polygon([tip, mid, right], fill=shade(rgb, 0.72) + (255,))
    layer = layer.resize((W, H), Image.LANCZOS)
    if rec.get("glow"):
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for r, al in ((26, 60), (14, 120), (6, 230)):
            gd.ellipse([ox - r, oy - r, ox + r, oy + r], fill=(255, 250, 235, al))
        layer = Image.alpha_composite(layer, g.filter(ImageFilter.GaussianBlur(4)))
    out = Image.alpha_composite(base.convert("RGBA"), layer).convert("RGB")
    return out


def save_png(img, path):
    img.save(path, format="PNG", optimize=False, compress_level=6)


def cmd_draw(plate, spec_path, standards, key, out, record):
    std_id, count = std_value(standards, key)
    spec = json.load(open(spec_path))
    rec = build_record(spec, count, std_id, key, standards)
    rec["plate"] = {"path": plate, "sha256": sha256f(plate)}
    img = render(plate, rec)
    save_png(img, out)
    rec["image"] = {"path": out, "sha256": sha256f(out)}
    with open(record, "w") as f:
        json.dump(rec, f, indent=1)
        f.write("\n")
    return rec


def cmd_check(record, standards, key, image=None, plate=None, rerender=True):
    rec = json.load(open(record))
    std_id, want = std_value(standards, key)
    errs = []
    n = len(rec.get("arrows", []))
    if n != want:
        errs.append(f"arrow count {n} != standard {key}={want}")
    if rec.get("count") != n:
        errs.append(f"record count field {rec.get('count')} != arrows listed {n}")
    o = rec.get("origin_px")
    for a in rec.get("arrows", []):
        if a.get("tail_px") != o:
            errs.append(f"arrow {a.get('i')} does not start at the single origin {o}")
        d = a.get("dir", [0, 0, 0])
        if abs(math.sqrt(sum(c * c for c in d)) - 1) > 1e-3:
            errs.append(f"arrow {a.get('i')} direction not unit")
    ds = [a.get("dir") for a in rec.get("arrows", [])]
    for i in range(len(ds)):
        for j in range(i + 1, len(ds)):
            dot = max(-1, min(1, sum(x * y for x, y in zip(ds[i], ds[j]))))
            if math.degrees(math.acos(dot)) < 5:
                errs.append(f"arrows {i},{j} coincide (<5 deg): count would read wrong")
    plate = plate or rec.get("plate", {}).get("path")
    image = image or rec.get("image", {}).get("path")
    if not plate or not os.path.exists(plate):
        errs.append(f"plate missing: {plate}")
    elif sha256f(plate) != rec.get("plate", {}).get("sha256"):
        errs.append("plate sha256 differs from record")
    if not image or not os.path.exists(image):
        errs.append(f"image missing: {image}")
    elif sha256f(image) != rec.get("image", {}).get("sha256"):
        errs.append("image sha256 differs from record (image edited after overlay)")
    if rerender and not errs:
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "r.png")
            save_png(render(plate, rec), p)
            if sha256f(p) != rec["image"]["sha256"]:
                errs.append("re-render from plate+record differs from image: overlay not what the record says")
    if errs:
        raise Refuse("; ".join(errs))
    return n


def selftest():
    ok = fail = 0

    def t(name, fn, expect_ok):
        nonlocal ok, fail
        try:
            fn()
            good = expect_ok
        except Refuse as e:
            good = not expect_ok
            name += f" [refused: {str(e)[:90]}]"
        print(("PASS " if good else "FAIL ") + name)
        ok += good
        fail += not good

    with tempfile.TemporaryDirectory() as td:
        J = lambda n: os.path.join(td, n)
        Image.new("RGB", (640, 360), (12, 12, 16)).save(J("plate.png"))
        stds = lambda v: json.dump({"visual": [{"id": "VX", "key": "rig_arrow_count", "value": v}]},
                                   open(J(f"std{v}.json"), "w"))
        for v in (12, 13, 14):
            stds(v)
        json.dump({"origin": [320, 280], "length_px": 120}, open(J("spec.json"), "w"))
        S13 = J("std13.json")

        def draw13():
            cmd_draw(J("plate.png"), J("spec.json"), S13, "rig_arrow_count", J("o.png"), J("o.json"))
            cmd_check(J("o.json"), S13, "rig_arrow_count")
        t("13 drawn, 13 standard -> pass", draw13, True)

        def deterministic():
            a = sha256f(J("o.png"))
            cmd_draw(J("plate.png"), J("spec.json"), S13, "rig_arrow_count", J("o2.png"), J("o2.json"))
            if sha256f(J("o2.png")) != a:
                raise Refuse("non-deterministic render")
        t("same plate+spec -> byte-identical image", deterministic, True)

        def planted(n):
            def f():
                rec = json.load(open(J("o.json")))
                if n < 13:
                    rec["arrows"] = rec["arrows"][:n]
                else:
                    extra = dict(rec["arrows"][0]); extra["i"] = 13
                    extra["dir"] = [0.0, 0.0, 1.0]
                    rec["arrows"].append(extra)
                rec["count"] = n
                json.dump(rec, open(J(f"p{n}.json"), "w"))
                cmd_check(J(f"p{n}.json"), S13, "rig_arrow_count", rerender=False)
            return f
        t("planted 12 arrows vs standard 13 -> refused", planted(12), False)
        t("planted 14 arrows vs standard 13 -> refused", planted(14), False)

        def spec_mismatch():
            json.dump({"origin": [320, 280], "directions": default_dirs(12)}, open(J("s12.json"), "w"))
            cmd_draw(J("plate.png"), J("s12.json"), S13, "rig_arrow_count", J("x.png"), J("x.json"))
        t("spec with 12 directions under standard 13 -> refused at draw", spec_mismatch, False)

        def std12():
            cmd_check(J("o.json"), J("std12.json"), "rig_arrow_count")
        t("13-arrow record vs standard 12 -> refused", std12, False)

        def two_origins():
            rec = json.load(open(J("o.json")))
            rec["arrows"][3]["tail_px"] = [100, 100]
            json.dump(rec, open(J("t.json"), "w"))
            cmd_check(J("t.json"), S13, "rig_arrow_count", rerender=False)
        t("arrow from a second origin -> refused", two_origins, False)

        def tampered():
            im = Image.open(J("o.png")).convert("RGB")
            ImageDraw.Draw(im).line([(10, 10), (200, 50)], fill=(255, 0, 0), width=4)
            im.save(J("tam.png"))
            cmd_check(J("o.json"), S13, "rig_arrow_count", image=J("tam.png"))
        t("extra arrow painted on image after overlay -> refused", tampered, False)

        def missing_key():
            json.dump({"visual": []}, open(J("empty.json"), "w"))
            cmd_check(J("o.json"), J("empty.json"), "rig_arrow_count")
        t("standard key absent -> refused", missing_key, False)

        def coincide():
            rec = json.load(open(J("o.json")))
            rec["arrows"][1]["dir"] = rec["arrows"][0]["dir"]
            json.dump(rec, open(J("c.json"), "w"))
            cmd_check(J("c.json"), S13, "rig_arrow_count", rerender=False)
        t("two arrows on the same direction -> refused", coincide, False)

    print(f"selftest {ok}/{ok + fail}")
    return 0 if fail == 0 else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", choices=["draw", "check"])
    ap.add_argument("--plate"); ap.add_argument("--spec"); ap.add_argument("--standards")
    ap.add_argument("--count-key", default="rig_arrow_count")
    ap.add_argument("--out"); ap.add_argument("--record"); ap.add_argument("--image")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    try:
        if a.cmd == "draw":
            rec = cmd_draw(a.plate, a.spec, a.standards, a.count_key, a.out, a.record)
            print(f"OK drew {rec['count']} arrows ({rec['standard']['id']} {a.count_key}={rec['standard']['value']}) -> {a.out}")
        elif a.cmd == "check":
            n = cmd_check(a.record, a.standards, a.count_key, image=a.image, plate=a.plate)
            print(f"OK {n} arrows from one origin = standard {a.count_key}; image re-renders from plate+record")
        else:
            ap.error("need draw|check|--selftest")
    except Refuse as e:
        print("REFUSED: " + str(e))
        sys.exit(2)


if __name__ == "__main__":
    main()
