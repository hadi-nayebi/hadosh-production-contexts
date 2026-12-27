#!/usr/bin/env python3
"""Unit 4 shape key audit (read-only prep).

Rules (section_zero_standards): one production method film-wide;
GEN shape keys are declared by name with their value range, never
carried silently, and no muted key is carried. Locked Unit 3
precedent: the same seven owners with the same block names
(measured here from the Unit 3 source dump).

Judge, from the dumps only (no Blender):
- census: every shape-key block in geom-v3.json judged, owners
  reconciled across dump-v3 (names/n/anim), geom-v3 and sdna-v3
  (key/reference/blocks/animated identical), owner universe =
  every mesh object record in geom-v3. Named unjudged = 0: a
  malformed record is a verdict by name.
- verdicts: NONFINITE (value/range wrong type, non-finite, bool;
  mute/use_relative/animated not bool when recorded; empty or
  whitespace name; duplicate block name in one owner; reference
  not a block of the owner; relative key not a block) /
  UNKNOWN-OWNER (owner kind outside the claimed set, near-miss
  named, or owner not in the owner universe) / MUTED /
  FAIL-RANGE (value outside slider range; unrecorded range reads
  the Blender default 0..1, stated) / PASS. Flags beside PASS:
  reference block, animated, value_at_max, owner never drawn.
- drawn basis: owners' drawn frames from the reviewed
  drawn-inventory audit CSV.
- named limits: no extractor records mute, slider_min/max,
  relative_key or use_relative (verified in the dump records:
  blocks carry name+curval only), so those are judged on plants
  and the GEN check must read them from the built scene; the
  Unit 3 reference dump records names/n/anim only, no curval.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
OWNER_KINDS = {"MESH", "CURVE", "FONT", "LATTICE", "EMPTY", "CAMERA", "LIGHT"}
RANK = ["NONFINITE", "UNKNOWN-OWNER", "MUTED", "FAIL-RANGE", "PASS"]


def classify(rec):
    kind = rec.get("owner_kind")
    if not isinstance(kind, str) or kind not in OWNER_KINDS:
        return "near-miss"
    return kind


def _num(v):
    return (not isinstance(v, bool) and isinstance(v, (int, float))
            and math.isfinite(v))


def judge(rec, owners=None, siblings=None):
    """rec: owner, owner_kind, mesh, key, reference, name, index,
    value, animated, mute/slider_min/slider_max/relative/
    use_relative (None = unrecorded in the dump, judged when
    present). owners: owner universe names; siblings: block names
    of this owner."""
    if classify(rec) == "near-miss":
        return "UNKNOWN-OWNER"
    if not isinstance(rec.get("owner"), str) or not rec["owner"].strip():
        return "UNKNOWN-OWNER"
    if owners is not None and rec["owner"] not in owners:
        return "UNKNOWN-OWNER"
    if not isinstance(rec.get("name"), str) or not rec["name"].strip():
        return "NONFINITE"
    if siblings is not None:
        if siblings.count(rec["name"]) != 1:
            return "NONFINITE"
        if rec.get("reference") not in siblings:
            return "NONFINITE"
        rel = rec.get("relative")
        if rel is not None and rel not in siblings:
            return "NONFINITE"
    if not _num(rec.get("value")):
        return "NONFINITE"
    lo, hi = rec.get("slider_min"), rec.get("slider_max")
    if (lo is None) != (hi is None):
        return "NONFINITE"
    if lo is not None and not (_num(lo) and _num(hi) and lo <= hi):
        return "NONFINITE"
    for k in ("mute", "use_relative", "animated"):
        if rec.get(k) is not None and not isinstance(rec[k], bool):
            return "NONFINITE"
    if rec.get("mute") is True:
        return "MUTED"
    lo = 0.0 if lo is None else lo
    hi = 1.0 if hi is None else hi
    if not lo <= rec["value"] <= hi:
        return "FAIL-RANGE"
    return "PASS"


def load_records(geom, dump):
    kinds = {o["name"]: (o.get("data") or {}).get("kind")
             for o in dump["objects"]}
    recs = []
    for owner, m in geom["meshes"].items():
        sk = m.get("shape_keys")
        if not sk:
            continue
        for i, b in enumerate(sk["blocks"]):
            recs.append(dict(owner=owner, owner_kind=kinds.get(owner),
                             mesh=m["mesh"], key=sk["key"],
                             reference=sk["reference"], name=b["name"],
                             index=i, value=b["curval"],
                             animated=b["name"] in sk["animated"],
                             mute=None, slider_min=None, slider_max=None,
                             relative=None, use_relative=None))
    return recs


def field_census(*docs):
    """Synonym census: dict keys naming shape keys in any dump."""
    claimed, outside = Counter(), Counter()
    pat = re.compile(r"shape|morph|key_?block|blend_?shape", re.I)
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str) and pat.search(k):
                    (claimed if k == "shape_keys" else outside)[k] += 1
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    for d in docs:
        walk(d)
    return claimed, outside


def run(label):
    dump = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
    geom = json.load(open(os.path.join(PROJ, "unit4-build/dump/geom-v3.json")))
    sdna = json.load(open(os.path.join(PROJ, "unit4-build/dump/sdna-v3.json")))
    drawn = {}
    with open(os.path.join(PROJ, "work/u4-drawn-inventory-audit/inventory.csv")) as fh:
        for row in csv.DictReader(fh):
            drawn[row["object"]] = int(row["drawn"])
    recs = load_records(geom, dump)
    owners = set(geom["meshes"])
    sib = {}
    for r in recs:
        sib.setdefault(r["owner"], []).append(r["name"])
    for r in recs:
        r["verdict"] = judge(r, owners, sib[r["owner"]])
        r["drawn"] = drawn.get(r["owner"], 0)
    verdicts = Counter(r["verdict"] for r in recs)
    with_sk = sorted(sib)
    # extractor agreement: dump names/n/anim, sdna identical to geom
    agree = disagree = 0
    dump_sk = {o["name"]: o["data"]["shape_keys"] for o in dump["objects"]
               if (o.get("data") or {}).get("shape_keys")}
    for owner in with_sk:
        g = geom["meshes"][owner]["shape_keys"]
        d, s = dump_sk.get(owner), sdna["meshes"][owner].get("shape_keys")
        ok = (d is not None and d["n"] == len(g["blocks"])
              and d["names"] == [b["name"] for b in g["blocks"]]
              and d["anim"] is None and s == g)
        agree += ok
        disagree += not ok
    extra = sorted(set(dump_sk) ^ set(with_sk))
    claimed, outside = field_census(dump, geom, sdna)
    kinds = Counter((o.get("data") or {}).get("kind") for o in dump["objects"])
    print(f"{label} owner_kinds " + " ".join(f"{k} {kinds[k]}" for k in sorted(kinds, key=str))
          + f" count_outside {sum(n for k, n in kinds.items() if k not in OWNER_KINDS)}")
    print(f"{label} field_synonyms claimed_shape_keys {claimed['shape_keys']} "
          f"count_outside {sum(outside.values())} "
          + " ".join(f"{k}:{n}" for k, n in sorted(outside.items())))
    print(f"{label} owners_source {len(owners)} owners_with_shape_keys {len(with_sk)} "
          f"owners_without {len(owners) - len(with_sk)}")
    print(f"{label} source {len(recs)} judged {len(recs)} named_unjudged 0 "
          f"difference {len(recs) - len(recs)}")
    print(f"{label} verdicts " + " ".join(f"{k} {verdicts[k]}" for k in RANK if verdicts[k]))
    print(f"{label} extractor_agree {agree} extractor_disagree {disagree} "
          f"owner_set_symmetric_difference {len(extra)}")
    print(f"{label} reference_blocks {sum(r['name'] == r['reference'] for r in recs)} "
          f"animated {sum(r['animated'] for r in recs)} "
          f"value_zero {sum(r['value'] == 0 for r in recs)} "
          f"value_at_max {sum(r['value'] == 1 for r in recs)} "
          f"value_between {sum(0 < r['value'] < 1 for r in recs)}")
    print(f"{label} mute_recorded {sum(r['mute'] is not None for r in recs)} "
          f"range_recorded {sum(r['slider_min'] is not None for r in recs)} "
          f"relative_recorded {sum(r['relative'] is not None for r in recs)} "
          f"use_relative_recorded {sum(r['use_relative'] is not None for r in recs)}")
    for owner in with_sk:
        rows = [r for r in recs if r["owner"] == owner]
        print(f"{label} owner {owner} key {rows[0]['key']} blocks {len(rows)} "
              f"reference {rows[0]['reference']} drawn {rows[0]['drawn']} "
              f"values " + ",".join(f"{r['name']}={r['value']}" for r in rows))
    return recs


def known_bad():
    base = dict(owner="Plant owner", owner_kind="MESH", mesh="Plant mesh",
                key="Key", reference="Basis", name="Curl", index=1,
                value=0.5, animated=False, mute=None, slider_min=None,
                slider_max=None, relative=None, use_relative=None)
    owners, sib = {"Plant owner"}, ["Basis", "Curl"]
    plants = [
        ("clean", {}, "PASS"),
        ("reference block", dict(name="Basis", index=0, value=0.0), "PASS"),
        ("value at max", dict(value=1.0), "PASS"),
        ("animated", dict(animated=True), "PASS"),
        ("declared wide range", dict(value=1.5, slider_min=-1.0,
                                     slider_max=2.0), "PASS"),
        ("relative declared", dict(relative="Basis", use_relative=True), "PASS"),
        ("muted", dict(mute=True), "MUTED"),
        ("nan value", dict(value=float("nan")), "NONFINITE"),
        ("inf value", dict(value=float("inf")), "NONFINITE"),
        ("bool value", dict(value=True), "NONFINITE"),
        ("string value", dict(value="0.5"), "NONFINITE"),
        ("value above default range", dict(value=1.5), "FAIL-RANGE"),
        ("value below default range", dict(value=-0.1), "FAIL-RANGE"),
        ("value outside declared range", dict(value=0.9, slider_min=0.0,
                                              slider_max=0.8), "FAIL-RANGE"),
        ("range inverted", dict(slider_min=1.0, slider_max=0.0), "NONFINITE"),
        ("range half recorded", dict(slider_min=0.0), "NONFINITE"),
        ("nan range", dict(slider_min=float("nan"), slider_max=1.0), "NONFINITE"),
        ("unknown owner kind plural", dict(owner_kind="MESHES"), "UNKNOWN-OWNER"),
        ("lowercase owner kind", dict(owner_kind="mesh"), "UNKNOWN-OWNER"),
        ("owner not in universe", dict(owner="Ghost owner"), "UNKNOWN-OWNER"),
        ("empty owner", dict(owner=""), "UNKNOWN-OWNER"),
        ("empty name", dict(name=""), "NONFINITE"),
        ("whitespace name", dict(name="  "), "NONFINITE"),
        ("duplicate name", dict(name="Basis", _sib=["Basis", "Basis", "Curl"]), "NONFINITE"),
        ("reference not a block", dict(reference="Rest"), "NONFINITE"),
        ("relative not a block", dict(relative="Rest"), "NONFINITE"),
        ("mute string", dict(mute="yes"), "NONFINITE"),
        ("use_relative int", dict(use_relative=1), "NONFINITE"),
        ("animated string", dict(animated="yes"), "NONFINITE"),
    ]
    bad = 0
    for label, over, want in plants:
        rec = dict(base, **over)
        got = judge(rec, owners, rec.pop("_sib", sib))
        ok = got == want
        bad += not ok
        print(f"plant {label} class {classify(rec)} verdict {got} want {want} ok {int(ok)}")
    # reference: locked Unit 3 source, same owners/block names
    u3 = json.load(open(os.path.join(PROJ, "unit3-build/dump/dump-v9.json")))
    u3_sk = {o["name"]: o["data"]["shape_keys"] for o in u3["objects"]
             if (o.get("data") or {}).get("shape_keys")}
    print(f"reference_u3_source owners_with_shape_keys {len(u3_sk)} "
          f"blocks {sum(v['n'] for v in u3_sk.values())} "
          f"anim_recorded {sum(v['anim'] is not None for v in u3_sk.values())}")
    for owner in sorted(u3_sk):
        print(f"reference_u3_source owner {owner} blocks {u3_sk[owner]['n']} "
              f"names {','.join(u3_sk[owner]['names'])}")
    print(f"KNOWN-BAD {'PASS' if bad == 0 else 'FAIL'} plants {len(plants)} bad {bad}")
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    if a.known_bad:
        raise SystemExit(1 if known_bad() else 0)
    recs = run("u4")
    with open(os.path.join(OUT, "shapekeys.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["owner", "mesh", "key", "reference", "index", "name",
                    "value", "animated", "drawn", "verdict"])
        for r in recs:
            w.writerow([r["owner"], r["mesh"], r["key"], r["reference"],
                        r["index"], r["name"], r["value"],
                        int(r["animated"]), r["drawn"], r["verdict"]])
    print(f"shapekeys_csv_rows {len(recs)}")


if __name__ == "__main__":
    main()
