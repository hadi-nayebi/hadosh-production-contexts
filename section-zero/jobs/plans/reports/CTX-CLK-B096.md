# CTX-CLK-B096 main0405 review 2026-12-13 04:20 EST
STATS claimed=1 flipped=0 gaps_closed=0 json_writes=0 status=pending
CLAIMS see worker verdict below (unique claims, duplicates, producer-report stated per r-248)

# w1973 — row 1973 CTX-CLK-B096 / B096 review (local only)

## STATS
- Sources: `src/r1973.txt` 25 lines; `src/B096.txt` 259 lines.
- Done-when (r1973.txt:19): `grep -c 'pass: CTX-CLK-B096'` ≥3 under `## CLOCK` + ≥1 GAPS line closed/opened with src.
- Total `pass: CTX-CLK-B096` rows in B096.txt: **17**.
- Section counts: top `## CLOCK (CTX-CLK-B051-B109)` B096.txt:14 = **0** such rows (only CTX-CLK-B051-B109 at :15); `### CTX-CLK-B096 clock pass` :79 = **5** (:80-84); `### CTX-CLK-B096 row 1973 clock redo` :88 = **5** (:89-93); canonical `## CLOCK` :100 = **6** (:101-106); `## GAPS` :108 = **1** CTX-CLK-B096 row (:110, plus CTX-C-B096 at :109).
- GAPS criterion: **met** — B096.txt:110 film/offset gap opened with `src: plans/context/B096.md:19`, later stamped CLOSED by GAPCLOSE-B096-1235 citing `plans/context/CLOCK.md:162`. Also clock_gap_opened at :84 and :93.
- Duplicates: three restated blocks (:80-84, :89-93, :101-106+:110). Exact-name duplicates ×2 each: clock_voice, clock_rms_check, clock_neighbours, clock_window_delta, clock_gap_opened; :80-84 are earlier variants of voice/gap. Only the :100-110 block is needed for done-when.
- Producer report: **none referenced** — r1973.txt:7 status `pending`, :10 `report:` blank; producer notes only at r1973.txt:21, :23, :25, all `gaps_closed=0`, last counts at B096.txt:114 `sourced=6 gaps_closed=0 plan_ready=no json_writes=0`.
- Caveat: external `CLOCK.md:94/161/162/163` was not in the two files supplied, so claims below are verified for exact B096 line, internal agreement and arithmetic, not against CLOCK.md itself. Objective's −40 dB cross-check is explicitly missing (B096.txt:102) and film start/end is n/a-closed, not measured (:110).

## CLAIMS (5 unique, exact lines)
1. B096.txt:101 clock_voice 636.14–641.84, duration 641.84−636.14=5.70 s — arithmetic OK; agrees with top clock B096.txt:15 (636.14–641.84). PASS.
2. B096.txt:102 clock_rms_check RMS onset 636.27 = +0.13 vs ASR, offset 641.81 = −0.03; 0.13 ≤ 0.25 so ASR stands; no −40 dB value given — arithmetic OK, −40 cross-check openly unfilled. PASS with caveat.
3. B096.txt:104 clock_neighbours silence 636.14−634.70=1.44 s after B095, 643.86−641.84=2.02 s before B097, no overlap — arithmetic OK. PASS.
4. B096.txt:105 clock_window_delta final_clock #94 start 632.933, Δ 632.933−636.14=−3.207≈−3.21 s, informational, no cut_times row — arithmetic OK; agrees B096.txt:15. PASS.
5. B096.txt:110 GAPS film start/end + film−cut offset uncomputable, B096 not in live video — agrees B096.txt:19 "Not in the live video"; src present; subsequently CLOSED as n/a by GAPCLOSE-B096-1235 on same line. PASS.
- Wrong: 0/5 on internal/arithmetic check; 1 caveat (−40 dB missing, external CLOCK.md unverified from supplied files).

## VERDICT
- **Flip: YES** — pending → done-unreviewed on the stated done-when: 6 ≥3 rows under `## CLOCK` (B096.txt:101-106) and 1 sourced GAPS line opened/closed (B096.txt:110). Not `done` (reviewer ≠ producer; maturity still raw).
- Exact fix before promotion/merge: keep only B096.txt:100-110 as canonical (move :101-106 into top `## CLOCK` at :14), delete/mark-superseded duplicate blocks :79-95, keep single GAPS line :110, add the −40 dB value or an explicit sourced n/a for it, and fill r1973 `report:` + status; do not count the 17 duplicated rows as 17 sourced bullets.
