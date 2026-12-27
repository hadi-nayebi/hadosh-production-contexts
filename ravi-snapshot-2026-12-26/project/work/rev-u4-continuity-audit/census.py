#!/usr/bin/env python3
"""Reviewer census: synonym-token names outside claimed families + plants."""
import csv, importlib.util, os
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
spec = importlib.util.spec_from_file_location(
    "audit", os.path.join(PROJ, "work/u4-continuity-audit/audit.py"))
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
rows = list(csv.DictReader(open(os.path.join(
    PROJ, "work/u4-continuity-audit/join.csv"))))
out = [r for r in rows if A.SYN.search(r["name"])
       and r["family"] in ("workshop", "rig", "other")]
print("join rows %d" % len(rows))
print("synonym count_outside %d" % len(out))
for r in out:
    print("outside %s family %s verdict %s" % (r["name"], r["family"],
                                               r["verdict"]))
ident = [[1,0,0,0],[0,1,0,0],[0,0,1,0]]
for name, typ, b, a in [
        ("Sign | panel", "MESH", ident, None),
        ("Arrow | speedboat", "MESH", ident, ident),
        ("Card | speedboat", "MESH", ident, ident),
        ("Gridline | speed", "MESH", None, ident),
        ("Fleet | speedboat", "MESH", ident,
         [[-1,0,0,0],[0,1,0,0],[0,0,1,0]]),
        ("Fleet | speedboat", "MESH", ident,
         [[0,1,0,0],[-1,0,0,0],[0,0,1,0]]),
        ("Grid | flat", "MESH", [[1,0,0,0],[0,1,0,0],[0,0,0,0]],
         [[1,0,0,0],[0,1,0,0],[0,0,0,0]])]:
    print("plant %s family %s verdict %s" % (
        name, A.classify(name, typ), A.judge({"before": b, "after": a})))
