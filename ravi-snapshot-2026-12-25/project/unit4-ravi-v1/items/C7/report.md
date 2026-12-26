# C7 — Register highlights land on their words (U4-39/40/41)

## What was actually in the scene (measured, not inventory shorthand)
Each highlight is three coupled plateau envelopes, all starting together:
- **Indicator underline** scale (`B045 | SIZE/HISTORY/SPEED` → `Indicator | *`, Cue Glow material, static colour)
- **Highlight** scale (`B045 | size/history/speed` → `B045 | Highlight*` + depth cues/arrowheads)
- **Glow colour** (`Speed grid | size/history/speed`, `nodes["Glow"].inputs[0]` RGBA; users are exactly those highlight meshes, so no material copy needed; Glow node is renderer-visible)

Original rise→peak (plateau end / fall end):
- SIZE: 1340→1348 (1390/1397), 1337→1354 (1386/1399), 1337→1348 (1388/1399)
- HISTORY: 1402→1410 (1443/1450), 1402→1419 (1437/1450), 1402→1413 (1439/1450)
- SPEED: 1454→1462 (1505/1512), 1454→1471 (1502/1515), 1454→1465 (1504/1515)

The capitalised `B045 | Size/History/Speed` rails are the register slots building in sequence, not the highlight — untouched. Houseboat size move F1337–1363 untouched.

## Change (`apply.py`, idempotent, fresh-copy safe)
Shift **only the two rise keys** (start + peak, handles included) later so the peak/plateau starts exactly on the word; rise duration/shape preserved, plateau-end/fall/exit keys untouched (incl. C3's F1490–1515 and the F1746+ underline reappearances):
- SIZE peak → **F1374 "size"** (indicator +26f, highlight +20f, glow +26f)
- HISTORY peak → **F1426 "history."** (+16f, +7f, +13f)
- SPEED peak → **F1480 "speed"** (+18f, +9f, +15f)

Shifting the whole envelope instead would have pushed SIZE into HISTORY and SPEED past its exit; delaying the rise is the objectively correct retime and keeps the highlight sequence/exits intact. Before each delayed rise, CONSTANT extrapolation holds hidden scale (1e-5) / base glow colour — no stale glow at the old time (audited in verify).

**Lift:** `B044 | Home` location segment F1436–1478 (y-return 1436→1451, hold 1453, z-lift 1453→1478) started 18f before "Lift". Affine time-scaled (keys+handles, ×24/42) to **F1454–1478**: starts on "Lift", end frame/values and relative shape preserved exactly; the boat now holds its history position until the word, then returns+lift in 24f. Keys outside the segment untouched.

## Verify (code only, no render; `verify.py` + scans + diff)
- 31/31 PASS: each channel <100% at word−1, exactly plateau at word frame; hidden/base before rise; exit keys present unchanged; lift at history pos F1453, starts F1454, ends F1478 at original values, no overshoot; size move unchanged.
- `curve_scans.py` F1300–1550: 0 blinks, 0 effective blinks, 0 overshoot, 0 exit drift.
- Before/after F-curve diff (1657 curves): exactly the 33 touched curves changed, no added/removed curves; all key values unchanged (only key/handle frames moved; plateau-end auto-handles recomputed, plateau stays constant).
- Idempotent: second run on the C7 copy is a no-op. Tested on `work/project/opening/Picture-04-C7.blend`; source `Picture-04.blend` never saved over.

## Render proof for coordinator
Declared range F1324–1515; tighter changed-value subranges suffice: **F1337–1374, F1402–1426, F1436–1480** (after each word frame values are identical to original).

## Times
edit 190 s, verify 95 s, total 285 s (estimate 9 min; well inside 2×).
