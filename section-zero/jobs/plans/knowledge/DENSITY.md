# DENSITY — animated events per beat and visual density for teaching (read before any plan, observe, review or pulse job)
Knowledge doc · source study `plans/knowledge/obs/OBS_density_2026-12-11.md` (learning loop topic 2, 2026-12-11) · edit in place when a delivery teaches something new.

## The rules (numbers first)

| # | Rule | Number |
|---|---|---|
| 1 | **New elements per beat: ≤3–4.** A beat introduces at most 3–4 separately meaningful new things (a label, a prop, a pulse target counts as one). A row of identical items (a fleet of boats, a set of ticks) counts as one chunk only if it arrives as one group and the narration names it as one thing. | ≤3–4 per beat |
| 2 | **One attention-demanding event at a time.** Entries, moves, pulses and camera moves never start together. Minimum spacing between two attention-demanding events: **0.5 s**. | ≥0.5 s apart; ≤2 events/s |
| 3 | **One pulse per mention, never two at once.** Two pulses on the same onset are one pulse — merge the signals. | 1 pulse per onset |
| 4 | **Animate only what the narration is teaching.** A move that shows the content (a boat travelling, a line growing, a map opening) earns its place; decoration (glints, extra motion, unmotivated drift) does not — it costs working memory and teaches nothing. | representational only |
| 5 | **Leave the key state visible after the move.** The result of an animation stays on screen while the narration uses it; never swap it away the moment it lands. If the next idea needs the earlier state, the earlier state must still be visible — the viewer cannot rewind in their head. | hold the result |
| 6 | **One idea per beat, staged.** If a beat must introduce more than 4 things, split it: the beat grows a sub-beat per group, each group cued by its own narration phrase, ≥0.5 s apart. Never dump a whole map at once. | split, don't dump |
| 7 | **Opening establish is the one exception: ≤5, staged.** The first beat of a scene may introduce up to 5 elements, but as a sequence (one arrives, then the next), never simultaneously. | ≤5, staged |
| 8 | **Density is measured, not felt.** Before a stretch plan is approved, run the census (below) on its beats. A beat over the cap is a defect in the plan, not a taste question. | census before plan |

## Why (one line each)
- Working memory holds about 4 things (Cowan 2001); visual short-term memory holds fewer than 4, and a change to something you are not looking at is simply not seen (Wolfe 2006; Rensink et al. 1997).
- After you notice one thing, you are blind to the next for 200–500 ms — a second event inside that window never reaches awareness (Raymond et al. 1992; Dux & Marois 2009).
- Animation helps learning when it shows the content (d = 0.40) and barely helps when it decorates (d = 0.05) (Höffler & Leutner 2007).
- Spoken words and animations vanish as they arrive; long unbroken stretches make the learner hold everything in memory at once, and the animation stops helping (Leahy & Sweller 2011).
- Nine ways to keep load down: narrate instead of printing text, segment, name things before using them, cut the extraneous, cue the essential, put text next to its object, don't repeat the narration on screen, show words and picture together (Mayer & Moreno 2003).

## How to check (before any plan, observe, review or pulse job is done)
1. Event census: `python3 plans/knowledge/obs/events_census.py` (reads the live working tree `pipeline/wt`). Target: **0 beats with ≥5 events, 0 beats over 2 events/s, median ≤1 event/beat**. The census counts entrances + pulses + newly listed labels per beat; it does not count moves or camera moves, and it cannot count B046+ node-driven beats — read those beats' visual notes instead.
2. Pulse spacing: the same script lists film-clock pulse gaps. Target: **no gap <0.5 s** (excluding a verified shared onset). 22 of 42 pulses are cue-named and resolve only at runtime — check those in the player, not from the file.
3. Whole-map reveals (a beat whose notes say "every X named" or "13 arrows"): flag on sight, whatever the census says. Split into groups of ~4, each cued by its narration phrase.
4. Fix density in JSON placement only: stagger arrivals ≥0.5 s apart, split the beat, or hold the finished state longer. Never fix density by speeding the narration up or cutting the words — the words are the lesson.
5. Verify on the phone: after a stagger, check the 412×915 screenshot that each group is readable when it lands, and that no group collides with the previous one.

## Sources
- Cowan (2001), *Behavioral and Brain Sciences* 24, 87–114 — 4 ± 1 chunks — https://clcs-sustech.github.io/course/cse5026/2026/readings/Cowan.2001.the-magical-number-4-in-short-term-memory.pdf
- Wolfe (2006), *Visual Cognition* 14(4–8), 749–780 — visual STM <4 items, change blindness — https://pmc.ncbi.nlm.nih.gov/articles/PMC2574522/
- Rensink, O'Regan & Clark (1997) — flicker paradigm; Simons & Levin (1998) — door study, ~50% missed the swap
- Raymond, Shapiro & Arnell (1992); Dux & Marois (2009), *Neuroscience & Biobehavioral Reviews* 34(6), 947–957 — attentional blink 200–500 ms — https://pmc.ncbi.nlm.nih.gov/articles/PMC2848898/
- Höffler & Leutner (2007), *Learning and Instruction* 17(6), 722–738 — animation d = 0.37; representational 0.40 vs decorational 0.05 — https://doi.org/10.1016/j.learninstruc.2007.09.013
- Berney & Bétrancourt (2016) — animation g = 0.23, g = 0.34 with spoken commentary (secondary)
- Leahy & Sweller (2011); Singh, Marcus & Ayres (2012) — transient information effect; segmenting helps spoken text most — https://www.sciencedirect.com/science/article/abs/pii/S0959475212000369
- Mayer & Moreno (2003), *Educational Psychologist* 38(1), 43–52 — nine ways to reduce cognitive load
- Schneider, Beege, Nebel & Rey (2018) — signalling g+ = 0.53 (STANDARDS §1); Rey et al. (2019) — segmenting (STANDARDS §2)
- House measurement: event census 2026-12-11 (B001–B045: 45 beats, 80 events, median 1/beat; breaks B031 12 events/2.77 s, B041 13 events/4.17 s) — see OBS doc §"What our video actually does"

## Loaded by
STANDARDS.md §3 · playbooks PLAN, OBSERVE, REVIEW, JSON-P, PULSE-ADD · pending job P143.
