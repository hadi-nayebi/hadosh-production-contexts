# PLN-P054c-alike: richer animation for B029–B030 ("larger / more recent" → "one number" → "alike in size and in history")
- stage: PLAN (observe + plan; no scene edits)   - job: J0075 (JOBS.md)   - agent: ravi-sub P054c   - pending job: P054c
- trigger: Hadi 2026-12-11 02:41 ("animation should also get richer a bit to accommodate these new updates"; independent observe jobs feed one combine job). Siblings: P054a (B013–B015 "twice" token), P054b (B026–B027 direction). This plan is one input to the combine job.
- upstream: PLN-values-vs-directions.md (P013) §4 L3 / step 6; P051 (J0069, Ravi-voice build of B013–B031, branch muse/sz-values); STANDARDS.md v1.1
- downstream: combine job (P054 merge of a/b/c) → EXECUTE → VERIFY → integrate with 🎬 card
- stretch: b026-030 (B029, B030); reads b021-025 plane-marks geometry; no root edit except via P051's time insert
- observed on: live head in pipeline/wt (v33 scene state), warm PNG frames 172–195 s, sheet `plans/jobs/J0075-p054c-alike/sheet.jpg`, crop `crop_ellipse_191.5.png`
- started 2026-12-11 02:42:47 EST (real clock)

## 0. The lines this plan animates (wording from Ravi, 02:44 — Ravi-voice draft per Hadi's iteration-voice rule)
- **B029 (unchanged words):** "They point almost the same way. Now look at the yacht. It's larger, and its design is more recent. Its arrow points a different way."
- **B030 (new):** "With one number, we could only say bigger or smaller. With a direction, we can see that the canoe and kayak are alike in more than one way: in size and in history."
  - ≈ 45 syllables ⇒ ≈ 9.0 s speech at 5.0 syl/s + ~0.6 s at the colon ⇒ ≈ 9.6 s vs 6.3 s now. **P051 owns the voice take and the time insert**; every time below is written as an offset from a stressed-syllable onset measured on the placed Ravi take, so it survives the insert and the later clone swap.

## 1. What is on screen now (observed)
Geometry (1280×720, scene time; node times in fragment are local = scene − 2.133):
- Plane: horizontal axis = **size** (label "Size" at right end, y ≈ 489), vertical axis = **history** (up = "Longer history", down = "More recent designs"), origin dot ≈ (688, 489).
- Canoe and kayak: small (left of origin) and long history (above axis); pins ≈ (400–480, 390), boats sit just above the pins on dashed leaders. Their arrows from the origin nearly overlap.
- Yacht: large (right), recent (below axis), pin ≈ (990, 487 → its plane position). Galleon: large, long history, same size column as the yacht. Runabout: small, recent.

Timeline now:
| scene s | beat / words | what moves | finding |
|---|---|---|---|
| 179.4–181 | B029 "They point almost the same way" | kayak + canoe arrows draw (local 177.25 → 179.38 scene) | fine |
| 181.8–182.8 | "Now look at the yacht" | pulse-yacht (local 179.67–180.63) | fine |
| ~183–185 | "It's **lar**ger, and its design is more **re**cent" | yacht swells once on "larger"; **nothing on "more recent"** | the history half of the yacht's claim gets no picture |
| 185.9 | "Its arrow points a different way" | arrow-yacht-again draws | fine |
| 189.6–190.6 | B030 "With one number…" | pulse-kayak + pulse-canoe **at the same moment** (local 187.43) | two pulses at once breaks the pulse rule; and nothing one-dimensional is on screen while "one number" is said |
| 190.5–193.2 | "…alike in more than one way" | pair-ellipse fades in, holds at 0.21 | ring is thin pale-green dashes around the two pins, low contrast against the beige grid (estimated < 3:1; measure in V3), reads as decoration; the picture is otherwise **still for ~3 s** |
| 193.2–195.9 | end of B030 | nothing | still |
- Labels: "Longer history", "More recent designs", "Size" are cream plaques here; **P048 is replacing them with handwritten ink on the tray** (Hadi 02:27). This plan adds **no new text** and must not depend on the plaque look. (STANDARDS §6 still says "solid plaque"; that rule is superseded for tray axis/area labels by Hadi's 02:27 direction — flag for STANDARDS update by P048.)

## 2. Design (one primary event at a time; every move says something)
Idea: the plane already *is* two numbers. "Size" and "history" are the two numbers of each boat. Show each boat's two numbers as its two **components** (dashed drop lines to each axis, the same vocabulary as the B022 size column and B026 solid row), first for the yacht (B029, setup), then lose one of them ("one number", B030 sentence 1), then get both back and match them for the canoe+kayak pair (B030 sentence 2, payoff). Material: plane-marks style (dashed `#604e2d` rays, amber highlight `#c8902e`-family with the soft halo already used for highlights — read exact values from `SPACE3D.md` §6 / existing amber highlight node; do not invent a new colour).

### 2a. B029 — "It's **lar**ger, and its design is more **re**cent" (setup of the component vocabulary)
1. **"LAR-ger"**: keep the existing yacht swell (pulse rule: it is the object named). Add: the yacht's **size component** — a dashed drop line from the yacht's pin straight down/up the plane to the size axis, ending in a small amber tick on the axis — draws in 0.3 s starting 0.2 s before the onset, tick reaches full at onset − 0.02 s.
2. **"re-CENT"** (≥ 0.5 s after "lar-"; check on the take — if < 0.5 s, move the history tick to "de-SIGN"): the yacht's **history component** — dashed line from the pin across to the history axis, amber tick on the axis below the origin ("more recent" side). Same timing rule.
3. Both components fade to 0 over 0.4 s just before "Its arrow points a different way" starts, so arrow-yacht-again is the only event when it draws.
- Effect: the viewer sees once, slowly, that a point on the plane = one value on each axis. B030 reuses exactly this picture, so it is recognised, not taught again.

### 2b. B030 sentence 1 — "With **one num**ber, we could only say **big**ger or **small**er" (the 1D echo)
4. From 0.2 s before "ONE": canoe, kayak and yacht each drop a **ghost dot** (copy of their pin ring, 60 % opacity) straight down/up onto the size axis along a dashed drop line (0.45 s, standard ease, 67 ms stagger canoe → kayak → yacht). At the same time the history axis and the two history labels dim to 35 % and the size axis brightens to full (this is the old "size line" from B009–B020, the 1D picture the viewer remembers; B026 already redraws it as `size-line` — reuse that node's style).
   - Boats and their arrows **do not move** (they are registered to their plane positions; moving them would break the arrows). Only ghosts travel; the real boats dim to 55 % so the line is the figure.
5. **"BIG-ger"**: a short amber double-chevron slides along the size axis from the canoe/kayak ghosts toward the yacht ghost (right), peak at onset − 0.02 s.
6. **"SMALL-er"** (≥ 0.5 s later): the chevron flips and slides back left. This is the only thing one number can say — order on a line.
   - Note on the line the canoe and kayak ghosts sit almost on top of each other **and so would any small boat**: that is the point (one number can't tell them apart from a runabout). The runabout's own ghost is *not* dropped (≤ 3–4 new elements, Cowan; three ghosts are enough).

### 2c. B030 sentence 2 — "With a di**rec**tion, we can see that the **ca**noe and **kay**ak are a**like** in more than one way: in **size** and in **his**tory"
7. **"di-REC-tion"**: ghosts rise back to their pins (reverse of step 4, 0.45 s), history axis and labels return to full, boats return to full; the canoe and kayak arrows brighten to full while every other arrow stays dimmed (they were dimmed at B029). One event.
8. **"CA-noe" / "KAY-ak"**: one pulse each on the boat (named on-screen objects), **only if the two onsets are ≥ 0.5 s apart on the take**; otherwise a single pulse on the pair on "KAY-ak" (rule: never two at once, ≥ 0.5 s apart). This replaces today's simultaneous pulse-kayak + pulse-canoe.
9. **"a-LIKE"**: the pair ring (pair-ellipse) is redrawn as a solid-dash ring in the dark ray colour + amber halo around **the two boats and their pins together** (not just the pins), contrast ≥ 3:1 against the grid, drawn as a sweep (0.4 s) reaching full at onset − 0.02 s. Holds to the end of the beat.
10. **"in SIZE"** (Ravi 02:44 direction): both boats' **size components** draw (drop lines to the size axis, as in step 1) and an **amber bar on the size axis** spans the two landing points — short, because their sizes are close. Bar full at onset − 0.02 s; the lines start 0.2 s before.
11. **"in HIS-tory"** (≥ 0.5 s after "size" — natural at 5 syl/s ≈ 0.8 s; verify on take): both boats' **history components** draw to the history axis and an **amber bar on the history axis** spans the two landing points (high, long history). Size bar dims to 60 % as the history bar lands, so there is one primary event.
12. Hold the ring + both bars ≥ 1.2 s after "history" (STANDARDS §2 landing pause, already in P051's insert), then everything except the ring fades over 0.4 s before the B031 lead-in (the B031 fade at local 5812–5841 frames stays as is).
- Result: the 3 s still stretch becomes the payoff — two components agree (size AND history) ⇒ the arrows point almost the same way. It never says "same meaning" (B032 "Yet both are boats" still holds) and never says values stop mattering.

### 2d. Cue table (relative to stressed-syllable onsets on P051's placed Ravi take; peak = onset − 0.02 s; starts 0.2 s before)
| # | word (stressed syllable) | event | dur | ease |
|---|---|---|---|---|
| 1 | B029 LAR-ger | yacht size component + axis tick (existing swell kept) | 0.30 s | decel |
| 2 | B029 re-CENT | yacht history component + tick | 0.30 s | decel |
| 3 | before "Its arrow" | yacht components fade | 0.40 s | accel |
| 4 | B030 ONE | 3 ghosts drop to size axis, history dims, boats 55 % | 0.45 s + 67 ms stagger | standard |
| 5 | BIG-ger | chevron slides right | 0.30 s | standard |
| 6 | SMALL-er | chevron slides left | 0.30 s | standard |
| 7 | di-REC-tion | ghosts rise, restore, pair arrows brighten | 0.45 s | standard |
| 8 | CA-noe / KAY-ak | pulse(s) per rule | 0.15 / 0.20 s | pulse |
| 9 | a-LIKE | pair ring sweep | 0.40 s | decel |
| 10 | SIZE | pair size components + size-axis bar | 0.30 s | decel |
| 11 | HIS-tory | pair history components + history-axis bar | 0.30 s | decel |
| 12 | end of B030 | fade all but ring | 0.40 s | accel |
Spacing check (to be run on the take): every pair of consecutive peaks ≥ 0.5 s; no event on an object that is moving or entering; object at rest ≥ 0.83 s before it pulses (canoe/kayak have been still since B028).

## 3. Effectiveness metric (BEFORE measured now on live head / AFTER target)
| metric | BEFORE | AFTER target |
|---|---|---|
| B030 seconds with no communicative change on screen | ≈ 3 s (190.5–193.2 nothing new after ring) + ≈ 2.7 s (193.2–195.9) | ≤ 1.5 s anywhere in B029–B030 (landing hold only) |
| Simultaneous pulses in B030 | 2 (kayak + canoe at 189.57) | 0 |
| Spoken claims with a matching picture: "larger", "more recent", "one number", "bigger/smaller", "direction", "alike", "size", "history" | 1 of 8 ("larger") + weak ring on "alike" | 8 of 8 |
| Pair ring contrast vs grid | estimate < 3:1 (pale green dashes) — V3 measures exact BEFORE | ≥ 3:1 every frame |
| Peaks vs stressed onsets | n/a (old take) | all −40…0 ms |
| New on-screen text | — | 0 words |

## 4. Execution list (EXECUTE runs exactly this; starts after P051 merges the Ravi take + insert, rebased on that head)
| step | cat | owns | exact change | depends | verify |
|---|---|---|---|---|---|
| E1 | CHK | — | measure stressed-syllable onsets on the placed Ravi takes (B029, B030) per STANDARDS §1 checklist (waveform/spectrogram, not Vosk word starts) → `onsets.json`; check every spacing in §2d ≥ 0.5 s, record the fallbacks used (steps 2, 8) | P051 merged | V1 |
| E2 | JSON-P | b026-030 cues | add fragment cues `p054c-*` for the 12 events = onset − 0.20 (start) and onset − 0.02 (peak), in the fragment's group clock (derive offset from group `clock`/`time`, currently scene − 2.133, re-read after P051's insert) | E1 | V1 |
| E3 | JSON-M | b026-030 nodes `plane-marks-p054c` group (new, under in-two-numbers-2, follows the plane homography the same way `plane-marks` in b021-025 does) | paths: yacht size/history components + ticks (2a); pair size/history components + two axis bars (2c 10–11); chevron (2b 5–6); three ghost dots + drop lines (2b 4/7). Styles copied from existing `size-column-solid` (dashed rays) and the amber highlight node; widths ≥ 2.6 px, never < 1.5 px | E2 | V2, V3 |
| E4 | JSON-M | b021-025 `history-axis`, `plane-labels`; b026-030 vessels opacity | dim/restore keys for steps 4 and 7 (history axis + its two labels 35 %, boats 55 %), keys at cues only; size axis/size-line full | E2, P048 labels merged (key the new handwritten label nodes, not the plaques) | V2, V4 |
| E5 | JSON-P | b026-030 `pulse-kayak`, `pulse-canoe`, `pair-ellipse` | retime pulses per step 8 (no simultaneity); restyle pair-ellipse per step 9 (dark ray colour + amber halo, encloses boats + pins, sweep reveal) | E2 | V1, V3 |
| E6 | JSON-1 | b026-030 B029/B030 `visual.layers` + `why` | document every new layer with its why (Hadi's JSON-as-director rule) | E3–E5 | V5 |
| E7 | CHK | — | validator 0/0/0; smoothness 0 | E3–E6 | V5 |
| E8 | RND-R | — | warm review proxy B028–B031 (+ insert Δ) 640×360 with captions/header, from the job branch; then after integrate, from live | E7 | V4, V6 |

## 5. Verification list (VERIFY runs exactly this)
| check | method | pass |
|---|---|---|
| V1 | onsets.json vs JSON peak keys | every peak −40…0 ms of its stressed onset; consecutive peaks ≥ 0.5 s; zero simultaneous pulses |
| V2 | warm PNGs every 0.1 s across B029–B030 (≤ 40 frames per call, several calls) | components/ghosts/bars lie exactly on the plane (drop lines meet the axis ± 1 px, follow grid perspective); boats and arrows do not move; no pops (opacity steps ≤ 0.35/frame except sweeps) |
| V3 | contrast measurement on rendered frames (1280×720 + 412×915 portrait screenshot) | pair ring, bars, components, chevron ≥ 3:1 vs adjacent grid pixels on every frame they are meant to be seen; any label touched ≥ 4.5:1 (P048 standard) |
| V4 | proxy watched in motion by the verifier, then by Ravi | one primary event at a time; "one number" visibly reduces to the size line; "size" and "history" each light their own axis for the pair; nothing decorative |
| V5 | validator + json diff | 0/0/0; keys changed only inside B029–B030 (+ the dims on history-axis/labels at the two cues) |
| V6 | still-time metric | longest stretch with no communicative change in B029–B030 ≤ 1.5 s (landing hold) |
| V7 | identity outside B029–B030 windows | ≥ 20 sampled frames byte-identical to the pre-job head (after P051's Δ) |

## 6. Estimates (tldr/STATS.md category medians, n, IQR; no guesses)
| step | category | median (n, IQR) | count | estimate |
|---|---|---|---|---|
| E1 onsets + spacing | CHK | 2:00 (n=75, 1:09–4:45) | 1 | 2:00 |
| E2 cues | JSON-P | 1:11 (n=3, 0:42–3:31) | 1 | 1:11 |
| E3 new marks group | JSON-M | 4:30 (n=20, 0:44–9:51) | 4 sub-sets (yacht comps, ghosts, chevron, pair comps+bars) | 18:00 |
| E4 dims | JSON-M | 4:30 | 1 | 4:30 |
| E5 pulses + ring | JSON-P | 1:11 | 2 | 2:22 |
| E6 docs | JSON-1 | 0:34 (n=4, 0:27–0:35) | 1 | 0:34 |
| E7 validator | CHK | 2:00 | 1 | 2:00 |
| E8 proxy | RND-R | 1:23 (n=53, 0:54–5:07) | 2 | 2:46 |
| VERIFY V1–V7 | CHK | 2:00 | 7 | 14:00 |
| **total** | | | | **≈ 47 min** (IQR-based range ≈ 25–90 min; JSON-M has wide spread) |
Render slot: all checks fast lane / warm server (warm repeat hold 8 s, first call after edit 21–31 s per J0060/J0067).

## 7. Dependencies, risks, blind spots
- **P051** (Ravi takes + time insert) must merge first; this plan must be rebased on that head. If the B030 take differs from the 02:44 wording, E1 re-derives cues; design holds as long as "one number", "bigger/smaller", "direction", "alike", "size", "history" remain.
- **P048** handwritten labels: E4 must key the new label nodes; if P048 is not merged, dim the plaque nodes and P048 must carry the keys over.
- **P054b** (B026–B027) may add its own component picture at "two numbers make a direction"; the combine job must keep one vocabulary (dashed components + amber bars) across b and c — recommend P054b reuse §2a's component style so B027 → B029 → B030 build on one picture.
- The two "LAR-ger"/"re-CENT" and "CA-noe"/"KAY-ak" spacings are unknown until the take exists; fallbacks written in steps 2 and 8.
- Pair-ellipse BEFORE contrast was judged by eye on a crop; V3 measures the exact number.
- I did not render a prototype of the new marks (plan only).

## 8. Proposals for Hadi
None. All choices follow his direction (richer animation for the new lines, "in size"/"in history" lit per axis) and STANDARDS; he judges in the full video.
