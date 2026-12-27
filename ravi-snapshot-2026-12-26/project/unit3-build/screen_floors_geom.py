"""U3-SCREEN-FLOORS geometry source: local vertex / curve-centreline geometry of the
objects the screen-floor check measures, read from the .blend SDNA in plain Python
(no Blender), with the same reader the accepted Unit 3 dump uses (sdna_u3.Reader on
unit2-build/blendread.Blend). Never writes a .blend; zstd files are decompressed to a
scratch copy under the caller's scratch dir.

Why a new reader and not geom-v6.json: geom-v6 / sdna-v6 store only the mesh bbox, and
Unit 2 has no geometry dump at all. A bbox cannot say which end of a cone is the apex
or which vertex of a flat head is the tip, and curves (Unit 2 name-tag threads, Unit 3
lamp rays) have no mesh. So the check's geometry comes from the vertices themselves.

Output per object (LOCAL space, object data before modifiers):
  mesh:  {"code": "ME", "mesh": name, "verts": [[x, y, z], ...], "modifiers": [...]}
  curve: {"code": "CU", "bevel_depth": ext2, "splines": [{"type": "POLY"|"BEZIER"|"NURBS",
          "cyclic": bool, "points": [[x, y, z], ...]}]}
         BEZIER splines are sampled on the cubic (resolu segments per span, Blender's
         default 12 if 0); POLY / NURBS give the control points (NURBS: control polygon,
         a named approximation -- none of the measured curves is NURBS, the census says).

Run: python3 screen_floors_geom.py <in.blend> <out.json> NAME [NAME ...]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sdna_u3 as S  # noqa: E402

NURB_TYPES = {0: "POLY", 1: "BEZIER", 4: "NURBS"}
CU_CYCLIC = 1


class GeomError(ValueError):
    pass


def _bezier(p0, h0, h1, p1, n):
    out = []
    for i in range(n):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append([a * p0[k] + b * h0[k] + c * h1[k] + d * p1[k] for k in range(3)])
    return out


def _curve(R, cu, label):
    B = R.B
    bevel = R.scalar(cu, "Curve", "ext2", "f")
    resolu_cu = R.scalar(cu, "Curve", "resolu", "h")
    splines = []
    for nu in R.listbase(cu, "Curve", "nurb", "Nurb"):
        t = R.scalar(nu, "Nurb", "type", "h")
        if t not in NURB_TYPES:
            raise GeomError(f"{label}: unknown Nurb type {t}")
        n = R.scalar(nu, "Nurb", "pntsu", "i")
        cyc = bool(R.scalar(nu, "Nurb", "flagu", "h") & CU_CYCLIC)
        res = R.scalar(nu, "Nurb", "resolu", "h") or resolu_cu or 12
        if n <= 0:
            raise GeomError(f"{label}: spline with {n} points")
        if NURB_TYPES[t] == "BEZIER":
            base = R.data(R.ptr_at(nu, "Nurb", "bezt"))
            if base is None:
                raise GeomError(f"{label}: BEZIER spline without bezt data")
            sz = B.tlen[B.types.index("BezTriple")]
            k = [B.rd(base + i * sz, "9f") for i in range(n)]
            knots = [(v[0:3], v[3:6], v[6:9]) for v in k]   # left handle, knot, right handle
            pts = []
            spans = n if cyc else n - 1
            for i in range(spans):
                a, b = knots[i], knots[(i + 1) % n]
                pts += _bezier(a[1], a[2], b[0], b[1], res)
            if not cyc:
                pts.append(list(knots[-1][1]))
        else:
            base = R.data(R.ptr_at(nu, "Nurb", "bp"))
            if base is None:
                raise GeomError(f"{label}: {NURB_TYPES[t]} spline without bp data")
            sz = B.tlen[B.types.index("BPoint")]
            pts = [list(B.rd(base + i * sz, "4f")[:3]) for i in range(n)]
        splines.append({"type": NURB_TYPES[t], "cyclic": cyc, "points": pts})
    if not splines:
        raise GeomError(f"{label}: curve has no splines")
    return {"code": "CU", "bevel_depth": bevel, "splines": splines}


def extract(path, scratch_dir, names):
    B = S.open_blend(path, scratch_dir)
    R = S.Reader(B)
    objs = S.objects(R)
    out = {}
    for nm in names:
        o = objs.get(nm)
        if o is None:
            raise GeomError(f"object {nm!r} not in {path}")
        if o["data_code"] == "ID":
            raise GeomError(f"object {nm!r} in {path} is a linked placeholder (data in "
                            f"its library file): read the library instead")
        blk = next(b for b in B.blocks if b["code"] == b"OB\0\0" and R.name(b["data"]) == nm)
        p = R.ptr_at(blk["data"], "Object", "data")
        code = R.code(p)
        if code == "ME":
            me = R.data(p)
            try:
                verts = [list(v) for v in S.positions(R, me, nm)]
            except S.ExtractError as exc:
                # e.g. a GN screen-dash line: geometry is generated, base mesh has no
                # position layer. Named refusal (gate rc 2), never a traceback.
                raise GeomError(str(exc)) from exc
            if not verts:
                raise GeomError(f"object {nm!r} in {path}: mesh {o['data']!r} has no vertices "
                                f"(empty geometry is refused by name, never judged as a zero-size card)")
            out[nm] = {"code": "ME", "mesh": o["data"], "verts": verts,
                       "modifiers": o["modifiers"]}
        elif code == "CU":
            out[nm] = dict(_curve(R, R.data(p), nm), modifiers=o["modifiers"])
        else:
            raise GeomError(f"object {nm!r} data is {code!r}: neither mesh nor curve")
    return out


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 2
    scratch = os.path.join(os.path.dirname(os.path.abspath(argv[2])), "scratch")
    data = extract(argv[1], scratch, argv[3:])
    with open(argv[2], "w") as fh:
        json.dump({"source": os.path.abspath(argv[1]), "objects": data}, fh)
    print(f"wrote {len(data)} objects to {argv[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
