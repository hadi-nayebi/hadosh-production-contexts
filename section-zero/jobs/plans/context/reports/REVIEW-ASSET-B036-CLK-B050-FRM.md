# REVIEW-ASSET-B036-CLK-B050-FRM — review of CTX-ASSET-B036-R2 + CLK-R-B050 + CTX-C-B037-FRM
- Reviewer: rv-2005. Start 13:07:57, end 13:12 EST 2026-12-11 (~4.1 min, just over the 4-min cap — frame-level pixel checks on the FRM claims ran long). json_writes=0. Job-list row 2005 flipped to done.
- STATS.csv rows written FIRST (csv.writer QUOTE_MINIMAL), before this report and before any beat-file edits.
- Note: a previous partial reviewer of this batch reported CLK-R-B050 5/5 and FRM 4/5 with 1 WRONG — both were re-verified from scratch here; the FRM wrong claim is the same one (SPEED-label timing, claim 2), confirmed independently by viewing the frames.

## 1. CTX-ASSET-B036-R2 (B036 ASSET) — 5/5 OK, effective=YES
1. ✅ Live grid rgb(148,142,120) vs cut (38,95,82) alpha 120, 2 px — scene.py:140-142 has grid (38,95,82,int(120*fade)) width 2 and axes (37,87,69,int(170*fade)); live b036-040.json (gh.py 200) prim 28 color rgb(148,142,120) width 2, prim 46 rgb(110,118,94). Matches.
2. ✅ Tags + origin arrows exist only as scene.py recipe; no tag/arrow asset live — scene.py:157,160,162 (cream 9 px + colour 6 px arrows) and :184 label(); live assets keys contain only b036-lblSpeed (no tag/arrow keys). Matches.
3. ✅ Speedboat chips exist live (prims 65–67) but no chip PNG in glaze/scene — live prims 65/66/67 are chip-c62/c62e/c620 sprites, size 1.2308; glaze/scene/ listing has 43 PNGs, none chip files (grep chip|label = 0 hits). Matches.
4. ✅ speedboat00–18.png / houseboat00–18.png are 420×280 RGBA, 19 views; live uses them as atlases — PIL read speedboat00.png = (420,280) RGBA; houseboat00.png exists; live prims 63/64 are sprites with 19-frame atlases. Matches.
5. ✅ B036 clean voice is glaze/voice-level.wav = flower/voice-level.wav — INTAKE_MAP.md L12 and L31 both cite voice-level.wav (worker reported ncc 0.986; identity accepted on INTAKE_MAP's own cross-reference, not re-computed here).
- Reviewer-counted sourced_items = 6 (six PROPOSED asset.* bullets with pass CTX-ASSET-B036-R2 in B036.md lines 143–148). 14-row ## ASSETS table present in B036.md; gaps closed: asset inventory absent, tag/arrow/chip existence — both ticked in the PASSES line. authority_read=y (glaze authority package opened + live fragment 200).
- Promoted: all six asset.* bullets raw→checked.

## 2. CLK-R-B050 (B050 CLK) — 5/5 OK, effective=YES
1. ✅ "Then" onset fresh run 1 = 317.60 — words.json list of {w,s,e}: {"w":"Then","s":317.6,"e":318.1}. Matches.
2. ✅ "Then" onset fresh run 2 = 317.66 — words2.json {"w":"Then","s":317.66,"e":318.12}. Matches.
3. ✅ "it." end = 323.60 in both fresh runs and CLK-2 — words.json, words2.json and CLK-2/words.json all have {"w":"it.","s":323.38,"e":323.6}. Matches.
4. ✅ final_clock "50" start 317.633 = mean of fresh runs — final_clock.json '50': {'start': 317.6333333333333, 'end': 324.9}; (317.60+317.66)/2 = 317.63. Matches.
5. ✅ spec "50" start 314.267, −3.35 s vs measured — spec.json beats "50" start "5:14.267"; CLOCK.md B050 row shows 314.267 (−3.35). Matches.
- Reviewer-counted sourced_items = 5. CLOCK.md B050 row (317.62–323.60) stands, method column cites the two-run mean. authority_read=na (clock job).

## 3. CTX-C-B037-FRM (B037 C, frames) — 4/5 OK, 1 WRONG, effective=YES
1. ✅ Grid lifts off the tray between cut 245.04 and 245.54 — viewed full frames: 245.04 boats sit on the tray, grid flat; 245.54 boats float above the tray, grid plane lifted. Matches.
2. ❌ WRONG — "SPEED label absent at cut 245.54, present at cut 246.04". Viewed the 245.54 frame cropped around the axis top: "SPEED" is already visible (faint, mid-fade-in, with the up-arrow) at 245.54; at 246.04 it is darker/bolder. The label fades in across 245.54–246.04, it does not first appear at 246.04. The EVENTS row ("SPEED label appears 245.54–246.04") is correct as a range; the claim's "absent at 245.54" is false. Marked — WRONG: on the EVENTS row in B037.md.
3. ✅ Chip 3rd slot [6,2,0] at 247.04, [6,2,2] at 247.54 — viewed crops at the chip's lifted position: 247.04 reads "[6, 2, 0]" (0 in rust/red), 247.54 reads "[6, 2, 2]" (2 in rust/red). Matches. (The chip rises with the grid, so a fixed crop misses it — located via visual grounding at (228,410) then (227,282).)
4. ✅ Chip [6,2,3] at 248.04 and brown arrow full length by then — viewed crop: "[6, 2, 3]" (3 in rust/red); brown arrow located at (382,250) in the 248.04 frame and cut-keys i23 (cut 249.1) records the same brown arrow. Matches.
5. ✅ Houseboat below the grid plane at 249.54 — viewed 249.54 full frame: houseboat sits low, below the lifted grid plane, teal SPEED arrow at (384,438); cut-keys entry i=23 (cut_t 249.1) has houseboat "at grid height", so the drop happens 249.1–249.54 as the EVENTS row says. Matches. (Note: the report's cite "cut-keys.json idx23" is the entry with i=23 / cut_t 249.1 — list index 0 in the 25-entry file — the time and content check out.)
- Reviewer-counted sourced_items = 15 (15 EVENTS rows in B037.md, all citing the fresh frames). events_added=15, gaps_closed=1 (fresh 0.5 s frames gap). authority_read=y (glaze authority + live fragment; cut-keys cross-check verified). Effective=yes: sourced 15 ≥3, events 15, wrong 1 ≤1, json_writes 0, authority y.
- Promoted: EVENTS rows for claims 1, 3, 4, 5 carry `— reviewed REVIEW-ASSET-B036-CLK-B050-FRM 4/5` notes (maturity is in the table, not raw/checked bullets — no PROPOSED bullets exist from this job; FRM wrote no PROPOSED section).

## STATS rows added (csv.writer, QUOTE_MINIMAL)
- `CTX-ASSET-B036-R2,B036,ASSET,13:04:25,13:06:00,1.6,6,6,5,0,0,1,yes,rv-2005,0,0,2,no,y`
- `CLK-R-B050,B050,CLK,12:56:55,12:58:58,2.1,0,5,5,0,0,0,yes,rv-2005,0,0,1,no,na`
- `CTX-C-B037-FRM,B037,C,12:50:22,12:55:40,5.3,15,15,4,1,0,1,yes,rv-2005,0,15,1,no,y`
- STATS.csv now 42 rows, 36 effective, 7 wrong of 207 checked.

## Playbook fix
- SPEED-label timing (FRM claim 2): a label that fades in must be reported as a fade-in RANGE with the first faint frame named, never "absent at <t>" from a single frame — the 245.54 frame already shows it faintly. Same rule as the C-B038 pulse lesson (sample at the right times, read the frame you cite). No new CTX.md edit needed here — the "state/colour changes are ranges" rule already exists; the worker just didn't apply it. Flagged for the dispatcher to add a one-line reminder to the FRM/C brief if it recurs.
