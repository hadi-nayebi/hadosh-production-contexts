# STORY — explainer story structure (setup/payoff, one idea per beat, signposting, recap spacing)

Rotation topic 9. OBS: `plans/knowledge/obs/OBS_story_2026-12-11.md`, census `plans/knowledge/obs/story_census.py`.

## Rules (number + band + how to measure from JSON)

| # | Rule | Band (min / target / max) | Measure |
|---|---|---|---|
| std.story.segment | One segment (unit) ≤6 min | ≤360 s target; 540 s hard cap (Guo: ~50% watched at 9–12 min, ~20% at 12–40 min) | Unit end−start in the root JSON (story_census.py). Film: live units 39–107 s, all OK. |
| std.story.hook | Hook in the first 30 s | The video's question + the viewer's role posed ≤30 s | First beat narration contains a question or the objective words. Film: B001 at 0.0 s — OK. |
| std.story.organizer | Advance organizer per unit | 1 per unit, in the unit's first beat, ≤1 sentence: states the unit's move and links back to what the viewer knows (Ausubel; Luiten 1980, 135 studies) | Read the unit's first beat narration. Film: U01–U04 openers all state the move/question — OK. |
| std.story.one_idea | One idea per beat | Adopted from ATTENTION.md, not duplicated here: 1–2 narration sentences/beat, flag ≥4 | Count sentences in `written.narration` (attention_census.py). |
| std.story.signpost | ≥1 signpost per beat | ≥1 spoken orienting word (first/next/now/so/but/remember/recall/back/again/earlier/later/finally/as we saw/let's/notice/watch) OR a visual marker (camera move, new label, cut); 0 spoken + 0 visual = REVIEW, never BREACH on the spoken count alone | Spoken count by story_census.py; visual marker checked by eye at PLAN. Film: 21/39 beats have 0 spoken signposts — REVIEW items, incl. 6 in Hadi-approved B001–B010. |
| std.story.setup | Every setup has a payoff beat | 100% of the setups PLAN names carry a payoff beat id; a named setup with no payoff = OPEN gap | PLAN lists setups per unit with payoff beats; story_census.py supplies the candidate list (planted vs paid-off words). Film (word proxy): 177 planted, 65 paid off, 112 unclosed — most are ordinary words; real setups judged by PLAN. |
| std.story.payoff_gap | Setup→payoff gap 60–180 s | 60/80–160/180 s (Cepeda 10–20% of the ~13-min retention interval); <60 s is still working memory, not a return; >180 s needs a reminder line at the payoff | First-reuse time minus first-use time per term (story_census.py). Film: median 27.9 s; 11/65 in-window. |
| std.story.recap | ≥1 recap beat per unit | ≥1 beat per unit that re-uses a term planted ≥5 beats earlier (spaced return); target 1 per ~120 s of film | First reuse ≥5 beats later (story_census.py). Film: 32 such reuses in 279 s — word proxy over-counts; PLAN names the real recap beats. |
| std.story.forward | Payoff becomes the next setup | ≥1 forward pointer per unit: a beat that both closes a thread (reuses an old term) and opens one (introduces a new term) | Beats with both a reuse and a new term (story_census.py). Film: 33/39 beats — OK. |
| std.story.motif | Motifs pay off ≥2× | A motif term (the idea the video is about) is reused ≥2 times across the video, not once and dropped | Reuse counts per term (story_census.py). Film: 33 motifs — number (9), numbers (8), word (7), size (7). |

## Sources
- Guo, Kim & Rubin (2014) L@S — 6.9M edX sessions, median engagement ≤6 min, segment <6 min, 56% vs 31% problem attempts. https://kixlab.github.io/website-files/2014/LAS2014-Engagement.pdf
- Brame (2016) CBE–Life Sci Educ 15:es6 — signaling/segmenting/weeding/modality; ≤6 min ~100% watched. https://pmc.ncbi.nlm.nih.gov/articles/PMC5132380/
- Mayer (2020) Clin Anat 33:2–11 — segmenting 10/10, signaling d=0.38–0.70 (see ATTENTION.md).
- Ausubel (1960/1977); Luiten, Ames & Ackerson (1980) meta-analysis, 135 studies — advance organizers facilitate learning and retention.
- Cepeda et al. (2006) Psych Bull 132(3):354–380 + (2008) Psych Sci 19(11):1095–1102 — optimal review gap 10–20% of retention interval; +64% recall. https://doi.org/10.1037/0033-2909.132.3.354
- McKee (1997) Story — setup layers knowledge, payoff closes the gap; payoff becomes the next setup. http://writeswithtools.com/2015/04/13/setups-and-payoffs-what-are-they/

## Film status (measured 2026-12-11 19:50)
- Segments, hook, unit openers, forward chain: all OK in live beats.
- Signposts: 21/39 beats with 0 spoken signposts — REVIEW at PLAN (visual-marker check still unmeasured).
- Setups: "google" correctly unclosed in live (payoff = ARC-17 callback); "english"/"difference"/"axis"/"grid" flagged for PLAN to place.
- No rule contradicts Hadi's decisions (ARC skeleton, 13-arrow rule, locked ~13:18 runtime — segments are units, not the whole video).

## Load this doc
STD jobs write std.story.* bullets into every beat file (live beats: measure segments/signposts/setups/payoffs; future beats: targets). PLAN names each unit's organizer, setups with payoff beats, and recap beats before the unit is built.
