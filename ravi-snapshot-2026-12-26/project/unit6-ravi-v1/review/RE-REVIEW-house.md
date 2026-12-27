# Unit 6 · Ravi v1 — final re-review of the "house" moment (read-only)

Reviewer: independent review worker, Dec 23, 2026, 08:38–08:50 EST (about 12 min, estimate 10). Nothing changed, nothing published.

**Verdict: PASS. Ready to deliver.** One cosmetic note, no fails.

## Inputs frozen first
Copied at 08:38:35 EST (files last written 08:35:55 / 08:36:00, stable):

| File | SHA-256 |
|---|---|
| deliver/Unit-06-Ravi-v1.mp4 (Option B) | a8b8816e3e87d21a6a50821be7406a092170ed8376f02d70a86ee98ab3f530dc |
| deliver/Unit-06-Ravi-v1-musicA-compare.mp4 (Option A) | c4a53379447c80b35cba978993278b27d001e1cd4ebf0e1e79aa35cdcf83bbd6 |
| deliver/Unit-06-Ravi-v1-pre-housefix.mp4 (frozen 07:52) | 868707b3b85a8e6a0cee36af3185edd30a55d4ae39931fd2a54b407096a90924 |
| deliver/Unit-06-Ravi-v1-musicA-compare-pre-housefix.mp4 | 7a22233acf17ac5ff6de871fb05ac3643bac4113290095f9fadd09b4052ff07f |

Frame numbers below are 1-based output frames of the delivered movie (frame n starts at (n−1)/30 s).

## Results

| Check | Result | Evidence |
|---|---|---|
| Length | PASS | B, A and pre-housefix all 2,346 frames, 1280×720, 30 fps (ffprobe count) |
| Label grows from dot to full on "house." | PASS (0 frames) | "house." = Cut 16 word frame 1921 (inventory word list) + 17 − 11 (two pause edits) = output **1927**. Pixels: nothing at 1918; dot 4×1 px at 1919 (~2–3% of full width 178 px, height 41); grows 1920–1926; **full size first reached at 1927** (height 41, rest position) |
| Three bounces | PASS | Label top rises to y64 (23 px) peak 1931–32, contact 1936; 10 px peak 1939, contact 1942; 4 px peak 1944, contact 1946. Contacts +0/+9/+15/+19 — exactly the kit bounce |
| Leader fades in with the label | PASS | Mean brightness on the line's pixels: 21.6 (background) through 1919, then 53.9 / 83.5 / 111.5 / 134.8 / 148.4 / 158.0 / 165.8 / 169.5 at 1920–1927. **Worst one-frame step +32.3 levels** (≤52 limit). Previous (pre-housefix = Cut 16) fade worst step +24.3 |
| No full-length line before the dot | PASS | 1915–1918: no change on the leader path (max 1 level); the only changed pixels nearby are codec noise on the thin arrow fan below (≤23 levels, 5–10 px). At the dot frame 1919 the line is absent; it first appears at 1920, faint |
| Stays attached at phone size | PASS | Phone-640 strip of 1918–1946 (rr/phone640_leader_strip_2x.png): line runs from its usual start just right of the arrowhead to the label's left edge in every frame, including the bounce tilts at 1929–1934 and 1939. Same start gap as Cut 16 |
| Seam 1915/1916 | PASS | Consecutive-frame mean abs diff (label box excluded) 0.45 levels vs 0.18–0.21 neighbours; mean brightness shift −0.10 levels. Pre-housefix at the same point: 0.19 |
| Seam 1949/1950 | PASS (cosmetic note) | Mean abs diff 0.29 levels vs 0.01 neighbours, mean shift −0.015 levels; 187 px >30 (pre-housefix 36), all sub-pixel anti-aliasing on the "house" text and the houseboat drawing (re-render vs original encode). Side-by-side at 2× (rr/seam1950.png): no visible difference |
| Audio B identical to frozen 07:52 | PASS | Decoded PCM hash B = pre-housefix (5dcc940d79347a7e…) |
| Audio A identical to frozen 07:52 | PASS | Decoded PCM hash A = A-pre-housefix (a7f1b79aa7f065bd…) |
| Option A picture identical to B | PASS | Decoded video MD5 identical (3b4107d1fbc7cac797392c4c96b9ba29) |
| Outside 1900–2000 vs pre-housefix | PASS | 2,245 frames: 2,223 byte-identical (gray); 22 frames 1878–1899 differ by encode noise only (mean ≤0.05 levels, max 32 on 1 px) |

## Questions file spot checks (deliver/HADI-QUESTIONS.md vs delivered file)

| Spot | File says | Measured | Result |
|---|---|---|---|
| Q1 pause after "a different three." | 0:22.4 to 0:25.0 | Mix B 100 ms RMS: voice drops −16 → −38 dB at 22.4 s; returns −35 → −12 dB at 24.9–25.0 s ("Try" word-list 24.93 s) | PASS |
| Q3 "common origin" label | starts 1:00.3, full 1:00.9 | Label box pixels: first change frame 1809 (60.27 s), text pixels from 1811 (60.33 s), saturates 1828–1830 (60.90–60.97 s) | PASS |
| First chime (Option A) | 0:22.8 | 588 Hz band in A jumps ~27 dB at 22.75 s | PASS |

## Not checked here
Whole-unit items already covered by the independent review and its supplement (safe areas, true peak, overshoot entries, curve diffs).

Evidence: [rr/](sandbox://workspace/projects/section-zero-blender/unit6-ravi-v1/review/rr/) — phone640_leader_strip.png, phone640_leader_strip_2x.png, seam1950.png, cmp1940.png, q3_1845.png, diff_vs_prehousefix.json.
