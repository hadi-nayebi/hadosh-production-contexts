"""U3-INTENDED-DIFF-FIELDS: fill missing known_bad/pattern on the 8 post-skeleton
intended-difference entries, each written from that entry's own what/proof
(emphasis/exit known_bads from the audit rows the entry itself cites).
Refuses if an entry already has the field or an id is unknown; writes nothing then.
"""
import json, os, sys

PROJ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
PATH = os.path.join(PROJ, "unit3-build", "spec", "intended-differences.json")

FIELDS = {
    "workshop-sign-linked": {
        "known_bad": "v6 local duplicate scaled 1e-4, sign not drawn",
    },
    "emphasis-on-word": {
        "pattern": "emphasis lands on its spoken word",
        "known_bad": "v6 SIZE pulse ~40 f before 'bigger' (U3-45), size drop 13-19 f before 'in size' and EARLIER pulse ending 26 f before 'history' (U3-48), flash 32 f before 'picture' (U3-57)",
    },
    "exit-shrink-14f": {
        "pattern": "kit 14-frame shrink exit",
        "known_bad": "v6 16-22 f exits (19 f era ticket U3-02, 16 f word plaques U3-03; rows U3-12, U3-20, U3-49, U3-63)",
    },
    "text-face-constraint": {
        "pattern": "rotation-only face-camera constraint",
        "known_bad": "v6 158 baked rotation keys 84-1375",
    },
    "leader-rig-ends": {
        "known_bad": "v6 keyed the line object itself: ends not bound to the anchor points",
    },
    "z-axis-not-introduced": {
        "pattern": "story order: axis drawn only once the story introduces it",
    },
    "leader-only-when-needed": {
        "pattern": "leader only when many word labels need it",
    },
    "bead-on-arrow": {
        "pattern": "child rides the built arrow (arrows.arrow_children)",
    },
}

def main():
    with open(PATH) as f:
        doc = json.load(f)
    diffs = doc.get("differences")
    if not isinstance(diffs, list) or not diffs:
        print("REFUSED: intended-differences.json has no differences list"); return 1
    by_id = {}
    for d in diffs:
        if not isinstance(d, dict) or not isinstance(d.get("id"), str):
            print(f"REFUSED: non-object or id-less difference entry {d!r}"); return 1
        by_id[d["id"]] = d
    for eid, fields in FIELDS.items():
        if eid not in by_id:
            print(f"REFUSED: unknown intended-difference id {eid}"); return 1
        for k, v in fields.items():
            cur = by_id[eid].get(k)
            if isinstance(cur, str) and cur.strip():
                print(f"REFUSED: {eid}.{k} already present: {cur!r}"); return 1
            if not isinstance(v, str) or len(v.strip()) < 3:
                print(f"REFUSED: {eid}.{k} value too short"); return 1
    for eid, fields in FIELDS.items():
        by_id[eid].update(fields)
        print(f"{eid}: set {sorted(fields)}")
    tmp = PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(doc, f, indent=1)  # live file is indent-1, no trailing newline
    os.replace(tmp, PATH)
    print(f"wrote {PATH}: {sum(len(v) for v in FIELDS.values())} fields on {len(FIELDS)} entries")
    return 0

if __name__ == "__main__":
    sys.exit(main())
