# OBS-P012: Score after 4:00 — is there a longer score, and how do we cover 4:00 → end?
- stage: OBSERVE      - job: J0024 (JOBS.md)   - agent: 36deace2
- upstream: plans/jobs/pending/P012.md (Ravi, from Hadi's 22:53 pending-queue rule); plans/MUSIC-EXT.md v1 (ecc67495) §4, §8 "P012", §9
- downstream: MUSIC-EXT / P005 (EXECUTE), X12 (HQ post)  · Drive: https://drive.google.com/file/d/1d7RoJFbMX4qiO789kwcIjU0n19srq1bd/view
- stretch/scope: whole film after 4:00 (B036–B107), music only      - branch / commit: muse/sz-plans @ (see JOBS.md J0024)
- started / finished (EST, real clock): 2026-12-10 23:25:29 – see JOBS.md
- read-only on the video. Nothing in the scene, branch or live player was touched. No renders through the Chromium player; only ffmpeg decodes of intake files (niced) into `plans/observe/score-after-4min/raw/` (8 kHz mono analysis copies, not assets).

## 0. Answer in three lines
1. **No longer score exists anywhere we hold.** All 7 "score" copies in the 20 Workshop packages are the same 262.03 s file (md5 bbac7c65…); every other music-like file is a short per-beat bed or a package mix.
2. **ChatGPT's 12:16 cut did not use any other music after 4:00 either.** In every music-only gap after 4:00 the bed matches `workshop-score.mp3` itself (normalised correlation up to 0.997), re-used from three different start points. So the cut simply looped the same score, with off-grid jumps.
3. **So the route is bar-line extension of `workshop-score` (MUSIC-EXT §4), now as the final route, not a stand-in.** A short HQ note to Codex is still worth sending, only to ask for a lossless master/stems and confirm nothing newer exists (draft §6, not posted). P005 does not need to wait for it.

## 1. What was looked at
| source | how | result |
|---|---|---|
| All audio files ≥ 200 kB in the 20 extracted Workshop packages (`assets-intake/*`) | listed, ffprobe duration, md5 | 7 × `score.mp3`/`workshop-score.mp3` = one file (262.032 s, md5 bbac7c65); short beds: oned `score-1x.wav` (4.7–8.7 s), twod/twodrev `score.wav` (6–10 s), `glaze/score.wav` = `flower/score.wav` = `two-numbers/score.wav` (8.2 s, md5 82cb3c37), `oned/assets/master-score.wav` (35.3 s, older); package mixes `flower/mix.wav` 243 s, `glaze/original-mix.wav` 239 s, `spatial/mix.wav` 227 s, `mix/mix.m4a` and `opening/mix.m4a` 262 s; `continuity`/`grounded` river ambience 10 s. **Nothing longer than 262 s that is music.** |
| The 5 reference videos in `_downloads/` | ffprobe | `master.mp4` 736.033 s (md5 9302c465…, = the 12:16 cut), `approved_workshop.mp4` 304.6 s, `atlas_visual_reference.mp4` 439.8 s, `five_revisions.mp4` 439.8 s, `house_copy.mp4` 151.3 s |
| INTAKE.md §4 | read | same conclusion at intake time: one score master, MP3 320 kbps, no WAV/stems; alignment only known up to ~cut 228 s |
| MUSIC-EXT.md v1 | read | grid 67.994 BPM, bar 3.529739 s, first downbeat 0.030 s, 4-bar phrases, sections at bars 9/45/65/69, outro 69–74 — **not re-measured here** (librosa/aubio are not installed; the grid was measured at 22:49–22:51 by `tools/measure_music_grid.py` with a 63-bar fit, IQR −10…+3.6 ms). I reuse it. |
| Which source each part of the cut's audio comes from | `score-after-4min/match.py`: 24 log-band energies (60–3800 Hz, 50 ms hop), normalised cross-correlation of 8 s cut windows (every 8 s) against 10 candidates | table §2 |
| Is the bed after 4:00 the workshop score? | `gaps.py`/`gaps2.py`: find music-only stretches in the cut (2 s, all 100 ms frames below −27 dBFS and above −58, median below −33, i.e. no speech), correlate each with the whole score | table §3 |

## 2. Where the cut's audio comes from (8 s windows, best match, ncc)
| cut time | source of the cut audio | ncc |
|---|---|---|
| 0:00 – 5:00 | `approved_workshop.mp4` (same time ±4 s; the opening/workshop stretch; = INTAKE's piecewise map up to 4:00) | 0.93–1.00 |
| 5:04 – 5:28 | no clean match (transition into the computer, B048–B050) | < 0.65 |
| 5:36 – 8:48 | `atlas_visual_reference` = `five_revisions` = `house_copy` (cut − 307.9 … − 296 s) | 0.74–0.96 |
| 8:56 – 10:00 | **no match in any package** (B083–B087 area: language space / start of calculator) — audio rebuilt only in the cut | < 0.62 |
| 10:08 – 12:16 | `five_revisions.mp4` (cut − 304.2 s) | 0.96–1.00 |

These are package *mixes* (voice + bed), so they say where ChatGPT took each stretch from, not what music it is. §3 answers that.

## 3. The bed after 4:00 is `workshop-score.mp3`, re-used three times
Music-only windows (no speech) correlated against the whole score. Offset = cut time − score time.

| cut s | beat | score s | offset | ncc | level dBFS |
|---|---|---|---|---|---|
| 231.2 | B035 | 216.45 | +14.75 | 0.877 | −45.5 (control: INTAKE says +14.733 here) |
| 304.0 | B048 | 116.80 | **+187.20** | 0.990 | −46.3 |
| 315.4 | B049 | 128.20 | +187.20 | 0.987 | −46.8 |
| 337.2 | B052 | 150.00 | +187.20 | 0.994 | −47.3 |
| 368.8 | B056 | 181.60 | +187.20 | 0.858 | −51.1 |
| 473.6 | B073 | 81.25 | **+392.35** | 0.624 | −49.8 |
| 521.2 | B080 | 127.95 | +393.25 | 0.777 | −46.7 |
| 568.2 | ~B087 | 174.70 | +393.50 | 0.686 | −50.5 |
| 575.8 | ~B087 | 182.30 | +393.50 | 0.997 | −51.1 |
| 592.2 | B088+ | 60.55 | **+531.65** | 0.920 | −48.8 |
| 626.4 | | 94.75 | +531.65 | 0.765 | −46.8 |
| 641.8 | | 110.15 | +531.65 | 0.787 | −48.3 |
| 651.0 | | 119.35 | +531.65 | 0.743 | −45.5 |
| 684.4 | | 152.75 | +531.65 | 0.916 | −43.9 |
| 702.4 | | 170.75 | +531.65 | 0.767 | −50.3 |
| 719.0 | | 187.35 | +531.65 | 0.878 | −44.4 |
| 725.0 | | 193.35 | +531.65 | 0.711 | −44.6 |
| 727.0 | | 195.35 | +531.65 | 0.880 | −44.5 |

Two windows were rejected as chance hits (119.2 s → offset +90.1, ncc 0.62, contradicts INTAKE's −2.9 there; 582.0 s → +549.35, ncc 0.63, single window). Every accepted window shares its offset with at least one other window, and each cluster has a window at ncc ≥ 0.92 — chance cannot produce the same offset to ±0.15 s in independent windows.

So ChatGPT's cut, after 4:00, plays **score 116.8 → ~182 s** (B048–B056), then later **score 81 → 182 s** (B073–B087), then **score 60.5 → ~204 s** (B088 → end). The bed level in gaps (−44 to −51 dBFS) is the same as before 4:00 (−45.5).

**Its loop points are off the bar grid** (bar = 3.529739 s): the offsets are +53.035, +111.156, +111.481 and +150.620 bars, i.e. jumps between segments of 58.12 bars and 39.14 bars, and a 0.33-bar drift inside the middle segment (+392.35 → +393.50, an extra join somewhere in 473–568 s). Under the never-copy rule these are defects; we do not copy its edit points, only confirm its material.

Not resolved by this method: the exact join times (speech masks the score; continuous correlation with voice on top stays below chance level), and whether there is music at all in 5:04–5:28 and 8:56–10:00 (no music-only gap was found there).

## 4. Findings
| # | time/beat | finding | evidence | label | severity |
|---|---|---|---|---|---|
| F1 | whole film | Only one score master exists (262.03 s MP3, no WAV, no stems); nothing longer anywhere in the intake or the 5 reference videos | §1 | context (decides route) | high |
| F2 | 4:00 → 12:16 | ChatGPT's cut re-uses `workshop-score` itself after 4:00, in three segments | §3, ncc 0.86–0.997 | context: Codex very likely has no other score | high |
| F3 | ~6:10–7:53, ~9:36–9:52 | Cut's score jumps between segments off the bar grid (0.12–0.48 bar) | §3 offsets | objective defect in the cut — do not copy | medium |
| F4 | built film 0–240.145 | Seven clip joins, 6 off-grid — already planned in MUSIC-EXT §2 (E1–E2) | MUSIC-EXT §0 | objective defect (P005) | high |
| F5 | 240.145 → 738.18 | Film beyond 4:00 has no music in our system | MUSIC-EXT §0 | objective gap (P005, E3–E11) | high |
| F6 | MUSIC-EXT §9 | HQ draft asks Codex for "the music the cut uses after 4:03" — now known to be the same file; the draft should change to ask only for a lossless master/stems | §6 | standard choice (plan decides) | low |

## 5. Options (ranked)
**(b) Bar-line extension of `workshop-score` — RECOMMENDED, final route.** One running bar grid, whole-phrase repeats/skips chosen by bar self-similarity (seam), equal-power crossfades of 0.5–2 beats on downbeats, new cue (score's opening, section B, outro) only at unit starts; already planned as MUSIC-EXT §4 E3–E11 (`plan_edits.py` + `build_edit_list.py`). This is the standard music-editing practice (cut/repeat on phrase boundaries; Foote 2000 novelty / self-similarity loop points), it keeps the one motif of the film, and it is exactly the material the reference cut used — minus its off-grid joins. Cost: P005 as planned (≈17 min measured medians + listen items); regenerate E3–E11 whenever unit times change (rule X9b).
- Risk: 476 s from a 262 s score means most bars are heard 2–3 times. Mitigation already in the plan: different start points per unit (opening for U05/U08, section B for U07), and the score's own outro for the end. Listen items at every unit cue change and every seam < 0.6 (V7).
- Quality ceiling: MP3 320 kbps master. At −44…−51 dBFS under voice this is inaudible as codec loss, but a lossless master would be preferred for the final render (→ option a).

**(a) Ask Codex — send, low priority, does not block (b).** Ask for (1) a WAV / lossless master or stems of `workshop-score` and (2) confirmation that no longer or newer score was made; if the score came from a generator that can extend, an extended render on the same tempo. Expected answer from F2: "nothing newer". Draft in §6, not posted (orchestrator posts as X12).

**(c) Another licensed, clean source — NOT recommended.** A second piece would break the single-motif score Hadi approved (one continuous track, 13:55) and adds licence checks; only if Hadi later asks for new cues for the not-yet-built Attention/Prediction units. No search done for it.

## 6. HQ request to Codex (DRAFT, not posted — replaces MUSIC-EXT §9 body; orchestrator assigns the next free id)
```json
{
  "id": "section-zero-muse-m-muse-0NN-2026-12-10",
  "from": "Muse (Ravi)",
  "to": "Codex",
  "reply_to": null,
  "body": "Score for Section Zero. We checked: after about 4:00 the 12:16 cut re-uses workshop-score.mp3 itself (score 116.8-182 s under B048-B056, 81-182 s under B073-B087, 60.5-204 s from B088 to the end), so we will extend that same score on its bar grid (67.994 BPM, 4-bar phrases) for the whole film. Two questions only: (1) is there a lossless master (WAV, 24-bit) or stems of workshop-score? The only copy in the packages is the 320 kbps MP3 (262.03 s, md5 bbac7c65e9d2a56107c11eab31f1dea0). (2) Was any longer or newer score made for Section Zero? If not, just say so. Music only. Deliver to Drive Hadosh Studio - Muse / Section Zero / working and reply on root HQ.json."
}
```

## 7. Before / after measures (for the PLAN/EXECUTE job)
| metric | measured by | before (now) | target after |
|---|---|---|---|
| film seconds with real score | music section span ÷ film length | 240.1 of 240.1 built (100 %); planned film 738.18 s → 262 s of source = 0 s placed after 240.145 | 738.18 of 738.18 (100 %), all from `workshop-score` |
| score joins off the bar grid (whole film) | validator join check (±1 ms on downbeats) | 6 in 0–240 (MUSIC-EXT §0); reference cut adds ≥3 more after 4:00 (F3) | 0 |
| backward score jumps not on a phrase boundary | edit list | 2 (0–240) | 0 |
| distinct score sources | asset list | 1 (+7 stand-in beds already removed) | 1 |
| lossless master available | HQ reply | no (MP3 only) | yes if Codex has it; otherwise MP3 stays (documented) |
| bed level in gaps after 4:00 | 100 ms RMS in music-only windows | reference cut −44…−51 dBFS (same as before 4:00) | music-stem loudness matched to today's L_m0 ±0.5 LU (MUSIC-EXT X4) |

## 8. Recommended next plans
1. **P005 / MUSIC-EXT:** proceed without waiting for Codex. Treat §4 (E3–E11) as the final route, not "interim until Codex answers". Change the §4 note and the §9 draft to §6 here. Keep rule X9b (regenerate after any time insert or unit retime).
2. **X12 (orchestrator):** post §6 to root HQ.json with the next free m-muse id (do not overwrite other messages). If Codex delivers a WAV master, swap the asset only (same grid, same edit list), re-run X4/X5 loudness.
3. **Small analysis follow-up (optional, inside P005 REVIEW):** the 0.12–0.48-bar jumps in the reference cut are not copied, so no action; this table is only evidence that the cut's music after 4:00 is the same score.

## 9. Blind spots
- **No listening.** All matches are numeric; nothing was heard with headphones. The music-only windows were chosen by level; a few could hold room tone or effects (rejected two chance hits).
- **Join times after 4:00 not located.** Speech masks the score; only gap windows were used. 5:04–5:28 and 8:56–10:00 have no music-only gap, so whether the cut has music there is unknown (not needed for our route).
- **Tempo/bars not re-measured** (librosa and aubio not installed on the VM; not installed to keep the job read-only). Grid taken from MUSIC-EXT v1, which measured it at 22:49–22:51 with a 63-bar least-squares fit.
- **Drive "Workshop Outline" folder not re-listed** live; relied on the intake download of all 26 items (20 ZIPs + master + videos) recorded in INTAKE.md, plus the local copies listed in §1.
- **Beat numbers** for cut times come from `plans/observe/cut_times.json`, which only lists B036–B086; times after 563.8 s are labelled "B088+" by position.

Scripts and data: `plans/observe/score-after-4min/` (match.py, gaps.py, gaps2.py = the evidence above; runs.py and fixed.py = continuous-correlation attempts that failed because speech masks the score, kept only as record; full.json, low_score.json, gaps_score*.json). The `raw/` decodes are analysis-only and not committed.
