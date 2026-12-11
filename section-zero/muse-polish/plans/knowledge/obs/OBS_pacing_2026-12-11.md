# OBS_pacing — pauses and pacing in explainer narration (learning loop, topic 1)
Date: 2026-12-11 05:54–06:00 EST · Source study for `plans/knowledge/PACING.md` · Method: standards research + gap census measured on the live working tree (`pipeline/wt`, `plans/jobs/J0173-backward2/speech.py`, film 0–800.4 s).

## What the standards say

| # | Rule | Number | Source (checked) |
|---|---|---|---|
| S1 | Most natural pause: 0.6 s within a sentence; 0.6 or 1.2 s between sentences. Naturalness falls outside that range. Natural speech shows commas 0.38–0.67 s, periods 0.81–1.24 s (ratio ~1:2). | 0.6 s in-sentence; 0.6–1.2 s between sentences | Frontiers in Psychology (2022), *How Pause Duration Influences Impressions of English Speech*, https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2022.778018/full — abstract + introduction re-fetched 2026-12-11, numbers confirmed |
| S2 | Pauses are the listener's thinking time: "the speaker's job is to let the audience think rather than talk, and the only time for thinking is during pauses"; pauses act as rehearsal time for short-term memory. | qualitative | Sugito (1990); Barry (2017), both as reviewed in the Frontiers 2022 paper above |
| S3 | Running rate of narration over film time ≤140 wpm; "optimum about 100 words per minute of film"; narration fills about 2/3 of film time. | ≤140 wpm; ~2/3 density | Verhagen (1994) review citing Dwyer (1978), https://ris.utwente.nl/ws/portalfiles/portal/194533146/Verhagen1994functions.pdf (already in STANDARDS §2) |
| S4 | Speaking rate in educational video: mean 156 wpm; engagement rose with rate, but for 6–12 min videos the 145–165 wpm band dipped. | 156 wpm mean | Guo, Kim & Rubin (2014), ACM L@S, https://up.csail.mit.edu/other-pubs/las2014-pguo-engagement.pdf (already in STANDARDS §2) |
| S5 | Segmenting: break the lesson into meaningful segments with a pause between them; reference dose 5–7 segments with 2 s pauses; pauses of ~1–2 s helped. | 1.5–2 s at unit/section boundaries | Rey et al. (2019), *Educational Psychology Review* 31, 389–419 (already in STANDARDS §2) |
| S6 | Narration pauses are longer than news reading: +486 ms between sentences, +206 ms within sentences. | +0.49 s / +0.21 s | ICPhS 2019 (already in STANDARDS §2) |
| S7 | House voice pace: 4.8–5.4 syllables/s over the speech span (never above 5.5); sentence gaps inside a take 0.4–0.7 s. Never time-stretch. | 4.8–5.4 syl/s | `plans/knowledge/VOICE_FAL.md` (measured on Hadi-approved takes) — consistent with S1 (0.6 s sits inside 0.4–0.7 s) |

What S1 adds that STANDARDS §2 did not have: the 1:2 comma:period ratio, the reason pauses exist (thinking/rehearsal time, S2), and the experimental basis that naturalness — not just comprehension — peaks at 0.6/1.2 s. Nothing in S1–S7 contradicts Hadi's decisions (DECISIONS.md: pauses made in JSON placement only; B018 keeps its silence crop; B087 tail hold in JSON).

## What our video actually does (measured 2026-12-11, live wt)

Speech-to-speech gaps between consecutive placed voice lines, from the waveform (`speech.py`, energy above peak −35 dB, 10 ms hops). 129 lines, 128 gaps, film 800.4 s:

| Measure | Value | Standard | Verdict |
|---|---|---|---|
| Total speech 654.5 s → narration density | **82%** of film | ~2/3 (S3) | DENSE — 15 points over the reference; the film talks through most of its length |
| Median gap / mean gap | **1.10 s / 1.14 s** | 0.6–1.2 s band | Median in band, but the tail is long |
| Gaps in the 0.6–1.2 s band | 70 / 128 (55%) | — | Just over half |
| Gaps > 1.2 s (dead air by S1) | **47 / 128 (37%)** | ≤1.2 s unless a deliberate hold | OBJECTIVE BREAK — systematic, not a few outliers |
| Gaps > 2.0 s | 11 | 1.5–2 s only at unit boundaries (S5) | 9 of 11 are stretch boundaries in B041–B082a (P105/P127 territory); uncovered: B008 2.05 s, B021 2.44 s (B021 is the 2D lift — a unit boundary, likely deliberate) |
| Gaps ≤ 0.6 s | 11 | ≥0.6 s between lines | 3 need a clip check: B033-01 0.02 s (butted after the shutter), B040 −0.00 s (overlap/zero), B007 0.21 s |
| Running wpm (Doc narration ÷ beat duration) | median **171 wpm** | ≤140 wpm (S3) | DENSE — already in STANDARDS §2; lines are long as well as gaps long |

Pattern: gaps cluster at ~0.74 s (newly inserted beats, e.g. B082b–d, B086a–e, B094a–j — tight and in band) and ~1.15–1.75 s (older beats, B001–B082 — systematically ~0.4 s over the 0.8 s target). The over-long gaps are beat-window padding, not voice: the takes themselves are paced 4.8–5.4 syl/s (S7) and their in-take sentence gaps are 0.4–0.7 s.

## Findings

- **F1 (objective): narration density 82% vs ~2/3 reference.** The film is dense on both counts — long lines (171 wpm running) and long gaps. Fix is not slower speech (pace is fixed by the clone, S7) but deliberate silence: gaps in band, and no new words where a pause should do the work. (Hadi's "DON'T STARVE THE AUDIENCE" still applies to wording — keep the why in the line; the pause is the space after it.)
- **F2 (objective): 37% of gaps exceed 1.2 s.** Covered already: B046–B082 long gaps + six 2.4–2.7 s stretch-boundary pauses are P105; B033b→B034 (1.50 s) and B082→B082a (2.71 s) are P127. NOT covered: long gaps in B001–B032 (B008 2.05, B013 1.24, B018 1.56, B023 1.36, B028 1.58, B029 1.22, B030 1.37, B031 1.48, B032-01 1.47) and B087–B109 (B088 1.36, B089 1.46, B093 1.24, B095 1.24) → new pending job P129.
- **F3 (check): three near-zero gaps** — B033-01 0.02 s, B040 −0.00 s, B007 0.21 s — may be clipped onsets or a deliberate butt (B033-01 follows the shutter). Verify by listening before any move; folded into P129.
- **F4 (not a defect): B021 2.44 s** sits on the 2D lift, a unit boundary — S5 allows 1.5–2 s there, and the lift itself needs the hold. P129's verify step must confirm each long gap is not a deliberate hold before tightening it, and tag deliberate holds in JSON (`why`).
- **F5 (consistent): in-take sentence gaps 0.4–0.7 s** (VOICE_FAL) sit inside S1's natural band; no change. The gap standard applies to *between-line* placement in JSON, which is where our breaks are.

## Recommended plans

1. Condense into `plans/knowledge/PACING.md` (rules with numbers, how to check with `speech.py`, sources S1–S7); point STANDARDS §2, CUE-RETIME, AUD-V, AUD-M, PLAN, OBSERVE, P105, P127 at it.
2. Pending fix job P129 (uncovered long gaps + near-zero gap clip checks, ≤100 words).
3. Next-cycle effect check: re-run the gap census after P105/P127/P129 merge — target ≥90% of gaps in 0.6–1.2 s, median 0.8–1.0 s, density ≤75%.

## Blind-spot check
Not looked at: within-line pause placement inside takes (VOICE_FAL owns it; spot-checked consistent); whether long gaps coincide with on-screen motion that needs the time (P129 verify step checks per gap); phone-size listening test of the tightened gaps (P129 verify listens in player context). ChatGPT cut comparison: the cut's gaps are the same placements (we reproduce the cut), so no separate comparison was needed.
