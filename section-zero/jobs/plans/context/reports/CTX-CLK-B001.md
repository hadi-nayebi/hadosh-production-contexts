# CTX-CLK-B001 — clock row B001 sourced (2026-12-11 21:36-21:38 EST)
Rows pasted FIRST into context/B001.md ## CLOCK (CTX-CLK-B001) + PASSES line.
Clock: cut=film=0.000-5.267, offset 0.000 measured (voice-01 cut @0.000 ncc0.998 = live [0,4.895]); spec end 5.260 (-0.007 rounding, trustworthy here unlike B036+); speech 0.06-4.85, B002 boundary 5.267 vs take 5.300 vs speech 5.35 distinct. CLOCK.md has no B001 row (B036-B050 only) — row lives in beat file.
STATS new_items=6 sourced_items=6 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. B001 cut/film 0-5.267 offset 0.000 — src: assets-intake/review/final_clock.json key "1"; plans/jobs/CTX-L-B001/b001-005.live.json beats[id=B001]
2. Spec 0:00.000-0:05.260, end -0.007 vs final_clock — src: assets-intake/review/spec.json beats["1"]
3. voice-01 in cut @0.000 ncc 0.998, live [0,4.895] — src: assets-intake/INTAKE.md:108; b001-005.live.json audio_runs[id=voice-01]
4. B002 start 5.267, take 5.300, speech 5.35 — src: final_clock.json key "2"; INTAKE.md:109; context/B001.md ## AUDIO end_gap_to_B002
5. CLOCK.md covers B036-B050 only, spec 3.1-3.8s early from B036 — src: context/CLOCK.md:1,26
