# Cut 13 independent check (PR #78, Direction · Units 1–6)

Checked by Ravi on Tue Dec 22, 2026, about 3:35–4:30 pm EST, using Blender 4.3.2 on Ravi's VM.
Sources: GitHub snapshot `a7495c9f9fa76e51f7d7671e5fd5f183e055fa03` (zip) and the Drive files in "Direction • Cut 13 • Units 01–06 • Production" plus the Cut 12 films.
Nothing was written to GitHub or Drive. **[V]** = I verified it myself. **[I]** = my inference.

## 1. Technical claims: all pass

| PR claim | Result | Evidence |
|---|---|---|
| Film is 8:38, 15,540 frames, 30 fps, 1280×720 | **PASS [V]** | ffprobe: 518.0 s, 15,540 frames, 30/1, 1280×720, AAC 48 kHz stereo |
| Film SHA-256 `a5c93c78…0894` | **PASS [V]** | The Drive MP4 hashes exactly to this, matching production.json `film_sha256` |
| Viewer project tree `8991fec4…9141`, 218 files | **PASS [V]** | `git write-tree` over the 218 listed files gives the same ID, all mode 100644 |
| Project verifies against the film | **PASS [V]** | `verify.py --film` checked 217 files, 6 scenes, 73 cues, 15,540 frames and 24,864,000 stereo samples. The approved-narration lock matched |
| Master .blend links 6 scenes at the right frames | **PASS [V]** | Opened headless: U1 1–1290, U2 1291–4072, U3 4073–8217, U4 8218–10125, U5 10126–13200, U6 13201–15540; 13 audio strips |
| Units 1–5 unchanged | **PASS [V]** (vs Cut 12) | Decoded-frame MD5s of frames 1–13,200 are identical to the Cut 12 film (0 differences). I didn't compare against Cut 10 itself; that it also matches Cut 10 is [I] from the PR chain |
| Narration, music and subtitles unchanged | **PASS [V]** | Decoded audio of the whole Cut 13 and Cut 12 films hashes the same. The Drive SRT is byte-identical to the repo SRT, and verify.py's word lock passed |
| Unit 6 standalone matches the film | **PASS [V]** | Unit 6 MP4 frames equal film frames 13,201–15,540 exactly. 2,340 frames = 1:18 |
| Only the revised move changed | **PASS [V]** | Against Cut 12 Unit 6, the differing frames run only from local 1310 to 2340, which is film **8:03.6 to the end**. Everything before 8:03.6 is identical |
| Camera numbers (331–352 px, ≤2.31 px/frame, 4.64°, copy 352→461 px) | **PASS [V]** | I ran `unit-06/check.py` on the saved scene: 330.9–352.5 px, peak 2.30 px/frame, 4.641°, copy 352.5→460.7 px. All its asserts passed |
| "Fresh render reproduced Unit 6 byte for byte" | **Visually yes, bytes no [V]** | My full re-render of Unit 6 took 134 s. All 2,340 frames match the original at 42–56 dB PSNR (mean 49.7, which looks identical). The bytes differ because my ffmpeg build is newer (libavcodec 63 vs 61) and the renderer compiles for the local CPU. This is normal; byte-identity only holds on the same toolchain |

Also seen:
- The Drive copy of `Direction-Cut-13.blend` has a different hash from GitHub's. That's expected: the Drive one is the **private production timeline**, which links `Scenes/*.blend` and one stereo master, while the GitHub one is the public viewer timeline. It isn't a mismatch. [V]
- I read the project scripts before running them. They work offline (Blender, ffmpeg, and a small C++ renderer compiled with g++ and zlib), with no network calls, pushes or credential access. Nothing looked suspicious. [V]

## 2. Creative check of Unit 6 from 8:00 (film time)

The film time is the unit time plus 7:20. Stills are in `cut13-unit6-contact-sheet.png` and the phone clip is `cut13-8m00-8m38.mp4`.

| ChatGPT said | What I see [V unless marked] |
|---|---|
| 8:04–8:09: one continuous close move to the houseboat | **Yes, continuous, no pops** (frame-difference scan found no spikes). The motion bunches into 8:05–8:07: an orbiting swing where the fleet arrows sweep across the screen. It's the **fastest motion in the whole section**, about 2–5× anything else. It starts on "Look at the houseboat" (8:04.4). The origin isn't revealed early. |
| 8:09–8:14: hold close on the boatness→houseboat step | **Yes.** The step draws in at 8:09–8:10 on "That little step from the tip of boatness…". Then the picture is **frozen about 4.5 s** (8:10.5–8:15), with 1.7 s of silence after "Where does that direction come from?" |
| 8:14–8:21: the copy travels to the origin and grows the whole way; the fleet comes back | **Yes. It never pauses or shrinks.** It leaves on "Let's take a copy…" (8:14.4), arrives at about 8:21.0, and the fleet converges into view at 8:16.5–8:20. **But the original step, which is meant to stay visible for comparison, shrinks** from about 330 px to a tiny tick of roughly 30 px at the far right by 8:18.5, just as the line "it still points the same way" plays. On a phone you can't really compare the two. |
| 8:21–8:29: resolves into the average house direction | The thin house arrows around the mean are already there by about 8:20.5. Then the shot holds **almost still for about 8 s** (8:21.5–8:29). Only the "house" label appears, at about 8:24, matching "toward the idea of a house". The narration line "makes the houseboat a boat you can live on" (8:25–8:28) plays over a static frame. |
| 8:29–8:38: follow into the irregular house cluster | **Yes.** The camera swings in on "As we draw closer…" (8:29.3), the cluster of 12 homes resolves by about 8:34, and it holds to 8:38. It's smooth. |

Legibility at phone size:
- The "common origin" label (8:20–8:23) is about 60% the size of the other labels. It's readable on a phone but small. [V]
- The other labels (houseboat, boatness, house) are large and clear. [V]

## 3. Notes Hadi could pass to ChatGPT (suggestions only; Hadi decides)
1. **8:05–8:07 swing is the fastest motion in Unit 6.** A Nov 12 study note in hadosh_academy_departments (`study/notes/2026-11-12-quiet-diorama-3d.md`) says "nothing freezes, nothing rushes". It's a general style note, not a locked Section Zero rule. Consider spreading the orbit over the full 8:04.4–8:09 line, or reducing how far the camera turns. [I: a style judgement]
2. **Keep the original step readable while the copy travels (8:15–8:21).** As the view opens, the original drops to about 30 px, so "it still points the same way" can't be checked by eye. Options: a brief pulse on the original as the line plays, a faint ghost trail linking original and copy, or a camera that pulls back less until the copy is halfway.
3. **Two frozen stretches**: 8:10.5–8:15 (about 4.5 s) and 8:21.5–8:29 (about 8 s). The same study note says "nothing freezes". A very slow drift or a highlight of the houseboat on "a boat you can live on" (8:25) would keep it alive without adding information. [I]
4. **"common origin" label**: enlarge it to match the other labels for phone viewing.
5. Everything technical checks out, so none of these block approving the technical delivery. They are editorial calls.

## 4. What I could not check
- **Byte-for-byte re-render**: it isn't reproducible on my toolchain (see above). It is visually identical.
- **Against Cut 10 directly**: not downloaded. I compared against Cut 12, which the PR says matches Cut 10 for Units 1–5.
- **Full renders of Units 1–4**: too slow on this VM (Unit 1 is about 68 min, estimated). I re-rendered samples: Unit 1 frames 600–609 matched the film at about 47 dB.
- I didn't **listen** to the mix. The audio is unchanged from Cut 12 (identical hashes), so any sound note from Cut 12 still applies.

## 5. Deliverables
- Contact sheet: `~/workspace/projects/section-zero-blender/cut13-unit6-contact-sheet.png` (76 stills, every 0.5 s from 8:00 to 8:37.5, labelled with film time and frame)
- Phone clip: `~/workspace/projects/section-zero-blender/cut13-8m00-8m38.mp4` (38 s, 960×540, with audio, 1.9 MB)
- Fast-change tools and speed benchmarks: `~/workspace/projects/section-zero-blender/tools/README.md`
- Working files (not for Hadi): `~/workspace/projects/section-zero-blender/work/` (extracted project, Drive films, logs, dry-run outputs)
