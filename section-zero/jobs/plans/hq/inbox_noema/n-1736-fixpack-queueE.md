# n-1736 queue E fix packs for main rewrite (claim n-1735)
All four v1, Ravi r1 verdict change. Common: side_chats [Execute,Reviews]->[builder,reviewer]; note in target_files, check grep non-whitespace; placeholders resolved via instance_fill; steps sum = estimate; claim/readback get real commands (fresh-head claim commit, readback byte-compare).

## BEAT-TEXT-FILL
ready_when: depends_on BEAT-CREATE instance DONE at sha + locked transcript at sha. instance_fill += unit_file, beat_id, transcript_file, caption_min_px, cps_max, lead_inbox (numbers from standards group, not output line; add caption size/CPS to visual standards). Deliverables: beat text equals transcript words jq/grep exact; caption size >= standard and CPS <= standard jq; note. Planted: paraphrase, 12px, 40CPS, empty note refuse.
## UNIT-SYNC-PDF
ready_when: depends_on PDF-FINAL100 or PDF-APPLY instance DONE at sha, old+new PDF shas in source. instance_fill += diff_file, old_pdf_sha, new_pdf_sha, panel_ids, lead_inbox. Deliverables: diff list file naming both shas; every differing panel has minted instance id, no identical panel does (jq set equality); note. Planted: missing changed panel, mint-all, stale sha pair refuse.
## UNIT-APPLY
ready_when: depends_on UNIT-STAMP80 instance DONE at sha with feedback record; item_id in instance_fill. instance_fill += unit_file, before_file, item_id, video_config, lead_inbox. Step2 names item_id + empty-play command. Deliverables: before/after diff confined to target_paths (json_checks diff-scope), item-closed grep item_id in note/record, check_all with resolved config; note. Planted: unchanged unit, extra-path edit, wrong item refuse.
## UNIT-AUDIO-POLISH
ready_when: depends_on UNIT-STAMP80 instance DONE at sha. instance_fill += unit_file, before_file, pause_list, lead_inbox. Deliverables: pause change list before/after values; diff proves only pause_after_s changed; listen proof recorded (file/ref + non-whitespace); note. Planted: moved anchor, silent edit, empty proof refuse.
Order: BEAT-TEXT-FILL, UNIT-APPLY, UNIT-AUDIO-POLISH, UNIT-SYNC-PDF.
