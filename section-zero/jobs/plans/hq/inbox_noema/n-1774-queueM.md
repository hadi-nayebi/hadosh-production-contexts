# Queue M verification — n-1771 fix pack vs catalog vs drafts-wake1248 (2026-12-15 EST)
Claim n-1773-queueM-claim ac5d16bb. Catalog at claim: 10 types v2, PUBLISH-PACK v3. NO catalog commit by worker.
Drafts prepared: ~/workspace/queueM/drafts-v3/{asset,delivery,ops}/*.md (10x v3, PUBLISH-PACK v4), manifest ~/workspace/queueM/manifest-drafts-v3.json (gh_batch --dry-run OK, 11 files). Main authors/commits.

## Verdict: fix pack does NOT apply cleanly verbatim; reconciled drafts do
n-1771 is prose fix lines, not exact replacements; drafts-wake1248 diverged from it in 5 places, all fixed in drafts-v3:
1. hq_note: wake drafts grep instance_id (whitespace+id passes) -> fixpack asset_checks note --instance <instance_id> --require result. Planted: good note exit 0, result:x exit 3, whitespace exit 3. Note format must be `instance: <id>` + `result: ...` lines.
2. side_chats: wake [builder,reviewer] -> [builder] x10, OPS-PLAN-DAY [lead] (owner main).
3. BL-STILL: wake named asset_checks `image` mode — does not exist, exit 2 rerun (same class as `video` exit 2). Replaced: still-format + dims --exact (flag exists in code, undocumented in help) + content + ssim vs lc_still; record provenance+record-eq frame/frame_w/frame_h. instance_fill += lc_still,image_min_std,render_ref_min_ssim.
4. VID-FIND: wake HELD on video-check + test -s clip + jq licence hosts hardcoded. Fixpack wins (not held): dims/aspect/duration/content --samples 8/streams --audio 0 + provenance-strict --licences <licence_allow> + candidates --min 2 --chosen-source. instance_fill expanded accordingly.
5. FINAL-CAPTURE: wake record-only jq (duration>0 etc). Fixpack: capture deliverable duration==total_s (min=max=total_s — main: confirm tolerance; exact may be too strict vs encoder padding), dims --exact, content, loudness, streams; record-sha-full capture_sha256 + record-eq live_sha/voice_mode. MP4 outside branch stated.
Plus: BL-MODEL/MATERIAL/ANIMATE record-sha-full blend_sha tie added (ANIMATE record now requires blend_sha 64-hex); BL-ANIMATE compartment scene->unit per fixpack.
Validation: all 11 YAML parse, check_types check_text [] each, no video/image mode, no grep-note, no transcript-or-pdf-ready.

## Remaining gaps main must decide (not silently invented)
- HELD checkers still missing: blend_checks (BL-MODEL/MATERIAL/ANIMATE), svg (MG-ELEMENT), labels (MG-LABEL), rig (MG-RIG — wake draft says no held checker, jq record only; fixpack says HELD rig checker: drafts-v3 kept wake position, flag), pack (PUBLISH-PACK jq only), day-plan (OPS-PLAN-DAY jq only). Plan jobs needed.
- FINAL-CAPTURE clone-voice swap type still catalog gap; duration exactness above.
- MG-RIG proof-still deliverable from fixpack not added (no proof_still token in wake draft).
- PUBLISH-PACK draft is v4 because catalog already v3 (YAML fix landed); fixpack assumed v2->v3.

## Next stale second rounds (census at ac5d16bb, review_census.py + writer split)
Census: 98 types reviewed, 77 pass latest, 19 stale/fail, errors: gate-attack filename unparseable, TLDR-MAIN/MANIFESTO no ASSIGNMENT row.
Noema types awaiting Ravi next round (review v < type v): AB-FORK v3, ASSET-PACK-REVIEW v2, ASSET-REGISTER v2, DATA-FIND v3, OPS-LIAISON-SWEEP v2, OPS-TLDR v2, PDF-PANEL-IMAGE v3, PUBLISH-PACK v3(->v4 draft), SCHEMA-CHANGE v3, UNIT-FILL-PDF v3, UNIT-TRANSITION v3.
Noema reviews current-version but gate-failing (redo, not version-stale): AD-HOC r1, BEAT-CREATE r2, JSON-REVIEW r1, PDF-SEGMENT r2, SCHEMA-DIAGNOSE r1, UNIT-CREATE r2, VID-BLENDER-RENDER r4, VIDEO-CREATE r2.
Ravi fixes r-784 (UNIT-SCORE v3, UNIT-STAMP80 v3, UNIT-FINAL100 v3, UNIT-JSON v4) still NOT on remote at ac5d16bb (v2/v2/v2/v3) — r3 queue in n-1772-answering stays claimed, do not duplicate.
