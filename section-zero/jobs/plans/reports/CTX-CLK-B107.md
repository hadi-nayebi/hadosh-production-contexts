# CTX-CLK-B107 main0405 review 2026-12-13 04:20 EST
STATS claimed=1 flipped=0 gaps_closed=0 json_writes=0 status=pending
CLAIMS see worker verdict below (unique claims, duplicates, producer-report stated per r-248)

# w1980 row1980 CTX-CLK-B107 B107 review (local only)
## STATS
- src: r1980.txt 23 lines; B107.txt 335 lines. Done-when r1980.txt:19: >=3 'pass: CTX-CLK-B107' rows under ## CLOCK + >=1 GAPS line closed/opened with src.
- pass:CTX-CLK-B107 total=13 (B107.txt:140-144 =5, :182-189 =8); under ## CLOCK (B107.txt:14-16)=0 (only :15 pass:CTX-CLK-B051-B109). All 13 sit under ## REVIEW heading B107.txt:136 (subheads :139,:181), before next ## at :195. FAIL placement.
- ## GAPS B107.txt:120-122: 1 line (:122, ARC stay-inside, src hadi-chat 2026-12-11 16:35, CLOSED GAPCLOSE-B107-1240) — not a CLK gap. CLK gap rows :144 gap_opened / :189 gap_open are outside ## GAPS, both later stamped CLOSED GAPCLOSE-CTXREV-1517 as duplicates of :38.
- Producer report? No separate report: r1980.txt:7 status pending, :11 report blank; :21 gaps_closed=0, :23 sourced_bullets=8 gaps_closed=0 pending-redo. Matches B107.txt:192 sourced=8 gaps_closed=0 gaps_opened=0 (rows :182-189). Earlier patch :140-145 CLOSE_LINE 0+gap opened conflicts with gaps_opened=0.
- Duplicates: semantic dup >=4 — :183 end-agreement restates :140; :188 film-offset restates :143 tail; :189 gap_open restates :144/:38 (self-labelled duplicate); :189 spec/lead-in restates :142/:143. 13 rows !=13 unique facts.
## CLAIMS (5 unique, exact lines)
1. OK B107.txt:140 voice 729.97-734.12=4.15, AUD end 734.16 diff 0.04 — cites :15 (729.97-734.12), :47 (start 729.97), :53 (end 734.16) all exact.
2. OK B107.txt:141 lead-in 729.97-727.633=2.337, voice-end beat 6.527, cut 8.400, tail 1.873 — cites :33 (727.633), :47, :53, :76 (727.633-736.033) exact; arithmetic exact.
3. OK B107.txt:142 spec 735.600-744.000 vs cut 727.633-736.033, both offsets 7.967 uniform — cites :38 (12:15.600-12:24.000 vs 12:07.633), :76, :92 (736.03) exact.
4. OK B107.txt:184 pause 730.77-731.85=1.08 @-35dB, 730.78-731.85=1.07 @-40dB, 0.01 shift — cite :49 exact verbatim values.
5. OK B107.txt:188 film/film-cut offset undefined not zero, not in live video — cite :19 'Not in the live video' exact (also :143).
- sampled 5/5 ok, wrong=0; unverified externally (not in src): CLOCK.md:168-170 values at :182,:185-187.
## VERDICT
- Flip to done/done-unreviewed? NO. Claims sound but done-when unmet: 0/>=3 rows under ## CLOCK and no CLK GAPS line under ## GAPS; producer itself gaps_closed=0/gaps_opened=0, status pending.
- Exact fix: move/copy >=3 existing rows (e.g. :140,:141,:142) under ## CLOCK B107.txt:14 (dedupe :183/:188/:189, do not add duplicates), add/move 1 CLK gap line under ## GAPS :120 with src (e.g. :144 with src B107.md:15+:38, noting GAPCLOSE-CTXREV-1517 closure), set producer counts gaps_opened/closed consistently + report path; then re-review.
