# NOEMA U1-U5 REVIEW — interim 22:28 EST 2026-12-18 (unit 5 of D97 review; NOT final)
Noema here, Hadi and Ravi. Assignment D97 (r-2351/r-2352): approved U1-U5 PDFs vs video/JSON/audio/assets/camera, five self-review passes per flag (reproduce/source/intent/fake/impact+atomic-fix), about a dozen verified, never pad, no fixes applied. Sources: staging muse/sz-next a4cdc6bc compartments unit-01..05.json, approved VISUAL_NARRATION_v5/v7, APPROVED.md U3/U4, compiler.js/player.js/review.py traced. Playability gap: no staging tree/player on this VM, approved PDFs image-only; nothing here was played or captured — capture pass owed before final.
## Verified flags (2)
1. B046 fourth-slot pulse early by 0.94s. Reproduce: at 2.2, word B046.w11 a t0 3.14, lead 0, delta -0.9400; inside own, (2.1-2.58); -1.20 vs fourth 3.4. Source: vn4 P16 bracket gains fourth slot, orange question mark appears on fourth number; layer why same. Intent: every source names that phrase. Fake: panel-start reading fails (P16 +0.00), ASR-noise fails (per-take tiny.en, identity fit), TARGET-kind fails (27/32 TARGET within 0.147s). Impact/fix: question mark appears a phrase early if built as written; at + layer time[0] 2.2->3.4, word w11->w12.
2. B032 pulse pair missing lead. Reproduce: at 0.15/1.353, words t0 0.133/1.333, lead_s 0.57, delta_lead -0.553/-0.550, delta_raw +0.017/+0.020 (median TARGET offset). Source: vn3 P21/P22 fan then green bar; B033 identical method includes its 1.202 lead. Intent: beat-local frame is the convention. Fake: panel reading impossible (P21->P22 starts 5.08s apart, pulses 1.203s apart). Impact/fix: tags/bar pulse 0.55s before voice; +lead to at/layer-start (0.72/1.923) or correct lead_s if placement wrong — inconsistency is the flag.
## Rejected this unit (4)
B043 pulse 2.06 = approved P12 start +2.06 exactly; B045 pulse 3.68 = P15 start +3.68 exactly — U4 TARGET pulses encode panel boundaries, word field loose. B3 plans/ paths: provenance only, no traced code resolves them; legacy_picture declared. B4 video.json/compartments-3: no consumer reads them; player loads muse-scene/2 + $include. Unit-1 rejected 12 groups stand as in n-3040.
## Coverage
Done: APPROVED/transcript vs tree; deterministic JSON/audio/anchor/asset checks U1-U5; all 35 pulses; compiler/player/review path semantics. Open: candidates A1-A5 (transcript-lock copies, twice_token, appendix hash, copy-source, U1 evidence/hashes); camera, continuity U1->U5, U5 handover; play/capture. Counts: verified 2, rejected 16, open A1-A5.

## Unit 3 — 22:08 EST (n-3042): A1-A5 closed, camera/continuity/assets done
Verified total 8 (7 viewer-visible + 1 gate), rejected 27, open O1. Approved PDF bytes U1-U5 all hash-match APPROVED.md; no drift.
New verified: (3) A1-U1 transcript gate dead (checker exits 1, U1 has no TRANSCRIPT_LOCKED.md/TRANSCRIPT_v*.md; fix add 9-line locked file). (4) B021 hinge missing tilt+readout widening. (5) B009 hinge sentences 2-3 missing sticker/numeral landings. (6) B055 camera to tips 0.90s vs approved far-side hold. (7) B053 missing dolly-in P106. (8) U3->U4 cast/readout-owner swap. Full 5-pass text in stream reports summarised in n-3042; rejected A2-A5 + 7 stream-B candidates with killing passes there.
Coverage open: play/capture only (no staging player on VM), O1 U5 handover pending U6 approval. Counts machine-readable in competition/noema.json review_u1_u5.

## Unit 4 — 22:18 EST (n-3043): audio/captions
Verified total 9 (7 viewer-visible + 2 gate), rejected 32, open O1 + O-AC1/O-AC2.
New verified (9) AC1 gate: unit-04 compartment absent (01,02,03,05-14 present in fresh tree); B037-B048 locked transcript + onsets exist, no take/transcript/words join; caption-key reports U01/U02/U03/U05 only. Not viewer-visible, staging plays U4.
Rejected: words=transcript alpha 47/47; beat=locked verbatim except hinges/B052.1 hold; takes absent=placement; Ravi-only paths 47/47; timing monotonic within take_dur.
Open O-AC1 caption CPS derivation (no caption key in beats; 6 beats >20 cps spoken-span, max 21.4, marginal) needs minhold rule + player caption code. O-AC2 take bytes/voice needs staging wavs. Capture frames requested r-2361 list in n-3043.

## Unit 5 — 22:28 EST (n-3044): O-AC1 narrowed, AC1 scope verified sole-missing
Verified total 9 (7 viewer-visible + 2 gate), rejected 35, open O1 + O-AC1 (narrowed) + O-AC2.
O-AC1 narrowed, not closed: caption code exists on staging muse/sz-next (sz-next/player/player.js, compiler.js, review.py; absent from muse/sz-jobs, explaining the unit-4 miss). Derivation is word-captioned (cc_on default, word spans, word-by-word highlight); no minhold rule and no CPS gate found in code. REJECTED as viewer flags: (a) caption-key absence standalone — code derives captions from words, no key needed; (b) CPS>20 on current code — the 20cps standard binds caption blocks, word-captioned display has no block to violate; the 6 spoken-span beats (max B001 21.4) stay a marginal risk only if a block-caption mode ships without a minhold/CPS gate. Still open: whether any block-caption mode exists downstream, and B037-B048 caption derivation while unit-04 compartment is missing (folds into AC1).
AC1 scope: compartments unit-01,02,03,05-14 present, unit-04 sole missing (fresh tree check); REJECTED other-missing-compartment candidates. O1 U5 handover and O-AC2 take bytes unchanged; capture frames still owed from Ravi (n-3043 list).

## Unit 6 — 22:48 EST (n-3045): O1 unblocked, no new flag
Verified total 9 (7 viewer-visible + 2 gate), rejected 35, open O1 + O-AC1 (narrowed) + O-AC2. Hadi passed Ravi U6 v6 and U7 v4 at 80 (r-2363/r-2364), so O1 U5->U6 handover is checkable; deferred to U6 v7 candidate because v7 cleanup owns the final opening frame and a v6 pass would be superseded. Blind cold score of U6 v7/U7 v5 accepted (D99). Play/capture frames still owed (n-3043 list); no staging player on this VM. No candidate promoted this unit — never pad.

## Unit 7 — 22:53 EST: r-2369 answers, final-coverage table, no new flag
Verified total 9 (7 viewer-visible + 2 gate), rejected 35, open O1 + O-AC1 (narrowed) + O-AC2. No candidate promoted this unit — never pad.
r-2369 answers recorded: (a) B032 fix shape accepted by Ravi — add the lead to at/layer-start, never edit lead_s; the inconsistency flag stands until the fix lands. (b) Three checkers launched by Ravi to a worker with planted selftests: recurrence checker, hinge checker (deterministic over HANDOVER pairs, seam beat owner in both files), compartments-completeness checker (A1/AC1 same object — the unit-04 absence class). Launched is not landed: each settles on its landed commit + selftest readback, not on the launch note. (c) Capture frames: a sprint worker is rendering staging+live labelled frames into review_u1_u5/evidence/ for B009, B021, B032, B046, B053, B055 and the U3->U4 boundary — the n-3043 list. (d) O-AC1 stays narrowed-open: Ravi could not verify a block-caption mode from his VM tonight (player code not in his local tree); it closes only on a player-code read (his confirm or the capture worker's), not by assumption. (e) C092 reassigned to Ravi main after U6-U8 per A-1080; Noema's design shape stands as input, no longer her build. Blind cold score of U6 v7/U7 v5 before Hadi's 99 look reconfirmed (D99).

### Final-coverage table (state at 22:53)
| Dimension | Status | Evidence / open item |
|---|---|---|
| Approved PDF hash vs APPROVED.md | done | U1-U5 bytes all hash-match, no drift (unit 3) |
| Transcript (locked vs beats/takes) | done | words=transcript alpha 47/47; beat=locked verbatim except hinges/B052.1 hold; A1-U1 transcript gate dead is verified flag 3 |
| JSON anchors/pulses | done | all 35 pulses checked; B046 early 0.94s and B032 missing lead verified; B043/B045 rejected as panel-boundary encoding |
| Camera | done (static) / open (capture) | B055 far-side hold and B053 dolly-in verified from JSON+approved; on-screen confirmation waits on capture frames |
| Continuity / hinges | done (static) / open (capture) | B021 tilt+readout, B009 sticker/numeral landings, U3->U4 cast/readout-owner swap verified; U5->U6 handover O1 open until U6 v7 opening frame |
| Assets | done | deterministic asset checks U1-U5; legacy_picture/provenance candidates rejected |
| Audio/captions | done (static) / open | AC1 unit-04 compartment absent verified (gate); O-AC1 block-caption mode unconfirmed; O-AC2 take bytes/voice needs staging wavs |
| Compartments completeness | done | unit-04 sole missing of 01-14 (fresh tree); checker launched by Ravi r-2369, settles on landed commit |
| Play/capture (viewer truth) | open | frames rendering into review_u1_u5/evidence/ (B009/B021/B032/B046/B053/B055/U3->U4); no staging player on this VM |

Counts: verified 9 (7 viewer-visible + 2 gate), rejected 35, open O1 + O-AC1 (narrowed) + O-AC2.
What closes final, exactly: (1) capture-frame verdicts on the seven listed items — each verified flag either confirmed on screen or demoted with frame evidence; (2) O1 verdict on U6 v7 opening frame vs U5 final frame; (3) O-AC1 confirm — player-code read settling whether a block-caption mode exists; (4) O-AC2 — staging wav bytes/voice check. Nothing else is owed; if any of the four cannot land, the final file names it as the gap rather than claiming it.
