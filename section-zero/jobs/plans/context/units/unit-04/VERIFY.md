# Unit 4 VERIFY — approved PDF v7 (sha f9f8d28d) vs beat anchors + staging/live picture

Reference: plans/context/units/unit-04-APPROVED-v7.pdf sha256 f9f8d28dd1d788b00c9641c1e940ccb118d544d31b97c6a2aadde23155c18044 (Hadi approved 100% 2026-12-14 03:44 EST, unit-04/APPROVED.md). Panel data: unit-04/desc_v7.json. Method (TLDR-0512, fresh worker, did not write anchors): programmatic verbatim check per panel — heading, balloon text, t0/t1, frame_t, moves prefix, approved sha present in beat file (6/6 fields); picture verdict from desc_v7 film/live fields (panel image = staging muse/sz-next parity frame; live diff named with owning fix row per APPLY_WAVE.md = PASS-with-owner).

| beat | panels | anchor | picture vs approved panel | owning fix row |
|---|---|---|---|---|
| B036 | P1,P2 | PASS 6/6 fields both panels (B036.md UNIT 4 APPROVED PANEL P1/P2 verbatim vs desc_v7) | PASS-with-owner: staging parity picture matches panel; live older build, no floating grid, pre-lock take words | 37757 FILM-U04-PICTURE-B036-B039 (parked AUDIO-BASE-100); 37677 AUDIO-U04-LOCKED-WORDS |
| B037 | P3,P4 | PASS 6/6 fields both panels (B037.md P3/P4 verbatim vs desc_v7) | PASS-with-owner: staging parity picture matches; live boats not yet above/below grid, no floating grid | 37757 FILM-U04-PICTURE-B036-B039; 37877 FILM-U04-B037-RISE-TIMING (both parked AUDIO-BASE-100) |
| B038 | P5,P6 | PASS 6/6 fields both panels (B038.md P5/P6 verbatim vs desc_v7) | PASS-with-owner: staging parity picture matches; live close (risen, [6, 2, 3]) but pre-lock take words | 37757 FILM-U04-PICTURE-B036-B039 (parked AUDIO-BASE-100); 37677 AUDIO-U04-LOCKED-WORDS |
| B039 | P7 | PASS 6/6 fields (B039.md UNIT 4 APPROVED PANEL P7 verbatim vs desc_v7: balloon, live 287.35-291.21, beat-local 0.25-4.11, frame_t 290.96, moves prefix, sha f9f8d28d; unit_pdf x1) | FAIL-with-owner (rendered frame, row 41091 REV-0643-1214): staging frame plans/context/units/unit-04/evidence_v7/frame41091/08569.png (cmp_p07.jpg panel top/staging bottom; staging moment 285.630 = B039 src start 282.020484 + (frame_t 290.96 - live t0 287.35), frame 8569 @30fps, meanabs 13.684/5.37% vs panels_v7/p07.png) — same camera/tray/arrow flower, 12 tags, no cutter (cutter in B040, correct), but trireme tag still faded/translucent in staging vs solid cream in panel (ray/tag timing lags panel moment); live older build, houseboat on tray | 37757 FILM-U04-PICTURE-B036-B039 (parked AUDIO-BASE-100) |
| B040 | P8 | PASS 6/6 fields (B040.md UNIT 4 APPROVED PANEL P8 verbatim vs desc_v7: balloon, live 293.04-295.76, beat-local 0.25-2.97, frame_t 295.51, moves prefix, sha f9f8d28d; unit_pdf x1) | FAIL-with-owner (rendered frame, row 37317-R REV-0643-1214): staging frame plans/context/units/unit-04/evidence_v7/frame37317r/08685.png (cmp_p08.jpg panel top/staging bottom; staging moment 289.510 = B040 src start 287.040484 + (frame_t 295.51 - live t0 293.04), frame 8685 @30fps, meanabs 18.415/7.22% vs panels_v7/p08.png) — same camera/tray/13-ray map/tags, but snapshot card smaller and further lower-right than panel mid-shrink, and cutter tag shifted right/down from panel position (desc_v7 TARGET); live audio-only, no picture | 37797 FILM-U04-PICTURE-B040-B042 (parked AUDIO-BASE-100); 30025 FILM-U04-TAGS-V7 |

| B041 | P9 | PASS 6/6 fields (B041.md UNIT 4 APPROVED PANEL P9 verbatim vs desc_v7: balloon, live 296.48-298.92, frame_t 298.67, moves prefix, sha f9f8d28d) | PASS-with-owner: staging EXEC-B041 hold picture matches panel; live audio-only, tag placement TARGET | 37797 FILM-U04-PICTURE-B040-B042 (parked AUDIO-BASE-100); 30025 FILM-U04-TAGS-V7 |
| B042 | P10 | PASS 6/6 fields (B042.md P10 verbatim vs desc_v7: balloon, live 299.27-301.33, frame_t 301.08, moves prefix, sha f9f8d28d) | PASS-with-owner: staging EXEC-B042 selection picture matches; live audio-only, tag placement TARGET | 37797 FILM-U04-PICTURE-B040-B042 (parked AUDIO-BASE-100); 30025 FILM-U04-TAGS-V7 |
| B043 | P11,P12 | PASS 6/6 fields both panels (B043.md P11/P12 verbatim vs desc_v7: balloons, live 301.94-303.5 / 304.0-308.3, frame_t 303.25/308.05, moves prefix, sha f9f8d28d) | PASS-with-owner: staging NEW VISUAL row 11151 landed muse/sz-next 5218378 review effective yes; live audio-only, tag placement TARGET | 37837 FILM-U04-PICTURE-B043-B048 (parked AUDIO-BASE-100); 30025 FILM-U04-TAGS-V7 |
| B044 | P13 | PASS 6/6 fields (B044.md UNIT 4 APPROVED PANEL P13 verbatim vs desc_v7: balloons, live 308.7-313.32, frame_t 313.07, moves prefix, sha f9f8d28d; unit_pdf x1) | PASS-with-owner: staging NEW VISUAL row 11161 content in 11171 commit 961fcc6; live audio-only, tag placement TARGET | 37837 FILM-U04-PICTURE-B043-B048 (parked AUDIO-BASE-100); 30025 FILM-U04-TAGS-V7 |
| B045 | P14,P15 | PASS 6/6 fields both panels (B045.md P14/P15 verbatim vs desc_v7: balloons, live 314.0-317.26 / 317.68-319.14, frame_t 317.01/318.89, moves prefix, sha f9f8d28d; unit_pdf x1) | PASS-with-owner: staging NEW VISUAL row 11171 landed 961fcc6 review effective yes; live audio-only, tag placement TARGET (v7 houseboat plate 62px left) | 37837 FILM-U04-PICTURE-B043-B048 (parked AUDIO-BASE-100); 30025 FILM-U04-TAGS-V7 |
| B046 | P16 | PASS 6/6 fields (B046.md P16 verbatim vs desc_v7: balloon, live 319.97-323.69, frame_t 323.44, moves prefix, sha f9f8d28d; unit_pdf x1) | PASS-with-owner: staging NEW VISUAL row 11181 landed b087cd1 review effective yes; live audio-only, tag placement TARGET | 37837 FILM-U04-PICTURE-B043-B048 (parked AUDIO-BASE-100); 30025 FILM-U04-TAGS-V7 |
| B047 | P17 | PASS 6/6 fields (B047.md P17 verbatim vs desc_v7: balloons, live 324.17-330.03, frame_t 329.78, moves prefix, sha f9f8d28d; unit_pdf x1) | PASS-with-owner: staging NEW VISUAL row 11191 landed b087cd1 review effective yes caveats bracket occluded/trial3 under subtitle; live audio-only, tag placement TARGET | 37837 FILM-U04-PICTURE-B043-B048 (parked AUDIO-BASE-100); 30025 FILM-U04-TAGS-V7 |
| B048 | P18 | PASS 6/6 fields (B048.md P18 verbatim vs desc_v7: balloon, live 330.61-334.26, frame_t 334.01, moves prefix, sha f9f8d28d; unit_pdf x1) | PASS-with-owner: staging NEW VISUAL row 11201 landed review effective yes, hinge into Unit 5; live audio-only | 37837 FILM-U04-PICTURE-B043-B048 (parked AUDIO-BASE-100); 30025 FILM-U04-TAGS-V7 |

Rows: 37157 UPDF-VERIFY-U04-1, 37197 UPDF-VERIFY-U04-2, 37237 UPDF-VERIFY-U04-3 — verified 2026-12-14 05:17 EST TLDR-0512. No unknown diff found; no new row minted.

Rows: 37277 UPDF-VERIFY-U04-4, 37317 UPDF-VERIFY-U04-5 — verified 2026-12-14 05:39 EST rev0538-1214, different worker than APPLY/ANCHOR (R18), anchor re-measured programmatically vs desc_v7 panel 7/8 myself; picture verdict from desc_v7 film/live fields per TLDR-0512 method, staging frame NOT re-rendered this wake (partial named in rows). No unknown diff; no new row minted. token rev0538-1214

Rows: 37357 UPDF-VERIFY-U04-6, 37397 UPDF-VERIFY-U04-7, 37437 UPDF-VERIFY-U04-8 — verified 2026-12-14 05:48 EST TLDR-0542, different worker than APPLY/ANCHOR (R18), anchor re-measured programmatically vs desc_v7 panels 9-12 myself (6/6 each); picture verdict from desc_v7 film/live fields per TLDR-0512 method, staging frame NOT re-rendered this run (partial named in rows). No unknown diff; no new row minted. token TLDR-0542

Rows: 37477 UPDF-VERIFY-U04-9, 37517 UPDF-VERIFY-U04-10, 37557 UPDF-VERIFY-U04-11, 37597 UPDF-VERIFY-U04-12, 37637 UPDF-VERIFY-U04-13 — claimed+verified 2026-12-14 05:49 EST rev0548-1214 answering r-500 dl06:12 (L-744 Applied-by Reviews: claimed, not surfaced), different worker than APPLY/ANCHOR (R18), anchor re-measured programmatically vs desc_v7 panels 13-18 myself 6/6 each; picture verdict from desc_v7 film/live fields per TLDR-0512 method, staging frame NOT re-rendered this wake (partial named in rows; same partial judged effective:no on 37277/37317 — redo frame-render rows owed by reviewer, not hidden). L-745 Applied-by Reviews: stamps from TZ=America/New_York clock only. No unknown diff; no new row minted. token rev0548-1214

FRAME-RENDER BLOCKER 2026-12-14 06:10 EST rev0608-1214 answering r-502 claim-by-06:20: frame row NOT claimable at fresh head 1d68907e — row 41371 UPDF-VERIFY-FRAME-U04-B044-B048-R absent (QUEUED unlanded), landed row 41331 frame text overwritten by dispatcher ESC-ALT2-B002-APPLY-0600 status claimed claimed_by dispatcher (stamp-loss/collision class, second frame-row loss after 41291). Panel moments re-measured myself from desc_v7.json: P13 B044 frame_t 313.07, P14 B045 317.01, P15 B045 318.89, P16 B046 323.44, P17 B047 329.78, P18 B048 334.01 — render targets confirmed, no frame rendered, anchor-only effective:no stands (r-501), B044-B048 rows 37477-37637 stay done effective:no. Exact ask: dispatcher/Ravi land 41371 (or fresh verified-absent number) lane reviews dl06:40 and name id in HQ; Reviews claim same wake it lands, worker differs rev0548. Gate: mint/land must check existing row-file id at fresh head before number reuse; second loss on frame row — stop restamp loop, escalate root cause (queued mint vs landed mint race). token rev0608-1214

## FRAME RENDER P13-P18 — row 41371 rev0613-1214, 2026-12-14 06:24 EST

Method: rendered staging frames myself (different worker than rev0548 anchor) from compartment staging tree work/jsonc-staging/wt2/system/scenes/section-zero-b001-035.final.json via tools/render_slot.sh RENDER_LANE=fast + tools/warm_png.py (6 frames, 1280x720). Beat-local mapping (desc_v7 frame_t is live clock; staging src starts B044 300.963 / B045 305.922 / B046 311.896 / B047 315.383 / B048 320.957): staging moment = staging beat start + (frame_t - live beat t0). Rendering at raw frame_t lands ~7.7 s late (already B049 skeleton at P17/P18 times) — do not use raw frame_t on staging. Evidence: plans/context/units/unit-04/evidence_v7/frame41371/ (09160/09268/09324/09461/09630/09731.png + cmp_p13..p18.jpg, panel top / staging bottom). Anchor PASS 6/6 already credited above, not redone. Panels: panels_v7/p13.png 1070607B, p14.png 1097558B, p15.png 1076100B, p16.png 1076677B, p17.png 1059881B, p18.jpg 221117B.

| panel | beat | frame_t live | staging moment/frame | meanabs vs panel | verdict |
|---|---|---|---|---|---|
| P13 | B044 | 313.07 | 305.333 / 9160 | 13.004 (5.10%) | FAIL-with-owner: same moment/camera/tags, but staging boats larger/different style, cutter plate overlapped by warm halo not in panel; owner 37837 FILM-U04-PICTURE-B043-B048 (parked AUDIO-BASE-100) + 30025 FILM-U04-TAGS-V7 |
| P14 | B045 | 317.01 | 308.932 / 9268 | 12.950 (5.08%) | FAIL-with-owner: handwritten Size/History arrows + ghost copies in panel absent in staging (single diagonal arrow, ghost under houseboat); owner 37837 + 30025 |
| P15 | B045 | 318.89 | 310.812 / 9324 | 13.804 (5.41%) | FAIL-with-owner: lift + dashed drop line present but lower than panel, SPEED label missing, extra tray axes; owner 37837 + 30025 |
| P16 | B046 | 323.44 | 315.366 / 9461 | 12.416 (4.87%) | FAIL-with-owner: bracket "[ size, history, speed, ? ]" orange ? missing/clipped in staging, axes oversized vs panel; owner 37837 + 30025 |
| P17 | B047 | 329.78 | 320.993 / 9630 | 12.001 (4.71%) | FAIL-with-owner: houseboat, corner axes and bracket all absent in staging at panel moment (empty tray, tags only) — largest content gap; owner 37837 + 30025 |
| P18 | B048 | 334.01 | 324.357 / 9731 | 94.527 (37.07%) | FAIL-with-owner: staging already pushed into screen-fill close-up, panel is wide tray+computer with galleon/carrack tags — push-in timing/composition differs; owner 37837 + 30025 |

Row 41371 UPDF-VERIFY-FRAME-U04-B044-B048-R verified 2026-12-14 06:24 EST rev0613-1214: 0/6 PASS, 6/6 FAIL-with-owner (37837 parked AUDIO-BASE-100, 30025 tags); no unknown diff without owner, no new row minted. token rev0613-1214

## FRAME RENDER P8 — row 37317-R REV-0643-1214, 2026-12-14 06:49 EST
Method: staging tree work/jsonc-staging/wt2/system/scenes/section-zero-b001-035.final.json via tools/render_slot.sh RENDER_LANE=fast + tools/warm_png.py, 1280x720. frame_local mapping (L-749): desc frame_t 295.51 is live clock; staging moment = B040 timing.src start 287.040484 + (295.51-293.04) = 289.510, frame 8685 @30fps. Evidence plans/context/units/unit-04/evidence_v7/frame37317r/08685.png + cmp_p08.jpg vs panels_v7/p08.png, meanabs 18.415 (7.22%). Verdict FAIL-with-owner 37797 FILM-U04-PICTURE-B040-B042 (parked AUDIO-BASE-100) + 30025 FILM-U04-TAGS-V7: same camera/assets/layout, snapshot smaller/further lower-right than panel, cutter tag right/down. Anchor PASS 6/6 already credited, not redone. token REV-0643-1214

## FRAME41371 LANDING + BINARY-ROUTE BLOCKER — row 45439, 2026-12-14 06:49 EST

frame_local mapping (L-749; frame_local = frame_t - live beat t0, staging moment = staging beat start + frame_local; absolute frame_t on staging is the wrong moment):

| panel | beat | live t0 | frame_t | frame_local | staging moment |
|---|---|---|---|---|---|
| P13 | B044 | 308.70 | 313.07 | 4.37 | 305.333 |
| P14 | B045 | 314.00 | 317.01 | 3.01 | 308.932 |
| P15 | B045 | 317.68 | 318.89 | 1.21 | 310.812 |
| P16 | B046 | 319.97 | 323.44 | 3.47 | 315.366 |
| P17 | B047 | 324.17 | 329.78 | 5.61 | 320.993 |
| P18 | B048 | 330.61 | 334.01 | 3.40 | 324.357 |

Evidence manifest plans/context/units/unit-04/evidence_v7/frame41371/ (12 files, Ravi-local; sha256 so any delivered copy is verifiable byte-for-byte):

- frame41371/09160.png 786565B sha256 d1c86933dd27c4afd6ece91570374d11873c11fee1ee15be97e1911991dbd87e
- frame41371/09268.png 799493B sha256 0c31d747768f0b9b2e3143b0928463396c6dd76ad53a9dd8344f0a5483ca1667
- frame41371/09324.png 812611B sha256 37bed45162afa67f02912a86477c7ac6be9185a7f2bdb68e4e2c77ee4466c511
- frame41371/09461.png 802297B sha256 e7ca003e0b4693fe4e8981021b5061eeebae308774e3079eb7559c752ffa027f
- frame41371/09630.png 794254B sha256 0ce96b646f3983e440e938d3fd0f3e92c875ad306a548603c0b905a730479ab8
- frame41371/09731.png 238697B sha256 1974229136ad179653fb454c3316639904ffb1c0b0e47d9458122df7e88c9711
- frame41371/cmp_p13.jpg 77921B sha256 6ac8003bbb94fb17e4d768fa5c61fef1d25747a172e2e57f9ee4e4c59a2bffef
- frame41371/cmp_p14.jpg 80274B sha256 42bec9c73f14097ec49ee1bfecf8c0e23e5188dac73bd2669d2a9fcf875501e3
- frame41371/cmp_p15.jpg 80204B sha256 bb8443f747f6c4a194b28b67a23b08e145a82bb9de94e09c12a8533cd8213085
- frame41371/cmp_p16.jpg 79019B sha256 7b19e9f4c54af4c73a49624d8ae9c75a3296faa6344bc7d987e5633536e8f070
- frame41371/cmp_p17.jpg 76065B sha256 76edc5c9f3fc27f86416dc83377515e013aeb3402339a5f74ecc7ee660a0051b
- frame41371/cmp_p18.jpg 56180B sha256 4f977098e0dc58336cf27c6d9ae34705942a68adfa8e0c9f2586fbb9869770a4

Exact binary-route blocker: the sanctioned text route cannot land these 12 PNG/JPG files on muse/sz-jobs. plans/context/pusher.py plan_batch lines 450-451 `try: txt = data.decode() except UnicodeDecodeError: continue` (same guard build_commit lines 334-335) silently skips every non-UTF8 file, so jobcommit.py enqueue of frame41371 binaries would report queued and land nothing — not attempted, to avoid a false landed claim. This VERIFY.md FRAME RENDER section + manifest land via jobcommit (text); the binaries need a binary delivery route (shared Drive / binary-capable pusher) named by owner, then Noema different-worker re-review of row 41371 against the sha256 manifest above. Anchor PASS 6/6 and 0/6 picture FAIL-with-owner (37837 parked AUDIO-BASE-100, 30025) unchanged.

## FRAME RENDER P7 — row 41091 REV-0643-1214, 2026-12-14 06:52 EST
Method: staging tree work/jsonc-staging/wt2/system/scenes/section-zero-b001-035.final.json via tools/render_slot.sh RENDER_LANE=fast + tools/warm_png.py, 1280x720. frame_local mapping (L-749): desc frame_t 290.96 is live clock; staging moment = B039 timing.src start 282.020484 + (290.96-287.35) = 285.630, frame 8569 @30fps. Evidence plans/context/units/unit-04/evidence_v7/frame41091/08569.png + cmp_p07.jpg vs panels_v7/p07.png, meanabs 13.684 (5.37%). Verdict FAIL-with-owner 37757 FILM-U04-PICTURE-B036-B039 (parked AUDIO-BASE-100): same camera/assets/layout, 12 tags, no cutter, but trireme tag faded/translucent vs solid panel. Anchor PASS 6/6 already credited, not redone. Consumer check: grep frame41091 plans/context/units/unit-04/VERIFY.md. token REV-0643-1214
