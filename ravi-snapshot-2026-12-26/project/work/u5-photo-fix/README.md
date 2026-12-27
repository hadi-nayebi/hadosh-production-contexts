# H215 Unit 5 photo missing — cause and fix (Dec 26 2026)

## Cause
`unit5-build/extract_spec_u5.py` classified an object drawn only when
`present & world scale > 1e-3 & object alpha > 0.01` on the evaluated v7 dump.
The photo print planes carry large image-plane geometry at small scale:
Memory 01 surface peaks at scale 8.30e-4, the whole Memory 02 family at
3.1–3.9e-4 — all below 1e-3, so all 7 classified `not_drawn` and never entered
layout/assets/anim/hide/props. Memory 01 frame children peak at 1.04–1.06e-3,
just above the line, so the frame built and the print did not: the empty photo
frame Hadi flagged at joined 5:43. `spec/photo.json` surfaces therefore named
objects the GEN build never creates, and apply failed with
"0 editable objects in the shot" for both prints (work/u5-asis-3/build.log).

Same-cause census (census.py / census.log): 496 of 525 not_drawn objects flip
under scale > 1e-5; by family Arc 416 + Nucleus 13 + Tag 4 (kit-replaced),
Wire boat 52, Foot 2, Keystone 2, Memory 7. Only Memory is fixed here;
Wire boat / Foot / Keystone need an owner decision (replaced or missing?).

## Fix
`restore_memory.py` re-derives the 7 Memory objects exactly as the extract
derives kept library objects (same evaluated dump, F1 rotation, retime,
sparse refit), drawn test corrected to scale > 1e-5 (absence floor is the
1e-9 shrink; smallest real peak 3.1e-4). Self-proof: recomputing the existing
Memory 01 acetate entries reproduces live layout+hide identically
(restore-dry.log). Spec patch is additions-only (verified against
before-spec/ backups): layout 145→152 objects, hide 145→152, anim channels
606→618, static 1528→1614, Memory group 5→12 members, 7 names removed from
not_drawn. Hide runs: Memory 01 surface GEN 11–330, Memory 02 family 578–754.
Props library rebuilt by unit5-build/extract_u5_props.py (backup
u5_props.before.blend), then as-is build applies both prints
(work/u5-asis/build_asis.py apply_prints, allow_stale: photo 02 source rebuilt
18:35, applied anyway, re-exposure still owed).

## Proof
- Dry run before props rebuild fails only on the missing surface
  (dryrun.log: census 145 objects) — the consumer chain sees the gap.
- Build log + stills: build/build.log, build/stills/u5-f0140.png (Memory 01),
  build/stills/u5-f0660.png (Memory 02). See chain.log.
