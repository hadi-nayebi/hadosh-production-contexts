# JSONC-UNPARK-1828 — staging compartments + parked rows + Unit 1 settlement

2026-12-13 19:52 EST. Gate JSON-COMPARTMENTS done (live v99 `7197065f`).

## 1. Staging migration (JSONC-STAGING)

- `muse/sz-next` head `0c361a45bae97ee0d391a78b6b1c12f0ae3b3bfb` ->
  `eafe871c974ddf55b1d760627e70f80762b64cfa`, non-force via stage_writer
  (enqueue `1797209191481-JSONC-STAGING`, 82 files, conflicts 0, queue empty).
  Readback: ref head = eafe871c; root JSON, player.js and
  validate_compartments.py blobs byte-equal to the migrated tree.
- Deterministic converter `tools/compartments_migrate.py` on a fresh staging
  tree (pristine base for stage_writer `--base-from`), `SZ_JOB_ID=JSONC-STAGING`.
- Identity vs pristine staging:
  - 195 beats, same ids/order; duration 1199.819254 s before and after.
  - Beat windows exact except B060 end: old B060/B061 overlapped by 0.595522 s;
    now B060 `timing.dur_s` ends it where B061 starts (picture tail unseen,
    exactly the old behaviour). Every other window deviation 0.
  - Music: 10 edit joins, 4 cue `out_from` fade starts and 12 gainKeys
    identical resolved seconds; stored as beat anchors.
  - playUntil 282.110484 -> `["B039", 0.09]`, derived identical.
  - A/B variants: 43 groups; 31 root-resolved fork/rejoin/length/option-clip
    windows identical; 12 dormant (fork/rejoin beat retired/renamed or stored
    seconds no longer match the named beat window): alt-b087, alt-b089,
    alt-b092.1, alt-b093, alt-b094.1, alt-b094.5, alt-b094.7, alt-b094.9,
    alt-b095, alt-b097, alt-b099, alt-b105. Dormant groups keep fork_beat/
    rejoin_beat, store no seconds, and are skipped by player/resolver until
    re-anchored editorially.
  - Standalone unit-04/unit-05 audio fragments: beat windows exact in their
    own timelines (unit-04 tail_s absorbs planned-take vs file-duration
    mismatch, clip starts exact, ends = actual file end).
  - Narration first-word alignment (same intentional change as live):
    mixed 23 clips, ravi 35 clips shifted >2 ms so every mode shares one
    speech onset; no asset changes.
  - Warm PNG frames 60,450,900,1350,1800,2520,3000,3900,4800,5700,6600,7500:
    11/12 byte-identical; frame 3900 meanabs 0.049/255, max 31, no pixel
    >32, visually identical (c.1600 plaque antialiasing).
  - JS/Python resolvers identical (beats, clips, music, cue, gainKeys,
    playUntil, variants).
- Checks: validate_compartments 0 errors/0 warnings; validate_scene
  --no-smooth 0 errors (48 pre-existing warnings); audio_layout --check ok;
  music_fill --check edits current; test_compartments 38/38 planted/positive.
- Schema extensions landed with it (documented in JSON_COMPARTMENTS.md):
  `timing.dur_s` with src (overlap), dormant variants, playUntil
  `[beat, offset]`, music cue/gainKeys/fadeOut beat anchors, layout scoped
  per fragment, tail adjustment for take mismatch.

## 2. Parked rows re-targeted

Before: 386 parked waiting JSON-COMPARTMENTS
(noema 342, dispatcher 40, reviews 1, no lane 3).

After:
- 276 unparked to pending with beat-local target + measurable, waiting_for
  cleared (noema 237, dispatcher 37, reviews 2). 144 targets filled
  (staging fragment containing the beat), 273 measurables written,
  3 lanes filled (14893 -> reviews, 19153/19193 -> noema).
- 17 stay parked AUDIO-BASE-100: LAYER-BG-U04..U14 (20555..20955) and
  LAYER picture rows 21395, 21435, 21475, 21515, 21555, 21595.
- 1 stays parked FINAL-RUN: 7186 UPDF-APPLY-U01-10 (B007 clone take;
  Hadi 17:32 no clone voice until final run).
- 92 cannot re-target: beat retired/renamed, not in the current 195-beat
  sequence, so no compartment exists to target. Stay parked
  `parked_reason: RETIRED-BEAT` with re-anchor instruction. Five examples:
  - 21889 LAYER-B089-JSON-1606 — B089 retired
  - 3307 LAYER-B074-1 — B074 retired
  - 3389 LAYER-B082c-5 — B082c/B082.3 retired
  - 3476 LAYER-B092a-2 — B092.1 retired
  - 6186 ATOM-GAP-B086e-B087-B092b-B093 — gap chain on retired ids
    B086e/B092b/B093
  Full list in the row files (`parked_reason: RETIRED-BEAT`).
- Stale waiting_for cleared on 4 done, 1 done-unreviewed, 3 pending rows
  (status unchanged). Lane queue after: noema pending 272/claimable 269,
  dispatcher 83/80, reviews 5/4, context 54/54.

## 3. Unit 1 Context rows settled

Against unit-01/VERIFY.md (only 7169/7171 PASS) and approved v9
(sha256 3900601ba7b6...). All eight REAL, none duplicate/superseded;
targets/measurables rewritten beat-local, status pending, lane context:

- 8464 UALT-ABUNIT-1 real: generic scope:unit variant in player +
  validate_compartments + create plans/playbooks/VARIANTS.md.
- 8434 UALT-U01-1 real, artifacts exist (alt-1 PDF/REASON) but
  variants.proposed.json is old absolute form: convert to compartments +
  review; ALT-ADD rows 25222/25262 carry audio/nodes.
- 8444 UALT-U01-2 real: alt-2 PDF/REASON/compartment variants.proposed.
- 8454 UALT-U01-3 real: alt-3 camera-move PDF/REASON/compartment variant.
- 7173/7175/7177/7179 VERIFY-U01-3..6 real: no VERIFY.md rows yet,
  APPLY-U01-3..6 done; fresh-worker frame checks vs v9 panels
  p08, p09/p10, p12/p13 and clock-why re-read, append verdict rows.
