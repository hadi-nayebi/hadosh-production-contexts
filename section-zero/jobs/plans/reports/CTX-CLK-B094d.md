# CTX-CLK-B094d main0405 review 2026-12-13 04:20 EST
STATS claimed=1 flipped=0 gaps_closed=0 json_writes=0 status=pending
CLAIMS see worker verdict below (unique claims, duplicates, producer-report stated per r-248)

# w1965 CTX-CLK-B094d B094.4 review (main0405, local only)
STATS: pass_total=22 pass_under_CLOCK=19 pass_elsewhere=3(all gap.clock under ## GAPS L127,146,166) exact_duplicate_lines=0 semantic_duplicates=3_patches(L118-127,136-146,157-166 near-identical) gaps_line_with_src=3 producer_report_file=none(work/ empty; only inline patches + r1965.txt:21,23,25 notes) gaps_closed=0 json_writes=0 ok=0 wrong=5(cite drift; content true)
CLAIMS:
1. WRONG-cite B094_4.txt:138 clock.beat-file-agrees cites B094d.md:15; sed 15=## CLOCK header, quoted row at :16.
2. WRONG-cite B094_4.txt:139 clock.film cites B094d.md:19; sed 19=blank, quoted row at :20.
3. WRONG-cite B094_4.txt:140 clock.est-not-cut cites B094d.md:48; sed 48=sources row, syl21/start718.06 at :49.
4. WRONG-cite B094_4.txt:141 clock.take cites B094d.md:97; sed 97=## AUDIO header, audio.timing 0.07-4.44 at :99.
5. WRONG-cite B094_4.txt:142 clock.exit-edge cites B094d.md:101; sed 101=audio.pulses, audio.neighbours/exit numbers at :103. (Also gap L146 cites :72 header vs gap.cut :73.)
VERDICT: NO flip done-unreviewed. Done-when literally met (>=3 under CLOCK:19; >=1 GAPS closed/opened with src: gap.clock x3) BUT cites wrong 5/5 sampled (>1/5), same drift as prior ok1/wrong4.
EXACT FIX: renumber every self-cite in all 3 patches 15>16, 19>20, 48>49, 97>99, 101>103, 72>73 (or dedupe to one patch with corrected cites), then re-review/flip. No other content change needed.
