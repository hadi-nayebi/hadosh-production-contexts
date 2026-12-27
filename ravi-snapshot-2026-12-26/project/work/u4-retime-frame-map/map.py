#!/usr/bin/env python3
"""U4-RETIME-FRAME-MAP: re-base Unit 4 inventory frames 1908 -> 1962.

Primary sources, read not copied:
- unit4-inventory/unit4-inventory.csv   53 rows, pre-retime 1908-frame basis
- unit4-ravi-v2/work/audio/u4-v2.json   pauses_original_numbering (edit list),
                                        takes v1/v2, frames=1962
- draft/CHUNKS.json                     unit 4 chunks + voice onsets (1962 basis)
- work/u4-spec-fill-inventory/inventory.json  dump-drawn spans (1962 basis)

Map: edit [F, d] inserts (d>0) or removes (d<0) frames after original frame F.
new(f) = f + sum(d for edit_frame < f). Refuses by name on any mismatch.
"""
import csv, json, os, sys

PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
def load(p):
    with open(os.path.join(PROJ, p)) as fh: return json.load(fh)

audio = load("unit4-ravi-v2/work/audio/u4-v2.json")
edits = [(int(f), int(d)) for f, d in audio["pauses_original_numbering"]]
if audio["frames"] != 1962: sys.exit("REFUSE: u4-v2 frames != 1962")
if sum(d for _, d in edits) != 54: sys.exit("REFUSE: edit deltas do not sum to +54 (1908->1962)")
if edits != sorted(edits): sys.exit("REFUSE: edits not in frame order")

def new(f): return f + sum(d for ef, d in edits if ef < f)
def delta(f): return new(f) - f

rows = list(csv.DictReader(open(os.path.join(PROJ, "unit4-inventory/unit4-inventory.csv"))))
if len(rows) != 53: sys.exit(f"REFUSE: inventory rows {len(rows)} != 53")

# Voice anchors: original word frames (inventory csv Word timings) -> new basis,
# checked against CHUNKS voice onsets / takes. (word, orig frame, new measured, source)
chunks = [u for u in load("draft/CHUNKS.json")["units"] if u["unit"] == 4][0]
onsets = {c["chunk"]: c["voice_onset_of_first_beat"] for c in chunks["chunks"]}
anchors = [
    ("B040 'Let's'", 711, onsets["U4-C2"], "CHUNKS U4-C2 voice onset"),
    ("B045 'Move'", 1337, onsets["U4-C3"], "CHUNKS U4-C3 voice onset"),
]
takes = {t["id"]: t for t in audio["takes"]}
# Gap rows contain the edit; mapped gap end must sit at/just before next take.
gap_checks = [("U4-29", "B041"), ("U4-34", "B044"), ("U4-36", "B045"),
              ("U4-43", "B046"), ("U4-51", "B048")]

out, spans_edit, verbatim_wrong = [], [], 0
for r in rows:
    s, e = int(r["Start frame"]), int(r["End frame"])
    ns, ne = new(s), new(e)
    inside = [f"{ef}{d:+d}" for ef, d in edits if s <= ef < e]
    if inside: spans_edit.append(r["ID"])
    if (ns, ne) != (s, e): verbatim_wrong += 1
    out.append(dict(id=r["ID"], what=r["What happens"], old_start=s, old_end=e,
                    new_start=ns, new_end=ne, delta_start=delta(s), delta_end=delta(e),
                    edits_inside=" ".join(inside)))

print(f"edits (orig frame, delta): {edits}  sum +54  1908 -> {new(1908)}")
print(f"rows 53; verbatim copy wrong on {verbatim_wrong}; rows spanning an edit: {spans_edit}")
for name, orig, measured, src in anchors:
    print(f"anchor {name}: orig {orig} -> mapped {new(orig)} vs measured {measured} ({src}) diff {new(orig)-measured:+d}")
    if abs(new(orig) - measured) > 2: sys.exit(f"REFUSE: anchor {name} off by {new(orig)-measured}")
by_id = {o["id"]: o for o in out}
for gid, beat in gap_checks:
    g, t = by_id[gid], takes[beat]["v2_frame"]
    print(f"gap {gid} mapped {g['new_start']}-{g['new_end']}  next take {beat} v2 {t}")
    if not (g["new_start"] <= t <= g["new_end"] + 6): sys.exit(f"REFUSE: gap {gid} does not contain {beat} take")

with open(os.path.join(os.path.dirname(__file__), "table.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for o in out:
    print(f"{o['id']} {o['old_start']:>4}-{o['old_end']:<4} -> {o['new_start']:>4}-{o['new_end']:<4} "
          f"d{o['delta_start']:+d}/{o['delta_end']:+d} {o['edits_inside']:<22} {o['what'][:64]}")
print("MAP PASS")
