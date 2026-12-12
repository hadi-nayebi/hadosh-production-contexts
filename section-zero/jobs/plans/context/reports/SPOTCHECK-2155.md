# SPOTCHECK-2155: read-only truth audit (2026-12-11 ~22:05 EST)

How the sample was picked: random.seed(2155) over the 158 jobs that matched. A job matched if it was done or done-unreviewed, was updated 21:00–22:05 EST, and was not in family SKEL, REVIEW*, VERIFY*, TOOLS, ADMIN or LAYERED. I checked 2 rows per job, 20 rows in total.
How I checked: I re-ran my own 10 ms RMS scan of review-cut-2e35928.mp4 at −35 and −40 dBFS (/tmp/rms.py), extracted cut frames with ffmpeg, ran ffprobe, read the JSON and CSV sources directly, and looked up chat quotes in runtime.messages.

| job | fam | beat | row excerpt | source opened | verdict | evidence |
|---|---|---|---|---|---|---|
| CTX-C-B016 | C | B016 | clock conflict: final_script B016 start=84.9 / B017 start=93.27 | final_script.json | RIGHT | B016 start 84.9, B017 start 93.27 |
| CTX-C-B016 | C | B016 | no numbers on size line … 2/4/8 numerals gone (cut 84.0 on) | cut frames 83.5/84.5/87.5/90.0 | RIGHT | no numerals at 84.5 and after; only position and arrow carry the order |
| CTX-AUD-B019 | AUD | B019 | voice_span_cut 104.91-111.84 (-35 dB); onset 104.83 at -40 | own RMS scan 100–125 s | RIGHT | mine: 104.85–111.85 at −35 dB, 104.82–111.87 at −40 dB (onset differs by ≤0.06 s) |
| CTX-AUD-B019 | AUD | B019 | wording_source "So one number can identify a word…" transcript.txt:37 | assets-intake/oned/transcript.txt:37 | RIGHT | the line matches word for word |
| CTX-CLK-B017 | CLK | B017 | cut window 89.633-96.733 final_clock key "17" | final_clock.json | RIGHT | 89.6333–96.7333 |
| CTX-CLK-B017 | CLK | B017 | final_script start 93.27 = final_clock +3.637 s era offset | final_script + final_clock | RIGHT | 93.27 − 89.633 = 3.637; B016 84.9 − 81.267 = 3.633 |
| TX-B052 | TX | B052 | tx-old "Look at the tips. Keep them where they are, … farther back." | jobs/ctx/5176.md, B052.md:21 | RIGHT | matches both. Flag: the beat's own narration row says "src: none" |
| TX-B052 | TX | B052 | tx-on-screen … ARC-6 (Fan + 4th dimension), correcting arc_hint ARC-5 | HADI_ARC_20261211-1635.md:29 | RIGHT | line 29 = "\| 6 \| Fan + 4th dimension" (I did not check the bbox numbers) |
| CTX-AUD-B001 | AUD | B001 | voice_span_cut 0.06–4.85 (−40); 0.07–4.84 at −35 | own RMS scan 0–7 s | RIGHT | mine: 0.06–4.85 at −40 dB, 0.07–4.84 at −35 dB (exact) |
| CTX-AUD-B001 | AUD | B001 | internal_pause 3.36–3.65 = 0.29 s; audit row 1: 3.35–3.64 | scan + pause-audit.csv row 1 | RIGHT | CSV row 1 = 3.35, 3.64, 0.29, "ordinary speech timing"; my scan gives 3.36–3.65 |
| CTX-H-B036-R | H | B036 | Chat 10:14 EST "From this this speed forward … camera stays fixed…" | runtime.messages | RIGHT | user message 15:14:37Z (10:14 EST) starts with that text |
| CTX-H-B036-R | H | B036 | gaps[0] ✅ CLOSED … re-read verbatim (02:27/10:14/10:15/11:04) | runtime.messages | RIGHT (restates own report) | 02:27 message (07:27:04Z) contains "handwritten"; 10:15 message is at 15:15:44Z. The row is the job's own report with no new fact |
| CTX-C-B108 | C | B108 | full exterior river: canoe…, B107 voice ends 734.16, cut end 736.03 | ffprobe, frame 733.5, RMS scan | RIGHT | duration 736.0333; frame shows canoe and trees with no text; my voice end is 734.17 |
| CTX-C-B108 | C | B108 | B107 voice starts 729.97 ("Meet me at the bank.") | B107.md AUDIO + own scan | RIGHT | my scan: 729.97–730.78, 731.85–734.17 |
| CTX-AUD-B020 | AUD | B020 | wording … 33 syllables — final_script.json:193-199 | final_script.json lines 193–199 | RIGHT | id B020, syl 33, text matches |
| CTX-AUD-B020 | AUD | B020 | lead gap B019 ends 111.84, B020 starts 112.78 = 0.94 s | own RMS scan | RIGHT | mine: 111.85 → 112.78 |
| TX-B004 | TX | B004 | keep — 5 syl / 1.0 s; card reveals 14.71, pencil 14.82 | final_script B004; scene cues | RIGHT | syl 5, speech 1.0; "card-reveal": 14.71 in the opening-1d-source*.json cues; 14.82 tracks in b001-005.json |
| TX-B004 | TX | B004 | tx.alt_add: none proposed … no ALT-ADD | jobs/ctx grep | RIGHT | no ALT-family job exists for B004 (the reasoning itself is an opinion) |
| TX-B020 | TX | B020 | OLD "We want to build a map… What could we add…" NEW adds "else" | final_script B020 | RIGHT | OLD matches final_script word for word |
| TX-B020 | TX | B020 | OLD 33 syl / 7.1 s; dur 8.97; cut scan 33/5.84 = 5.7 | final_script + scan | RIGHT (minor) | 33/7.1/8.97 exact. Speech-only: mine is ~5.98 s → 5.5 syl/s, theirs 5.84 → 5.7 (still above the band) |

## Totals
- RIGHT 20 / WRONG 0 / UNVERIFIABLE 0 (2 of them carry a flag: restatement, minor drift)

## Flags (outside the strict verdicts)
- **Restating the job's own report (no new fact):** B036 rows 128 and 269 ("gaps[0] CLOSED", "re-read verbatim"), plus the one-line log rows (B016:81, B004:133, B001:62, B020:106).
- **Duplicates:** CLK rows copy AUD rows already in the same file instead of re-measuring: B017:73 copies B017:24 (89.84/93.01/96.98); B020:29 (CLK) copies B020:56; B019:34 copies B019:62. Rows about the same as before, with little added.
- **Small number errors found next to the sample:**
  - B020:57 says the internal pause is 115.00–115.76 = 0.76 s. My −35 dB scan gives 115.13–115.76 = 0.63 s; their own −40 dB figure (115.15) agrees with mine. It is still inside the 0.6–1.2 band.
  - jobs/ctx/5176.md (B052) says the OLD line has 20 syllables. It has 19. TX-B052 row 126 corrects this ("19+1") but repeats "OLD 4.44 per job file 20/4.5".
- **Padded counts with no fact:** none found in the sampled rows.

## Conclusion
1. Every sampled factual claim (times, wording, syllables, clocks, quotes, durations) held up against the sources I opened myself. The context rows from the last hour are accurate.
2. So an "effective" verdict is trustworthy for **accuracy**. It is not trustworthy for **novelty**: CLK rows re-cite AUD rows and H/log rows restate the job, and both count as effective.
3. Reviewers should add a "new fact vs. copy" check (does the row add a measurement or quote not already in the file?) before marking a job 100% effective.
