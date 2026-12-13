# Unit 5 clock table (v1, 2026-12-12 ~23:15 EST)

One clock = screen seconds of our staging render (work/u04-staging copy of muse/sz-next, head 92fbad7; fragment b051-055 lacks LAYER-B055-4 e27f304, picture-only pulse). Beat windows = staging scene JSON beat start/end; speech = faster-whisper small.en words on the rendered mix (groundtruth/words.json, mix 312-372 s). Lead = speech start - window start; tail = window end - speech end. New beats (B049a, B052a, B053a, 2 new B055 sentences) have no window yet; every time below moves when row 9946 lands the locked takes.

| beat | JSON window (s) | speech first-last word (s) | lead | tail | first / last word |
|---|---|---|---|---|---|
| B048 | 310.78-314.81 | 312.00-314.48 | +1.22 | +0.33 | the / way. |
| B049 | 314.81-323.15 | 315.24-322.58 | +0.43 | +0.57 | Remember / direction. |
| B050 | 323.15-329.75 | 323.38-329.64 | +0.23 | +0.11 | Then / it. |
| B051 | 329.75-336.55 | 330.26-336.06 | +0.51 | +0.49 | Those / common? |
| B052 | 336.55-341.06 | 336.76-340.50 | +0.21 | +0.56 | Look / back. |
| B053 | 341.06-347.73 | 341.14-347.38 | +0.08 | +0.35 | We / way. |
| B054 | 347.73-354.66 | 347.98-354.20 | +0.25 | +0.46 | On / together. |
| B055 | 354.66-362.97 | 354.90-362.54 | +0.24 | +0.43 | This / hear. |
| B056 | 362.97-369.82 | 363.20-369.52 | +0.23 | +0.30 | Look / view. |

Check: every panel frame time (panels_v1.json frame_t) lies inside its beat window or, for new beats, at its proposed moment (desc_v1.json proposed_slot).
Panels outside their window: none
