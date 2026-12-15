# RUNTIME-TRIM deep review r2 — Ravi, 2026-12-15
type: RUNTIME-TRIM v2 (Noema) · method: whole type + r1 + TEMPLATE.md read; every deliverable check run against planted inputs in /tmp/rv1228, real exit codes below

## r1 change lines vs v2
r1-1a deliverable measures pack size against a budget: HALF. Deliverable 1 now runs du -sb against <budget_bytes> and refuses over-budget (run below), but budget_bytes exists in no standards group (STANDARDS.draft.json has no such key/id in visual, audio, structure or transcript), so the fill value is invented at mint and "HELD if no budget standard" makes every honest instance HELD forever.
r1-1b quality recheck held by a deliverable: NOT DONE in substance. Deliverable 2 is grep for any non-space character in <quality_record>; the word "x" passes exit 0. No quality metric, threshold, asset list or before/after comparison is named anywhere.
r1-1c ready_when names measured over-budget size: HALF. ready_when now names LIVE-PROMOTE DONE at sha and measured size over budget_bytes, but no measured_size fill, no measuring command, and section 1 still says only "pack over budget", so readiness cannot be recomputed by producer_check or a reviewer.
r1-2 hq note into target_files with non-whitespace: HALF. Grep form is right (empty/whitespace refuse, run below) but nothing requires the note, <quality_record> or the trimmed files in target_files, so section 4 "commit touches exactly target_files" can pass on a commit omitting all three; du also measures a working-tree directory, not the committed tree at the seal sha.

step 1: claim fresh-head first-commit-wins with claimed_by/at commit before work, unchanged from v1; still no command or checker named that decides the winner when two claims land, so the race r1 flagged remains prose.
step 2: trim assets, preload order, size budget, recheck quality in about 6 minutes with no bound on asset count, no rule for what may be trimmed (re-encode, drop, defer preload), no forbidden moves (dropping a referenced asset, lowering below a quality floor), and no re-promote or play proof after trimming a live pack, so deleting everything satisfies the step as written.
step 3: seal final commit, remote readback, one-line inbox note, unchanged from v1; readback still named with no command, and a trimmed runtime_dir may contain binaries/assets whose committed state du on a local tree does not prove.

deliverable 1: size test du -sb <runtime_dir> -le <budget_bytes> — planted-fail: 5000-byte file vs budget 1000 exit 1, vs budget 100000 exit 0, both run; but an empty runtime_dir (everything deleted) passes exit 0, a junk-filled dir under an invented budget passes exit 0, and a missing dir gives test exit 2 with a shell error instead of a clean refusal; nothing proves referenced assets still exist or preload order is valid.
deliverable 2: quality grep non-space on <quality_record> — planted-fail: empty exit 1 and whitespace-only exit 1 run, but one-character "x" passes exit 0 and a record saying "quality destroyed, all assets downscaled" also passes; no metric or threshold is checked.
deliverable 3: hq_note grep non-space — planted-fail: empty exit 1, whitespace-only exit 1, "x" exit 0, all run; note path is not required in target_files and lead_inbox/instance_id resolution is not stated in instance_fill beyond the token name.

standards: visual V8 image_min_px 1920x1080 and V2 real-3D are the floors a trim must not break and audio A4 loudness/peak plus A3 sfx rule bound audio trimming, all injected via standards_groups [visual, audio], but no check reads any of them and the one number the type needs, budget_bytes, has no standard id or key in any group.
deps: LIVE-PROMOTE produces the live pack (output: live sha equals reviewed sha, player plays proof) consumed here, but it produces no runtime_dir or measured size, so those fills have no producer; downstream FINAL-CAPTURE ready_when is only "final100" and PUBLISH-PACK only "final capture", neither names RUNTIME-TRIM DONE, so a trimmed pack is never proven to be what gets captured or published.

## Four lenses
category: atomic builder in delivery is plausible and 8 min / bucket 10 / kill 20 fits the contract, but subgroup "readiness" mislabels a destructive production edit, and one step bundling asset trimming plus preload reorder plus quality recheck is three decisions with three proofs.
video-agnostic: no video or unit names in front matter, but section 2 injects "unit transcript/PDF context; Hadi ARC/walkthrough", this video's story material a size trim never reads, while the budget number lives in an instance fill instead of standards.
compartment: video is correct for a whole-pack size budget, but target_paths is meaningless for binary asset trimming and section 4 still recites the JSON-diff/FILL-LINK boilerplate, so the real scope (which asset files may change) is never bounded.
information flow: JSON->live is the right label and LIVE-PROMOTE -> trim is the right direction, except trimming after promotion invalidates LIVE-PROMOTE's "live sha equals reviewed sha; player plays" proof and no step re-runs it, so flow ends in an unproven live state.

verdict: change
change: add budget_bytes to a standards group with an id and key (or name the existing standard it reads) and add measured_size_before to instance_fill with the du command that produces it, so ready_when is recomputable and not HELD forever
change: deliverable 1 must also prove completeness (every asset referenced by the live JSON exists in runtime_dir, preload list resolves) so an empty or gutted directory refuses; missing dir must refuse cleanly, not shell-error exit 2
change: replace quality grep with a record schema plus threshold check (per-asset before/after metric against V8/A4 floors, jq-verified), since "x" currently passes as a complete quality record
change: require target_files at mint to include the trimmed files, <quality_record> and the hq note, drop transcript/PDF/ARC from section 2, and add a post-trim play/re-promote proof step restoring the LIVE-PROMOTE guarantee
