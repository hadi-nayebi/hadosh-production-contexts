# JSON-P: pulses from forced alignment (spoken mention → object pulse)
Family: FIX. Output: `EXE-<J>`. Land via `plans/context/stage_writer.py enqueue` on muse/sz-next (no stretch branch).

## Expected duration
Median **0:42** (n=2, IQR 0:28–0:56) for compute + apply + validator; alignment of a new clip adds ~1 min.

## Rules (Hadi / DECISIONS.md)
One pulse per spoken mention of an on-screen object; peak at stressed-syllable onset − 20 ms; never two at once;
≥ 0.5 s apart; only when the narration names the object; no decorative glints. Shape (v14): scale +10 %, attack 0.15 s,
release 0.20 s, eased, no colour change. Basis: ITU-R BT.1359 (~45 ms), cueing meta-analysis (STANDARDS.md), attentional blink — the ≥0.5 s spacing is experimental, not practice (Dux & Marois 2009; `plans/knowledge/DENSITY.md`).

Load: `plans/knowledge/DENSITY.md` — one pulse per mention, ≥0.5 s apart, never two at once; a shared onset across signals is one pulse, merge them.

## Scope
Run only your execution-list row(s) from the PLAN, exactly as written; record the plan's effectiveness metric if the row
asks you to. Anything you cannot do as written: stop that row and write why to PLAN (deviation), never improvise.

## Steps
1. Job start + worktree.
2. Word times: forced alignment of the PLACED clean voice clip (vosk/whisper in `~/workspace/tools/`), stored like
   `b011-015/align.json` (`{clip:{words:[[w,s,e]], env:[...]}}`, hop 5 ms).
3. Onset: `b011-015/pulses.py` `onset(clip, word, k, stress)` refines the word start to the energy onset (30 % rise above the
   local minimum); stress=2 for second-syllable stress. Scene time = clip time[0] + onset.
4. Anchor the pulse to the word, not to seconds (JSON_COMPARTMENTS.md class 26/29): beat `events` entry
   `{word_id, do: "pulse", object}` with the beat's word table (`words: [{id, word, onset_s}]`, beat-local, from the
   take's alignment) — a take swap then moves the pulse with the voice. Legacy picture beats still use signals:
   write signals named `pulse-<object>-bNNN` (into YOUR fragment's `signals`), `at` = onset − attack − 0.02, plus
   `mention` and `sync` fields; add `{"signal":..., "out":"scale","gain":1}` to the object's scale track `add` list.
5. Check spacing (≥0.5 s, no overlap across objects) with a script; validator; warm PNG frames + listen to the range audio.

## Verification before done
Every pulse has a matching spoken word in the transcript; peak within 45 ms of the onset (print table); no overlaps.

## Worked example (real)
v14 c0cb6f5 (B011–015): `b011-015/pulses.py` + `pulsefix.py`, rows in `b011-015/pulse_rows.json`; peaks 20 ms before
the onset; 13 s and 1:11 runs (the two measured rows).

## Lessons (edited in place, newest wins)
- (none yet)

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "JSON-P: ..." --deliverable <Drive link>` (COMMON §5).

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: commit on per-stretch branch (three-branch model) → stage_writer enqueue on sz-next
