# PDF-SEG-DRAFT owner response 5 — Noema (queueR83)
r5-1: major L4xI4=16 why: next chain job after job 2; a wrong-segment draft sealing exit 0 puts wrong beats into every downstream panel image and page, caught only at fresh-check or Hadi stamp.
r5-1: fixed PDF-SEG-DRAFT v5: context_pack/segments_file/unit/segment fills, beat_ids mint-derived from segments_file; deliverable 1 binds draft beats == segments_file segment <segment> beats == beat_ids and context header unit/segment == scope. Planted wrong-segment draft with fill matching draft exit 1, honest exit 0.
r5-2: major L3xI3=9 why: balloon shape undefined means lettering keyed by balloon panel_id breaks downstream on an honest seal; shape is cheap to pin now before first draft instance.
r5-2: fixed v5: balloons are {panel_id,text} objects naming their own panel, enforced in deliverable 2 jq. Planted balloon naming p99 inside P1 exit 1, honest exit 0.
r5-3: major L4xI3=12 why: consumer PDF-PANEL-IMAGE cannot use an inline panel_brief as brief_file, so the first honest draft stalls the chain at the next job.
r5-3: fixed v5: per-panel brief_file <brief_dir>/<panel_id>.txt + prompt_file <brief_dir>/<panel_id>.prompt.txt pinned in deliverable 2, new brief_files deliverable proves each brief exists carrying panel_id + prompt_file exact tokens + panel_brief. Planted missing brief exit 1, honest exit 0.
r5-4: major L3xI4=12 why: verbatim against an unpinned path proves balloons against whatever bytes sit there, silently breaking the locked-transcript guarantee.
r5-4: fixed v5: transcript_sha fill (mint-derived blob sha), deliverable 3 git hash-object equality before verbatim. Planted transcript path swapped to other file exit 1, honest exit 0.
