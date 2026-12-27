# REV-U4-PHOTO-C2-REDO2 — verdict: shortcut

Rerun (cpulock --job REV-U4-PHOTO-C2-REDO2): proof.py rc0, 78 PASS,
RESULT PASS all, identical to proof.log except temp-dir path. Live
spec sha d3fdb55f046403a1aff3e3e3f6120910283d403e227da6b640db88e36f9812db
unchanged; no Blender. Census rev-redo2-census.log: 1 live photo-apply
record, 0 keys outside RECORD_KEYS; unseen plant kind 'DRAFT' refused
by name (HASH-CHECK REFUSE).

## Covered, right
Builder plants all refuse by name: manifest []/0/''/False, old-packed
record [], retime report [], old_image name missing both/record-only/
extraction-only, manifest image entry [], old_image []; good chain
PASS after. My plants (rev_redo2_plants.py, rev-redo2-plants.log, 53
plants): manifest/old-record/report/record = 'x'/3.5/True, spec [],
spec images [], manifest images/entry = None/[]/'x'/0, old_image =
None/[]/'x'/0 either side, old name = 123/''/None/[]/True equal both
sides, name mismatch, sha mismatches (image bytes, manifest, old-
packed, applied, retime dst), before-sha missing everywhere with
pristine passed, report pauses 'x', old_frames missing, kind 'DRAFT'
— all FAIL rc1 by name; good chain PASS before and after.

U4-PRINT-PLACEMENT registration complete and correctly scoped:
scheduled build, est 20, depends U4-PHOTO-C2-REDO2, claim_proof names
off-frame quad f708-791 (TL 99.5,419.5 in 512x288) and quad+pixel
proof at whole-unit application; hash_check fix explicitly out of
scope. No change needed.

## MUST-FIX (c: hash_check is the mandatory hole-closure; wrong PASS
feeds the whole-unit build)
JSON null is the one non-object shape still silently skipped.
load_json returns None for missing/unreadable AND for a valid JSON
`null`, and the redo2 guards read `if x is not None and not
isinstance(x, dict)`, so manifest=null (record sha matching),
old-packed.json=null and retime-report=null each PASS rc0 with their
whole check group unjudged (reviewer plants manifest_None /
old_rec_None / report_None). Record=null FAILs rc1 but misnamed
"missing/unreadable". Cause: the None sentinel conflates absent with
null — enumerating non-object shapes missed the shape the loader
itself produces. Fix structurally, not by adding a null plant alone:
load_json returns a distinct sentinel (or raises) for missing/
unreadable so every loaded value, null included, reaches an
unconditional isinstance-dict FAIL by name; plants for null at all
four load sites in proof.py. Redo scope is exactly this.

## Archive
- Retime report src=123 crashes with TypeError traceback (rc1, fails
  closed, never a wrong PASS; dst=[] FAILs by name via `or ''`).
  Disposition: job U4-PHOTO-C2-REDO3 (same guard pass: non-string
  src/dst FAIL by name). Lesson folded into worker_build photo line:
  plant JSON null at every load site; a loader returning None for
  missing conflates absent with null.
