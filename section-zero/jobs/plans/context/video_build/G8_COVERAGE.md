# G8 continuity coverage + waiver hole + publish verdict gate (2026-12-20 ~05:20 EST)

Rulings: R-CONTINUITY, R-ARROWS-BLENDER, R-NO-DESTROY (Hadi 2026-12-20 04:24-04:28). Root cause:
`~/workspace/scratch/u5-rootcause/ROOTCAUSE.md` (U5 reveal plates published after a coordinator PASS "under current precedent").

## What changed
- `tools/continuity_check.py` (G8): visibility now covers beat nodes + scene/unit/beat `_layers` + the legacy root picture
  (src windows), clipped by parent windows and opacity tracks, hidden by opaque full-frame covers (bg/void layers,
  room-building space3d, later opaque legacy nodes). New checks: C4 arrow drawn as a 2D vector path (R-ARROWS-BLENDER);
  C5 pinned recurring asset now resolving outside its pinned source (R-NO-DESTROY); objects take `node_patterns`
  (vector nodes depicting the object -> C1) and `enforce: warn` (reported, not blocking, for non-arrow objects whose
  single source is not frozen). Selftest 14/14.
- `tools/continuity_scan.py`: whole-film scan, `--through B082.8` (beat `unit` labels are the old 8-unit labels).
- `tools/vb_gate.py`: G8 uses the same visibility for the beat and the previous beat.
- `objects/OBJECTS.json` (live copy: goal hidden_files/assets_line/OBJECTS.json): 62 objects = u5-arrow-cluster,
  u8-gender-arrow, u8-plural-arrow (another worker, kept) + u1-curl-arrow, u3-size-arrows, u3u4-boat-rays,
  u4-b043-arrow-pair, u4-3d-diagram (warn), u3-runabout (warn), u6-slot-machine, u7-arrow-set, u8-library, u9-ness-arrow
  + 49 pinned recurring families (>=2 beats, by source dir, C5 only).
- `tools/verdict_rules.py` R-PASS-CITES-FAIL: latest verdict must be PASS; a PASS after a FAIL must cite that FAIL
  (id / reviewer / "supersedes ... FAIL") and list fixed findings (`fixed_findings:` / `fixes_fail:` / `fix reviewed:`);
  waiver language ("under precedent", "structural note", "waive") never counts. Selftest 5/5 incl. planted U4-UNIT-SR2
  and planted U5 waiver.
- `tools/vb_status.py` counts beats under that rule; `test_vb_status.py` planted B006 (waiver PASS after FAIL -> not
  counted; the pre-fix counter counted it) and B007 (cited fix -> counted). PASS.
- `live_promote.py` VERDICT GATE: scene-changing manifests must name `units`; any unit with a FAIL / UNCITED / missing
  beat, SCENE or UNIT verdict is REFUSED. Selftest 16/16 incl. planted U4-UNIT-SR2.

## G8 on staging U1-U8 (sz-next c1dd85579c0, B001..B082.8, 98 beats): 37 FAIL, 14 warn-only
| beat | result | findings (code object x count) |
|---|---|---|
| B003 | FAIL | C1 u1-curl-arrow×1 |
| B024 | warn | warn C1 u3-runabout×2 |
| B025 | warn | warn C1 u3-runabout×2 |
| B026 | FAIL | warn C1 u3-runabout×2, C1 u3-size-arrows×6 |
| B027 | FAIL | warn C1 u3-runabout×2, C1 u3-size-arrows×6 |
| B028 | FAIL | warn C1 u3-runabout×2, C1 u3-size-arrows×10 |
| B029 | FAIL | warn C1 u3-runabout×3, C1 u3-size-arrows×14, C1 u3u4-boat-rays×14 |
| B030 | FAIL | warn C1 u3-runabout×1, C1 u3-size-arrows×14, C1 u3u4-boat-rays×24 |
| B031 | FAIL | warn C1 u3-runabout×1, C1 u3u4-boat-rays×24 |
| B032 | FAIL | warn C1 u3-runabout×1, C1 u3u4-boat-rays×32 |
| B033 | FAIL | warn C1 u3-runabout×1, C1 u3u4-boat-rays×28 |
| B034 | FAIL | warn C1 u3-runabout×1, C1 u3u4-boat-rays×24 |
| B035 | FAIL | warn C1 u3-runabout×2, warn C1 u4-3d-diagram×4, C1 u3u4-boat-rays×24 |
| B035.1 | warn | warn C1 u3-runabout×1, warn C1 u4-3d-diagram×4 |
| B036 | warn | warn C1 u3-runabout×1, warn C1 u4-3d-diagram×4 |
| B037 | warn | warn C1 u3-runabout×3, warn C1 u4-3d-diagram×4 |
| B038 | warn | warn C1 u3-runabout×3, warn C1 u4-3d-diagram×4 |
| B039 | warn | warn C1 u3-runabout×3, warn C1 u4-3d-diagram×4 |
| B040 | warn | warn C1 u3-runabout×3, warn C1 u4-3d-diagram×4 |
| B041 | FAIL | warn C1 u3-runabout×3, warn C1 u4-3d-diagram×4, C1 u4-b043-arrow-pair×3 |
| B042 | FAIL | warn C1 u3-runabout×3, warn C1 u4-3d-diagram×4, C1 u4-b043-arrow-pair×3 |
| B043 | warn | warn C1 u3-runabout×3, warn C1 u4-3d-diagram×4 |
| B044 | warn | warn C1 u3-runabout×3, warn C1 u4-3d-diagram×4 |
| B045 | warn | warn C1 u3-runabout×3, warn C1 u4-3d-diagram×4 |
| B046 | warn | warn C1 u3-runabout×3, warn C1 u4-3d-diagram×4 |
| B047 | warn | warn C1 u3-runabout×3, warn C1 u4-3d-diagram×4 |
| B048 | warn | warn C1 u3-runabout×3, warn C1 u4-3d-diagram×4 |
| B049 | FAIL | C1 u5-arrow-cluster×2 |
| B049.1 | FAIL | C1 u5-arrow-cluster×3 |
| B050 | FAIL | C1 u5-arrow-cluster×5 |
| B051 | FAIL | C1 u5-arrow-cluster×3 |
| B052 | FAIL | C1 u5-arrow-cluster×6 |
| B052.1 | FAIL | C1 u5-arrow-cluster×4 |
| B053 | FAIL | C1 u5-arrow-cluster×3 |
| B053.1 | FAIL | C1 u5-arrow-cluster×5 |
| B054 | FAIL | C1 u5-arrow-cluster×3 |
| B055 | FAIL | C1 u5-arrow-cluster×7, warn C1 u3-runabout×1 |
| B056 | FAIL | C1 u5-arrow-cluster×3 |
| B066 | FAIL | C1 u7-arrow-set×3 |
| B067 | FAIL | C1 u7-arrow-set×3 |
| B068 | FAIL | C1 u7-arrow-set×5 |
| B068.1 | FAIL | C1 u7-arrow-set×6 |
| B071 | FAIL | C1 u7-arrow-set×4 |
| B076 | FAIL | C1 u7-arrow-set×3 |
| B073 | FAIL | C1 u7-arrow-set×6 |
| B075.1 | FAIL | C1 u7-arrow-set×2 |
| B072 | FAIL | C1 u7-arrow-set×2 |
| B078 | FAIL | C1 u7-arrow-set×5 |
| B081 | FAIL | C1 u7-arrow-set×4 |
| B082 | FAIL | C1 u7-arrow-set×2 |
| B079 | FAIL | C1 u7-arrow-set×6 |

Visibility is computed from JSON (no render): legacy-picture attribution relies on cover heuristics.
U9 ness arrow has no built beats; B043 arrow-pair legacy nodes play inside beats B041-B042 in this sequence.

## Verdict gate on current verdict files (publishability)
U1, U2 clear. U3 (B027, B031, B035, SCENE, UNIT uncited), U4 (B041, B044, B045, B048 uncited; UNIT-SR3 PASS cites SR2 +
fix, so the unit verdict itself is clear), U5 (11 beats + SCENE waived/uncited), U6 (10 beats + SCENE waived), U7
(B079, SCENE, UNIT cite no fixed findings), U8 (B079.1, B079.6, B082.4 FAIL; no scene/unit verdict) refused.
