# PULSE-ADD: one pulse on one spoken mention
Family: EXECUTE single (or a composite step). Output: a row in `EXE-<J>`. Land via `plans/context/stage_writer.py enqueue` on muse/sz-next (no stretch branch).
Full method and rules: `JSON-P.md` (this is its one-pulse atomic form).

## Target
**≤ 1:15** per pulse (measured JSON-P median 1:11, n=3: 0:13, 1:11, 5:51), +~1:00 if the clip needs alignment first.

## Inputs
Object node id, spoken word + clip id, stressed syllable (1 or 2).
Load `plans/knowledge/SYNC.md`: peak −40..0 ms vs the waveform onset of the stressed syllable (target −20 ms); `at` = onset − 0.17, attack 0.15, release 0.20, amount 0.10, no colour change; one pulse per mention, peaks ≥0.5 s apart.

## Steps
1. Word time from `align.json` of the PLACED clip (or align it); onset refined to the waveform (JSON-P step 3).
2. Rule check BEFORE writing: object at rest ≥ 0.83 s, no other pulse within 0.5 s, the word names this object. Load `plans/knowledge/DENSITY.md` — the 0.5 s is the attentional blink, and two pulses on one onset are one pulse, never two.
   Size: +10% for a whole object; a sphereDots ball scales its dots, so use ~1.5× + opacity lift (J0197). `at` is film time.
   Fails → stop the row, write why (that's a plan deviation, not a skip).
3. Signal `pulse-<object>-bNNN` in YOUR fragment, `at` = onset − attack − 0.02; add it to the object's scale `add` list.
4. Validator; print peak − onset (must be −40..0 ms).

## Done when
Peak −40..0 ms before the stressed onset, spacing ≥ 0.5 s, validator 0/0/0.

## Worked example (real)
J0039 00:35:56–00:41:47 (5:51, incl. a plaque nudge): B021/B024/B025 pulses at cues 127.640/150.427/158.210; J0055 later
measured peaks −20 ms on "numbers"/"galleon"/"yacht".

## Lessons (edited in place, newest wins)
- Time against the placed clip in the film, never the raw take: a retime moves every onset (J0055 found 95/63 ms late).

## Last step
`sz_job.py job end $J --status done --effective "pulse offset <before>→<after> ms" --lesson "PULSE-ADD: ..."`.

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: commit on per-stretch branch (three-branch model) → stage_writer enqueue on sz-next
