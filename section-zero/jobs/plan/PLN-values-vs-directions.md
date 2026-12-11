# PLN-values-vs-directions: plant → payoff → reminder (B015, B027, B030)
- stage: PLAN      - job: J0011 (JOBS.md)   - agent: 8f802110   - pending job: P013
- upstream: OBS values-vs-directions (J0007, commit c58a579, Drive https://drive.google.com/file/d/1yOIR-nB-Wb6q1NA0RAHLShwengMPS4Gv/view), option A decided
- downstream: P014 (time-insert tool), P015 (place takes), HQ request m-muse-006 posted in commit [2bd5997](https://github.com/hadi-nayebi/hadosh-production-contexts/commit/2bd599701c89b404ccd169305482805896987fb0) on muse/section-zero-polish (HQ.json only; 75 earlier messages preserved byte-identical, read back)
- Drive: https://drive.google.com/file/d/1I3-Sejk3o0et9Pdx7ORdueijjali1Ojj/view
- stretch/scope: b011-015 + b026-030 (+ root only via P014)   - branch / commit: muse/sz-plans
- started / finished (EST, real clock): 2026-12-10 22:56:19 / see JOBS.md J0011

## 1. Goal and why
Hadi (22:21, confirmed 22:51): with one number each word gets a value, and values bring arithmetic (twice, bigger, difference) that belongs to the numbers, not the words. A second number turns the pair into a direction, and that's what we compare. The video shows the problem (B013–015) but never says it, and only names directions in B030, 21.9 s after the first arrow starts drawing. This plan says it in three places with the least retiming.

## 2. Final wording (decided here; Hadi only ear-checks the takes)
| line | beat | replaces | new text | words |
|---|---|---|---|---|
| L1 plant | B015, sentence 2 | "The arithmetic relationship was there before we put a single word on the line." | **"That twice belongs to the numbers, not to the words."** | 10 |
| L2 payoff | B027, whole line | "Now draw an arrow from the center to each boat." | **"Now draw an arrow from the center to each word. Two numbers make one direction."** | 15 |
| L3 reminder | B030, whole line | "With one number we could compare size. With directions we can see when words are alike in more than one way." | **"One number only gives an amount. Directions show when words are alike in more than one way."** | 17 |

Why these words (STANDARDS §2/§3, two passes):
- **Short and concrete.** L1 names "twice", which is on screen on the brass rule (0–4 then 4–8). That beats the abstract "arithmetic relationship". L2 adds one 5-word sentence. L3 is 4 words shorter than the old line.
- **Mayer coherence and consistent terms.** The vocabulary runs "numbers → direction → amount vs directions": problem, solution, summary. No new jargon.
- **Honest (OBS §2).**
  - L1 targets only "twice", so it doesn't contradict B019, where order expresses one aspect.
  - L2 says two numbers make one direction from the center, which is true. It doesn't say values stop mattering.
  - L3 says directions *show when words are alike*. It doesn't say they *are* the same meaning, so B032 "Yet both are boats" still holds. "Only gives an amount" is true of a single coordinate.
- **Hadi's comments.** Doc #19 asked for "each word" in place of "each boat", and L2 fixes it. Doc #13 asked B030 to secure directions over single numbers, and L3 answers it.
- Rejected:
  - OBS L1a ("relationships… the words never had them") over-claims, since words do have size relationships.
  - L2 with "Two numbers give each word a direction" is +0.4 s longer for the same idea.
  - L3a ("One number compares amounts. Two numbers give directions, and show…") is 19 words and puts two ideas in one sentence.

## 3. Timing slots (measured: word_times.json, Vosk, scene s; running rate of the takes 3.6–3.8 words/s)
| line | speech onset | latest speech end | rule | old speech | est. new speech |
|---|---|---|---|---|---|
| L1 | 79.232 (keeps the 0.66 s gap after "eight." 78.572) | 83.102 = B016 "Maybe" 83.702 − 0.6 | gap ≥ 0.6 s (STANDARDS §2) | 79.232–82.682 (3.45 s) | ~2.8 s ✓ no retime |
| L2 | 168.22 (as now) | none: time is inserted | Δ = max(0, new_end + 1.2 − 172.255), snapped up to the next bar line | 168.22–170.83 | ~4.4 s → end ~172.6 → Δ ≈ 1.6 s |
| L3 | 188.665 (as now) | 195.383 = B031 "Let's" 195.983 − 0.6 | gap ≥ 0.6 s | 188.665–194.665 (6.0 s) | ~5.0 s ✓ no retime |
- **L2 insert point T = 171.90 s.** It must come after the B027 arrows finish (171.80 once P002 lands, from B026–030 v2.1 §5) and before the voice-028 clip starts (171.985), so B028 and everything after it shifts by Δ. The 1.2 s pause after the key idea follows STANDARDS §2 (segmenting and pause naturalness).
- **If a take runs over its slot:** use ChatGPT's alternate takes. Never time-stretch Hadi's voice (STANDARDS §2). If no alternate fits, EXECUTE stops and PLAN revises (r2).

## 4. Carrying layers and pulses (decided by STANDARDS §1/§3)
- **L1:** `matching-brass-span-1`/`-2` (the brass glint over 0–4 and 4–8) are retargeted from cues `arithmetic-arithmetic`/`arithmetic-relation` to new fragment cues `vd-twice-in` and `vd-twice-out`.
  - Opacity reaches 0.76 at the **TWICE** /t/ waveform onset − 0.02 s, and the sweep starts 0.2 s before.
  - The total length stays the same as now (0.93 s).
  - The cards still clear at cue `arithmetic-before` (scene ≈ 80.91). That lands near "not to the words", so the words leave as they're named. Nothing about "anything" changes: Hadi asked at 20:12 to keep its entrance, stay and landing as is.
  - The existing pulse on "over EIGHT" (78.022) stays.
- **L2: no pulse.** "Direction" names all three arrows, so a cue would mean three pulses at once, which the rule forbids. The arrows finish drawing within 1 s of the word (temporal contiguity). The hold during the sentence is the 1.2 s landing pause.
- **L3:**
  - "One number": nothing one-dimensional is on screen, so no pulse.
  - `pair-ellipse` (dashed ring around canoe and kayak) starts 0.2 s before the **DI-rections** onset and reaches full opacity at the **a-LIKE** stressed onset − 0.02 s. It holds, then fades to 0.2 over 0.5 s after "way".
  - This replaces B026–030 v2.1 fix 4's ellipse timing for B030 only. The kayak and canoe ring deletions (v2.1 fix 1) stay.

## 5. Effectiveness metric
| metric | measured by | BEFORE (now) | target AFTER |
|---|---|---|---|
| Explicit statement that the numbers' arithmetic isn't the words' meaning, B012–B020 | narration fields in fragments b011-015 to b016-020 | 0 | 1 (L1) |
| First arrow starts drawing → first spoken "direction" | arrow-galleon draw start vs first "direction" word time | 169.63 → 191.545 = **21.9 s** | ≤ 3.5 s (in B027) |
| One line that contrasts amount and direction | narration | 0 | 1 (L3) |
| Glint peak vs "twice" onset | waveform onset vs the JSON opacity key | glint now sits on "arithmetic relationship" | −40…0 ms |
| Ellipse full vs "alike" onset | JSON key vs waveform | full on "directions we can see" | −40…0 ms |
| Keys changed outside B015 sentence 2, B027 and B030 (except the Δ shift) | json diff after shifting by Δ | — | 0 |

## 6. Execution list
| step | category | owns | exact change | depends on | playbook | verify by |
|---|---|---|---|---|---|---|
| 1 | HQ | HQ.json | voice-take request m-muse-006 (done by this PLAN job) | — | — | V0 |
| 2 | AUD-V | assets/voice/lines/ | Ingest the 3 takes. Check 48 kHz / 24-bit / mono, ≥ 50 ms silence at head and tail, transcript exact (Vosk), no ghost words, LUFS measured. Save as `assets/voice/lines/B015-02_twice.wav`, `B027_draw-an-arrow-v2.wav`, `B030_one-number-v2.wav`, each with sha256 and provenance (fal-ai/chatterbox via Codex, m-muse-006) | takes delivered | AUD-V | V1 |
| 3 | JSON-1 + AUD-V | fragment b011-015 | `voice-15`: end the clip at the silence midpoint between 78.572 and 79.232 (≥ 50 ms after the last energy), fadeOut 0.02 linear. Add clip `voice-15b` (asset B015-02_twice) placed so its speech onset = 79.232, with gain matched to voice-15's integrated LUFS. Update B015 `written.narration` sentence 2 and the `audio.clips` list | 2 | JSON-1, AUD-V | V2, V3 |
| 4 | JSON-P | fragment b011-015 | Add cues `vd-twice-in` = onset(TWICE /t/) − 0.20 and `vd-twice-out` = in + 0.93, in the same clock as the existing B011–015 cues: derive the offset from the group `time`, not from estimates. Repoint `matching-brass-span-1`/`-2` `time` and track keys: in+0.0 = 0, at onset−0.02 = 0.76, at out−0.15 = 0.76, at out = 0. Same sweep endpoints. Delete root cues `arithmetic-arithmetic`/`arithmetic-relation` only if no other user (checked: none), under a root lock, or leave them for P014's single root owner | 3 | JSON-P | V4 |
| 5 | JSON-1 + AUD-V | fragment b026-030 | `take-30` → asset B030_one-number-v2, placed so speech onset = 188.665. Gain to −21.3 LUFS integrated (matches B028/B029, B026–030 v2.1 fix 9). Update B030 `written.narration` | 2, P002 merged | JSON-1, AUD-V | V2, V3 |
| 6 | JSON-P | fragment b026-030 | `pair-ellipse` opacity keys as in §4 (L3), from waveform onsets of "Directions" and "alike" in the placed take. Times in the fragment's group clock (scene − 2.133: check against the group `time`) | 5 | JSON-P | V4 |
| 7 | TOOL | tools + root + fragments ≥ b026-030 | P014: `time_insert --at 171.90 --delta Δ`, with Δ from §3 measured on the placed take and snapped up to a bar line together with P005 | P014 PASS, P002 merged, P005 bar grid | P014 doc | V5 |
| 8 | JSON-1 + AUD-V | fragment b026-030 | `voice-027` → asset B027_draw-an-arrow-v2, speech onset 168.22, gain matched to B026/B028. Update B027 `written.narration` ("…to each word. Two numbers make one direction.") | 2, 7 | JSON-1, AUD-V | V2, V3 |
| 9 | ASSET-REMOVE | root/fragment asset lists | Remove now-unused `line-b027` and `take-30` from the lists, plus the arithmetic voice-15 asset entry if it's still used by voice-15 (keep it then) | 3, 5, 8 | ASSET-REMOVE | V6 |
| 10 | RND-R | — | review proxy B015 (74–84 s), B027 (166–176 s + Δ), B030 (187–197 s + Δ), captions on: Drive review-clips, for Hadi's ear check | 3–8 | RND-R | V7 |
Rows 3–4 (b011-015) run as soon as the takes arrive. Rows 5–6 wait for P002 to merge (same fragment). Rows 7–8 are one sequence after P014 and P005 (root lock: single owner).

## 7. Verification list (VERIFY runs exactly this, plus the validator and identity outside the windows)
| check | rows | method | pass condition | evidence |
|---|---|---|---|---|
| V0 | 1 | read back HQ.json on the branch | message m-muse-006 present; all 75 earlier messages byte-identical | commit link |
| V1 | 2 | ffprobe + Vosk + ebur128 | 48 kHz / s24 / mono; transcript = §2 text word for word; head/tail ≥ 50 ms below −60 dBFS | table |
| V2 | 3, 5, 8 | `--audio-only` render 74–84 s, 166–176+Δ s, 187–197+Δ s; Vosk on the mix | exact §2 text and nothing else (no leftover "The" from the old sentence 2); no two voice clips overlap; gaps ≥ 0.6 s (L1 to B016, L3 to B031), ≥ 1.2 s after "direction" before B028 | waveform PNG per window |
| V3 | 3, 5, 8 | `measure_mix.py` whole film | −14 ± 0.5 LUFS, TP ≤ −1 dBTP; each new line within ±1 LU of its neighbours | numbers |
| V4 | 4, 6 | waveform onset of TWICE /t/, "Directions" /d/ and "alike" /l/ vs the JSON keys | glint peak and ellipse full at −40…0 ms; ellipse starts ≥ 0.2 s before "Directions" | plot |
| V5 | 7 | P014 identity proof | frames < 171.90 pixel-identical to before; frames after = old frames at t − Δ; validator 0/0/0 | P014 report |
| V6 | 9 | validator | no missing or unused assets; 0 errors and 0 warnings | line |
| V7 | 10 | warm review proxies at 412×915, watched in motion | cards clear near "not to the words"; arrows complete before "direction"; ellipse lands on "alike"; labels ≥ 4.5:1 every frame (v17 holds); no pops | sheets + Drive link |
| V8 | all | identity outside 74.9–83.4, 166–176+Δ, 187–197+Δ | ≥ 40 sampled frames identical (after the Δ shift); audio sample-identical outside the windows | diff table |

## 8. Review criteria (what matters most)
1. The words heard are exactly §2's.
2. No leftover fragment of an old take.
3. The 1.2 s landing pause after "direction".
4. The glint on "twice".
5. The insert causes no music jump.

## 9. Proposals for Hadi
None about wording, which this plan decided. Hadi's one touchpoint is the ear-check clip from row 10.

## 10. Blind spots
- Speech durations are estimates (3.6–3.8 words/s, measured on neighbouring takes), so Δ is final only once the take exists.
- No render was made for this plan.
- I haven't listened to the old takes for prosody matching.
- The bar grid comes from P005, which hasn't run yet.
