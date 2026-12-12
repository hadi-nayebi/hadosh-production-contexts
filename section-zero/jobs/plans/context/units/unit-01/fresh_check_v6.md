# Unit 1 — fresh independent panel check v6 (2026-12-12, EST)

Checker: fresh read-only subagent, no prior involvement. Method: each ground-truth frame `groundtruth/v1/pNN.jpg` (1280×720) set above its comic panel `comic_test/asp_v6/pNN.jpg` (resized 2048×1152 → 1280×720), plus 2× zoomed crops of the CRT, book, right wall (sailboats + jars), left cluster (brush jar, stool vase, sill vases) and left wall/windows. Context from `desc_v3.json` "moves". Ink lines and cel shading ignored. Scratch images: `comic_test/v6/check/` (sbs_pNN, sheetA_pNN = CRT/book/right wall, sheetB_pNN = jars/left wall, rays_p09/p12, jars_combo).

Classes: CONTENT = would mislead about what the video shows; STYLE = minor look.

Items that hold on all 10 panels (not repeated below): table, stools, rag, potter's wheel, back bench, shelving with jars, drawer cabinet, right-wall shelves all present and in place; left wall is smooth plaster (crack/hatch ink texture only, no stone blocks or bricks); windows show golden trees; four framed sailboat drawings on the right wall; CRT has brown top/back shell, cream bezel/base/keyboard, dark keypad block; no added text or labels.

Recurring STYLE drift (all panels, not counted per panel unless notable): shelf jars and right-wall jars lean to a cleaner, more saturated blue than the frame's blue-grey/tan/grey mix, and a few right-wall jars carry blue speckles that the frame doesn't have.

---

## P12 (35.0 s — shrink/fade starting, Google still on screen)
- CONFIRMED CONTENT — CRT top/back shell is **brown** (prior all-cream top: FIXED).
- CONFIRMED CONTENT — **four framed sailboat drawings** on right wall (prior missing: FIXED).
- CONFIRMED CONTENT — Google on screen, book still open, WORDS + "1, 2, 3…" on table, LANGUAGE MODELS sign on back bench, lamp gone, no card or pencil. All match the frame.
- CONFIRMED — **no golden god rays in the air** (prior issue: FIXED). Residual: OFF STYLE — diagonal sun bands on the wall pier right of the big window and across its glass are stronger and more streaky than the frame's soft sun patches (rays_p12.jpg). Minor.
- OFF STYLE — Google screen inverted: bright mint-green screen with darker outlined letters. Frame has a dark green screen with pale glowing letters.
- OFF STYLE — book pages: heavier ink lines than the frame's faint lines (acceptable).
- Brush jar: cream with blue-grey speckles (close). Stool vase cream with blue patches (close). Sill vases blue-grey (OK).
- **Verdict: CONFIRMED** (0 content, 3 style)

## P01 (1.90 s — LLM on screen, WORDS begins rising off book)
- CONFIRMED CONTENT — LLM pale letters on dark green; small WORDS on the open book; no 3D words yet on table.
- CONFIRMED — book pages carry faint text lines.
- OFF STYLE — brush jar too white with bold blue speckles (frame: cream, subtle blue-grey speckles); stool vase white with blue spots (frame: tan/grey glaze); sill vases pale blue. **Pale-blue drift still present.**
- **Verdict: CONFIRMED** (0 content, 1 style)

## P02 (WORDS front-left, NUMBERS centre, LLM on screen)
- CONFIRMED CONTENT — WORDS and NUMBERS spelled and placed correctly; LLM on screen.
- CONFIRMED — book pages have text now (prior blank: FIXED). OFF STYLE — the text is dense dark columns, heavier than the frame's faint lines.
- OFF STYLE — **LLM screen washed out**: pale mint screen with pale letters, so the "pale glow on dark green" read is lost. Frame shows a dark green screen (no flash at this moment). It could hint at a flash that isn't there, but the screen content is still right, so it stays STYLE. **Drift still present** (now washed-out rather than over-saturated).
- OFF STYLE — right-wall jars show blue speckles not in frame.
- **Verdict: CONFIRMED** (0 content, 3 style)

## P03 (WORDS + ENGLISH on table, NUMBERS gone)
- CONFIRMED CONTENT — WORDS, ENGLISH spelled exactly; NUMBERS absent; LLM pale on dark green.
- CONFIRMED — book pages have text (prior blank: FIXED). OFF STYLE — dense dark text, heavier than the frame's faint lines.
- Brush jar white with blue speckles; stool vase white/blue (minor, STYLE, part of the jar drift).
- **Verdict: CONFIRMED** (0 content, 2 style)

## P04 (ENGLISH gone, "1, 2, 3…" landed, green curl arrow WORDS→numbers)
- CONFIRMED CONTENT — "1, 2, 3…" spelled correctly; teal-green curl arrow loops from beside WORDS up toward the numbers, same shape as the frame; ENGLISH absent.
- CONFIRMED — LLM pale letters on dark green, contrast matches the frame (prior too-bright/flat: FIXED).
- CONFIRMED — book with faint line text.
- **Verdict: CONFIRMED** (0 content, 0 style beyond recurring)

## P05 (second CRT flash; WORDS + "1, 2, 3…" hold)
- CONFIRMED CONTENT — screen lighter green with LLM and a glare streak. That matches the frame's flash state.
- CONFIRMED — book pages have text (prior blank: FIXED). OFF STYLE — dense dark text, heavier than the frame's faint lines.
- **Verdict: CONFIRMED** (0 content, 1 style)

## P06 (card front-right, pencil drawing first line)
- CONFIRMED CONTENT — white card, green pencil, one curved line drawn; WORDS, "1, 2, 3…", LLM all present.
- CONFIRMED — LLM pale on dark green, matches the frame (prior drift: FIXED).
- CONFIRMED — book with faint lines.
- OFF STYLE — brush jar white with blue speckles; stool vase cream with blue spots; sill vases pale blue. **Pale-blue drift still present** (milder than P01).
- **Verdict: CONFIRMED** (0 content, 1 style)

## P09 (WORDS pulse, "1, 2, 3…" bright sweep, fork diagram on CRT)
- CONFIRMED CONTENT — fork diagram (line, ring node, two branches) on the dark green screen; card shows the solid route, orange junction ring and two dashed fork branches, with the pencil at the tip; "1, 2, 3…" glowing gold with a reflection, as in the frame.
- CONFIRMED — left wall is plaster (dense vertical ink hatching, no bricks).
- OFF STYLE — brush jar a bit too white with blue speckles. Stool vase cream and sill vases blue-grey are close. **Drift mostly fixed.**
- **Verdict: CONFIRMED** (0 content, 1 style)

## P10 (bench lamp lit, LANGUAGE MODELS sign settles)
- CONFIRMED CONTENT — bare clear bulb on a brass base sitting on the CRT top, lit; LANGUAGE MODELS spelled exactly on the back bench; fork diagram on the screen; card with forked route and pencil.
- CONFIRMED — no invented rays around the bulb (soft glow only).
- CONFIRMED — brush jar tan/cream, stool vase cream-grey, sill vases blue-grey. **Drift fixed.** (Brush jar has slightly fewer speckles than the frame: negligible.)
- **Verdict: CONFIRMED** (0 content, 0 style beyond recurring)

## P13 (empty table, dark screen, closed red book, tray)
- CONFIRMED CONTENT — dark blank screen; closed red-brown book with gold rule at left; pale ceramic tray with green rim centred; no words, card or pencil.
- OFF STYLE — the CRT's two round buttons are drawn as square-ish buttons.
- OFF STYLE — brush jar white with blue speckles (stool vase cream and sill vases blue-grey are OK). **Drift partly present.**
- **Verdict: CONFIRMED** (0 content, 2 style)

---

## Summary table

| Panel | Verdict | # content | # style |
|---|---|---|---|
| P12 | CONFIRMED | 0 | 3 |
| P01 | CONFIRMED | 0 | 1 |
| P02 | CONFIRMED | 0 | 3 |
| P03 | CONFIRMED | 0 | 2 |
| P04 | CONFIRMED | 0 | 0 |
| P05 | CONFIRMED | 0 | 1 |
| P06 | CONFIRMED | 0 | 1 |
| P09 | CONFIRMED | 0 | 1 |
| P10 | CONFIRMED | 0 | 0 |
| P13 | CONFIRMED | 0 | 2 |

(The recurring right-wall/shelf jar saturation is not counted per panel.)

## Content fixes needed
None. No panel misleads about what the video shows.

Optional style fixes, in order of visibility:
1. P02 CRT: restore a dark green screen with pale glowing LLM (now washed-out mint).
2. P12 CRT: un-invert Google (dark screen, pale glowing letters); soften the wall sun bands.
3. P01, P06 (and lightly P03, P09, P13): brush jar back to cream with subtle blue-grey speckles; P01/P06 stool vase and sill vases back to tan/blue-grey.
4. P02, P03, P05: lighten the book text to faint lines.

## Prior issues: status

| Prior issue | Status |
|---|---|
| P12 all-cream CRT top | FIXED (brown top/back) |
| P12 missing sailboat drawings | FIXED (4 framed) |
| P12 golden god rays | FIXED (none in the air; mild wall sun bands remain, STYLE) |

| Prior style drift | Panel | Status |
|---|---|---|
| Pale-blue brush jar / stool vase / sill vases | P01 | still present |
| | P06 | still present (milder) |
| | P09 | mostly fixed (brush jar slightly white/blue) |
| | P10 | fixed |
| | P13 | partly present (brush jar only) |
| Too-bright/saturated or flat LLM letters | P02 | still present, now washed-out mint screen (low contrast) |
| | P04 | fixed |
| | P06 | fixed |
| Blank book pages | P02 | fixed (text now, a bit too dense/dark) |
| | P03 | fixed (text now, a bit too dense/dark) |
| | P05 | fixed (text now, a bit too dense/dark) |
