# Earlier-parts improvements + transcript adjustments — job doc

Lane: Noema earlier-parts + transcript side chat. Supervisor: Ravi (HQ.json, main appends serially; this lane does not write HQ).
Principal: Hadi (sleeping 2026-12-11 early morning ET; hourly TLDR only, handled by main).
Pipeline: pending → OBSERVE → PLAN → (separate workers) EXECUTE → VERIFY → CONDENSE.
Status: OBSERVE/PLAN audit. No edits to live/root/fragments in this phase.
Start: 2026-12-11 05:13:44 EST (America/New_York).

## Objective

By morning, earlier parts should be improved, not rebuilt. Earlier parts are mostly
consolidated; some new adjustments are transcript-only. Find: (1) where transcript
adjustments live, (2) what is consolidated/locked, (3) objective defects still open in
B001–B045, (4) safe improvement jobs ranked by impact/cost that do not collide with
Ravi/P110 (P110 slates B046–B109; earlier = B001–B045, so no slate collision if locks hold).

Not a yes-man note: where a standing rule or an older audit conflicts with current
STANDARDS, this doc flags it with evidence instead of quietly copying it.

## OBSERVE evidence

### 1. Where transcript adjustments live

Three layers, in decreasing authority for wording:

1. **`final_script.json`** — single source of narration text since P065 script lock
   (2026-12-11 03:08 EST, VOICE_BATCH_arc-v4.md). Copy in brief folder
   (`Section Zero/hq/brief/final_script.json`, modified 04:50 EST) and
   `plans/jobs/P062-full-video/final_script.json` in repo. 124 rows B001–B109
   (+ sub-beats). Each row: `kind` (same/changed/new/tight/trimmed/recorded),
   `src` (cut / est / est>cut), start/dur/speech/syl, text.
   - Earlier-part (≤B045) non-`same` rows — the transcript adjustments:
     B007 changed, B015 changed, B027 changed, B030 changed, B032 recorded,
     B033 recorded, B036 changed. All other B001–B045 rows are `same`.
   - B036 changed text is P055 (Hadi 02:47): "You guessed it again. We need a
     third number, and its direction, straight up from the tray, perpendicular
     to the last two." Voice route: whole B036–B040 stretch in Ravi-TTS
     placeholder; clone only after Hadi approves wording; never mix placeholder
     and clone in one part.
   - Fixed-part final texts (B007/B015/B027/B030) are quoted verbatim in
     VOICE_BATCH_arc-v4.md P065 note; they play in Ravi TTS tonight; clone takes
     only after Hadi approves wording in context. B007 clone requested m-muse-012;
     B015/B027/B030 already requested HQ m-muse-006 — do not duplicate.
   - Runtime check: estimated end B107 = 833.76 s (13:54); B108/B109 have no
     start (new-ending-attention). Morning >15:00 therefore needs B108/B109
     timing + alternate endings, not earlier-part padding. Earlier improvements
     must not lengthen the consolidated part except approved time inserts
     (B036 beat +≈2.6 s via time insert, B036-040 v3.2 §0.15 — Ravi serializes).
2. **"Section Zero — whole narration as it stands now (changes marked)"** —
   Google Doc in Drive `review-clips`, modified 2026-12-11 04:09:40 EST.
   This is the human-readable marked-changes transcript Hadi/Ravi review.
   BLOCKER for this lane: Google Docs connector is not_connected on this
   machine, so the Doc body could not be read in this audit. Main/Ravi should
   confirm it matches final_script.json row-for-row; any mismatch is a defect
   (two sources of truth). Do not edit it from this lane.
3. **Voice batch / hold docs** — `working/observe/VOICE_BATCH_arc-v4.md`
   (03:11 EST) lists changed/new lines and routes; `working/HOLD-Section-Zero-
   Arc-v4-Voice-Delivery.md` (01:19 EST) holds clone takes pending Hadi wording
   approval (m-muse-010). Earlier-part lines in hold: none ≤B045 except via
   m-muse-006/012 above; B055 is forward, not earlier.

Rule that follows: transcript-only adjustments = text in final_script.json +
placeholder/clone voice route + pulse/cue retiming to the new onsets. They do
NOT license visual rebuilds of consolidated stretches.

### 2. What is consolidated / locked

- **B001–B035: consolidated live picture.** Root scene + fragments b011-015,
  b016-020, b031-035 carry the build; B016–B020 motion clean-up merged as v23
  (e5e7323, CND-1, VER-J0008 PASS 18/18). Identity B001–035 verified
  frame-equal across player change (VER-P032 item 2, 20/20 md5).
  Lock discipline (DISPATCH): one owner per file; FIX jobs declare locks
  (`b021-025`, `root`, …); cross-stretch rows listed in plan (e.g. a B031 job
  moving the motor yacht locks b021-025). Root edits rare, `root` lock.
- **B036–B040 and B041–B045: NOT consolidated — empty shells** (P071 OBSERVE:
  b036-040, b041-045 empty; b046-050 voice-only). Plans exist and are current:
  B036-040_v3.2.md (02:56 EST), B041-045_v3.md (00:00 EST). These are forward
  build, not "improvement" — they belong to Ravi's allocation, and P071's rough
  stand-ins depend on them. This lane must not claim them without Ravi saying so;
  but their absence is the biggest earlier-part gap (see ranked jobs).
- **Standards locked:** STANDARDS.md label cap ≥34 px target / 27 px hard floor
  at 720p, contrast ≥4.5:1 floor / ≥7:1 target via solid plaque (tray-written
  axis labels: no plaque, ink-on-tray ≥4.5:1, Hadi 02:27), pulses peak
  −40..0 ms before stressed onset, ≥0.5 s apart, one at a time, no still >3 s,
  voice gaps ~0.4–1.2 s, on-screen words ≤3 per label.
  PUSHBACK: DEFECTS_B001-035 (v18) proposed a 22 px label minimum and called
  portrait "a preview". That is superseded by STANDARDS v1.1 (34/27 px,
  portrait is the sizing case). Any fix job sized to 22 px would bake in a
  known defect. Use 34/27.
- **Voice:** placed clips do not move. B001–B035 loudness −14.2 LUFS,
  −1.2 dBTP (clean). No speech overlaps. Shutter at B033 PASS.
- **Music:** root score ends 240.145 s; MUSIC-EXT not landed (P071 PLAN).
  Score joins jump the score timeline (DEFECTS #4). Cross-cutting, root lock.

### 3. Objective defects still open in earlier parts (evidence)

From DEFECTS_B001-035.md (v18, 2026-12-10 22:38 EST) minus what CND-1/VER-J0008
closed (B016–020 motion, yacht contrast, B035 double pulse removed, clock jumps).
Still open unless a later merge closed them — repo audit worker verifying live:

| # | Where | Defect | Evidence | Standard |
|---|---|---|---|---|
| D1 | B007, B021, B024, B032, B034 | 6 pulses peak +130..+245 ms after onset (picture late) | DEFECTS §2 table | peak −40..0 ms; ITU lag >125 ms noticeable |
| D2 | B032 | two pulses 0.36 s apart (canoe/kayak) | DEFECTS #5 | ≥0.5 s; pulse only sentence subject |
| D3 | B007/B010/B021/B024/B032/B034 | pulse shape amount 0.12–0.15, attack .08+release .35 | DEFECTS #6 | amount 0.10, attack .15, release .20 |
| D4 | B021 128.2–129.2 s | tilt hand-off double exposure; tag fixed while tray moves ~40 px; sticker→3D swap | DEFECTS #2, ev_B021_128s.jpg | one shared camera transform; material progression |
| D5 | B021–B035 | tray/word-map labels ~13–16 px x-height at 720p (~5 px portrait) | DEFECTS #3, ev_label_size_B035.jpg | cap ≥34 px target, 27 floor (STANDARDS v1.1) |
| D6 | B001–B035 joins | music timeline jumps at 7 score joins, one −17.2 s, not bar lines | DEFECTS #4 | continuous score, bar-line edits |
| D7 | B026–B030 | low-res canoe 132×53 beside sharp boats | DEFECTS #7 | asset quality; swap 561×221 original |
| D8 | B022 133.2–139.2 s | 6 s dead hold, nothing moves during question | DEFECTS #9 | no still >3 s; cue named object |
| D9 | B035 ~229.82 s | spoken "speedboat" now has NO pulse (stray removed, correct one not yet added) | VER-J0008 F1, CND-1 next-run | one pulse per spoken mention |
| D10 | B009 ~36.6–39 s | 4 one-frame jumps (v15/v16), not re-verified at 30 fps | DEFECTS #11 | no pops |
| D11 | B016–B018, B035 | stale `why`/props text ≠ render (JSON story deviation) | VER-J0008 F2, CND-1 | JSON holds every decision; no hidden deviation |
| D12 | B036–B045 | empty fragments: no picture at all for ~55 s of narration window | P071 OBSERVE/PLAN | no still >3 s; forward build allocation |
| D13 | B007/B015/B027/B030/B036 | changed transcript lines: onsets/pulses/labels timed to old text until retimed to placed placeholder/clone | VOICE_BATCH P065/P055 | pulse peak −40..0 ms on placed clip |

Clean already (do not redo): B001–005 pops/stalls, B030 axis contrast,
B033 shutter, loudness, chip contrast, B016–020 clean-up list in CND-1.

## PLAN — ranked pending improvement jobs

Ranking: viewer impact × certainty ÷ cost/risk to consolidated work.
Each job: pending doc → observe/plan (may be short for atomic) → execute
(different worker) → verify (different worker) → condense. Locks per DISPATCH.
All branches `muse/sz-noema-<stretch>` or Ravi-assigned; never live branch.

### E1. Pulse retime + reshape sweep B007–B034 (D1+D2+D3+D9) — FAST, do first
Impact high (sync is felt), cost low (JSON-P/CUE-RETIME values only), risk low.
- Locks: b006-010, b021-025, b031-035 declared per sub-job; one stretch at a time.
- Execute: retime say-* cues peak = stressed onset −20 ms measured on placed
  clip waveform (not Whisper word start); amount 0.10 attack 0.15 release 0.20;
  drop B032 kayak pulse; add B035 speedboat pulse at ~229.648 (refine to onset,
  confirm point at rest 229.3–230.3 s).
- Verify: JSON-first pulse table all offsets −40..0 ms, spacing ≥0.5 s, none on
  moving/entering object; validator 0 errors; identity frames outside pulse
  windows unchanged; phone frames at each peak.
- Note D13: if B007/B027/B030 placeholder takes land first, retime to those
  onsets once, not twice. Sequence with Ravi's voice placement.

### E2. Label size floor B021–B035 (D5) — biggest legibility win, medium cost
- Locks: b021-025, b026-030, b031-035 (+root if label assets shared).
- Execute: re-typeset label/chip assets to cap ≥34 px at 720p (27 floor only
  with written layout reason); re-space B031–035 13-chip word map; tray axis
  labels ink-on-tray no plaque; plaques elsewhere alpha ≥0.9.
- Verify: measured cap height on rendered 1280×720 frames per label, contrast
  ≥4.5 floor / ≥7 target, 412×915 portrait screenshots readable, no collisions
  with rays/arrows/objects, reading-time holds ≥ max(0.83 s, chars/17).
- Pushback guard: do not accept the old 22 px proposal.

### E3. B021 tilt hand-off single camera (D4) — high impact, medium risk
- Lock: b021-025 (+root if camera/space shared; additive only, report root touch).
- Execute: one shared camera warp through tilt, tag follows tray warp,
  sticker→3D as JSON cross-scale during rise; no cross-dissolve of stills.
- Verify: 30 fps 127.5–130 s frame-diff no luma step >2.5 at 5 fps sampling,
  tag-vs-tray error <2 px, identity outside window, portrait frame readable.

### E4. B036–B045 build claim question (D12) — highest viewer impact, needs Ravi allocation
Not an improvement job; it is missing picture. Plans B036-040_v3.2 / B041-045_v3
exist. If Ravi allocates one stretch to Noema tonight, this lane can observe/plan
it immediately (pending doc ready to spawn). Until then: do not touch; P071 rough
stand-ins already assume these are absent. Rough bar: moving picture, legible
narration keywords, no still >3 s, objective defects pass.

### E5. Transcript-adjustment retiming pack (D13) — transcript-only, sequence with voice
- Scope: B007, B015, B027, B030, B036 changed lines. No visual rebuild.
- Execute per line when its placeholder/clone take is placed: measure onsets,
  retime pulses/cues/labels to new words, check beat window vs speech length,
  report any needed time insert to Ravi (he serializes; B036 +≈2.6 s known).
- Verify: final_script text = placed clip transcript word-for-word; pulse
  offsets −40..0 ms; voice gaps 0.4–1.2 s; no mixed placeholder/clone in a part.
- Blocker: whole-narration Doc unreadable here (Docs not connected) — main to
  confirm Doc vs final_script.json match before execute.

### E6. Music continuity / MUSIC-EXT (D6) — root lock, Ravi-owned sequencing
- Execute only under root lock with Ravi: top-level music section, bar-line
  edits, auto-duck; extend past 240.145 s per MUSIC-EXT_v2.
- Verify: score timeline continuous except bar-line edits, duck attack/release
  per STANDARDS, loudness stays ≈−14 LUFS, no join jumps in waveform.

### E7. Small atomic pack (D7+D8+D10+D11) — FAST lane filler jobs
- Canoe asset swap 561×221 (ASSET-SWAP, lock b026-030, box unchanged).
- B022 galleon pulse in dead hold (PULSE-ADD, lock b021-025, onset-aligned).
- B009 30 fps pop check 36–40 s, fix only if reproduced (OBSERVE first).
- Stale why/props text JSON-1 edits B016–B018/B035 (lock b016-020/b031-035).
- Verify each: validator, identity outside window, before/after metric in doc.

## Locks / collision rules for this lane

- Never edit root, live branch, or B046+ fragments from this lane.
- One stretch lock at a time per job; declare cross-stretch rows in plan.
- P110 slates B046–B109: no overlap with B001–B045 jobs above.
- Waiting >2 min on lock/render/review: pause in doc, release worker, next job.
- Heavy renders serialized; fast JSON checks never wait behind heavy renders.

## Risks / questions for Ravi (via main, HQ)

1. Allocation: may Noema claim B036–B040 or B041–B045 build tonight (E4), or
   are they yours/another lane's? P071 stand-ins get replaced either way.
2. Voice sequencing: when do B007/B015/B027/B030/B036 placeholder takes land?
   E1/E5 retiming should happen once, on the placed take.
3. Whole-narration Doc (review-clips, 04:09 EST) vs final_script.json: confirm
   identical wording; Docs connector is not connected on my machine.
4. Music: is MUSIC-EXT/F10 yours tonight, or may I take E6 under root lock?
5. Label floor: confirm 34/27 px STANDARDS v1.1 governs B021–B035 fixes
   (superseding DEFECTS 22 px proposal) — I am planning to 34/27.

## Timing

- OBSERVE/PLAN audit start: 2026-12-11 05:13:44 EST.
- Repo live-fragment audit: worker dispatched, results appended below when returned.

## Appendix — live repo audit (worker, 2026-12-11 05:14–05:18 EST)

Full evidence: `earlier-repo-audit.md` (same folder). Live head `fca64fb`
(tooling-only since `a7d3709`); root duration 825.768 s, 30 fps, 1280×720.

Confirmed / sharpened:
- **B036–B045 empty AND silent: 240.145–296.985 s (56.84 s).** No nodes,
  signals, cues, tracks, assets, or audio_runs; root audio jumps audio-7 →
  voice-b046-050; score ends 240.145. The earlier part breaks at B036, not
  B046. This strengthens E4: allocation for B036–B045 is the single biggest
  earlier-part decision tonight. Transcript-only adjustments do not cover a
  57 s silent gap — pushback to Ravi/main if morning plan assumes otherwise.
- b031-035 still-risk key gaps: 5.90 s (227.57–233.47, B035), 4.17 s, 3.63 s,
  3.37 s; keys end 2.58 s before B035 ends. Keys ≠ visible motion, so verify
  on frames before calling these stills; B035 gap overlaps D9 pulse fix window.
- Pulse spacing defect confirmed live: canoe 199.295 → kayak 199.655 = 0.36 s;
  all 5 b031-035 pulses amount 0.15 (standard 0.10), attack 0.08/release 0.35.
- Voice b031-035: no clip in B031; B032 clips overlap −0.64..−0.165 s
  (crossfade or double-voice risk — listen in VERIFY); 0.074 s gap before
  voice-033b is below the ~0.4 s floor.
- Pop/jump flags: opacity Δ0.916 in one frame at 208.65 s; y 14.3 px/frame ×3
  at 219.18 s. Frame-check in E7 observe pack.
- Labels not JSON-verifiable in b031-035 (no label nodes/size/contrast in
  fragment); root label assets only size/longer-history/more-recent — no
  history/speed. E2 must measure on rendered frames.
- b021-025 is 1,137,650 B, 2.7× next largest fragment. Investigate
  baked/duplicated data before E3 tilt work (JSON-first rule: if it is baked
  plates, that is a defect, not just size).

Blocker (decision for main/Ravi, not Hadi): shallow clone of live repo was
flagged by runtime execution-risk notice; worker did not parse cloned
b001–b030 JSON. b001–b030 look built by size (90 KB–1.14 MB) but still/pulse/
label/pop status is unverified. Needed: approval to process cloned fragment
JSON as data only (no code execution), or another content route. Until then
do not claim B001–B030 audited; E1/E2/E3 plans rest on DEFECTS/VER evidence.

Status: OBSERVE/PLAN audit complete 2026-12-11 05:18 EST. Next: main/Ravi
allocation on E4 (B036–B045) and E1 sequencing vs voice placement; then
separate EXECUTE workers per ranked job. This lane pauses here, doc is the
working memory to resume from.
