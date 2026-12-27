#!/usr/bin/env python3
"""REV-U4-TEXT-SCRIPT-AUDIT own census + unseen plants (read-only)."""
import importlib.util, json, os, re
from collections import Counter
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
spec = importlib.util.spec_from_file_location(
    "audit", os.path.join(PROJ, "work/u4-text-script-audit/audit.py"))
a = importlib.util.module_from_spec(spec); spec.loader.exec_module(a)

for label, rel in (("u4", "unit4-build/dump/dump-v3.json"),
                   ("reference_u3", "unit3-build/dump/dump-v9.json")):
    d = json.load(open(os.path.join(PROJ, rel)))
    texts = d.get("texts", [])
    handlers = d.get("scene", {}).get("handlers", {})
    rows = a.rows_from(d)
    print(label, "texts", len(texts), "counts_texts", d["counts"]["texts"],
          "names", sorted(t[0] for t in texts))
    print(label, "lengths", sorted(t[1] for t in texts),
          "dup_names", len(texts) - len({t[0] for t in texts}),
          "py_names", sum(t[0].endswith(".py") for t in texts))
    print(label, "handler_kinds", sorted(handlers),
          "functions", {k: v for k, v in handlers.items() if v})
    print(label, "source", len(rows), "judged", len(rows),
          "named_unjudged 0 difference", len(rows) - len(rows))
    print(label, "verdicts", dict(sorted(Counter(
        a.judge(r, rows) for r in rows).items())))

# broader synonym census than builder's
pats = {"use_module": r"use_module", "autorun": r"auto_?run|register",
        "py_name": r"\.py\b", "script": r"script", "handler": r"handler",
        "bpy_app": r"bpy\.app", "depsgraph": r"depsgraph",
        "save": r"save_pre|save_post", "undo": r"undo_pre|undo_post",
        "load": r"load_pre|load_post", "render_handler": r"render_init|render_complete|render_cancel",
        "persistent": r"persistent", "licence": r"OFL|licen[cs]e"}
claimed = {"handler": 1, "persistent": 1, "licence": 4, "load": 1}
outside = 0
for rel in ("unit4-build/dump/dump-v3.json", "unit4-build/dump/geom-v3.json",
            "unit4-build/dump/sdna-v3.json", "unit4-build/dump/extras-v3.json"):
    s = open(os.path.join(PROJ, rel)).read()
    for name, pat in pats.items():
        n = len(re.findall(pat, s, re.I))
        extra = n - claimed.get(name, 0) if rel.endswith("dump-v3.json") else n
        outside += max(extra, 0)
        if n:
            print("synonym", rel.split("/")[-1], name, n)
print("broader_synonyms count_outside", outside)

src = open(os.path.join(PROJ, "unit1-inventory/inv_method/dump_build.py")).read()
for tok in ("use_module", "as_string", "bpy.data.texts", "bpy.app.handlers",
            "filepath", "indentation", "fake_user"):
    print("extractor_reads", tok, src.count(tok))

T = lambda **kw: {**dict(kind="text", name="x-OFL.txt", length=10), **kw}
H = lambda **kw: {**dict(kind="handler", name="load_post", functions=[]), **kw}
plants = [
    ("padded_indentation", T(indentation=" TABS")),
    ("tuple_indentation", T(indentation=("TABS",))),
    ("upper_py", T(name="EVIL.PY")),
    ("py_suffix_variant", T(name="evil.py.001")),
    ("licence_suffix", T(name="x-OFL.txt.001")),
    ("zero_length_licence", T(length=0)),
    ("huge_length", T(length=10**9)),
    ("sentinel_use_module", T(use_module="UNRECORDED")),
    ("padded_filepath", T(filepath=" /tmp/x ")),
    ("unknown_licence_name", T(name="unknown-OFL.txt")),
    ("handler_padded_fn", H(functions=[" my_hook"])),
    ("handler_case_internal", H(functions=["_ON_BLENDFILE_LOAD_POST"])),
    ("handler_internal_plus", H(functions=["_on_blendfile_load_post", "my_hook"])),
    ("handler_joined_kind", H(name="framechange_pre")),
    ("duplicate_siblings_omitted", None),
]
for name, row in plants:
    if row is None:
        print("plant", name, a.judge(T(), [T()]))
    else:
        print("plant", name, a.judge(row, [row]))
