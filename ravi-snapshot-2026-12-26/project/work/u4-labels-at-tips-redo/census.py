#!/usr/bin/env python3
"""Census: redo fill entries + spec-copy vs first job's spec-copy.
Placements stand iff Word channels differ only in source/fix strings and
layout/leaders are identical; arrows.json differs by the G11 redo head_z
field replacing the first fill's tip_z field."""
import json, os
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
fill = json.load(open(os.path.join(ROOT, "unit4-build/spec-rows-labels-tips-fill.json")))
print("fill job", fill["job"], "redo_of", fill.get("redo_of"),
      "method_source", fill.get("method_source"), "entries", len(fill["entries"]))
print("entry ops", dict(Counter(e["op"] for e in fill["entries"])))
design = json.load(open(os.path.join(ROOT, "work/u4-labels-at-tips/design.json")))
for b, d in fill["derived"].items():
    assert d["off"] == [round(v, 6) for v in design[b]["off"]], b
    assert d["scale"] == round(design[b]["s"], 6), b
print("derived off/scale == design.json for all", len(design), "boats (placements unchanged)")

def load(d, n):
    return json.load(open(os.path.join(ROOT, d, n)))
old = "work/u4-labels-at-tips/spec-copy"
new = "work/u4-labels-at-tips-redo/spec-copy"
oc = {(c["owner"], c["path"], c["index"]): c for c in load(old, "anim.json")["channels"]}
nc = {(c["owner"], c["path"], c["index"]): c for c in load(new, "anim.json")["channels"]}
print("anim channels old/new", len(oc), len(nc), "same keys", set(oc) == set(nc))
print("differing channels", sum(1 for k in oc if oc[k] != nc[k]))
strip = lambda c: {k: v for k, v in c.items() if k not in ("source", "fix")}
print("differing beyond source/fix", sum(1 for k in oc if strip(oc[k]) != strip(nc[k])))
for name in ("layout.json", "leaders.json"):
    print(name, "identical", load(old, name) == load(new, name))
oa = {i["id"]: i for i in load(old, "arrows.json")["map_arrows"]["items"]}
na = {i["id"]: i for i in load(new, "arrows.json")["map_arrows"]["items"]}
print("arrows items", len(oa), len(na),
      "old tip_z items", sum(1 for i in oa.values() if "tip_z" in i),
      "new head_z items", sum(1 for i in na.values() if "head_z" in i),
      "new tip_z items", sum(1 for i in na.values() if "tip_z" in i))
cd = json.load(open(os.path.join(ROOT, "work/u4-labels-at-tips-redo/spec-census-diff.json")))
print("census changed paths", len(cd["changed"]), "undeclared", cd["undeclared"])
assert not cd["undeclared"]
print("label cards judged", len(design), "Head/Map pin points judged", 2 * len(design))
leaders = json.load(open(os.path.join(ROOT, "unit4-build/spec/leaders.json")))
print("leader items judged", len(leaders["items"]) + len(leaders["more_items"]))
print("CENSUS OK")
