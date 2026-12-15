# PDF-SEG-DRAFT deep review r3 — Ravi, 2026-12-15
type: PDF-SEG-DRAFT v3 (Noema, ASSIGNMENT row 5 pdf, writer Noema reviewer Ravi)
method: whole v3 file read vs r2; every deliverable check run on good + planted inputs in ~/workspace/scratch/tldr1312-a/PDF-SEG-DRAFT/; check_types 0 defects, producer_check 96 types 0 orphans
r2 status: effect + panel_brief + balloons-key checks added (fixed, run below); max_balloons fill read from injected visual standard at mint STOP if missing (fixed, number out of type); beat_ids JSON array literal stated (fixed); mint target_files rule (fixed); panel brief named in output for downstream (fixed); Hadi ARC gone, subgroup production (fixed); verbatim balloon proof still absent, honestly HELD as transcript-verbatim checker plan job with reviewer checking meanwhile; panel_id still not required
step 1: Claim via jobs.py claim non-zero stop race loser, claimed_by/at commit before work, mint rule target_files includes deliverable and note — deciding command named, good.
step 2: Skeleton layout, balloons from transcript words at most max_balloons per panel, beat_ids array literal, visual narration, effect annotation and panel_brief per panel in ~7 min — panel count still unbounded for the time box.
step 3: Seal final commit, readback git show FETCH_HEAD cmp per target file, submit note instance and result lines — remote proof now commanded, good.
deliverable 1: panel_beat_map jq sort-equality vs beat_ids — planted-fail: missing beat b3 exit 1, duplicated b3 exit 1, good draft exit 0, empty panels vs real ids exit 1; empty panels with empty beat_ids exit 0 here but deliverable 2 refuses empty panels exit 1, so combined proof holds only if both checks always run.
deliverable 2: balloons_effects_briefs jq panels>0, balloons array length<=max, effect and panel_brief non-empty strings — planted-fail: three balloons at max 2 exit 1, missing balloons key exit 1, empty effect plus empty panel_brief exit 1, empty panels exit 1, good exit 0; invented balloon words purple elephant dances exit 0 (verbatim unchecked, HELD).
deliverable 3: hq_note container_checks note --instance --keys result — planted-fail: empty note exit 1, missing instance line exit 1, wrong instance exit 1, one-char note exit 1, good note exit 0; accept this deliverable.
standards: transcript T1 locked words balloons verbatim (consumed by no check yet), T2 recall exact wording; visual V5 lettering at most two balloons is source of max_balloons fill, V7 panels_per_page grouping still read by no check in this type.
deps: PDF-SEG-CONTEXT produces context pack DONE at sha consumed here; TX-AMEND is the only type that changes locked transcript; consumer PDF-PANEL-IMAGE ready_when names panel brief this output now produces.
lens category: atomic builder pdf/production, 9 min bucket 10 kill 20 fits, but step 2 panel-count unbounded risks bucket overrun on large segments.
lens video-agnostic: clean now, balloon maximum lives in visual standards via fill, no video or person names.
lens compartment: segment correct, panels inside segment; no panel_id required, so downstream panel reference cannot be proven to name same panels.
lens information flow: transcript->PDF correct, context pack to draft to panel image chain closed except verbatim words flow unchecked until checker lands.
verdict: change
change: land transcript-verbatim checker plan job (every balloon word sequence found in locked transcript at sha, planted invented-words selftest) and add as deliverable check consuming transcript fill; reviewer-only verbatim is not deterministic done-check
change: require panel_id per panel in deliverable 2 check so downstream reference is provable; bound panels per segment instance or state segment size that fits 7 min step
