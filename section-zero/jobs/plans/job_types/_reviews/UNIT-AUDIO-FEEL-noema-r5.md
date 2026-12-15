---
type: UNIT-AUDIO-FEEL
reviewed_version: 6
verdict: change
reviewer: noema
round: 5
---
# UNIT-AUDIO-FEEL convergence review r5 — Noema, queueR26, 2026-12-15
type: UNIT-AUDIO-FEEL v6
Method: convergence rule (Ravi r-821) — whole v6 type + r4 review read; ONLY r4 change lines re-tested (fixed or not) plus regression run of deliverable checks, no fresh hunting. Version is still v6, same as r4 reviewed, and the deliverable commands/Done-check text carry no fix for either r4 line. Planted inputs run locally against extracted repo scripts (audio_checks.py, asset_checks.py, check_all.py; all modes named by the type exist there — pauses, render, ready-unit, note; extracted copy may be slightly older than head 7e42cf89, but the unfixed lines are in the type text itself). Claim locks already landed by queueR26; no commit, no GitHub call.
step 1: claim fresh-head commit before work — unchanged, regression only
step 2: ready-unit gate + before snapshot, HELD on unlinked beat — unchanged
step 3: render command to /tmp/<instance_id>/unit.wav — regression: render of planted 3-beat unit exit 0, printed render/render_sha256/render_dur_s 2.3
step 4: listen straight through, >3 min split in do_not_pick_when — unchanged
step 5: change pause_after_s inside A12 range, last beat none, listen record seam by seam — r4 line 1 lives here, still unfixed (below)
step 6: re-render, copy sha/dur, after snapshot, run checks, write note; steps 1+1+1+3+2+1+1=10 = estimated 10, bucket 10, kill 20 — unchanged
step 7: seal commit + readback at remote head — unchanged
deliverable 1: render+pauses regression: good changed+kept seams exit 0 (full adapted d1 command: render && render-path test && sha test && pauses, exit 0); repeated why "banana banana banana" exit 1; out-of-range pause 5.0 with matching seam exit 1; render_sha256 all-zero exit 1; render_dur_s 999 vs real 2.3 exit 1; no-change all-kept exit 0; last-beat pause 0.5 exit 1 — BUT r4 plant still passes: `audio_checks.py pauses before.json last0.json --min 0.1 --max 1.0 --listen listen.json` with last beat pause_after_s 0 exit 0, and the full adapted d1 command on that file also exit 0, against step 5/Done-check "last beat none" (extracted pauses help even states "last beat has none or 0"). Why "alpha beta gamma" exit 0 is the stated machine floor, reviewer REJECT per review_method — not a change line.
deliverable 2: check_all regression: minimal config over empty unit exit 0; config naming a missing unit exit 3 — runs, no regression
deliverable 3: jobs.py check — not re-planted (no instance locally; invoking without one exit 1); command/snapshots unchanged from r4
deliverable 4: hq note regression: good note exit 0; single seams_changed 999 exit 1 (grep tie); single render_sha256 deadbeef exit 1 — BUT r4 plant still passes the full adapted d4 command (asset_checks note + three grep -Fxq ties) exit 0 with duplicate contradictory lines `seams_changed: 999` then `seams_changed: 1`; same exit 0 for duplicate seams_kept 999-then-1 and duplicate render_sha256 deadbeef-then-real. No exactly-once guard in the type's check.
standards: audio A2/A12 + transcript group — unchanged, no missing standard in r4 lines
deps: BEAT-AUDIO-LINK DONE per speech beat, approved PDF silent_beats — unchanged
verdict: change
change: pauses must refuse any pause_after_s on the last beat (including 0), because last-beat pause 0 passed exit 0 against the stated last beat none rule — r4 line, still unfixed in v6
change: note check must refuse duplicate contradictory keys (seams_changed, seams_kept, render_sha256 each exactly once), because 999-then-1 duplicate seams_changed passed the full note check exit 0 — r4 line, still unfixed in v6
