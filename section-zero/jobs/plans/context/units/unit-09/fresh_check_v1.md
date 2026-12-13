# Unit 9 panels_v1 — fresh independent check v1
Checker: fresh independent subagent (did not make the panels), 2026-12-13 03:27 EST. Method: viewed all 15 panels p01–p15.jpg (2048×1152) at full size; cropped p02/p03/p04/p05/p07/p08/p15 in /tmp to check balloon gaps and tag placement; checked each picture against desc_v1.json "moves" + the TRANSCRIPT_LOCKED.md Visual column; read every balloon by eye against panels_v1.json "balloons" (all 22 strings match word for word; handwriting-font glyph alternates like "saMe", "/aws", "thEm" are font quirks, not text errors); counted tags per panel against "tags".

| Panel | Beat | Verdict | Reason |
|---|---|---|---|
| P1 | B083 | CONFIRMED | English local space at the gold English beam tip; yellow boat arrow lifted out of its cluster, wireframe boat at its tip, tag "boat" beside it. 1 balloon, exact text, clear of the picture. 1 tag. |
| P2 | B083.1 | CONFIRMED | Boat arrow (with wireframe boat) slides down the wide English beam toward the glowing shared origin, dotted trail behind. Balloon exact; nearest line ~15–25 px from balloon corner. Note: dotted trail loops above the beam (style quirk); colored arrow bundle at top-right reads as the English cluster. |
| P3 | B083.1 | OFF | Carry through the origin out along the orange Spanish direction reads correctly and "English" sits on its beam, but the "Spanish" tag (≈1330–1515, 760–815 px) is ~300 px below the orange beam, on the far side of the balloon; it reads as a caption of the balloon, not a label of the Spanish direction (rule 3). |
| P4 | B084 | CONFIRMED | Spanish local space: incoming orange beam ends at the Spanish cluster; the yellow/orange arrow is one glowing arrow at the cluster with tag "barco" ~70 px off its tip; wireframe boat above. 2 balloons exact, left→right in sentence order, clear. Note: faint dark sketch strokes under the barco tag and at left edge (harmless). |
| P5 | B085 | OFF | Idea reads (two local spaces left/right on directions from one shared origin at the bottom, soft arc linking them), but both code tags sit ON the cluster centers: "boat" and "barco" cover each local origin and the base of each yellow boat shape (rule 3, tags cover key content). Note: yellow shapes read as boat hulls rather than arrows (quirk, not OFF). |
| P6 | B085.1 | CONFIRMED | Silent by design (no balloon). Many language directions fan from one origin in colour families with dots at the tips (clusters collapsed to points). No tags, no generator letters. |
| P7 | B086 | CONFIRMED | Boat idea lit at six language tips, each with a small wireframe boat: ghayegh green, Boot lilac, fune pink, boat gold, barco orange, bateau teal — matches moves. 6 tags (at the limit), each beside its tip. 2 balloons exact; left balloon (bottom-left) then right balloon (bottom-right) = sentence order; both clear of beams (≥60 px). Note: small dark scribble in the top-left corner (0–80, 0–220 px), harmless but worth cleaning. |
| P8 | B086.1 | CONFIRMED | Wide reveal: dozens of language directions in colour families from one bright origin. 1 balloon exact; nearest line tip (~1365,134) ~9 px from balloon edge (passes ≥6 px, tight). No tags. |
| P9 | B086.2 | CONFIRMED | Bead strings (sentence pairs) stream between the tips of five language directions — training data, no hand-drawn directions. 2 balloons exact, left→right order, ≥90 px clear of the picture. |
| P10 | B086.3 | CONFIRMED | Every direction wobbles with ghost copies at nearby angles; thin threads join pairs of directions; nothing pinned yet. 2 balloons exact, order correct, clear. |
| P11 | B086.3 | CONFIRMED | Ghosts gone: each direction one crisp glowing line, a dense web of taut threads pulling many directions at once. 1 balloon exact, clear. |
| P12 | B086.4 | OFF | Chat-bubble outline → calculator outline is shown, but the beat's main picture ("sentence carried language to language" / "from the English tip to the Spanish tip — keep the meaning, change the language") is missing: the bead string just hangs off a wavy line between bubble and calculator, with no language directions or tips, so "change the language" is not visible. Bead string also dangles below the line in a loose loop. Balloons exact and clear. |
| P13 | B086.5 | CONFIRMED | Glowing paper card with code tags "Attention Is All You Need" and "Google · 2017", translation arc between two beams behind it. 1 balloon exact, clear (~40 px from nearest faint line). 2 tags, on the card by design. |
| P14 | B086.6 | CONFIRMED | Many coloured pins and threads added around the origin, including links between non-adjacent directions: relationships pinning directions down. 2 balloons exact, order correct, clear. No tags. |
| P15 | B086.6 | OFF | Push forward along the gold English beam to its arrow cluster reads (other lines dimmer, motion streaks), but the "English" tag (≈1150–1320, 200–255 px) floats in empty void ~250 px above-right of the cluster and far from the beam, not next to what it names (rule 3). Note: side language lines are still fairly bright; "fade into the dark" is only partial (not OFF on its own). |

## Exact fixes for OFF panels
- P3: in the tag-placement code, move the "Spanish" tag next to the orange beam on the near side of the balloon, e.g. centered ≈(900, 770) px, just below the beam (beam y≈720 at x=900), keeping ≥6 px from the beam and the balloon. Leave picture and balloon unchanged.
- P5: move the code tags off the cluster centers: "boat" to just below the left cluster ≈(340, 585) px and "barco" to just below the right cluster ≈(1700, 585) px (or above the yellow shapes), so neither covers a local origin or a yellow boat shape. Picture and balloon unchanged.
- P12: regenerate (or composite) the picture so a sentence bead string is carried from an English direction tip to a Spanish direction tip (gold and orange beams from one origin, tags "English"/"Spanish" beside their tips), with the faint chat-bubble outline on the left giving way to the calculator outline framing that carry; beads sit on the path, no dangling loop. Keep both balloons unchanged at the top.
- P15: move the "English" tag right beside the gold beam/arrow cluster, e.g. centered ≈(1200, 520) px just right of the cluster, ≥6 px clear of the arrows. Optional: dim the side language lines further so the "others fade" reads.

Tally: CONFIRMED 11 / OFF 4 / MISSING 0.


## Re-check (round 2)
Checker: fresh independent subagent (did not make the panels), 2026-12-13 03:39 EST. Method: viewed redone p03/p05/p12/p15.jpg (2048×1152) at full size; PIL crops in /tmp of p05 boat tag, p12 balloon-to-frame gap and p12 lower frame; checked each against desc_v1.json "moves" and panels_v1.json balloons/tags; read balloons by eye (all 5 strings word-for-word exact).

| Panel | Beat | Verdict | Reason |
|---|---|---|---|
| P3 | B083.1 | CONFIRMED | Fix applied: "Spanish" tag (≈900–1085, 770–825 px) now sits just below the orange beam on the near side of the balloon, ~110 px under it with nothing between, reads as the beam's label; "English" on its beam. Carry through the origin out along orange toward the cluster reads. 1 balloon exact, ~60 px clear of the beam. 2 tags. |
| P5 | B085 | CONFIRMED | Fix applied: "boat" (≈340–458, 587–640) and "barco" (≈1700–1838, 587–640) now just below their clusters, ~30 px under the lowest arrows, clear of local origins, yellow shapes and the beams (crop checked). Both local spaces on directions from one origin + soft arc reads as translation. 1 balloon exact, clear. |
| P12 | B086.4 | OFF | Main idea now reads: bead string travels along an arc from the English (cream) tip to the Spanish (orange) tip of two beams from one origin, tags beside each tip, small chat-bubble outline bottom-left as the earlier idea. Both balloons exact, left→right order, balloon 2 ≈11 px above the frame (passes). But the "calculator outline" is only a plain rounded rectangle with no calculator cue (no display, no keys), so it reads as a screen/window, not a calculator; the chatbot→text-calculator contrast the balloons name is not visible. |
| P15 | B086.6 | CONFIRMED | Fix applied: "English" tag (≈1200–1372, 520–577) now right beside the arrow cluster at the head of the gold beam, ~90 px right, clear of the arrows (sits over faint streak lines only). Push forward along English reads; side lines dimmer. 1 balloon exact, clear. |

### Exact fixes for OFF panels (round 2)
- P12: give the frame a calculator identity without touching the carry: in code, add a display strip inside the top of the frame (thin rounded rectangle ≈(260–1790, 335–370) px or a short slot top-left, ≥6 px from balloon 2 and beads) and a small key grid (e.g. 3×3 rounded squares ≈1600–1780, 950–1110 px, bottom-right, mirroring the chat bubble at bottom-left), same thin orange line style. Keep balloons, beads, beams, tags and chat bubble unchanged.

Round-2 tally: CONFIRMED 3 / OFF 1 / MISSING 0. Unit 9 overall now CONFIRMED 14 / OFF 1 / MISSING 0.


## Re-check (round 3)
Checker: fresh independent subagent (had not seen p12 before), 2026-12-13 03:45 EST. Method: viewed p12.jpg (2048×1152) at full size; per-pixel column reads with PIL at x=1000–1800, y=298–320 for the balloon-2-to-frame gap; balloons read by eye word for word.

| Panel | Verdict (CONFIRMED/OFF/MISSING) | Evidence |
|---|---|---|
| P12 (B086.4) | OFF | Everything reads except one thing: an English (white-gold) tip and a Spanish (orange) tip, both tagged, with a bead string carried along an arc from English to Spanish; the frame now reads as a calculator (display strip ≈600–1450, 340–372 px, 3×3 key grid bottom-right); a small chat-bubble outline sits apart at bottom-left; 2 balloons, exact text, in order; no other labels. The problem is the gap: balloon 2's dark outline ends at y=307 and the frame's orange line starts glowing at y=312–313 (x=1000–1400), so only ~4–5 px are clear, under the 6 px minimum (the 9 px earlier passes measured to the cream fill, not to the outline). Fix: move the calculator frame top down ≥6 px (e.g. top edge from y≈313 to ≈321, display strip with it), or move balloon 2 up 6 px. Change nothing else. |


## Re-check (round 4)
Checker: fresh independent subagent (had not seen p12 before), 2026-12-13 03:48 EST. Method: viewed p12.jpg (2048×1152) at full size; PIL per-column scan x=975–1660 for balloon 2's lowest dark-outline pixel vs. the first glowing pixel of the frame's top line; balloons read by eye word for word.

| Panel | Verdict (CONFIRMED/OFF/MISSING) | Evidence |
|---|---|---|
| P12 (B086.4) | CONFIRMED | English tip (white-gold) and Spanish tip (orange) on two beams from one origin, tagged "English"/"Spanish" beside them; bead string arcs from English to Spanish. Frame reads as a text calculator: display strip ≈600–1450, 340–372 px and 3×3 key grid ≈1600–1770, 950–1100 px. Small chat-bubble outline set apart at bottom-left (≈240–365, 1048–1130). 2 balloons, exact text, left→right in the required order. No labels besides the 2 tags. Clearance: balloon 2's dark outline ends at y≈291–297 depending on column; the frame line's glow starts at y=312 → minimum 14 px clear (tightest at x=1005: outline 297, frame 312), passes ≥6 px. Balloon 1 is far from all content. |
