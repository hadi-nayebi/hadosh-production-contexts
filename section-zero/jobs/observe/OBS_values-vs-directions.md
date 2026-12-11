# OBS — Values vs directions (job J0007, OBSERVE, agent 4674eaa5)
Instruction: Hadi 2026-12-10 22:21 EST (idea), confirmed 22:51 EST ("Yes, that's it — start the observe job"). Read-only on the video. Source scene: live v19 `9c49d79` (root + fragments b011-015 … b031-035).
Downstream: PLAN jobs listed in §7. → PLN-values-vs-directions (J0011, https://drive.google.com/file/d/1I3-Sejk3o0et9Pdx7ORdueijjali1Ojj/view). Story-leading part = the new wording → goes to Hadi only as voice takes to ear-check (DON'T MAKE HADI THE BOTTLENECK). Placement, timing and visuals are standard choices for PLAN.

## 0. The idea (Hadi, 22:21, his words)
"there's something about the relation between the numbers that makes it hard to connect it to meaning and words, but adding another number we don't deal with values anymore we deal with direction."
Confirmed reading: one number = a VALUE, and values carry arithmetic (bigger, twice, difference) that belongs to the numbers, not the words. Two numbers = an arrow; words are alike when they point the same way. The video never says this out loud.

## 1. Evidence (what the build says today)
| Beat | Time (s) | Narration (v19, exact) | What it does for this idea |
|---|---|---|---|
| B012 | 54.28–59.51 | "But suppose you only had the numbers. What could they tell you about the meanings of the words?" | asks the question |
| B013 | 59.51–66.81 | "Look at four and eight. Eight is twice four. Was there anything in the word galleon that meant twice a yacht?" | shows a value relationship (brass rule 0–4 → 0–8) |
| B014 | 66.81–74.95 | "…Now a canoe is twice a yacht. Did we just discover something about canoes?" | relationship survives a label swap |
| B015 | 74.95–83.41 | "We could give anything twice yacht's number by putting its name over eight. **The arithmetic relationship was there before we put a single word on the line.**" | closest thing to the plant — implicit, never says *so values can't carry meaning* |
| B016–019 | 83.41–114.61 | order by size … "their order can express one aspect of meaning" | values partly rescued (order works for ONE aspect) |
| B020 | 114.61–123.58 | "…represent the galleon's size and era independently?" | need for a second number |
| B021 | 123.58–131.51 | "…With two numbers, we can now place every word at a point on a plane." | a point, not yet a direction |
| B023 | 139.25–146.75 | "Let's use the space above the line for boats whose designs go back a long way…" | second **axis** (title says "direction" but no arrow yet) |
| **B027** | 167.21–171.85 (voice 167.95–171.215) | "Now draw an arrow from the center to each boat." | **first arrows on the tray** (correction to the brief: not B023–024) |
| B029 | 178.91–188.25 | "They point almost the same way. … Its arrow points a different way." | first comparison by direction |
| B030 | 188.25–195.88 (take-30 188.515–194.835) | "With one number we could compare size. With directions we can see when words are alike in more than one way." | first explicit statement — 5:00 min of story after the problem was shown |
| B032 | 198.65–209.88 | "…Their direction gave us a clue to their meaning. … Yet both are boats." | uses directions |

Hadi's own Doc comments that point at this (read-only, Doc 1R4kEHMT…):
- **#13 on B030** ("On this map, similar directions give us a clue…"): "this is a good place to secure the notion of directions, better than single numbers, they are more robust to work with language… Words and direction have underlying similarities that is why it is the best format for a computer to represent words as directions"; reply: "Also starts to allow us to add more words and start to play with the mental model."
- **#19** (ledger: B027/B049): "Word is better [than arrow/boat], we want to establish the connection between word and direction" — ledger queued a B027 take "draw an arrow … to each word".
- ChatGPT's cut has the same narration for B011–035 (our build reproduces it), so this gap is inherited, not new.

Voice gaps are tight (0.3–0.7 s between lines), so any *added* sentence means retiming everything after it; a *replaced* sentence of similar length does not.

## 2. Mathematical honesty (constraints on wording)
- True: language models compare word vectors mainly by **direction** (cosine similarity is the standard measure: Mikolov et al. 2013; Pennington et al. 2014 GloVe). Vector length still exists and carries something (e.g. word frequency, Schakel & Wilson 2015), so never say "values don't matter" or "length means nothing".
- True: the 2D coordinates here are still values (size, history). What changes is what we *read*: not one amount and its arithmetic, but where the pair points.
- True: B015's point — ratios like "twice" are properties of the numbers, not of the words. But B019 says order *can* express one aspect, so line 1 must target the **arithmetic** (twice, half), not "numbers are useless".
- Avoid: "we don't deal with values anymore" (literally false); "the same direction = the same meaning" (B032 canoe vs hovercraft disproves it in 2D — "Yet both are boats", which is what sets up the third number).
- Safe formulas: "two numbers make an arrow, and an arrow has a direction"; "compare directions, not amounts"; "the numbers brought relationships the words never had, like twice".

## 3. Placement options
| Option | Plant | Payoff | Reminder | Retime | New takes |
|---|---|---|---|---|---|
| **A (recommended)** | replace B015 sentence 2 | extend B027 (first arrows) | rewrite B030 | one insert ≈ +1.5–2.5 s at ~171.3 s (after B027 line) | 3 |
| B (zero retime) | replace B015 sentence 2 | — | rewrite B030 as payoff | none | 2 |
| C | add a sentence after B015 | after "They point almost the same way" (B029) | B030 unchanged | two inserts (~+3 s at 83.0 s, ~+3 s at 180.5 s) | 2 |

**Recommendation: A.** It follows Hadi's shape (plant → payoff at first arrows → reminder) with the least retiming: B015 and B030 are like-for-like length swaps; only B027 grows. B027's new take also carries Hadi's #19 fix ("…to each word"), so one take closes two items. C retimes through the B016–020 run that is executing now (bad interaction) and leaves B030 saying "compare size" after the payoff. B is the fallback if the insert tooling (§5) isn't ready — it loses "payoff when arrows first appear".

## 4. Draft lines (wording decided by the pipeline by teaching standards: short, concrete, one idea per sentence, Mayer coherence; final words reach Hadi only as takes to ear-check)
Speech rate measured from the takes: B027 9 words / 3.27 s, B030 21 words / 6.32 s → ~2.8–3.3 words/s.

**L1 — B015, replaces "The arithmetic relationship was there before we put a single word on the line." (14 words, ~4.3 s)**
- L1a (recommended, 13 words): "The numbers brought their own relationships, like twice. The words never had them."
- L1b (14 words): "Twice belongs to the numbers, not the words. Values bring arithmetic the words never had."

**L2 — B027, replaces "Now draw an arrow from the center to each boat." (9 words, 3.27 s)**
- L2a (recommended, 13 words, ~4.6 s, +~1.4 s): "Now draw an arrow from the center to each word. Two numbers make a direction."
- L2b (15 words, ~5.3 s, +~2.0 s): "Now draw an arrow from the center to each word. We stop reading amounts and read directions."

**L3 — B030, replaces "With one number we could compare size. With directions we can see when words are alike in more than one way." (21 words, 6.32 s)**
- L3a (recommended, 19 words): "One number compares amounts. Two numbers give directions, and show when words are alike in more than one way."
- L3b (21 words): "With one number, all we had was amounts. With directions, we can see when words are alike in more than one way."

Why these: each keeps the concrete anchor already on screen (twice on the brass rule; arrows; canoe/kayak), names one idea, and avoids the false absolutes in §2. L3 directly answers Hadi's comment #13.

## 5. Visual carrier per line (existing layers; no new assets needed)
- **L1 (B015)**: the brass rule already glints 0–4 then 4–8 in B015 ("the brass rule glints 0-4 and 4-8"). Retime: 4–8 span pulse peaks on "TWICE" (pulse rule: −20 ms before stressed onset); the vessel cards clearing lands under "The words never had them" so the bare relationship stays while the words leave — the picture says it. B015 "anything" entrance/landing untouched (Hadi keep-as-is 20:12).
- **L2 (B027)**: arrows draw on "draw an arrow…to each word" as now; in the inserted ~1.5 s the three arrowheads hold still and one soft pulse runs along the galleon arrow's shaft on "di-REC-tion" (after drawing finishes — pulse rule forbids pulses on moving/entering objects). Optional standard choice for PLAN: the numeric tag `[8, −5]` (exists since B021) fades as the arrow is named, i.e. amounts give way to the direction.
- **L3 (B030)**: existing kayak/canoe point pulses + dashed ring; retime the first pulse to "DI-rections" and the ring to "alike". "One number compares amounts" can briefly dim the size axis label to the reading strength used elsewhere — only if ≥4.5:1 holds (it is 5.5:1 at full strength; PLAN measures).

## 6. Downstream effects
- **Retime (option A)**: insert Δ ≈ +1.4 s (L2a) after 171.215 s. Every time key after that in b026-030…b106-107 fragments and root (score-5..7 clips, grade, cameras, signals, cues, captions) shifts by Δ. No generic "insert time" tool exists yet (no teaching clock in b021-035 fragments). → TOOL job: `tools/time_insert.py --at T --delta Δ` across root + fragments, validator 0/0/0, identity proof that everything before T is pixel/sample-identical and everything after equals the old render shifted by Δ.
- **Music**: score join score-4→5 sits at 169.545–170.545 s, right before the insert. The continuous-music job (all joins 30.3/72.9/121.5/169.5/191.6/212.2 s) should place the insert on a bar line; do the insert after or inside that job, not before (avoid editing the joins twice).
- **B015**: L1 is ±0.3 s of the old sentence → no retime; retime the two brass-rule glints/pulses to new syllables. B013–015 "twice" unfold and "anything" landing unchanged.
- **B021** "a point on a plane" stays (arrows come at B027). Optional standard tweak, no new take: none.
- **B030** like-for-like length; pulses retimed.
- **B032** "Their direction gave us a clue…" now reads as a callback — consistent.
- **Captions/transcript**: Doc transcript text and `written.narration` fields for B015/B027/B030 update (Doc edits only with Hadi's approval of the takes; comments #13/#19 resolved only after Hadi approves).
- **Pulses** in B021–035 are already being retimed by the pulse job (DEFECTS_B001-035 #1) — L2/L3 pulses must be authored by that same rule, after forced alignment of the new takes.

### Interactions with running work
- **B016–020 pipeline (8565e53a)**: no file overlap — L1 lives in fragment b011-015; option A's insert is after 171 s. Option C would collide (avoid).
- **B021–035 plans (planning coordinator 42e986f8)**: B026–030 plan v2 times would shift by Δ after the insert. Sequence: B026–030 FIX jobs merge first → insert job (root lock) → L2/L3 placement. Or the insert goes in first and B026–030 plan times are re-based by the tool (tool shifts plans' numbers too if they reference absolute times — PLAN to choose; standard is "one owner of the root at a time").
- **Ending (B087+)**: L2/L3 language ("direction", "amounts") matches Option B's name-tag/directions wording if Hadi picks it; no conflict.

## 7. Voice-take request draft (HQ.json message text — NOT posted; Ravi posts it after PLAN fixes wording)
```
from: Muse (Ravi)  to: Codex   id: m-muse-006 (suggested)
subject: Section Zero — 3 new narration takes in Hadi's cloned voice (values vs directions)
Same recipe as m-muse-002/003 (fal-ai/chatterbox, approved reference, 48 kHz 24-bit mono, clean silence head/tail, no effects, no music). Please deliver to Drive Hadosh Studio - Muse/Section Zero/working/, one file per line, plus 2 alternates each if cheap.
1. B015-02: "The numbers brought their own relationships, like twice. The words never had them."
   (replaces "The arithmetic relationship was there before we put a single word on the line." — keep pace close to B015-01, target ≤4.5 s)
2. B027: "Now draw an arrow from the center to each word. Two numbers make a direction."
   (also closes Doc comment #19 "word is better"; target ≤4.8 s)
3. B030: "One number compares amounts. Two numbers give directions, and show when words are alike in more than one way."
   (target ≤6.5 s, stress on "amounts" and "directions")
```

## 8. Observations for PLAN (each with before/after effectiveness measures)
1. **PLAN-VD-1 (story wording, JSON-1 + AUD-V): B015 sentence 2 → L1.** Before: no sentence states that value arithmetic doesn't belong to words (count of explicit statements B012–020 = 0). After: 1 explicit line; L1 duration within ±0.5 s of old (no retime); brass-rule 4–8 pulse peak −40…0 ms before "TWICE" stressed onset (forced-aligned, waveform-checked).
2. **PLAN-VD-2 (TOOL): generic time-insert tool** (`tools/`, not player). Before: inserting 1 s needs hand-editing hundreds of keys across 22 fragments. After: one command; validator 0/0/0; ≥40 frames before T pixel-identical; frames after T identical to old render at t−Δ; audio before T sample-identical.
3. **PLAN-VD-3 (JSON-M + AUD-V): B027 → L2 with insert Δ at ~171.3 s, on a bar line** (coordinate with continuous-music job). Before: first arrows appear with no word "direction" until B030 (gap 188.5−168.0 ≈ 20.5 s). After: "direction" spoken within 3 s of the first arrowheads landing; 1 shaft pulse after drawing completes (pulse rule); no voice overlap; mix −14 ±0.5 LUFS, TP ≤ −1 dBTP; music join inaudible (no jump at insert, checked by waveform continuity).
4. **PLAN-VD-4 (JSON-1/JSON-P + AUD-V): B030 → L3.** Before: B030 says "compare size" (repeats one-number idea without naming amounts vs directions). After: line names both "amounts" and "directions"; take within +0.3 s of 6.32 s slot or re-time inside B030 only; kayak/canoe pulses on the new stressed syllables; axis labels ≥4.5:1 every frame.
5. **PLAN-VD-5 (HQ request)**: post §7 after wording is fixed by PLAN; track reply; on delivery AUD-V checks (48 kHz, silence ends, transcript match, no ghost words).
6. **Hadi touchpoint (only one)**: send the three takes as a short ear-check clip (review proxy B015, B027, B030 with captions) — not a wording question.
Order: VD-5 (request, long lead) and VD-2 (tool) start now in parallel; VD-1/VD-4 when takes arrive (no retime); VD-3 after VD-2 passes and with the music job.

## 9. Blind-spot check
- Did not watch ChatGPT's cut frames for B015/B027/B030 this run (narration identical to our build, visuals already audited in DEFECTS_B001-035 and OBS_motion-meaning); no renders made.
- Speech durations of new lines are estimates from measured words/s of neighbouring takes, not measurements; real takes may run longer → Δ may grow (L2b ≈ +2.0 s).
- Did not check whether captions/review overlay timing need any change beyond the shift.
- Only Doc comments mentioning direction/values were read (filtered), not all 33.
- Did not listen to the audio.
