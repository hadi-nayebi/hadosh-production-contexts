#!/usr/bin/env python3
"""Reviewer census for REV-U4-CURVE-INTEGRITY-AUDIT: independent recount."""
import collections, csv, importlib.util, json, os, sys
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
spec = importlib.util.spec_from_file_location(
    "audit", f"{PROJ}/work/u4-curve-integrity-audit/audit.py")
audit = importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)

for label, path in (("u4", "unit4-build/dump/dump-v3.json"),
                    ("u3ref", "unit3-build/dump/dump-v9.json")):
    d = json.load(open(f"{PROJ}/{path}"))
    allkinds = collections.Counter(
        o["data"]["kind"] for o in d["objects"] if isinstance(o.get("data"), dict))
    print(label, "object_data_kinds", dict(sorted(allkinds.items())))
    blocks, refs = {}, collections.defaultdict(list)
    for o in d["objects"]:
        data = o.get("data")
        if isinstance(data, dict) and data.get("kind") in ("CURVE", "FONT"):
            blocks[(data["kind"], data["name"])] = data
            refs[(data["kind"], data["name"])].append(o["name"])
    print(label, "distinct", len(blocks),
          "kinds", dict(collections.Counter(k for k, _ in blocks)),
          "counts_curves", d["counts"]["curves"],
          "refs_sum", sum(len(v) for v in refs.values()),
          "shared", sum(1 for v in refs.values() if len(v) > 1),
          "users_ne_refs", sum(1 for k, v in blocks.items()
                               if v["users"] != len(refs[k])),
          "lib_not_local", sum(1 for v in blocks.values() if v["lib"] != "local"),
          "anim_present", sum(1 for v in blocks.values() if v["anim"] is not None))
    for kind in ("CURVE", "FONT"):
        rr = [v for (k, _), v in blocks.items() if k == kind]
        print(label, kind, "keys_union", sorted(set().union(*(set(r) for r in rr))),
              "keysets", len({frozenset(r) for r in rr}))
    dims = collections.Counter(v["dims"] for (k, _), v in blocks.items() if k == "CURVE")
    align = collections.Counter(v["align_x"] for (k, _), v in blocks.items() if k == "FONT")
    print(label, "dims", dict(dims), "dims_outside", sum(n for k, n in dims.items() if k not in ("2D", "3D")),
          "align", dict(align), "align_outside", sum(n for k, n in align.items() if k not in audit.ALIGN),
          "kind_outside", sum(n for k, n in allkinds.items()
                              if k not in ("CURVE", "FONT")
                              and any(s in k.lower() for s in ("curve", "font", "text", "spline"))))
    print(label, "curve_bevel_distinct", len({v["bevel_depth"] for (k, _), v in blocks.items() if k == "CURVE"}),
          "font_bevel_distinct", len({v["bevel_depth"] for (k, _), v in blocks.items() if k == "FONT"}),
          "bevel_factor", dict(collections.Counter(tuple(v["bevel_factor"]) for (k, _), v in blocks.items() if k == "CURVE")),
          "zero_spline", sum(1 for (k, _), v in blocks.items() if k == "CURVE" and v["splines"] < 1),
          "empty_body", sum(1 for (k, _), v in blocks.items() if k == "FONT" and not v["body"].strip()))

drawn = {}
with open(f"{PROJ}/work/u4-drawn-inventory-audit/inventory.csv") as fh:
    for r in csv.DictReader(fh):
        drawn[r["object"]] = int(r["drawn"])
d = json.load(open(f"{PROJ}/unit4-build/dump/dump-v3.json"))
refs = collections.defaultdict(list)
for o in d["objects"]:
    data = o.get("data")
    if isinstance(data, dict) and data.get("kind") in ("CURVE", "FONT"):
        refs[(data["kind"], data["name"])].append(o["name"])
missing = [n for v in refs.values() for n in v if n not in drawn]
drawn_any = sum(1 for v in refs.values() if any(drawn.get(n, 0) > 0 for n in v))
shared = {k: v for k, v in refs.items() if len(v) > 1}
print("u4 drawn refs_missing_from_inventory", len(missing),
      "drawn_any", drawn_any, "never_drawn", len(refs) - drawn_any,
      "shared", len(shared),
      "shared_one_drawn", sum(1 for v in shared.values()
                              if sum(1 for n in v if drawn.get(n, 0) > 0) == 1),
      "shared_kinds", dict(collections.Counter(k for k, _ in shared)))
rows = list(csv.DictReader(open(f"{PROJ}/work/u4-curve-integrity-audit/curves.csv")))
print("curves_csv rows", len(rows), "verdicts", dict(collections.Counter(r["verdict"] for r in rows)),
      "csv_keys_match_dump", {(r["kind"], r["name"]) for r in rows} == set(refs))

curve = dict(kind="CURVE", name="Plant", lib="local", users=1, refs=1, drawn_refs=1,
             anim=None, splines=1, dims="3D", bevel_depth=0.02, bevel_object=None,
             extrude=0.0, offset=0.0, bevel_factor=[0.0, 1.0], taper=None)
font = dict(kind="FONT", name="PlantText", lib="local", users=1, refs=1, drawn_refs=1,
            anim=None, body="word", font="Lora Bold", font_path="//x.ttf",
            extrude=0.001, bevel_depth=0.0, offset=0.0, size=1.0, align_x="CENTER")
plants = [("unseen kind trailing space", curve, dict(kind="CURVE ")),
          ("unseen kind TextCurve", curve, dict(kind="TextCurve")),
          ("unseen align CENTRE", font, dict(align_x="CENTRE")),
          ("unseen dims trailing space", curve, dict(dims="3D ")),
          ("unseen align lowercase", font, dict(align_x="center")),
          ("huge bevel", curve, dict(bevel_depth=1e9)),
          ("huge size", font, dict(size=1e9)),
          ("negative offset", font, dict(offset=-5.0)),
          ("huge splines", curve, dict(splines=10**9)),
          ("bevel_factor tuple", curve, dict(bevel_factor=(0.0, 1.0))),
          ("drawn_refs bool", curve, dict(drawn_refs=True)),
          ("font flat zero bevel extrude", font, dict(extrude=0.0))]
for name, base, over in plants:
    r = dict(base); r.update(over)
    print("plant", name, "class", audit.classify(r), "verdict", audit.judge(r))
for name, base, drop in (("missing anim key", curve, "anim"),
                         ("missing bevel_object key", curve, "bevel_object"),
                         ("missing taper key", curve, "taper"),
                         ("missing lib key", curve, "lib")):
    r = dict(base); del r[drop]
    print("plant", name, "class", audit.classify(r), "verdict", audit.judge(r))
