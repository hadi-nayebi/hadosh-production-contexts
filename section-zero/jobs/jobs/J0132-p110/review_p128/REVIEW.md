# J0182 — REVIEW of P128 (J0132), muse/sz-p128 @ 7354cf2 (parent 526124d live)
Reviewer: rev-j0132p128 (not the builder p110-0b597ff4). 2026-12-11 05:58–06:15 EST.

## Verdict: FAIL (the P128 change itself is correct and safe to merge; the 4:00→end leak sweep found a different leak)

| # | Check | Result |
|---|---|---|
| 1 | validate_scene.py --no-smooth | 0 errors, 2 warnings (slates not referenced by a beat; 81 clips without a hadi take) |
| 2 | Diff vs 526124d | 1 file: b036-040.json, nodes in-film-8[0] time end 1e9 → 294.867, plus `why_end_p128`. Nothing else. The local wtp tree matches commit blobs, apart from `.sz_worktree.json` and one `.pyc`. |
| 3 | B045 → B046 hand-over | PASS. f8895–8909 (296.50–296.967 s) show the B045 picture. f8910 (297.000 s) shows the clean room plate, and the B046 slate card fades in over about 0.35 s (f8911, f8912, f8916). No black or blank frame. See contact_handover.png. |
| 4 | 1e9 audit | See below |
| 5 | Leak sweep, pixels | FAIL at 557.06–557.55 s (B082 → B082a). All other frames are clean. |

## Leak found (not caused by P128; it is also in live 526124d)
- Frames 16712–16726, 557.055–557.555 s scene (film 554.9217 → 555.4217). Evidence: frames/16713.png (557.100 s). It shows the whole B031–035 tray and word map: Longer history, Size, 13 chips and rays, and the book.
- Cause: slate-B082 ends at film 554.9217 (= b082-in). b082a-082d.json node `b082-bg` has `tracks.opacity` set to 0 at [f-B082a, -0.5] and 1 at f-B082a. The intent was "dissolve over the previous picture", but the picture under it is now the never-ending B021–035 layers.
- Fix (objective, one field): b082a-082d.json, node id `b082-bg`, `tracks.opacity`. Make it opaque from b082-in by changing the first key's value from 0 to 1, which gives a cut from the slate room plate. Or: in slates.json, extend `slate-B082` time end to film 555.4217 (f-B082a), so the dissolve runs over the slate plate.
- Broader option (needs a decision): end the stale 1e9 roots `two-numbers`, `word-map` and `wordmap-names` at the start of b036-040 (238.016667 film). That removes this whole class of leak. Check first that b036-040's `b36-clear-plate` really covers them from 238.0.

## 1e9 audit (end = 1e9, with effective end after parents)
- **INF, base plates, intended:** film/camera-room, film/camera-props (room and table/tray/book views). They sit under everything.
- **INF, leak risk:** film/two-numbers (B021–030 plane-marks, arrows, pulses, vessels, history-axis, plane-labels; 27 nodes) and film/word-map + film/wordmap-names (B031–035 rays, leaders, chips, ray-houseboat-teal, ray-speedboat-amber; 30 nodes). They are hidden only where a later opaque layer covers them: b036-040 (clear plate), b041-film (b041-bg), b082-film (b082-bg once opaque) and the slate room plates. **They leak at 557.06–557.55 s** (above). Any future gap between builds and slates will show them again.
- **Bounded by parent, OK:** teaching-handoff/teaching (→126.2); capsules-alike/* (→203.1); capsules-opposite/* (→208.6); b036-040/b40-print-3d and b40-print-flat (→294.867, now fixed by P128).
- **film/slates group** (294.85 → 1e9): a container only. Every child slate has a bounded time.
- Fragments containing 1e9: b006-010, b021-025, b026-030, b031-035, b036-040, slates. b056-060 only matches "1e9" in text, not in a time.

## Leak sweep frames (contact_leak.png)
- Built pictures: B036 (f7317), B041 (f8212), B045 (f8811), B082a (f16842 people sphere), 582.767 s end of b082 (f17483).
- Clean slates with the right beat card: B046, B051, B056, B061, B066, B073, B078, B082, B083 (f17579 and 583.5 s f17505; the J0173 tray is gone), 583.0 s (card fading in), B084 at 595 s, B086a at 610 s, B086b, B088, B093, B094e, B095, B102, B108 and B109.
- Room plate without a card for a few frames at each slate edge: f8910, f16710, f17484–17485. This is the card's 0.35 s fade. It is not blank, but it is a slight "empty room" blink at every slate boundary (taste/polish, not a leak).
- Phone: phone_sim_412x915_B083.png is a simulation (the frame scaled into a 412×915 portrait canvas), not a live-player screenshot. The card text is legible.
- Render notes: the first fast chunk ran cold (warm server down) and was killed at 120 s after 17 frames. The rest ran warm in the heavy lane: 32 s and 81 s holds. A final 7-frame chunk to map the leak frame by frame waited over 4 min, so I killed it, as the brief asked. The leak window is derived from the JSON cues and confirmed by f16710 (clean) / f16713 (leak) / f16842 (clean).
