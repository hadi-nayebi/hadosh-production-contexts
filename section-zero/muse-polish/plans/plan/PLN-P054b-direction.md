# PLN-P054b — B026–B027: show *why* two numbers make a direction (richer animation for the new B027 line)

Job J0074 · OBSERVE+PLAN · 2026-12-11 · plan only (no live change). Feeds the P054 combine job (Hadi 02:41: independent observe jobs → one combine job → clear updates per part).

**New B027 line (Hadi 02:41, handwritten on the Doc; Ravi wording):**
"Now draw an arrow from the center to each word. Unlike a single number, two numbers start to point in a direction. And a direction fits words and their meanings better than a single value."
Played in Ravi's TTS voice while the part is iterated (P051 makes the take and the time insert). Hadi's clone replaces it in one swap once final.

## 1. What the live picture does now (observed)
Frames: live head via warm_png (wt), scene 157.0–177.0 s. Sheet: `plans/jobs/J0074-p054b-direction/sheet_live_B025-B028.jpg`.
- B026 (160.1–167.2): runabout slides in; size line + runabout ring; solid size column (galleon↔yacht) and recent row (yacht↔runabout). Fine, not touched here.
- B027 now (167.95–171.2 voice): origin dot pops (linear scale keys, scene ≈168.9), then three arrows draw galleon → yacht → runabout (scene ≈169.6–172.1), with **linear measured keys, a head pop and overlap** (B026-030 plan P6/P7, still live).
- **Gap vs the new words:**
  1. Narration says "to each **word**", but no word is on the tray: the boats carry pins only. The viewer has nothing that says these are words.
  2. "A single number" / "two numbers": nothing shows a boat's one value, then its second value. The dashed galleon drop to the size axis (b021-025 `size-axis-galleon`) is there, but it is static and never tied to the words.
  3. "Start to point in a direction": all three arrows draw in one sweep before the idea is said, so the arrow doesn't grow *out of* the two numbers.
  4. "Fits words and their meanings": nothing joins word, arrow and boat (the boat picture stands for the meaning).
  5. "Better than a single value": the single value never steps back, so value and direction look equally important at the end.
- Labels are still the cream plaques here. P048 is turning them into handwriting on the tray, and this plan's word tags use the same ink (§3).

## 2. Design (one event at a time, on its words)
Every time below is a **cue** (scene time, word onset of the stressed syllable measured on the waveform of the placed take) plus an offset. Keys reference cues as `[cue, offset]` (player `time()` accepts cue names in `time`, track keys and signals: player.js l.18, 829–846). **Re-snapping to the clone later means changing about 9 cue numbers, with no key edits.**
Film-local clock: node keys under `/film` are film-local (local = scene − 2.1333; the B026-030 plan header and root `clock_why`). Define each word cue in scene time, plus a local alias `L-<cue>` = `[<cue>, -2.133333]`, and use the `L-` alias in node keys. EXECUTE must prove the alias lands right on one frame before using it everywhere (V9).

Cues (all new, fragment `b026-030.cues`): `w27-center` ("CEN-ter"), `w27-word1` ("word", S1), `w27-single` ("SIN-gle"), `w27-two` ("TWO"), `w27-start` ("START"), `w27-direction` ("di-REC-tion", S2), `w27-words` ("WORDS", S3), `w27-meanings` ("MEAN-ings"), `w27-value` ("VAL-ue").

| # | words | event (what moves) | keys (offset from cue) | why it communicates |
|---|---|---|---|---|
| E1 | "from the **center**" | origin dot appears: scale 0.35→1, opacity 0→1, one smooth ease 0.30 s | starts [center, −0.50], settled [center, −0.20] | the centre is named, so it is there when named (entries ≥0.2 s early, STANDARDS §contiguity) |
| E2 | "to each **word**" | three word tags written in ink on the tray beside each boat: **galleon**, **yacht**, **runabout**. Opacity 0→1 with a left-to-right wipe (mask) 0.35 s each, one chunk with 0.12 s stagger | first starts [word1, −0.55], last settled [word1, −0.10] | makes "word" literal: each boat now *is* a word on the tray. Same handwritten ink as the P048 axis labels, lying in the tray plane |
| E3 | "a **single** number" | galleon's **one value**: the dashed drop from the galleon to the size axis darkens to full ink, and a short ink tick marks its spot on the size axis. Draw 0.45 s | settled [single, −0.20] | one number = one spot on one line, the 1D idea from B011–B020 |
| E4 | "**two** numbers" | galleon's **second value**: dashed line from the galleon across to the history axis, with its own tick. Draw 0.45 s. The two ticks now frame one point | settled [two, −0.20] | the second number joins the first. The point is where both meet |
| E5 | "**start** to point in a **di**rection" | **galleon arrow grows from the centre to that point**: one smooth eased draw, head locked to the tip, head hidden for the first 2 frames (no pop) | draw from [start, −0.15] to [direction, −0.05] (≈0.8 s) | the arrow comes *out of* the two numbers. "Start to point" = it begins at the centre and lands as "direction" is said |
| E6 | "fits **words**" | ink underline under the **galleon** tag, drawn from the arrow tip outward (path draw 0.35 s) | settled [words, −0.10] | ties arrow tip and word into one unit: the direction belongs to the word |
| E7 | "and their **mean**ings" | **yacht arrow** draws (same rules as E5, 0.6 s) | [meanings, −0.30] → [meanings, +0.30] | a second word gets its direction. Yacht tag + boat picture = word + meaning |
| E8 | "better than" | **runabout arrow** draws (0.6 s), starting 0.1 s after E7 ends | [meanings, +0.40] → [meanings, +1.00] | every word now points somewhere. Must end ≥0.2 s before E9 |
| E9 | "a single **val**ue" | the galleon's two value lines and ticks fade to 0 (0.5 s, ease-out). Arrows and tags stay | [value, −0.20] → [value, +0.30] | the single value steps back and the directions remain: shows "better than a single value" |

- **No pulses** in B027: "direction" lands on a still-drawing arrow, and a pulse would break the rule (no pulse on a moving object, rest ≥0.83 s). "Words"/"meanings" name no single resting object. Every mention is carried by an entry or draw landing on its word (same principle as B026-030 §5).
- **Primary events at any moment: 1.** E2 is one chunk with a 0.12 s stagger (precedent: the canoe/kayak pair, 67 ms). E9 starts after E8 ends.
- Tags follow their arrow's opacity from then on (the galleon dims with its arrow at the B029 dim, then all fade with the arrows at the B031 lead-in, local 193.7–194.7). Word and direction stay one unit, and B031's chips take over the words.
- Motion: one eased path per move (player default "smooth" = smoothstep, or the standard 0.4,0,0.2,1 where the player supports it). No measured per-frame keys. All existing linear B027 keys (origin dot, three arrow shafts and heads) are **replaced**.
- **Supersedes B026-030 v2.1 fix 5 for the three B027 arrows only.** P002 must not redo them; its canoe/kayak and yacht-again arrow fixes stand.

## 3. Assets
- 3 word-tag images (galleon, yacht, runabout) typeset with **P048's ink recipe** (`plans/jobs/J0065-traylabels/make_ink.py`, same font, ink colour and irregularity), warped onto the tray plane with `homog.py`, so the tags match the axis handwriting exactly. Path: `system/scenes/assets/opening/muse/b026-030/J<job>-ink-<word>.webp`, registered in the fragment `assets`.
- Size (STANDARDS v1.1 §6): cap ≥34 px at 1280×720 (≥11 CSS px in 412×915 portrait), floor 27 px. Ink on the tray surface ≥7:1 target, floor 4.5:1, every frame, measured with J0065 `contrast.py`.
- Value lines, ticks and underline are **paths** (no image): ink colour of the P048 handwriting, 2.6 px dashed for the drops (matches the word-map rays), 3 px ticks, 2 px underline with a hand-drawn slight curve.
- New nodes live in **b026-030** (`value-marks` group: `galleon-size-drop`, `galleon-size-tick`, `galleon-history-drop`, `galleon-history-tick`; `word-tags` group: 3 images + `galleon-underline`). The existing b021-025 `size-axis-galleon` is not touched (E3 draws a new darker drop over it), so **this job locks b026-030 only**.

Placement starting points (film px; EXECUTE adjusts by collision check V6): origin (687.95, 489.2); galleon arrow tip ≈ (943.5, 333.9) (angle −31.28°, length 299). Galleon tag left of the galleon hull, below the rim. Yacht tag above the yacht. Runabout tag above the runabout. None may overlap the axis labels, the boats, the arrows, the canoe/kayak after their B028 rise, or the B030 pair ellipse.

## 4. Execution list (EXECUTE runs only this)
Prerequisites: P051 merged live (Ravi takes B013–B031 + the B027 time insert sized to the measured take); P048 merged (ink recipe + handwritten axis labels). Branch `muse/sz-p054b-direction` from the current live head; lock b026-030. Then the P054 combine job integrates.
1. Measure the 9 word onsets on the placed B027 Ravi take (waveform, first consonant of the stressed syllable; STANDARDS §1 method). Write the 9 cues + `L-` aliases into `b026-030.cues`. Prove one alias on one frame (V9) before going on.
2. Typeset and warp the 3 ink tags (P048 recipe). Register the assets.
3. Add `word-tags` and `value-marks` nodes with E2–E4, E6 and E9 keys (cue-referenced). Write a short `why` on every node.
4. Replace origin-dot keys (E1) and the three arrow groups' shaft/head keys (E5, E7, E8) with cue-referenced smooth keys: head locked to the tip curve, head opacity 0 for the first 2 frames.
5. Tag opacity follows its arrow (B029 dim, B031 fade). Use the same keys, or a shared track `{"use": ...}`.
6. Update B027 `visual.layers` and `written.on_screen_text` (+ galleon, yacht, runabout) in the fragment beats.
7. Validator. Warm PNG checks (V-list). Proxy B026–B028.
8. Hand the branch + evidence to the combine job (or integrate serially with the 🎬 card "Beat 27: arrows grow out of two numbers" if the combine job isn't running). Rebase on the live head first, never force, HQ untouched, refresh `pipeline/wt`.

## 5. Verification list (VERIFY runs only this)
| V | check | pass |
|---|---|---|
| V1 | validator | 0 errors / 0 warnings / smoothness 0 |
| V2 | each event settled vs its cue (resolved JSON times vs measured onsets) | E1–E4, E6 settled ≥0.10–0.20 s before their word as in §2; E5 lands −0.05 s before "di-REC" (−0.10..0); E9 ends ≤0.30 s after "VAL" |
| V3 | primary events at once | ≤1 (key-overlap table) |
| V4 | motion at 30 fps (warm PNG, B027 window) | one eased path per move; no speed dip ≥30 % mid-path; arrow-head first-frame jump ≤3 px past the shaft tip |
| V5 | tag legibility, every frame from first appearance to fade | cap ≥34 px at 720p and ≥11 CSS px at 412×915; contrast ≥7:1 (floor 4.5) incl. the galleon dim (tags follow their arrow: report the dimmed contrast, which must stay ≥4.5:1 while the narration still needs the word, else tags dim less than the arrow) |
| V6 | collisions | 0 overlaps: tags/ticks vs axis labels, boats, arrows, canoe/kayak after rise, pair ellipse |
| V7 | proxy B026–B028 with the Ravi take, captions + header, watched and listened end to end | each event lands on its words by eye; no pops; music continuous |
| V8 | identity outside B026–B028 (after the P051 shift) | byte-identical frames at 5 sample times before 160 s and after 180 s |
| V9 | cue re-snap test | move `w27-start` +0.30 s → E5 start moves +0.30 s in 2 frames; revert; frames identical to before |

## 6. Effectiveness (before → target)
| metric | before (live) | target |
|---|---|---|
| words on the tray when "each word" is said | 0 | 3 tags, settled before "word" |
| visible single value on "single number" | none tied (static drop) | 1 drop + tick, settled before "single" |
| visible second value on "two numbers" | none | 1 drop + tick, settled before "two" |
| arrow drawn out of the two values on "start to point" | no (drawn before the idea) | yes, lands on "direction" |
| value marks left after "better than a single value" | static drop stays | 0 (faded); arrows + tags remain |
| B027 linear measured keys / head pops | 3 arrows linear, head jumps 18–23 px | 0 / ≤3 px |
| max simultaneous primary events | 3 (B026-030 P7) | 1 |

## 7. Estimates (tldr/STATS.md medians, n, IQR)
| item | category | median |
|---|---|---|
| 1 onsets + cues + alias proof | JSON-1 + CHK | 0:34 + 2:00 |
| 2 three ink tags | IMG-T | no measurement for reuse of P048's script; IMG-T median 33:40 (n=2, 17:55–49:24) is the upper bound |
| 3 tag + value-mark nodes (7 nodes, cue keys) | JSON-M ×2 | 9:00 (4:30 each, n=20, 0:44–9:51) |
| 4 origin dot + 3 arrows rekey | JSON-M ×2 | 9:00 |
| 5–6 opacity follow + beat text | JSON-1 ×2 | 1:08 |
| 7 checks V1–V6, V8–V9 | CHK ×4 | 8:00 (2:00 each, n=75, 1:09–4:45) |
| 7 warm PNG frames + proxy B026–B028 (~20 s of video) | RND-R | 1:23 (n=53, 0:54–5:07) |
| **total** | | **≈ 31 min without the tags**; tags add up to 34 min if P048's script doesn't drop in cleanly |
This plan: PLAN category, 02:42–02:5x (see TIMINGS).

## 8. Risks / notes
- The Ravi take is long (≈35 words). My estimate is ≈12–13 s at Ravi's ~3.0 words/s, vs the current 3.27 s clip. P051 owns the insert. The clone later is ≈9.8 s (syllables ÷ 5.0 + 0.5 s per sentence break, VOICE_FAL corrected rule). Everything here is cue-keyed, so the swap is a cue update, not a rebuild.
- E3/E4 use the **galleon** only (cleanest: big and old = upper right, both drops clear of other marks). Yacht and runabout get directions without the value demo, because doing it three times would starve the pace the other way.
- Ink style depends on P048 landing. If Hadi rejects P048's handwriting, the tags follow whatever replaces it (same recipe).
