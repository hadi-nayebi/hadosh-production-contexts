# OBS_density — animated events per beat and visual density for teaching (learning loop, topic 2)
Date: 2026-12-11 07:54–08:07 EST · Source study for `plans/knowledge/DENSITY.md` · Method: standards research + event census measured on the live working tree (`pipeline/wt`, `plans/knowledge/obs/events_census.py`, fragments B001–B109).

## What the standards say

| # | Rule | Number | Source (checked) |
|---|---|---|---|
| S1 | Working-memory capacity: about 4 ± 1 chunks. Only ~4 new, separately meaningful elements can be held at once. | **≤3–4 new elements per beat** | Cowan (2001), *Behavioral and Brain Sciences* 24, 87–114 (already in STANDARDS §3) |
| S2 | Visual short-term memory holds <4 items; a change to an unattended object is missed even when large, and even when the viewer is cued to its location. Focused attention is needed to see change. | **<4 items in vSTM** | Wolfe (2006), *Visual Cognition* 14(4–8), 749–780, doi 10.1080/13506280500195292 — https://pmc.ncbi.nlm.nih.gov/articles/PMC2574522/ ; Rensink, O'Regan & Clark (1997) flicker paradigm; Simons & Levin (1998) door study (~50% missed the swap) |
| S3 | Attentional blink: a second target 200–500 ms after a first is missed in 50–80% of trials; at ≥500 ms detection is >85–90%. The missed item never reaches conscious awareness. | **≥0.5 s between attention-demanding events** | Raymond, Shapiro & Arnell (1992); Dux & Marois (2009), *Neuroscience & Biobehavioral Reviews* 34(6), 947–957, doi 10.1016/j.neubiorev.2009.12.005 — https://pmc.ncbi.nlm.nih.gov/articles/PMC2848898/ |
| S4 | Animation beats static pictures, but only when it shows the content: representational d = 0.40, decorational d = 0.05; overall d = 0.37. | **Animate only what the narration is teaching; decoration does not pay** | Höffler & Leutner (2007), *Learning and Instruction* 17(6), 722–738, doi 10.1016/j.learninstruc.2007.09.013 (26 studies, 76 comparisons) |
| S5 | Same finding, larger sample: animation g = 0.23 overall, g = 0.34 with spoken commentary. | Animation + narration > animation alone | Berney & Bétrancourt (2016), 61 experiments, 7,036 learners (secondary: quoted in search results, not re-fetched) |
| S6 | Transient information effect: spoken words and animations disappear and must be held in working memory; for long segments animation loses its advantage over static graphics. Short segments keep it. Segmenting helps spoken text most. | **Keep segments short; leave the key state visible after the move** | Leahy & Sweller (2011); Singh, Marcus & Ayres (2012), *Journal of Computer Assisted Learning* — https://www.sciencedirect.com/science/article/abs/pii/S0959475212000369 and https://www.researchgate.net/publication/264681373_The_Transient_Information_Effect_Investigating_the_Impact_of_Segmentation_on_Spoken_and_Written_text |
| S7 | Nine ways to reduce cognitive load: off-loading (narration, not on-screen text), segmenting, pre-training (names first), weeding (cut extraneous), signalling (cue the essential), aligning (text next to its object), eliminating redundancy, synchronizing (words + picture together), individualizing. | — (qualitative, the frame for S1–S6) | Mayer & Moreno (2003), *Educational Psychologist* 38(1), 43–52 |
| S8 | Signalling helps retention (g+ = 0.53) and transfer (g+ = 0.33); segmenting helps retention/transfer with lower load. | cue one thing at a time; one idea per beat | Schneider, Beege, Nebel & Rey (2018) (already in STANDARDS §1); Rey et al. (2019) (already in STANDARDS §2) |

What S1–S8 add that STANDARDS §3 did not have: the 0.5 s spacing now has its experimental basis (S3, attentional blink — it was practice before); the per-beat cap now has its basis in visual STM, not just Cowan (S2, <4 items, change blindness); the animation itself is only worth it when representational (S4, decorational d = 0.05); and the transient-information reason to leave key states visible after a move (S6). Nothing contradicts Hadi's decisions (DECISIONS.md/AGENTS.md: pulses only on spoken mentions, no decorative glints, one idea per beat, pre-training before the 2D lift).

## What our video actually does (measured 2026-12-11, live wt)

Event = one new attention-demanding thing in a beat: a layer entrance + a pulse + a newly listed on-screen label. (A move or a camera move is not counted — see blind-spot check.) Census: `plans/knowledge/obs/events_census.py`. Measured range B001–B045 (45 beats, 80 events); B046+ beats are node-driven and their beat metadata carries no layers/text, so they are not counted — a method limit, not a pass.

| Measure | Value | Standard | Verdict |
|---|---|---|---|
| Events per beat, median / mean / max | **1 / 1.78 / 13** | ≤3–4 new elements (S1/S2) | Mostly fine; the max is the problem |
| Events per second, median / mean / max | **0.12 / 0.36 / 4.34 ev/s** | ≥0.5 s apart ⇒ ≤2 events/s (S3) | Two beats over 2/s |
| Beats with ≥5 events | **B001 (5), B009 (6), B031 (12), B041 (13)** | ≤3–4 | 4 beats over the cap |
| Beats with ≥1.0 ev/s | B011 (1.15), B031 (4.34), B041 (3.12) | ≤2/s | B031/B041 are the same two |
| Beats with 0 new events | **20 of 45** | — | Good: the picture mostly holds while narration works (S6/S7 segmenting) |
| Pulse spacing (film-clock: 14 of 23 resolved times) | median gap **3.7 s**, min 0.0 s | ≥0.5 s (S3) | Holds, except the 55.338 triple (F5) |
| Pulses not resolvable from files | **22 of 42** cue-named (`say-*`, resolve at runtime from word_times); 9 of the 23 resolved times are local-clock (b082a+) with no film time | — | Spacing check is partial |

## Findings

- **F1 (objective): B041 — 13 new labels at once in 4.17 s (3.12/s).** "Wide 3D radial map: 13 arrows from one origin, every vessel named on a chip." 13 is 3× the 4±1 limit (S1) and 3× visual STM (S2): the viewer cannot take in 13 simultaneous new elements, they must scan — and change blindness says unscanned ones are simply not registered. The notes' mitigation (slow drift + 1.0 s hold while the viewer searches) gives search time but does not fix intake. Fix: stagger the 13 chips in ~3 groups of 4, each group cued by its narration phrase, or hold the finished map longer. → **P143**.
- **F2 (objective): B031 — 7 new plaques in 2.77 s (4.34 ev/s).** Census counts 12 newly listed labels (15 listed vs 3 in B030); the visual notes say "Seven new plaques and their rays arrive individually, beginning with coracle" — 7 are new arrivals, 5 are established examples newly inventoried. 7 in 2.77 s is still over the 3–4 cap and over 2/s. Staggering ("arrive individually") is the right mitigation; verify the arrivals are ≥0.5 s apart (S3) or it is still a burst. → folded into **P143** (same word-map family).
- **F3 (check, not a defect): B001 — 5 events in 5.27 s.** Opening establish: room/table/computer/book + LLM/WORDS/NUMBERS. At the top of the band, but staged as a sequence (reflection sweep reveals LLM, WORDS lands, NUMBERS lands) and it is pre-training (S7: name the pieces before use). Allowed pattern: opening establish ≤5, staged, never simultaneous.
- **F4 (check): B009 — 6 new labels at the camera-push landing, 7.53 s.** 6 > 4±1 but spread over the push; verify the arrivals are staggered ≥0.5 s apart, else fold into P143's verify step.
- **F5 (check): three pulse signals share the 55.338 s onset** (pulse-2-b012, pulse-4-b012-13, pulse-8-b012-15 — one signal per mention list, all firing at 55.338). The JSON says three pulses at once on "numbers". Verify in the player whether that is one visible pulse or three stacked; if three, merge into one signal. → P143 verify step.
- **F6 (consistent): pulse spacing holds** for every resolvable film-clock pulse (median 3.7 s; no 0–0.5 s pair besides F5). The existing "pulses ≥0.5 s apart" rule is now sourced (S3), not practice.
- **F7 (consistent): the film is mostly sparse.** Median 1 event/beat and 20 beats with nothing new means the picture holds while the narration works — the segmenting/transience practice (S6/S7) is already what we do. Density is concentrated in 4 beats, not systemic.

## Recommended plans

1. Condense into `plans/knowledge/DENSITY.md` (rules with numbers, how to check with `events_census.py`, sources S1–S8); point STANDARDS §3, playbooks PLAN, OBSERVE, REVIEW, JSON-P, PULSE-ADD at it.
2. Pending fix job **P143** (B041 stagger 13 chips in groups of ~4 cued by narration; B031 verify plaque arrivals ≥0.5 s apart; B009 verify label stagger; F5 player check of the 55.338 triple).
3. Next-cycle effect check: re-run the census after P143 merges — target 0 beats with ≥5 events, 0 beats >2 ev/s, all resolvable pulse gaps ≥0.5 s (excluding the checked triple).

## Blind-spot check
Not counted: moves of already-visible layers, camera moves (B009 push, B021 lift, B041 drift — STANDARDS §5 owns those), and B046+ node-driven beats (no beat-level layers/text to count; a node-level census is a future tool job, not filed here). Not looked at: whether B041's 13 chips are legible at phone size once staggered (P143 verify checks on the 412×915 screenshot); whether the B031 plaques' stagger is already ≥0.5 s (P143 verify measures from the JSON). ChatGPT cut comparison: the cut has the same B031/B041 density (we reproduce the cut) — the density is inherited, and fixing it is a "better than the cut" fix, not a fidelity break.
