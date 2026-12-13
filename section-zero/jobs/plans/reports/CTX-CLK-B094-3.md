# CTX-CLK-B094-3 (row 1964, beat B094.3) — producer report

STATS: sourced=5 kept CLOCK rows; duplicates_removed=20 grep lines (19 duplicate rows + 1 prose mention; 25 -> 5); gaps_closed=0; gaps_opened=0; json_writes=0; plan_ready=no; maturity=raw.

CLAIMS (one CLOCK section, plans/context/B094.3.md):
1. clock.cut_voice none — not in cut, no cut clock, no ASR match in cut 318-736.03 s (best word-match 0.25), kind new, src est; no cut voice start/end exists for a 10 ms -35 dB scan (-40 dB likewise n/a); no speech in review-cut-2e35928.mp4; no time invented — src: plans/context/CLOCK.md:153, method plans/context/CLOCK.md:94.
2. clock.live_film none — not in the live video (muse/section-zero-polish), nothing stable yet; no film start/end exists.
3. clock.offset n/a — film-cut offset at start and end n/a (both sides missing); cut segment 625-640 is "store water"/pink container arrow, NOT this line — src: plan/PLN-CUTPARITY.md:45.
4. clock.est_only 713.46 — est start 713.46, speech 3.8 s, dur 4.6 s, syl 19, kind new, src est, only beat clock available; neighbours 707.06 -> 713.46 -> 718.06, est gaps 0.8/0.8 s, measured speech-end gaps 0.79 s in / 0.86 s out (inside 0.6-1.2 s); neighbours likewise not in cut (best word-match 0 / 0.2) — src: final_script.json:1046/:1056/:1066; CLOCK.md:152/:154.
5. clock.placeholder_scan — Ravi placeholder take 3.891 s; 10 ms level scan -35 dB speech 0.08-3.74 s (cross-check -40 dB: 0.07-3.80 s), no pause >=0.2 s; placed at est 713.46 speech ends 717.20, 0.86 s gap to B094d est 718.06 — placeholder timing only, not a cut or live clock.

DEDUPE rev0353 (r-244): four repeated clock blocks (24 rows) merged to the 5 rows above, preserving every unique sub-fact; gap.cut OPEN/CLOSED history and GAPCLOSE-B094c-1343 stamps preserved in beat-file provenance note — row 1964 itself closed no gap (gaps_closed=0). Objective retargeted B094c.md -> B094.3.md (beat renamed B094.3); review duplicates corrected 0 -> 20.
