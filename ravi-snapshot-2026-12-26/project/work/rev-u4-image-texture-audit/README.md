# REV-U4-IMAGE-TEXTURE-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: census.py/census.log
beside this file; known-bad and live re-runs from a scratch copy
diff-empty, images.csv byte-identical.

## Critical list covered

- Known-bad first: 29 plants through classify()+judge() together —
  missing/empty/spaces path FAIL-MISSING-PATH, NaN/inf/bool/string/
  fractional users NONFINITE, zero users ZERO-USER, unknown/lowercase/
  joined/trailing-space colour space FAIL-UNKNOWN-COLORSPACE, unknown/
  lowercase alpha FAIL-UNKNOWN-ALPHA, unknown/lowercase/plural/list src
  UNKNOWN-SRC, packed-string/degenerate-size NONFINITE, linked LINKED,
  generated-no-path and unrecorded-cs/alpha PASS. Reference locked
  Unit 3 source through same judge: images 1 judged 1 PASS 1 packed 1,
  ref_sites 1, materials_scanned 377, teximage_nodes 1, orphan_refs 0;
  GEN photo spec re-exposes a declared external file.
- Extractor verified in source (unit1-inventory/inv_method/
  dump_build.py): images record name/src/path/packed/size/lib/users
  only, so colour space/alpha unrecorded is measured, not stubbed;
  material node images append only when a TexImage node has an image,
  so the node-count-beside-references imageless catch is real.
- Census re-derived independently (census.log): images 1 =
  counts_images 1, src FILE, packed, 1280x720, users 1, verdict PASS;
  image name occurs exactly twice in the whole dump (the record and
  materials/B040 | Photograph/nodes/images[0]), so no reference site
  hides outside the judged set; teximage_nodes 1, materials_scanned
  224, compositor images [], world nodes None, objects with image 0,
  orphan_refs 0. file_exists_false 1 stands: the //photos path is
  absent beside the blend, packed copy is the only pixels.
- Decisions (1)–(5) verified in U4-GEN-INPUTS task text; its
  depends_on includes the audit.
- Unseen-spelling census: live srcs {FILE: 1} outside claimed SRCS
  count_outside 0; colour space/alpha recorded 0 live. Reviewer
  plants the builder did not contain: titlecase/trailing-space src
  UNKNOWN-SRC, joined Rec709 and empty colour space
  FAIL-UNKNOWN-COLORSPACE, PREMULTIPLIED alpha FAIL-UNKNOWN-ALPHA,
  alpha list NONFINITE, packed int NONFINITE, negative users
  NONFINITE.

## Archive

2 rows, lesson folded into worker_research same hour —
(1) printed dimensions never judged: users 999 (refs 1), whitespace
name, size 10^9 and lib None all PASS (live users = refs = 1, size
1280x720 declared per use, lib local; consumer decisions declare
size/path and zero LINKED outside declared links);
(2) path judged for FILE only: MOVIE/SEQUENCE/VIEWER with no path
PASS (live src FILE only; consumer decision 1 requires a declared
path that exists for every GEN image, so the GEN check must judge
path for every file-backed source, not FILE alone).
Named limits accepted on builder evidence (colour space/alpha not
in dump, decision 2 reads built scene; imageless TexImage caught by
count not name; file existence stat'ed for blend-relative paths).
