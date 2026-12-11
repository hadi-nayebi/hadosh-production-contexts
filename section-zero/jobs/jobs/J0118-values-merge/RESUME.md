# J0118 (P051-M) — values/directions lines to live — PAUSED for one decision (2026-12-11 ~05:03 EST)

## Finding that blocks the brief as written
The brief said: apply ONLY `unhold_film()` from `J0069-values/p054bc/apply_p054bc.py` so B027/B030 no longer freeze.
That does not remove the freeze. The function's own docstring says "structure only, frames identical": it moves the
holds from /film into hold wrappers so P054b/c *can* animate there; it adds no motion. JSON analysis of the
unhold-only result (`/tmp/sc_unhold`, track keys in b026-030):
- the old arrow draws (galleon/yacht/runabout, film-local 167.5–170.0 = scene ~169.6–172.1) are left at OLD-take
  times (they are in REKEYED, which build() is meant to replace) → they play during the first ~1.2 s of the new B027
  line, not on "direction";
- then NOTHING changes until scene ~178.6 → still ≈ 6.5 s in B027 (rule ≤ 3 s);
- B030: still ≈ 2.8 s (170 ms under the rule, plus whatever is static around it).
On e250857 itself the freeze is worse: the yacht arrow is frozen MID-DRAW for 7.7 s.

## What is prepared (nothing pushed yet)
- New branch `muse/sz-values-voice3` from live head `c5a1eaa` (live moved past 428dd9e). Worktree `wt/`.
- `retime.py` re-run on that head after canonicalising b021-025/b031-035 layout → same inserts as e250857:
  B027 +7.70 s @170.9, B030 +2.79 s @202.4, total +10.49 s. Copy: `scenes_retimed/`. Ravi wavs copied into
  `wt/system/scenes/assets/voice/lines/placeholder-ravi/`.
- Option A (unhold only): `/tmp/sc_unhold` — leaves ~6.5 s still in B027 (see above). Not recommended.
- Option B (full P054b+c, minus the b021-025 dims because P091-R/J0119 holds that lock): `/tmp/sc_full`
  (root + b026-030 + new ink tags under assets/opening/muse/b026-030). Events per VERIFY_events: B027 events at
  ~171.0/171.9/172.9/175.3/176.2/176.9/177.7 → largest gap ≈ 2.4 s; B030 ghosts/chevron/ring/bars through 205.
  Cues are file-relative onsets on the Ravi takes, so they hold on the new head.
- Validator: both runs timed out at 200 s under load (load 9–13 after the ~04:36 VM reboot) — NOT yet run to completion.

## Resume (after Ravi chooses)
1. `cp -r /tmp/sc_full/* wt/system/scenes/` (B) — or scenes_retimed only (voice, frozen) — /tmp may be wiped by a reboot;
   regenerate with retime.py + apply_p054bc (save without f21) if missing.
2. `nice validate_scene.py` with no timeout → 0 errors; compute stills 160–215 s from tracks; ASR order of the mix.
3. `sz_job.py commit wt -m "J0118 ..."`; spawn separate REVIEW (`--of J0118`); set reviewed commit in its row;
   `sz_job.py integrate muse/sz-values-voice3 --review <J> --card ../J0069-values/card.json -m "..."`.
4. `sz_job.py sync pipeline/wt`; create P054x.md (remaining: B013 retime + P054a + b021-025 dims + pulses re-snap).
Note: if P091-R (b021-025) integrates first, re-run retime on the new head (retime edits b021-025 voice clips).
