# OBS — explaining attention + YouTube end screens / cards (topic 8, HQ-asked 2026-12-11 17:36)

HQ direction hq-20261211-1736-arcend asked Learning for: "standards for explaining attention to a nontechnical audience (one idea per beat, depth shown visually) and YouTube end-screen/card timing (last 5-20 s)". This run takes that HQ-asked topic instead of rotation topic 8 (transitions); rotation resumes at 8 next run.

## Research

### One idea per beat (Mayer — segmenting, signaling, coherence)
- Mayer (2020), Clinical Anatomy 33:2–11, 10 principles from ~100 studies: **segmenting** — break a lesson into basic segments each covering one main idea; in 10/10 experimental comparisons learners did better with learner-paced segments than continuous presentation. **Signaling** — highlight essential material (arrows, colour, spoken emphasis). **Coherence** — remove extraneous material (18/19 tests, median d=0.86, Mayer 2023 summary). **Redundancy** — graphics + narration, not graphics + narration + same text on screen (narration over text d=1.00, 18/19 tests). **Temporal contiguity** — narration and graphics at the same time. Signaling meta-analysis (2020, 29 experiments): d=0.38; Mayer's median 0.70. Segmenting meta-analysis (2019, 56 investigations): small–medium effects on retention and transfer.
  Source: http://vumc.org/faculty/sites/default/files/Medical%20Education/Multimedia%20approach%20to%20medical%20edu.pdf
- Mayer, Fiorella & Stull (2020): five video-specific moves with experimental support — dynamic drawing (sketch the diagram while explaining it, not finished first), gaze guidance, generative activity (prompt the learner to summarise/explain during the video).
  Source: https://www.future-proof.app/research-video-lectures/
- Guo, Kim & Rubin (2014), edX logs (6.9M sessions, 862 videos): median engagement at most ~6 minutes whatever the video length; segment in the script, one idea per chunk, not by slicing a finished lecture.
  Source: https://simpliauthor.com/elearning-course-design-best-practices/

### Showing attention depth visually (practice + the mechanism itself)
- Vaswani et al. (2017), "Attention Is All You Need": Attention(Q,K,V) = softmax(QKᵀ/√d)V. Every row of weights sums to 1 (softmax per query). One head asks one question; multi-head = many questions in parallel (syntax, semantics, coreference).
- Visualisation practice (KodeKloud / code4tomorrow / mathtomachine): heat maps are the standard view — rows = queries (tokens attending), columns = keys (tokens attended to), colour intensity = weight. Show ONE head and ONE layer at a time (a head's pattern is only readable alone; average across heads blurs it). Read one query row at a time: which tokens it attends to, how much.
  Sources: https://notes.kodekloud.com/docs/NVIDIA-Generative-AI-LLMs-Associate-Certification/Data-Analysis/Visualizing-Transformer-Attention-Weights/page · https://www.code4tomorrow.org/learn/courses/natural-language-processing-and-generative-ai/lessons/reason-about-attention-and-context-budgets-explore · https://www.mathtomachine.com/tools/attention-mechanism-visualizer
- code4tomorrow's worked example is Hadi's bank example exactly: "bank" next to "cash" drifts toward money, next to "river" toward water; weights split 0.36/0.36/0.25, rows sum to 1. The film's ARC-END attention beat (bank) should show the same drift: one word, its weights, before/after.
- Depth = passes: each pass re-mixes every word's direction from its past; one pass can be wrong, deeper passes settle. Visually that is one visible change per pass — never all passes at once, never a static "attention = lines everywhere" frame.

### YouTube end screens and cards (YouTube Help rules + practice)
- End screen (YouTube Help, via guides): last **5–20 s** of the video only; video must be **≥25 s**; up to **4 elements** (16:9); at least one must be a video/playlist; link elements need Partner Program; not on made-for-kids videos; card teasers and watermarks are **suppressed** while the end screen shows.
  Sources: https://www.ytdetective.com/blog/how-to-use-youtube-end-screens-and-cards · https://www.aknmimm.com/blog/youtube-end-screens-and-cards
- Practice (Henify / Mark Studios / 1kreach, 2026 guides): **2 elements convert better than 4** — one specific next video + subscribe; **15 s is the sweet spot** (20 s feels like dead air, 5 s gives no time to read/decide); keep talking through the first ~10 s of the end screen; build it into the edit with a clean plate underneath, not bolted on; ≥15% padding from edges.
  Sources: https://henify.com/blog/youtube-end-screens-cards-guide · https://www.markstudios.com/blog/youtube-session-time-playlists-end-screens-cards
- Cards (YouTube Help + practice): up to **5 per video**; each fires a teaser for **~5 s**, then collapses to the small "i" icon; a card fired **within ~5 s of the spoken mention** out-clicks a generic card several-fold; **never in the hook, never mid-payoff, never in the final 20 s** (teaser suppressed there); 1–3% click-through on thoughtful long-form placements; use 1–2 per video, not 5 — each extra teaser is another interruption.
  Sources: https://1kreach.com/blog/youtube-info-cards-2026-in-video-annotation-overlay-creators-stopped-using · https://1kreach.com/blog/youtube-cards-2026-in-video-click-prompts-most-channels-ignore · https://www.asendify.co/blog/do-youtube-cards-make-viewers-leave-mid-video/

## What the film measures (attention_census.py on live JSON, B001–B039)
- 39 beats in the live fragments (B040 not in live JSON — BEAT-ADD pending). Narration sentences/beat: median 2, max 5 (B032, 36 words). Beats with ≥4 sentences: B029 (4), B032 (5), B035 (4).
- Multi-idea flag (≥3 sentences + ≥2 new labels): 1 beat — **B009** (3 sentences, 6 new labels). B031: 1 sentence but **8 new labels in 2.77 s** (15 labels on screen) — already P143 (density/clutter).
- Depth/mechanism: **zero** beats in live B001–B039 name layers, passes, depth or attention — the attention content does not exist in the live film yet (ARC-16..19 PROPOSED, ending map v0).
- End-screen zone: **none exists** — the live JSON ends at B039 (278.9 s, mid-film); there is no end card, no clean outro plate, no verbal handoff planned. The ending (B105–B109 + 13 new suffix beats, ~15:28 total, OPEN) must carry the plate.
- Card moments: 1 in live beats — **B007 at 23.9 s**, narration names "the language model that researchers at Google built" — the setup the ARC-END 2017-paper callback pays off. No card fires anywhere in the live film today.

## Rules carried into ATTENTION.md
One idea per beat (≤2 sentences target, ≥4 flag); new labels ≤2/beat; one head + one layer + ≤8 tokens per attention view, one query row at a time, rows sum to 1; one visible change per attention pass; end screen 5–20 s (target 15 s), 2 elements, clean plate, voice through first 10 s; cards ≤5 hard / ≤2 target, teaser ~5 s, within 5 s of the spoken mention, never in hook/payoff/final 20 s; callback card fires at the Attention beat when the paper is named.
