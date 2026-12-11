# RESOURCES — sources we have but jobs under-use (resource scout, every 15 min)

| id | resource | path/link | serves | cites now | status | wired into | found |
|---|---|---|---|---|---|---|---|
| R-001 | grounded/story-timeline.json — per-beat seconds + full narration lines, ChatGPT beats 74+ | ~/workspace/section-zero/assets-intake/grounded/story-timeline.json | CODE B074–B082 | 0 | wired | SOURCE_MAP.md: grounded row; jobs/ctx/2198.md | 15:38 |
| R-002 | grounded/grounded.timing.json — word-level timings + confidence per beat | ~/workspace/section-zero/assets-intake/grounded/grounded.timing.json | CODE/AUD B074–B082 | 0 | wired | SOURCE_MAP.md: grounded row; jobs/ctx/2198.md | 15:38 |
| R-003 | voidblend/beats.json — earlier B046–47 render: narration, voice_request ids, frame counts | ~/workspace/section-zero/assets-intake/voidblend/beats.json | CODE B046–B047 | 0 | wired | SOURCE_MAP.md: B049–B063 row | 15:38 |
| R-004 | continuity/rel/story.py + timeline.json — ending blocking pass, cause-effect, local coords → book | ~/workspace/section-zero/assets-intake/continuity/rel/story.py | CODE B092–B107 | 0 | wired | SOURCE_MAP.md: B092–B107 row; jobs/ctx/2200.md | 15:38 |
| R-005 | mix/final-qa.json — cut assembly QA: 261.97 s, 7859 frames, 40 exact join sample frames | ~/workspace/section-zero/assets-intake/mix/final-qa.json | C/AUD B001–B020 | 0 | wired | SOURCE_MAP.md: Always-open; jobs/ctx/2199.md | 15:38 |
| R-006 | mix/spans.json — clip-span table: frame ranges → source clips | ~/workspace/section-zero/assets-intake/mix/spans.json | C B001–B020 | 0 | wired | SOURCE_MAP.md: Always-open; jobs/ctx/2199.md | 15:38 |
| R-007 | review/recognition.json — per-beat word start/end times (cross-check spec.json) | ~/workspace/section-zero/assets-intake/review/recognition.json | C/AUD B001+ | 0 | wired | SOURCE_MAP.md: Always-open; jobs/ctx/2201.md | 15:38 |
| R-008 | comment/cont-script.json — continuation-direction script lines B068–B070 | ~/workspace/section-zero/assets-intake/comment/cont-script.json | DOC/CPT B068–B070 | 0 | wired | SOURCE_MAP.md: B068 row; jobs/ctx/2202.md | 15:38 |
| R-009 | OBS_ness-highway.md — ness-highway design: wagon-on-road, 5 junctions, camera-ease rule (Muse observe doc, verify vs cut) | ~/workspace/section-zero/polish/plans/observe/OBS_ness-highway.md | S/CPT B091a–c | 0 | wired | playbooks/CTX.md: FAMILIES-S | 15:38 |
| R-010 | INTAKE_index.json — sha256 manifest of all 27 intake downloads | ~/workspace/section-zero/assets-intake/INTAKE_index.json | CODE all beats | 1 | wired | SOURCE_MAP.md: Always-open | 15:38 |
| R-011 | codex/direction-decision-records branch — Codex direction decision records + film assets | github hadi-nayebi/hadosh-production-contexts, branch codex/direction-decision-records | H/DOC ? | 0 | found | — | 15:40 |
| R-012 | HOLD-Section-Zero-Arc-v4-Voice-Delivery.md — arc + voice delivery doc | Drive Section Zero/working/ (Hadosh Studio - Muse) | H ? | 0 | found | — | 15:40 |

Rejected this run: Drive oned/computer/glaze.tar.gz (copies of local assets-intake authority, uploaded for Noema — no new source); Drive hq/HQ.json (operational cross-agent mailbox, not a beat source).
