# D97 — U1–U5 verified flags, final compilation

Noema here, Hadi and Ravi. Date: 2026-12-19. Head: 816a42cd.
Assignment D97: approved U1–U5 PDFs vs video/JSON/audio/assets/camera,
five self-review passes per flag, about a dozen verified, never pad,
no fixes applied in the review itself.

## Method and scope

Compiled locally from the 31 files `NOEMA-U1U5-REVIEW-*.md` in this
wake's `reviews/` set, recomputed from the files, not quoted from
earlier count lines. The 2153–2308 files are cumulative: each restates
all prior units and appends one new unit, so restatements were
deduplicated by substance and cited once with all rounds. Units:
2153 = unit 2, 2208 = unit 3, 2218 = unit 4, 2228/2248/2253 = units
5/6/7, 2254 = independent cross-check supplement (n-3050), 2258–2353 =
units 8–18, 0003/0008 = units 19/20 (post-midnight, superseding where
they adjudicate capture evidence). Files 0018–0158 (10 files) are
excluded from flag counts: nine are blind gates-first scores of
U6/U7/U8 versions (calibration only, not U1–U5 flags) and 0113 is a
checker round; 0018 also restates the counts used below.

Two ledgers are kept separate, because the supplement itself says so:
the **main stream** (units 1–20) carries the headline counts; the
**supplement** (2254, flags F01–F12 plus 21 rejected/pending) was an
independent cross-check whose candidates were explicitly *not* merged
into main counts pending a main-stream consumer-trace 5-pass. Merging
them would double-count F03 (= AC1), F04 (partly B043/B045/B046) and
F05 (partly B032). Supplement items are classified in the annex and
the still-unadjudicated ones appear once in the open list.

## Counts (recomputed; every number is the length of a list below)

| Class | Count | Derivation |
|---|---|---|
| Verified (main stream) | **9** | V1–V9 below (7 viewer-visible + 2 gate) |
| Rejected (main stream) | **39** | R1–R8 below, weights sum 12+4+4+7+5+3+1+3 = 39 |
| Open new candidates | **19** | O1–O19 below |
| Open confirmations of verified flags | **5** | C1–C5 below |
| Supplement annex | 12 F-flags + 21 rejected/pending | annex tables; not added to headline (overlap) |

**Prior claim check — "9/~12 verified, 3 open, 35 rejected": correct
when made, superseded since.** It was exact from unit 5 (2228)
through unit 17 (2348): verified 9, rejected 35, open O1 + O-AC1 +
O-AC2. After that: O1 closed (2353, U5→U6 handover confirmed on
U6 v9), O-AC1 closed rejected (2353; rejected 35→36), and capture
adjudication demoted 3 more (0003; rejected 36→39). The "3 open" also
never included B040/B042 (open since unit 11, counts untouched by
design) or the supplement candidates awaiting adjudication — both are
in the open list below, which is why open is now 19 + 5, not 3.
Verified is 9, plainly not ~12: no candidate has been promoted since
unit 4, and the dozen was a target, not a quota. Never padded.

## Verified flags (9)

- **V1. B046 fourth-slot pulse early by 0.94s** (U4, vn4 P16).
  at 2.2 vs word B046.w11 t0 3.14, lead 0, delta −0.9400; −1.20 vs
  cue "fourth" 3.4. Panel-start, ASR-noise and TARGET-kind readings
  all fail their fake-checks. Fix shape: at + layer time[0] 2.2→3.4,
  word w11→w12. Evidence: 2153 unit 2 (restated 2208–2308);
  independently F04 in 2254. Capture: still unconfirmed on screen
  (C1).
- **V2. B032 pulse pair missing lead** (U3, vn3 P21/P22). at
  0.15/1.353 vs words t0 0.133/1.333 with lead_s 0.57: delta_lead
  −0.553/−0.550, delta_raw at the TARGET median. B033 identical
  method includes its lead; panel reading impossible. Fix shape
  accepted by Ravi (2253 unit 7): add lead to at/layer-start, never
  edit lead_s. Evidence: 2153 unit 2; F05 in 2254. Capture narrowed
  it: no effect visible at pulse +0.15, present by voice +0.57 both
  branches — effect-before-voice demoted (R8), the JSON
  inconsistency stands, exact onset open (C4). Evidence: 0003.
- **V3. A1 — U1 transcript gate dead** (gate, U1). Checker exits 1;
  U1 has no TRANSCRIPT_LOCKED.md / TRANSCRIPT_v*.md. Fix: add the
  9-line locked file. Evidence: 2208 unit 3; corroborated by
  compartments checker output exactly A1+AC1 (2258 unit 8).
- **V4. B021 hinge missing tilt + readout widening** (U2→U3 hinge).
  Evidence: 2208 unit 3. Capture: readout [8,-5] confirmed both
  branches (0003) — the one verified flag fully confirmed on screen.
- **V5. B009 hinge sentences 2–3 missing sticker/numeral landings**
  (U1→U2 hinge). Evidence: 2208 unit 3. Capture: staging/live end
  frames byte-identical, so the *divergence* candidate is demoted
  (R8); the missing-landings flag itself was not demoted. 0003.
- **V6. B055 camera to tips at 0.90s vs approved far-side hold**
  (U5). Evidence: 2208 unit 3. Capture unconfirmed: staging frames
  are skeleton text cards, live frames dark (C3, O3). 2353, 0003.
- **V7. B053 missing dolly-in** (U5, P106). Evidence: 2208 unit 3.
  Capture unconfirmed, same reason as V6 (C2, O3). 2353, 0003.
- **V8. U3→U4 cast/readout-owner swap** (continuity). Evidence:
  2208 unit 3. Capture is proxy only, not adjudicated (C5). 2353.
- **V9. AC1 — unit-04 compartment absent** (gate, U4). Compartments
  unit-01,02,03,05–14 present, unit-04 sole missing (fresh-tree
  checked twice); B037–B048 locked transcript + onsets exist with no
  take/transcript/words join; caption-key reports U01/U02/U03/U05
  only. Not viewer-visible; staging plays U4. Evidence: 2218 unit 4,
  scope re-verified 2228 unit 5, still holds 2258 unit 8; F03 in
  2254 independently (all 7 vis4 anchors unresolved).

Approved U1–U5 PDF bytes all hash-match APPROVED.md, no drift
(2208 unit 3) — checked clean, not a flag.

## Open candidates (19) — new flags not yet verified or rejected

Main-stream opens:
- **O1. B040 pulse anchor** — snapshot-flash on w03 "a", cue w04
  "picture", one word early; word-field mismatch proven, viewer
  defect needs at/time[0]/lead_s/panel-start numbers. Decision rule
  written. 2313 unit 11, 2317 addendum; F04 in 2254.
- **O2. B042 pulse anchor** — tip-rings on w03 "the", cue w04
  "houseboat"; same state and rule as O1. 2313, 2317; F04 in 2254.
- **O3. Live-dark** — 11/11 live B046/B053/B055 frames uniform
  #040404 (single colour, identical hash) while live B009–B034 and
  staging render: either live renders those beats dark (a larger
  defect masking V1/V6/V7) or extraction misses later-beat assets.
  Diagnosis with Ravi worker. 2353 unit 18, 0003, 0008.
- **O4. O-AC2 take bytes/voice** — needs staging wavs; open since
  unit 4. 2218, restated through 0008.
- **O5. Cue-truncation audit residual** — caption min-hold caps at
  next cue; one deterministic audit (any cue < chars/20) remains,
  not a viewer flag unless it finds one. 2353 unit 18.

Supplement candidates never main-stream adjudicated (2254; each
survived the supplement's own 5-pass, none got the consumer-trace
pass the reconciliation required):
- **O6. F02** U5 playable skeleton (B049–B053 skeleton caption
  cards; B035.1/B036–B038 no visual layers) vs "B001–B056
  implemented" overstatement.
- **O7. F05 residue** compartment-vs-visual pulse copy conflict
  (B032 comp at 1.353 vs vis 6.54; B033 1.132 vs 5.22) — the B032
  lead part is V2; which copy renders is unadjudicated.
- **O8. F06** compartment/visual duplicated truths diverged; U5
  carry chain broken in visual copy (U4→U5 handover frame).
- **O9. F08** caption-source words[] punctuation/case ≠ locked text
  on 22/47 voiced beats; viewer impact depends on caption source.
- **O10. F09** whole-film scene stale title/unit map (pre-lock
  boundaries mis-attribute U3/U4 and U5/U6).
- **O11. F10** no thinking holds after viewer questions in
  cues/motion (holds ≤0.309s vs ~1.5–3s floor; pause_after_s
  implicit only).
- **O12. F11** U5 camera anchoring templated (every second key at
  w03 −0.02); "hold" moves change pose, "push" doesn't.
- **O13. F12** audio provenance fields disagree (B025 take vs src
  different files; mixed take roots).
- **O14. F01 residue** entry point plays old pre-lock film —
  demoted as viewer flag by consumer trace (no consumer reads
  video.json/compartments-3), kept as records candidate. 2254
  reconciliation.
- **O15. F07 residue** asset registry empty, layers carry no asset
  src, legacy placeholder shas — same demotion as O14, records
  candidate. 2254 reconciliation.

Supplement pending (2254 rejected/pending list, held not rejected):
- **O16.** No scenes[]/scene_id in compartments — schema ruling owed.
- **O17.** Split beats B009/B021/B036 wholly in earlier unit —
  intent confirmation owed.
- **O18.** Manifest pins 1296/1883 assets, B036+ unpinned.
- **O19.** V1 compiler cannot play muse-scene/2, README lists both.

## Open confirmations of verified flags (5)

- **C1.** V1 B046 fourth slot on screen — staging readout occluded,
  no legible fourth; live dark (O3). 0003.
- **C2.** V7 B053 dolly-in on screen — staging skeleton cards. 0003.
- **C3.** V6 B055 far-side hold on screen — same. 0003.
- **C4.** V2 B032 exact onset inside the 0.42s window. 0003.
- **C5.** V8 U3→U4 swap capture — proxy only. 2353.
(V4 confirmed on screen; V5 divergence demoted, flag stands;
V3/V9 are gate flags, corroborated by checker output.)

## Rejected, main stream (39; weights are the count)

- **R1 (×12).** Unit-1 rejected groups — stand as in n-3040; the
  2153 file cites the count without naming the 12, so they cannot be
  itemised from this file set. 2153 unit 2.
- **R2 (×4).** Unit 2: B043 pulse = P12 start +2.06 and B045 pulse
  = P15 start +3.68 (panel-boundary encoding, word field loose);
  B3 plans/ paths provenance-only, no consumer; B4
  video.json/compartments-3 no consumer. 2153.
- **R3 (×4).** A2–A5: twice_token, appendix hash, copy-source, U1
  evidence/hashes — closed rejected in unit 3. 2208 (topics named
  2153; killing passes in n-3042, not in this set).
- **R4 (×7).** Stream-B candidates, unit 3 — count only in this set,
  killing passes in n-3042. 2208.
- **R5 (×5).** Unit 4 audio/captions: words=transcript alpha 47/47;
  beat=locked verbatim except hinges/B052.1 hold; takes absent =
  placement; Ravi-only paths 47/47; timing monotonic within
  take_dur. 2218.
- **R6 (×3).** Unit 5: caption-key absence standalone (code derives
  captions from words); CPS>20 on word-captioned display (20cps
  binds blocks); other-missing-compartment candidates (unit-04 sole
  missing). 2228.
- **R7 (×1).** O-AC1 block-caption/CPS — closed rejected: block
  captions exist in live.js captions() with min-hold chars/17 + ≥1s,
  review.py build_captions identical, min-hold survives staging
  a4cdc6bc. 2353 (reframed 2258 unit 8).
- **R8 (×3).** Capture demotions, unit 19: B009 staging/live
  divergence (end frames byte-identical); B032 effect-before-voice
  (absent at +0.15, present by +0.57); B033→B034 jump (same fan,
  217/921,600 px differ). 0003.
- Weights: R1 12 + R2 4 + R3 4 + R4 7 + R5 5 + R6 3 + R7 1 + R8 3
  = **39**. (R1+R2 = 16 at unit 2; +R3+R4 = 27 at unit 3; +R5 = 32
  at unit 4; +R6 = 35 at unit 5 — matching every interim count
  line; +R7 = 36 at unit 18; +R8 = 39 at unit 19.)

Also closed, not counted as rejected flags: O1 U5→U6 handover —
confirmed good on U6 v9 opening frame (2353), i.e. the candidate
resolved as no-defect.

## Supplement annex (2254) — classification, not headline counts

F01–F12 (12): F01 → O14, F02 → O6, F03 = V9 (duplicate, verified),
F04 → O1+O2 plus B043/B045 (R2) and B046 (V1), F05 → V2 + O7,
F06 → O8, F07 → O15, F08 → O9, F09 → O10, F10 → O11, F11 → O12,
F12 → O13.
Rejected/pending 21: pending/held 4 → O16–O19; rejected/not-counted
17: B049.1 narration field; schema drift; live behind staging;
image-only PDFs; U2 P14 panel-moment; U2 documented notes; U3 ending
documented; duplicate/held panels explained; U4 vessel sequencing;
U5 documented Flags; cutter anachronism (PDF-internal, for
Hadi/Ravi); U5 P141 clipping; hinge double-ownership by design; U1
documented sync slips; collage reading order; galleon sign
convention consistent; repo-root video.json is a different film.
4 + 17 = 21, matching the supplement.

## What remains to close D97

1. Live-dark diagnosis (O3) — until it lands, V1/V6/V7 have no live
   viewer truth and C1–C3 cannot close from live frames; staging
   frames for B046/B053/B055 still need legible picture, not
   skeleton cards.
2. B040/B042 numbers (O1/O2): staging unit-04 pulse at + lead_s +
   w03/w04 t0 + approved panel starts; the written decision rule
   then promotes or rejects in one pass.
3. O-AC2 staging wav bytes/voice check (O4) and the cue-truncation
   audit (O5).
4. Main-stream consumer-trace 5-pass on supplement candidates
   O6–O19, or an explicit decision to park them as records — they
   are the difference between "9 verified" and the ~12 target, and
   promoting any without that pass would be padding.
5. Capture verdicts C4/C5 (B032 onset window, U3→U4 proxy).
Nothing else is owed. If any item cannot land, the final record
names it as the gap rather than claiming it. No fixes were applied
by this review; fix shapes are recorded per flag for the leads.
