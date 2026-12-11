# PLN-b016-020: B016–B020 coherence, continuity and legibility fixes (instruction + execution + verification)
- stage: PLAN · job: J0004 · agent: c1639f51 (PLAN worker)
- upstream: `~/workspace/section-zero/polish/b016-020/PLAN.md` (Drive https://drive.google.com/file/d/17kaVjzBxummlhCmjyfN2_-s9MJpVW8fH/view) · OBS motion-meaning B001–035 §1, §3 rows 37–56 + 73, §4 (Drive https://drive.google.com/file/d/1Bx4FTr-WmACbeV8QtfEIifS0wUpTK-uZ/view)
- downstream: EXE-b016-020 (executor) → VER-b016-020 → CND
- stretch/scope: B016–B020, film 83.412–123.578 s (+ hand-off check to 128.4 s); one separate row in B035 (225.8–228.8 s)
- branch/commit: read from muse/section-zero-polish v18 a7e1b7a (scene blob 904917d); plan doc on muse/sz-plans
- started 2026-12-10 22:18:50 EST · finished 2026-12-10 22:43:06 EST

## 0. How to apply (read first)
- Every step is keyed by **node id / track / key**. Apply each to **whichever file owns the node (monolith `system/scenes/section-zero-b001-035.final.json` or, after the split, the fragment named below)**. Owners per `split_config.section-zero.json`: `teaching` clock = **root** shell; `folding-rule`, `ruler-cast-shadow` = **b011-015** (child of `station-yacht`); everything else in B016–B020 = **b016-020**; `speedboat-ring-pulse` (under `film/word-map`) = owner of `word-map` (b031-035 expected; executor confirms with split_config). Take the matching locks.
- Implement as **one idempotent Python patch script** keyed by node id: for each step, `assert` the OLD value quoted here (or "already NEW" → skip), then write NEW. Second run must be a no-op (diff empty).
- **Time bases** (verified in player.js): node tracks/cues inside `teaching` use **teaching-local** time; signals (`signals.*.at`) and `audio` use **real film time** (player passes the top-level G unchanged to every child, line 478; signals are sampled at G, line 429). Track keys without a mode use `smooth` (smoothstep) easing (player.js line 89–100).
- Conversions used below. parent-local (the `teaching` clock's input) = real − 2.1333. With the NEW clock: teaching-local = real − **3.5667** for real 82.23–97.65; − **3.4** for 99.05–104.85; − **2.8667** for 107.15–113.57; − **2.5** for 115.30–128.33 (ramps between are static windows, §3 D3).
- Frame f = real × 30.

## 1. Goal
Make B016–B020 objectively better with no taste questions (Hadi 22:15 EST: decide by common sense, best practice and standards). Remove extraneous and confusing motion, fix the rim crossings and the jolt, make the teaching clock continuous, make every text frame legible, make the trial motion read correctly ("left = smaller, right = larger"), add pulses only where the narration names an object, and keep the B021 hand-off continuous.

## 2. Standards cited (plans/STANDARDS.md + external)
- S1 **No rim crossings**: props leave and enter inside the tray (Hadi's rule; the same fix as B011–015).
- S2 **Material exit/enter**: exit 195–225 ms with accelerate ease; enter 225–300 ms with decelerate ease; one continuous eased path, no piecewise-linear jolts (animation principles: slow-in/slow-out).
- S3 **Mayer coherence principle**: remove extraneous material. **Signaling principle**: one cue per spoken mention (the 103-study meta-analysis cited in STANDARDS §3).
- S4 **Pulse rule** (scene story.rules / STANDARDS §3): peak = stressed-syllable onset − 20 ms; amount 0.10, attack 0.15 s, release 0.20 s; one pulse per mention; pulses ≥ 0.5 s apart; never two simultaneous events; never pulse an object that is already moving or entering. Sync tolerance ITU-R BT.1359 ±45 ms.
- S5 **WCAG 2.x SC 1.4.3**: text contrast ≥ 4.5:1 on every frame.
- S6 **Continuity**: no one-frame pops; a clock never steps inside one frame; audio stays at film time.
- S7 **Material progression**: boats stay thick die-cut stickers through B020 (unchanged by this plan).

## 3. Decisions (all objective, each with its reason)
- **D1 Brass rule exit** (coordinator 1). Today x slides 0→1020 at real 84.52–85.53 across the tray rim. NEW: x stays 0; after the hinges finish folding (real 84.53), the whole `folding-rule` group fades 1→0 over 0.25 s (real 84.52–84.77, local 80.9533–81.2033). Reason: S1 + S2 (exit duration 195–225 ms, rounded to the 0.25 s grid already used in the stretch). The shared lift `brass-rule-height` (419→399) is unchanged.
- **D2 Size-guide entry** (coordinator 2). Today the guide rises from y 755 (below the rim) and covers the 2/4/8 numerals with a jolt at 85.10–85.13. NEW: first the numerals and the equal-unit rule fade out over 0.25 s (real 85.73–85.98, ending exactly at their existing span end [size-suppose,0.08]); then the guide fades in place, opacity 0→1 over real 85.98–86.28, with y settling from 421 to 409 (12 px) over 85.98–86.33 (smoothstep), x fixed at 298. Reason: S1, S2, S6 (the numerals currently vanish on their span end behind the rising guide; with an in-place fade they need their own exit or they would pop).
- **D3 Teaching clock** (coordinator 3). Today's steps, in real time: a hold 82.23–83.37 then a 1.1667 s jump; +0.1667 at 98.60; +0.5333 at 106.13; +0.3667 at 113.93; a freeze 122.93–128.33. NEW: each step becomes a **linear ramp across a window where nothing in the teaching subtree animates** (checked by sampling every track at every frame in the window: `/tmp/plan016/win.py`). Content outside the windows keeps its exact real time (each ramp ends on the same offset as today), so voice sync is untouched. Audio is film-time and not driven by this clock.
  - D (hold+jump): delete keys [81.25,78.6667] and [81.2666,79.833333] → slope 1 from [80.1,78.6667] to A (window local 78.67–79.83 is static).
  - A: real 97.65–99.05 (local 94.0834–95.65), slope 1.119.
  - B: real 104.85–107.15 (local 101.45–104.2834), slope 1.232.
  - C: real 113.57–115.30 (local 110.70–112.80), slope 1.212. (It starts after `recap-green-galleon` finishes at local 110.6533.)
  - The **terminal freeze is KEPT**. `teaching-surface` ends at cue closing-cut (local 120.4667), so unfreezing it would pop the whole surface off at real 122.97. The freeze holds the B020 end frame until `teaching-handoff` fades it at real 128.0–128.3. The redundant middle key [121.4333,120.433333] is deleted (it is collinear).
  - Windows A–C are static only after D6/D9 delete the shoe, pickup, marks, glints and rim-reads and D8 rewrites the arrows. So the clock step runs **last**.
- **D4 Yacht plaque contrast** (coordinator 4). Today two 0.2 s cream↔green cross-fades (real 107.90–108.07 and 109.60–109.77) dip to 3.6:1. NEW: **cut on action**, using hold keys, exactly on the frame the "4" tag lands (real 107.97) and the frame it lifts (real 109.60). Each frame is then fully cream (10.5:1) or fully green (7.5:1). The node gets `deliberateCut` with this reason. Reason: S5. A cut on action is standard editing practice; the tag's own motion masks the change.
- **D5 Galleon label vs marker ring** (coordinator 5). The label is half-hidden only because the carriage drops 66 px (y 0→66) for the pickup. With D9 that drop is gone: carriage y stays 0, so the label's visible bottom (screen y 407.3) is always 59 px above the ring top (466). No size change. Reason: the label stays at plaque height, the same as the other two.
- **D6 Stamp removal** (coordinator 6). Delete `trial-spring-die`, `trial-left-mark`, `trial-right-mark` (each with its impression and glint children) and `trial-ceramic-contact`. Reason: S3 (they read as minus signs and are never narrated; Hadi flagged them at 21:59).
- **D7 Trial positions** (coordinator 7, **values revised, see the deviations in §9**). Guide-local x is used for the index; the carriage moves by index − 660.
  - Left trial **560** (screen 858): label visible x 775.7–941.7 clears the yacht label (visible to 765) by 10 px. The old 288 put the galleon label on top of the yacht and canoe labels.
  - Right trial **712** (screen 1010): label visible right edge 1093.7, which is inside the guide (1097.5) and the tray inner wall (about 1105). 725–735 would push the label over the tray wall (an S1 violation). 712 is 52 px right of the stop at 660, so "right of the stop" reads clearly.
  - Timing: left 660→560 at real 99.6167–100.7333 (after "left" 99.513, before "smaller" 101.013). Right 560→712 at real 102.30–103.15 (starts on "right" 102.283, lands on "larger" 103.153). Return 712→660 at real 104.20–104.70 (on "Both" 104.163). The B019 snap is deleted. `registered-stop-galleon` stays at opacity 1 (the home reference stays visible).
- **D8 Arrows** (coordinator 8). Keep the B017 opening of both wings (unchanged). Left wing: stays at full shape (delete the 0.554 shrink and stretchY 0.55); closes 1→0 over 0.2 s right after the left move lands (real 100.73–100.93). Right wing: closes 1→0 at real 99.40–99.60 (the left move is about to start), reopens 0→1 at real 102.10–102.30 (0.2 s before the right move), and closes at real 103.15–103.35 after arrival. The return gets no arrow (it is a reset, not a trial). Reason: an arrow at full, consistent shape points in the direction of travel; no stubs.
- **D9 Pickup/shoe** (coordinator 9). Delete `trial-telescoping-pickup` and `trial-brass-shoe` (with their children) and carriage y. The label is visible in place the whole time, so nothing pops.
- **D10 B019 order cue and register** (coordinator 10, **adapted after the B021 check**). B021's baked 3D hand-off frames (`two-size-rail` = cer-b21-size-rail 8–76, `two-era`, `two-guide`) visibly contain the **register with its three keys, the keeper latch, the date tag with its red ribbon, and the oak/key folio (atlas)**. The teaching set cross-fades into them at real 128.0–128.3 (checked: frame b016-020/f6/03720 and the asset images). So the register **stays**; removing it would make it fade in from nothing during the hand-off.
  - What changes: the register no longer rises from y 430 (screen 839, off-tray, a third rim crossing found by this plan). It fades in place: y 53, x 0, opacity 0→1 over 0.3 s at real 110.04–110.34.
  - The ONE order cue is the existing reader travelling canoe→galleon along the register (local 108.58–110.40, real 111.45–113.27; it is under way on "order" 111.947). The keys turning green on contact are part of that same motion.
  - Deleted: the three `recap-rim-read-*` sweeps (decorative, S3) and the reader's 38 px overshoot and return (`recap-reader` x keys after recap-size). No guide pulse is added, since the reader travel already is the cue (S4: one cue per mention).
- **D11 B020 keeper, ribbon, atlas** (coordinator 11, **adapted after the B021 check**). All three are baked into B021's frames (see D10), so all three **stay**. The atlas is also narrated ("map", 115.62, entry at real 115.35).
  - The keeper lands on "size" (closing-size, real 119.91; onset 119.945). Remove only its brightness overshoot 1.07 (a decorative flash).
  - The ribbon unfurl starts on "era" (closing-era, real 120.53; onset 120.52), so it becomes the single "era" event.
  - Delete the leaf flutter (turn 0→18.5→0) and the leaf brightness bump at closing-era, plus the folio shadow's matching keys. Today they are a second simultaneous motion on "era".
  - Fully removing the keeper, ribbon and atlas would require re-rendering the B021 assets: this goes to the coordinator as a separate asset job (§8).
- **D12 Pulses** (coordinator 12, applying S4):
  - B017 "GALleon" (onset 92.187): **SKIPPED**. The date tag (`era-folio-carrier`) starts dropping onto the galleon at real 92.20 on the same word, so a pulse would be a second simultaneous event (S4).
  - B017 "this SIZE line" (onset 95.862): pulse `pulse-guide-b017`, at 95.692 → peak 95.842, on `ordinal-guide-body` + `ordinal-guide-shadow` **stretchY** with origin [0.5,0.5] (the guide swells vertically about the rail; horizontal growth would push it toward the tray wall). It replaces the decorative groove glint (`era-reading-groove` + `era-groove-reflection`, deleted).
  - B020 "GALleon's" (word start 119.305; the energy onset 119.245 catches "the", so 119.30 is used): pulse `pulse-galleon-b020`, at 119.13 → peak 119.28, on `rank-print-galleon` + `rank-print-galleon-contact-shadow`, scale with origin [0.5,1] (it grows from its base; the `rank-entry-galleon` group is not touched, which keeps its approved entry rotation).
  - B020 "era" (onset 120.52): **no pulse**. The ribbon unfurl is the era event (D11), and one event per mention applies.
  - Onsets come from forced alignment (vosk) of the placed clean voice clips, refined to the waveform energy onset (the same method as b011-015/pulses.py). Results are in `/tmp/plan016/align_file.json`.
- **D13 B035 speedboat double pulse** (coordinator 13). Node `speedboat-ring-pulse` (film/word-map, span 225.8–228.7667) pulses twice. No "speedboat" is spoken in 225.8–228.8 (the nearest are B034 221.518 and B035 229.958), so per the rule there is **no pulse**: delete the node.
- **D14** The music jump at 121.5 s is **out of scope** (job F10).

## 4. EXECUTION LIST
Times are teaching-local unless marked "real". "Delete keys t>X" means delete every key whose resolved time is greater than X. Run the steps in this order; step 15 (clock) runs last.

| step | category | node ids / track | exact change (keys, times, values) | depends on | verify-by item # |
|---|---|---|---|---|---|
| 1 | JSON-M | `folding-rule` (owner b011-015) .x / .opacity | Delete the track `x` (assert old: first key [80.9533333333,0], last value 1020). Add `opacity: [[80.9533333333,1],[81.2033333333,0]]`. Leave `y` (use brass-rule-height) and the children (incl. `ruler-cast-shadow`, which inherits the group opacity) untouched. | – | 4, 5 |
| 2 | JSON-M | `yacht-numeral`, `canoe-numeral`, `galleon-numeral` .opacity; `equal-unit-rule` .opacity | Numerals: append `[["size-suppose",-0.17],1],[["size-suppose",0.08],0]` to their existing opacity keys (assert they end with `[["value-N",0.075],1]`). `equal-unit-rule`: add `opacity: [[["size-suppose",-0.17],1],[["size-suppose",0.08],0]]` (assert it has no opacity today). | – | 6 |
| 3 | JSON-M | `ordinal-guide` .x/.y/.opacity; `ordinal-guide-shadow` .x/.y/.blur | `ordinal-guide`: delete `x` (box x is 298). Set `y: [[["size-suppose",0.08],421],[["size-suppose",0.43],409]]` and `opacity: [[["size-suppose",0.08],0],[["size-suppose",0.38],1]]` (assert old y = [[size-more,755],[[size-suppose,0.03],409]]). Shadow: x 1.5, y 3.0, blur 1.5 as constants (its final entry values; assert old keys). | – | 6 |
| 4 | JSON-1 | delete nodes | Delete `trial-spring-die`, `trial-left-mark`, `trial-right-mark`, `trial-ceramic-contact`, `trial-telescoping-pickup`, `trial-brass-shoe` (all with children), and `era-reading-groove` (with `era-groove-reflection`). After deletion, assert that no id from this list appears anywhere in the scene. | – | 1, 10 |
| 5 | JSON-M | `trial-single-word-carriage` .x/.y | Delete `y`. In `x`: assert key [96.2167,0] exists; delete keys t>96.2167; append `[97.3333,-100],[98.9,-100],[99.75,52],[100.8,52],[101.3,0]`. | 4 | 7, 8, 11 |
| 6 | JSON-M | `ordinal-index` .x | Assert key [96.2167,660.0] exists and the last key is [107.0,660]. Delete keys t>96.2167; append `[97.3333,560],[98.9,560],[99.75,712],[100.8,712],[101.3,660]`. (Real: left 99.62–100.73, right 102.30–103.15, return 104.20–104.70; the 109.57 snap is gone.) | 5 | 7, 11 |
| 7 | JSON-1 | `registered-stop-galleon` .opacity | Delete the track `opacity` (constant 1). Assert old = 4 keys at trial-pickup/recap-and. | 4 | 7 |
| 8 | JSON-M | `era-travel-left` .stretchX/.stretchY; `era-travel-right` .stretchX | Left: keep keys t≤95.3 (assert the last kept key is [95.3,1.0]), delete the rest, append `[97.3333,1.0],[97.5333,0.0]`; delete `stretchY`. Right: keep keys t≤95.3 (assert [95.3,1.0]), delete the rest, append `[96.0,1.0],[96.2,0.0],[98.7,0.0],[98.9,1.0],[99.75,1.0],[99.95,0.0]`. | 6 | 9 |
| 9 | JSON-1 | `recap-recognized-yacht` .opacity + flag | Set `opacity: [[["recap-identify",0.0667],0],[["recap-identify",0.07],1,"hold"],[["recap-and",0.04],1],[["recap-and",0.0433],0,"hold"]]`. Add `"deliberateCut": "cut on action: plate swaps on the frame the 4 tag lands/lifts; a cross-fade dipped text contrast to 3.6:1 (WCAG 1.4.3)"`. Assert old = 4 keys [recap-identify,0]…[[recap-and,0.24],0]. | – | 12 |
| 10 | JSON-M | `recap-order-register` .x/.y/.opacity; `recap-register-shadow` .x/.y/.blur | Register: `x: 0`, `y: 53`, `opacity: [[["recap-assign",0.12],0],[["recap-assign",0.42],1]]` (assert old y starts [[recap-assign,0.12],430]). Shadow: x 55, y 2, blur 1.5 constants (assert old keys). | – | 13 |
| 11 | JSON-1 | delete nodes; `recap-reader` .x | Delete `recap-rim-read-canoe`, `recap-rim-read-yacht`, `recap-rim-read-galleon`. `recap-reader` x → `[["recap-size",-32],[["recap-size",0.22],0]]` (delete the 38 px overshoot/return; assert the old 6 keys). Keep `recap-reader-index` x (the order cue). | – | 13, 14 |
| 12 | JSON-M | `closing-keeper` .brightness; `era-dated-leaf` .turn/.brightness; `era-folio-shadow` .turn/.y/.blur | Keeper brightness → `[["closing-size",0.74],[["closing-size",0.4],1]]`. Leaf turn and shadow turn: delete keys [118.2733333,18.5] and [118.6433333,0] (the last key stays [118.0333333,0]). Shadow y: delete [118.2733333,-41] and [118.6433333,-46]. Leaf brightness: delete the 3 keys after ['closing-era',1]. Shadow blur: delete the 2 keys after ['closing-era',1.6]. | – | 14 |
| 13 | JSON-P | `signals` (owner b016-020); `ordinal-guide-body`, `ordinal-guide-shadow` .stretchY + origin | Add signal `pulse-guide-b017`: `{"type":"pulse","at":[95.692],"amount":0.1,"attack":0.15,"release":0.2,"mention":"B017 \"this SIZE line\"","sync":"peak = onset 95.862 − 20 ms (vosk + energy onset of placed clip v17)"}`. On both nodes: `"origin":[0.5,0.5]`, `stretchY: {"base":1,"add":[{"signal":"pulse-guide-b017","out":"scale","gain":1}]}` (assert neither node has stretchY/scale/origin today). | 3, 4 | 15 |
| 14 | JSON-P | `signals`; `rank-print-galleon`, `rank-print-galleon-contact-shadow` .scale + origin | Add signal `pulse-galleon-b020`: `{"type":"pulse","at":[119.13],"amount":0.1,"attack":0.15,"release":0.2,"mention":"B020 \"the GALleon's\"","sync":"peak = word start 119.305 − 20 ms (vosk, placed clip v20)"}`. On both nodes: `"origin":[0.5,1]`, `scale: {"base":1,"add":[{"signal":"pulse-galleon-b020","out":"scale","gain":1}]}` (assert there is no scale/origin today). | 11 | 15 |
| 15 | JSON-M | `teaching` .clock (owner **root**) | Assert the 12 old keys from [80.1,78.6667] on, exactly: `[80.1,78.6667],[81.25,78.6667],[81.2666,79.833333],[96.4333,95.0],[96.4667,95.2],[103.966667,102.7],[104.0,103.266667],[111.766667,111.033333],[111.8,111.433333],[120.8,120.433333],[121.4333,120.433333],[126.2,120.433333]`. Replace them with `[80.1,78.6667],[95.5167,94.0834],[96.9167,95.65],[102.7167,101.45],[105.0167,104.2834],[111.4333,110.70],[113.1667,112.80],[120.8,120.433333],[126.2,120.433333]`. Keys before 80.1 are unchanged. | 4, 8, 11 | 2, 3, 16 |
| 16 | JSON-1 | delete node `speedboat-ring-pulse` (film/word-map; owner of word-map) | Delete the node (assert time [225.8,228.766667] and why "…pulses twice…"). `ray-speedboat-amber-ring` is untouched. | – | 17 |
| 17 | CHK | whole scene | Run the validator (0 errors / 0 warnings) and `scene_motion.py` (smoothness 0), run the patch script a second time (no diff), then commit on the stretch branch. | 1–16 | 1 |

## 5. VERIFICATION LIST (30 fps; f = real×30; compare BEFORE = v18 a7e1b7a render, AFTER = patched)
1. **Validator + script.** `validate_scene.py` gives 0 errors / 0 warnings / smoothness 0. A second run of the patch script leaves the file byte-identical. No dangling cue, asset or signal reference. PASS = all three.
2. **Audio untouched.** md5 of the scene's `audio` array (canonical JSON) BEFORE = AFTER, and every voice clip `start` is unchanged. PASS = identical.
3. **Clock.** Sample the NEW map at every frame from real 80 to 130. PASS = monotonic non-decreasing; max per-frame advance ≤ 1.25/30 s; zero steps; teaching-local equals the OLD map (±0.0005 s) at every frame outside windows D/A/B/C and the 122.93+ freeze. Pixel check: frames 2467–2501 (D), 2930–2972 (A), 3146–3214 (B) and 3407–3459 (C) are pixel-identical to frame 2467 / 2930 / 3146 / 3407 in the tray region, apart from the deliberate pulses, which are absent there (mean abs diff ≤ 0.5/255). Frames 2467–2501 AFTER = BEFORE (md5).
4. **Brass rule no rim crossing.** Frames 2535–2560 (84.50–85.33): the rule's alpha bbox stays within the tray inner rim (x ≤ 1105). Its opacity reaches 0 by f2543 (84.77): no rule pixels at f2544. PASS = 0 frames outside the rim.
5. **Brass rule exit smooth.** The frame-to-frame mean abs diff over the rule bbox, f2535–2545, has no single frame > 2× its neighbours' mean. PASS = no spike.
6. **Numerals out, guide in, no jolt.** f2571–2591 (85.70–86.37): numerals visible at f2571 and gone at f2580 with monotone fade; no guide pixels before f2579; guide y measured from its top edge is monotone from 421±1 to 409±1 by f2590, never below its final value; frame diff curve has no spike > 2× neighbours (BEFORE: 0.3→1.5→0.7). Guide bbox inside the rim on every frame. PASS = all.
7. **Trial positions.** Galleon label alpha-bbox centre x: f3022 (100.73) = 858±2; f3095 (103.15) = 1010±2; f3141 (104.70) = 958±2. Its right edge is ≤ 1097 on every frame of f3060–3141. At f3022 its left edge is ≥ the yacht label's right edge + 8 px. `registered-stop-galleon` is visible (opacity 1) on f2988–3300. PASS = all.
8. **Label never drops.** The label's top y is constant (±1 px) over f2970–3330. PASS = constant.
9. **Arrows.** From JSON sampled at every frame, real 96.7–104.8: each wing's stretchX is in {0,1} except during ≤0.2 s transitions, and a transition only happens at the times in D8. The right wing is ≥0.95 during 102.30–103.15; the left wing is ≥0.95 during 99.62–100.73; both are 0 during the return 104.20–104.70. PASS = all.
10. **Removed props absent.** None of the ids from step 4 is in the scene. At f3022, f3100 and f3204 (106.8 s), a crop of the guide rail at screen x 820–1060 shows no dent/die/pickup pixels (diff vs f2990 rail crop ≤ 2/255 mean outside the label and arrow bboxes). PASS = 0 marks.
11. **No snap.** The `ordinal-index` x sampled from local 101.3 to its span end is constant at 660. Frames 3280–3300 show diff ≤ 0.5/255 in the index region. PASS = 0 moves after 104.70.
12. **Yacht contrast.** On every frame f3230–3300, crop the yacht plaque text and compute the WCAG contrast of text vs plate (luminance of the darkest 10% text pixels vs the median plate pixels). PASS = min ≥ 4.5:1 (BEFORE 3.6:1), and the plate swaps within one frame at f3239/3240 and f3288/3289.
13. **Register in place.** Register y is constant (53 guide-local) over its span. Its opacity is 0 at f3301 (110.03) and 1 at f3311 (110.37). Its bbox is inside the rim on every frame. No rim-read sweep pixels during f3330–3410. PASS = all.
14. **One event per mention (B019–B020).** With inv.py on the AFTER scene, count animated objects within ±0.25 s of each onset: "order" 111.947, "map" 115.62, "galleon's" 119.30, "size" 119.945, "era" 120.52. PASS = ≤ 1 event each (reader travel; atlas entry; galleon pulse; keeper landing; ribbon unfurl), and no leaf turn or keeper brightness overshoot.
15. **Pulse sync.** Signal peak = at + 0.15: `pulse-guide-b017` 95.842 (onset 95.862), `pulse-galleon-b020` 119.28 (onset 119.30). |peak − (onset − 0.020)| ≤ 0.005 s. In the render, the max height of the guide is at f2875 (95.83) ±1 frame and the max galleon size at f3578 (119.27) ±1 frame, with scale ≈ 1.10 ±0.01. Pulses are ≥ 0.5 s from any other event on the same object. PASS = all.
16. **B021 hand-off continuity.** f3836–3852 (127.87–128.40): register, keys, keeper, date tag + ribbon and atlas are visible in the 2D frame at f3838. The per-frame diff during the cross-fade is ≤ the BEFORE value +10% (no object appearing from nothing). The B020 end frame (f3700) AFTER differs from BEFORE only in the removed items (rim-reads, which are gone by then anyway) and the reader position (same final x). PASS = all.
17. **B035.** `speedboat-ring-pulse` is absent. Frames 6774–6864 (225.8–228.8) differ from BEFORE only within the ring bbox (screen 745–777, 557–577). PASS = no other pixel changes.
18. **Untouched ranges.** md5 of sampled frames (every 30th frame 0–2460, plus f3870–6750 and 6870–7190) AFTER = BEFORE. PASS = 100% identical.
19. **Owner's-eye check.** Live player screenshots at 412×915, every 1 s from 83 to 128 s plus 225–230 s, and a short proxy clip played in motion: no pops, no rim crossings, all text legible. PASS = no defect seen.

Count: **19 verification items**.

## 6. EFFECTIVENESS (BEFORE → AFTER target)
| observation | BEFORE | AFTER target |
|---|---|---|
| Rim crossings in B016–B020 | 2 (brass rule 84.8–85.3; guide entry 85.1–85.9) + 1 found here (register rise from y 839, 110.0–110.9) | 0 |
| Guide-entry jolt | frame diff 0.3→1.5→0.7 at 85.10–85.13 | no spike > 2× neighbours |
| Teaching-clock steps/holds | 4 (1.17 s hold+jump, 0.17, 0.53, 0.37 s) | 0 steps; max slope 1.23 in static windows |
| Yacht plaque min contrast | 3.6:1 | ≥ 4.5:1 every frame (cream 10.5 / green 7.5) |
| Marker ring hidden by galleon label | half hidden 99.5–110 s | fully visible (label bottom 59 px above ring) |
| Right trial vs stop | x 632 < stop 660 (reads "left") | 712 > 660 (+52 px), inside rim |
| Left trial collision | galleon label over yacht/canoe labels at x 288 | 560: ≥ 10 px clear |
| Dents/die at 106.8 s | 2 marks + die + 2 glints | 0 |
| B019 snap | 1 (109.57) | 0 |
| Arrow irregularities | 2 (0.55 shrink; 13 px stub) | 0 |
| Confusing/decorative motions (OBS rows 41, 43, 45, 47, 48, 49, 51, 52, 53, 54, 55, 56) | 12 | 3 kept on purpose (register, keeper, ribbon: baked into B021 assets; see §8), each fixed to one clean motion; 9 → 0 |
| Pulses on named objects | 0 | 2 pulses (size line, galleon's) + order cue (reader travel) + era cue (ribbon); 0 double events |
| B035 speedboat double pulse | 2 | 0 |

## 7. Estimate (STATS.md medians only, updated 22:09:26 EST)
- JSON-M ×9 (steps 1, 2, 3, 5, 6, 8, 10, 12, 15) × 0:22 = 3:18
- JSON-1 ×5 (steps 4, 7, 9, 11, 16) × 0:34 = 2:50
- JSON-P ×2 (steps 13, 14) × 0:42 = 1:24
- RND-R: 51 s of video (83–129 s + 225–230 s) × 5.0 s/s = 4:15 (one BEFORE and one AFTER proxy are needed; the BEFORE may already exist, otherwise × 2 = 8:30)
- CHK ×8 grouped checks (items 1–3, 4–6, 7–11, 12, 13–14, 15, 16–18, 19) × 1:20 = 10:40
- PUSH ×1 × 0:16
- **Total ≈ 22:43** (≈ 27:00 if the BEFORE proxy must be rendered). The VM was at load 45–70 earlier with failed renders, so renders are the risk; these are medians, not a promise.

## 8. Risks / not in this plan
- **Scene split landing mid-run**: every step is keyed by node id and the script asserts old values, so it works on either layout. Step 15 needs the **root** lock and step 1 the **b011-015** lock. If the split lands between steps, re-run the script; it is idempotent.
- **B021 hand-off**: the register, keeper, ribbon and atlas are KEPT because B021's baked frames contain them. **Follow-up asset job (recommended to the coordinator)**: re-render `cer-b21-size-rail`/`two-era`/`two-guide` frames 8–76 without the register, keeper and ribbon. Only after that can D10/D11 remove them as originally intended. Nothing removed by this plan appears in B021 (the rim-reads, die, marks, pickup and groove are all gone well before 128.0).
- **Clock windows** were verified static on v18 with `win.py`; if any other job adds animation inside local 94.08–95.65, 101.45–104.28 or 110.70–112.80 before this runs, re-check (verify item 3 catches it).
- **Found, not in this plan**: `era-folio-carrier` has its own clock that skips 0.333 s at real ≈93.50 (the start of the leaf unfurl). It needs its own observation and fix.
- **Out of scope**: the music jump at 121.5 s (F10).

## 9. Deviations from the coordinator's decisions (all objective)
1. Right trial 712, not 725–735: 735 puts the label over the tray wall (S1).
2. Left trial 560, not 288: 288 overlaps the yacht and canoe labels.
3. B017 "galleon" pulse skipped: the date tag lands on the same word (S4: never two simultaneous events).
4. B019 order cue = the existing reader travel along the register, not the guide index (the index arrow body is invisible after 97.03) and not a guide pulse; the register stays (B021 dependency).
5. B020 keeper, ribbon and atlas kept (B021 dependency); "era" cue = the ribbon unfurl, not a pulse.
6. The terminal clock freeze is kept: unfreezing would pop the surface off at 122.97.

finished: 2026-12-10 22:43:06 EST (PLAN worker c1639f51)
