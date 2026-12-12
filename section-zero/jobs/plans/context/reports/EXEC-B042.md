# EXEC-B042 — pair selection replaces skeleton (queued)

2026-12-11 23:46-23:53 EST, row 5570, PLN-B042 (row 5432). ZERO GitHub; stage-enqueue only.
Queued: 1797051180721-EXEC-B042 (5 files, based 3). Mirror work/exec-b042-mirror, script work/exec-b042/apply.py.

## T0 (measured, gates)
Bases = newest landed/queued per path, verified starting blob == rem blob before enqueue:
b036-040 d0870309 (EXEC-B041 landed on ATOM 44ce9f22), b040-045 325a4383 (EXEC-B041),
MANIFEST 37baa13d; root NOT enqueued (validated on newest ALT union root 711de25e incl
music.gainKeys, copied from alt-land-b064-mirror; queue at enqueue held only ALT-ADD-B066
root, disjoint). B041 flower layer landed before enqueue (OPEN-4 cleared, not just queued).
Voice on placed B042_ravi.wav (10ms RMS+HF, ASR word-ID only): V "Look" clip 0.07,
H "houseboat" stressed onset clip 0.46, C "cutter" clip 1.64 -> film V=284.07 H=284.46 C=285.64.
Cut checks (ffmpeg frames 271.2-273.5): dim/plate shift starts at V=271.87, saturates ~272.5
(H+0.20) -> D3 ease V->H+0.29 inside the 0.25s gate (OPEN-1 pass); keepsake cards gone by
271.87=V (OPEN-2 pass); active plate at full focus 273.5 sampled (171,201,169) light green /
dark text, NOT flower.py code teal (25,77,76) -> measured value keyed per D4 (OPEN-3).
Clock tags: prim/node track keys [N] node = film-2.133333; cues/signals [F] film.

## Done (film order)
- A1: 2 active chips (houseboat/cutter) Noto Sans Regular cap 34.0px@720p, fill 171,201,169 /
  text 39,59,51 / outline 91,95,78, contrast 6.63, same canvas as cream set; MANIFEST updated.
  (13 cream Regular chips already landed via EXEC-B041 A1; plan's 16th "question" chip not
  rendered - unused in B042, not invented.)
- J1: skel-cap-b042 node+asset removed, skel-black retimed to B043 (node 284.532667);
  keepsake print-b040 card departs film 283.41->283.94 (V-0.66->V-0.13), gone before naming;
  voice clip untouched at film 284.0, fixed camera/settled flower inherited, no re-grow.
- J2+J3 (one ease, merged as plan allows): focus smoothstep film 284.07->284.75 (node
  281.936667->282.616667): 11 non-pair rays+halos+tipdots alpha->0.26, tags->0.30,
  leaders->0.30 effective (0.35 x alpha 0.86), speedboat keeps orange and dims;
  pair rays colour->(32,95,77) #205f4d width 8->12 (1.5x, halos 12->16), cream plates
  crossfade to active light-green plates. No threshold pop. 13 rays+13 tags throughout.
- J4: houseboat tip ring (dots prim, fill transparent, ring #ffe797 w3, r=4+7alpha via
  pulse glow out): cue 284.44, peak = H-0.02, attack 0.15/release 0.20, ends 284.64.
- J5: cutter tip ring same look: cue 285.62, peak = C-0.02, ends 285.82 - well before
  B043 onset 286.666, cut bleed killed. Peaks 1.18s apart, exactly 2 pulses.
- J6: end state (green pair + dimmed 11 + active plates) holds via last keys into B043;
  nothing keyed in B043 window; V/H/C + end values recorded here for B043.

## Blocked / partial (named)
- R1: proxy render blocked - system python no playwright; venv-capture cold render
  --no-audio timed out at 170s with no file (same failure as EXEC-B041 R1). No frames/sheet;
  VERIFY must render (warm server) + 0.5s ours|cut sheet + phone frames.
- Not landed/live at report time; Ravi phone/ear after landing owed. H onset 0.46 is the
  waveform stressed-onset reading (ASR boundary 0.52 mid-vowel) - VERIFY sync census to confirm.

## Files (blob, base)
- system/scenes/section-zero/b036-040.json acdfd46bcb7d (base d08703097329 == rem)
- system/scenes/section-zero/b040-045.json 50b53a7c6a73 (base 325a4383beb6 == rem)
- chip_houseboat_active.png 5a4f05d1c371, chip_cutter_active.png 70f1731fa4e3 (new)
- MANIFEST.json 0e8fac4b02a3 (base 37baa13d8ab2 == rem)

## Checks
validate_scene.py --no-smooth: SUMMARY 0 errors, 38 warnings, 124 beats (on newest root
711de25e + rem fragments; first run's B055/B056 error was a stale b051-055 mirror copy,
filled from rem-matching copy, then 0).
music_fill.py --check: edits current. Root/player untouched; decisions JSON/assets only.

PROPOSED (ARC-4): at B043's strip arrival, keep the two active plates at full strength while
the strip builds - the pair identity should never re-dim once named (src: PLN-B042 D8 handoff).

✅ Fixed: B042 was caption-on-black hiding the settled flower, with no dim/green/rings and the
keepsake card held forever → skeleton removed, one focus ease dims the 11 and greens the pair,
rings peak on the spoken names, card departs before V (validator 0 errors, queued 1797051180721).

STATS new_items=5 sourced_items=8 events_added=3 gaps_closed=3 duplicates=0 playbook_defects=1 json_writes=2 plan_ready=yes
CLAIMS:
1. Bases newest landed: b036-040 d0870309, b040-045 325a4383, MANIFEST 37baa13d, all == rem at enqueue - src: stage state.json rem + STAGE_QUEUE.jsonl re-read 23:53 EST
2. V/H/C film 284.07/284.46/285.64, ring peaks 284.44/285.62 = onset-20ms - src: 10ms RMS+HF scan B042_ravi.wav clip 0.07/0.46/1.64 + voice-b042 284.0
3. Cut active plate (171,201,169) at 273.5, dim saturates ~272.5, cards gone by 271.87 - src: ffmpeg frames review-cut-2e35928.mp4 271.2-273.5 pixel samples EXEC-B042 T0
4. Validator 0 errors / music current - src: tools/validate_scene.py --no-smooth + music_fill.py --check on work/exec-b042-mirror 23:51 EST
5. Queued 1797051180721-EXEC-B042, 5 files based 3, ZERO GitHub - src: stage_writer.py enqueue output 23:53 EST
