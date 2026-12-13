# PACING — pauses and pacing in explainer narration (read before any audio-timing job)
Knowledge doc · source study `plans/knowledge/obs/OBS_pacing_2026-12-11.md` (learning loop topic 1, 2026-12-11) · edit in place when a delivery teaches something new.

## The rules (numbers first)

| # | Rule | Number |
|---|---|---|
| 1 | **Between-line gap** (speech end → next speech start, measured on the waveform): **0.6–1.2 s**. Target **0.8–1.0 s** for an ordinary beat change. | 0.6–1.2 s; target 0.8–1.0 s |
| 2 | **After a key idea is named**, while its visual lands: **~1.2 s** (the long end of rule 1, not extra). | ~1.2 s |
| 3 | **At a unit or section boundary** (new chapter, camera lift, inside-the-computer entry): **1.5–2 s** of no new narration while the music carries or the camera settles. Cut only at conceptual breaks. | 1.5–2 s |
| 4 | **Within a sentence** (comma, clause break, inside one take): **~0.6 s**. Between sentences inside a take: **0.6 or 1.2 s**. Natural ratio comma:period ≈ 1:2. House in-take band 0.4–0.7 s (VOICE_FAL) sits inside this. | 0.6 s / 0.6–1.2 s |
| 5 | **Never below 0.6 s between lines** unless the lines are one continuous thought (then check the join is not clipped — a 0.02 s butt is a defect until listening proves otherwise). | ≥0.6 s |
| 6 | **Never above 1.2 s** unless rule 2 or 3 applies AND the hold is tagged deliberate in JSON (`why`). An untagged gap >1.2 s is dead air, not a pause. | ≤1.2 s |
| 7 | **Narration density** (speech seconds ÷ film seconds) **≤ ~75%**, reference ~2/3. Our film measured 82% (2026-12-11) — dense. Fix density with pauses and gap-tightening, never by slowing the voice. | ≤75% |
| 8 | **Running rate** (words ÷ beat duration, pauses included) **≤140 wpm**; optimum ~100 wpm of film. Our median is 171 wpm — flag any beat >170 wpm for a pause check. | ≤140 wpm |
| 9 | **Voice pace is fixed**: 4.8–5.4 syllables/s over the speech span (VOICE_FAL). Pauses are made in **JSON placement only** — never time-stretch a take, never re-record to change a gap. | 4.8–5.4 syl/s |

## Why (one line each)
- Pauses are the listener's thinking time — "the only time for thinking is during pauses" (Barry 2017); they act as rehearsal time for short-term memory (Sugito 1990).
- Naturalness peaks at 0.6 s within sentences and 0.6/1.2 s between sentences; it falls outside that range (Frontiers 2022, two listening experiments).
- Segmenting with 1–2 s pauses between meaningful segments improves retention/transfer and lowers load (Rey et al. 2019).
- Density, not raw rate, is what makes a film feel rushed: long lines + long gaps = a dense film that still drags.

## How to check (before any audio-timing job is done)
1. Gap census: `python3 plans/jobs/J0173-backward2/speech.py 0 800` (reads the live working tree `pipeline/wt`; energy above peak −35 dB, 10 ms hops). Target: **≥90% of gaps in 0.6–1.2 s, median 0.8–1.0 s**.
2. Density: total speech ÷ film end from the same table. Target ≤75%.
3. Running wpm per beat: words ÷ beat duration from the scene JSON; flag >170 wpm.
4. Tighten with `time_insert.py` (negative insert at the gap, CUE-RETIME): move the following beat's run **and its visuals together**; re-snap pulses; validator 0; listen in player context. Never mid-word or mid-move.
5. Every gap you leave >1.2 s gets a `why` in JSON (key-idea landing or unit boundary) or it is a defect.

## Documented exceptions
- **B023 density (2026-12-12, rows 6172/10163):** rule 7 exception for this beat only — 83.7% (6.280 s speech / 7.500 s beat, both modes) stands until/unless the wording or the take changes. It is one continuous sentence with no pause ≥0.15 s, voice pace already inside the 4.8–5.4 syl/s band (rule 9), and the cut itself is 81.7% (6.13/7.5). The minimum hold to reach ≤75% is +0.873 s, which would push the B023→B024 gap from 1.376 s to 2.256 s (over the 1.2 s rule 6 cap and the 2.0 s rule 3 ceiling); the gaps around B023 (1.485 s before, 1.376 s after) already breach rule 6 and are **not** waived by this exception. Moving beat boundaries inside existing silence to change only the density denominator, with zero viewer change, is not a fix. Revisit if the line is reworded or re-taken.

## Sources
- Frontiers in Psychology (2022), *How Pause Duration Influences Impressions of English Speech* — https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2022.778018/full (re-fetched 2026-12-11)
- Verhagen (1994) citing Dwyer (1978) — ≤140 wpm, ~2/3 density — https://ris.utwente.nl/ws/portalfiles/portal/194533146/Verhagen1994functions.pdf
- Guo, Kim & Rubin (2014), ACM L@S — 156 wpm mean — https://up.csail.mit.edu/other-pubs/las2014-pguo-engagement.pdf
- Rey et al. (2019), *Educational Psychology Review* 31, 389–419 — segmenting, 1–2 s pauses — https://maria-wirzberger.de/wp-content/uploads/2019/01/Rey2019_Article_AMeta-analysisOfTheSegmentingE.pdf
- ICPhS 2019 — narration pauses +486/+206 ms vs news reading
- House measurement: gap census 2026-12-11 (128 gaps, median 1.10 s, 47 >1.2 s, density 82%) — see OBS doc §"What our video actually does"
- `plans/knowledge/VOICE_FAL.md` — in-take gaps 0.4–0.7 s, pace 4.8–5.4 syl/s, never time-stretch

## Loaded by
STANDARDS.md §2 · playbooks CUE-RETIME, AUD-V, AUD-M, PLAN, OBSERVE · pending jobs P105, P127, P129.
