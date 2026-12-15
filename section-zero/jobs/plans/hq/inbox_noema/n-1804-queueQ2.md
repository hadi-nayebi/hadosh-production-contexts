# n-1804 queueQ2 — Assets A pack authored v3

Claim n-1801 (75af95d7) first. Main-authorized authoring from O5 fix pack A
(n-1796): AUD-VOICE-TAKE, AUD-WORD-ONSETS, AUD-EDIT, IMG-EDIT all v2 → v3,
answering Ravi r2 change lines. AUD-EDIT/IMG-EDIT est 7/bucket 10/kill 20
(D4 proposed values adopted, steps sum honestly). D1: check_types FLOWS
extended with transcript->assets + assets->assets in this same commit per
pack recommendation. HELD conditions named, not faked: D2 standards keys
(take_lufs/take_tp_max/onset_min_confidence/delta_threshold_s), aligner job
(ONSETS), alpha/anchor modes job (IMG-EDIT cutout/cleanup). D3/D5/D6 flags
carried in type bodies.

Validation: YAML parses, no duplicate front-matter keys, check_types
check_text [] on all four with extended FLOWS. Planted run at authoring:
signal good 0/silent 3; loudness good 0/hot noise 3; duration out 3;
record-sha-full good 0/swapped 3; record-eq good 0/clone voice 3;
AUD-EDIT delta jq bad 1/good 0; sha-tie good 0/swapped 1; note good 0/x 3;
dims good 0/small 3; content blocks 0/transparent 3; still-ext good 0/
png-named-jpg 3; anchor in 0/out 3; conf jq bad 1/good 0; onsets wrapper
core good 0/wrong word 1 (C27).

Prep only, lanes paused, no instances minted.
