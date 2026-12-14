# REVIEW-B016-B021-SYNC-V99 (row 24969, ravi-reviews, 2026-12-13 19:18 EST)

## Verdict: DRIFT (proven B016, B017, B019, B020; B018 in sync; B021 not proven either way)

Live v99 `7197065f` is identity-exact vs v98 (195 beat windows, frames
byte-identical; `work/compartments/card_v99.json`, `work/compartments/schema.md`
§ Identity at migration). Compartments preserved the film, including the stale
visual cues the Unit 2 v4 worker measured on v97
(`plans/context/units/unit-02/consolidation_v4.json` film_items). v98 fixed the
Ravi-take voice drift (B013–B031); it did not move these cues. So the 1:24
visual drift is still live in v99, in both voice modes (one speech onset per
beat for every mode, schema.md § Voice).

Fix row minted: **25182 FIX-B016-B020-CUE-DRIFT-V99** (owner noema, lane noema,
pending) — beat-local / word-anchored values only, never absolute seconds.

## Method (analytic, from artifacts on disk; no GitHub calls)

- Voice word times: `plans/context/units/unit-02/groundtruth/ASR_WORDS_LIVE.json`
  (faster-whisper word times, live v97 mixed clock; B019 fresh ravi-b019).
  Beat windows/onsets unchanged v97→v99 for these beats (desc_v4 beat_start ==
  v99 fragment `timing.src[0]` for B016–B021, checked in
  `work/compartments/wt/system/scenes/section-zero/b016-020.json` +
  `b021-025.json`).
- Visual events: root cues in
  `work/compartments/wt/system/scenes/section-zero-b001-035.final.json` (`cues`).
  Cue values live in the legacy picture clock, so a correctly-placed cue sits a
  constant baseline before its spoken word (clock composition). Per beat, the
  baseline = median(cue − ASR word) over that beat's cues that WERE moved with
  the voice; offset for a stale cue = (cue − word) − baseline. Negative =
  visual ahead of voice. Baselines: B016 −3.43 s (6 moved cues, spread
  −3.58…−3.38), B017 −3.44 (8 cues, −3.52…−3.42), B018 −3.39 (5 cues),
  B019 −3.53 (recap-word/numbers), B020 −2.43 (5 cues, −2.49…−2.35; baseline
  shifts after the B019 hold). The tight spreads (±0.1 s) are the control:
  moved cues are in sync, stale cues stand out by whole seconds.
- Panel/frame evidence: `plans/context/units/unit-02/desc_v4.json` panels
  P15–P26 (t0_local/frame_local), frames
  `plans/context/units/unit-02/groundtruth/v1/p15.jpg`…`p25.jpg` and
  `groundtruth/v2/p20a.jpg`, `p21a.jpg`. NOTE: those frames were re-expressed
  on the live clock by beat-local offset (consolidation_v4 frames item), so
  they show intended content, not the drifted live moment; they were not used
  as timing evidence.

## Per-beat table

Voice onset = beat start + beat-local `at` (speech-onset sync point, same in
MIXED and RAVI ONLY by construction); ASR first word in brackets.

| beat | voice onset MIXED (film s) | voice onset RAVI ONLY | principal visual event (cue) | visual film-equiv. s | offset s | verdict |
|---|---|---|---|---|---|---|
| B016 | 89.71 [ASR "Maybe" 89.62] | 89.71 (same `at`=0.290) | size guide in, `size-more` 81.233 vs "more" 90.68 | 84.66 | **−6.01** | DRIFT |
| B017 | 97.99 [ASR "but" 97.82] | 97.99 (`at`=0.204) | era tag, `era-earlier` 90.253 vs "earlier" 99.78 | 93.69 | **−6.08** | DRIFT |
| B018 | 105.13 [ASR "Move" 104.91] | 105.13 (`at`=0.245) | carriage left, `trial-left` 102.077 vs "left" 105.45 | 105.47 | +0.02 | in sync |
| B019 | 113.06 [ASR "So" 112.97, ravi-b019 both modes] | 113.06 (`at`=0.209) | recap tag, `recap-one` 104.393 vs "one" 113.59 | 107.92 | **−5.66** | DRIFT |
| B020 | 123.21 [ASR "We" 123.03] | 123.21 (`at`=0.313) | leaf/key cards, `closing-build` 112.853 vs "build" 123.61 | 115.29 | **−8.32** | DRIFT |
| B021 | 132.26 [ASR "You" 132.06] | 132.26 (`at`=0.397) | tag [8] begins (desc_v4 P26, frame_local 1.422) | — | not measured | indeterminate |

## All stale cues measured (offset s, visual − voice)

- B016 (all 9): size-maybe −6.01, size-choose −6.09, size-numbers −6.11,
  size-more −6.01, size-carefully −6.07, size-suppose −6.17, size-these −6.05,
  size-three −6.09, size-vessels −6.07. (size-order…size-larger moved: in sync.)
- B017: era-galleon −6.06, era-earlier −6.08, era-move −6.06. (Other era-*
  moved: in sync.)
- B018: trial-left +0.02, trial-right 0.00, trial-smaller −0.16,
  trial-bigger −0.30, trial-size 0.00 — all |offset| ≤ 0.35, in sync.
- B019: recap-one −5.66, recap-number −5.74, recap-identify −5.90,
  recap-and −5.54, recap-assign −5.98, recap-order −6.42, recap-aspect −6.74.
  (recap-word/numbers moved; recap-their/express/meaning sit −0.5…−1.0 off
  baseline, consistent with the new ravi-b019 pace — not counted as drift.)
- B020: closing-build −8.32, closing-map −8.30, closing-size −8.28,
  closing-era −8.24; closing-meaning −2.28, closing-all −2.24,
  closing-words −2.26 (moved +6.00 when voice moved +8.28).
  (closing-what…closing-independently moved: in sync.)

These match the v97 measurement (2.3–8.3 s ahead) and the known voice moves
(+6.00 B016–B018, +8.28 B020), confirming nothing changed v97→v99 for cues.

## NOT re-measured (do not read past this)

- No fresh ASR this run, in either mode: word times are the on-disk
  ASR_WORDS_LIVE.json (v97 mixed; B019 ravi). Ravi-only word times beyond the
  shared onset are by construction (schema identity note: Ravi first words
  land where Hadi's do; internal pacing of Ravi takes was not re-checked).
- No warm frame renders (render_slot.sh ≥4/beat not run): visual timing is
  cue-vs-ASR analytic, controlled by the moved-cue baselines above, not
  pixel-verified on v99. Frame paths listed are the re-expressed panel frames.
- B021: no stale cue found in the root cue table and its node times are
  numeric legacy values whose intended word anchors are not documented on
  disk, so no honest offset could be computed. B021 needs the frame check
  (or word-anchor documentation) before any in-sync claim.
- Live head `7197065f` taken from the row/card, not re-fetched (0 GitHub calls).

---
Landed 2026-12-14 (row 47912 ESC-SYNC-REPORT-LAND-0930, token liaison0930-1214): this report was Ravi-local only (gitq QUEUE grep=0) and absent at Noema head 47253177 (n-1415); enqueued via jobcommit so 25182 Execute proceeds, B016 size-* first, beat-local/word-anchored values only.

## REDO re-measure 2026-12-14 11:50 EST (row 49553 FIX-CUE-DRIFT-REDO-1149, dispatcher takeover noema->ravi)

Finding: B016 size-*, B017 era-* and B020 closing-* slices are ALREADY LANDED on
staging, not missing. The 11:49 review read only the B019 stage_inbox delta.
Proof: staging head ee9ee73 (stage LOG 11:47:46, head-check match lag 0) root
blob system/scenes/section-zero-b001-035.final.json =
862fbfcd679d660580791de2ae3ddf51feb7356f, byte-identical to
plans/stage_inbox/FIX-B016-B020-CUE-DRIFT-V99/section-zero-b001-035.final.json
(git hash-object same), whose base fd3121d1 already carried size-more
81.233->87.237133, era-earlier 90.253->96.257133, closing-build
112.853->121.134483 (exec1051/rev1108 measured PASS), plus the B019 recap
correction landed ec12118 11:37. Re-applying the prepared slices would
double-move every cue (+6/+8.3 s again); json_writes=0 this redo, correctly.

Re-measure (same cue-vs-ASR method as above: offset=(cue-ASR word)-beat
baseline; ASR_WORDS_LIVE.json; baselines B016 -3.43 B017 -3.44 B018 -3.39
B019 -3.53 B020 -2.43; one timeline/onset both voice modes per root
voice_modes, so offsets are identical MIXED and RAVI ONLY):
- B016 size-maybe -0.013, size-choose -0.093, size-numbers -0.113,
  size-more -0.013, size-carefully -0.073, size-suppose -0.173,
  size-these -0.053, size-three -0.093, size-vessels -0.073 (max 0.173)
- B017 era-galleon -0.063, era-earlier -0.083, era-move -0.063 (max 0.083)
- B018 untouched, trial-left +0.017 (principal; in sync as before)
- B019 recap-one -0.007, recap-number +0.257, recap-identify +0.097,
  recap-and -0.007, recap-assign +0.017, recap-order -0.007,
  recap-aspect -0.007 (max 0.257)
- B020 closing-build -0.046, closing-map -0.026, closing-size -0.006,
  closing-era +0.034, closing-meaning -0.006, closing-all +0.034,
  closing-words +0.014 (max 0.046)
All 26 stale cues |offset|<=0.35 s, both voice modes. Max 0.257 s.

Not run, named: frame checks / validator. Local validator mirror
work/inbox-val is stale vs staging root (validate_scene.py exits 1,
FileNotFound system/scenes/section-zero/alt-u01-2.json in overlay), and no
current full staging tree exists locally to render frames from; the landed
note likewise said "validator did not finish". Different-worker reviewer
with staging tree owes frame checks at principal events + validator before
effective=yes. No live claim: staging only, Ravi promotes after ear/phone.

consumer-check: grep -c '87.237133\|96.257133\|121.134483\|110.053133' plans/stage_inbox/FIX-B016-B020-CUE-DRIFT-V99/section-zero-b001-035.final.json -> 4

## ESC-CUE-LIVE-1150 checks 2026-12-14 12:02 EST (row 49593, dispatcher) — NO PUSH, exact blocker

Gate result: staging-vs-live diff is NOT exactly the reviewed work, so no live
push from this row. Evidence (local trees only, 0 GitHub calls):
- Wholesale: staging root blob 862fbfcd = 582453 B, 68 fragment includes;
  live-structure root (work/ag46314-live, head 1922d0af 08:45) = 522472 B,
  19 fragments. Diverged by design (ALLOC-LIVE-PROMO-0151): no merge/ff.
- Cue table (168 keys both): 63 differ. 26 = reviewed stale cues (B016 size-*
  9, B017 era-* 3, B019 recap-* 7, B020 closing-* 7; B018 untouched).
  6 substantive UNREVIEWED extra moves staging-vs-live: closing-cut
  120.466667->128.747817, closing-start 118.237133->120.514483, recap-cut
  118.237133->120.514483, recap-size 108.093333->114.097133, screen-diagram
  21.789789->22.36, screen-step 22.349533->22.92. Remaining 31 = rounding
  (~3e-7). Live still carries the stale values (size-more 81.233333 vs
  staging 87.237133).
- Curated port built: only the 26 reviewed cue values text-substituted into
  the live root (522472->522422 B, blob 32459c08->e6c5ece2), tree at
  work/49593-cue-live/live-curated/system, manifest
  work/49593-cue-live/manifest.json. live_promote.py check PASS incl.
  load_tree: "curated live commit allowed for main, 1 file(s) on base
  1922d0af..., player load: OK duration 1209.917045 pulses 17".
- Validators on curated tree: validate_compartments 0 errors 0 warnings
  (195 beats, duration 1209.917045; baseline live root also 0).
  validate_scene slim-tree run: 2181 errors = 2180 missing-asset + 1
  music.edits stale, 0 cue errors; full-asset run timed out at 180 s with
  buffered output (exit 124), not claimed. scene_load curated: OK.
- Frames/stills NOT run: no local full staging tree (union of alt-land
  mirrors still misses alt-b082b.json+; scene_load on landed root overlay
  ENOENT alt-b082b.json), and review.py on the curated overlay failed
  "scene error: unresolved cue [object Object]" from the warm server's own
  tree (scene_load on same curated root passes) — stills owed by whoever
  holds a current tree.
- BLOCKER for main (route owner, ALLOC-LIVE-PROMO-0151: main executes after
  phone/ear; live_promote never pushes): base 1922d0af/root 32459c08 is the
  08:45 local tree and live has moved since (e.g. B099 pause fix), so the
  curated file must be re-based onto the CURRENT live root (re-apply the 26
  values only), live_promote check re-run with current base_live_sha +
  load_tree, then pushed by main with readback. The 6 unreviewed cue moves
  above need their own review before any port. Row parked on this blocker.

consumer-check: grep -c '87.237133\|96.257133\|121.134483\|110.053133' work/49593-cue-live/live-curated/system/scenes/section-zero-b001-035.final.json -> 4

## ESC-CUE-LIVE-1150 promoted 2026-12-14 14:34 EST (row 49593) — LIVE cac05d6c

Live head before push was still 1922d0af (ref read 14:34 EST): the 12:02
"live has moved, re-base owed" blocker was false, and the row stalled through
five re-owns (dl12:40/13:10/13:40/14:30/15:10) with no execution. Curated
root verified vs base 32459c08: exactly the 26 reviewed cue diffs, non-cue
identical, 6 unreviewed extras at base values. live_promote first REFUSED on
a scene_load.js detection bug (14:18, row 51645: live root story `units`
misread as compartments doc; unchanged live tree failed too); detection fixed
(beats must be objects with audio/visual), then PASS incl. load_tree:
player load OK duration 1209.917045 pulses 17. Pushed one file, root blob
32459c08->e6c5ece2, commit cac05d6c46e1083665b9bea9f463fe4d35fe839e
(parent 1922d0af, non-force PATCH 200). Readback at cac05d6c confirms blob
e6c5ece2 and reviewed cue values live; closing-cut/screen-step still old
values. The 6 extras stay on staging pending row 53769
ESC-CUE-EXTRAS-REVIEW-1437 (reviews, dl 2026-12-14 16:30 EST).

## REVIEW-CUE-EXTRAS-1442 verdict 2026-12-14 15:51 EST (row 54136, teamwork) — 6/6 eff-yes on staging, no live push

Same cue-vs-ASR method as above (ASR_WORDS_LIVE.json; baselines B019 -3.53,
B020 -2.43; film-equiv = cue - baseline; offset = film-equiv - anchor word).
Staging values from plans/stage_inbox/FIX-B016-B020-CUE-DRIFT-V99 root cue table;
live still carries the old values (49593 readback), port owed by main.

| cue | live -> staging | shift | anchor | old offset | new offset | verdict |
|---|---|---|---|---|---|---|
| recap-size | 108.093333 -> 114.097133 | +6.004 | "one" (one property) 117.59 B019 | -5.967 | +0.037 | eff-yes |
| recap-cut | 118.237133 -> 120.514483 | +2.277 | "We" 123.03 B020 open (shared cut instant) | -2.363 | -0.086 | eff-yes |
| closing-start | 118.237133 -> 120.514483 | +2.277 | "We" 123.03 B020 | -2.363 | -0.086 | eff-yes |
| closing-cut | 120.466667 -> 128.747817 | +8.281 | "You" 132.06 B021, cut in the pause after B020 speech ends ~130.1 | -9.163 | -0.882 | eff-yes |
| screen-diagram | 21.789789 -> 22.36 | +0.570 | screen swap 22.36 (unit-01 VERIFY row 7173 PASS) | -0.570 | 0.000 | eff-yes |
| screen-step | 22.349533 -> 22.92 | +0.570 | "next" 22.87 B006, dot key 22.916 = +0.046 in-word (7173) | -0.570 | 0.000 vs screen | eff-yes |

Shifts match the known voice moves exactly (+6.004 B019, +2.277 = the
closing-meaning group residual, +8.281 B020, +0.570 one-clock screen offset),
so no double-move and no residual drift. Extras are cleared for main to port
with the next curated live push; this row pushes nothing. token teamwork127-1551
consumer-check: grep -c 'REVIEW-CUE-EXTRAS-1442' plans/context/reports/REVIEW-B016-B021-SYNC-V99.md -> 1
