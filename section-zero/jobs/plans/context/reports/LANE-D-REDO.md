# LANE-D-REDO — ineffective jobs redone (Hadi 20:18: INEFFECTIVE = REDO)

Generated 2026-12-11 20:23 EST. 72 ineffective jobs; 64 new pending redo jobs (rows 4000–4063); 8 already redone by an existing done follow-up (linked via redone_by, no new row).

Causes: unpasted rows 34, partial 11, wrong source 10, no primary read 6, wrong beat mapping 5, wrong clock 3, duplicate 2, other 1

Playbook lines changed: playbooks/CTX.md:16 (NOEMA PASTE + beat-file-absent trigger), playbooks/CTX.md:42 (CPT 404 trigger). AUD clock and Ravi paste-first causes were already fixed (CTX.md:41 at 19:23; WORKER_BRIEF.md:10/14).

| old id | cause | new id | playbook fix |
|---|---|---|---|
| CTX-H-B036 | duplicate: 4 of 5 bullets already filed by range row CTX-H-B036-040 | CTX-H-B036-R | duplicates are by design for range rows; no systemic line |
| CTX-H-B037 | duplicate: 3 of 5 bullets already filed (AGENTS.md camera/no-labels rules) | CTX-H-B037-R | no systemic line |
| CTX-H-later-R0201 | no primary read: memory notes only, H2 chat verify never done | CTX-H-later-R0201-R | no systemic line |
| CTX-C-B038-R0286 | other: 4 of 5 frame claims wrong vs cut (review block 1 ok / 4 wrong) | CTX-C-B038-R0286-R | single job, no systemic line |
| CTX-C-B039 | unpasted rows: Beat-38.pdf and plate-spacing bullets never reached B039.md | CTX-C-B039-PASTE | already fixed: WORKER_BRIEF.md:10/14 paste-first + PASTE job (existing redo, done) |
| CTX-S-B036 | unpasted rows: style claims only in the report, 0 S bullets in B036.md | CTX-S-B036-R | already fixed: WORKER_BRIEF.md:10/14 paste-first + PASTE job |
| CTX-S-B037 | unpasted rows: done-partial, claimed gap closure only in the report | CTX-S-B037-R | already fixed: WORKER_BRIEF.md:10/14 paste-first + PASTE job |
| CTX-L-B039-R1460 | no primary read: live fragment/authority not opened (authority n), 26 items from secondary notes | CTX-L-B039-R1460-R | no systemic line (L) |
| CPT-B011-B015 | no primary read: live fragment 404 + no Hadi chat read; concepts filed from beat files | CPT-B011-B015-R | playbooks/CTX.md:42 CPT 404 |
| CPT-B016-B020 | no primary read: live fragment 404 + no Hadi chat read; concepts filed from beat files | CPT-B016-B020-R | playbooks/CTX.md:42 CPT 404 |
| CPT-B032-B035 | no primary read: live fragment b031-035.json not opened (gh.py error), Doc/chat not read | CPT-B032-B035-R | playbooks/CTX.md:42 CPT 404 |
| CTX-H-B036-040 | partial: 7 HADI bullets verified but 0 gaps closed (H rule close ≥2) | CTX-H-B036-040-R | no systemic line |
| CTX-AUD-B036-ONS | partial: split part 1 (onsets only), table landed later | CTX-AUD-B036-PASTE | already fixed: WORKER_BRIEF.md:10/14 paste-first + PASTE job (existing redo, done) |
| CTX-AUD-B037 | unpasted rows: 17 onsets only in report, 0 rows in B037.md | CTX-AUD-B037-PASTE | already fixed: WORKER_BRIEF.md:10/14 paste-first + PASTE job (existing redo, done) |
| CTX-CODE-B042 | unpasted rows: no ## PICTURE (from code) section written (worker interrupted) | CLOSE-CODE-B042 | already fixed: WORKER_BRIEF.md:10/14 paste-first + PASTE job (existing redo, done) |
| CTX-CODE-B044 | wrong source: 3 of 5 code cites wrong (file:line drift) | CLOSE-CODE-B044 | cites rule exists: WORKER_BRIEF.md:15 (existing redo, done) |
| CTX-DOC-B041-045 | unpasted rows: 11 Doc/walkthrough quotes in report, 0 HADI bullets in B041–B045 | CTX-DOC-B041-045-R | already fixed: WORKER_BRIEF.md:10/14 paste-first + PASTE job |
| CTX-CODE-B039 | unpasted rows: 15-row PICTURE table pasted without pass tag (only 2 attributable) | CTX-CODE-B039-R | already fixed: WORKER_BRIEF.md:10/14 paste-first + PASTE job |
| CTX-CODE-B048-W | wrong source: cites off by 2–10 lines (entry.py) | CTX-CODE-B048-FIX-CITE | cites rule exists: WORKER_BRIEF.md:15 (existing redo, done) |
| CTX-CODE-B049-R | unpasted rows: READ half done, no WRITE half | CTX-CODE-B049-W | already fixed: WORKER_BRIEF.md:10/14 paste-first + PASTE job (existing redo, done) |
| CTX-STYLE-B040 | partial: 0 gaps closed (STYLE needs ≥2) + cutter ray colour wrong (amber, not green) | CTX-STYLE-B040-R | no systemic line |
| CTX-AUD-B075a | wrong clock: whisper word times used for pulse table | CTX-AUD-B075a-R | already fixed: playbooks/CTX.md:41 MEASURE (19:23) |
| CTX-AUD-B076 | wrong clock: speech end, gap, pace, timber onset, icon/label timing off vs 10 ms scan | CTX-AUD-B076-R | already fixed: playbooks/CTX.md:41 MEASURE (19:23) |
| CTX-AUD-B107 | wrong clock: whisper/silencedetect edges (1 ok / 4 wrong) | CTX-AUD-B107-R | already fixed: playbooks/CTX.md:41 MEASURE (19:23) |
| CTX-C-B036 | no primary read: SOURCE_MAP authority not cited (authority n) | CTX-C-B036-R3 | already redone (existing redo, done) |
| REVIEW-N-N-152 (Noema N-152) | partial: 4 ok / 1 wrong / 0 duplicate, below the effective bar | N-152-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-156 (Noema N-156) | wrong source: 3 ok / 2 wrong vs primary source (context/reports/REVIEW-N-N-156.md) | N-156-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-160 (Noema N-160) | wrong source: 1 ok / 4 wrong vs primary source (context/reports/REVIEW-N-N-160.md) | N-160-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-161 (Noema N-161) | wrong source: 2 ok / 3 wrong vs primary source (context/reports/REVIEW-N-N-161.md) | N-161-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-166 (Noema N-166) | partial: 9 ok / 1 wrong / 8 duplicate, below the effective bar | N-166-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-169 (Noema N-169) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-169-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-175 (Noema N-175) | wrong source: 2 ok / 3 wrong vs primary source (context/reports/REVIEW-N-N-175.md) | N-175-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-179 (Noema N-179) | partial: 0 ok / 0 wrong / 3 duplicate, below the effective bar | N-179-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-185 (Noema N-185) | partial: 0 ok / 0 wrong / 3 duplicate, below the effective bar | N-185-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-195 (Noema N-195) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-195-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-198 (Noema N-198) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-198-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-201 (Noema N-201) | partial: 0 ok / 1 wrong / 0 duplicate, below the effective bar | N-201-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-204 (Noema N-204) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-204-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-207 (Noema N-207) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-207-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-220 (Noema N-220) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-220-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-223 (Noema N-223) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-223-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-226 (Noema N-226) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-226-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-229 (Noema N-229) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-229-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-232 (Noema N-232) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-232-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-210 (Noema N-210) | wrong source: 4 ok / 2 wrong vs primary source (context/reports/REVIEW-N-N-210.md) | N-210-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-213 (Noema N-213) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-213-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-234 (Noema N-234) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-234-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-237 (Noema N-237) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-237-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-240 (Noema N-240) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-240-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-243 (Noema N-243) | wrong source: 2 ok / 2 wrong vs primary source (context/reports/REVIEW-N-N-243.md) | N-243-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-246 (Noema N-246) | wrong source: 3 ok / 2 wrong vs primary source (context/reports/REVIEW-N-N-246.md) | N-246-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-249 (Noema N-249) | partial: 1 ok / 0 wrong / 1 duplicate, below the effective bar | N-249-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-252 (Noema N-252) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-252-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-255 (Noema N-255) | wrong source: 3 ok / 2 wrong vs primary source (context/reports/REVIEW-N-N-255.md) | N-255-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-258 (Noema N-258) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-258-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-261 (Noema N-261) | partial: 0 ok / 1 wrong / 0 duplicate, below the effective bar | N-261-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-264 (Noema N-264) | partial: 6 ok / 1 wrong / 0 duplicate, below the effective bar | N-264-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-267 (Noema N-267) | wrong beat mapping: B070 has no beat file (ChatGPT beat number, not narration) | N-267-R | playbooks/CTX.md:16 NOEMA PASTE (beat-file-absent trigger) |
| REVIEW-N-N-270 (Noema N-270) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-270-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-271 (Noema N-271) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-271-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-274 (Noema N-274) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-274-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-277 (Noema N-277) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-277-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-283 (Noema N-283) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-283-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-286 (Noema N-286) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-286-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-289 (Noema N-289) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-289-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-292 (Noema N-292) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-292-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-295 (Noema N-295) | wrong beat mapping: B098 has no beat file (ChatGPT beat number, not narration) | N-295-R | playbooks/CTX.md:16 NOEMA PASTE (beat-file-absent trigger) |
| REVIEW-N-N-298 (Noema N-298) | wrong beat mapping: B101 has no beat file (ChatGPT beat number, not narration) | N-298-R | playbooks/CTX.md:16 NOEMA PASTE (beat-file-absent trigger) |
| REVIEW-N-N-301 (Noema N-301) | wrong beat mapping: B104 has no beat file (ChatGPT beat number, not narration) | N-301-R | playbooks/CTX.md:16 NOEMA PASTE (beat-file-absent trigger) |
| REVIEW-N-N-304 (Noema N-304) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-304-R | playbooks/CTX.md:16 NOEMA PASTE |
| REVIEW-N-N-307 (Noema N-307) | wrong beat mapping: B110 has no beat file (ChatGPT beat number, not narration) | N-307-R | playbooks/CTX.md:16 NOEMA PASTE (beat-file-absent trigger) |
| REVIEW-N-N-310 (Noema N-310) | unpasted rows: only a counts line in ## NOEMA, no claim bullets in the beat file | N-310-R | playbooks/CTX.md:16 NOEMA PASTE |
