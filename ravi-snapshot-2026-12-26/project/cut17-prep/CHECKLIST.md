# Cut 17 checklist (one page). Tick with evidence path + time.

**Gate (rollout, refreshed Dec 23 19:50 EST; versions/decisions updated Dec 23 21:29 EST):** Hadi has locked Units 3, 4, 5 AND 6 rollout versions (record times + versions). Unit 6 = real unit, clean music, no chimes (package items 34/35). Grid/fade finals delivered + reviewed: **U4 v4 (fade A/B/C adopted), U5 v5 (grid A1/A2/B/C, C shrunk ~85%), U6 v4 (grid D2)** — Hadi "Build as recommended" Dec 23 21:29 (D build all five, E accept faint A1/A2, F shrink C, G blunt ruler ticks); B040 re-exposed from faded U4 and packed into U4 v4 + U5 photo 02 before their renders. Kit gates PASS: soft-edge selftest (step 1.75/255, end 0.03/255), `INNER_SEGS` 12, check_masks ≤0.15 on baked U5/U6. Units 1–2 untouched. `python3 rollout/dryrun_inputs.py inputs-final.json` = PASS with no pending. DEPS/retime probe on each final scene passes. REHEARSAL.md hash table/stand-ins (U5 v3, U6 v2, U4 v3 scene) are rehearsal evidence only; nothing in it is a final input.

## Build (~10 min)
- [ ] Units 3/4/5 scenes RE-TIMED to their movies (frames 1..N, markers on cue frames); `production` step enforces it
- [ ] **Do not use `./run_cut17.sh` one-go for the final** (no stop-after-step; the opening/fast fade patch must land after package, before sums): dry-run it, then run steps split per `rollout/fast-patch-prep/APPLY.md` / joined-film-check §4; stems → Drive Audio (Voice private). Before sums, check whether inventory picks up in-package `opening/fast.bak-pre-fade` (untested); move it out if it does
- [ ] `inputs-final.json` filled from template: **U4 v4, U5 v5, U6 v4** video/scene/stem/scene_src, every placeholder/TBD removed, re-hashed (template still reads U4 v3 / U5 TBD v4 / U6 TBD v3 until then); `plan.json` frames/pauses = builds
- [ ] `~/workspace/tools/audioenv/bin/python assemble_cut17.py inputs-final.json final --qa` → `final/report.json`

## QA (~15 min) — each pass / fail / flag with evidence
- [ ] Frames: film = sum of units; continuous 30 fps; 1,600 stereo samples per frame
- [ ] Picture framemd5 = per-unit sources, 0 mismatches (no re-encode, no tone step at joins)
- [ ] Locked prefix: Units 1–2 audio max diff 0; picture prefix_sha256 = Cut 16's
- [ ] Spelling: text objects identical to approved scenes / unit QA
- [ ] Sync ±1 frame: landings on spoken words (unit QA reports) + guide words follow moved takes
- [ ] Legibility / contrast / text size (flag 16 vs 24 px as Hadi's call, not a fail)
- [ ] Safe areas; clipping
- [ ] Flicker / stutter / black frames (kit qa; note pre-existing flags 7078–8956 if still present)
- [ ] Loudness **−14.8 ±0.5 LUFS** (judge against measured unit mixes −14.7/−14.8; do not renormalize to the old ≈ −14.5 figure), true peak ≤ −1 dBTP; no clicks (shutter's own attack is not a click)
- [ ] Music level every 0.5 s across all 5 joins: none > 1 s below −55 dB under voice; whole-film longest low run; music-free end (A ≈ 2 s / B 0)
- [ ] Music one run per unit, volume only (unit proofs, 1 LSB); no SFX in any bed
- [ ] Shutter sync: Unit 3 and Unit 4 onsets 5.7 f after flash, none left at old spots
- [ ] Curve scans: blink / overshoot / exit-drift (scanner proven on Unit 2 v1 known bugs); leftover-key audit
- [ ] Exit neighbourhood (same asset type, same exit within 5 s, across joins)
- [ ] Environment match: workshop light/shadows identical; LANGUAGE MODELS sign present wherever back bench is in view
- [ ] Stitch: five-frame previews straddling each changed join; watch + listen to every join at normal speed
- [ ] `verify.py --film <Cut 17 mp4>` pass; mismatched film fails; `test_join.py` pass; clean-copy reopen

## Publish (~25 min) — only after all QA pass
- [ ] production.json finalize (scenes/stems, Mix-*.flac, hashes), master Cut 17 blend, README, AGENTS.md handoff, SHA256SUMS
- [ ] GitHub: branch `ravi/direction-cut-17` from `ravi/direction-cut-16`, one commit (token helper), draft PR into cut-16 → **read back head SHA + files**
- [ ] Drive: create "Direction • Cut 17 • Units 01–06 • Production" in root 1qoR2vO1fNHDNJN5RlnioHlBPbixDAeOv (create only, NO moves); upload new, server-copy unchanged → **read back, SHA-256 match**
- [ ] Deliver links + voice note to Hadi; update MEMORY.md + memory/topics/section-zero.md

## Timing log
| Step | Est | Start | End | Actual |
|---|---|---|---|---|
| Build | 10 | | | |
| QA | 15 | | | |
| Finalize | 10 | | | |
| GitHub | 10 | | | |
| Drive | 10 | | | |
| Handoff | 5 | | | |
