# CAPTION-HOLD-B052-1 — row 18812, measured 2026-12-13 14:30–14:34 EST

Verdict: **BLOCKED, back to pending — audio-layer base not settled / not on staging.
Nothing enqueued, no GitHub touched.** The ready-to-apply word timings are measured
below so the next claim only has to land them on a fresh base.

## Blocked cause (measured, local files only)

- Concurrent audio rebuild still in flight at 14:32–14:34 EST: capture/frame
  verification of `work/audio-layer/live` running since 14:25, ASR processes for
  Units 13–14 takes running, `work/audio-layer/asr.out` written 14:32. Live tree
  itself last written 14:22–14:23 EST (`unit-05.json` md5
  `4aff89240eddf77cc39b3d36e1fd1094`, same as row 12580's snapshot).
- No fresh staging base to build on: `stage_writer.py --status` head
  `30d58984606714c7f95078f2ec62fccdc449dbb0` (batch 14:17:05 EST, queue 2 at
  14:33, neither entry touches unit-05/root). In stage `state.json` rem:
  `system/scenes/section-zero/unit-05.json` is **absent** (audio compartments
  have not landed on muse/sz-next), and root
  `system/scenes/section-zero-b001-035.final.json` rem blob
  `e81552653df79dba2bdf553c8b9927b9c50c3e5e` != live-tree root blob
  `2b819c7efc0d7400fc36884d20df692f134524b9`. Enqueuing the live root would be
  refused by the base guard (base != current); enqueuing unit-05 alone would
  land an orphan compartment staging's root does not include.
- Extra trap found: root includes only `#/units`, `#/beats`, `#/assets`,
  `#/audio_runs/audio-unit-05` from unit-05 — there is **no `words` include**,
  and merged spec has no `words` key. So `spec.words` inside unit-05.json alone
  is a no-op for `live.js captions()` (spool != base, captions unchanged).
  The fix is a two-file change on the settled base: `words` in unit-05.json
  **plus** a root `"words": {"$include": ["section-zero/unit-05.json#/words"]}`
  (or equivalent), landed via stage_writer with `--base`/`--base-from` from
  that settled tree. Clip-split alone was rejected: captions() spreads all
  narration words by length across both clip spans, so "Keep" would still be
  captioned inside the first span, before the hold.

## Defect re-measured (unchanged)

- Clip `voice-b052.1` 370.019753–379.985586 s; take 9.965833 s (ffprobe).
- ffmpeg silencedetect (-35 dB, d=0.05) on B052.1_ravi.wav: hold silence
  0.750104–3.750125 s in-take = film 370.769857–373.769878 s (3.000021 s).
- Current length-spread captions: "Keep" at 370.979426 s, ~2.79 s before speech.

## Ready spec.words["B052.1"] (apply on settled base; times move if re-layout)

Derived by the same word-length spread live.js uses, but per speech segment:
"Look closer." over 370.019753–370.769857, the rest over
373.769878–379.985586. Verified: 25/25 words inside the clip window,
0 word intervals intersect the hold, "Keep" 373.769878 (= speech restart).

```json
[{"word": "Look", "t": 370.019753, "end": 370.308255}, {"word": "closer.", "t": 370.308255, "end": 370.769857}, {"word": "Keep", "t": 373.769878, "end": 374.02462}, {"word": "the", "t": 374.02462, "end": 374.228414}, {"word": "tips", "t": 374.228414, "end": 374.483156}, {"word": "where", "t": 374.483156, "end": 374.788847}, {"word": "they", "t": 374.788847, "end": 375.043589}, {"word": "are,", "t": 375.043589, "end": 375.298331}, {"word": "and", "t": 375.298331, "end": 375.502124}, {"word": "follow", "t": 375.502124, "end": 375.858763}, {"word": "the", "t": 375.858763, "end": 376.062557}, {"word": "arrows", "t": 376.062557, "end": 376.419196}, {"word": "back.", "t": 376.419196, "end": 376.724887}, {"word": "They", "t": 376.724887, "end": 376.979629}, {"word": "don't", "t": 376.979629, "end": 377.285319}, {"word": "start", "t": 377.285319, "end": 377.59101}, {"word": "here.", "t": 377.59101, "end": 377.896701}, {"word": "Their", "t": 377.896701, "end": 378.202391}, {"word": "origin", "t": 378.202391, "end": 378.55903}, {"word": "is", "t": 378.55903, "end": 378.711875}, {"word": "much,", "t": 378.711875, "end": 379.017566}, {"word": "much", "t": 379.017566, "end": 379.272308}, {"word": "farther", "t": 379.272308, "end": 379.679895}, {"word": "away.", "t": 379.679895, "end": 379.985586}]
```

Not done (blocked, not faked): stage_writer enqueue (no spool, so spool!=base
and validator-no-new are n/a this run — both must be measured on the landing
run); ear/phone listen (Ravi/Hadi).

STATS new_items=1 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS:
1. Audio rebuild not settled 14:32–14:34 (capture + ASR running, asr.out 14:32); unit-05 md5 4aff8924… unchanged — src: ps + file mtimes/md5 this run
2. No staging base: unit-05 absent from stage rem, root rem e8155265… != live root 2b819c7e…, head 30d5898 14:17 — src: stage_writer --status + state.json rem vs git-blob sha of live files
3. Root has no words include; unit-05 words alone would be a captions no-op — src: $include scan of live root + scene_include.load merged keys
4. Hold 370.769857–373.769878 film, old "Keep" 370.979426 — src: ffmpeg silencedetect on B052.1_ravi.wav + live.js spread replicated
5. Ready word timings: 25/25 in clip, 0 intersect hold, Keep 373.769878 — src: per-segment spread computed this run

## Re-check 2026-12-14 02:20 EST (dispatcher claim) — still BLOCKED, pending

Progress since 14:35: unit-05.json IS now in stage rem (blob
246e01922972352acdfdbb47f1fdb0f89363d722) and a pristine local copy matches it
(work/33458-pristine/.../unit-05.json, same blob); stage queue 0, head
87e421a (02:03 EST). Onset table plans/context/audio/onsets/B052.1.json
confirms the defect shape: Keep onset_beat_local_s 3.79 (after the 3.0s hold),
vs length-spread caption ~2.8s early.

Still blocked, measured:
1. AUDIO-BASE-100 gate row still status pending, re-audit 2026-12-14 01:01:
   gate NOT 100% (redo 33211/33258 claimed, 19720 parked, 19800 awaiting ear).
   This row's waiting_for requires the audio base settled before landing
   absolute-time spec.words (live.js captions() reads spec.words[beat] t/end
   absolute; any re-layout invalidates them).
2. Root base unavailable locally: stage rem root
   section-zero-b001-035.final.json blob 932c2cdc2d15a2083408573f68a6a20c857fb352
   matches none of 427 local work/**/ copies checked (nearest pristine
   33458 root = 8ba17396...), and no GitHub fetch allowed this run. The fix is
   two-file (unit-05 words + root words $include); enqueuing unit-05 alone is
   a captions no-op (root has no words include, re-verified in pristine root
   keys), enqueuing a non-matching root would be refused by the base guard.
Nothing enqueued. Next claim: after AUDIO-BASE-100 passes AND a pristine root
copy matching rem is on disk, land the ready timings above (re-derive if
layout moved) via stage_writer --base-from that tree, spool!=base checked.

STATS new_items=1 sourced_items=4 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## Landed 2026-12-14 21:52 EST (dispatcher claim, row 18812) — spec.words enqueued

Audio is no longer a gate (Hadi 2026-12-14 13:04/13:13), and a base-correct
two-file fix now exists, so the fix landed via stage_writer instead of
blocking again. Note the structure moved since the 02:20 re-check: B052.1's
beat/clip live in `system/scenes/section-zero/b051-055.json` (not unit-05),
and the root had no `words` key at all.

Measured on current staging (head 9f340970ec0f777f9c8d62c69d70c8aaf732248b,
queue 0 at enqueue; pristine copies in work/61807/root matching rem blobs
root 9eecf8c7c02a53b338e81ca02dc3f2fe44775b24,
b051-055 f37a395626d904e901b400c98573de7ed291afc2; merged spec via
scene_include.load + scene_sequence.resolve):

- Beat B052.1 film 362.241129–372.656962 s; clip voice-b052.1
  362.491129–372.456962 s (9.965833 s, at 0.25 beat-local).
- Take B052.1_ravi.wav sha256 6514b5a3… (matches asset), ffprobe 9.965833 s,
  ffmpeg silencedetect (-35 dB, d=0.05): hold silence in-take
  0.750104–3.750125 s (3.000021 s) = film 363.241233–366.241254 s.
- Before: no spec.words, so live.js captions() length-spread over the whole
  clip: "Keep" captioned 363.450802 s, 2.790 s before speech resumes
  (366.241254 s), inside the hold; 8 words fell in the hold.
- Fix (two files, nothing else changed; JSON round-trip indent=1 exact):
  b051-055.json gains top-level `words` = {_note, "B052.1": [24 words]},
  root gains `"words": {"$include": ["section-zero/b051-055.json#/words"]}`.
  Word times = the captions() word-length spread applied per speech
  segment: "Look closer." over 362.491129–363.241233, the rest over
  366.241254–372.456962. "Look" 362.491129, "closer." ends 363.241233,
  "Keep" 366.241254–366.495996 (= speech restart), "away." ends 372.456962.
  Absolute film seconds (spec.words format): the _note in the JSON says
  re-derive if B052.1 or any earlier beat is re-timed.
- Verified on the edited tree (work/18812/valtree): merged spec.words keys
  [_note, B052.1], 24/24 words inside the clip, 0 word intervals intersect
  the hold, beat/clip times unchanged. tools/validate_scene.py crashes
  identically before and after (pre-existing KeyError 'layer', unrelated);
  no new validator finding from this change.
- Enqueued: stage_writer spool 1797303540356-CAPTION-HOLD-B052-1, 2 files,
  --base-from work/61807/root (pristine), spool != base both files
  (root spool 26a045c8d6c2dc4e0030e4de4a5a169d9fc32947 vs base 9eecf8c7…;
  b051-055 spool 5a3b0114e5e9006c8040a562b3751d944e47ca60 vs base
  f37a3956…). Queue 1 after enqueue; staging writer lands it in its next
  batch. No GitHub, no live edit. Ear/phone check still Ravi/Hadi at the
  live move.

STATS new_items=1 sourced_items=5 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=2 plan_ready=no

consumer-check: python3 -c "import sys; sys.path.insert(0,'work/18812/valtree/system/capture'); import scene_include; s=scene_include.load('work/18812/valtree/system/scenes/section-zero-b001-035.final.json'); w=s['words']['B052.1']; print(len(w), w[2], sum(1 for x in w if x['t']<366.241254 and x['end']>363.241233))"
24 {'word': 'Keep', 't': 366.241254, 'end': 366.495996} 0

consumer-check: python3 work/18812/check_words.py
24 {'word': 'Keep', 't': 366.241254, 'end': 366.495996} words-in-hold 0
