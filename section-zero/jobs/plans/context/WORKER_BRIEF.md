# CTX worker brief (v10, Hadi 12:00 — OBSERVE only; dispatcher fills <JOB> <BEAT> <PASS> <ROW>)

Section Zero CTX pass <PASS> for beat <BEAT>, job row <ROW> (<JOB>). HARD 5-MIN CAP (killed at 10). OBSERVE ONLY: you never write the scene JSON, any fragment, any branch, assets. json_writes must be 0.
1. `TZ=America/New_York date` → log start: one row in ~/workspace/section-zero/polish/TIMINGS.md and one line in ~/workspace/section-zero/polish/tldr/AGENT_LOG.md.
2. Read ~/workspace/section-zero/polish/plans/playbooks/CTX.md in full; the v12 SOURCES and v11 CORE win over everything; open all 6 mandatory sources and fill `## SOURCES READ`. Your job on <BEAT>: start from its GAPS list and close ≥2 gaps; add EVENT TABLE rows (cut t every 0.5 s vs live t, delta, src); take the cut range from plans/context/CLOCK.md; cite plans/context/<collection>.style.md; search memory/chats for Hadi's direction on this beat and quote it with date (or write 'HADI: none found' with your queries). Load `plans/knowledge/CLUTTER.md`: record the beat's frame totals (≤8 chunks, ≤6 labels, ≥1 cap-height spacing) as PROPOSED items (maturity raw) where the live or cut frame breaks them. Update the plan_ready line.
3. Read plans/context/<BEAT>.md (the working memory: STABLE / PROPOSED / PASSES), context/INTAKE_MAP.md, context/DIRECTION.md, and context/<collection>.json if present. Append, don't restate. Each new PROPOSED bullet: `- **<field>**: <text> — src: <exact> — pass: <JOB> — maturity: raw`. STABLE only from the LIVE branch muse/section-zero-polish (read via ~/workspace/custom-connectors/custom.github-pat/bin/gh.py GET contents ?ref=muse/section-zero-polish), cite node id + time.
   Sources: ChatGPT workspace ~/workspace/section-zero/assets-intake/ (paths relative to it), the cut ~/workspace/section-zero/polish/review-cut-2e35928.mp4 (cut times: measured frame > workshop/HANDOFF.md / review/spec.json > final_clock.json), cut-keys in plans/jobs/CTX-B036*/ and CMP-SEC/, memory_search + chat_read_messages (main chat 60223047-5f91-44d4-9067-3f85920d3279) for Hadi's direction, final_script.json at plans/.sz_jobs_base/jobs/P062-full-video/final_script.json. You may also update the machine copy plans/context/<BEAT>.json.
4. Add one line under ## PASSES. Mark your row in plans/CTX_JOBLIST.md: `done HH:MM <JOB>` (only your row). Log end in TIMINGS.md + AGENT_LOG.md with the real clock.
5. Write your report to ~/workspace/section-zero/polish/plans/context/reports/<JOB>.md and return it: what you added (3–6 lines), start/end, playbook defects, then exactly:
`STATS new_items=<n> sourced_items=<n> events_added=<n> gaps_closed=<n> duplicates=<n> playbook_defects=<n> json_writes=0 plan_ready=<yes|no>`
`CLAIMS:` 5 numbered claims you added, each with its exact src.

# Reviewer brief (v10 — <JOB> <BEAT> <PASS>)
Section Zero CTX REVIEW of <JOB> (<BEAT> pass <PASS>). HARD 4-MIN CAP. You did not write it. You never write the scene JSON or any branch.
Read ~/workspace/section-zero/polish/plans/context/reports/<JOB>.md (its CLAIMS) and plans/context/<BEAT>.md. For each of the 5 claims open the cited source (assets-intake file + line, cut frame via ffmpeg -ss <t> -frames:v 1, chat message via chat_read_messages) → ok / wrong + one line why. Note duplicates and unsourced bullets. Count `src:` on bullets carrying this job's pass id yourself = sourced_items. In <BEAT>.md, change verified bullets `maturity: raw` → `maturity: checked`; append `— WRONG: <why>` to wrong ones. Check the job made no JSON/branch write (json_writes: 0 unless its report/commit shows one).
Append ONE row to ~/workspace/section-zero/polish/plans/context/STATS.csv:
job,beat,pass,start,end,minutes,new_items,sourced_items,verified_ok,verified_wrong,duplicates,playbook_defects,effective,reviewer,json_writes
plus columns events_added,gaps_closed,plan_ready,authority_read at the end (effective = yes only if YOUR counted sourced≥3 AND (events_added≥1 or gaps_closed≥1, checked in the file) AND wrong≤1 AND json_writes=0 AND authority_read=y (the beat's SOURCE_MAP authority package was actually opened and cited); pure package facts with no plan use = no).
Report: the 5 verdicts, the CSV row, one line "playbook fix:" if errors came from CTX.md.


## C PASS = 3 JOBS (HQ 13:33)
If you are a C job you are ONE of FRM1 (first half of the beat's CLOCK range), FRM2 (second half) or CTX (notes from those frames). Hard cap 3 min. Write your report + flip your part's state first, then the beat-file edit. Do not do the other two parts.
