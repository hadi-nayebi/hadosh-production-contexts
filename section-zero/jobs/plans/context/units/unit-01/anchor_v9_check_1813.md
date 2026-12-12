# Unit 1 v9 anchor check (UPDF-CTX-1813, row 8347, 2026-12-12 ~18:15 EST)

Method: anchor_v9.md panels P01–P14 checked verbatim (spoken text, beat, screen t0–t1, frame_t, moves string) against desc_v4.json and the unit1_anchor row in each beat file; consolidation.json recomputed (v9, every item done=1.0 except approval done=0.0 weight 1 = 99/100, open: Hadi approval only — consolidation.json:3-5,70-75); clock spot-checks against CLOCK_TABLE.md (screen clock). No PDF rebuilt.

| panel | beat | spoken (screen) | verdict | evidence |
|---|---|---|---|---|
| P01 | B001 | 0.00–1.90 s, frame 1.90 | MATCH | anchor_v9.md:7 = desc_v4.json:5-20 = context/B001.md:173 |
| P02 | B001 | 1.90–4.62 s, frame 4.00 | MATCH | anchor_v9.md:8 = desc_v4.json:26-41 = context/B001.md:174 |
| P03 | B002 | 5.30–8.88 s, frame 8.00 | MATCH | anchor_v9.md:9 = desc_v4.json:48-63 = context/B002.md:179 |
| P04 | B003 | 9.37–10.65 s, frame 10.60 | MATCH | anchor_v9.md:10 = desc_v4.json:69-84 = context/B003.md:158 |
| P05 | B003 | 10.65–13.99 s, frame 12.30 | MATCH | anchor_v9.md:11 = desc_v4.json:90-105 = context/B003.md:159 |
| P06 | B004 | 14.57–15.39 s, frame 15.90 | MATCH | anchor_v9.md:12 = desc_v4.json:111-126 = context/B004.md:104 |
| P07 | B005 | 16.67–19.67 s, frame 19.00 | MATCH | anchor_v9.md:13 = desc_v4.json:132-147 = context/B005.md:160; fork screen 19.40/19.49 = CLOCK_TABLE.md:33-34 |
| P08 | B006 | 20.17–23.43 s, frame 22.80 | MATCH (content; cited beat line drifted 122→123) | anchor_v9.md:14 = desc_v4.json:153-168 = context/B006.md:123; CRT 22.36/dot 22.92 screen = CLOCK_TABLE.md:36-37 |
| P09 | B007 | 23.57–26.89 s, frame 26.26 | MATCH | anchor_v9.md:15 = desc_v4.json:174-189 = context/B007.md:106; WORDS pulse 25.59–26.02 screen = CLOCK_TABLE.md:39 |
| P10 | B007 | 26.89–29.95 s, frame 29.50 | MATCH | anchor_v9.md:16 = desc_v4.json:195-222 = context/B007.md:107; sign settle 28.77–29.26 screen = CLOCK_TABLE.md:47 |
| P11 | B007 | 29.95–31.50 s, frame 32.80 | MATCH | anchor_v9.md:17 = desc_v4.json:228-255 = context/B007.md:108; Google wipe 31.73–32.23 screen = CLOCK_TABLE.md:49 |
| P12 | B008 | 33.58–36.54 s, frame 35.00 | MATCH | anchor_v9.md:18 = desc_v4.json:261-282 = context/B008.md:110; handoff shrink 34.23–35.65 screen = CLOCK_TABLE.md:52 |
| P13 | B008 | 36.54–37.72 s, frame 38.30 | MATCH | anchor_v9.md:19 = desc_v4.json:288-303 = context/B008.md:111; tray 37.53–38.08 screen = CLOCK_TABLE.md:60 |
| P14 | B009 | 38.21–40.09 s, frame 39.90 | MATCH | anchor_v9.md:20 = desc_v4.json:309-330 = context/B009.md:113; camera push 38.74–41.10 screen = CLOCK_TABLE.md:64 |

Counts: 14 MATCH, 0 content MISMATCH, 1 cited-line drift (P08 B006.md:122 in anchor_v9.md:14, now :123; quoted anchor text unchanged, so no beat-file OPEN gap needed). consolidation.json fresh_check/description/clock evidence (consolidation.json:26,33,40) still names the same desc_v4 screen times checked above.

## B009 counted gap (context/B009.md:82, dense live frames NEEDS-SOURCE)
Still OPEN, not stamped closed: groundtruth/v1 holds only p01–p14 (INDEX.csv:2-15), last frame p14 at 39.9 s (INDEX.csv:15), p13 at 38.3 s (INDEX.csv:14) — the same 2 frames UPDF-CTX-1743 already checked. No dense frames have landed since. Exact missing seconds: 36.0–38.2 s and 40.0–48.0 s (push end 41.10 s per desc_v4.json:330 / CLOCK_TABLE.md:64, through the stations), tray/keyboard gap measured every frame. Recheck note appended to context/B009.md:82.

## Curiosity
1 PROPOSED row added at context/B007.md (idea.google_on_word, UPDF-CTX-1813): P11 Google wipe starts 0.76 s after the spoken word (desc_v4.json:255), contradicting B007's google-landing-hold row; grepped B001–B009 PROPOSED rows first — no duplicate (existing B007 ideas: card_ring_echo_to_crt, sign_sole_arrival, google-lettering-echo).
