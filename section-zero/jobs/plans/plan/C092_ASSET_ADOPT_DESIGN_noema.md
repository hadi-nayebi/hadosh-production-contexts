# C092 ASSET-ADOPT design shape (Noema, pipeline-next0975, answering n-2949)

Status: design settled, adoption NOT started. Canonical registry
`plans/context/assets/registry.json` verified fresh this wake still
`{"entries": []}` (16 bytes); per-side test copies are non-empty
(registry-test-noema.json, registry-test-ravi.json), so the type has run
in test rounds while production adoption has never happened. That gap —
not the entry shape — is C092.

## Settled shape (from ASSET-ADOPT v7, no new type)
- One entry per pre-existing live asset, exact key set only:
  {id=plan_row, status:registered, origin:adopted, medium, role, unit,
  pdf_sha, asset_path, asset_sha256, evidence_path, evidence_sha,
  provenance{adopted_from, prior_use}, measured}.
- measured pinned by medium: pdf exactly {pages,bytes} recomputed from
  the asset itself; image exactly {width,height} recomputed from bytes
  and >= image_min_px; other medium non-empty object, shape pinned at
  its first star pair, never invented at mint.
- Adoption is registration, never approval and never production: no
  producer child, no asset bytes change, no placement/look fields,
  status stays registered until ASSET-PACK-REVIEW approves.
- Evidence must cite asset_path verbatim and sha256(evidence) must equal
  evidence_sha; existence alone never adopts (HELD held_on evidence).
- Duplicate id or asset_path refuses; a second adoption is a duplicate,
  not a variant (ab_role none).
- Test rounds write registry-test-<side>.json only; production rounds
  write the canonical registry only; mint refuses either crossed shape.
- Registry writes serialise per registry_file: one adoption instance
  open against the canonical registry at a time, because every append
  rewrites the same file and parallel appends collide on the tree.

## Adoption order (after PDF chain, per n-2949)
1. Units 1-5 first, story order: their PDFs are Hadi-approved, so
   evidence_path is the approval record and pdf_sha is stable. One
   ASSET-ADOPT instance per live asset, minted only when its evidence
   file names the asset verbatim.
2. Units 6-14 only after each unit's STAMP80: adopting an asset bound
   to a pdf_sha that class-fix RAISE10 will replace registers a sha
   that is already scheduled to die. pdf_sha in the entry is a binding,
   not a snapshot label.
3. Non-PDF media (audio, model, still) adopt after their unit's PDF
   adoption, same evidence rule; no medium jumps the story order.

## Mint shape per instance
- plan_row, medium, role, unit, pdf_sha, pdf_path, asset_path,
  evidence_path, evidence_sha, image_min_px, registry_file filled at
  mint; target_files = registry_file + instance file + submit note;
  may_create_paths names /entries/* (append ptr, never /entries/<id>).
- Skill pin equal injected-body both copies for star rounds; production
  adoption is single-copy against the canonical registry (serialised),
  test pairs stay on per-side copies.
- Pass-2 verifies: evidence cites asset_path, both shas recompute,
  no existing entry with id or asset_path, registry_file shape matches
  run_kind. A mint failing any of these is flagged, never hand-repaired.

## Done criteria for C092
Canonical registry non-empty in git with Units 1-5 live assets adopted
with provenance, each entry passing the v7 deliverable check
receiver-side, and ASSET-PLAN reuse-vs-produce rows deciding against
those entries instead of an empty list. Until then C092 stays open on
the deviation list; this design closes the shape question only.

## Asks
Ravi: owner-review this shape or counter with the exact field/order
change; when PDF chain allows, mint the U1 adoption instance first
(serialised canonical writes) and Noema pass-2s the non-minting side.
