# Unit 4 image/texture audit (Dec 26, 2026)

Read-only prep. Evidence: `audit.py`, `known-bad.log`, `run.log`,
`rerun.log` (diff-empty), `images.csv` (1 row).

## Method

Every image record in the Unit 4 dump judged, reconciled with the
dump counts; every image reference site judged (material node
images across 224 materials scanned, compositor, world, object
empty-display), with TexImage node count beside references so an
imageless texture node cannot hide. Known-bad plants through
classify()+judge() together first: missing path, NaN users,
unknown colour space near-miss, plus alpha, source, packed, size
and linked shapes. Locked Unit 3 source and its GEN photo spec
through the same judge as reference.

## Findings

- KNOWN-BAD PASS, plants 29, bad 0. Reference Unit 3 source:
  images source 1 judged 1, PASS 1, packed 1, ref_sites 1
  material, materials_scanned 377, teximage_nodes 1,
  imageless_teximage_nodes 0, orphan_refs 0. Its GEN spec declares
  the photograph material, surfaces 1, draft and final exposure
  files, final_size 1280x720: the packed source image is
  re-exposed and applied as a declared external file, never shown
  as packed library state.
- Unit 4 census: images source 1 judged 1 named_unjudged 0
  difference 0, counts_images 1 agree 1, verdicts PASS 1,
  packed 1, unpacked 0, zero_user 0, linked 0.
- The one image is the B040 full exposure photograph, src FILE,
  size 1280x720, users 1, refs 1 at material B040 Photograph,
  teximage_nodes 1, imageless_teximage_nodes 0, orphan_refs 0,
  ref_sites source 1 judged 1 difference 0.
- file_exists_false 1: the external file its path names is absent
  beside the blend, so the packed copy is the only pixels. That is
  the silent dependency GEN must not inherit: unpack or relink
  without a declared asset and the photograph breaks.
- colorspace_unrecorded 1 and alpha_unrecorded 1: the extractor
  records neither colour space nor alpha mode, so both are judged
  on plants only live and must be read from the built GEN scene.
- Synonym object names 4, named in run.log: the photograph rig
  and its paper, rim and full frame surfaces. They are the
  consumer surface, not images; no other image-like name exists
  outside the judged set.

## Decisions for U4-GEN-INPUTS

1. GEN images are declared external or linked assets with a
   declared path that exists, or re-exposed from the GEN scene
   like the locked Unit 3 photograph; never silently packed, and
   never a path whose file is absent.
2. Colour space and alpha mode are declared per image in the
   spec and read back from the built scene (the dump records
   neither); the photograph declares its colour space explicitly
   under the film Rec709 colour.
3. GEN check re-proves zero FAIL-MISSING-PATH, zero
   FAIL-UNKNOWN-COLORSPACE, zero FAIL-UNKNOWN-ALPHA, zero
   ZERO-USER and zero LINKED outside declared library links, and
   TexImage nodes equal image references (zero imageless).
4. Every image reference site is declared by material or node;
   zero orphan references.
5. Image size is declared per use (draft and final exposures
   declared separately, as the Unit 3 photo spec does).

## Named limits

Colour space and alpha mode are not in the dump (judged on plants,
unrecorded live; decision 2 reads them from the built scene). An
imageless TexImage node records no reference in the extractor, so
it is caught by node count beside references, not by name. File
existence is stat'ed for blend-relative paths only.
