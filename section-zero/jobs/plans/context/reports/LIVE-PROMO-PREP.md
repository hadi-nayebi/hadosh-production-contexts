# LIVE-PROMO-PREP — live candidate (2026-12-13, Ravi lane)

**Not pushed. Live `muse/section-zero-polish` untouched.** Ravi does the phone/ear check and the fast-forward.

## Bases
- live head d93aa84622 (muse-polish subtree tree 2aa79c23, 278.907 s, B001–B039)
- staging head 8dfbde1104 (subtree c637cfde, 813.27 s)
- candidate = local tree `work/live-promo/cand/` → computed git tree **fe210aad6c60a109e7effb94516f0e711abf4db6** (same hasher reproduces live's 2aa79c23 exactly). Duration **287.040484 s (4:47.04)**, B001–B039 incl. new B035.1, 40 beats.

## How it was built (no hand edits to scene JSON)
- Fragments b001-005 … b036-040, compiler (player.js, audio.js, live.js, SPACE3D.md, VARIANTS.md), tools (validate_scene.py, music_fill.py, audio_mix_reference_ffmpeg.py), README taken byte-exact from staging 8dfbde1104 (all staged time shifts incl. `spaces` keys already applied there by the stage tools).
- Root: `trim_candidate.py` (JSON transform of the staging root): keep includes for b001–b040 fragments only, drop alt-*/b040+ includes + `variants` (110 include refs), duration = end of B039, units past the end → [] / U04 ends at B039 (live convention), music anchors past the end dropped, gainKeys past the end dropped, ending `why` restated, provenance.live_candidate added.
- `tools/music_fill.py --write` regenerated `music.edits` (rule: never hand-edit): 2 segments — bars 1–64 from 0.03 s, **join at 225.933 s → bars 57–74** (seam 0.491, xfade 1 beat), score outro closes after B039. `--check`: current.
- 30 referenced changed/new assets hardlinked byte-exact from staging; 0 unresolved `src` (1,817 refs).

## Diff vs live: 22 modified + 26 added files (cand_vs_live.json)
Modified: README, compiler ×4, root, 8 fragments, tools ×3, voice takes B015_anything-twice.wav, voice-19.wav (B019), B035/B036/B038_ravi.wav. Added: VARIANTS.md, B035.1_ravi.wav, 9 cut-parity/b036-040 and 15 cut-parity/b041-045 PNG/WebP referenced by the b036-040 fragment.

## Checks
- Validator (`validate_scene.py ROOT --no-smooth`): live 0 errors / 24 warnings; **candidate 0 errors / 23 warnings** → 0 new errors.
- ASR (faster-whisper small.en, Ravi takes): **6/6 exact** — B015, B019, B035, B035.1, B036, B038.
- Pace, my measure (heuristic syllables ÷ speech with silences ≥0.25 s at −35 dB removed): B015 4.76, B019 4.24, B035 5.10, B035.1 4.86, B036 4.50, B038 4.54. Earlier job reports (different counter): B035 5.04, B035.1 4.95, B036 5.20, B038 5.03, B019 5.219. The two methods disagree; no canonical pace tool exists in the repo. Treat B019/B036/B038 pace as UNSETTLED, ear decides; never time-stretch.
- Identity render: OWED — not run. The render pipeline is down on this VM right now: warm review server (pid 1806, rooted at pipeline/wt) took jobs and never drew a frame (11 min at 0 CPU); a cold render via render_slot.sh heavy (nice 19) held the slot 18 min, Chromium never spawned a renderer process, killed; a 2-frame fast-lane probe was killed at the 120 s cap (other workers' fast renders hit the same 120 s kill at 07:11 in render_slot.log). Load average swung 2→24 (Blender U11/U13, PDF builds).
- Review clip: **AUDIO REVIEW, visuals not rendered** (because of the above). Full mix of the candidate from the real JSON mix path (`capture2.py ROOT - --audio-only`, 287 s), cut to the changed sections, black card with header (candidate tree, section, beat, timecode) + narration caption: `~/workspace/your_files/section-zero/live-candidate-0753.mp4`, 1:40.7, 854×480 5 fps, mean −18.9 dB / max −1.1 dB. Sections: B015 (74.94–89.42), B019+B020 (112.85–131.39), B028–B029 (187.36–203.76, visual-only change, audio context), **music join 221–231 with a "MUSIC JOIN NOW" card at 225.93 s (bar 64 → 57, inside B032)**, B035→B039 (245.35–287.04). Visual check of B028/B029 pulses, B035.1 hold, B036–B039 parity still needs a player render or phone check.

## Out, and why
- B040+ (skeleton, black) — not live-quality.
- All A/B variants and alt-*.json — alt-b036/b038 B options carry pre-lock wording; fork UX never ear-checked.
- Nothing cherry-picked inside B001–B039: ~70 staged jobs compound time shifts, so B001–B039 goes as staging has it.

## Note vs Ravi's stated plan (MEMORY 2026-12-13)
Ravi told Hadi only the verified voice fixes inside 4:38 (B015, B019, B035, B035.1) go live selectively, with B036–B039 held as below-cut. This candidate carries staging's B036–B039 as-is (locked B036/B038 takes + parity assets, 24 cut-parity files). A B001–B035.1-only variant needs live's b036-040 fragment re-timed by the staged offset through time_insert.py (one more stage-tool pass) — not built; say if wanted.

## Open for Ravi
1. MIXED voice default: B015, B019, B035, B035.1, B036, B038 play Ravi TTS among Hadi clone lines (placeholder takes "never ship"). Decide: ship as iteration (Hadi's 02:32 rule: iterated parts all-Ravi) or hold for clone swap.
2. B036–B039 still below the cut (camera/3D); candidate adds parity/line-weight + locked takes but does not close the cut gap.
3. Most included staged jobs are done-unreviewed: the phone/ear check is the gate.
4. Ear-check the music join at 225.93 s (bar 64 → 57, seam 0.49, inside B032).
