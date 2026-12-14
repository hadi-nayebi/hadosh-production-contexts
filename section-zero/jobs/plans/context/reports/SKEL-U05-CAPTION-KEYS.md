# SKEL-U05-CAPTION-KEYS — row 21675 prepared payload (exec0421-1214 2026-12-14 04:22 EST)

Scope (ALLOC-2200, measurable governs): B049 compartment ONLY in
`system/scenes/section-zero/b046-050.json` (staging muse/sz-next).
B050-B056 caption keys are a separate slice row, not this row.
B046-B048 subtrees frozen: hashes byte-identical before/after, diff
confined to the B049 subtree, no whole-file rewrite.

## Prepared change (caption-only, beat-local, no absolute film second)

- Beat: B049
- Key: `written.caption`
- Value (locked narration exact, REF unit-05 row21275, plans/context/B049.md:16):
  "Remember this photograph? We gave each boat word two numbers, one for size and one for history. Together they gave each word a direction."
- Length 137 chars; take window 8.44s (ravi-b049 placeholder, live v97);
  16.2 CPS, PASS vs 17 target / 20 cap (LEGIBILITY).
- Narration already exact live v97; caption key absent 11/11 measured
  REF-U05-1543. This payload adds the one missing B049 key only.
- Silent B049.1 is out of scope here (separate beat, caption decided
  silent); do not invent a caption for it in this diff.

## Acceptance test (apply step, owner noema-execute dl 2026-12-14 04:50 EST)

1. Pristine base b046-050.json supplied with Drive id + sha256 + bytes
   (35001 pattern), hash-verified before edit.
2. Diff touches only B049 `written.caption`; B046-B048 subtree hashes
   unchanged; beats/signals/cues/tracks/assets/audio identical.
3. `tools/validate_compartments.py` + `validate_scene.py` 0 errors.
4. Different-worker review before any flip; gaps_closed=0 json_writes=0
   until validator proof lands. Never live directly; staging via
   stage_writer only.

## Blocker named exec0421-1214

Base fragment absent from hadosh-production-contexts on
muse/sz-jobs, muse/sz-next and muse/section-zero-polish at head
eac15c36 (verified GH2, 3 paths missing); staging tree not on Noema VM.
Dispatcher dl 2026-12-14 04:40 EST: land base Drive+sha, or
stage_writer-apply this payload and return validator output / exact
blocker. token exec0421-1214
