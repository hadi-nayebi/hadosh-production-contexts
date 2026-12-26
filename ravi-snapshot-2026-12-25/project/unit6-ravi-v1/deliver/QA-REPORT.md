# Unit 6 · Ravi v1: QA report

Movie: `deliver/Unit-06-Ravi-v1.mp4`, 2,346 frames, 78.2 s, 1280×720, 30 fps, music Option B. Raw data: `QA-video.json`, `QA-audio.json`, `../logs/merge_verify.json`, `../logs/scans_v1.json`, `../logs/retime_proof.json`.

| Check | Result | Evidence |
|---|---|---|
| Spelling | PASS. All 29 text objects are identical to Cut 16, in both v1 scenes. | `logs/texts_*.json` |
| Every fix on its word, within ±1 frame | PASS. All 11 visual fixes are ±0, measured from curves. U6-41 is also measured from pixels (brightness peak F2286). | item `verify.txt` files |
| Accent visibility, at least 3:1 and never weaker than at rest | PASS, at peak versus rest: drums rim 11.5 vs 5.2; arrowheads 14.6 vs 10.4; both-arrows 13.4 vs 8.9; step 16.4 vs 15.4; house 16.0 vs 11.8; glint 4.6 vs the point under it. Every one eye-checked at 640 px. The step and house accents are the softest; see the flags. | item reports, 640 px sheets |
| First appearance, no pop-ons | PASS. All 8 growing labels and leaders are at alpha 0 before their dot frame. On the dot frames only a dot and a faint line (alpha ≤0.03) show. Glows change colour only. Shifted fades begin at alpha 0. | curve check, W04/W07/W37 PNGs |
| Blink scan (proved on the known Unit 2 v1 canoe blink, F1101–1105, which it catches) | PASS. 0 blinks and 0 effective blinks, the same as Cut 16. | `logs/scans_v1.json` |
| Overshoot and exit-drift scans | PASS. Exit drift: 77, the same set as Cut 16. Overshoot: 123 vs 120. The 3 new entries are leader length (scale z) on the dot frames of the "houseboat", "cutter" and "house" leaders, at alpha ≤0.03, where the leader is re-solved to reach the dot. They're invisible, not a motion. | scans diff |
| Curves outside the fixes unchanged | PASS. 0 of 5,426 curves changed outside the fixes' objects. | `merge_verify.json` |
| Frames outside the edits match Cut 16 | PASS. 1,924 unchanged frames, mean difference 0.057 and max 6 levels at 160 px. 0 unexpected large differences. | `QA-video.json` |
| Segment seams | PASS. The edge frames of all 11 segments are within mean 0.44 levels of Cut 16. | `logs/renders.log`, `cmp.py` |
| Black frames | PASS. 0 (lowest mean luma 23.4, the same dark background as Cut 16). | |
| Duplicate frames | PASS. 46 exact repeats. They are the 17-frame hold plus still stretches; Cut 16 has 131 over the same unit. | |
| Join 5→6 (Unit 5 v1 last frame → Unit 6 v1 first frame) | PASS. Mean step 0.19 levels, the same as Cut 16's own join (0.18). Unit 6 v1 F1 equals Cut 16 F1 (0.03). | `QA-video.json` |
| Film end | PASS. The last frame equals Cut 16's last frame (max difference 1). The last 10 frames are still. Music reaches exact silence on the last sample. | |
| Scene length equals movie length | PASS. The re-timed scene has 2,346 frames and 0 curve mismatches. Re-timed renders at 378–384, 1626–1634 and 2340–2346 match the movie (mean ≤0.54). No hard-coded frame numbers in the renderer. | `logs/retime_proof.json` |
| Voice | PASS. Sample-identical to Cut 16 outside the two edits. The insert is pure zeros (27,200 samples). The removed 17,600 samples were room tone at −75.9 dB. | `QA-audio.json` |
| Music: one continuous run, volume only | PASS. The bed equals the recording from sample 7,785,864 × envelope (≤1 LSB). Chimes and ticks are absent by construction. | `items/WM/QA-music.json` |
| Music level every 0.5 s | PASS. Nothing ≥1 s below −55 dB under the voice (the longest is 0.5 s). The only 3 blocks below −55 dB are the last 1.5 s of the planned fade, after "average." | |
| Music join 5→6 | PASS. Sample-contiguous (step 0.00006). Levels from −4 s to +4 s across the join run −40 to −48 dB, with no dip (Cut 16 dipped to −76.7 dB). | |
| Loudness | B: −14.7 LUFS, true peak −1.9 dBFS (the same as Unit 5 v1). A: −14.8 LUFS, −1.9 dBFS. The voice alone is −14.7, so music can't move this number. | |
| Clicks | PASS. The largest sample step in the bed is 0.010. The mix step of 0.167 is voice consonants, the same as Cut 16. | |
| The movie's audio equals the built mix | PASS. Correlation 0.9999 (AAC), sample count exact (3,753,600). | |

**Overall: PASS. 0 fails.** Open taste items are in `HADI-QUESTIONS.md`, and the smaller flags are in `CHANGES-LOG.md`.

## Re-check after the "house" fix (Dec 23, 08:21 EST)
| Check | Result | Evidence |
|---|---|---|
| Frame count | PASS. 2,346 decoded frames. Option A's video stream is byte-identical to B's (same SHA-256). | `logs/verify_housefix.json` |
| "house" grow is in the movie | PASS. Output 1916–1949 now differ from Cut 16, up to 6,774 px >30. The previous movie had 0–10 px there, so it really was Cut 16. From 1950 the movie matches Cut 16 again (10 px, then 0). Phone-size frames show the label grow from small to full on "house." (Cut 16 F1921), then bounce. | `logs/verify_housefix_vs_cut16.json`, `review/evidence/U6-37-house-phone-640.png`, `deliver/strips/U6-37-house-label-grow.png` |
| Seams | PASS. At 1915→1916 the step is 0.43 against neighbours of 0.18 median and 0.47 max, and the brightness shift is 0.08 levels. At 1949→1950 the step is 0.29 against neighbours of 0.01 median and 0.45 max, and the brightness shift is 0.02. Both are inside normal motion and noise. | `logs/verify_housefix.json` |
| Everything else unchanged | PASS. Outside 1916–1949 the largest mean difference from the previous movie is 0.19 levels (max 64 on single grain pixels). That is re-encode noise in the GOPs around the new segment, 1901–2000. | |
| Audio unchanged | PASS. The rebuilt mixes are sample-identical to the previous ones. Decoded audio in both movies has the same hash as before. | |
| Leader pop-on | FLAG. It fades in over 10 frames, max step +70 levels per frame. See CHANGES-LOG. | |
| Assembly completeness gate | PASS. `assemble_u6v1.py --check-only`: all 11 segments are in the movie. | |

**Why the first QA missed it:** `qa_video_u6.py` compared each segment range against Cut 16 and logged 1910–1943 at max difference 3, but it treated "small difference" as noise instead of as "the fix is missing". The U6-37 strip showed v1 identical to Cut 16, and nobody compared it against the expected change. **Lesson:** an edited range must differ from the original by an expected amount, and "unchanged" in a range that was edited is a fail. Also, assembly must check that it used every segment the job rendered.

## Re-check after U6-37b leader fade (Dec 23, 08:38 EST)
| Check | Result | Evidence |
|---|---|---|
| Frames | PASS, 2,346; segment gate passes | `items/W37L/verify.json`, `--check-only` |
| Leader first appearance | PASS, largest one-frame step 25.6 levels (was 43.4; limit 52); houseboat 17.3, cutter 20.7 unchanged | `items/W37L/steps_before.json`, `steps_after.json` |
| Changed frames | Only the re-encoded GOPs around the segment (video 1883–2000, mean ≤0.21 levels; outside the segment max mean 0.15 = encode noise) | `verify.json` |
| Seams | 1915→1916 step 0.43 vs neighbours median 0.18 / max 0.48, brightness shift 0.09; 1949→1950 step 0.29 vs max 0.45, shift 0.02 | `verify.json` |
| Audio | PASS, decoded hashes unchanged for B and A | `audio_before.txt`, `verify.json` |
| Option A picture = B | PASS, video streams byte-identical | `verify.json` |
| Curves | PASS, only `Long label` alpha F1913–1920 (merged) / F1919–1926 (re-timed) | `items/W37L/curvediff.txt` |
