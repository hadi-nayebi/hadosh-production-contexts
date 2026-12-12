# EXEC-B037-PARITY — B037 to cut parity (PLAN PLN-B037-039-r2 rows J1, J2a, J2b, J3, J4a, J4b, J6-B037)
Base `20f0e19` (B036 parity R2). Target branch `muse/sz-next` (Hadi 20:24; head verified = 20f0e19 at 20:27 EST; `muse/sz-beat-B036-parity` frozen, nothing committed there). NOT live. Resume attempt 2: prior executor's /tmp work dir was cleaned; state recovered from pipeline/wt (fragment md5 = 20f0e19) into `plans/jobs/EXEC-B037-PARITY/wt`, BEFORE render + cut frames regenerated. Scripts: `plans/jobs/EXEC-B037-PARITY/make_assets_b037.py`, `apply_b037.py` (byte-identical JSON round-trip of the base; diff is only the edit).

## Clock (prior executor decision, kept)
Visual clock film = cut + 12.25; plan R2 voice-clock picture times shift −1.88 s; cues stay on live voice onsets (film). T0 not applied: R2 already put point/camera keys on film time (points sample on film G, prim tracks on node = film − 2.1333); adding a space clock would double-shift B036. Consequence to know: the picture lift (film 257.29) runs ~1.9 s ahead of the B037 narration ("grid" onset 258.74) relative to cut sync — that offset is pre-existing in the live audio placement (plan P1), not introduced here.

## Changes (system/scenes/section-zero/b036-040.json, node b036-world; +6 asset PNGs)
- J1 flat grid + tray axis lines (prims 29–49) fade out film 256.25–256.85 (cut 244.0–244.6).
- J2a/A1 cyan lattice: 4 wave textures `grid_lift_wave0-3.png` (1024×462, scene.py glow 59,166,231 + core, lines at the flat-grid footprint positions) on corner points rising z 0.13→2.20977 film 257.29–258.29 (cut 245.04–246.04), wave highlight crossfaded across the rise (Hadi Doc 2026-12-07), plain lattice stays as reference plane, exits film 272.32–273.82 (plan J7a window, so B039 is not regressed). Size/History ink + axis arrows ride the lattice (corner/tip points lift; arrows re-rooted on animated `origin`, which holds 2.20977 for the B039 map).
- J2b SPEED label asset → `label_speed_dark.png` (Kalam ink "SPEED ↑", no plaque, P048; same canvas/size/timing). Axis itself unchanged (R2 already made it the thick teal arrow from the origin; dash not added — would break B036 parity).
- J3 boats ride the lift then split (cut frames + scene.py split): speedboat z 0.13→2.30 film 257.29–258.29 →2.51 @260.31 →2.99 @262.55; houseboat z →2.08 @258.29 →1.78 @260.31, hold, →1.07 @263.95 (new point `hb` = hbBase track + lift keys, so B036 is byte-identical). `sb`/`sbChip` lift keys replaced (was film 265.52–267.52). Per-key "standard" easing, not a spline track object (spline would re-interpolate the B036 camera-compensation keys).
- J4a origin→boat arrows re-rooted on the lifted `origin`, tips `tipSB`/`tipHB` follow the split; leaders/dots follow. D7 colour bridge: speedboat arrow colour track #994d1f→#6d3c0d across the grid fade (B036 keeps R2-verified colour; B037+ is the cut ray colour). Lifted-origin dot added.
- J4b chip [6,2,0]→[6,2,2] film 259.29–259.49 →[6,2,3] 259.79–259.99, gone 262.02–262.52 (new asset `chip_speedboat_622.png`, c620 with its own "2" glyph in the third slot). Teal SPEED arrow (36,97,96) grows grid-level→houseboat film 260.29–261.79 (cut 248.04–249.54), exits with the lattice.
- J6 B037 pulses: cues say-speedboat-b037 260.68 / say-houseboat-b037 262.64 (onset−20 ms), amount 0.2 (validator band; existing B038 pulses at 0.4 warn already). Boat name tags NOT added (Hadi 2026-12-11 10:15).

## Checks (sheet + numbers: goal hidden_files/exec/B037/sheet_b037.jpg, checks.json, phone_390w_*.png)
- 0.5 s pairs film 256.2–263.7 vs cut (film−12.25): grey mean-abs improves on every pair after 256.2 (258.2: 14.18→12.25; 260.2: 14.46→12.93; 262.7: 17.21→15.47). Baseline at 256.2 is 10.95 (tags/chip-style/grade differences that are decided or pre-existing; cut also has a splice brightness step at 244.0, not copied).
- Timing: lattice-region pixel change jumps at film 257.7 and plateaus, matching the cut's jump at its 245.45 pair; tray change jumps at 256.7 (grid fade) then 257.7 (boats leave tray).
- Chip states by template match on full-res stills: [6,2,0] best @259.0, [6,2,2] best @259.7, [6,2,3] best @260.5, gone @262.7. Dark SPEED ink present @261.0.
- B036-unchanged: max pixel diff 0 on 7 frames film 251.23–256.23. Identity: max diff 0 on 16 frames (rendered twice). Validator: 0 errors, 24 warnings = base.
- Lattice brightness: first render read ~half the cut's lattice presence; glow raised to full alpha. Mean-abs vs cut moved ~0.3 the other way at the tail — kept the brighter neon (cut look), Ravi's eye decides on the phone proxies.

## Not done / follow-ups (plan rows for B038/B039 jobs)
- J5a speedboat +0.30 to tip-speedboat 3.28977 on "rise"; J5b foot ring/dashed foot line; J6 B038 cue retiming (existing cues still fire ~2.1 s early; chip-c623 pulse target now chip-gone); J7a/J7b B039 boat/tag fades + ray colour/weight. Houseboat sprite still has no fade-out key (J7a).
- Voice-vs-picture 1.88 s offset (above) — pacing/audio placement, plan P1.

## Commit — BLOCKED on Ravi's path call (named 20:39 in job 2667)
`muse/sz-next` cannot be committed through jobcommit/pusher: pusher.py hardcodes `muse/sz-jobs`, gitq files are plans/-relative only. R2's 20f0e19 was a direct git-data commit (Muse (Ravi)). Ready to land as ONE commit on sz-next @20f0e19: fragment + 6 PNGs under `section-zero/muse-polish/system/scenes/...` (~10 API calls), then jobcommit enqueue for job file + this report. Awaiting Ravi: authorize the direct git-data commit (R2 precedent) or name another path. Nothing committed yet; fragment + assets verified in `plans/jobs/EXEC-B037-PARITY/wt`.

## Landed 2026-12-11 20:56 EST
Ravi authorized the direct git-data commit (R2 precedent). ONE commit `1810eb1c7a008e677ad77d30e6c85818ab5db173` on `muse/sz-next`, parent `20f0e19eeae61a182104c28c09d9818be578359a`, ref re-read confirmed. 7 files: fragment + 6 PNGs. Live untouched; awaiting Ravi phone/ear check.
