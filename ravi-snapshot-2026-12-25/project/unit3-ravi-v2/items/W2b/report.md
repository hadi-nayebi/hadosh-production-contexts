# W2b · Unit 3 · speedboat-arrow sheen on "perpendicular" (consistency fix F1) — replaces W2

**Deliverables:** `apply.py` (run on a fresh copy of `opening/Picture-03-Ravi-v1.blend`; saves in place; second run is a no-op; refuses a file that already has W2's orange glint), `touches.json`, `times.json`, `verify.py` + `verify.txt` (ALL PASS), `checkpoint.md`. Test copy: `work/project/opening/Picture-03-W2b.blend`. **No render.**

## What it does
- Same carrier as W2: the shaft is cut into 24 length rings, and each ring has its own copy of `Map | speedboat | line` with its own action. The arrowhead gets one copy. This is because `opening/fast` reads only flat Body colour, Bounce colour and Bounce strength. Emission = strength × Bounce colour.
- New look (Unit 2 recognition glint): cream **#FFD694**, converted to linear with the proper sRGB curve = (1.0, 0.6724, 0.2961). Each ring has a weight w(f) that is baked per frame, keys 3965–3987, LINEAR:
  - strength = 0.36 + 1.12·w
  - Bounce colour = original(f) + w·(cream − original(f)), for R, G and B. Alpha is untouched.
- Envelope per ring: smoothstep rise over 4 frames, then smoothstep fall over 5 frames. The rise start moves from 3969 (tail) to 3974 (arrowhead centre). So:
  - The sheen enters at the tail at **3970** and leaves the arrowhead at **3982** (13 lit frames, inside 3969–3983, about 0.5 s).
  - Peaks travel tail → head from 3973 to 3978. Mid-shaft peaks on 3975/3976. The arrowhead peaks last, at 3978, with full cream.
- Outside the band, w = 0, so each ring has exactly the original keyed colour and strength 0.36.

## Checks (code, renderer formula)
- 0 of 1,614 existing F-curves changed. 225 were added, all on the 25 sheen materials.
- Only one mesh changed (the shaft). Only two assignments changed (shaft and Arrowhead.013).
- `Head | speedboat` keys are identical. The pin and Copper line keep the original material.
- At every scene frame outside 3965–3987 (whole frames and half-frames), every channel equals the original curve or 0.36.
- Emission at render start **3962** and end **3990**, and at every frame ≤3969 or ≥3983, is identical to v1: (0.181, 0.023, 0.005).
- Colour equals original + w·(cream − original) on every ring at every frame. w stays within 0..1: no overshoot, one rise and one fall per ring, so no blink.
- The sweep is monotonic tail → head: onset, peak and last-lit frames are all non-decreasing.
- Peak emission: ring 13 at 3976 is (1.423, 0.944, 0.415), channel ratio (1, 0.664, 0.292) against cream (1, 0.672, 0.296). The arrowhead at 3978 is (1.48, 0.995, 0.438). Both are cream-tinted, against base orange (0.181, 0.023, 0.005).

## Render (coordinator)
- Frames to render: **3962–3990** (original numbering). Changed frames: 3970–3982.
- Rebuild the fast Renderer after apply, because the mesh and material slots changed.
- Apply this **instead of** W2, not on top of it.

## Times
edit 153 s (including one crash and fix), verify 62 s, total 215 s. Both are within target (≤5 min and ≤3 min).
