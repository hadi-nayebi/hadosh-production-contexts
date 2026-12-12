---
beat: B106
collection: b106-110
plan_ready: no
passes_done: 10
gaps_open: 9
sources_read: 0
updated: "2026-12-12 09:35"
---
# B106 — working memory (OBSERVE only; never the scene JSON)

Converted from B106.json (machine copy) by json2md.py. Passes append; maturity raw → checked (reviewer verified src) → ready (PLAN may use).

## CLOCK (CTX-CLK-B051-B109)
- **clock (CLOCK.md)**: cut voice 721.10–725.12 (speech, 10 ms RMS / ASR) — src: plans/context/CLOCK.md B051–B109 table, row B106 (CTX-CLK-B051-B109, words in plans/jobs/CTX-CLK-B051-B109/words.json) — final_clock nearest window only (ChatGPT numbering diverges after B068) — Δ informational, no cut_times row — pass: CTX-CLK-B051-B109 — maturity: raw

## STABLE — in the live video now

- Not in the live video (live head muse/section-zero-polish). Nothing stable yet.

## PROPOSED — may be introduced (not in the video)

- **arc**: ARC-16 (Same word, different direction · bank) — why: same word, context changes direction: bank on its own — src: hadi-chat 2026-12-11 16:35 ARC-16 + .sz_jobs_base/jobs/P062-full-video/final_script.json id B106 (narration) — pass: CTX-ARC-TAG-1716 — maturity: raw — re-tagged v2 (was ARC-16): src: hadi-chat 2026-12-11 17:29 ARC-END — pass: CTX-ARC-V2-1730
- **narration**: Take the word bank. On its own, you might picture a place where you keep your money. — src: none — pass: ? — maturity: raw
- **hadi_direction[0]**: id: ARC-LOCK; date: 2026-12-11 00:33; decision: Arc LOCKED ('Yes to all five, keep ~13:18'): six branches (things people make, nature, things people do, qualities, people, time & places); one boat→boatness zoom = ness highway; paragraphs main point, book one line; cut B100/B101/B103/B104, keep B102; plant 'a prompt is a direction too'. — src: MEMORY.md#L26; memory/2026-12-11.md#L228 (P033) — pass: ? — maturity: raw
- **hadi_direction[1]**: id: LOOK; date: 2026-12-11 00:53; decision: Keep the video's EXISTING clean arrow style; thick 3D lines/arrows; curves from tangent-type equations so roads run to infinity and merge smoothly; seeded fabricated local data sets; fuzzy halo optional later; built in JSON player. Supersedes 00:42 hairline pick and all painted/Blender looks. Structure: sphere growing in all directions, ~a dozen local origins per arm, only a handful visited. — src: MEMORY.md#L26 — pass: ? — maturity: raw
- **hadi_direction[2]**: id: CUT-FLOOR; date: 2026-12-11 09:00-10:23; decision: Where ChatGPT's cut has the story, use its scenes, camera and assets; build only new material; camera = cut's moves only; cut is the floor (half-second parity before live). — src: ~/AGENTS.md (CAMERA = THE CUT'S MOVES ONLY, USE CHATGPT'S STORY, THE CUT IS THE FLOOR) — pass: ? — maturity: raw
- **hadi_direction[3]**: id: ENDING; date: 2026-12-11 03:30; decision: Text-calculator section ends where we leave the computer to set up attention: word directions not pure; model learned an attention space (how much of every earlier word to carry), learned by better predicting the next word. Prediction named, not taught. B108/B109 wording Ravi-drafted, Hadi to judge in context. Bank→river kept. — src: memory/2026-12-11.md#L468, #L595; ~/AGENTS.md ENDING — pass: ? — maturity: raw
- **gaps[0]**: W pass: ChatGPT intake sources not read — src: none — pass: ? — maturity: raw
- **gaps[1]**: C pass: cut frames not keyed — src: none — pass: ? — maturity: raw
- **gaps[2]**: H pass used memory only; main-chat transcripts not re-read (time cap) — src: none — pass: ? — maturity: raw
- **cut_timing** (ARC-16): ChatGPT cut B106 starts 720.233 s (12:00.233), take grounded/takes/voice92.wav, voice onset 720.803, ncc 0.983; next beat B107 at 727.633 → ~7.4 s slot — src: assets-intake/INTAKE.md:292 + :293 — pass: CTX-W-B106 — maturity: checked (REVIEW-CTX-W-B106-RW)
- **chatgpt_narration** (ARC-16): ChatGPT's recorded line = final_script B106 word for word ("Take the word bank. On its own, you might picture a place where you keep your money.", kind tight, src cut, est start 818.86, dur 6.5) — voice92 reusable for the wording; fills narration row's "src: none" — src: assets-intake/grounded/Section-Zero-Computer-Grounded-Narration.txt:113 + .sz_jobs_base/jobs/P062-full-video/final_script.json:1206-1213 — pass: CTX-W-B106 — maturity: checked (REVIEW-CTX-W-B106-RW)
- **take_timing** (ARC-16): voice92 segment = 7.4 s, offset 156.4, voice_start 0.57, source 0.00–4.38 s, speed 1.0; identical in both ending timelines (ChatGPT clip id "92") — src: assets-intake/continuity/rel/timeline.json:2780-2787 + assets-intake/five/five/timeline.json:2672-2679 — pass: CTX-W-B106 — maturity: checked (REVIEW-CTX-W-B106-RW)
- **pulse_anchor** (ARC-16): word "bank." 1.21–1.51 s in the segment (conf 0.47 — low, CLK/AUD verify by ear) → single pulse on the bank word/token, stressed-syllable onset — src: assets-intake/continuity/rel/timeline.json:2808-2810 — pass: CTX-W-B106 — maturity: checked (REVIEW-CTX-W-B106-RW)
- **chatgpt_audit_intent** (ARC-16): grounded audit D69 — the ending narration had announced a camera move; fix = use "bank" as an actual first context (money) while the spatial move does the rest → picture carries motion, narration only gives the money sense — src: assets-intake/grounded/audit.md:79 — pass: CTX-W-B106 — maturity: raw
- **chatgpt_plan_intent** (ARC-16): text-calculator plan "83 · The river" reserves both bank sentences for their established sections and hands the question to Attention via the window/canoe scene — src: assets-intake/overlay/text-calculator-plan.md:28 — pass: CTX-W-B106 — maturity: raw
- **OPEN GAP clock / window placement** (ARC-16): INTAKE clock puts B106 at 12:00.233–12:07.633 (inside the computer, window exit in B107, as B105.md says), but spec.json + the recut README clock put B106 at 12:08.200–12:15.600 and the window push starts 12:08.600 — i.e. the money line plays OVER the window/sill move on the recut clock (fits audit D69). Mismatch with B105.md picture_in_cut row — OPEN, CLK to resolve (spec runs ~8 s late here vs INTAKE) — src: assets-intake/review/spec.json:528-531 + assets-intake/continuity/rel/README.md:17 + assets-intake/INTAKE.md:292 — pass: CTX-W-B106 — maturity: checked (REVIEW-CTX-W-B106-RW)
- **OPEN GAP stay-inside vs river** (ARC-16): ChatGPT's B106 picture travels toward/through the window to the river; Hadi now leans "stay inside" for Attention — OPEN 4, mirrored from B105 — src: context/HADI_ARC_20261211-1635.md:100 — pass: CTX-W-B106 — maturity: raw

## AUDIO (from cut; CTX-AUD-B106, 18:42)

| item | cut t (s) | beat t (s, start 720.233) | src |
|---|---|---|---|
| voice start "Take" | 720.78 | 0.55 | whisper; INTAKE onset 720.803 agrees |
| "bank." | 721.44–721.72 | 1.21–1.49 | whisper (prob 0.50); timeline.json 1.21–1.51 agrees |
| sentence pause | 721.72–722.70 (0.98 s) | 1.49–2.47 | whisper gap |
| "On its own," | 722.70–723.14 | 2.47–2.91 | whisper |
| "picture" | 723.42–723.76 | 3.19–3.53 | whisper |
| "place" | 723.90–724.16 | 3.67–3.93 | whisper |
| "money." | 724.76–725.02 | 4.53–4.79 | whisper |
| voice end | 725.02 | 4.79 | whisper |
| next voice (B107 "Meet") | 729.70 | 9.47 (B107 starts 727.633) | whisper |

- **audio_take** (ARC-16): cut B106 = ChatGPT voice92, wording = final_script word for word; speech 720.78–725.02 (4.24 s), 19 syllables, speech-only (minus 0.98 s pause) 3.26 s → ~5.8 syl/s, ABOVE 4.8–5.4 band — re-take question for the clone pass, never time-stretch — src: review-cut-2e35928.mp4 714–736 s, faster-whisper base.en word timestamps (±~50 ms) + 10 ms RMS on 300–3400 Hz band — pass: CTX-AUD-B106 — maturity: checked (REVIEW-CTX-AUD-B106-RW)
- **pulse_bank** (ARC-16): one pulse on the "bank" word/token: onset 721.44 → pulse peak 721.42 (beat 1.19 s); monosyllable so word onset = stressed onset — src: review-cut-2e35928.mp4 714–736 s, faster-whisper base.en word timestamps (±~50 ms) + 10 ms RMS on 300–3400 Hz band — pass: CTX-AUD-B106 — maturity: checked (REVIEW-CTX-AUD-B106-RW)
- **pulse_money** (ARC-16): second pulse only if a money/bank-place object is on screen: "MO-ney" onset 724.76 → pulse 724.74 (beat 4.51 s), 3.3 s after bank pulse (≥0.5 s ok); "place" 723.90 names the same object → no separate pulse — src: review-cut-2e35928.mp4 714–736 s, faster-whisper base.en word timestamps (±~50 ms) + 10 ms RMS on 300–3400 Hz band — pass: CTX-AUD-B106 — maturity: checked (REVIEW-CTX-AUD-B106-RW)
- **music_duck** (ARC-16): speech span −18.9 LUFS; post-line gap 725.2–729.5 −43.6 LUFS (score near-silent/ducked, no swell between B106 and B107) — score continuity across B106→B107 bar line still to check against MUSIC-EXT_v2 — src: ffmpeg ebur128 on cut 720.8–725.0 and 725.2–729.5 — pass: CTX-AUD-B106 — maturity: raw
- **sfx** (ARC-16): none heard/none allowed (shutter only at B033/B040) — src: whisper + listening window 714–736 s; MEMORY sound-effects rule — pass: CTX-AUD-B106 — maturity: raw
- **caption_cps** (ARC-16): 84 chars over 4.24 s = ~19.8 CPS, over 17 target, under 20 cap → split caption at "bank." (19 chars / 0.94 s → hold caption through the 0.98 s pause) — src: LEGIBILITY.md + whisper times — pass: CTX-AUD-B106 — maturity: raw
- **OPEN gap after line** (ARC-16): 4.7 s with no voice (725.02→729.70) — over PACING 0.6–1.2 s; in the cut the window/sill move fills it (CLK OPEN on spec vs INTAKE clock); stay-inside vs river (OPEN 4) decides whether this gap stays — src: whisper times + B106.md OPEN GAP clock row — pass: CTX-AUD-B106 — maturity: checked (REVIEW-CTX-AUD-B106-RW)
- **ravi_tts_draft**: no Ravi TTS B106 take found in J0084-voice-ravi-full (only cut voice92 measured) — src: ls _archive-2026-12-11-reset/jobs/J0084-voice-ravi-full/wav — pass: CTX-AUD-B106 — maturity: raw

## CONCEPTS

- **concept.C106-110-1** ARC-16: One word, many senses — on its own a word lands on its most familiar sense (bank → a place where you keep your money) — src: .sz_jobs_base/jobs/P062-full-video/final_script.json:1206 (id B106) + :1208 (text "Take the word bank. On its own, you might picture a place where you keep your money.") + context/HADI_ARC_20261211-1635.md:39 — pass: CTX-CPT-B106-B110 — maturity: checked (REVIEW-CTX-CPT-B106-B110-RW 19:03)
- **teaches**: TEACHES C106-110-1 · RELIES ON C101-105-2 (context may change a word's direction, question posed B105), C076-080-3 (any property can be a direction), C081-085-9 (name vs meaning) · SETS UP C106-110-2 (context picks the sense, B107) — src: .sz_jobs_base/jobs/P062-full-video/final_script.json:1196/:1198 (B105) + :1206/:1208 + context/B105.md CONCEPTS — pass: CTX-CPT-B106-B110 — maturity: checked (REVIEW-CTX-CPT-B106-B110-RW 19:03)
- **gap**: OPEN — if the callback replaces B105 (OPEN 9), C101-105-2 (the question) must move into B106 before the money line — src: context/HADI_ARC_20261211-1635.md:105 + context/B105.md CONCEPTS gap row — pass: CTX-CPT-B106-B110 — maturity: checked (REVIEW-CTX-CPT-B106-B110-RW 19:03)

## PASSES

- CTX-CPT-B106-B110 2026-12-11 19:05: CONCEPTS added (3 rows, raw)
- CTX-AUD-B106 2026-12-11 18:42: AUD pass — cut audio 714–736 s measured (whisper words + RMS + ebur128); AUDIO table 9 rows + 8 bullets raw; B106 IS in the cut (720.78–725.02)

- CTX-W-B106 2026-12-11 18:27: W pass — INTAKE, grounded narration + audit, rel/five timelines, rel README, spec.json, text-calculator plan, final_script; 8 rows raw; closes gaps[0] (W intake not read); OPEN clock/window mismatch with B105
- CTX-ARC-V2-1730 2026-12-11 17:38: arc tag ARC-16 → ARC-16 (Same word, different direction · bank) per ARC v2 draft (PROPOSED raw)
- CTX-ARC-TAG-1716 2026-12-11 17:20: arc tag added (PROPOSED raw)
- {"pass": "H", "job": "CTX-H-later", "date": "2026-12-11 16:47:12", "added": "4 Hadi decisions"}

## NOEMA (raw, unreviewed — src: Noema HQ n-057, n-064, n-090, 2026-12-11; folded by MERGE-1830 18:40 EST)
maturity: raw · never promote without Ravi cross-review · her job docs (per-claim detail) are on her machine, not here
- [n-057 2026-12-11 17:18 EST] Mostly SKIP/blocked not faked: B103/B104 cut retired, B105-B107 primary grounded/continuity absent, B108/B109 no primary exists (new beats, ending Hadi's, ARC-16 vs ARC-17 OPEN), B110/B111 no beat/row exists (B111 parked Attention candidate;
- [n-064 2026-12-11 17:26 EST] Defects: B103/B104 cut executed, B105-B109 picture-empty, B108 beat-ID collision + JSON pre-empts Hadi ending pick at B109, B110/B111 nonexistent.
- Jobs she reported on this beat (counts only, all pending Ravi review):
  - N-303 W 17:16–17:18 · new 0 / sourced 0 · gaps_closed 1 · authority_read y · pending-review (src n-057)
  - N-366 CODE 17:25–17:29 · new 3 / sourced 3 · gaps_closed 0 · authority_read y · pending-review (src n-064)
  - N-599 W 18:05–18:06 · new 3 / sourced 3 · gaps_closed 0 · authority_read y · pending-review (src n-090)

### CTX-CLK-B106 clock pass (2026-12-12 ~03:10 EST, owner:noema)
- **clock_spec_vs_intake_offset** (ARC-16): spec/recut 12:08.200–12:15.600 minus INTAKE 12:00.233–12:07.633 = +7.967 s at start and +7.967 s at end (728.200−720.233=7.967; 735.600−727.633=7.967) — a pure translation, not a stretch — src: B106.md:38 + B106.md:32 — pass: CTX-CLK-B106 — maturity: raw
- **clock_slot_equality** (ARC-16): INTAKE slot 727.633−720.233=7.400 s and spec slot 735.600−728.200=7.400 s, Δslot=0.000 s; window push 12:08.600 is spec-start+0.400 s, i.e. INTAKE-equivalent 720.633, which is 0.170 s before INTAKE voice onset 720.803 — src: B106.md:38 + B106.md:32 — pass: CTX-CLK-B106 — maturity: raw
- **clock_voice_start_discrepancy** (ARC-16): ⚠ CLOCK voice start 721.10 is +0.297 s after INTAKE onset 720.803 (721.10−720.803) and +0.320 s after AUD whisper start 720.78, both >0.25 s; INTAKE onset itself is beat-start+0.570 s (720.803−720.233) — which start is authoritative is unresolved — src: B106.md:15 + B106.md:32 + B106.md:45 — pass: CTX-CLK-B106 — maturity: raw
- **clock_voice_end_and_live** (ARC-16): CLOCK voice 721.10–725.12 = 4.02 s vs AUD 720.78–725.02 = 4.24 s (Δduration −0.22 s; end Δ +0.10 s, within 0.25 s); no film/live start-end or film−cut offset can be computed because B106 is not in the live video — src: B106.md:15 + B106.md:45 + B106.md:52 + B106.md:19 — pass: CTX-CLK-B106 — maturity: raw
CLOSE_LINE: 0 + gap opened: CLOCK-vs-INTAKE/AUD voice-start discrepancy (+0.297/+0.320 s, >0.25 s) and spec-vs-INTAKE authoritative-clock/window placement (B106.md:38) remain OPEN; no live fragment timing exists (B106.md:19)
plan_ready=no json_writes=0

# 5245 TX-B106 — B106 transcript decision

- **Decision: keep** — "Take the word bank. On its own, you might picture a place where you keep your money." — src: plans/jobs/ctx/5245.md:22-23
- **Why (ARC-16):** The line establishes the default money sense before the river contrast: BEFORE asks whether surrounding words change direction (src/r5245.md:25) and AFTER is "Meet me at the bank" by the river (src/r5245.md:26); B106 tags this ARC-16 "Same word, different direction · bank" (plans/context/B106.md:23) and concept C106-110-1, "on its own a word lands on its most familiar sense" (plans/context/B106.md:66). Shortening "a place where you keep your money" would weaken that plain first sense for no story gain.
- **Pace is a delivery issue, not wording:** r5245 gives 19 syl / 4.3 s = 4.42 syl/s vs band 4.8–5.4 (src/r5245.md:22), while the measured cut take is 19 syllables over 4.24 s, ~5.8 syl/s speech-only after removing the 0.98 s pause, above band, flagged as a re-take question, never time-stretch (plans/context/B106.md:55). The two rates disagree because of pause accounting, so no wording edit honestly fixes pace; leave pace to the clone/re-take pass.
- **Reuse/caption:** The recorded line matches final_script word for word and voice92 is reusable for this wording (plans/context/B106.md:33); caption load (~19.8 CPS, over 17 target, under 20 cap) is handled by splitting at "bank.", not by rewording (plans/context/B106.md:60).

CLOSE_LINE: 0
plan_ready=no json_writes=0

### TX-B106 (2026-12-12, row 5245, owner:noema)
- **tx_decision**: keep — "Take the word bank. On its own, you might picture a place where you keep your money."; no wording change, because audit D69 already fixed this beat by making narration give only the money sense while picture carries motion, so trimming the plain money gloss would undo that fix — src: B106.md:36 — pass: TX-B106 — maturity: raw
- **tx_story_function**: keep serves ARC-16 setup: it teaches C106-110-1 and sets up C106-110-2 (context picks the sense, B107), so the unadorned default sense must land before the river contrast — src: B106.md:67 — pass: TX-B106 — maturity: raw
- **tx_pace**: pace is not a wording fault to edit away: measured take is 19 syllables, ~5.8 syl/s speech-only above the 4.8–5.4 band, flagged re-take for clone pass, never time-stretch; shortening text would not slow delivery — src: B106.md:55 — pass: TX-B106 — maturity: raw
- **tx_caption**: caption load ~19.8 CPS (over 17 target, under 20 cap) is solved by splitting caption at "bank." and holding through the 0.98 s pause, not by rewording the line — src: B106.md:60 — pass: TX-B106 — maturity: raw
counts: sourced=4 gaps_closed=0 gaps_opened=0 plan_ready=no json_writes=0
CLOSE_LINE: 0

### TX-B106 (row 5245, 2026-12-12, owner:noema)
- **tx_take_compat**: keep wording unchanged because voice92 segment timing (7.4 s, voice_start 0.57, speed 1.0) is identical in both ending timelines, so a reword would break a take that already fits either ending — src: plans/context/B106.md:34 — pass: TX-B106 — maturity: raw
- **tx_plan_reserve**: keep both bank sentences in their established sections per text-calculator plan "83 · The river", which hands the question to Attention via window/canoe; moving or merging this money sentence would pre-empt that handoff — src: plans/context/B106.md:37 — pass: TX-B106 — maturity: raw
- **tx_stress_money**: keep final word "money" as the stressed landing (pulse 724.74, 3.3 s after bank pulse); ending the line on "place" instead would lose the distinct second pulse/object — src: plans/context/B106.md:57 — pass: TX-B106 — maturity: raw
- **tx_callback_contingency**: keep is conditional on B105 staying: if the callback replaces B105 (OPEN 9), the direction-change question must be inserted before this money line, so this keep does not settle that fork — src: plans/context/B106.md:68 — pass: TX-B106 — maturity: raw
CLOSE_LINE: 0
Missing: no Ravi TTS B106 take exists to judge a reword against (only cut voice92 measured, plans/context/B106.md:62); OPEN 9 callback-vs-B105 decision unresolved, so no gap honestly closed.
counts: sourced=4 gaps_closed=0 plan_ready=no json_writes=0

## TX-B106 row5245 pause-and-duck keep check 0410

- **Decision: keep** — "Take the word bank. On its own, you might picture a place where you keep your money." No wording change this pass.
- **tx_pause_structure**: The 0.98 s sentence pause after "bank." (721.72–722.70) already separates naming the word from giving its default sense, so adding a connective or trimming "On its own" would remove a beat the delivery already marks clearly — src: plans/context/B106.md:47 — pass: TX-B106 — maturity: raw
- **tx_no_camera_words**: Keep the line free of window/river language because placement is still disputed: on the recut clock the money line plays over the window/sill move, while on the INTAKE clock it plays inside the computer before the B107 exit — wording that named either location would prejudge that open clock choice — src: plans/context/B106.md:38 — pass: TX-B106 — maturity: raw
- **tx_stay_inside_neutral**: The same neutrality protects the stay-inside fork: ChatGPT's picture travels toward/through the window to the river, but Hadi now leans "stay inside" for Attention (OPEN 4), and the current money-only line works under either picture — src: plans/context/B106.md:39 — pass: TX-B106 — maturity: raw
- **tx_duck_and_gap**: No extra words should fill the tail: post-line gap 725.2–729.5 is near-silent/ducked (−43.6 LUFS vs speech −18.9 LUFS) with no swell into B107, so lengthening B106 to fill time would fight the score's deliberate quiet — src: plans/context/B106.md:58 — pass: TX-B106 — maturity: raw

CLOSE_LINE: 0
counts: sourced=4 gaps_closed=0 gaps_opened=0 plan_ready=no json_writes=0
Missing: clock/window placement and stay-inside vs river remain open, so keep is conditional and closes no gap honestly.

# Row 1979 CTX-CLK-B106 — B106 CLOCK producer task0420mine cycle 04:20 EST
- **clock_method_rms_over_asr**: B106 cut voice is recorded 721.10–725.12 because the 10 ms RMS (−35 dB) onset 721.10 / offset 725.10 was used over ASR "Take" 720.76 → "money." end 725.12, ASR−RMS −0.34 exceeding 0.25; RMS offset vs recorded end differs only 0.02 s — src: plans/context/CLOCK.md:168 — pass: CTX-CLK-B106 — maturity: raw
- **clock_neighbour_gap_in**: predecessor B105 ends 718.90, so the inter-voice gap into B106 is 2.20 s on the RMS clock (721.10−718.90) but 1.86 s on ASR start (720.76−718.90); either way it exceeds the 0.6–1.2 s pacing band and must not be read as a normal sentence gap — src: plans/context/CLOCK.md:167 — pass: CTX-CLK-B106 — maturity: raw
- **clock_neighbour_gap_out**: successor B107 starts 729.97 RMS / 729.70 ASR ("Meet"), so B106's recorded end 725.12 leaves 4.85 s (RMS) or 4.58 s (ASR) of no voice before B107; the tail, not the line, dominates the B106→B107 transition — src: plans/context/CLOCK.md:169 — pass: CTX-CLK-B106 — maturity: raw
- **clock_slot_vs_voice**: INTAKE slot is 720.233 to B107 at 727.633 (~7.4 s) while RMS voice occupies only 721.10–725.12 (4.02 s), leaving 0.867 s lead-in and 2.513 s tail inside the slot; beat-start, voice-start, and slot-end are three distinct clock anchors — src: plans/context/B106.md:32 — pass: CTX-CLK-B106 — maturity: raw
- **clock_final_clock_not_offset**: final_clock #104 at 716.800 (Δ −4.30) is nearest-window only because ChatGPT numbering diverges after B068, so it cannot supply a film−cut offset for B106 and Δ is informational with no cut_times row — src: plans/context/CLOCK.md:168 — pass: CTX-CLK-B106 — maturity: raw
- **clock_missing_crosschecks**: the row objective requires a −40 dB cross-check and film start/end from the live fragment, but the available clock gives only −35 dB RMS/ASR and B106 is not in the live video, so neither cross-check nor film−cut offset can be honestly computed this pass — src: plans/jobs/ctx/1979.md:19 — pass: CTX-CLK-B106 — maturity: raw
- **clock_open_placement**: INTAKE places B106 12:00.233–12:07.633 inside the computer while spec/recut places it 12:08.200–12:15.600 over the window push, so choosing either clock changes what picture the 721.10–725.12 voice plays against; this remains OPEN for CLK — src: plans/context/B106.md:38 — pass: CTX-CLK-B106 — maturity: raw
CLOSE_LINE: 0
Closed honestly: none — −40 dB cross-check, live-fragment film timing/offset, and INTAKE-vs-spec authoritative clock remain open; no gap closed.
Counts: sourced=7 gaps_closed=0 gaps_opened=1 plan_ready=no json_writes=0

## CLOCK patch row 1979 task0430mine 2026-12-12 04:33 EST
# Row 1979 CTX-CLK-B106 — B106 CLOCK

- **clock_rms_window**: recorded cut voice 721.10–725.12 (4.02 s) follows the 10 ms RMS (−35 dB) onset 721.10, not ASR "Take" 720.76 (Δ0.34 s, >0.25 s ⚠), while RMS offset 725.10 vs recorded end 725.12 differ only 0.02 s — start is method-sensitive, end is not — src: plans/context/CLOCK.md:168 — pass: CTX-CLK-B106 — maturity: raw
- **clock_neighbour_rms_gaps**: RMS-to-RMS, B105 offset 718.96 → B106 onset 721.10 leaves 2.14 s of no voice in, and B106 offset 725.10 → B107 onset 729.97 leaves 4.87 s out; both far exceed a 0.6–1.2 s sentence gap, so B106 sits in long quiet on both sides — src: plans/context/CLOCK.md:167 — pass: CTX-CLK-B106 — maturity: raw
- **clock_slot_vs_voice**: INTAKE slot 720.233–727.633 (7.400 s, B107 slot start) contains the recorded voice with 0.867 s lead-in (721.10−720.233) and 2.513 s tail (727.633−725.12), yet B107 voice does not start until 729.97, 2.337 s after its slot start — slot boundaries are not voice boundaries on either edge — src: plans/context/B106.md:32 — pass: CTX-CLK-B106 — maturity: raw
- **clock_final_clock_shared_window**: final_clock #104 at 716.800 is the nearest window for both B105 (Δ +3.42) and B106 (Δ −4.30), with opposite-sign deltas, because ChatGPT numbering diverges after B068 — the same window cannot anchor two beats, so Δ −4.30 is informational only and yields no film−cut offset — src: plans/context/CLOCK.md:168 — pass: CTX-CLK-B106 — maturity: raw
- **clock_no_live_offset**: B106 is not in the live video, so film start/end and film−cut offset at start/end are undefined (not zero); only the cut clock 721.10–725.12 exists this pass — src: plans/context/B106.md:19 — pass: CTX-CLK-B106 — maturity: raw
- **OPEN gap (closable by clock evidence)**: authoritative voice start — RMS 721.10 vs ASR 720.76 / INTAKE onset 720.803 / whisper 720.78, a 0.30–0.34 s spread (>0.25 s ⚠); closable by the row's required −40 dB cross-check plus an ear check on "Take", neither present in the sources read — src: plans/context/B106.md:45 — pass: CTX-CLK-B106 — maturity: raw

CLOSE_LINE: 0
Closed honestly: none — the OPEN voice-start gap above needs the −40 dB cross-check / ear check, and no live fragment exists for a film−cut offset; no gap closed.
Counts: sourced=6 gaps_closed=0 plan_ready=no json_writes=0

## STYLE patch row 2004 task0435mine 2026-12-12 04:37 EST (canonical collection sheet per L-156)
# Row 2004 CTX-STYLE-B106-B109 — draft collection style sheet

Note: row file `src/r2004.md` names target `plans/context/b106-b109.style.md`, but B106 front matter gives `collection: b106-110` — src: B106.md:3 — so per L-156 (name by collection) the canonical sheet drafted below is `b106-110.style.md`. Evidence read this pass is B106 only; rows for B107–B110 must be verified against those beat files before this draft is promoted, and nothing below invents their picture.

---

# b106-110.style.md (DRAFT — full text)

Collection: b106-110 (src: B106.md:3) · Beat evidenced: B106 (ARC-16, same word / different direction · bank — src: B106.md:23) · Status: OBSERVE draft, maturity raw; B106 is not in the live video, nothing stable yet (src: B106.md:19).

## Camera
- **camera_source**: where the ChatGPT cut has the story, use its scenes, camera and assets; camera = the cut's moves only, build only new material — src: B106.md:27 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **camera_motion_carries_story**: narration gives only the money sense of "bank" while the spatial move does the rest; picture carries motion, narration does not announce the camera move (audit D69 fix) — src: B106.md:36 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **camera_window_move_OPEN**: a window/sill move exists in the cut and fills the post-line gap, but whether the money line plays inside the computer (INTAKE clock, window exit in B107) or over the window/sill move (recut clock) is OPEN, CLK to resolve — src: B106.md:38 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **camera_exit_OPEN**: ChatGPT's B106 picture travels toward/through the window to the river, but Hadi leans "stay inside" for Attention — OPEN 4, do not lock an exit move until resolved — src: B106.md:39 — pass: CTX-STYLE-B106-B109 — maturity: raw

## Arrows / lines
- **arrow_style**: keep the video's existing clean arrow style; thick 3D lines/arrows (supersedes the hairline pick) — src: B106.md:26 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **arrow_curves**: curves from tangent-type equations so roads run to infinity and merge smoothly; fuzzy halo optional later — src: B106.md:26 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **arrow_count_OPEN**: OPEN — no arrow count, label count, or local-space layout for B106–B110 is evidenced in B106.md; verify against cut frames / code before stating a number. (Cut frames not yet keyed — src: B106.md:30.)

## Labels / text on screen
- **word_token_pulse**: single pulse on the "bank" word/token at its stressed onset (beat ~1.19–1.21 s) — the word itself is the labelled object this beat — src: B106.md:35 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **caption_split**: caption load ~19.8 CPS (over 17 target, under 20 cap) → split caption at "bank." and hold through the 0.98 s pause — src: B106.md:60 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **labels_OPEN**: OPEN — no on-screen label wording, label count, type size, or label placement for this collection is evidenced in B106.md; do not invent.

## Material / rendering
- **material**: built in the JSON player; painted/Blender looks superseded — src: B106.md:26 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **material_stage_OPEN**: OPEN — material-progression stage for b106-110 is not evidenced in B106.md (no MATERIAL_PROGRESSION cite in the beat file); verify before naming a stage.
- **object_money_conditional**: a second pulse/object beat exists only if a money/bank-place object is actually on screen ("MO-ney" pulse, beat 4.51 s); "place" names the same object, no separate pulse — object presence itself is conditional, not confirmed — src: B106.md:57 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **handoff_scene**: the bank sentences hand the question to Attention via the window/canoe scene per the text-calculator plan "83 · The river" — src: B106.md:37 — pass: CTX-STYLE-B106-B109 — maturity: raw

## Light
- **light_OPEN**: OPEN — no light direction, intensity, shadow, or glow evidence for B106–B110 in B106.md; unsourced, not invented. Needs cut-frame/code pass.

## Palette
- **palette_OPEN**: OPEN — no colour/palette values for B106–B110 in B106.md; unsourced, not invented. Needs cut-frame/code pass (record BGR→RGB if sampled from code).

## Gaps carried into this sheet
- Cut frames not keyed — camera path, grey, labels and arrow count unmeasured (src: B106.md:30).
- Clock/window placement OPEN (src: B106.md:38); stay-inside vs river OPEN (src: B106.md:39) — both change what the style sheet may lock.
- B107–B110 not read this pass — this draft evidences B106 only and must not be read as covering the whole collection until those beats are checked.

---

## Cite line for B106

style: b106-110.style.md

(Cite lines for B107–B109, and B110 if it exists in the collection, still to add in their beat files — not evidenced/read this pass, so not claimed done.)

counts: sourced_style_rows=8 (camera_source, camera_motion_carries_story, arrow_style, arrow_curves, word_token_pulse, caption_split, material, handoff_scene) + conditional/OPEN rows marked; gaps_closed=0 plan_ready=no json_writes=0
CLOSE_LINE: 0

## STYLE cite-completion patch row 2004 task0455mine 2026-12-12 04:58 EST (r-073 due 05:15)
# Row 2004 CTX-STYLE-B106-B109 — style cite coverage (task0455mine)

Collection is `b106-110`, so the canonical sheet is `b106-110.style.md`, not the row file's `b106-b109.style.md` target — src: plans/jobs/ctx/2004.md:13, src/sheet_b106_110.md:1, src/sheet_b106_110.md:5 — pass: CTX-STYLE-B106-B109 — maturity: raw

## Beats carrying / needing `style: b106-110.style.md`

| beat | collection | cite line present? | action owed |
|---|---|---|---|
| B106 | `collection: b106-110` — src: plans/context/B106.md:3 | YES — `style: b106-110.style.md` — src: plans/context/B106.md:210 | none for the cite; sheet rows still raw |
| B107 | `collection: b106-110` — src: plans/context/B107.md:3 | NO — no `style:` line in src/B107.md | add exactly `style: b106-110.style.md` |
| B108 | `collection: b106-110` — src: plans/context/B108.md:3 | NO — no `style:` line in src/B108.md | add exactly `style: b106-110.style.md` |
| B109 | `collection: b106-110` — src: plans/context/B109.md:3 | NO — no `style:` line in src/B109.md | add exactly `style: b106-110.style.md` |
| B110 | none (see excluded below) | NO — deliberately not added | none until remapped to a real beat |

Prior attempt already recorded the same debt: canonical sheet created and B106 patched, with "cite lines in remaining beats owed" — src: plans/jobs/ctx/2004.md:23 — pass: CTX-STYLE-B106-B109 — maturity: raw. This pass verifies that debt beat-by-beat (table above); it does not pay it, because this task writes only this file.

## B110 excluded — named why

- **b110_no_collection**: B110 seed has no front matter and no `collection:` line, unlike B106–B109 at line 3 of each beat file — src: plans/context/B110.md:1, plans/context/B106.md:3, src/B107.md:3, src/B108.md:3, src/B109.md:3 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **b110_seed_only**: the file was seeded because the beat file was absent, with rows sourced from the job file only — src: plans/context/B110.md:3 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **b110_not_narration**: B110 is a ChatGPT beat number, not narration, so no B110 beat content (and therefore no style) can be stated for it — src: plans/context/B110.md:6 — pass: CTX-STYLE-B106-B109 — maturity: raw
- Excluding B110 from the cite is therefore not an omission: adding `style: b106-110.style.md` to a placeholder would claim collection membership the seed does not establish. If the required remap finds a real narration beat, that beat — not the seed — gets the cite.

## Sourced style claims the sheet may carry (verified this pass)

- **camera_b107**: B107's cut camera is one continuous push from room through open window to outside river, no hard cut in 0.5 s sampling; computer exits ~beat 2.0, window plane crossed ~3.5–4.5, fully outside by 5.5 — src: plans/context/B107.md:96 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **objects_no_arrows_b107**: B107 cut objects are shelves/pots, shuttered window, 2 sill plants, table, computer with dark radial screen, stylised round trees, teal river, empty wooden canoe; NO arrows, labels, captions, bank sign or money image in any sampled frame — so the sheet must not claim an arrow/label style is visible in B107's cut — src: plans/context/B107.md:97 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **arrow_look_global**: the standing LOOK decision (repeated in each beat) is the existing clean arrow style, thick 3D lines/arrows, tangent-type curves, built in the JSON player, painted/Blender looks superseded — src: plans/context/B106.md:26, src/B107.md:26, src/B108.md:39, src/B109.md:40 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **camera_rule_global**: where the ChatGPT cut has the story, use its scenes, camera and assets; camera = the cut's moves only — src: plans/context/B106.md:27, src/B108.md:40 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **b108_no_cut_floor**: B108 has no cut example to match; it inherits only the cut tail (interior→window→river) and neighbour style, and no 13-arrow sentence object exists in the cut tail to copy — src: plans/context/B108.md:68, src/B108.md:70 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **b109_inherits_neighbours**: B109 has no cut example either; its look inherits from the B107/B108 neighbours — src: plans/context/B109.md:72 — pass: CTX-STYLE-B106-B109 — maturity: raw
- **none_live**: none of B106–B109 is in the live video, so no style row here is stable — src: plans/context/B106.md:19, src/B107.md:19, src/B108.md:19, src/B109.md:19 — pass: CTX-STYLE-B106-B109 — maturity: raw

## Still OPEN (not closed by this pass)

- Cite lines owed in B107, B108, B109 — WRONG/stale 07:50: all three now cite b106-110.style.md; row's done-check also names the old `b106-b109.style.md` filename — src: plans/jobs/ctx/2004.md:21 — so that grep cannot pass against the canonical `b106-110.style.md` name until the row target is corrected.
- Arrow count / local-space layout OPEN — src: plans/context/sheet_b106_110.md (absent 2026-12-12, unverifiable):22; labels OPEN — src: plans/context/sheet_b106_110.md (absent 2026-12-12, unverifiable):27; material stage OPEN — src: plans/context/sheet_b106_110.md (absent 2026-12-12, unverifiable):31; light OPEN — src: plans/context/sheet_b106_110.md (absent 2026-12-12, unverifiable):36; palette OPEN — src: plans/context/sheet_b106_110.md (absent 2026-12-12, unverifiable):39.
- Stay-inside vs river exit still decides whether B107's window→river camera (src: plans/context/B107.md:96) survives into B108/B109's inside space — src: plans/context/B107.md:100, src/B108.md:70.

counts: sourced=10 gaps_closed=0 gaps_opened=0 plan_ready=no json_writes=0
CLOSE_LINE: 0
Closed honestly: none — this pass only verified which beats carry/need the cite and why B110 is excluded; the three owed cite lines and the OPEN sheet rows above remain open.

## Producer patch row 2194 2026-12-12 05:18 EST
## STANDARDS TARGETS
- **std.pacing.gap**: between-line gap 0.6–1.2 s, target 0.8–1.0 s; >1.2 s only if tagged deliberate — src: PACING.md:8,13 — pass: STD-T-b106-110 — maturity: raw
- **std.pacing.density**: narration density ≤75% of film seconds; fix with pauses, never slow voice — src: PACING.md:14 — pass: STD-T-b106-110 — maturity: raw
- **std.density.new**: ≤3–4 new meaningful things this beat; attention events ≥0.5 s apart, one at a time (re-brighten, callout fade, label return must stagger) — src: DENSITY.md:8,9 — pass: STD-T-b106-110 — maturity: raw
- **std.clutter.frame**: ≤4 items at a glance, ≤8 chunks/frame, ≤6 labels/frame unless one established fixed set cued one at a time — src: CLUTTER.md:8,9,10 — pass: STD-T-b106-110 — maturity: raw
- **std.sync.pulse**: any pulse peak −40..0 ms vs stressed syllable (target −20 ms), peaks ≥0.5 s apart; entries start ≥0.2 s before naming word — src: SYNC.md:10,16,18 — pass: STD-T-b106-110 — maturity: raw
- **std.motion.move**: multi-key moves spline, 0 interior stops; peak ≤6 px/frame at 1280×720; camera ease both ends, ≥1 s settle, cut moves only — src: MOTION.md:11,13,14 — pass: STD-T-b106-110 — maturity: raw
- **std.legibility.text**: captions ≤17 CPS target / 20 cap; labels ≤3 words / ≤20 chars, cap ≥34 px target at 720p, persist ≥0.83 s — src: LEGIBILITY.md:10,12,15,16 — pass: STD-T-b106-110 — maturity: raw
- **std.music.duck**: ducked music 10–14 LU under voice (film 29.3 dB gap is Hadi-approved deviation, do not flag), attack ~40 ms, release 500–750 ms, score edits on downbeat, master −14 LUFS ±1 — src: MUSIC.md:13,16,17,19,22,34 — pass: STD-T-b106-110 — maturity: raw
- **BREACH/WATCH std.legibility.text+pacing.density**: caption 84 chars/4.24 s ≈19.8 CPS exceeds 17 CPS target (under 20 cap, split at "bank." required) and take pace ~5.8 syl/s above 4.8–5.4 band; post-line voiceless span to next voice 729.70 also far exceeds 1.2 s gap ceiling unless tagged deliberate — src beat B106.md:53,55,60 vs — src: LEGIBILITY.md:10; PACING.md:13,14 — pass: STD-T-b106-110 — maturity: raw

## Producer patch row 2305 2026-12-12 05:18 EST
- **PROPOSED ending_line_check**: No draft line for B106 in ENDING_MAP_PROPOSAL and none owed by ARC-16 (v0 16a): B106.md narration ("Take the word bank. On its own, you might picture a place where you keep your money.") supplies the money sense that ARC-16's same-word/different-direction setup needs before B107's river sense — src: ENDING_MAP_PROPOSAL.md ARC-16a row; HADI_ARC.md ARC-16 — pass: CTX-ENDING-LINES-RAVI (row 2305) — maturity: raw
- **PROPOSED ending_line_gap**: Stay-inside vs river (OPEN #4) touches B106's picture (window/river travel in B106.md) but ENDING_MAP_PROPOSAL proposes no B106 wording change; if stay-inside wins and the picture changes, whether this line still fits is unchecked — no alternate line present, none claimed — src: ENDING_MAP_PROPOSAL.md OPEN #1; HADI_ARC.md OPEN #4 — pass: CTX-ENDING-LINES-RAVI (row 2305) — maturity: raw

## Producer patch row 2313 2026-12-12 05:18 EST
## HADI (RES-2313, B092–B107 ending scout — ARC-16/17 rows; OBSERVE only)
- **ending_revision_unread**: `ending-revision.md` is NOT in `src/` (only `ENDING_MAP_PROPOSAL.md` matches "ending"), so its 34 numbered ending edits are unread and no edit is claimed visible in the cut vs only in code for B106 or any B092–B107 beat this pass — src: plans/context/ listing (this pass, CTXREV-1313) + plans/context/r2313.md:16 (absent, unverifiable) — pass: RES-2313 — maturity: raw
- **arc16_hadi_b106**: ARC-16 (Same word, different direction · bank), B105–B107: "bank example — attention makes clear which bank. Same word, context changes its direction; sets up why attention is needed. Est 3 beats ≈ 20 s, 0 new. (was part of old ARC-16; river vs stay-inside OPEN 4)", camera "inside computer (OPEN 4)" — B106 is the money sense: "Take the word bank. On its own, you might picture a place where you keep your money." — src: plans/context/HADI_ARC_20261211-1635.md:39; plans/context/B106.md:23 (arc tag ARC-16, re-tagged v2 per hadi-chat 2026-12-11 17:29 ARC-END); plans/context/B106.md:24 (narration) — pass: RES-2313 — maturity: raw
- **arc16_neighbours**: B105 poses the same-word question (ARC-16) and B107 gives the river sense "Meet me at the bank. If you heard that here by the river, where would you go?" (ARC-16) — the pair B106/B107 is what attention must disambiguate — src: plans/context/B105.md:23; src/B107.md:23; src/B107.md:24 — pass: RES-2313 — maturity: raw
- **arc17_hadi_after_bank**: ARC-17 callback sits immediately after this bank trio in v2: NEW B107a–B107b, Hadi 17:29 "when we try to mention attention parts we need to refer to our 2017 paper a quick kind of nudge to the previous video… we can always put the link to the previous video"; recall Google's 2017 paper / "3.2 Quadrillion Tokens" opening, link card, pays off B007, est 2 beats ≈ 12 s — src: plans/context/HADI_ARC_20261211-1635.md:40; plans/context/HADI_ARC_20261211-1635.md:71 (old→new map: 16b → ARC-17, NEW B107a, B107b) — pass: RES-2313 — maturity: raw
- **arc17_proposal_detail**: ENDING_MAP_PROPOSAL (PROPOSED, nothing approved) drafts B107a/b: "Remember where we started: in 2017, researchers at Google published a paper called Attention Is All You Need." / "We followed that paper in our last video. The link is right here." with paper + attention arcs restyled into the void and an on-screen card (link not yet verified); B105–B107 kept, B107 river line needs an inside-the-computer version if stay-inside is chosen (OPEN #4) — src: plans/context/ENDING_MAP_PROPOSAL.md:22; plans/context/ENDING_MAP_PROPOSAL.md:23; plans/context/ENDING_MAP_PROPOSAL.md:4 — pass: RES-2313 — maturity: raw
- **arc_end_attention_direction**: Hadi 17:29 attention explanation that ARC-16 sets up: attention is another learned space of parameters — how much each word pays attention to every previous word; every word starts with its own direction, adjusted by its past before predicting the next word; one pass can point wrong, deeper passes settle — src: plans/context/HADI_ARC_20261211-1635.md:58; plans/context/HADI_ARC_20261211-1635.md:57 (callback at Attention preferred, token-space callback secondary) — pass: RES-2313 — maturity: raw
- **owed**: (1) `ending-revision.md` 34 edits: fetch, read, then mark each B092–B107 edit visible-in-cut vs code-only — not done, file absent from src/. (2) OPEN 4 stay-inside vs river decides B106/B107 picture (ChatGPT B106 travels toward/through window to river) — src: plans/context/HADI_ARC_20261211-1635.md:100; plans/context/B106.md:39. (3) OPEN 9 callback placement after bank vs instead of B105, one vs two callbacks — src: plans/context/HADI_ARC_20261211-1635.md:105; plans/context/ENDING_MAP_PROPOSAL.md:38. (4) B106 clock/window-placement mismatch (INTAKE inside-computer vs recut money-line-over-window-move) stays OPEN for CLK — src: plans/context/B106.md:38. No exact open gap line in B106 is closed by this evidence — pass: RES-2313 — maturity: raw
- counts: sourced=7 gaps_closed=0 gaps_opened=0 plan_ready=no json_writes=0

## Producer patch row 2318 2026-12-12 05:18 EST
### RES-2318 B106 (ARC-16 Same word, different direction · bank) — 13-arrow check
- **arc_step**: ARC-16 Same word, different direction (bank) — same word, context changes direction, bank on its own; ARC table places it inside computer (OPEN 4), beats B105–B107 — src: plans/context/B106.md:23; plans/context/HADI_ARC_20261211-1635.md:39 — pass: RES-2318 — maturity: raw
- **rule**: a local space is ALWAYS an object with 13 arrows; later only 5–8 of the 13 are labelled, arrows never vary — src: plans/context/HADI_ARC_20261211-1635.md:48,50 (src: hadi-chat 2026-12-11 16:47 ARC-13ARROW, plans/context/HADI_ARC_20261211-1635.md:53) — pass: RES-2318 — maturity: raw
- **check_UNVERIFIABLE**: B106 evidences no arrow count, label count, or local-space layout at all, and its cut frames are not keyed — src: plans/context/B106.md:182,30 — so conformance cannot be confirmed or failed from this beat file; stating any number for B106 today would be invention. What is evidenced is a direction claim without a pictured local object: concept C106-110-1, on its own bank lands on its most familiar (money) sense — src: plans/context/B106.md:66 — pass: RES-2318 — maturity: raw
- **conditional_requirement**: the check outcome depends on the still-open stay-inside vs river fork — ChatGPT's picture travels toward/through the window to the river, Hadi leans "stay inside" for Attention (OPEN 4) — src: plans/context/B106.md:39; plans/context/HADI_ARC_20261211-1635.md:39,100. If stay-inside wins and bank's direction is shown in a local space, that object must carry 13 arrows with 5–8 labels (bank/money among them, the set may change as context changes the direction — plans/context/HADI_ARC_20261211-1635.md:51); if the river picture wins and no local space is shown in B106, the rule is not triggered in this beat but must be met at the first later local-space/attention object. Worker resolves neither fork — src: plans/context/B106.md:39; plans/context/HADI_ARC_20261211-1635.md:48,50-51,100 — pass: RES-2318 — maturity: raw
- **gap_status**: gaps_closed=0 — no exact open gap line is closed; arrow-count/layout (plans/context/B106.md:182), cut-frames-not-keyed (plans/context/B106.md:30), and stay-inside vs river (plans/context/B106.md:39) all remain open, and the B107-ALT fork that could inform the ending is among the ALT files not in src/ (owed, see header) — src: plans/context/B106.md:30,39,182; src/r2318.md:16 — pass: RES-2318 — maturity: raw

counts: sourced=10 gaps_closed=0 gaps_opened=0 plan_ready=no json_writes=0
CLOSE_LINE: 0

## Producer patch row 2309 2026-12-12 05:26 EST
## HADI (RES-2309 check, 2026-12-12 EST)
- **hadi_two_voice_modes**: MISSING / OPEN — no HADI row on the two-voice-modes (mixed/Ravi-only) direction exists. Grep of plans/context/B106.md (297 lines) for `two.voice|voice modes|Ravi-only|mixed.*Ravi|02:57|PLN-P062|overnight` = 0 hits each. Existing `## HADI (RES-2313…)` at plans/context/B106.md:278–286 carries ARC-16/17 ending-scout rows only, not the 02:57 direction. Owed: fetch PLN-P062 §0 / Hadi's exact 02:57 words and paste as a dated HADI row citing Hadi only (src/r2309.md:13,18) — pass: RES-2309 — maturity: raw
- counts: sourced=3 gaps_closed=0 gaps_open=1 plan_ready=no json_writes=0
