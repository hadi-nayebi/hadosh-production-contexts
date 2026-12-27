# U4-GEN-C1-2 — held on kit tip_z + fill application (2026-12-26)

Must-fix 1 (card clearance): card-only move proven infeasible. My probe
(`probe_cards.py`, gate G11 replayed on evaluated dump, 325 pairs, baseline
identical to gate: 12 failing) + offset searches (`search_fast.py`,
`search_batch.py`, logs beside): no constant or ramped XY/Z offset for the
houseboat card clears settled ≥8 px with moving ≥0 (best late-segment
settled −6.5 px); speedboat alone clears at (0.2,−0.15,0). Cause: GEN tray
heads z=0.144 every frame vs v3 head rise to speed height. Parallel job
U4-C1-G11-FIX produced the design + fill: restore head rise (tip_z from v3)
+ XY card offsets houseboat (0,−0.011), speedboat (0.211,−0.093); gate G11
PASS 325 pairs, worst settled 10.0 / moving 8.9 px, known-bads caught
(`work/u4-c1-g11-fix/README.md`, `prove.log`). Application needs a kit
change, split into U4-KIT-TIPZ → U4-G11-APPLY (registered, depends
REV-U4-C1-G11-FIX + U4-GEN-C2); live spec untouched by me. Gate rerun on
rebuilt C1 dump 18:40 EST: same 12 G11 pairs FAIL, all other rows PASS
(`gate-newdump.log`).

Must-fix 2 (compare crash): fixed by U4-COMPARE-FIX (dispatch by GEN name
shape, refuse by name). Verified by me on current dump: compare runs
whole-chunk, no crash, `Arrowhead` refused by name (457 drawn frames),
verdict FAIL n_fails 57665 frames 1–710 (`compare.log`,
`compare-proof.json`) — fails are undeclared-difference classes owned by
compare triage / U4-AXIS-HEAD-JUDGE, not the crash. Pin attempted via
`draft/pin_compare.py`: REFUSED rc4, no pin written (pin only from PASS;
also sdna-v3.json absent beside dump) — `pin-attempt.log`. Pin lands in
U4-G11-APPLY after compare PASS; never hand-written.

Not done: rebuild/redraw/reassemble C1 (Blender slot: as-is priority, C2
queued; fix not yet in spec/kit). Job held naming U4-KIT-TIPZ +
U4-G11-APPLY; overrun cause/fix in register. Unit 5 photo 02 re-expose
note recorded on U5-C1-DRAFT (cards move when fill lands).
