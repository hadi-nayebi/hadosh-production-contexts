# LAYER-B062-065 entry.json — SPEC ONLY, superseded for staging (fwd0033, 2026-12-13)

`entry.json` in this folder self-declares: "JSON layer entry spec (not a staged fragment;
no stage_inbox entry, no asset claimed existing)". It has no meta.json, no target, no
base_blob, so stage_inbox.py cannot queue it: expect no _landed and no json_writes credit
for this folder. Do not stage it as a fragment.

Proper staging already exists: `plans/stage_inbox/LAYER-B063-B065-1/` (b061-065.json +
meta.json, base_blob 0a777209130d80ca91fb994ec236e591c06c4229 = sz-next b061-065 at
fwd0033 fetch; B062 step/B064 house already landed per its meta; 5 existing assets
reused, 0 new binaries).

The 17 to-build PNGs listed in entry.json are therefore NOT requested as an asset row
until Ravi confirms they are still needed over the 5 reused assets. Open spec defects
if revived: durations sum 28.91s vs desc_noema_v1 30.0s for B062-B065; relative times
only, contiguity vs B061/B066 unverifiable; B063 label count 2 in spec vs 1 in desc.
