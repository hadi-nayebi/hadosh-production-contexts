# J0183 — REVIEW of P128 @ ee612a2 (muse/sz-p128) — PASS

Reviewer: rev3-j0132p128 (not the builder p110-0b597ff4, not rev-j0132p128/J0182). Started 06:16 EST, 2026-12-11.

## Checks
1. **Local tree = commit**: GitHub compare 526124d...ee612a2 shows 2 commits ahead (7354cf2, ee612a2), 0 behind. The blob SHA-1 of the wtp files matches the commit: b036-040.json e4d9e31866, slates.json 03d98357de.
2. **Diff scope**: only the two files changed.
   - b036-040.json: node b036-040 time end goes from 1e9 to 294.867, plus `why_end_p128`. J0182 already passed this part.
   - slates.json: slate-B082 time end goes from 554.9217 to 555.4217, the card opacity keys go from 554.5717/554.9217 to 555.0717/555.4217, plus `why_end`.
   - Nothing else changed.
3. **Validator** (wtp): `SUMMARY 0 errors, 2 warnings` (the same warnings as before: slates not referenced by any beat, and mixed-voice fallback).
4. **Cover math from the JSON**:
   - v-B082a = 557.555, so f-B082a = 557.555 − 2.133333 = 555.421667 film.
   - b082-bg opacity goes from 0 at 554.921667 to 1 at 555.421667.
   - The slate ends at 555.4217, which is 33 µs after bg reaches 1. So bg is exactly 1 (held after its last key) when the slate leaves.
   - The slate plate (`room`, full frame, no opacity track) stays opaque for the whole window. Only the card fades. The whole fade is under an opaque top layer.
5. **Render**: 10 frames, warm, heavy lane. The render waited 40 s for the lock, loaded the scene in 29 s, and drew the frames in 8 s. Frames are in `frames/`, contact sheet in `contact_ee6.png`.
   - f16700–16718: the B082 slate (room + card).
   - f16722: the card is half faded over the room.
   - f16726: the bare room plate (card about 0).
   - f16730 and f16740: the beige b082a stage with the dot sphere; f16740 also shows the arrow.
   - **No tray, word map or chips in any frame.** In J0182, f16713 showed the leak. The same moment is now covered (f16712/f16715 show the slate).

## Verdict: PASS
The leak at 557.06–557.55 s is gone, and the fix is limited to the B082 slate fields.

## Follow-up (not blocking, polish)
The card fades out over 555.07–555.42. That leaves about 2–3 frames of empty room (f16725–16726), then a hard cut to beige. Because the slate is the top layer, b082-bg's intended "dissolve over the previous picture" is never seen.

Suggested fix in JSON:
- Hold the card at 1 until 555.4217.
- Extend the slate end to 555.9217.
- Fade the plate and card 1→0 together over [555.4217, 555.9217]. bg is already 1 underneath, so nothing can leak, and room+card dissolve straight into the ball stage.

The slate is a placeholder until stretch b078-082 is built, so this is low priority.
