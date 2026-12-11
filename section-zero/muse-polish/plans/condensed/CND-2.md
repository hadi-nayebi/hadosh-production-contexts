# CND-2: Beats 021–035 P001 polish → live v31 ([fd2c6e7](https://github.com/hadi-nayebi/hadosh-production-contexts/commit/fd2c6e7e266cf44396486e3a995541e21efa86d1))
- stage: CONDENSED · upstream: PLN B021-025 v2.2 · EXE J0013/J0014/J0019/J0026/J0027/J0029/J0038/J0039/J0044 · VER+MERGE J0055 PASS (agent ad74810e) · written 2026-12-11 EST
- merge set built from muse/sz-b021-025 @1569d41 → muse/sz-b021-025a @c7880a3, integrated as ONE commit (14 files, HQ untouched, no force)

1. **SHOWN TO HADI** (live player: merged as v31 fd2c6e7; live now v33 126711f = v31 + 3D-line tool v32 + changelog card, scene files unchanged):
   - Axis labels **Size / Longer history / More recent designs** and the **[8, −5]** tag re-typeset: big, bold cream plaques (B021–B035, also in the word map).
   - B022: size mark + size column drawn on "larger boats" / "move", galleon still.
   - B024: motor yacht slides in ONE eased path 149.00–150.40, then the galleon pulse plays alone.
   - B025: the runabout is its own model (no longer the speedboat art), hull + shadow + pin slide together once 159.13–160.63.
   - Pulses on "numbers" (B021), "galleon" (B024) and the NEW "yacht" (B025), each peaking 20 ms before the stressed sound.
   - B028–030: kayak/canoe rest 26 px lower, clear of "Longer history"; arrows re-aimed.
   - B031: word-map "More recent designs" starts exactly on the plane plaque and shrinks into place.
   - Live 412×915 check (v33 banner LATEST, 11 moments 128–230 s, 0 errors): https://drive.google.com/file/d/1YLye0ElgEYB_JUnzCMFJDbp0nqNkkJ6m/view
   - Review proxy 123.5–240 s with captions + header: https://drive.google.com/file/d/1332WFqD8mic_8mrIpn3nQkwIaRCf_YUi/view · before/after (live v23 left, v24 right, 412 px wide, 8 moments): https://drive.google.com/file/d/1KielRHEiElz5reS3ktkKMJnGYyT_8a_E/view
2. **EFFECTIVENESS: EFFECTIVE (7 of 9 rows merged; 2 excluded, see 4).**
   - label cap height at 720p: 16–22 px → **36 px** (target ≥34) · phone portrait ≈5 CSS px → ≈11.6 CSS px
   - label contrast: 4.72 / 4.87 / 5.53 : 1 → **≈10 : 1** all three (target ≥7)
   - pulse peak vs waveform onset: numbers +95 ms → **−20 ms**, galleon +63 ms → **−20 ms**, yacht none → **−20 ms** (onsets 127.810 / 150.597 / 158.380)
   - pulses on a moving object: 2 → **1** (yacht still during the galleon pulse; the numbers tag still drifts ≈0.4 px/frame with the live camera, fixed only with the tilt rework)
   - B024 yacht motion during the galleon pulse 150.43–150.78: moving → **0** (frame diff 0.0 before, motion ends 150.40)
   - hulls shared by two words: 1 → **0** (runabout)
   - identity outside the edited nodes: 131.5–133.0 s frame diff 0.0; no new jumps (the 211 s photo cut and the 128.5–129.5 tilt are unchanged from live)
   - validator 0/0/0, smoothness 0; music continuous (no silence ≥0.3 s in the proxy)
3. **LESSONS → INSTRUCTION LAYER:** (a) a stretch branch that mixes finished rows with an unfinished one must be merged per row (path-level JSON patches on top of live), never as a whole branch: demonstrated here (`pipeline/jobs/J0055-p001v/jd.py`). (b) Branch "sync" commits can carry STALE copies of shared nodes (9ece51e reverted the B016-020 teaching clock and the B035 ring removal): the integrator diffs each commit against its own parent, never the branch tip against live. (c) The live page now opens on a Play loading page: live checks must click Play before seeking (live_shots2.py).
4. **STILL PENDING (not on live):**
   - **#16 one camera through the B021 tilt (7c6c739)**: on the branch it made the 1D sticker cards and ghost boats stay visible LONGER (128.0–128.8) than live, because ChatGPT's tilt stills have baked double exposures. Excluded; waits for J0041's re-rendered stills. Evidence: https://drive.google.com/file/d/1uqKnAeef2kA4nI6IodqlmXekCI1GqNZu/view
   - **Motor-yacht ceramic views + own shadow (429f26c/930405f yacht part)**: bound to the same tilt poses, so excluded with #16; the live yacht keeps its sticker art.
   - **#10 sticker → 3D rise**: needs new assets (EXE-J0046), after J0041.
   - Live tilt still has the double-image frames at 128.0–128.8 (14 frames) and the luma step −4.2 at 128.0.
5. **MEASURED TIME:** J0055 VERIFY+MERGE 01:29:33 → 02:06:21 to live (36:48), incl. renders ≈20 min heavy lane; live check + proxy slowed by a VM restart (~02:15).
6. **NEW JOBS:** re-run #16 on J0041's stills, then the yacht views node (pulse gain then 1, not 0.198) · #10a/#10b · numbers tag at rest before its pulse (comes with #16).
7. **TASTE ITEMS FOR HADI:** none.
