# Unit 3 APPLY wave (UNIT03-APPROVED-1213, 2026-12-13 21:45 EST)

Released by Hadi's approval of the Unit 3 storyboard v5 at 100% (2026-12-13 21:27 EST, plans/context/units/unit-03/APPROVED.md). Reference: `plans/context/units/unit-03-APPROVED-v5.pdf` sha256 550d38bdc50109416dad65339834aeb5cb2f8643b87f800014c85169a8eef721, 19 pages, 31 panels, fresh 31/31, Noema cross-check credited. Panel data: unit-03/desc_v5.json (live v97 screen clock + beat-local). Pattern: Unit 1 wave (unit-01/APPLY_WAVE.md, rows 7168-7208). Storyboard = anchor; beat files, JSON and assets change to match it. Scope B021 s2 – B036 s1.

Last-1% defaults (APPROVED.md): B035.1 picture = panels as shown (shimmer/glint stays a proposal); P31 = staged B036 frame.

## Rows

| row | id | beat | lane | status | target | gate |
|---|---|---|---|---|---|---|
| 27217 | UPDF-APPLY-U03-1 | B021 | context | pending | `plans/context/B021.md` | - |
| 27257 | UPDF-APPLY-U03-2 | B022 | context | pending | `plans/context/B022.md` | - |
| 27297 | UPDF-APPLY-U03-3 | B023 | context | pending | `plans/context/B023.md` | - |
| 27337 | UPDF-APPLY-U03-4 | B024 | context | pending | `plans/context/B024.md` | - |
| 27377 | UPDF-APPLY-U03-5 | B025 | context | pending | `plans/context/B025.md` | - |
| 27417 | UPDF-APPLY-U03-6 | B026 | context | pending | `plans/context/B026.md` | - |
| 27457 | UPDF-APPLY-U03-7 | B027 | context | pending | `plans/context/B027.md` | - |
| 27497 | UPDF-APPLY-U03-8 | B028 | context | pending | `plans/context/B028.md` | - |
| 27537 | UPDF-APPLY-U03-9 | B029 | context | pending | `plans/context/B029.md` | - |
| 27577 | UPDF-APPLY-U03-10 | B030 | context | pending | `plans/context/B030.md` | - |
| 27617 | UPDF-APPLY-U03-11 | B031 | context | pending | `plans/context/B031.md` | - |
| 27657 | UPDF-APPLY-U03-12 | B032 | context | pending | `plans/context/B032.md` | - |
| 27697 | UPDF-APPLY-U03-13 | B033 | context | pending | `plans/context/B033.md` | - |
| 27737 | UPDF-APPLY-U03-14 | B034 | context | pending | `plans/context/B034.md` | - |
| 27777 | UPDF-APPLY-U03-15 | B035 | context | pending | `plans/context/B035.md` | - |
| 27817 | UPDF-APPLY-U03-16 | B035.1 | context | pending | `plans/context/B035.1.md` | - |
| 27857 | UPDF-APPLY-U03-17 | B036 | context | pending | `plans/context/B036.md` | - |
| 27897 | UPDF-VERIFY-U03-ANCHORS | B021-B036 | reviews | waiting-apply | `plans/context/units/unit-03/VERIFY.md` | - |
| 27937 | UPDF-VERIFY-U03-FRAMES-1 | B021-B025 | reviews | pending | `plans/context/units/unit-03/VERIFY.md` | - |
| 27977 | UPDF-VERIFY-U03-FRAMES-2 | B026-B030 | reviews | pending | `plans/context/units/unit-03/VERIFY.md` | - |
| 28017 | UPDF-VERIFY-U03-FRAMES-3 | B031-B035 | reviews | pending | `plans/context/units/unit-03/VERIFY.md` | - |
| 28057 | UPDF-VERIFY-U03-FRAMES-4 | B035.1-B036 | reviews | pending | `plans/context/units/unit-03/VERIFY.md` | - |
| 28097 | AUDIO-U03-B025-RAVI | B025 | noema | pending | `system/scenes/section-zero/b021-025.json` | - |
| 28137 | AUDIO-U03-B026-RAVI | B026 | noema | pending | `system/scenes/section-zero/b026-030.json` | - |
| 28177 | CLONE-U03-B025-B026-B032-05 | B025,B026,B032 | noema | parked | `"assets/audio/voice (final clone takes B025, B026, B032-05)"` | FINAL-RUN |
| 28217 | AUDIO-U03-B032-TAILS | B032 | noema | pending | `system/scenes/section-zero/b031-035.json` | - |
| 28257 | LAYER-U03-B035-SLIDE | B035,B035.1 | noema | pending | `system/scenes/section-zero/b031-035.json` | AUDIO-BASE-100 |
| 28297 | UALT-U03-B032-CONTRAST | B032 | context | pending | `plans/context/units/unit-03/ALT_B032_CONTRAST.md` | - |

## Order
1. Beat-file anchors 27217-27857 (context lane, muse/sz-jobs, context only) run now, in parallel; they need only the approved sha.
2. 27897 UPDF-VERIFY-U03-ANCHORS flips to pending when all 17 anchors are done; different fresh worker (R18).
3. Frame VERIFY 27937/27977/28017/28057 (reviews) read staging now, read-only, one render at a time (render_slot.sh). A FAIL names its owning defect row or mints <id>-R.
4. Audio fixes (noema execute): 28097 B025 + 28137 B026 Ravi takes of the locked wording now (audio base, not gated); 28217 B032 silent tails now. Re-run the matching frame/ASR VERIFY rows after they land.
5. 28177 clone re-takes B025/B026/B032-05 parked waiting_for FINAL-RUN (owner Hadi). B032-05 ear check / acceptance stays with existing row 24722 AUDIO-ASR-WORDS (not duplicated).
6. 28257 B035 slide split: scene-JSON visual write, held waiting_for AUDIO-BASE-100.
7. 28297 UALT contrast-line alt panels for row 9109 (context) any time; never changes the approved default A.

## Found, not minted (with reason)
- Existing open rows on B021–B036 (CTX-AUD/ASSET/CLK/HAND/L, ATOM caption-time 6971–6996, RECIPE-STYLE 3011–3013, TX-B035-BRIDGE 9221/12701, ALT-SELECT 5442–5459 waiting-hadi) keep their rows; their workers must now check against the approved PDF (src APPROVED.md). Not duplicated.
- B032-05 'Yeah' for 'Yet': owned by 24722 AUDIO-ASR-WORDS (claimed, dispatcher).
- B036 wording (AUDIO-BASE-100 row 24562) belongs to the audio-base defect set; B036 s1 anchor here only.

## Sources
unit-03/APPROVED.md, desc_v5.json (panels, overlaps, clock_note), consolidation_v5.json (FILM DEFECTS), fresh_check_v5.md, fresh_status.json, NOEMA cross-check (Drive 1cEugCqZ0UACIIC1MjVUA-36pKsAtkDJM), unit-01/APPLY_WAVE.md + VERIFY.md (pattern).
