# CTX-CPT-B036-B039 — concept ids + TEACHES/RELIES ON/SETS UP (B036–B039)
start: 2026-12-11 15:39 EST · end: 2026-12-11 15:42 EST · worker: ravi · cap 2.5 min · OBSERVE only
STATS new_items=4 sourced_items=5 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## SOURCES READ
- plans/context/B036.md, B037.md, B038.md, B039.md (STORY/CONCEPTS/STABLE narration rows, re-read this pass)
- plans/context/HADI_WALKTHROUGH_20261211-1352.md (27 lines; steps 1–4) — src: hadi-chat 2026-12-11 13:52
- plans/playbooks/CTX.md (CPT family line: concept ids + TEACHES/RELIES ON/SETS UP, 5/5 ok)

## CLAIMS
1. B036 TEACHES the third number: its direction is straight up from the tray, perpendicular to the last two — src: B036.md:40 STORY, live narration audio_runs.audio-8[voice-b036] "You guessed it again. We need a third number, and its direction, straight up from the tray, perpendicular to the last two."
2. B037 TEACHES the lifted grid is a reference speed: grid plane = zero, above = faster, below = slower — src: B037.md:125 CONCEPTS (C036-039-1, reviewed REVIEW-C-B037-CTX 5/5), final_script.json B037 line "Let this grid mark a reference speed."
3. B038 TEACHES independence: speed changes on its own because its axis is perpendicular to both tray directions; the tray mark stays put — src: B038.md:18 STABLE narration "Watch the speedboat rise. Its mark stays put. Speed can change on its own because its axis is perpendicular to both directions on the tray."
4. B039 TEACHES every vessel gets a speed number, turning the 2D tray map into a 13-ray 3D flower from one origin — src: B039.md:19 narration "What would our map look like if we gave every vessel a number for speed?"; B039.md:34 STORY (checked, reviewed 11/11).
5. CONFLICT (kept OPEN, not resolved): walkthrough step 3 says "13 new arrows" — src: hadi-chat 2026-12-11 13:52 — but code grows only 11 new rays, carrying speedboat+houseboat over from B038 — src: B039.md:37 STORY wording note (flower/flower.py:29); already OPEN as B039 gaps[7].

## CONCEPT IDS (temporary; CPT-MERGE assigns final C###)
- C036-1 third number, perpendicular axis (B036) — RELIES ON C026-031-2 (two numbers point in a direction) — SETS UP C037-1, C038-1
- C036-039-1 lifted grid is a reference speed (B037; already in file, reviewed 5/5 — CPT confirms, no change) — FLAG carried: above/below already meant era (C021-025-3); PLAN must keep the two meanings distinct
- C038-1 speed independence (B038) — RELIES ON C036-1, C036-039-1 — SETS UP C039-1
- C039-1 every vessel a speed number → 13-ray map (B039) — RELIES ON C038-1 — SETS UP B040 second photo; B041–B042 nearest pair (cutter+houseboat ~2.20°)

## COMPLETION (retry 16:00–16:02, attempts 3)
- Claims 1–5 re-verified against beat files (B036.md:40, B037.md:125, B038.md:18, B039.md:19/34/37 — all match).
- Pasted: C036-1 → B036.md ## CONCEPTS (new section); C038-1 → B038.md ## CONCEPTS + gap ticked [x]; C039-1 → B039.md ## CONCEPTS (new section); C036-039-1 confirmed in B037.md:124–125 (already checked, reviewed 5/5 — no change).
- 13-ray conflict stays OPEN in B039 gaps[7]; final C### ids at CPT-MERGE.
