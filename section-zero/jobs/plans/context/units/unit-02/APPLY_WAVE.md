# Unit 2 APPLY wave (UNIT02-APPROVED-1213, 2026-12-13)

Released by Hadi's approval of the Unit 2 storyboard v5 at 100% (2026-12-13 21:48 EST, plans/context/units/unit-02/APPROVED.md). Reference: `plans/context/units/unit-02-APPROVED-v5.pdf` sha256 b07e4a918420ea08b0b6bae0efc36868c1f1562a592e41d0c106d6c34620e1fe, 16 pages, 25 panels (P7 retired), P8–P14 NEW VISUAL quoted "twice" token. Panel data: unit-02/desc_v5.json. Pattern: unit-03/APPLY_WAVE.md. Scope B009 s2 – B021 s1.

## Rows

| row | id | beat | lane | status | target | gate |
|---|---|---|---|---|---|---|
| 29005 | UPDF-APPLY-U02-1 | B009 | context | pending | `plans/context/B009.md` | - |
| 29092 | UPDF-APPLY-U02-2 | B010 | context | pending | `plans/context/B010.md` | - |
| 29132 | UPDF-APPLY-U02-3 | B011 | context | pending | `plans/context/B011.md` | - |
| 29172 | UPDF-APPLY-U02-4 | B012 | context | pending | `plans/context/B012.md` | - |
| 29212 | UPDF-APPLY-U02-5 | B013 | context | pending | `plans/context/B013.md` | - |
| 29252 | UPDF-APPLY-U02-6 | B014 | context | pending | `plans/context/B014.md` | - |
| 29292 | UPDF-APPLY-U02-7 | B015 | context | pending | `plans/context/B015.md` | - |
| 29332 | UPDF-APPLY-U02-8 | B016 | context | pending | `plans/context/B016.md` | - |
| 29372 | UPDF-APPLY-U02-9 | B017 | context | pending | `plans/context/B017.md` | - |
| 29412 | UPDF-APPLY-U02-10 | B018 | context | pending | `plans/context/B018.md` | - |
| 29452 | UPDF-APPLY-U02-11 | B019 | context | pending | `plans/context/B019.md` | - |
| 29492 | UPDF-APPLY-U02-12 | B020 | context | pending | `plans/context/B020.md` | - |
| 29532 | UPDF-APPLY-U02-13 | B021 | context | pending | `plans/context/B021.md` | - |
| 29572 | UPDF-VERIFY-U02-ANCHORS | B009-B021 | reviews | waiting-apply | `plans/context/units/unit-02/VERIFY.md` | - |
| 29612 | UPDF-VERIFY-U02-FRAMES-1 | B009-B012 | reviews | pending | `plans/context/units/unit-02/VERIFY.md` | - |
| 29652 | UPDF-VERIFY-U02-FRAMES-2 | B013-B015 | reviews | pending | `plans/context/units/unit-02/VERIFY.md` | - |
| 29692 | UPDF-VERIFY-U02-FRAMES-3 | B016-B018 | reviews | pending | `plans/context/units/unit-02/VERIFY.md` | - |
| 29732 | UPDF-VERIFY-U02-FRAMES-4 | B019-B021 | reviews | pending | `plans/context/units/unit-02/VERIFY.md` | - |
| 29772 | LAYER-U02-TWICE-TOKEN | B013-B015 | noema | pending | `system/scenes/section-zero (B013–B015 fragment)` | none (AUDIO-BASE-100 released, see note) |

## Order
1. Beat-file anchors 29005–29532 (context, muse/sz-jobs) now, in parallel.
2. 29572 anchors VERIFY flips to pending when all 13 anchors are done; different fresh worker.
3. Frame VERIFY 29612/29652/29692/29732 (reviews) read staging now, read-only, one render at a time. The twice token is expected absent (TARGET) until 29772.
4. 29772 LAYER twice token (noema execute), NOT held: AUDIO-BASE-100 is `status: done` + `not_a_gate` (Hadi 2026-12-14 13:04/13:13; row file unparked 13:15). Released here 2026-12-18 00:33 EST (U1/U2 audit follow-up); asset queued to staging `system/scenes/assets/unit-02/twice-token@2x.png` sha256 6cecfad1…816b6 (stage queue 1797572531553-ALIGN-U02-TWICE-ASSET). After it lands, re-run 29652 (B013–B015).
5. Visual-narration appendix for the approved PDF: row 28605 UPDF-NARR-U02 (per-panel descriptions + Visual Storytelling), approval unchanged.

## Found, not minted (with reason)
- Existing open rows on B009–B021 (CTX-CLK 1882–1894, CTX-AUD 1560/1561, CTX-ASSET 1622–1626, TX-B019 12296/12314, parked CTX-P/HAND/L) keep their numbers; their workers now check against the approved PDF (src APPROVED.md). Not duplicated.
- 9005 NEEDS-B015-TWICE-1914 (OBSERVE, done-unreviewed): context only, superseded for build by 29772.
- Ear checks B010/B020 and B015/B019 Ravi voice until FINAL-RUN: owned by the audio-base defect rows (24722 AUDIO-ASR-WORDS, 24562 wording) and FINAL-RUN gate; not duplicated.

## Sources
unit-02/APPROVED.md, desc_v5.json, fresh_check_v5.md, transcript_check, plans/context/reports/UPDF-U02-TWICE-V5.md, plans/jobs/P051-T/, unit-03/APPLY_WAVE.md (pattern).
