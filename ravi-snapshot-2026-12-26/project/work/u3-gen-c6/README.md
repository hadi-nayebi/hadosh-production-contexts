# U3-GEN-C6 evidence (Dec 26 2026) — BLOCKED on U3-BEAD-ON-ARROW

Chunk c06 frames 3462-4084 built and dumped; every-frame compare FAILs on
one object only. Draft NOT drawn: a film-check flaw inside the chunk stops
its render (worker_build lesson); the chunk redraws after the bead fix.

- Dry run 3462-4084 PASS, 1 row skipped (dry-c6.log).
- Build: Picture-03-GEN-c06.blend SHA-256 prefix c3036dee, rc 0
  (build-c06.log); arrows 14 leaders 3; camera max pos err 3.23e-05;
  hide_render bad 0; composition bad 22 = same B033-rig information rows
  as c01-c05; selftest FAIL 21/24 information only (same 3 as c05).
- Dump: dump-gen-c06/gen.* frames 3432-4084, 1651 keys, 1241 channels,
  not_evaluated 0, seal sha_before == sha_after == blend (dump-c06.log).
  v6.* hardlinked from unit3-build/dump.
- Compare FAIL 26 fails frames 3432-4084 (compare-c06.log; reproduce from
  PROJ `python3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c06 --gen gen --ref v6 --out work/u3-gen-c6/compare-c06.json`):
  all 26 are presence, `Shimmer bead | speedboat | rim` + `| core`,
  f3926-3938, ref True gen False. Everything else judged clean: matrix
  523509, presence 558315, colour 541140, head_geometry 7836, boat_arrow
  7836 (speedboat episode judged vs v6 axis, PASS), leader 1959, finite
  1108426, removed 2, camera worst 3.55e-05 px.
- Cause measured: GEN bead world scale ~1e-5 at f3932 (v6: 1.0), loc at
  hub (0.100,-0.580,0.124) vs v6 (0.289,-0.921,0.124). Spec anim is
  correct (loc x 0.015->0.708, scale 1e-5->1->1e-5, f3925-3939). The
  bead's matrix_parent_inverse in the library
  (unit3-build/assets/u3_props.blend, census object_parents) carries basis
  norm 1e-5 with the -61 deg speedboat rotation: extraction reparented it
  from the excluded `Vector | speedboat` to the 03.04 origin preserving
  world at rest scale 1e-5, so mpi absorbed the rest scale. It is the only
  mpi-norm outlier in spec/layout.json (all siblings 1.0). Correct mpi
  basis is the same rotation at norm 1 (world then matches v6 exactly:
  hub + R(-61)@[x,0,0] + z 0.04).
- Owner job already exists: U3-BEAD-ON-ARROW (scheduled, est 15, deps
  done): parent bead to built `Vector | speedboat`, prove it rides the
  shaft 3704-3849. It was never launched (outside C1). C6 now depends on
  it. Fix routes: library mpi correction or builder reparent support;
  either stales c01-c05 draft manifests (library/scripts bound), so it
  must not land beside the DAILY-U3-C5 assembly. A spec-anim compensation
  (scale/loc x1e5) was rejected as a symptom patch.
- Story census (story-census.log): no GridZ key; leaders only the 3 kept
  threads drawn 3432-4084; Fleet Houseboat/Speedboat drawn to f3643, gone
  f3644 (fleet-thread keep/drop ends f3643, threads kept, Hadi judges).
- Not drafted, not pinned, no film checks recorded, not delivered.
  After U3-BEAD-ON-ARROW lands: rebuild c06, re-dump, compare, pin
  draft/u3/c06/compare.json, draft 209 frames step3/40%/samples1, record
  draft-frames + every-frame-compare + unit-gate, register REV-U3-GEN-C6.
