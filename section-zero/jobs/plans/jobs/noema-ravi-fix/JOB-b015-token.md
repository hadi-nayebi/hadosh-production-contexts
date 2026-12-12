---
id: JOB-b015-token
row: ?
beat: B015
family: ?
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: no
  sourced_items: ?
  minutes: ?
start: "10:25"
end: "?"
branch: ?
---

# JOB-b015-token — B015 quoted 'twice' picture token (R-V12d)

## Pending
Live B015 narration: `We could give anything twice yacht's number by putting its name over eight. That "twice" belongs to the numbers, not to the words.` Picture had no quoted-"twice" token (R-V12d follow-up, live 3f47149). Create asset + JSON node, exact placement/timing/pulse, integrated-v5. Verify cap/contrast/no overlap. 5-min cap, 2026-12-11 10:25 EST.

## Observe
- Live fragment b011-015 (fetched live, in integrated-v5/live/): B015 beat 74.945–83.412, voice-15 clip 75.0371–80.9858, Ravi speed 130, hadi:null. Node ids identical to integrated copy; on_screen_text lacked "twice".
- Scene geometry: stations canoe x494 / yacht x658 / galleon x986; brass rule [312,436,774,36]; numerals y473 h67; anything stone [895,305,182,77]. Free band above rule centre.
- Onset: local B015_ravi.wav envelope segments — sentence 2 "That" ~3.65s, "twice" ~4.02s, speech ends ~5.95s. Live clip speech ~5.95s from 75.037 → onset est. 75.037+4.02≈79.06, scaled ≈79.02. Estimate ±0.1s, player verify owed.

## Plan
Cream stoneware plaque token “twice” (quoted, as spoken), cap ≥34, ink-on-cream ≥7:1, centred above brass rule/numbers (twice belongs to numbers), fade in on onset, pulse peak onset−20ms amount 0.10, hold to beat end.

## Execute
- Asset: `integrated-v5/assets/opening/muse/final/token-twice-b015.webp` 690×204 (3× of 230×68 display), lossless WebP 5,026 B, sha256 `e6d8543c3c64e6ec59fa46881c94d684f3afe57e3bef36b0e6eacb5d2b6649ea`. DejaVu Serif Bold 48px display, cap height 35px. First render clipped quotes at 190px box — caught visually, widened to 230px, re-checked.
- Node `token-twice-b015` appended to `in-teaching-surface-1` in `integrated-v5/section-zero/b011-015.json` (based on LIVE fragment): box [525,150,230,68], time [78.85,83.412], opacity 0→1 78.85–79.0, scale base 1 + signal add.
- Signal `pulse-twice-b015`: at [78.85], amount 0.1, attack 0.15, release 0.2 → peak 79.00 = onset−20ms.
- `written.on_screen_text` += `"twice"`. Root `integrated-v5/section-zero-b001-035.final.json` assets += `token-twice-b015` src+sha256.

## Verify
- Cap 35px ≥34 PASS. Contrast ink (34,24,13) on cream (246,238,220) = 15.1:1 PASS ≥7.
- Overlap: box [525,150,230,68] vs anything/rule/yacht-stone/numerals — 0 overlaps; in-frame 1280×720 PASS. Pulse-scale ×1.10 (253×75 centred 640,184) still clear of rule y436 and anything x895.
- JSON parses (fragment + root). Asset visually read: quotes unclipped, legible.
- NOT verified: in-player render/onset exactness (±0.1s estimate), tray background contrast in situ. No film PASS claimed.

## Condense
Token exists in integrated-v5 only; integrator (Ravi) applies fragment+root asset+webp, verifies onset in player, adjusts pulse at if needed. Lesson: render-check text assets — first box clipped quotes despite correct cap math.
