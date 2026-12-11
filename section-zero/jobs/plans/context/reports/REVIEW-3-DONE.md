# REVIEW-3-DONE — review of CTX-P-B036-R3 + CTX-AUD-B036-ONS + CTX-ASSET-B037-R2

**Reviewer:** REVIEW-3-DONE · **Start:** 13:29:16 EST · **End:** 13:31 EST · **~1.8 min** · **json_writes=0**
**Row:** 2008 flipped to done. Previous attempt at this batch timed out with only .review-started markers touched and no report/rows; markers were removed by the dispatcher before this review, so this is the first real review of all three jobs.

## CTX-P-B036-R3 (P frames, B036) — effective=YES, 5/5 OK, 0 wrong

Re-verified from sources, not the report:
1. ✅ R2 mp4 reused, 7.5 s / 15 frames / 2 fps / 640×360 — ffprobe: duration 7.500000, nb_read_frames 15, 640×360, r_frame_rate 2/1; render.log "15 frames in 5.8s". Covers live 250.635–258.135 (15 frames × 0.5 s from 250.635).
2. ✅ 15 ours frames + sheet with 15 cut frames, voice-aligned film−cut 12.25 — 15 ours_*.jpg exist; sheet-ours-cut.jpg 2400×204, top row labelled 250.63–257.63, bottom row 238.0–245.0; CLOCK.md row B036 gives film−cut 12.25. Minor note, not wrong: cut_244x_ has 5 files, report says 3 fresh frames (244.0/244.5/245.0) — the 3 claimed frames are the ones labelled on the sheet.
3. ✅ Hand-off wrong at same story moment — pair_0.jpg looked at full size: left (cut@238.0) flat map FULL with all 12 name chips + "Longer history"/"More recent designs"; right (ours@250.635) ghost labels over tilting tray, tray edge-on, no map/chips. Sheet confirms map/chips appear in ours only ~251.1–251.6.
4. ✅ Camera end pose early + cut 245.0 is a jump — pair_2.jpg: left (ours@255.635) settled low-angle end pose, window full behind, tray flat, boats on tray; right (cut@243.0) still mid-drop, blurred. pair_3.jpg: left (ours@257.135) boats ON tray, chip [6,2,0]; right (cut@245.0) boats FLOATING above tray with "speedboat"/"houseboat" tags + [6,2,0]. Both halves of the combined claim verified.
5. ✅ No Size/History text in any ours frame; chip timing in parity — sheet top row: no Size/History text in any of the 15 ours frames (chip only); B036.md EVENTS rows record chip [6,2]→[6,2,…] delta +0.13 and [6,2,0] ~0.
- Reviewer-counted sourced=15 (15 frames). events_added=0, gaps_closed=1 ("live screen positions"). authority_read=y (CLOCK.md + live render from live JSON + cut frames). P job added no B036.md edits per its brief, so nothing to promote.

## CTX-AUD-B036-ONS (AUD onsets, B036) — effective=NO, 5/5 OK, 0 wrong

Re-verified from sources:
1. ✅ 22 live words, rel 0.00–7.00, film 250.733–257.433 — words.json has 22 words; R2 words1==words2 (identical lists of [start,end,word]); same word list and same starts (within 0.02) as R2. "We" [1.24,1.24] zero-duration in R2 — ASR artifact as claimed.
2. ✅ Cut onsets 238.38–243.06, 16 words "You"→"tray." — CLK-ALL words.json: You 238.38, guessed 238.66, it, 238.82, we 239.44, need 239.64, a 239.76, third 239.86, number 240.10, and 240.48, its 241.14, direction 241.30, straight 241.66, up 242.28, from 242.52, the 242.68, tray. 242.82. (Cut "it," carries a comma; ONS "it" — punctuation only, not wrong.)
3. ✅ Live 7.19 s vs cut 4.68 s; extra words "again" (0.52) and "perpendicular to the last two" (5.54–7.00) — live voice 250.733–257.922 = 7.19 s; cut 238.48–243.16 = 4.68 s; B036.md PROPOSED `narration` already flags the added clause under NEW LINE = NEW BEAT (spec.json beat 36).
4. ✅ No B036 pulse/signal in live — b036-040.live.json signals{} has only the three B038 pulses; cues say-speed-b038 265.7419, say-axis-b038 267.7019, say-directions-b038 269.6019; none inside film 250.733–257.922. tracks={}.
5. ✅ Voice-b036 Ravi placeholder, film 250.733–257.922, gain 0.891; score one continuous workshop-score.mp3 — audio_runs.audio-8 voice-b036 asset ravi-b036 time [250.733342, 257.922425] gain 0.891; MEMORY.md music: workshop-score.mp3 gain 0.060, auto-duck −6 dB, whole mix −13.7 LUFS, one continuous score.
- Reviewer-counted sourced=22. events_added=0, gaps_closed=1. authority_read=y. **effective=NO only because this was split part 1 (measure only) by design: no ## AUDIO table rows were added to B036.md — the follow-up job writes the table.** All 5 claims correct; the no is a scope fact, not a quality failure.

## CTX-ASSET-B037-R2 (ASSET inventory, B037) — effective=YES, 5/5 OK, 0 wrong

Re-verified from sources:
1. ✅ Lifted grid procedural, live grid flat — scene.py:113 lift=ease(t,6.88,10.48), height 2.07977·lift; grid draw at lines 117–139 with glow (59,166,231) w6; live b036-040.json b036-world prim 28 polyline z0.13, colour rgb(148,142,120), tracks only opacity (no z track). Minor imprecision, not wrong: claim says "prims 28–48" but prim 48 is the History axis, not a grid line — it is flat z0.13 too, and the table in B037.md correctly says prims 28–45.
2. ✅ SPEED label exists live, prim 62, fades film 260.000–260.300; cut fades 245.54–246.04 — prim 62 speed-label asset b036-lblSpeed, opacity node 257.8667→258.1667 = film 260.000–260.300 (node+2.1333, per B037.md CLOCK rule); cut_245.54.jpg + cut_246.04.jpg exist; EVENTS row records the fade range (the earlier "absent at 245.54" wording was already marked WRONG in a prior review — this claim states the range correctly). label_speed.png verified 329×128 RGBA.
3. ✅ Tags + origin→boat arrows recipe-only, no live asset — scene.py:65-68 label() cream box (245,235,211), style.py:4 namefont Noto Sans Regular 32; scene.py:157,160 cream (248,226,179) 9 px under orange (153,77,31)/green (29,87,76) 6 px; live assets are only boat atlases, chips and b036-lblSpeed — no tag/arrow asset.
4. ✅ Chips GENERATED by F2/gen.py, not intake — gen.py chips list c62/c62e/c620/c623 with prims mapping to ../assets/cut-parity/b036-040/chip_speedboat_*.png; glaze/scene/ has 43 PNGs, 0 chip files; chip_speedboat_62.png 293×150 and chip_speedboat_620.png 399×150 verified.
5. ✅ Boats 420×280 RGBA 19-view ceramic sequences; live prims 63/64 atlases — speedboat00.png verified 420×280 RGBA; live prim 63 houseboat / prim 64 speedboat, both atlas sprites.
- Reviewer-counted sourced=5. events_added=0, gaps_closed=2. authority_read=y. ## ASSETS table (13 rows) + 5 PROPOSED asset.* bullets present in B037.md; the 5 bullets promoted raw→checked below.

## STATS rows added (3, csv.writer QUOTE_MINIMAL)
- CTX-P-B036-R3: effective=yes, 5/5, sourced 15, events 0, gaps 1
- CTX-AUD-B036-ONS: effective=no (split part 1, no table yet), 5/5, sourced 22, events 0, gaps 1
- CTX-ASSET-B037-R2: effective=yes, 5/5, sourced 5, events 0, gaps 2

## Totals now
STATS.csv 46 rows (was 43), 39 effective, 7 wrong of 227 checked. json_writes since 12:01 still 0.
