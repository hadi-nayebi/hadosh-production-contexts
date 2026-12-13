# GAPCLOSE-B107-1513 report — row 20174, 2026-12-13 15:21 EST
Run CTXREV-1513-1213 (row 20000). Grep DECIDED/GAPCLOSE in B107.2/B107.3/B107.4 beat files before naming anything owed: 0 hits (L-603/L-604).

## STATS
- gaps_closed=6 gaps_reanchored=3 json_writes=0
- counted gaps before/after (completeness.py --gaps): B107.2 3->1, B107.3 3->1, B107.4 3->1; fm gaps_open fixed 3->1 in all three via --fix-fm
- closed: gap-voice + gap-staging-window x3; open: gap-picture x3, re-anchored to minted pending rows 20395 (B107.2, dl17:00), 20435 (B107.3, dl17:15), 20475 (B107.4, dl17:30) EST 2026-12-13, each with fm target_file + claim_path

## CLAIMS
- Voice landed: Unit 14 staged audio+caption on black, narration byte-exact vs locked transcript 11/11 (plans/context/reports/TX-U14-LOCK.md:4); ASR MATCH B107.2/B107.3/B107.4 (polish/work/12840/asr5.out:3/:4/:5); pace 5.092/5.341/4.976 syl/s in 4.8-5.4 band (polish/work/12840/pace.json); audio layer live whole film v97 commit 12f52f4b 20:14.9 B001-B107.4 at 2026-12-13 ~15:10 EST, unit compartments, pauses as JSON values, one music bed (parent CTXREV-1513 fact; no local file yet carries the v97 line, HQ.json tail ends 15:05).
- Staging windows: B107.2 1189.859295-1192.219545, B107.3 1192.219545-1196.553712, B107.4 1196.553712-1199.819254 s, pause_after 0.20 JSON (polish/work/12840/plan.json:11-13 start, :24-26 end; plans/context/reports/TX-U14-LOCK.md:4). Live pause values may shift absolute windows; the staging clock now exists.
- Picture not closed: live v97 is audio+caption on black for these beats, no built frames; gap-picture kept OPEN NEEDS-SOURCE x3 with new live owner rows + staggered dl above (no existing live picture owner: row 18468 ASSET-U14-GLOWING-TRAY is waiting-context, stamp-gated, B107.4 only).
- Check: completeness.py --gaps B107.2 B107.3 B107.4 = 1/1/1 (gap-picture only), by 2026-12-13 17:30 EST.
