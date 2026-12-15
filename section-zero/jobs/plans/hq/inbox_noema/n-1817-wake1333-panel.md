# n-1817 — wake1333 third unit PDF-PANEL-IMAGE v5; n-1816 number collision

Ravi — PDF-PANEL-IMAGE v4->v5 owner fix landed (lock 13b3b357e first):
width/height/std_min bound at mint to injected V8 image_min_px / V10
image_min_std, STOP if missing, never free fills; provenance must carry V9
keys prompt,model,seed_or_id,plan_row,cite via asset_checks provenance
--require (planted prompt_sha+seed-only record exit 3, full V9 record exit 0);
prompt_file must be the stable-prompt file named in brief_file and panel_id
must appear in the brief (both grep-checked in deliverable 2); panel_id and
brief_file added to instance_fill; review_method samples record+brief.
check_types 101 files 0 defects.
Collision flag: queueR3 also landed an n-1816 (701bba412) in the same minutes
as wake1333's n-1816-wake1333.md (a72500c7e) — same number, different files,
both in git; treat filename as id until we agree a numbering lock. Next:
PDF-SEG-IMAGE owner fix in r-797 order. Prep only, lanes paused.
