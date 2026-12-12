# Cross-check of u1v7draft.pdf (16 pages) — fresh, read-only checker, 2026-12-12 ~15:55 EST

Method: rendered all 16 pages at 60/110/200 dpi with pdftoppm (the PDF has no text layer; every page is one 3508×2480 JPEG). Read every page by eye. Compared with `groundtruth/captions.json` (ASR word times), `desc_v4.json`, `CLOCK_TABLE.md` (59 rows), `groundtruth/events.json` (scene/screen times), `groundtruth/v1/p01–p14.jpg`, `PANEL_SPEC.md`, `changelog_v7.txt`.

Page map: p1 status · p2–p5 storyboard (P1–P14 collage) · p6 timeline · p7–p8 written description · p9–p10 appendix sources · p11 what approval releases · p12–p15 clock table · p16 lettering before/after.

## 1. Balloon words vs captions.json + desc_v4 balloons — PASS
| Panel (page) | Balloon(s) in PDF | Check |
|---|---|---|
| P1 (p2) | "Have you ever wondered how a language model…" | = desc_v4 / ASR B001 words 1–8 |
| P2 (p2) | "…turns words into numbers…" + "without losing their meaning?" | = desc_v4 (2 balloons) |
| P3 (p2) | "Suppose I gave you every word in English, and asked you to do one thing." | = B002 text |
| P4 (p3) | "Turn each word into numbers…" | = desc_v4 |
| P5 (p3) | "…in such a way that a computer could understand what they mean." | = desc_v4 |
| P6 (p3) | "Where would you begin?" | = B004 |
| P7 (p3) | "At a few points, we will stop just where that idea runs into trouble." | = B005 |
| P8 (p4) | "Before the answer appears, try to find the next move." | = B006 |
| P9 (p4) | "Starting with what you already know about words and numbers…" | = desc_v4 |
| P10 (p4) | "…you can discover some of the reasoning behind the language model…" | = desc_v4 / ASR |
| P11 (p5) | "…that researchers at Google built." | = Hadi revert / ASR; no "transformer" anywhere in balloons |
| P12 (p5) | "And the picture you develop here will be one of our tools…" | = desc_v4 |
| P13 (p5) | "…throughout the rest of the series." | = desc_v4 |
| P14 (p5) | "Let's try the simplest thing." | = B009 first sentence |
Concatenated, the balloons reproduce all 9 caption lines word for word; nothing missing, nothing added. Page 1 transcript and p7–p8 description quotes also match word for word. "Transformer" appears only in the appendix as history (v0/v1 wording, the old sign, node ids), which is correct.

## 2. Times are screen clock — PASS (one arithmetic slip, see FAIL 4)
- Page 1 transcript: B001 0.00–4.62, B002 5.30–8.88, B003 9.37–13.99, B004 14.57–15.39, B005 16.67–19.67, B006 20.17–23.43, B007 23.57–31.50, B008 33.58–37.72, B009 38.21–40.09 = captions.json speech_t0/t1. PASS.
- p7–p8 description: every "spoken a–b" and every "Moving" time equals desc_v4.json word for word, and each one checks against events.json scene (screen) times: flash 1.07–1.90 pk 1.34, LLM 1.20–1.66, WORDS 1.72–2.33, NUMBERS 2.47–2.93, ENGLISH 6.27–7.00, count 9.60–10.45, curl fade 11.00–11.50, flash2 12.15–12.63, card 14.71–15.01, fork 19.40/19.49, ring 19.93–21.89 pk 20.20, CRT fork 22.36, step dot 22.92, pulses 25.59/26.09, lamp 27.90/28.50/29.03, sign 28.77–29.26, Google 31.73–32.23, handoff 34.23/35.12/35.57, tray 37.53–38.08, camera 38.74–41.10. No JSON-clock time (e.g. Google 29.49, camera 36.60, tray 34.63) appears anywhere outside the clock-table column labelled "JSON". PASS.
- p6 timeline: marker positions measured at ~26.8 px/s: LLM ≈1.2, WORDS ≈1.7, NUMBERS ≈2.4, ENGLISH ≈6.2, fork ≈19.3–19.4, CRT fork ≈22.3, LANGUAGE MODELS ≈28.7, Google ≈31.6–31.7, tray ≈37.4–37.5, camera drop ≈38.6–38.7; panel markers at frame_t; red line "unit ends 40.09". All screen clock. PASS (heading says "scene seconds"; see advisory A1).
- p12–p15 clock table: 16+17+17+9 = 59 rows, identical to CLOCK_TABLE.md. PASS.
- p9 appendix 4–5: 36.60 → 38.74, P6 15.9/15.39, P11 32.8/31.50/31.73–32.23, P13 38.3/37.72/37.53–38.08: correct. PASS.
- p11 item 1: "0.77 s after … (31.73 vs 30.97)". 31.73 − 30.97 = 0.76 (events 31.727 − ASR 30.965 = 0.762), and p8 P11 says 0.76. → FAIL 4.
- **Panel strips "spoken a–b s · frame t s" do not exist** on p2–p5 (panels carry only a number tag). → FAIL 1.

## 3. Panels vs frames groundtruth/v1/pNN.jpg — PASS
| P | Frame content | Panel |
|---|---|---|
| P1 | open book with faint WORDS rising, LLM on CRT, no labels on table | matches |
| P2 | WORDS front-left, NUMBERS centre, LLM | matches |
| P3 | WORDS + ENGLISH, NUMBERS gone, LLM | matches |
| P4 | WORDS, green curl arrow, "1, 2, 3…", ENGLISH gone | matches |
| P5 | WORDS, "1, 2, 3…", LLM glowing (flash) | matches (crop hides WORDS; allowed) |
| P6 | card + pencil + line, "1, 2, 3…", LLM | matches |
| P7 | route with junction ring, no fork branches yet | matches (main + inset) |
| P8 | fork diagram on CRT, forked route on card | matches |
| P9 | fork diagram on CRT, WORDS, "1, 2, 3…" bright | matches |
| P10 | LANGUAGE MODELS sign on back bench, bare bulb lit on computer, CRT fork | matches |
| P11 | Google on CRT, sign, bulb present but dim, card with fork | matches |
| P12 | Google on CRT, sign, book half-closed, WORDS/1,2,3 shrinking, card/pencil gone, no lit lamp | matches |
| P13 | dark screen, closed dusty-rose book at left, tray centre, empty table | matches |
| P14 | push-down close on tray, book, edge of computer/keyboard | matches |
On-screen words exact: LLM, WORDS, NUMBERS, ENGLISH, "1, 2, 3…", LANGUAGE MODELS, Google. No TRANSFORMER sign in any panel.

## 4. Layout rules (PANEL_SPEC) — PASS except the missing strips
- Max 2 balloons per panel: only P2 has 2. PASS.
- Max 20 words per balloon / 30 per panel: largest is P3 at 15 words. PASS.
- Balloons never over a prop or on-screen word: every balloon sits on the top band (windows, back shelves, wall). P10/P11/P12 balloons are clear of the LANGUAGE MODELS sign and the bulb, the P7 balloon is clear of the inset, and the P14 balloon is clear of the arrow, book, tray and computer. PASS.
- Unit ends 40.09 s on "Let's try the simplest thing.": p1 transcript, p6 red line "unit ends 40.09", p8 P14 text. PASS.
- P14 hinge marked as B009: p8 "P14 · B009", p6 timeline B009 box + speech, p5 page header "B008-B009, camera drop". PASS. The panel itself carries no beat label because there are no strips (FAIL 1).
- Strip under each panel with panel number + timecode + beat (PANEL_SPEC §3): missing on all 14 panels. → FAIL 1.

## 5. Page 1 and appendix readability
- Score 83% (bar), final-estimate line and clock line: readable. The score recomputes from p10 item 14 as 15+10+0+15+10+15+10+3+5+0 = 83. PASS.
- Checklist: the right-hand column runs off the page. "Cross-check of the merged PDF (Noema review or independent second ch…" is cut off, and its weight (5) can't be read on page 1. → FAIL 2.
- Change log: the text overflows its rounded box. The end of the v6 entry prints below the border, and the v7 entry is cut off at the page bottom after one line ("v7 vs v6: score reweighted so Hadi's approval is exactly the last 1 point (was 5; the 4…"). The v7 changes (P02/P12 screens, jar tones and so on, per changelog_v7.txt) can't be read. → FAIL 3.
- Appendix p9–p16: readable. The p16 lettering before/after is readable.

## Advisory (not counted as FAIL)
- A1: the p6 timeline heading says "scene seconds". Everywhere else the PDF says "screen". Rename it to "screen seconds" so nobody reads it as JSON clock.
- A2: PANEL_SPEC §4.2 asks each description entry to end with its JSON path. p7–p8 entries have none (desc_v4 carries none either).
- A3: p9 item 4 says "every time in this PDF (panel strips, description, timeline)". The strips it names don't exist (tied to FAIL 1).
- A4: "language (29.19)" and "Google (30.97)" are rounded from ASR 29.185 / 30.965, which is fine.

## FAIL list
1. **p2–p5, all panels P1–P14:** there is no strip under the panels with panel number + "spoken a–b s · frame t s" + beat (PANEL_SPEC §3), so P14 shows no B009 label on the storyboard itself, and appendix item 4 (p9) refers to "panel strips" that aren't there.
2. **p1 checklist, right column:** the "Cross-check of the merged PDF (Noema review or independent second ch…" line is cut off at the page edge, and its weight can't be read.
3. **p1 change log:** the text overflows the box (the v6 entry spills below the border), and the v7 entry is cut off at the page bottom after its first line.
4. **p11 "What approval releases", item 1:** it says "0.77 s (31.73 vs 30.97)", but 31.73 − 30.97 = 0.76, and p8 P11 says 0.76 s. Make it 0.76.
