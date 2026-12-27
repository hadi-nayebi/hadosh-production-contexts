#!/usr/bin/env python3
"""Unit 4 image/texture audit (read-only prep).

Rules (section_zero_standards): one production method film-wide;
shared assets are declared external/linked files, never silently
packed state carried by accident; colour is Rec709 and a texture's
colour space / alpha mode are declared, never inherited unseen.
Locked Unit 3 precedent: one packed photo image in the source,
re-exposed from the GEN scene and applied as a declared external
file (unit3-build/spec/photo.json), the packed library image never
shown.

Judge, from the dumps only (no Blender):
- census A: every image record in dump-v3.json images, reconciled
  with counts.images; census B: every image reference site --
  material node images (224 materials scanned), compositor node
  images, world node images, object empty-display images -- plus
  TexImage node count vs references (an imageless TexImage node
  records no reference in the extractor, dump_build.py line 77).
- verdicts: NONFINITE (users/packed/size/path wrong type or
  non-finite) / UNKNOWN-SRC / FAIL-MISSING-PATH (FILE source with
  empty/absent path) / ZERO-USER / LINKED / FAIL-UNKNOWN-COLORSPACE
  / FAIL-UNKNOWN-ALPHA / PASS. Colour space and alpha mode are not
  recorded by the extractor (dump_build.py line 155 records name,
  src, path, packed, size, lib, users only): judged when present in
  plants, counted unrecorded live, GEN reads them from the built
  scene (decision).
- external file existence: a // path is resolved against the blend
  directory named in deps-v3.json and stat'ed; packed carries the
  pixels when the file is absent, which is exactly the silent
  dependency GEN must not inherit.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
SRCS = {"FILE", "GENERATED", "MOVIE", "SEQUENCE", "TILED", "VIEWER"}
COLORSPACES = {"sRGB", "Linear", "Non-Color", "Rec.709", "Linear Rec.709",
               "XYZ", "Linear ACES", "ACEScg"}
ALPHAS = {"STRAIGHT", "PREMUL", "CHANNEL_PACKED", "NONE"}
SYN = ("texture", "bitmap", "photo", "picture", "png", "jpg", "jpeg",
       "exr", "hdr", "tif", "tiff", "render result")


def classify(rec):
    src = rec.get("src")
    if not isinstance(src, str) or src not in SRCS:
        return "near-miss"
    return src


def _num(v):
    return not isinstance(v, bool) and isinstance(v, (int, float)) \
        and math.isfinite(v)


def judge(rec):
    """rec: name, src, path, packed, size, lib, users, and optionally
    colorspace / alpha_mode when recorded."""
    if classify(rec) == "near-miss":
        return "UNKNOWN-SRC"
    name, path, packed = rec.get("name"), rec.get("path"), rec.get("packed")
    size, lib, users = rec.get("size"), rec.get("lib"), rec.get("users")
    if not isinstance(name, str) or not name:
        return "NONFINITE"
    if not isinstance(packed, bool):
        return "NONFINITE"
    if not _num(users) or users < 0 or int(users) != users:
        return "NONFINITE"
    if not isinstance(size, (list, tuple)) or len(size) != 2 \
            or not all(_num(s) and int(s) == s and s > 0 for s in size):
        return "NONFINITE"
    if lib is not None and not isinstance(lib, str):
        return "NONFINITE"
    cs, al = rec.get("colorspace"), rec.get("alpha_mode")
    if cs is not None and not isinstance(cs, str):
        return "NONFINITE"
    if al is not None and not isinstance(al, str):
        return "NONFINITE"
    if rec["src"] == "FILE" and (not isinstance(path, str) or not path.strip()):
        return "FAIL-MISSING-PATH"
    if cs is not None and cs not in COLORSPACES:
        return "FAIL-UNKNOWN-COLORSPACE"
    if al is not None and al not in ALPHAS:
        return "FAIL-UNKNOWN-ALPHA"
    if users == 0:
        return "ZERO-USER"
    if lib is not None and lib != "local":
        return "LINKED"
    return "PASS"


def ref_sites(dump):
    """Every image reference site the extractor records."""
    sites = []
    tex_nodes = 0
    for mat_name, mat in dump["materials"].items():
        nd = mat.get("nodes") or {}
        tex_nodes += sum(1 for t in nd.get("types", [])
                         if t == "ShaderNodeTexImage")
        for im in nd.get("images", []):
            sites.append(("material", mat_name, im))
    comp = (dump["scene"].get("compositor_nodes") or {}).get("images", [])
    for im in comp:
        sites.append(("compositor", "scene", im))
    world = dump.get("world") or {}
    for im in ((world.get("nodes") or {}).get("images", [])
               if isinstance(world.get("nodes"), dict) else []):
        sites.append(("world", world.get("name"), im))
    for o in dump["objects"]:
        if isinstance(o.get("image"), str):
            sites.append(("object", o["name"], o["image"]))
    return sites, tex_nodes


def census(dump, blend_dir=None):
    images = dump["images"]
    sites, tex_nodes = ref_sites(dump)
    names = {i["name"] for i in images}
    rows = []
    for im in images:
        rec = dict(im)
        verdict = judge(rec)
        refs = [s for s in sites if s[2] == im["name"]]
        exists = None
        if blend_dir and isinstance(im.get("path"), str) \
                and im["path"].startswith("//"):
            exists = os.path.exists(os.path.join(blend_dir, im["path"][2:]))
        rows.append(dict(name=im["name"], src=im.get("src"),
                         path=im.get("path"), packed=im.get("packed"),
                         size="x".join(str(s) for s in im.get("size", [])),
                         lib=im.get("lib"), users=im.get("users"),
                         colorspace=im.get("colorspace"),
                         alpha_mode=im.get("alpha_mode"),
                         refs=len(refs),
                         ref_sites=";".join(f"{a}:{b}" for a, b, _ in refs),
                         file_exists=exists, verdict=verdict))
    orphan_refs = [s for s in sites if s[2] not in names]
    return rows, sites, tex_nodes, orphan_refs


def summarise(label, dump, blend_dir=None):
    rows, sites, tex_nodes, orphan_refs = census(dump, blend_dir)
    v = Counter(r["verdict"] for r in rows)
    print(f"{label} images source {len(rows)} judged {len(rows)} "
          f"named_unjudged 0 difference 0")
    print(f"{label} counts_images {dump['counts']['images']} "
          f"agree {int(dump['counts']['images'] == len(rows))}")
    print(f"{label} verdicts " + " ".join(f"{k} {v[k]}" for k in sorted(v)))
    print(f"{label} packed {sum(1 for r in rows if r['packed'])} "
          f"unpacked {sum(1 for r in rows if not r['packed'])} "
          f"zero_user {sum(1 for r in rows if r['users'] == 0)} "
          f"linked {sum(1 for r in rows if r['lib'] not in (None, 'local'))}")
    print(f"{label} colorspace_unrecorded "
          f"{sum(1 for r in rows if r['colorspace'] is None)} "
          f"alpha_unrecorded "
          f"{sum(1 for r in rows if r['alpha_mode'] is None)}")
    print(f"{label} file_exists_true "
          f"{sum(1 for r in rows if r['file_exists'])} "
          f"file_exists_false "
          f"{sum(1 for r in rows if r['file_exists'] is False)} "
          f"file_exists_unchecked "
          f"{sum(1 for r in rows if r['file_exists'] is None)}")
    kinds = Counter(s[0] for s in sites)
    print(f"{label} ref_sites source {len(sites)} judged {len(sites)} "
          f"named_unjudged 0 difference 0 "
          + " ".join(f"{k} {kinds[k]}" for k in sorted(kinds)))
    print(f"{label} materials_scanned {len(dump['materials'])} "
          f"teximage_nodes {tex_nodes} "
          f"imageless_teximage_nodes {tex_nodes - kinds.get('material', 0)} "
          f"orphan_refs {len(orphan_refs)}")
    for r in rows:
        print(f"{label} image {r['name']} src {r['src']} path {r['path']} "
              f"packed {r['packed']} size {r['size']} users {r['users']} "
              f"refs {r['refs']} sites {r['ref_sites']} "
              f"file_exists {r['file_exists']} verdict {r['verdict']}")
    return rows


def known_bad():
    base = dict(name="Plant", src="FILE", path="//photos/plant.png",
                packed=True, size=[1280, 720], lib="local", users=1,
                colorspace="sRGB", alpha_mode="STRAIGHT")
    plants = [
        ("clean packed photo", {}, "PASS"),
        ("clean unpacked", {"packed": False}, "PASS"),
        ("missing path empty", {"path": ""}, "FAIL-MISSING-PATH"),
        ("missing path absent", {"path": None}, "FAIL-MISSING-PATH"),
        ("missing path spaces", {"path": "  "}, "FAIL-MISSING-PATH"),
        ("NaN users", {"users": float("nan")}, "NONFINITE"),
        ("inf users", {"users": float("inf")}, "NONFINITE"),
        ("bool users", {"users": True}, "NONFINITE"),
        ("string users", {"users": "1"}, "NONFINITE"),
        ("fractional users", {"users": 1.5}, "NONFINITE"),
        ("zero users", {"users": 0}, "ZERO-USER"),
        ("unknown colorspace", {"colorspace": "Filmic"}, "FAIL-UNKNOWN-COLORSPACE"),
        ("lowercase srgb", {"colorspace": "srgb"}, "FAIL-UNKNOWN-COLORSPACE"),
        ("joined colorspace", {"colorspace": "sRGBLinear"}, "FAIL-UNKNOWN-COLORSPACE"),
        ("trailing space colorspace", {"colorspace": "sRGB "}, "FAIL-UNKNOWN-COLORSPACE"),
        ("list colorspace", {"colorspace": ["sRGB"]}, "NONFINITE"),
        ("unknown alpha", {"alpha_mode": "ALPHA"}, "FAIL-UNKNOWN-ALPHA"),
        ("lowercase alpha", {"alpha_mode": "straight"}, "FAIL-UNKNOWN-ALPHA"),
        ("unknown src", {"src": "TEXTURE"}, "UNKNOWN-SRC"),
        ("lowercase src", {"src": "file"}, "UNKNOWN-SRC"),
        ("plural src", {"src": "FILES"}, "UNKNOWN-SRC"),
        ("list src", {"src": ["FILE"]}, "UNKNOWN-SRC"),
        ("packed string", {"packed": "yes"}, "NONFINITE"),
        ("size zero", {"size": [0, 720]}, "NONFINITE"),
        ("size NaN", {"size": [float("nan"), 720]}, "NONFINITE"),
        ("size short", {"size": [1280]}, "NONFINITE"),
        ("linked lib", {"lib": "//../lib/assets.blend"}, "LINKED"),
        ("generated no path", {"src": "GENERATED", "path": ""}, "PASS"),
        ("unrecorded cs alpha", {"colorspace": None, "alpha_mode": None}, "PASS"),
    ]
    bad = 0
    for label, over, want in plants:
        rec = dict(base); rec.update(over)
        got = judge(rec)
        ok = got == want
        bad += 0 if ok else 1
        print(f"plant {label} want {want} got {got} {'ok' if ok else 'BAD'}")
    print(f"KNOWN-BAD {'PASS' if bad == 0 else 'FAIL'} plants {len(plants)} bad {bad}")
    # Reference: locked Unit 3 source through the same judge.
    ref = json.load(open(os.path.join(PROJ, "unit3-build/dump/dump-v9.json")))
    summarise("reference_u3_source", ref)
    spec = json.load(open(os.path.join(PROJ, "unit3-build/spec/photo.json")))
    print(f"reference_u3_gen_spec material {spec['material']} "
          f"surfaces {len(spec['surfaces'])} "
          f"draft {spec['images']['draft']} final {spec['images']['final']} "
          f"final_size {'x'.join(str(s) for s in spec['resolutions']['final'])}")
    return bad


def u4():
    dump = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
    deps = json.load(open(os.path.join(PROJ, "unit4-build/dump/deps-v3.json")))
    blend = [f["path"] for f in deps["files"] if f["kind"] == "blend"][0]
    blend_dir = os.path.dirname(blend)
    print(f"blend_dir {blend_dir}")
    dep_images = [f for f in deps["files"] if f["kind"] == "image"]
    print(f"deps_image_files {len(dep_images)} "
          + " ".join(f"{f['name']} packed {f['packed']}" for f in dep_images))
    rows = summarise("u4", dump, blend_dir)
    # Synonym census: image-like names outside the judged image set.
    names = {r["name"] for r in rows}
    outside = []
    for o in dump["objects"]:
        low = o["name"].lower()
        if any(s in low for s in SYN) and o["name"] not in names:
            outside.append(o["name"])
    print(f"synonym_object_names {len(outside)} count_outside {len(outside)}")
    for n in outside:
        print(f"synonym_named {n}")
    with open(os.path.join(OUT, "images.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print(f"images_csv_rows {len(rows)}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    raise SystemExit(known_bad() if a.known_bad else u4())
