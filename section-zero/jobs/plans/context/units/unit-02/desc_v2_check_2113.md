# Unit 2 desc_v2 check — CTXREV-2113, row 9608 (UPDF-CTX-2113), 2026-12-12 21:15 EST

Scope: desc_v2.json (26 panels) vs TRANSCRIPT_v1.md (LOCKED 19:19, header :1), sentence-for-sentence.
No PDF rebuilt, no scene JSON/assets touched. Recompute: `python3 plans/context/transcript_check.py plans/context/units/unit-02`
→ `28 sentences, 26 panels, 0 defects`, exit 0 (re-run this check).

## Sentence-for-sentence (28/28 present, in order, exact wording)
P1 is the declared hinge-in "Let's try the simplest thing." (TRANSCRIPT_v1.md:2; desc_v2 P1 note
"hinge-in (Unit 1 last line)"), not a Unit-2 sentence. 25 Unit-2 panels carry 28 sentences because
P8, P11 and P15 each carry 2 sentences (balloon_text splits P11/P15 into 2 balloons; P8 is one
balloon). Balloon concatenation equals panel text on 26/26 panels; max 2 balloons/panel.

| # | beat | source | panel (screen t0–t1) | sentence |
|---|---|---|---|---|
| 1 | B009 | TRANSCRIPT_v1.md:5 | P2 (40.752–41.932) | One number for every word. |
| 2 | B009 | TRANSCRIPT_v1.md:5 | P3 (42.232–45.412) | Say canoe is two, yacht is four, and galleon is eight. |
| 3 | B010 | TRANSCRIPT_v1.md:6 | P4 (46.057–50.557) | Give the computer a four and this list, and it can look up the word yacht. |
| 4 | B011 | TRANSCRIPT_v1.md:7 | P5 (50.987–53.067) | So one number can serve as a name tag. |
| 5 | B012 | TRANSCRIPT_v1.md:8 | P6 (54.178–55.898) | But suppose you only had the numbers. |
| 6 | B012 | TRANSCRIPT_v1.md:8 | P7 (56.698–58.758) | What could they tell you about the meanings of the words? |
| 7 | B013 | TRANSCRIPT_v1.md:9 | P8 (60.078–62.818) | Look at four and eight. |
| 8 | B013 | TRANSCRIPT_v1.md:9 | P8 (60.078–62.818) | Eight is twice four. |
| 9 | B013 | TRANSCRIPT_v1.md:9 | P9 (63.398–65.918) | Was there anything in the word galleon that meant twice a yacht? |
| 10 | B014 | TRANSCRIPT_v1.md:10 | P10 (66.945–68.785) | Watch what happens if we trade two labels. |
| 11 | B014 | TRANSCRIPT_v1.md:10 | P11 (70.385–73.825) | Now a canoe is twice a yacht. |
| 12 | B014 | TRANSCRIPT_v1.md:10 | P11 (70.385–73.825) | Did we just discover something about canoes? |
| 13 | B015 | TRANSCRIPT_v1.md:11 | P12 (75.037–78.217) | We could give anything twice yacht's number by putting its name over eight. |
| 14 | B015 | TRANSCRIPT_v1.md:11 | P13 (78.557–80.757) | That "twice" belongs to the numbers, not to the words. |
| 15 | B015 | TRANSCRIPT_v1.md:11 | P14 (81.0–83.4) | The arithmetic relationship was there before we put a single word on the line. |
| 16 | B016 | TRANSCRIPT_v1.md:12 | P15 (83.612–88.372) | Maybe we could choose the numbers more carefully. |
| 17 | B016 | TRANSCRIPT_v1.md:12 | P15 (83.612–88.372) | Suppose we put these three vessels in order by size. |
| 18 | B016 | TRANSCRIPT_v1.md:12 | P16 (89.072–90.672) | Now farther right means larger. |
| 19 | B017 | TRANSCRIPT_v1.md:13 | P17 (91.812–94.472) | But a galleon also brings to mind an earlier era. |
| 20 | B017 | TRANSCRIPT_v1.md:13 | P18 (95.152–97.552) | Where on this size line could you move it to show that? |
| 21 | B018 | TRANSCRIPT_v1.md:14 | P19 (99.078–101.478) | Move it left and the size number gets smaller. |
| 22 | B018 | TRANSCRIPT_v1.md:14 | P20 (102.178–103.698) | Move it right and it gets larger. |
| 23 | B018 | TRANSCRIPT_v1.md:14 | P21 (104.338–106.338) | Both moves change what we're saying about size. |
| 24 | B019 | TRANSCRIPT_v1.md:15 | P22 (106.812–108.812) | So one number can identify a word. |
| 25 | B019 | TRANSCRIPT_v1.md:15 | P23 (109.552–113.872) | And if we assign the numbers by size, their order can express one aspect of meaning. |
| 26 | B020 | TRANSCRIPT_v1.md:16 | P24 (114.745–117.185) | We want to build a map of meaning for all words. |
| 27 | B020 | TRANSCRIPT_v1.md:16 | P25 (117.925–121.225) | What could we add to represent the galleon's size and era independently? |
| 28 | B021s1 | TRANSCRIPT_v1.md:17 | P26 (123.775–124.775) | You guessed it right. |

## B019 previously dropped sentence — FIXED, now P23 whole
The sentence dropped by the 19:33 desc_v1 edit (plans/hq/LESSONS.md:3899-3902) and split across
old P23/P24 in CLOCK_TABLE.md is now carried whole by desc_v2 **P23**: "And if we assign the
numbers by size, their order can express one aspect of meaning." (TRANSCRIPT_v1.md:15), t
109.552–113.872, frame p22.jpg @114.0, 2 balloons split at the comma, clock "ASR word times
(16/16 words matched, clip recap-voice-19)". P22 carries sentence 1 alone (106.812–108.812,
p21a.jpg @108.0). No continuation "--" marks remain.

## Panel times: monotonic, non-overlapping
t0 strictly increases P1→P26; every t1 < next t0 (0 overlaps; smallest gap P14→P15 = 0.212 s,
largest P25→P26 = 2.55 s). Every panel sits inside its beat's screen clip window (desc_v2
beats{}) except two known, declared cases: P14 slot 81.0–83.4 lies after beats.B015 t1 80.986
(restored line not yet recorded, audio_owed row 8954, P14 clock "slot only"); P21 t1 106.338
exceeds beats.B018 t1 106.313 by 0.025 s (ASR last-word end vs clip end; next panel starts
106.812, so no overlap — cosmetic, builder may clamp).

## moves / keepout (L-371, plans/hq/LESSONS.md:4210-4216)
moves empty: **0/26** (every panel states what moves/holds). keepout empty: **10/26** —
panels P3, P4, P5, P6, P7, P8, P9, P14, P15, P16. Per L-371 the gate counts a desc file with ANY panel
missing moves/keepout, so desc_v2 still counts as 1 unit_desc_empty_moves file until those
10 keepouts are filled or explicitly declared balloon-safe. This is the one open
visual-layer defect in desc_v2; text/times are clean.

## Clock evidence vs CLOCK_TABLE.md
CLOCK_TABLE.md (groundtruth/, row 9166) was built on desc_v1 word-proportional splits; desc_v2
replaces splits with ASR word times (panel clock fields; asr_log 25 entries, P14 slot-only).
Beat clip windows in desc_v2 beats{} match CLOCK_TABLE screen-clip column exactly (e.g. B009
38.212–45.605, B019 106.812–114.312, B021 123.775–131.365), so the film=cut+2.145 mapping and
per-beat offsets stand unchanged; only in-clip panel splits moved (t0_wordprop/t1_wordprop kept
per panel for diffing). ASR match: full on 22 panels; partial P4 15/16, P12 12/13, P25 11/12
(clock fields) — wording still exact vs transcript, so these are ASR misses, not text defects.
Frame position: frame_t inside panel speech window on 17/26; after t1 on 9/26
(P2, P6, P7, P9, P10, P19, P23, P25, P26), each still inside its beat clip and in the inter-panel gap
except P2 (frame 42.5 lands inside P3 speech 42.232–45.412 — the one frame that shows the next
line's picture; CLOCK_TABLE already flagged P2 +0.77). asr_log "IN" means in beat clip, not in
panel speech window — builder should not read it as panel-moment proof for those 9.

## Unit 4 readiness (TRANSCRIPT_LOCKED.md vs unit-04.json) — mismatches only
None. Locked beats B036 s2, B037–B048 (TRANSCRIPT_LOCKED.md:9-21) = unit-04.json beats[]
[B036s2, B037…B048], beat_count 13, boundary B036 s2→B048 hinge, transcript_status LOCKED
21:03, transcript_file TRANSCRIPT_LOCKED.md — all agree. (No desc/PDF yet in unit-04/ — absence,
not a mismatch; transcript-first order per Hadi.)

## Curiosity (weakest Unit-2 beat touched: B012)
P6/P7 are one still picture held 54.178–58.758 (P7 moves: "Same still picture as P6… pixel-
identical") while the meaning question is asked — the unit's longest static hold, and the
question it plants is the one B013–B015 answer. PROPOSED row added to plans/context/B012.md
(proposed.bare_numbers_question_pulse, ARC-2): one soft pulse travelling 2→4→8 under "What
could they tell you" so the bare numbers visibly fail to answer, instead of a frozen tray.
Source: desc_v2.json P6/P7 moves+times; plans/context/HADI_ARC_20261211-1635.md:25 (ARC-2, 1D, ?–B020).

## Verdict
desc_v2 text/clock layer: PASS (28/28 sentences exact, B019 restored whole at P23, times
monotonic non-overlapping, ASR splits supersede word-proportional). Open defects for builder:
(1) keepout empty 10/26 (L-371 gate still counts the file); (2) P2 frame 42.5 inside P3's
line; (3) P14 audio still owed (row 8954, declared); (4) P21 t1 0.025 s past clip end (cosmetic).
