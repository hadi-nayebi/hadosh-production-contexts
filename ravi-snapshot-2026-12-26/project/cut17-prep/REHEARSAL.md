# Cut 17 real-input rehearsal — Dec 23, 2026, about 07:56–08:21 EST

This was a scratch run only, without `--final`. Nothing was pushed, uploaded or published, and none of the delivered files were touched. The original scripts are unchanged; their SHA-256 values match the backups in `rehearsal-scripts/*.orig`.

## Inputs (all real delivered files; their hashes match MORNING-RUNBOOK §2.2)
- `inputs-rehearsal.json` is the planned Cut 17: Units 3 v2, 4 v1 and 5 v1, plus Unit 6 from Cut 16.
  - Both Unit 4 traps were applied: the mix is `u4-v1-reviewfix.wav` and the effects file is `u4-v1-effects-reviewfix.wav`.
  - The RETIMED scenes are used for Units 3, 4 and 5.
- `inputs-rehearsal-u6v1.json` makes Unit 6 a real unit:
  - 2,346 frames, `pause_map: plan` and no `cut16_region`.
  - Mix `u6-v1-mix-B.wav` and bed `clean-music/units/u6-clean-bed.wav`.
  - Scene `Direction-06-Ravi-v1-RETIMED.blend`, stem `Direction-06-Ravi-v1`.
- `inputs-rehearsal-u6v1-frozen.json` is the same, except the picture is `Unit-06-Ravi-v1-pre-housefix.mp4`.
  - Reason: during the rehearsal, about 08:12, a Unit 6 follow-up worker began re-assembling `Unit-06-Ravi-v1.mp4` and re-wrote the `u6-v1-mix-*.wav` files.
  - The pre-housefix copy is byte-identical (sha 868707b3…) to the file delivered at 07:52.
  - **Variant (b) therefore proves the mechanics, not the final Unit 6 content.** Re-run it on the final Unit 6 files once they are locked.

## Results

| | (a) Unit 6 = Cut 16, `--u6 B` | (b) Unit 6 = v1 |
|---|---|---|
| Script | `run_cut17.sh` (original) | `run_cut17-u6own.sh` (patched copy) |
| assemble + picture QA | pass, 225 s | pass, about 280 s |
| Film frames | **15,541** (8:38.033) | **15,547** (8:38.233) |
| Picture framemd5 vs sources | 0 mismatches | 0 mismatches |
| Picture vs sound start | pts 0 = 0, ok | ok |
| Units 1–2 audio vs Cut 16 | max diff 0.0; prefix hash matches Cut 16 | same |
| Loudness | −14.6 LUFS / −1.8 dBTP | −14.6 / −1.8 |
| Join 1→2 (locked, as in Cut 16) | pass, −58.0 dB, 1.0 s < −55 | same |
| Join 2→3 | pass, −52.7 dB | same |
| Join 3→4 | pass, −47.4 dB | same |
| Join 4→5 | pass, −56.7 dB, 0.5 s < −55 | same |
| Join 5→6 | pass, −49.1 dB | pass, −49.1 dB |
| Music-free end | 0 s | 0.5 s (the authored fade's last block, see bug 3) |
| Shutter proofs Units 3 and 4 | bed clean at each effect | same |
| package / production / guides / transcript / audio / master / sums / verify | all pass | all pass (after fixes) |
| Master | 6 scenes LINK OK, 73 markers | Unit 6 links `Direction-06-Ravi-v1-RETIMED.blend` 13202–15547 |
| Film sha (scratch) | 6566847c… | a2fb8e07… |

Other notes:
- Whole-film longest low-music stretch under voice: 1.5 s ending at 13.5 s. This is inside locked Unit 1 and the same as Cut 16.
- `sums` reports `readme_mentions_cut17: false`. That is expected: the README/AGENTS drafts are not inserted until the morning build (`--final` needs them).

## Script bugs found (fixed only in copies; Ravi decides whether to adopt them)
Patches are in `rehearsal-scripts/{run,assemble,steps}.patch`. Patched copies: `run_cut17-u6own.sh`, `assemble_cut17_u6own.py`, `cut17_steps_u6own.py`.

1. **The `--u6` flag overwrites a real Unit 6.**
   - Problem: `--u6 B` forces `u6_music=clean`, which replaces Unit 6 v1's built bed with the provisional Cut 16 envelope (no authored fade, duck not raised).
   - Fix (run script): if Unit 6 has no `cut16_region`, set `u6_music='own'` and ignore `--u6`.
   - Cosmetic leftover: the assemble report then labels the mode "cut16 (old Unit 6 score…)". It should say "own".
2. **The production step only adopts Units 3–5.**
   - Problem: `cut17_steps.py` has `if n in (3, 4, 5)`, so a real Unit 6 keeps the Cut 16 scene and stem in the package.
   - Fix: `or (n == 6 and not u.get('cut16_region'))`.
3. **Guide re-timing collapses a cue boundary that falls inside a pause cut** (the real blocker, in `assemble_cut17.py` fmap / shift_csv).
   - Problem: Unit 6 has a −11 cut at 1613. In Cut 16, B062 ends and B063 starts at local frames 1620/1621, both dropped. Both mapped to the next kept frame, so B062.last == B063.first (14832) and `check_rows` failed: "Bad cue or scene at 06 B063".
   - Fix: a `…last` column whose frame was dropped by a plan cut maps to the kept frame before it. Result: B062 = 14539–14831 and B063 = 14832–…, contiguous.
   - Only one other row changes. Unit 4 B044 "Voice master last" moves 9461 → 9460, because it also sat in a dropped frame (now correct). All other Unit 1–5 cue and word rows are identical to (a).
   - A first, broader version of the fix (`fmap(v+1)-1`) broke Unit 1's last cue at the unit boundary. It was caught by `check_rows` and narrowed.
4. **The `--final` gate will refuse Unit 6 v1 under B**, though nothing is wrong with it.
   - Problem: the "music-free end must be 0 s with option B" check sees the last 0.5 s block (−80 dB), which is the authored fade landing on silence on the last frame. That fade is intended.
   - Bed level over the last 3 s, per 0.5 s: −40.3 / −48.5 / −54.3 / −59.3 / −68.8 / −80.0 dB.
   - Suggested fix (NOT applied, not tested with `--final`): when Unit 6 is real ('own'), allow ≤0.5 s, or require the tail to be monotonically fading rather than flat silence.

Nothing blocked variant (a): the original scripts run the planned Cut 17 end to end as they are.

## For the morning build
- Planned cut (Unit 6 = Cut 16): use `inputs-rehearsal.json` as `inputs-final.json` once the locks are recorded. Re-check the hashes, fill in the README/AGENTS drafts, then run `./run_cut17.sh inputs-final.json final --final`. No script changes are needed.
- Cut with Unit 6 v1: adopt fixes 1–3 (and 4 for `--final`) into the real scripts with a dry run first. Then point the inputs at the final, locked Unit 6 video and mix (re-measure frames and hash, and confirm `plan.json` unit 6 still says 2,346 frames).

## Scratch on disk (created by this job; deleting it is Ravi's/Hadi's call)
- `rehearsal-a/` 897 MB
- `rehearsal-b/` 900 MB
- `rehearsal-scripts/` (small)

My own failed first try of (b) has already been deleted.

## Folded into the real scripts (Dec 23, ~08:22–08:37 EST)

Backups of the pre-fold scripts: `rehearsal-scripts/pre-fold/` (identical to the `.orig` files). Evidence: `rehearsal-scripts/fold-evidence/`.

- **Fix 1** (`run_cut17.sh`): a Unit 6 without `cut16_region` sets `u6_music=own`, uses its own built mix/bed and ignores `--u6` (logged). `assemble_cut17.py` now reports mode `own (real Unit 6: its own built mix/bed; --u6 not applied)` instead of the wrong "cut16" label.
- **Fix 2** (`cut17_steps.py`): the production step adopts a new scene for Unit 6 too when it is a real unit.
- **Fix 3** (`assemble_cut17.py`): a cue "…last" frame dropped by a pause cut maps to the kept frame before it.
- **Fix 4** (`run_cut17.sh` gate + `assemble_cut17.py`): the report now carries `tail_profile_db` (last 3 s, 0.5 s blocks). For a real Unit 6 under `--final`, a music-free end of ≤0.5 s passes only if the last four blocks are strictly falling (the authored fade); >0.5 s, or a flat silent tail, fails. Cut 16 Unit 6 under B keeps the old 0 s rule.
- The `*_u6own` copies are now redundant (left in place; they were the rehearsal worker's files).

Regression (scratch dir, deleted after; reports kept):
- **(a)** `inputs-rehearsal.json --u6 B`: all steps pass. Film MP4 sha `6566847c…` = rehearsal-a; audio pcm sha `10583071…` = rehearsal-a; film-mix/bed/voice sample-identical (max diff 0.0; the WAV files differ only in header bytes); SRT, Words.csv, Direction-Cues-01-06.csv, production.json byte-identical. Cues.csv differs in exactly one row: Unit 4 B044 voice master last 9461→9460 (local 1273→1272), the known correction (`cues-a-diff.txt`). Package SHA256SUMS differs only in Cues.csv and the master .blend (rebuilt).
- **(b)** `inputs-rehearsal-u6v1-frozen.json`: run on `Unit-06-Ravi-v1-pre-housefix.mp4` (the 07:52 build), NOT the current deliverable, because the Unit 6 leader fix is rewriting `Unit-06-Ravi-v1.mp4`. Mix `u6-v1-mix-B.wav` and bed hashes unchanged before/after the run. All steps pass with the real scripts; film MP4 sha `a2fb8e07…`, pcm sha, Cues/Words/SRT/production.json all identical to rehearsal-b's patched-copy output. 15,547 frames; Unit 6 links `Direction-06-Ravi-v1-RETIMED.blend` 13202–15547; mode `own`; tail −41.0/−49.4/−55.3/−60.4/−69.9/−81.5 dB, music-free end 0.5 s.
- **`--final` tests:** (b) gate **passes** (fading 0.5 s tail), then stops at `sums` only because README has no Cut 17 handoff yet (expected until the drafts are inserted). (a) gate passes, same README stop. Negative tests on copied reports: flat silent tail → gate FAIL "tail not fading"; 1.0 s music-free → gate FAIL "> 0.5 s fade allowance".
- Still to do for a Unit 6 v1 cut: point the inputs at the final locked Unit 6 video/mix, re-hash, re-run.

## Rollout refresh — Dec 23, 2026, about 19:43–19:50 EST (inputs + hashes only)

Code/config only: no encode, no Blender, nothing pushed or uploaded. Pre-edit copies of the four docs and the old template are in `rollout/*.before-rollout`.

**What changed**
- `inputs-rollout-dryrun.json` (new) holds the current rollout candidates: Units 1–2 locked FINAL (unchanged inputs), **U3 v5**, **U4 v3**, plus stand-ins **U5 v3** and **U6 v2** until the grid renders land. Every unit with a `video` line swaps in one line, the same pattern as `watch-all/versions.json` (when a scene changes, also swap `scene_src`/`scene`/`stem`).
- **Music now comes from the v2 mixes:** `unit4-ravi-v2/work/audio/u4-v2-mix.wav`, `unit5-ravi-v2/work/audio/u5-v2-mix.wav`, `unit6-ravi-v2/work/audio/u6-v2-mix.wav`, with the beds `clean-music/units/u{4,5,6}-clean-bed.wav`.
  - U4 effects are `u4-v2-effects.wav`: the shutter, separate from the music.
  - Unit 3's audio is bit-identical v2→v5, so it keeps `u3-v2.wav`, its bed and the shutter at the same sample offset.
- **Unit 6 is now a real unit:** `cut16_region` is removed, `pause_map: plan` and `u6_music: own` are set.
- `inputs-final-TEMPLATE.json` is rewritten to the same rollout inputs. Units 5 and 6 are `placeholder: true` with TBD video/scene/stem lines, so `--final` refuses to run until they are filled in.
- `rollout/dryrun_inputs.py` (new) does a hash + ffprobe + WAV-header check of any inputs file. It checks:
  - files exist, with SHA-256 and bytes
  - video is 1280×720, 30 fps, with frame count = `frames`
  - mix/bed/effects = frames × 1600 samples at 48 kHz stereo
  - the effect offset fits inside the unit
  - `clean-music/logs/plan.json` frames = inputs frames

**Dry-run results**
- `inputs-rollout-dryrun.json`: **PASS**. Film **15,591 frames, 8:39.7**, which matches the watch-all dry run. Report: `rollout/dryrun-current.json`.
- `inputs-final-TEMPLATE.json`: **PASS with pending**. Only U5 and U6 (placeholders) are pending. Report: `rollout/dryrun-template.json`.

**Hashes, re-measured 19:4x EST**

| Unit | File | SHA-256 | Bytes | Frames / samples |
|---|---|---|---|---|
| 1 | cut14-build/out/Direction-01-FINAL.mp4 | bc38f827…dce7 | 12,118,066 | 1356 f (= runbook §2.2) |
| 2 | cut16-build/out/Unit-02-FINAL-video.mp4 | 881269db…f07f | 15,435,747 | 2748 f (= runbook §2.2) |
| 3 | unit3-ravi-v3/deliver/Unit-03-Ravi-v5.mp4 | ffb2ba57…cd81 | 24,470,435 | 4084 f |
| 3 | unit3-ravi-v2/work/audio/u3-v2.wav (mix) | 0afb0d8d…58a1 | 39,206,444 | 6,534,400 (= runbook §2.2) |
| 3 | unit3-ravi-v2/work/audio/u3-v2-music-bed.wav | 0a4313cd…091f | 39,206,444 | 6,534,400 |
| 3 | unit3-ravi-v2/work/audio/shutter-x0346.wav (offset 4,745,643) | 56714312…5168 | 669,960 | 41,867 |
| 3 | unit3-ravi-v3/…/opening/Picture-03-Ravi-v5.blend | a6360cc2…fd47 | 2,644,188 | |
| 4 | unit4-ravi-v2/deliver/Unit-04-Ravi-v3.mp4 | 8774e1c8…67ea | 14,976,019 | 1962 f |
| 4 | unit4-ravi-v2/work/audio/u4-v2-mix.wav | 437a89ff…d417 | 25,113,688 | 3,139,200 |
| 4 | clean-music/units/u4-clean-bed.wav | d3eb9492…4bcf | 18,835,244 | 3,139,200 |
| 4 | unit4-ravi-v2/work/audio/u4-v2-effects.wav | 75d42153…d07c | 18,835,244 | 3,139,200 |
| 4 | unit4-ravi-v2/…/opening/Picture-04-Ravi-v3.blend | e6ecc3aa…4901 | 1,774,791 | |
| 5* | unit5-ravi-v2/deliver/Unit-05-Ravi-v3.mp4 | 7ab820c7…ccd1 | 17,955,203 | 3095 f |
| 5 | unit5-ravi-v2/work/audio/u5-v2-mix.wav | ae21e127…14a9 | 39,616,088 | 4,952,000 |
| 5 | clean-music/units/u5-clean-bed.wav | 771f99d0…27ad | 29,712,044 | 4,952,000 |
| 5* | unit5-ravi-v2/project/Direction-05-Ravi-v3.blend | 52e83fc5…f970 | 27,077,004 | |
| 6* | unit6-ravi-v2/deliver/Unit-06-Ravi-v2.mp4 | 227834cd…5af6 | 12,389,241 | 2346 f |
| 6 | unit6-ravi-v2/work/audio/u6-v2-mix.wav | 9cd47832…b5d0 | 30,028,888 | 3,753,600 |
| 6 | clean-music/units/u6-clean-bed.wav | d085a097…5b71 | 22,521,644 | 3,753,600 |
| 6* | unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v2.blend | 002c603c…c3f6 | 8,812,996 | |

\* Stand-in, replaced by the grid version. Full hashes are in `rollout/dryrun-current.json`.

**Not yet proven (needs Blender, so it's out of scope here; the `production` step checks it and fails loudly)**
- **Scene timing.** Each adopted scene must run frames 1..N, carry N-cue markers, and have `scene['retime']` equal to plan.json's `orig_frames`/`pauses`.
  - The rollout scenes were built from the v1 RETIMED scenes, but U4 (+34 f), U5 (+10 f) and U6 changed their pause lists after that.
  - Before the morning build, run the step's read-only DEPS probe on each final scene, under the render lock with `-t 1`. Re-time with `kit/retime_scene.py` if needed.
- **Unit 5 dependencies.** The U5 v2+ project symlinks `export.py`, `light/`, `assets/` to the v1 project. The dependency check needs every dependency inside the package, so confirm that packing or copying resolves them.
- **Unit 6 music.** The `--final` gate rule for a real Unit 6 (music-free end ≤0.5 s, fading) was proven on the v1 mix. Re-run it on the final U6 file.
- **No full assemble yet.** Picture framemd5, joins, loudness and the shutter checks run in the first `run_cut17.sh` pass after the inputs are final.

**Still pending before publish**
1. Hadi's locks on Units 3, 4, 5 and 6. Units 1–2 are already locked.
2. The **Unit 5 grid render** (v4: origin grid + arrowhead-flicker fix + the f1962 one-frame glitch fix), then its review.
3. The **Unit 6 grid render** (v3 flicker-fixed scene + grid), then its review.
4. Then: fill the U5/U6 TBD lines, re-run `rollout/dryrun_inputs.py inputs-final.json`, then do the DEPS/retime probe above, then `./run_cut17.sh inputs-final.json final --final`.
5. Also (runbook 14:33 sweep): add the Unit 1 per-unit movie with the new sound to the upload list.
