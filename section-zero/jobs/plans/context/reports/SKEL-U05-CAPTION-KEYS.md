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

## Applied ESC-B049-BASE-0430 row 39851 (dispatcher, 2026-12-14 04:49 EST)

- Pristine base found on Ravi VM matching current staging: b046-050.json
  60370 bytes, sha256 76b33182b323997854f3cbdc3f1c6df093c8d97b9b4ba2bea82026cba4108a95,
  git blob 47669f89f8334375288816b5cf5ed4fba23b449f = stage state rem for
  system/scenes/section-zero/b046-050.json at head b53bd4f6 (04:23 EST).
- Diff confined to B049 written.caption (137 chars, exact locked line above);
  new file 60526 bytes sha256 03445c1f82a75f80beba239b4726e7af999d6870c50cf1b575dc79987b3f7a71.
  B046/B047/B048 subtree sha256 (canonical JSON, first16) identical before/after:
  a25c464e52d9e3c7 / 6056e394e94cef34 / 052fd66279f5aed9. B049 67388ca4c13221cd -> 1992031df8539906.
- Validators on assembled root: validate_compartments 0 errors 0 warnings
  (195 beats); validate_scene --no-smooth 0 errors 48 warnings (full run
  crashes in scene_motion smooth check, pre-existing, unrelated to caption key).
- stage_writer enqueue 1797241781087-ESC-B049-BASE-0430, spool blob
  108df1a864fef275afdec212acd8779bebd3c5eb != base 47669f89f8334375288816b5cf5ed4fba23b449f,
  queue=1 at enqueue; staging only, never live. json_writes=1 (enqueued).
  Parent 21675 flip still needs landed proof + different-worker review.

## Landed proof ESC-B049-LANDED-0500 row 40531 (dispatcher, 2026-12-14 05:06 EST)

- Spool 1797241781087-ESC-B049-BASE-0430 LANDED on staging muse/sz-next:
  stage ledger plans/jobs/ledger/stage-20261214-045321.json status
  landed-staging, commit/head 54e536bb8ac469d58543bcf741558879f5a39be2
  (04:53:21 EST); stage_writer --status queue=0 head=54e536bb,
  --head-check result match lag 0.0 min (local state.json, no GitHub call).
- Landed blob system/scenes/section-zero/b046-050.json in state.json rem =
  108df1a864fef275afdec212acd8779bebd3c5eb != base
  47669f89f8334375288816b5cf5ed4fba23b449f. Local copy matching landed blob
  byte-for-byte: work/39851/root/.../b046-050.json 60526 B sha256
  03445c1f82a75f80beba239b4726e7af999d6870c50cf1b575dc79987b3f7a71.
- B049 written.caption in landed fragment = 137 chars exact:
  "Remember this photograph? We gave each boat word two numbers, one for size and one for history. Together they gave each word a direction."
  (= written.narration; base caption absent).
- B046/B047/B048 beat subtrees identical base->landed. Recomputed
  sha256(json.dumps(beat,sort_keys=True))[:16]: B046 fe8a540b94338f2c,
  B047 d421497443ba7e95, B048 89d799f2cc77e6cf (both sides);
  B049 67388ca4c13221cd -> 1992031df8539906.
  NOTE discrepancy: a25c464e/6056e394/052fd662 in row 39851/report above do
  not reproduce under this (or compact/indent) canonical form, while B049's
  pair does; identical-before/after itself verified true. Corrected hashes
  above govern.
- validate_compartments.py on assembled root
  system/scenes/section-zero-b001-035.final.json (work/39851/root):
  COMPARTMENTS 0 errors, 0 warnings, 195 beats, exit 0.
- Staging only, never live. Parent 21675 Execute verify next.
