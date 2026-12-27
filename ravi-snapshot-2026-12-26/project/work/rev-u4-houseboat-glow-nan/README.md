# REV-U4-HOUSEBOAT-GLOW-NAN — verdict: right way

Independent evidence (PROJ `python3 work/rev-u4-houseboat-glow-nan/rev.py`, log rev.log;
dryrun-range.log, dryrun-whole.log; heavy steps under cpulock --job REV-U4-HOUSEBOAT-GLOW-NAN):

- Census own recount: dump-gen-c02 gen 566 look channels, exactly 6 non-finite, all
  `Map | houseboat | line | glow C6` Body/Bounce components 0-2, NaN all 678 frames, 0 inf;
  no other all-NaN channel among 936. v3 side 537 look, 0 non-finite. C1 gen same 6, 710 frames.
  Spec look.json 553 params, 553 unique props, 0 non-finite numeric leaves (all leaves walked).
- v3 assignment: Shaft | houseboat and Arrowhead.012 (parent Head | houseboat) both glow C6,
  its only 2 users; plain material users are Filament/Leader thread/Porcelain pin (stays used).
  Live arrows.json houseboat shaft+head plain; cutter glow both. All 13 map arrows compared
  vs v3: other mismatches are spec-side upgrades (galleon glow W3, canoe/hovercraft honey head,
  speedboat sheen); houseboat is the only plain-in-spec/glow-in-v3 case.
- Scope mechanism read in kit/chunk_scope.py unused_materials + unit1-build/gen_proof_dump.py
  look_reader (mats empty -> fn None -> NaN): no user -> 6 look params + 2 anim static rows
  dropped, scoped look 547. Plants on own copies: filled unbuilt {} scoped 553 glow 6;
  unfilled refused shaft+head, glow dropped, 547/0; shaft-only refused head, head-only refused
  shaft (scope alone keeps glow 553/6 in both half cases — refusal is the fill check, archived);
  unseen spelling glow_C6 refused shaft+head, real glow dropped, 547/0.
- spec-copy vs live: all 19 JSON files deep-diffed, exactly 2 leaves differ
  (arrows.json houseboat material shaft/head plain -> glow C6). Live hashes match builder log.
- Dryrun on own filled copy: range 681-1298 PASS (1792 deref), whole PASS (1816 deref), L5_look ok.
- Viewer impact verified: plain vs glow same 6 params, Body keys identical, Bounce identical
  except added pulse keys 1059-1073 (peak 3.0008 at 1064-1066, rest value at 1059/1060/1072/1073),
  same node types/diffuse in v3. Shipped C2 misses only houseboat half of pulse ~1061-1071;
  no NaN in picture. Named limit (no Blender; re-dump finite + peak at application) accepted:
  owner U4-GEN-C3 task carries application + re-dump check.

Must-fix: none. Archive: half-application (shaft-only/head-only) passes scope and the NaN
re-dump; refusal lives only in fill_proof check_spec — disposition job U4-GEN-C3 (verify both
shaft and head at application), review-archive.jsonl.
