# ATOM-B041-1 — B041 pauses → DUPLICATE (cut values superseded; standing targets already set/planned), no EXECUTE row
- Asked: set skeleton audio-run pauses to cut values — before 1.16 s, after 1.30 s (plans/context/B041.md:19 clock.cut_gaps, checked 5/5).
- Why not 1.16 before: standing SKEL-FIX chain gap target 0.650 s overrides; SKEL-FIX-B041 already set it (sz-next 3bff580, B041.md skel-fix-b041) and PLN-B041 D-decisions keep pace 5.06 / gap 0.65 untouched.
- Why not 1.30 after: superseded — level scan + HAND correction measure after = 1.64 s deliberate search silence (B041.md aud.gaps, handoff NEIGHBOURS B041→B042; B042 "Look" 271.87, not 271.54).
- Current staging (state.json head 6e1b5cb, rem b040-045.json blob 50b53a7c = local mirror work/alt-land-b068-mirror, same blob):
  - system/scenes/section-zero/b040-045.json audio_runs["audio-skel-b040-045"]: voice-b040 [278.487,280.52325], voice-b041 [281.173,283.608667] → gap before = 0.650 s exactly; beats B041 start 281.173.
  - voice-b042 starts 284.0; B041 speech end ≈283.348 (clip end − trail 0.261) → gap after 0.652 s, not yet the deliberate 1.64.
- After-gap change already owned: PLN-B041.md J5 (B042 onset = speech end + 1.64 ≈ 284.988, deliberate-silence `_why`, downstream cascade via SKEL-FIX chain); EXEC-B041 exec.partial records it owed. A second EXECUTE row here would duplicate J5 and cascade every later fragment — not atomic.
- JSON change from this atom: none. Keys that J5 will touch: b040-045.json beats[B041].end / beats[B042].start, audio_runs voice-b042.time[0] (+ all downstream), `_why` deliberate tag.
- Verify: read b040-045.json audio_runs times above (gap before 0.650); grep PLN-B041.md J5 + B041.md aud.gaps for the 1.64 target; validator/still belong to J5's VERIFY, not this duplicate.
