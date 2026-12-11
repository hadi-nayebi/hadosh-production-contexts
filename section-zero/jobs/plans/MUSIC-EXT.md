# MUSIC-EXT — one continuous score for the whole film (shared plan, ROOT file)

- stage: PLAN (v2 reviewed by 4011e49f; §0 overrides) · agent: ecc67495 · pending job: P005 (EXECUTE), feeds P012 (score after 4:00)
- upstream: BRIEF.md (+ADDITION, +ADDITION 2), STANDARDS.md §7, DISPATCH.md, DECISIONS.md (F10, 13:55 / 14:30), observe/DEFECTS_B001-035.md #4, observe/CHATGPT_MATCH_B036-086.md (score gap), B031-035.md N7 / fix 12, B036-040.md C17 / fix 13
- read-only on the video and branch. Working files: `plans/music-ext/` (grid.json, bars.json, bars_S.npy, join_onsets.json, music_proposed.json, score_downbeat_clicks.wav, scripts)
- Hadi already approved the method (13:55): one score timeline, edits only on bar lines / downbeats / phrase boundaries, short crossfades, edit list in bars in the JSON, auto-duck computed by the player from the voice, no hand-copied duck keys, a new cue only per unit, validator checks joins. Nothing here goes to Hadi.

## 0. v2 review decisions (override older text)

Reviewer 4011e49f, 2026-12-10, first review of v1. Read-only on the video. I checked v1 against `music-ext/grid.json`, `bars.json`, `bars_S.npy`, `plan_edits.out.json`, `audio.js` (music bus, limiter) and `tools/validate_scene.py` (music checks). I also checked the stretch plans that ask for music changes: B046-050 v2, B081-086 v1 and B087-107 v2. Arithmetic proof: [music-ext/review/cue_rephase_check.txt](music-ext/review/cue_rephase_check.txt). **Where this § and older text disagree, this § wins.**

1. **Grid claims: verified.**
   - `grid.json` and `bars.json` give the same values as §1: 67.994 BPM, beat 0.882435 s, bar 3.529739 s, first downbeat 0.030 s, 63 bars fitted, offset IQR −10.0…+3.6 ms, drift −6.3 ms, phrase 4 bars (bar-lag similarity 0.594). The bar-65 downbeat is at file time 225.933.
   - Seams recomputed from `bars_S.npy` with `plan_edits.py`'s formula: 64→61 0.791, 68→53 0.761, old 60→57 0.541, the E7 skip (56→59) 0.44, 4→1 0.991, 6→1 0.994, 36→30 0.587.
   - Every E1–E11 start and end in §2/§4 adds up to the bar (whole bars × 3.529739 s). The temporary `fadeOut.at` 236.5225 is the bar-64 downbeat inside E2.
2. **The 212.2 s join becomes the 4-bar repeat at 225.933 (E2). Kept.** It is one whole phrase, it has the best phrase seam in section C, and bar 65 then lands at 240.052, which is the B036 lift. **V2** (the beat-level onset test around source bars 61 and 65) stays a **REVIEW item**. It was not run at plan time and it is not run here: it needs the render slot.
3. **New: unit cues are cut to the picture. One generic "cue edit".** Two stretch requests cannot be met on the single grid:
   - **B046-050 (B048 glass pass)** needs a bar-line phrase boundary between ≈308.3 and 310.3. The nearest grid downbeats are 307.117 and 310.647, so no grid downbeat falls in that window.
   - **B081-086** asks for the U07 cue at ≥ 565.75, ideally 565.978. The nearest grid downbeats are 564.788 and 568.318. 568.318 is 2.34 s into U07, more than §4's own half-bar limit.
   - **B081-086 also asks** to move the E7 seam from 543.610 into the 544.70–546.20 gap. That gap holds only beats (544.492, 545.375, 546.257); the downbeats are 540.080, 543.610 and 547.140, so a whole-bar seam cannot go there.

   **Decision:**
   - **Edits inside a cue** stay whole-bar joins on downbeats (Hadi's method, 13:55).
   - **A new unit cue starts on its own bar-1 / phrase downbeat placed exactly on the unit start.**
   - **The outgoing segment** fades out (equal-power quarter-sine) from one of its own downbeats and reaches zero exactly at the new downbeat. No two grids ever overlap.
   - This is how film-music editors hit a picture point with a new cue: whole-bar edits inside a cue, the cue start on its downbeat at the hit. This is labelled **practice**: no published number, the same status as STANDARDS §5's hold rule.
   - **Rule:** use a cue edit only at a unit start, and only when no grid downbeat lies within ±0.5 s of the unit start outside speech. Otherwise use a plain join at the nearest downbeat.

   **What this means for the edit list (provisional, scene s):**
   - **U05 cue** at **310.078** (the B049 start, in B048's 4.25 s narration gap): E3 (53–68) fades out from its bar-68 downbeat **307.117 → 310.078** (2.961 s). Bar 68 is the end of a phrase and the end of section C, so the room's music recedes through the push into the glass. E4's bar-1 downbeat lands at 310.078, inside B046-050's 308.3–310.3 window. ✔
   - **U05–U06 (provisional):**
     - E4 1–4: 310.078 → 324.197.
     - E5 1–6: → 345.375. Its join 6→1 has seam 0.994 but sits mid-phrase, inside the sparse ostinato, so it is a V7 listen item.
     - **E6 1–63**: 345.375 → bar-63 downbeat at 564.219. Bar 45 (the "map" section) arrives at **500.684** (U06 starts at 502.845, so 2.16 s early).
     - **E7 is deleted.** No join is left in U06 at all, so B081-086's first request is met by removing the seam rather than moving it.
   - **U07 cue** at **565.978** (the B087 start): E6 fades out from its bar-63 downbeat **564.219 → 565.978** (1.759 s, ≈ 2 beats). Under "…without either name" (564.27–565.75) the level only falls; the material does not change. E8's bar-13 downbeat lands at 565.978. This meets B081-086's ≥ 565.75 and its ideal value. ✔
   - **U07–U08 (provisional; regenerate per item 5):**
     - E8 13–35: 565.978 → 647.162.
     - E9 30–36: → 671.870 (seam 0.587, listen item).
     - **E10 1–12 as a plain join at 671.870.** U08 starts at 672.245, 0.375 s later, inside ±0.5 s, so no cue edit is needed.
     - E11 69–74: → 735.405, plus the decay.
   - **Tool dependency: new generic job T-MUS-CUE** (player + validator, its own PLAN → EXECUTE → VERIFY, identity proof, DISPATCH §2 rule 5). It needs to provide:
     - `edits[k].cue = {out_from: <downbeat of segment k−1>}`;
     - `at` = the new segment's bar-a downbeat. It need not be contiguous with the previous segment.
     - The previous segment is truncated at `at` and its fade-out runs from `out_from` to `at`.
     - The validator accepts this instead of the contiguity check when `cue` is present, and asserts:
       - `out_from` is on a downbeat of segment k−1 (±1 ms);
       - the previous segment's nominal end is ≥ `at`;
       - `at` is within ±0.05 s of a `units[].start`;
       - (warning) no speech onset lies inside [`out_from`, `at` + 0.1].
     - Today `audio.js musicSegments()` and the validator's join check ("join at … is not the downbeat ending segment …") both assume contiguous joins, so this tool job is needed.
4. **Execution scope (X3 changed).** X3 inserts **E1–E3 + the temporary `fadeOut`** only. Those are contiguous and validator-clean today, and they cover 0–310.647 ≥ the built 240.145, so B036–B048 builds get music when they extend the film. **E4 onward** is inserted by the regenerate step (item 5) once T-MUS-CUE has merged and the built film passes 307.117. Writing far-future edits into the root now would be stale data: unit times are still moving.
5. **Regenerate rule (X9 replaced).** Whenever the built duration grows, or a unit start moves, the edit list is **regenerated by the scripts in the same commit, never hand-edited**. Unit starts move with P014 time inserts, P017 beat-ID changes, B087-107 v2's new U07/U08 times (137–141 s instead of 172.2 s) and U09/U10 if adopted (≈ +126 s).
   - The scripts are `plan_edits.py`, then `build_edit_list.py`, then a new cue-placement step implementing item 3.
   - (a) `fadeOut` is regenerated as a one-bar equal-power fade that ends on the last downbeat ≤ the built duration. The validator already requires `fadeOut.at` on a downbeat.
   - (b) E2's repeat length is recomputed so that bar 65 stays within half a bar of the B036 start.
   - (c) Cue edits follow the U05 / U07 starts wherever they move.
   - (d) E11, the score's own outro, always closes the film's last unit.
6. **Ducking: values kept; stretch plans harmonised.** depth −6 dB, attack 0.04 s, preroll 0.12 s, release 0.6 s, hold 1.0 s.
   - These match STANDARDS §7: attack 20–50 ms, release 500–750 ms, hold through gaps < 1 s.
   - The voice already sits ≈ 25 dB over the music at the level Hadi set (18:54 / 19:07). That is past the ≥ 10 LU floor (Torcoli 2019) and WCAG 1.4.7's 20 dB stretch, so the duck only lets the music breathe in pauses.
   - Stretch plans must not ask for "music 10–14 LU under the voice" as a target. Their pass line is **voice over music ≥ 10 LU, report the median (≈ 25 expected)**. B046-050 v3 and B051-055 v3 have been changed to this wording.
   - The B033/B040 shutter also ducks, because `duck.source` is not honoured. That is still the small TOOL follow-up in §8.
7. **Loudness and true peak.**
   - Targets kept: −14 ±1 LUFS integrated, TP ≤ −1 dBTP, LRA ≤ 8 LU (BS.1770 / EBU R128).
   - **The limiter ceiling changes from −1.2 to −1.5 dBTP** (STANDARDS §7: "aim for −1.5 dBTP to survive AAC").
   - `audio.js` already has the right tool: a look-ahead **true-peak** limiter on a 4× windowed-sinc interpolation. 4× is BS.1770's true-peak oversampling, so no new limiter is needed.
   - Takes that peak hot: the B064/B065 takes at +0.1 dBTP, `49.wav` at −0.1 dBFS, `51.wav` at −0.2 dBFS. **New V10:** limiter gain reduction ≤ 2 dB on every voice peak. Where a take needs more, give that clip a negative `gain` in JSON. Never limit harder on speech, because heavy limiting audibly flattens consonants.
8. **Codex request is OPTIONAL (X12).**
   - MEMORY P012 (23:35): `workshop-score.mp3` is the only score. ChatGPT's cut simply looped it after 4:00. The final route is §4's bar-line extension.
   - So the HQ draft (§9) now asks only, and optionally, for a lossless (WAV 24-bit) master or stems of `workshop-score`.
   - The message number is left to the orchestrator. m-muse-006 is taken; this plan does not claim m-muse-007.
   - Nothing waits on the reply.
9. **Estimates (STATS.md 23:14:31; v1 used 22:46).**
   - X1 CHK 1:46 (n=42, 1:02–3:56) + X2 AUD-M 2:30 (n=3) + X3 JSON-M 0:30 (n=5, 0:14–0:41) + X4 2:30 + X5 2:30 + X6 CHK 1:46 + X7 RND-R 1:23 (n=21, 0:54–4:18) + X8 PUSH 0:16 (n=7) = **13:11**.
   - Plus REVIEW (CHK 1:46 + RND-R 1:23) = **≈ 16:20**.
   - AUD-M n=3 is provisional. T-MUS-CUE and MERGE: no measurement.
10. **Verification changes.**
    - V1 accepts cue edits once T-MUS-CUE has landed.
    - New **V10** (limiter gain reduction ≤ 2 dB on voice peaks; master TP ≤ −1.5 dBTP measured).
    - New **V11**, after the U05/U07 cue edits land:
      - no music onset from the incoming cue before `at` − 0.005 s;
      - the outgoing level is −60 dBFS or lower at `at`;
      - no click in ±50 ms of each cue point (the V3 method).
    - V2 is unchanged and stays a REVIEW item.

**Rows rewritten by this §:** §2 table note (E3 truncated at 310.078), §4 E4–E11 times and E7, X3, X9, X12, §5 total, §6 V1 (+V10, V11), §8 P014 / P012 bullets, §9 draft.

## 0b. What was wrong at v1 (root `system/scenes/section-zero-b001-035.final.json`, v19 split)
- No `music` section. The score plays as **7 clips** `score-1…7` of `workshop-score` (gain 0.0485 each, 34 copied `gainKeys` each).
- **Six joins**: 30.3, 72.9, 121.5, 169.5, 191.6 and 212.2 s. The first five each move the score clock by a fraction of a bar (−0.61, +0.50, +0.44, +0.20, −0.69 bars). The last one jumps back 16.685 s, which is 4.73 bars, off the grid. They sit under 1 s crossfades at "matching points", not on bar lines.
- This is a **regression**. F10 (DECISIONS 14:30) had built exactly the right thing: a `music` section, played straight, the 7 clips deleted, validator checks. A later rebuild put the clips back. The validator only *warns* when the music asset is also used as a clip, so nothing stopped it. A follow-up for that is in §8.
- The score file ends at 262.03 s. The film runs to 738.18 s (U08 end), so **about 476 s has no music**. The built film currently ends at 240.145 s.

## 1. Tempo and bar grid (measured today)
Tool: `tools/measure_music_grid.py`, run through `tools/render_slot.sh` at 22:49–22:51. Method: spectral-flux onsets, autocorrelation tempo, a phase-coherent comb, low-band downbeat, then a least-squares fit of the bar lines.

| quantity | value |
|---|---|
| tempo | **67.994 BPM**, 4/4 |
| beat / bar | **0.882435 s / 3.529739 s** |
| first downbeat | **0.030 s** (file time) |
| fit | 63 bars, onset offset IQR −10.0…+3.6 ms, drift −6.3 ms (first vs last 10 bars) |
| phrase | **4 bars** (bar-lag self-similarity: 4 → 0.594, against 1 → 0.348 and 8 → 0.344) |
| sections (novelty) | bar 9 (28.27 s), bar 45 (155.34 s), bar 65 (225.93 s), bar 69 (240.05 s). Each one starts a phrase (bar ≡ 1 mod 4). |
| ending | bars 69–73 are the outro (RMS −19.7 → −22.1 dBFS). Bar 74 is the decay (−42 dB). Bar 75 is silence (−74.6 dB). The file ends at 262.03 s. |

This matches F10's grid (67.994 / 3.5297 / 0.030). Ear proxy: [score_downbeat_clicks.wav](plans/music-ext/score_downbeat_clicks.wav) has a click on every downbeat. Per-bar data is in `bars.json`. Beat-level grid check at the join bars is in `join_onsets.json` (§5, V2).

## 2. Edit list for 0–240.145 s (replaces the 7 clips)
Rule: whole bars only. Every join is the downbeat that ends the previous segment, as the validator already requires (±1 ms). The old joins only followed the cut's retimes of the dialogue. Measured as the absolute score-clock offset (sourceStart − time) of each clip:

| clip from (s) | step at the join | absolute offset | in bars | decision |
|---|---|---|---|---|
| 0 (score-1) | — | 0 | 0 | play straight from bar 1 |
| 30.3 | −2.143 s (repeat for the longer B007 take) | −2.143 s | −0.61 | **removed**. Section B (bar 9) arrives at 28.27 s, inside B007, where the score's own clock puts it. No picture event is tied to it. |
| 72.9 | +1.762 s | −0.381 s | −0.11 | **removed** |
| 121.5 | +1.563 s | +1.182 s | +0.33 | **removed**. This also settles the B016–B020 dependency: no join is left there. |
| 169.5 | +0.718 s | +1.900 s | +0.54 | **removed** |
| 191.6 | −2.442 s | −0.542 s | −0.15 | **removed** |
| 212.2 | −16.685 s (−4.73 bars, off-grid) | −17.227 s | −4.88 | **replaced by one 4-bar phrase repeat at a phrase boundary** (below) |

Up to 212 s every offset is within ±0.61 bar (±2.2 s) of zero. Playing straight therefore keeps the music within 2.2 s of where the cut had it, with zero edits. That is the professional default: no edit unless the picture needs one.

The repeat is placed at **225.933 s, the bar-65 downbeat**. The score plays bars 1–64 straight, then **repeats bars 61–64**, then continues 65 onward. Why:
- **Phrase.** One whole phrase (4 bars = 14.119 s), cut at a phrase boundary. That is the standard music edit: repeat or cut whole phrases.
- **Best seam.** Bars 61–64 have the best loop seam of any phrase in section C, 0.79 on bar self-similarity (`bars.json`). The jump the old join made (60 → 57) scores 0.54.
- **Structure.** The section change at bar 65 then lands at **240.052 s**, 0.09 s before the B035/B036 boundary (240.145, start of the camera lift). The score's new section opens the new part of the film. Played straight, it would land at 225.93, in the middle of B034's sentence.
- **Masked.** The join sits under narration (voice-034, 219.88–226.93), with the music ducked.

Proposed `music` section, generated by `plans/music-ext/build_edit_list.py grid.json` → [music_proposed.json](plans/music-ext/music_proposed.json):

| # | bars | at (film s) | ends | xfade | unit | why |
|---|---|---|---|---|---|---|
| E1 | 1–64 | 0.030 (pre_s 0.030 → starts at t=0) | 225.933 | — | U01–U04 | straight through, no edits |
| E2 | 61–68 | 225.933 | 254.171 | 0.5 beat (441 ms) | U04 | phrase repeat. Bar 65 lands at 240.052 = B036. |

- `fadeOut` {at 236.5225, dur 3.529739} is **temporary**. It is a one-bar equal-power fade from the downbeat at 236.523 s to the bar-65 downbeat at 240.052 s, which ends the built film musically on a phrase end. It is deleted when the duration extends past 240.145 (rule X9).
- **Crossfade lengths.** Equal-power is the player's quarter-sine, centred on the downbeat.
  - **0.5 beat** inside a section where the seam is ≥ 0.7: the material matches, and a short fade keeps the incoming downbeat attack (−3 dB at the downbeat).
  - **1 beat** where the seam is 0.4–0.7.
  - **2 beats** at a unit cue change, where the material differs and a longer fade avoids a hard switch.
  - All are "short crossfades" within 0.44–1.76 s.
- **Gain.** It starts at 0.0485 (today's per-clip gain) and is loudness-matched in X4, so the music keeps **the same perceived level** Hadi set at 18:54 and 19:07: music-stem integrated loudness (BS.1770) within ±0.5 LU of today.

## 3. Ducking (player-computed; `music.duck`)
| field | value | basis |
|---|---|---|
| depth_db | **−6** | Today the voice sits about 25 dB over the music (F10's 12.9 dB, then two −6 dB halvings), far past the ≥ 10 LU floor (Torcoli et al. 2019, JAES 67(12)) and WCAG 1.4.7's 20 dB. The duck only needs to let the music breathe in pauses without pumping. Gain is then matched so integrated music loudness is unchanged: pauses about +3 dB, speech about −3 dB relative to today. |
| attack_s | **0.04** | STANDARDS §7: attack 20–50 ms |
| preroll_s | **0.12** | look-ahead, so the duck is complete 80 ms before the clip starts and the first syllable is clean (STANDARDS §7) |
| release_s | **0.6** | STANDARDS §7: 500–750 ms |
| hold_s | **1.0** | STANDARDS §7: hold through gaps under 1 s |
| rate_hz | 100 | player default |

Spans come from every `audio` clip after includes, meaning the voice clips from the fragments. Note: `audio.js` does not filter by `duck.source`, so the B033 shutter also ducks. It lies inside voice-b033-01 (210.70–213.38), so the effect is nil. A generic `source` filter is a separate tool follow-up (§8).

## 4. Extension beyond the score (240 s → 738.18 s), per unit
- **Same rules throughout.** One running bar grid, whole-bar edits, a new cue only near a unit start, at the downbeat nearest to it (≤ half a bar away).
- **How material was chosen.** `plans/music-ext/plan_edits.py` runs a dynamic program over the bar self-similarity matrix. A jump from the end of bar b to bar a costs 1 − seam, where seam = the mean similarity of (a, b+1) and (a−1, b). This is the standard self-similarity loop-point method (Foote 2000 novelty / beat-similarity remixing). Jumps off phrase boundaries carry a penalty.
- **Ending.** Bars 69–74 are kept for the film's ending.
- **Interim.** This is a stand-in until Codex answers §9. It lives in the same edit list. Units U05–U08 are still in production, so whenever unit times change the list is regenerated by the two scripts, never hand-edited.

| # | bars | at (film s) | ends | xfade | unit (start) | why |
|---|---|---|---|---|---|---|
| E3 | 53–68 | 254.171 | 310.647 | 1 | U04 (219.745) | 16-bar loop back to bar 53 (seam 0.76). Lands exactly on the U05 boundary downbeat. |
| E4 | 1–4 | 310.647 | 324.766 | 2 | **U05** (310.078, +0.57 s) | new cue "inside the computer": the score's opening (sparse intro, self-similarity 0.83) |
| E5 | 1–6 | 324.766 | 345.944 | 1 | U05 | intro ostinato extended (seam 0.99) |
| E6 | 1–56 | 345.944 | 543.610 | 1 | U05 → **U06** | opening → section B → section C. Bar 45 (the "map" section first heard at B025) arrives at 501.25 = U06 concept map (502.845, −1.6 s). |
| E7 | 59–64 | 543.610 | 564.788 | 1 | U06 | skip bars 57–58 (seam 0.44) so U06 ends on a phrase end |
| E8 | 13–35 | 564.788 | 645.972 | 2 | **U07** (565.978, −1.19 s) | new cue for dictionary / text calculator: section B from its 2nd phrase |
| E9 | 30–36 | 645.972 | 670.680 | 1 | U07 | fit to length (seam 0.59), ends on a phrase end |
| E10 | 1–12 | 670.680 | 713.037 | 2 | **U08** (672.245, −1.56 s) | return to the workshop: the opening again (workshop motif payoff) |
| E11 | 69–74 | 713.037 | 734.216 (+ decay to file end) | 1 | U08 → end 738.178 | the score's own outro and decay close the film (seam 0.42) |

When U09/U10 (attention, prediction) are added, E11 moves to the new end and the gap is filled by the same method. Every unit-boundary cue change and every join with seam < 0.6 is a listen item (V7).

## 5. EXECUTION LIST (FIX, one worker; ROOT lock, SHARED FILE)
**Serialisation.**
- **Lock.** Take `--lock root`. Today J0005 (B016–B020) step 15 edits the root `teaching` clock, the shutter work (ebe6255d) touched root audio, and P014 (time insert) will touch the root. Start only when the root lock is free, then `sz_job.py sync`. Edits are disjoint from J0005 (audio and `music` keys vs a root shell node), so after sync the script applies cleanly.
- **Branch.** `muse/sz-root` (create with `sz_job.py branch`). Merge only after REVIEW passes.
- **Render slot.** X2, X4, X5 and X7 queue on `tools/render_slot.sh`.

| # | category | objective / taste | exact target | depends | files | shared? | estimate (STATS.md 22:46) | playbook |
|---|---|---|---|---|---|---|---|---|
| X1 | CHK | objective | Root lock, sync, worktree. Assert the 7 clips `score-1…7` exist with exactly: time [0,31.3]/src 0; [30.3,73.905]/28.15714; [72.905,122.525]/72.52374; [121.525,170.545]/122.70708; [169.545,192.645]/171.44466; [191.645,213.245]/191.1031; [212.245,240.145]/195.01792; gain 0.0485 | J0005 step 15 done (root free) | — | ROOT | 1:37 (n=37, 1:01–3:51) | COMMON.md |
| X2 | AUD-M | objective | BEFORE: `tools/measure_mix.py <root> --out-dir <job>/before`. Record mix LUFS / TP / LRA, music-stem LUFS (L_m0), voice LUFS, dialogue_over_music median / p10. Outputs go under the job folder, never /tmp (DISPATCH §3). | X1 | — | — | 2:30 (n=3, 1:28–2:40) | AUD-M.md |
| X3 | JSON-M | objective | Script `apply_music_ext.py` (asserts X1 values): delete `score-1…7` from root `audio` and every `beats[].audio.clips` reference; insert `music` = `music_proposed.json` → `music` with **E1–E3 only (v2 §0.4; E4+ via the regenerate step after T-MUS-CUE)**, the `fadeOut`, `duck` as §3, `gain` 0.0485 provisional; per-edit `why` kept | X2 | root | ROOT | 0:22 (n=4, 0:11–0:33) | JSON-M.md |
| X4 | AUD-M | objective | Loudness-match: measure the music stem → L_m1. Set `music.gain = 0.0485 × 10^((L_m0 − L_m1)/20)` (4 decimals). Re-measure; PASS if \|L_m − L_m0\| ≤ 0.5 LU. | X3 | root | ROOT | 2:30 (n=3, 1:28–2:40) | AUD-M.md |
| X5 | AUD-M | objective | Master two-pass: `master.gain_db += (−14.0 − L_mix)`. **Limiter ceiling −1.5 dBTP (v2 §0.7, was −1.2).** Re-measure; V10 limiter gain reduction ≤ 2 dB on voice peaks, else a negative clip `gain` on that take. | X4 | root | ROOT | 2:30 (n=3, 1:28–2:40) | AUD-M.md |
| X6 | CHK | objective | `tools/validate_scene.py` 0/0/0, plus no `audio` clip with asset `workshop-score` | X5 | — | — | 1:37 (n=37) | COMMON.md |
| X7 | RND-R | objective | Audio-only render 0–240.145 (`capture2.py --audio-only`). Cut listen excerpts into the job folder: 221.9–230.0 (the join), 234.5–240.145 (fade), plus 4 excerpts at the old join times (28–33, 70–76, 119–124, 210–215) to confirm no jump | X6 | — | — | 2:02 (n=18, 1:06–5:34) | RND-R.md |
| X8 | PUSH | objective | `sz_job.py commit` to `muse/sz-root` (scene root only) | X7 | branch | — | 0:16 (n=7, 0:12–0:30) | PUSH.md |
| X9 | rule | objective | Written into `music.why` and the root's `integration` notes: **v2 §0.5 replaces this:** regenerate the edit list + `fadeOut` (ends on the last downbeat ≤ duration) + cue edits (§0.3) in the same commit whenever the duration grows or a unit start moves (P014, P017, B087-107 v2, U09/U10); never hand-edit | X3 | root | ROOT | in X3 | — |
| X10 | REVIEW | — | different worker; V1–V9 below on the X8 commit | X8 | — | — | 1:37 CHK + 2:02 RND-R (medians) | REVIEW.md |
| X11 | PUSH (MERGE) | — | integrator merges `muse/sz-root` → `muse/section-zero-polish` after PASS | X10 | branch | — | no measurement | PUSH-INTEGRATE.md |
| X12 | HQ | **OPTIONAL** request (v2 §0.8) | Orchestrator may post §9 (lossless master / stems only) to root HQ.json as Muse (Ravi) → Codex; id assigned by the orchestrator; nothing waits on it | — | HQ.json | — | no measurement | — |

**Total (v2, STATS 23:14:31):** 1:46 + 2:30 + 0:30 + 2:30 + 2:30 + 1:46 + 1:23 + 0:16 = **13:11**, plus REVIEW 3:09 = **≈ 16:20** (v1: 17:03 on the 22:46 medians). Not included: render-slot waits (today 85 s for my measurement, 14:00 on another job) and MERGE (no measurement). AUD-M n=3, so provisional.

**Parallel.** X1–X8 are strictly serial (one root writer). X12 is independent. B0xx stretch jobs on fragments run in parallel. Their audio rows re-measure after X11.

## 6. VERIFICATION LIST (REVIEW, numbers)
| # | check | PASS |
|---|---|---|
| V1 | structure | root has `music`, 0 clips of `workshop-score`, no `gainKeys` on music; validator 0/0/0 (its join check: each `at` = previous segment's closing downbeat ±1 ms; fadeOut on a downbeat) |
| V2 | joins on downbeats | E2 join at 225.933 = grid downbeat (±1 ms, validator); the score's own beat onsets around the source bars at the join agree with the grid: \|median offset\| ≤ 10 ms over the 16 beats around source bars 61 and 65 (`plans/music-ext/join_onsets.py`, ready. NOT run at plan time: it waited 13 min for the render slot (a J0008 capture held it) and was stopped. Bar-level onset peaks in bars.json: bar 61 +33.7 ms, bar 65 −17.3 ms, bar 57 +6.6 ms. Legato bars have weak downbeat transients, hence the 16-beat median.) |
| V3 | no clicks | the render's 1 ms sample-difference spikes in ±50 ms around 225.933 and 236.52–240.15: none above the local 99.9th percentile + 6 dB (the measure_mix click scan) |
| V4 | loudness | mix −14.0 ±1 LUFS integrated (target ±0.5), TP ≤ −1.0 dBTP, LRA ≤ 8 LU (BS.1770 / EBU R128) |
| V5 | voice over music | during speech (400 ms windows, measure_mix): median ≥ 10 LU, expected about 25–28. p10 ≥ 10 dB is the target. Report p10. |
| V6 | same perceived music level | music-stem integrated LUFS within ±0.5 LU of BEFORE (X2) |
| V7 | listen | the X7 excerpts with headphones: no jump at 30.3 / 72.9 / 121.5 / 169.5 / 191.6 / 212.2, no audible seam at 225.93, fade ends cleanly on 240.05. Plus the click-proxy: `score_downbeat_clicks.wav` clicks fall on the felt downbeat at bars 61 and 65. |
| V8 | timeline unchanged | voice clip times byte-identical; frames untouched (audio-only job) |
| V9 | live page | `?t=B034` at 412×915 plays through 240 s with music continuous |

## 7. BEFORE / AFTER effectiveness measures
| metric | before (measured today) | target after |
|---|---|---|
| score joins in 0–240 s | 6 (7 clips) | **1** |
| off-grid joins | 6 (steps −0.69…+0.50 bar, one −4.73 bars) | **0** |
| score clock jumps backwards | 2 (−2.14 s at 30.3; −16.69 s at 212.2) | 0 (one whole-phrase repeat) |
| hand-typed music gain keys | 7 × 34 = 238 | 0 (player duck) |
| section change vs B036 boundary | bar 65 at 243.2 s, +3.1 s, and never reached (film ends 240.145) | 240.052 s (−0.09 s) |
| film with music | 0–240.145 of 0–738.18 (32.5 %) | 0–738.18 planned (100 %), 0–240.145 built |
| mix loudness / TP / LRA | −14.2 LUFS / −1.2 dBTP / 3.8 LU (ebe6255d 21:44, B031-035 plan) | −14 ±1 / ≤ −1 / ≤ 8 (X2 re-measures BEFORE on the exact head) |
| voice over music median | ≈ 25 dB (parent's figure; consistent with F10's 12.9 dB plus two −6 dB halvings) | ≥ 10, expected 25–28 |
| music-stem loudness | L_m0 (X2) | L_m0 ±0.5 LU |

## 8. Dependencies, locks, follow-ups
- **B016–B020 run (J0005 / J0008).** Its step 15 needs the root lock. MUSIC-EXT queues behind it. Its PLAN puts music out of scope (D14). After MUSIC-EXT, no join exists at 121.5, so there is nothing to coordinate beyond the lock order.
- **Shutter (ebe6255d).** Root/b031-035 audio, so serialise on the root lock. The shutter is not touched here.
- **P014 time insert (+1.4–2 s after 171.3 s).** It shifts B036 later.
  - The music needs no insert of its own: it plays straight and the duck follows the voice. The bar-65 arrival then sits 1.4–2 s before B036.
  - After P014, the playbook rule X9b regenerates the list. The repeat stays 4 bars (bar 65 within half a bar of B036). If the insert is ≥ 1.77 s, a 5-bar repeat (61–65 → seam to be checked) is the alternative.
  - Recommend P014 snap inserts to whole beats (0.882 s) so bar lines stay predictable.
- **Validator follow-up (TOOL job, small).** Turn "music asset also placed as a clip" from a warning into an error, so F10 cannot regress silently again.
- **Player follow-up (TOOL job, small).** Honour `music.duck.source`, e.g. role "voice", so a future effect never ducks the score. Identity proof required (DISPATCH §2.5).
- **P012 (OBSERVE, score after 4:00).** INTAKE §4 found every `score.mp3` copy byte-identical to `workshop-score.mp3`. The other "score" files (per-beat `score-*.wav`, `glaze/score.wav`, flower score, `master-score.wav` 35 s) do not match the cut. One check P012 should still run: ncc of the cut's audio after 4:03 against the score's own bars. If ChatGPT looped the same file, Codex has nothing newer and §4 is the final route.
- Found while reading HQ.json (read-only): Codex delivered **B033-02 "Now, back to the tray."** (1.910 s) and **B033-03** "Can you spot…" (4.060 s) to Drive Section Zero/working (message `section-zero-codex-m-muse-005-final-scene-4d6bbd0`). This unblocks B031-035 fix 11 / N6. It is not a music item.

## 9. HQ.json request to Codex (OPTIONAL DRAFT, not posted; X12). Message id assigned by the orchestrator (m-muse-006 is taken). v2: P012 / MEMORY 23:35 confirmed the cut only looped `workshop-score.mp3` after 4:00, so the only useful ask is a lossless master or stems.
```json
{
  "id": "<assigned by the orchestrator>",
  "from": "Muse (Ravi)",
  "to": "Codex",
  "reply_to": null,
  "body": "Optional, low priority: do you have a lossless master (WAV, 24-bit) or stems of workshop-score.mp3 (Section Zero score, 262.03 s, 67.994 BPM)? We are extending that score on its own bar grid for the whole video, so a lossless file would only improve quality at the edit points. If none exists, no action is needed. Music only. Deliver to Drive Hadosh Studio - Muse / Section Zero / working and reply on root HQ.json."
}
```

---
Changelog
- v1, 2026-12-10 22:48–23:12 EST, ecc67495 (MUSIC-EXT planning worker): grid re-measured, bar analysis + loop seams, edit list E1–E11, duck, execution X1–X12, verification V1–V9, before/after, HQ draft.
- v2, 2026-12-10 23:52 → 2026-12-11 00:03:34 EST, 4011e49f (first review): new §0 with 10 decisions. Grid, seams and every E1–E11 time verified against grid.json/bars.json/bars_S.npy. E2 repeat kept; V2 stays REVIEW. New generic cue edit (tool job T-MUS-CUE): U05 cue at 310.078 (meets B046-050's 308.3–310.3; no grid downbeat in that window) and U07 cue at 565.978 (meets B081-086's ≥ 565.75); E7 deleted, so U06 has no join at 543.61 (no downbeat exists in 544.70–546.20). X3 inserts E1–E3 only; regenerate rule replaces X9. Duck values kept; stretch pass line = voice-over-music ≥ 10 LU. Limiter ceiling −1.5 dBTP + V10 (≤ 2 dB gain reduction on voice peaks). Codex request optional (lossless or stems only), id left to the orchestrator. Estimate ≈ 16:20 (STATS 23:14:31).
