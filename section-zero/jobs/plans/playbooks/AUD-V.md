# AUD-V: voice line cut / clean / place
Family: FIX. Output: `EXE-<J>` + voice asset. Land via `plans/context/stage_writer.py enqueue` on muse/sz-next (no stretch branch).

## Expected duration
Median **0:01** (n=1) for the cut itself; place + listen + validator ~1–2 min. Provisional.

## Rules
**Read `plans/knowledge/VOICE_FAL.md` first** (house recipe, line-writing rules, receiving checklist). Fal (Hadi's clone) only for Hadi-approved final text; drafts/placeholders/A-B tests use Ravi's TTS (`/opt/hatch/bin/tts`), named like the real take.
Load: `plans/knowledge/PACING.md` — placement gaps between lines 0.6–1.2 s (target 0.8–1.0 s); sentence gaps inside a take 0.4–0.7 s (VOICE_FAL); never time-stretch.
Load: `plans/knowledge/SYNC.md` — a placed line's word onsets are the sync reference for its beat's pulses: measure them on the waveform (first consonant of the stressed syllable) and hand them to the pulse job; never shift a clip to fit a picture.
Only clean voice-only files (one file per line, ChatGPT's cloned-voice takes from Drive Section Zero/working); never
material cut from the old mix. New takes in Hadi's cloned voice are requested by Ravi via HQ.json, never by a worker.

## Scope
Run only your execution-list row(s) from the PLAN, exactly as written; record the plan's effectiveness metric if the row
asks you to. Anything you cannot do as written: stop that row and write why to PLAN (deviation), never improvise.

## Steps
1. Job start + worktree. Copy the take to `system/scenes/assets/voice/lines/<id>.wav` (48 kHz, untouched) or cut with
   `ffmpeg -ss A -to B` at zero crossings with 10 ms fades (log the exact A/B).
2. Register in your fragment `assets`; add/modify the clip in your fragment `audio_runs` (`{id, asset, time:[a,b], gain, why}`),
   keep clip order by start time.
3. `capture2.py <root> - --audio-only /tmp/$J.wav --audio-range a-1 b+1`; listen; check no word missing at the edges
   (transcribe the range with whisper and diff against the Doc text). New takes: run the VOICE_FAL receiving checklist.

## Verification before done
Transcript of the rendered range equals the Doc line; no clicks (peak of 1st/last 10 ms < −40 dBFS); loudness unchanged
outside the range.

## Worked example (real)
B033 "Now, back to the tray." — line-b033b placed from the new clean take (m-muse-005).

## Lessons (edited in place, newest wins)
- (none yet)

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "AUD-V: ..." --deliverable <Drive link>` (COMMON §5).
- Placing takes (J0107): work in a copy of pipeline/wt with a .sz_worktree.json state file (no fresh download); remove pipeline/wt untracked leftovers (old sfx/score-bed WAVs) before commit; locked builder fragments keep their windows, give them timeline.json.

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: commit on per-stretch branch (three-branch model) → stage_writer enqueue on sz-next
