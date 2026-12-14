# Fresh check — Unit 1 visual narration v9 appendix (row 28765, UPDF-NARR-U01)

Independent checker: Ravi subagent 139be2ff (not the author). Date 2026-12-13 ~22:40 EST.
Sources used: VISUAL_NARRATION_v9.md, comic_test/asp_v9/p01–p14.jpg (viewed at full size, P6/P7 zoomed), desc_v4.json (event times; no desc_v9 exists, brief names desc_v4), CLOCK_TABLE.md, unit-01-APPROVED-v9-narration-appendix.pdf (SHA 25cde9e3…2cb2, rendered pp1–9 at 90 dpi).

## Panels

| P<n> | Verdict | note |
|---|---|---|
| P1 | CONFIRMED | Wide sunlit workshop, windows left, shelves back/right, back bench, open book left, beige CRT + keyboard right reading LLM. Times match desc_v4. |
| P2 | OFF | "The two words now face each other across the table" is an impression: WORDS (front left) and NUMBERS (back, centre-right) both face the camera on a diagonal; nothing faces the other. Suggest "sit apart across the table". Positions/times otherwise correct. |
| P3 | CONFIRMED | ENGLISH beside WORDS front centre, LLM on screen. |
| P4 | CONFIRMED | Green curl arrow from WORDS toward "1, 2, 3…", which sits where NUMBERS was. |
| P5 | CONFIRMED | Glare on CRT, layout holds, camera static. |
| P6 | CONFIRMED | White card front right, teal pencil, wavy line. |
| P7 | OFF | At the 19.0 s frame a small orange junction ring is already visible at the line end (CLOCK_TABLE junction-ring 16.72–18.04), but the block says the ring only begins "from 19.93 s". Also the pencil lies lifted at the card's right edge, away from the line end, while the text says "the pencil keeps drawing the route". |
| P8 | CONFIRMED | Fork diagram on CRT; card with fork, ring and pencil front right. |
| P9 | CONFIRMED | "1, 2, 3…" enlarged/bright; fork diagram still on CRT; camera wide. |
| P10 | OFF | "A bench lamp behind the computer" — the panel shows a bare glowing light bulb standing on top of the CRT, not a lamp on a bench behind it. LANGUAGE MODELS sign on back bench is correct. |
| P11 | CONFIRMED | Google on the green screen, fork diagram gone; sign, bulb, WORDS, numbers, card present. |
| P12 | OFF | The bulb is absent from the panel, and the block contradicts itself: "from 35.12 s … the lamp glow fade[s]" vs "The bench lamp is already off" (off by 33.15 s per P11). Rest holds: card/pencil gone, WORDS fading, book closing, Google still on. |
| P13 | CONFIRMED | Tray centre, closed red book left, dark screen. Note: "The table is empty" ignores the constant brush jar, bowl and cloth, and the LANGUAGE MODELS sign has left the back bench without the narration saying when (CLOCK_TABLE handoff-rear-bench-mask 35.12–35.95). Note only. |
| P14 | CONFIRMED | Overhead: closed book upper left, tray centre, CRT/keyboard cut off at right edge. |

## Section paragraphs

| Section | Verdict | note |
|---|---|---|
| Intro / sources | CONFIRMED | Correctly states nothing is TARGET (Unit 1 is in film). |
| Beat headers B001–B009 | CONFIRMED | Windows match desc_v4 beat windows. |
| WHY IT WORKS | OFF | "land facing each other" (same impression as P2) and "the table clears completely" (book, CRT, jar, bowl, cloth remain). Cues 2.30/2.93/7.00/10.40, fork on "runs into trouble", lamp+sign with "language", Google after spoken, single push onto tray — all supported. |

## Rendered PDF
9 pages A4 landscape. pp2–8: every P-block sits directly right of its own thumbnail (P1–P14 checked visually in order; beat headers above the right pair), text readable, no overflow; p9 WHY IT WORKS readable. Pages are full-page rasters (no text layer), so the check was visual.

OFF: 5

## Fix round 1 — 2026-12-13 22:35 EST
Fixer: Ravi subagent a0feed2d (not the checker 139be2ff). Each item re-verified by viewing the panel image myself (full size + zoomed crops). Verdicts above unchanged; a fresh re-check is still needed for 0 OFF.
| Item | OFF → fix |
|---|---|
| P2 | "face each other" → both words face the camera on a slight diagonal and "sit apart across the table" (WORDS front left by the book, NUMBERS further back centre right). |
| P7 | Ring: now says the orange junction ring first glows 16.72–18.04 s and is still visible at the line end in the 19.0 s frame; second glow from 19.93 s. Pencil: now "lies lifted at the card's right edge, away from the line end" (zoom of p07 confirms). P8 wording "second glow" to match. |
| P10 | "bench lamp behind the computer" → "a bare light bulb standing on top of the CRT" (zoom p10 confirms). |
| P11 | Lamp → bulb on top of the CRT, dimming in the 32.8 s frame, out by 33.15 s (zoom p11 confirms dim bulb). |
| P12 | Removed the self-contradiction: bulb is gone (out by 33.15 s, absent in the 35.0 s panel); 35.12–35.95 s Google fades and the sign leaves the back bench with its contact shadow; sign still on the bench in the panel; jar, bowl and cloth stay. |
| P13 note | "table is empty" → words/card/pencil gone, book/dark screen/jar/bowl/cloth stay; LANGUAGE MODELS sign has left the back bench (35.12–35.95 s). |
| WHY IT WORKS | "land facing each other" → "land apart across the table"; "table clears completely" → words, card, sign and screen text clear, leaving book, dark computer, jar, bowl and cloth; "lamp" → "bulb on top of the CRT". |
Rebuilt: unit-01-APPROVED-v9-narration-appendix.pdf (narr_pages.py appendix), 9 pp, sha256 de8b267317438100d641bbce932d2c46f3e560ad16ce7d8b5a8351c0d7718329. Approved unit-01-APPROVED-v9.pdf untouched (sha256 3900601b… unchanged). visual_gate --narration 100 → exit 0, 14/14, VISUAL STORY 1155, WHY 285.

## Re-check round 2 — 2026-12-13 ~22:45 EST
Re-checker: Ravi subagent d7a045de (not the checker 139be2ff, not the fixer a0feed2d). Viewed comic_test/asp_v9/p02, p07, p08, p10, p11, p12, p13 at full size, plus a side-by-side zoom of the CRT-top bulb in p10 vs p11. Rendered unit-01-APPROVED-v9-narration-appendix.pdf (sha256 de8b2673…8329, matches fix log; 9 pp): page 1 header reads "Section Zero · Unit 1 · APPROVED v9 · narration appendix"; narration p5 (P9–P11) and p8 (WHY IT WORKS) carry the fixed wording exactly as in VISUAL_NARRATION_v9.md.

| Item | Verdict | note |
|---|---|---|
| P2 | CONFIRMED | Both words face the camera on a slight diagonal; WORDS front left by the book/cloth, NUMBERS further back between book and CRT (x≈53% of frame, so "centre right, near the computer" is fair). Nothing faces the other. |
| P7 | CONFIRMED | Orange ring visible at the right end of the wavy line in the 19.0 s frame; pencil lies at the card's right edge with its tip away from the line end. No fork yet, matching "panel frame is just before the branches". |
| P8 (changed: "second glow") | CONFIRMED | Fork diagram on CRT, card with forked route, orange ring and pencil front right. |
| P10 | CONFIRMED | Bare bulb stands on top of the CRT, glowing warm; LANGUAGE MODELS sign on the back bench. No lamp on a bench. |
| P11 | CONFIRMED | Zoom: bulb clearly dimmer than in p10 (no warm halo, filament dark); Google on screen; sign, WORDS, "1, 2, 3…" and card present. |
| P12 | CONFIRMED | Bulb absent from the CRT top; sign still on the back bench; WORDS fading, "1, 2, 3…" smaller, card/pencil gone, book half closed, Google still on; jar, bowl, cloth present. No self-contradiction left. |
| P13 note | CONFIRMED | Sign gone, back bench bare; closed red-brown book left, dark screen, jar/bowl/cloth, teal-rimmed tray centre. |
| WHY IT WORKS | CONFIRMED | "land apart across the table", what clears and what stays (book, dark computer, jar, bowl, cloth), and "bulb on top of the CRT" all match the panels. |
| Banned words | CONFIRMED | grep road / thirteen / transformer = 0. |

OFF: 0
