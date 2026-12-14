# B066 bundle assemble + validate/audio/music + local edit proof — fwd2113-1213 (2026-12-13 21:14 EST, r-406(4)/r-408 dl21:20)

## Bundle (GH1 combined sz+polish single GraphQL, s133; GH2 REST raw s134)
sz-jobs head 51b4c684b9ad0b5ce2fa54346bfff46cc176249b; polish head
907d43bd72d87b1c42e440d6d13d4efbf635db03 (moved from eafe0ef7, root/unit-07
unchanged). Fetched: 19 fragments b001-005..unit-14 + tools
validate_compartments/audio_layout/music_fill/sequence_cache +
scene_include/scene_sequence + workshop-score.analysis.json (46157B).
Root oid e3090849 byteSize 518775 asserted at head; exact REST-raw copy
from fwd2103 reused (sha256 bdd8d02a, oid-identical, no re-fetch).
b021-025.json 1157131B truncates GraphQL at 512000B — REST raw GH2,
1157131B exact, parses (s134 applied, second blob class).
recheck=held: fwd2103-1213 token 19273=2 21888=1 manifesto-22=2 at head,
fm claimed/forward on both rows, no stamp loss.

## Checks BEFORE edit (assembled local polish tree)
- validate_compartments: 230 errors, 0 warnings, beats 195, clips 195,
  duration 1214.90588, manifest 4b434fb3. ALL 230 are `asset ...: file
  missing` (bundle carries no asset files); zero compartment/schema/
  anchor/pause errors. Full validator-0 is NOT claimed (L-663): asset
  existence/sha/wav classes can only pass on the full live tree.
- audio_layout --check: same 230 asset-missing, no other errors.
- music_fill --check: PASS, edits current, 11 segments/10 joins,
  min_fill_seam 0.264, anchors B078 err -1.185s, B087.1 -0.077s.

## Local edit (bundle only, NOT live)
audio_layout --lead B066 0.559687 --tail B066 0.549333 (unit-07 diff =
exactly those 2 lines), sequence_cache duration 1214.90588 -> 1215.5649
(delta +0.65902 = 0.309687+0.349333), music_fill --write 10 edits,
music_fill --check PASS after. Re-validate: same 230 asset-missing only,
0 compartment errors, manifest c744ac65. Diff scope: unit-07.json + root
(duration+music keys only). json_writes=0 to any branch.

## Music consequence flagged (gaps_opened, ear/Ravi decision before live)
+0.659s flips B078 anchor downbeat err -1.185s -> +1.686s; regenerated
edits 11 -> 10 segments, fill path through B047-B087 changes bars.
Tool-check passes, but this is a musical change beyond B066 spacing:
live push held for ear check + Ravi/Hadi acceptance of the new fill,
or a music.plan anchor adjustment. Not silently landed.

## Pending-cause (row stays claimed)
Ear check, full-tree validator 0, live push (polish commit + CHANGELOG),
music-fill acceptance owed. Next Forward: 21888 serial render dl21:30
(r-399) while 19273 live slice waits on ear/music decision.
