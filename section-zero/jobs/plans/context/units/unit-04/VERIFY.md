# Unit 4 VERIFY — approved PDF v7 (sha f9f8d28d) vs beat anchors + staging/live picture

Reference: plans/context/units/unit-04-APPROVED-v7.pdf sha256 f9f8d28dd1d788b00c9641c1e940ccb118d544d31b97c6a2aadde23155c18044 (Hadi approved 100% 2026-12-14 03:44 EST, unit-04/APPROVED.md). Panel data: unit-04/desc_v7.json. Method (TLDR-0512, fresh worker, did not write anchors): programmatic verbatim check per panel — heading, balloon text, t0/t1, frame_t, moves prefix, approved sha present in beat file (6/6 fields); picture verdict from desc_v7 film/live fields (panel image = staging muse/sz-next parity frame; live diff named with owning fix row per APPLY_WAVE.md = PASS-with-owner).

| beat | panels | anchor | picture vs approved panel | owning fix row |
|---|---|---|---|---|
| B036 | P1,P2 | PASS 6/6 fields both panels (B036.md UNIT 4 APPROVED PANEL P1/P2 verbatim vs desc_v7) | PASS-with-owner: staging parity picture matches panel; live older build, no floating grid, pre-lock take words | 37757 FILM-U04-PICTURE-B036-B039 (parked AUDIO-BASE-100); 37677 AUDIO-U04-LOCKED-WORDS |
| B037 | P3,P4 | PASS 6/6 fields both panels (B037.md P3/P4 verbatim vs desc_v7) | PASS-with-owner: staging parity picture matches; live boats not yet above/below grid, no floating grid | 37757 FILM-U04-PICTURE-B036-B039; 37877 FILM-U04-B037-RISE-TIMING (both parked AUDIO-BASE-100) |
| B038 | P5,P6 | PASS 6/6 fields both panels (B038.md P5/P6 verbatim vs desc_v7) | PASS-with-owner: staging parity picture matches; live close (risen, [6, 2, 3]) but pre-lock take words | 37757 FILM-U04-PICTURE-B036-B039 (parked AUDIO-BASE-100); 37677 AUDIO-U04-LOCKED-WORDS |
| B039 | P7 | PASS 6/6 fields (B039.md UNIT 4 APPROVED PANEL P7 verbatim vs desc_v7: balloon, live 287.35-291.21, beat-local 0.25-4.11, frame_t 290.96, moves prefix, sha f9f8d28d; unit_pdf x1) | PASS-with-owner: staging parity picture matches panel (12 tags, cutter in B040); live older build, houseboat on tray | 37757 FILM-U04-PICTURE-B036-B039 (parked AUDIO-BASE-100) |
| B040 | P8 | PASS 6/6 fields (B040.md UNIT 4 APPROVED PANEL P8 verbatim vs desc_v7: balloon, live 293.04-295.76, beat-local 0.25-2.97, frame_t 295.51, moves prefix, sha f9f8d28d; unit_pdf x1) | PASS-with-owner: staging snapshot mid-shrink matches panel; live audio-only, no picture, tag placement TARGET | 37797 FILM-U04-PICTURE-B040-B042 (parked AUDIO-BASE-100); 30025 FILM-U04-TAGS-V7 |

Rows: 37157 UPDF-VERIFY-U04-1, 37197 UPDF-VERIFY-U04-2, 37237 UPDF-VERIFY-U04-3 — verified 2026-12-14 05:17 EST TLDR-0512. No unknown diff found; no new row minted.

Rows: 37277 UPDF-VERIFY-U04-4, 37317 UPDF-VERIFY-U04-5 — verified 2026-12-14 05:39 EST rev0538-1214, different worker than APPLY/ANCHOR (R18), anchor re-measured programmatically vs desc_v7 panel 7/8 myself; picture verdict from desc_v7 film/live fields per TLDR-0512 method, staging frame NOT re-rendered this wake (partial named in rows). No unknown diff; no new row minted. token rev0538-1214
