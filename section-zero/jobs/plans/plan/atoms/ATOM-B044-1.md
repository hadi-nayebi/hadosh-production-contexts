# ATOM-B044-1 — B044 pauses → DUPLICATE (before applied; after owned by PLN-B045), no EXECUTE row
- Asked: set B044 skeleton audio-run pauses to cut values — before 0.64 s, after 1.24 s (plans/context/B044.md:40 clock.cut_gaps, checked REVIEW-CTX-CLK-B044-RW). Old held-branch clock (B044.md:42, 295.187) re-derived against current fragment below.
- Current staging (state.json head 6e1b5cb, rem system/scenes/section-zero/b040-045.json blob 50b53a7c = local mirror work/alt-land-b082-mirror, git hash-object equal):
  - audio_runs["audio-skel-b040-045"] voice-b043 [286.666,291.7745] (trail 0.265 → speech end 291.5095), voice-b044 [292.160,295.555167], voice-b045 [296.205,300.749583].
  - gap before = 0.650 s (5304.md:22 arithmetic 0.651); gap after = 296.205 − 295.555 = 0.650 s (SKEL-FIX-B045.md:6, trail/lead 0).
- Before (cut 0.64): standing SKEL-FIX chain target 0.650 s governs (precedent ATOM-B041-1); Δ 0.01 s vs cut, inside PACING.md rule 1 (0.6–1.2). Already applied by SKEL-FIX-B044 row 5304 (sz-next 08cc707), reviewed effective yes REVIEW-SKEL-B044 row 5857.
- After (cut 1.24): >1.2 s → PACING.md rule 6 forbids untagged; the hold is B045's hull-out→bracket sequencing, already owned by PLN-B045.md §3.6 (lines 152-158: tag deliberate `_why` or trim ≤1.2 s, EXECUTE decides with the 0.70 s hull fade). A second row here would duplicate it and cascade every later fragment.
- JSON change from this atom: none. Keys PLN-B045 EXECUTE may touch: b040-045.json beats[B044].end / beats[B045].start, audio_runs voice-b045.time[0] (+ downstream), `_why` deliberate tag.
- Verify: read b040-045.json voice-b044/b045 times above (both gaps 0.650); grep PLN-B045.md §3.6 for the 1.24 s ruling; REVIEW-SKEL-B044 5857 effective yes.
