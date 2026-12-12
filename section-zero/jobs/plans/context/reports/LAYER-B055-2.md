# Report LAYER-B055-2 (row 3206) — cycle1830

Status: staged, verified, awaiting landing. _landed absent at check
time; no credit claimed until it appears.

What was done: independently re-verified the sibling rebuilt draft
against the fresh fragment (sz-next blob b62f9cb8) and the 6-error
rejection, recomputing every number from the JSON itself. The draft
held up exactly, so it was adopted byte-identical (75,446 bytes) with
meta rebased to base_blob b62f9cb8ba41fff155d3684c2e0b976dcf989358 and
msg updated to cycle1830. Full numbers and per-error disposition are
in work/r3206.md.

Headline checks: beats contiguous 334.247-368.063 with all internal
gaps exactly 0.0 and outer ends matching B050/B056 exactly; one affine
warp (scale 1.0179263525) applied coherently to beats, 20 retained
nodes, 154 track keys, 5 audio runs and both space-key clocks (max
error 4.9e-7 s, i.e. 6-dp rounding); the 5 missing-asset nodes and the
computer-origin-halo asset deleted with 0 references remaining, fixing
all 6 validator errors; b055-fan (13 arrows + ray-boatness, 14 prims)
sits exactly inside the B055 window, film time 359.611242-368.063,
with spaces.b055 tip-average matching the recomputed 13-tip mean.

Honest caveat: void/halo layers were dropped, not re-asseted, so
B052/B054/B055 rest on the black skeleton background until a later
layer job supplies real asset files. Validator expectation is 0 new
errors; the only asset ref outside the fragment dict is the
pre-existing global skel-black, unchanged from fresh and never flagged.

json_writes=1 stage_inbox plan_ready=no gaps_closed=0 (held pending until _landed; rejection errors cleared in staged entry, landing still owed)
B041-B048 untouched. No git, no Drive, no GitHub calls by this worker.
