# Pending job queue (Hadi 22:53): every pending job has a 50–100 word objective doc; Ravi keeps ~9 (never 10+) running across stages, picks the next pending job as slots clear.

| id | stage | stretch | title | status | doc | assignee |
|---|---|---|---|---|---|---|
| P001 | EXECUTE | b021-025 | Run B021–025 plan v2.2 end to end | split 01:29: finished items → Ravi VERIFY/merge; tilt #16b/#10 open (J0041 loops orphaned), see execute/HANDOFF-P001.md | jobs/pending/P001.md | ravi |
| P002 | EXECUTE | b026-030 | Run B026–030 plan v2.1 end to end | pending | jobs/pending/P002.md | ravi |
| P003 | EXECUTE | b031-035 | Run B031–035 plan v2.1 end to end | pending | jobs/pending/P003.md | ravi |
| P004 | PLAN→EXECUTE | b001-010 | Pulse retime outside B011–015, incl. Beat 7 | pending | jobs/pending/P004.md | ravi |
| P005 | PLAN→EXECUTE | root | Continuous music across all score joins | pending | jobs/pending/P005.md | ravi |
| P006 | OBSERVE | b049-107 | Concept ladder and concept sphere (Hadi idea 22:40) | done J0009 (ac57510b) → OBS-P006, awaits Hadi placement + prompt choice | plans/observe/OBS_concept-ladder.md | ravi |
| P007 | OBSERVE | b083-086 | Language-space transition visuals | done J0015 (4a9d8f55) → OBS-P007 "Sheets", commit e04c1fb | jobs/pending/P007.md | ravi |
| P008 | OBSERVE | b021-035 | Yacht mismatch from B021 onward | done (J0020, 6e70de3) | jobs/pending/P008.md | ravi |
| P009 | OBSERVE | tools | Renderer not fully deterministic | pending | jobs/pending/P009.md | ravi |
| P010 | EXECUTE | b036-040 | Cut B037–038 voice lines from clean dialogue | pending | jobs/pending/P010.md | ravi |
| P011 | REVIEW | all | Fakery and effectiveness audit of finished jobs | recurring — last run 23:24 (J0022, 0 faked), next ≈23:50 | jobs/pending/P011.md | ravi |
| P012 | OBSERVE | b036-086 | Score source after 4:00 | done (J0024, 76a25a4) | jobs/pending/P012.md | ravi |
| P013 | PLAN | b011-035 | Values vs directions: plan + voice-take request | done (J0011, a82e042; HQ m-muse-006) | jobs/pending/P013.md | ravi |
| P014 | PLAN→EXECUTE | tools | Generic time-insert tool | done 2026-12-10 23:52 (J0018, fe2c7b8) | jobs/pending/P014.md | ravi |
| P015 | EXECUTE | b011-035 | Place values-vs-directions takes | pending | jobs/pending/P015.md | ravi |
| P016 | OBSERVE | b049-107 | Story arc after concept space (Hadi 23:07) | done — waiting on Hadi (story questions) | jobs/pending/P016.md | ravi |
| P017 | RES→PLAN→TOOL | tools | Variable 4–6 beat stretches by talking point | done (J0021; tool bf01ed1 awaiting integration) | jobs/pending/P017.md | ravi |
| P018 | FIX | muse/sz-plans | Repo organisation fixes from audit J0022 | done (J0023, acb8c52) | jobs/pending/P018.md | ravi |
| P019 | TOOL→VERIFY | root | Integrate variable stretches (waits root lock) | pending | jobs/pending/P019.md | ravi |
| P020 | TOOL | split config | Regroup B078–B107 after story decisions | proposal done in P033 (plans/plan/split_config.arc-v4.proposal.json); apply after P019 + inserts | jobs/pending/P020.md | ravi |
| P021 | TOOL→VERIFY | tools | Merge time-insert tool + sz_job --add | pending | jobs/pending/P021.md | ravi |
| P022 | RES→OBSERVE art | none | Void-space art direction + concept frames | done (J0028, b329a91; awaiting Hadi pick) | jobs/pending/P022.md | ravi |
| P023 | OBSERVE | none | Story arc revision (Hadi 23:57) | done (J0025 v2 30b03b0, v3 fd0488f) — 5 story questions + runtime open | jobs/pending/P023.md | ravi |
| P024 | PLAN→EXECUTE | b016-020 + b021-025 | Remove register/keeper/ribbon from B019–021 | pending | jobs/pending/P024.md | ravi |
| P025 | PLAN→EXECUTE | b031-035 + b016-020 | Small JSON tidy from CND-1 | pending | jobs/pending/P025.md | ravi |
| P026 | OBSERVE | none | Observe date-tag clock skip ~93.5 s + speedboat ring nondeterminism | pending | jobs/pending/P026.md | ravi |
| P027 | PIPELINE | plans | Edit CND-1 lessons into playbooks + housekeeping | done (J0029, 0e4140b) | jobs/pending/P027.md | ravi |
| P028 | OBSERVE+art | none | Ness highway: word chain + wagon frames | done — awaiting Hadi style pick | jobs/pending/P028.md | ravi |
| P029 | ART/TOOL | render slot | Real 3D motion prototype, nested local spaces (rescoped 00:53 → data sets + curve spec + player proof; J0032 8f1f7c9) | done | jobs/pending/P029.md | ravi |
| P030 | OBSERVE | none | Phrase→word chain | done | jobs/pending/P030.md | ravi |
| P031 | PIPELINE | render_slot | Fast lane + chunking + watchdog | done J0035 (8cb4ce1, 60ac466) | jobs/pending/P031.md | ravi |
| P032 | TOOL | after P031 | TOOL-3DLINE re-dispatch | VER-P032 FAIL (5a51ebf) → P032-F J0053 fixed @ca5884a → needs re-review items 2+5, then integrator merge; R43–R49 partly (curve/bundle/wiggle) | jobs/pending/P032.md | ravi |
| P033 | PLAN | arc docs, plans B076+ | Lock B078–B107 to Hadi's answers | done J0037 00:45 ([67b0781](https://github.com/hadi-nayebi/hadosh-production-contexts/commit/67b0781547f607b3fd71cbfcebb0e5a48edf83e2)) | jobs/pending/P033.md | ravi |
| P034 | OBSERVE/PLAN | arc v4 doc, VOICE_BATCH | Boatness possible-word arc + definition chain to -ness | done J0043 8c0dd53 | jobs/pending/P034.md | ravi |
| P037 | PIPELINE | VER-P032 PASS | TOOL-3DLINE R43–R49 + T6–T8 + probes | pending | jobs/pending/P037.md | ravi |
| P038 | OBSERVE→CONDENSE | — | fal.ai voice study + VOICE_FAL knowledge doc + playbook pointers | done (ead80dc) | J0050 | ravi |
| P041 | PLAN→FIX | P001-V merged | B021 tilt re-plan | done 02:55 J0063 → plan/PLN-P041-tilt.md; spawned P058–P061 | plan/PLN-P041-tilt.md | ravi |
| P035 | EXECUTE | — | nested-spaces proof iteration | done 01:49 · 762ab88 · prototype v5 | jobs/pending/P035.md | ravi |
| P043 | GEN | P032-F merged | nested-spaces proof v6 | pending | jobs/pending/P043.md | ravi |
| P044 | TOOL | — | render-slot FIFO fairness | done J0059 cf36679 | plans/jobs/J0059-slot-fifo/EXE-P044.md | ravi |
| P045 | TOOL | — | fast checks via warm server | done 02:26 J0060 192bd3b; ACTIVE 02:31 (J0067: live 9a6f50d, wt refreshed, server restarted, repeat hold 8 s) | jobs/pending/P045.md | ravi |
| P040 | TOOL | — | Live player loading page: one bar, last-5 change-log cards, Play (no autoplay) | done 02:16:08 (J0056) | jobs/J0056-changelog-ui/ | ravi |
| P047 | FIX | J0066 | live.js retry failed pictures + honest message | done v44 dcef584 | jobs/pending/P047.md | ravi |
| P048 | FIX | J0065 | tray axis/area labels handwritten in ink on the tray (no plaque) | done 03:38 live v45 93bcb51 (reviews J0076 FAIL → J0089 PASS, merge J0095 PASS); proxy Drive 12AkTMrPCUJBuhSqJuAIDOZ3v1vgyMzqg | jobs/J0065-traylabels/ | ravi |
| P052c | FIX | Codex m-muse-012 reply | B007 back to original line: place cloned take, sign, time removal, card | pending | jobs/pending/P052c.md | ravi |
| P052b | AUDIO | — | B007 original-line take requested HQ m-muse-012 (9416a41); DECISIONS voice-07 note corrected | done | jobs/pending/P052c.md | ravi |
| P050 | FIX | Codex m-muse-011 reply | B032/B033 slower takes (B033-02 tray line already placed by P053, live v37) | pending | jobs/pending/P050.md | ravi |
| P049 | AUDIO | — | B032/B033 too-fast takes: measured, HQ m-muse-011 (f9e2e19), P050 | done | jobs/J0064-voice-pace/MEASURE.md | ravi |
| P054a | PLAN | B013–B015 quoted "twice" token (green number ink, born at hinge, stays through label trade, seats on 4→8 span; names fade) | done 02:53 J0073, plan 6b814c1 → EXECUTE via P054 combine (lock b011-015; rebase on P051 Ravi takes, re-measure onsets) |
| P054b | PLAN | B026–B027 richer direction animation (new B027 line) | done 02:48 J0074, plan c16454b → EXECUTE via P054 combine after P051+P048 merge (lock b026-030) |
| P054c | PLAN | B029–B030 richer animation (yacht components, 1D echo, pair size/history) | done 02:50 J0075, plan 9f6db46 → EXECUTE via P054 combine after P051+P048 merge (lock b026-030) |
| P053 | FIX | — | B033 'Now, back to the tray.' restored (B033-02) | done J0071 live v37 73e332b | jobs/J0071-b033-tray/ | ravi |
| P058 | TOOL | root/player | views interpolate:"warp" (nearest still warped, no cross-fade) for B021 tilt | done 03:26 J0082 → live 7321ad8 (review J0094 PASS) | jobs/J0082-viewswarp/EXE-P058.md | ravi |
| P059 | EXECUTE (BL-S heavy) | b021-025 | B021 tilt renders: proxies, tray 12–40, book 37–40, boat views after the flip | PAUSED 04:04 (J0083): tray proxies 29/29 + book done; tray finals 0/29, boats 0/78 — resume notes in P059.md | jobs/pending/P059.md | ravi |
| P060 | EXECUTE | b021-025 | B021 tilt JSON: pose table, warps, lift+flip, finals swap | pending — P059 proxies READY (J0083 out/tray-px, HANDOFF-P060.md) | jobs/pending/P060.md | ravi |
| P061 | VERIFY | b021-025 | Verify B021 tilt V1–V14 | pending (after P060) | jobs/pending/P061.md | ravi |
| ravi-sub | P056 family→category + B075a (J0080) | 2026-12-11 02:55:14 | done (e2f6a48) |
| P062 | PLAN | — | full-video overnight build plan (Ravi voice, ≤15:00) | done 03:03 J0086 → plan/PLN-P062-full-video.md; spawned P065–P088 | plan/PLN-P062-full-video.md | ravi |
| P065 | FIX | — | script lock: final narration into JSON/VOICE_BATCH/Doc | done J0088 (cc1c9b2) | jobs/pending/P065.md | ravi |
| P066 | TOOL | P019/P021 | structure: fragments for all stretches, playUntil prefix rule | done J0090 (live 9fc5e35) | jobs/pending/P066.md | ravi |
| P067 | AUDIO | P066 | one continuous score full length + auto-duck | pending | jobs/pending/P067.md | ravi |
| P068 | AUDIO | P064 (+P063) | place all Ravi takes, write beat clock | pending | jobs/pending/P068.md | done J0107 428dd9e ravi |
| P069 | EXECUTE | P066/P064/P068 | P069 — BUILD B036–B040 (workshop) | pending (prep may start now) | jobs/pending/P069.md | ravi |
| P070 | EXECUTE | P066/P064/P068 | P070 — BUILD B041–B045 (workshop) | PAUSED — built J0100 (muse/sz-b041-045@5dcc3c3), awaiting P086 verify | jobs/pending/P070.md | ravi |
| P071 | EXECUTE | P066/P064/P068 | P071 — BUILD B046–B050 (workshop→computer) | pending (prep may start now) | jobs/pending/P071.md | noema |
| P072 | EXECUTE | P066/P064/P068 | P072 — BUILD B051–B055 (space3d) | pending (prep may start now) | jobs/pending/P072.md | noema |
| P073 | EXECUTE | P066/P064/P068 | P073 — BUILD B056–B060 (space3d) | pending (prep may start now) | jobs/pending/P073.md | ravi |
| P074 | EXECUTE | P066/P064/P068 | P074 — BUILD B061–B065 (space3d) | pending (prep may start now) | jobs/pending/P074.md | ravi |
| P075 | EXECUTE | P066/P064/P068 | P075 — BUILD B066–B072 (space3d) | pending (prep may start now) | jobs/pending/P075.md | ravi |
| P076 | EXECUTE | P066/P064/P068 | P076 — BUILD B073–B077 (space3d) | pending (prep may start now) | jobs/pending/P076.md | ravi |
| P077 | EXECUTE | P066/P064/P068 | P077 — BUILD B078–B082 (space3d) | pending (prep may start now) | jobs/pending/P077.md | ravi |
| P078 | EXECUTE | P066/P064/P068 | P078 — BUILD B082a–B082d (space3d) | pending (prep may start now) | jobs/pending/P078.md | ravi |
| P079 | EXECUTE | P066/P064/P068 | P079 — BUILD B083–B086a (space3d) | pending (prep may start now) | jobs/pending/P079.md | ravi |
| P080 | EXECUTE | P066/P064/P068 | P080 — BUILD B086b–B087 (space3d) | pending (prep may start now) | jobs/pending/P080.md | ravi |
| P081 | EXECUTE | P066/P064/P068 | P081 — BUILD B088–B092b (space3d) | pending (prep may start now) | jobs/pending/P081.md | ravi |
| P082 | EXECUTE | P066/P064/P068 | P082 — BUILD B093–B094d (space3d) | pending (prep may start now) | jobs/pending/P082.md | ravi |
| P083 | EXECUTE | P066/P064/P068 | P083 — BUILD B094e–B094j (space3d) | pending (prep may start now) | jobs/pending/P083.md | ravi |
| P084 | EXECUTE | P066/P064/P068 | P084 — BUILD B095–B099 (space3d) | pending (prep may start now) | jobs/pending/P084.md | ravi |
| P085 | EXECUTE | P066/P064/P068 | P085 — BUILD B102–B107 (space3d) | pending (prep may start now) | jobs/pending/P085.md | ravi |
| P086 | VERIFY | each build | verify template, one per P069–P085 | pending | jobs/pending/P086.md | ravi |
| P087 | VERIFY | merges / 06:30 | full-length check both modes + morning review proxy | pending | jobs/pending/P087.md | ravi |
| P088 | DOC | P065/P068 | whole-narration Doc = built script + new timecodes | pending | jobs/pending/P088.md | ravi |
| P057 | PLAN | — | P057 — B082a–d visual story in local maps (J0079, sz-plans 00092ac) | done | plan/PLN-P057-b082-visual-story.md | ravi |
| P057x | EXECUTE | P057, P037, P043 | P057x — build B082a–d local maps per PLN-P057 §6 (into the B081-086 build / P062 full video) | pending | jobs/pending/P057x.md | ravi |
| P089 | ending B108–B109 attention, leave computer | pending | 03:31 |
| P090 | job composition layer (atomic + composite playbooks) | done J0099 03:42 (sz-plans 6e93c9c; sz_job.py reviewed J0102 PASS + fix de1529d, live 8699f9c 03:49) | 03:31 |
| P067m | merge full-length score, gain −3 dB, after P068 | pending | 03:35 |
| P094 | backward reviewer (rolling) | pending | 04:04 |
| P095 | alternates A/B in player | pending | 04:04 |
| P096 | ending alternates plan | pending | 04:04 |
| P097 | assets ahead (rolling) b046-060 | pending | 04:04 |
| P098 | heavy-lane hogging fix | superseded by P100 | 04:21 |
| P059 | tilt finals (paused 0/29 finals, proxies done) | paused; resume after P100 | 04:21 |
| P099 | JSON-first review tool (render only flagged spots) | pending (after P100) | 04:21 |
| P100 | pause & release + async render queue | RUNNING with P101 (dbf38702) 04:24 | 04:24 |
| P093 | B033 Let's keep that picture | LIVE 9bcfec9 04:20 (integrated by main) | 04:20 |
| P101 | TOOL warm-server reload thrash, fast lane killed at 120 s | pending (from J0109) | 04:26 |
| P102 | B032 canoe/kayak pulses 0.36 s apart | pending fast (from J0109) | 04:26 |
| P101 | warm-server reload per branch scene kills fast checks (12/53 since 03:00) | RUNNING inside P100 job 04:24 | 04:24 |
| P102 | B032 canoe/kayak pulses 0.36 s apart | pending — next free slot (before P097) | 04:24 |
| P094 | backward review pass 1 | paused J0109 (0:00–1:20 pictures + all audio done); 1:20–4:00 pictures → review loop | 04:24 |
| P107 | FIX | b011-015 | B015 "anything" chip clipped at right frame edge (review OBS 0448 R2) | pending — coordinate with P054a rebuild; fast lane | jobs/pending/P107.md | ravi |
| P108 | VERIFY→FIX | b031-035 | B034 houseboat/speedboat pulses: do they still fire? (review OBS 0448 R7) | pending — verify-first, fast lane | jobs/pending/P108.md | ravi |
| P109 | FIX | b011-015 | B012 triple simultaneous pulse at 55.338 s (review OBS 0448 R1) | pending — fast lane | jobs/pending/P109.md | ravi |

- 04:34 EST J0113 (P101): shared warm review server RESTARTING with the P101 cache version (runs from plans/jobs/J0113-p101-renderinfra/wt; same player). Expect one slow first load; if checks fail it is rolled back to pipeline/wt at once.
- 04:37 EST: VM restarted ~04:35 (uptime reset, /tmp wiped, warm server gone). J0113 starting the shared warm server now (P101 version from plans/jobs/J0113-p101-renderinfra/wt).
| P078 | B082a-d build: J0098 paused 04:25 (built 5a09176), worker died 04:37, chk4 render lost | RESUMED as P078-R (eb433472) 04:38 | 04:38 |
| P103 | job system → GitHub muse/sz-jobs (shared, synced), heavy files → Drive | pending — FIRST next slot (Hadi 04:38) | 04:40 |
| P068 | Ravi takes + beat clock | LIVE 428dd9e 04:40 (B046–B109 narration placed, 13:45.8; playUntil still B035) | 04:41 |
| P067m | music merge (score after 4:00, gain −3 dB) | pending — FIRST next slot (no music after 4:00 now) | 04:41 |
| P104 | older B001–B035 voice overlaps | pending (fast fix) | 04:41 |
| P105 | time fit / tighten silences after P068 | pending (after builders) | 04:41 |
| P051 | B013–B031 values lines | J0069 paused, committed e250857, reviewer died; MERGE job P051-M (b21ec2f4) 04:44 with hold-removal first (no frozen B027/B030) | 04:44 |
| P054x | richer animation B013–B030 (apply_p054a/bc after P051-M) | pending | 04:44 |
| P091 | B022 galleon circle | J0104 paused 04:43 (920f684, ring not rendering); RESUMED P091-R 04:45 | 04:45 |
- 04:44 EST J0113: warm server swapped to the P101 cache version for its 5-check test (~5 min). PLEASE do not restart it meanwhile; J0113 puts the pipeline/wt version back if the test fails.
| P092 | Play button | LIVE a3dda9b 04:47 (sound-start timeout fallback) — live phone check dispatched | 04:48 |
| P106 | Play follow-ups (5 small) | pending fast fix | 04:48 |
| P107 | REVIEW condense (CONDENSE DUE, 5 reviews) | pending | 04:48 |
| P071 | build b046-050 | ASSIGNED to Noema via Drive hq/HQ.json r-001 04:55 | 04:55 |
| P072 | build b051-055 | ASSIGNED to Noema (after/parallel P071) | 04:55 |
| P106 | Play follow-ups + FALLBACK CLOCK 1.5x FAST (live check 04:51) | done — live 937520c v59 (J0126, review J0135) | 05:20 |
| P073 | build b056-060 | ASSIGNED Noema r-003 | 04:58 |
| P074 | build b061-065 | ASSIGNED Noema r-003 | 04:58 |
| P096 | ending alternates plan | ASSIGNED Noema r-003 | 04:58 |
| P097 | assets ahead B046–060 | ASSIGNED Noema r-003 | 04:58 |
| P070 | build b041-045 | built 5dcc3c3, J0100 paused; verify P086-V041 dispatched 04:59 | 04:59 |
| P078 | B082a–d maps | P078-R done 31b071f 04:55 (JSON audit fixes); verify P086-V082 dispatched 04:57 (incl. +3.54 s insert at B083) | 04:57 |
| P108 | JSON-M condense (CONDENSE DUE) | pending | 04:57 |
| P063 | two voice modes | LIVE 7b9932f 04:58 (J0087, reviews J0111/J0120/J0122) | 04:59 |
| P109 | REVIEW condense (7 since last) — merge with P107 | pending | 04:59 |
- 05:00 EST J0113: local tools updated (reviewed J0123 PASS): warm_png no longer goes COLD when only live.js differs (compares capture files with the server's real root); render_slot runs a 2nd heavy slot when free mem >1.5 GB. Rollback copies in plans/jobs/J0113-p101-renderinfra/rollback/.
| P051 | values lines merge | J0118 paused: unhold-only still froze B027 6.5 s; Ravi chose full P054b+c (minus b021-025 dims) → P051-M2 dispatched 05:03 | 05:03 |
| P103 | job system on GitHub (muse/sz-jobs) + assignee + pause/resume | CUT-OVER 05:03: plans/ synced to muse/sz-jobs (seed 77 commits); new sz_job.py LIVE fca64fb 05:12 (review J0129 pass); every job state change now commits to muse/sz-jobs | 05:03 |
| P110 | URGENT Ravi-only real + whole film playable (slates) | dispatched 05:08 | 05:08 |
| P069 | b036-040 built ffe4fa4; verify folded into V041 (integrate B036 then B041, playUntil B045) | 05:08 |
- 05:11 EST J0113: P101/P100 MERGED (b5710e3). Warm server restarting from pipeline/wt (same code as the test server); async render runner starting (tools/render_runner.py). New: tools/render_request.sh + sz_job job pause/ready/resume/waiting (COMMON.md rule).
| P110 | CONDENSED | tools | TOOL condense due (J0129 printed CONDENSE DUE: 5 TOOL jobs incl. J0113/J0116/J0129) | pending | — | ravi |
| P111 | sz_job fixes: no commit on failed job end; dedupe rows by id after merge; README path jobs/jobs; hourly jobs push in TLDR | done — live e4c52fd (J0172, review J0176 pass) | 05:18 |
| P112 | audio.js overlapping starts → unstoppable sound (J0135 concern) | pending — fast-fix/tool | 05:20 |
| P071 | build b046-050 | RUNNING J0160 noema EXECUTE (observe/plan done, rough stand-ins r-004, staging build; docs jobs/J0138-p071-b046-050/) | 05:20 |
| P072 | build b051-055 | RUNNING J0161 noema EXECUTE (observe/plan done; docs jobs/J0139-p072-b051-055/) | 05:20 |
| P073 | build b056-060 | PAUSED J0162 noema before fragment edit (RESUME.md in jobs/J0140-p073-b056-060/) | 05:20 |
| P074 | build b061-065 | PAUSED J0163 noema before fragment edit (RESUME.md in jobs/J0141-p074-b061-065/) | 05:20 |
| P096 | ending alternates plan | PAUSED J0164 noema (3 variants A/B/C written, EXECUTE pending default choice; jobs/J0142-p096-endings/) | 05:20 |
| P097 | assets ahead B046-060 | RUNNING J0165 noema (plaques/void labels/wire built locally, VERIFY FAIL fix jobs F1-F4 in doc; jobs/J0143-p097-assets/) | 05:20 |
| P113 | earlier-parts improvements + transcript audit | PAUSED J0166 noema OBSERVE/PLAN done, ranked jobs ready for allocation (jobs/J0144-p112-earlier/) | 05:20 |
| P075/P076 | plan proposals by Noema (assignee stays ravi, NOT claimed) | docs jobs/noema-proposals/ | 05:20 |
- 05:25 EST J0113/J0137 DONE: P101 asset cache + P100 runner live (b5710e3); runner pid in plans/render_requests/runner.pid. Loads still 32-41 s idle / 90-120 s under load (player decode-bound): follow-ups in plans/jobs/J0113-p101-renderinfra/REPORT.md.
| P113 | Player: parallel/lazy image decode so scene load <30 s (generic live.js/player.js; PLAN+REVIEW) | pending (tool) | 05:26 |
| P114 | Render infra follow-ups: scene load outside fast cap, reuse one browser context, restore P100 pause extras lost in P103 merge (--wait reason, ready-if-renders-done), runner stop kills renders | pending (tool) | 05:26 |
| P115 | TOOL condense (9 jobs) + REVIEW condense (10 jobs) | pending (condense) | 05:26 |
| P113 | B036–B045 follow-ups: chip size, B040→B041 gap, music, stage join | pending | 05:26 |
- 05:28 EST P091 DONE: Beat 22 galleon circle live 0fe9448 (v62), J0119; J0104 superseded. CONDENSE DUE for JSON-M (9) and REVIEW (12) — queue CONDENSED jobs.
| P115 | condense due: REVIEW (14), JSON-M (9), TOOL (9) — one CONDENSE worker per category | pending (condense) | 05:29 |
| P067m | music merge J0121 PAUSED waiting root lock (P051-M2); resume via plans/jobs/J0121-music-merge/RESUME.md as soon as root free | ready-when-lock | 05:29 |
| P116 | (renumbered from my P113) player parallel/lazy image decode, scene load <30 s | pending (tool) | 05:29 |
| P117 | B031–B045 word chips cap ~20 px <27 px floor — fix once across range; camera move tray→window instead of dissolve at 271.6 | pending (fix) | 05:29 |
| P113 | Pause during voice-switch load restarts sound (audio.js) | pending | 05:32 |
| P118 | (agent-created as P113) setVoice generation check: pause during voice-switch load must not restart sound — see jobs/pending/P113.md | pending (fast fix) | 05:32 |
| P119 | B082a–d follow-ups: pulses on spoken nouns, S6 make-arrows end-on, S7 arrows ~200 px, B082d Ravi take re-say "houseboat" (ASR hears house, boat) | pending (fix) | 05:38 |
| P121 | time_insert.py must shift absolute keys inside fragment spaces/camera blocks (B082 risk) + test | pending (tool) | 05:38 |
| P122 | B022 galleon loop too small on phone (44×22 px @720p, 1.0 s) — make it orbit visibly (Hadi 03:41) | pending (fix) | 05:42 |
| P123 | B036–B040 zero pulses incl. "mark" (B038 ring does draw 4:14.75–4:15.1) | pending (fix) | 05:42 |
| P119 | sz_jobsync.txn docstring stale (says every SystemExit is committed; now only commit_msg exits) — one-line doc fix next time the file is touched (review J0176 note) | pending (tool, tiny) | 05:51 | ravi |
| P121 | (update 05:53) time_insert.py does NOT shift fragment spaces keys — confirmed by J0128 (shift_spaces.py workaround in J0118-values-merge/work128); fold into tool + also presplit for dual-clock cues | pending (tool) | 05:53 |
| P122a | B033-01 "hadi" variant points to line-b033-01-ravi — fix mapping (check after P110) | pending (fast fix) | 05:53 |
| P126 | B032–B035 stills >3 s (4.2/8.0/6.0 s pixel-confirmed) — add purposeful slow moves | pending (fix) | 05:55 |
| P127 | Voice gaps B033b→B034 1.50 s, B082→B082a 2.71 s (B040→B041 is P105) | pending (fix) | 05:55 |
| P128 | B083+ shows stale B040 tray after B082d (b036-040 layer to 1e9, b083 nodes empty) — end layer + slate | pending (fix) | 05:55 |
| P124 | FIX | b036-045 | B036–045 visuals 2.133 s early vs placed voices (v-cues + keyframes on old clock; P068 reset never landed) — re-base +2.133 s (review OBS 0552 R1) | **INVALID — do not execute (review OBS 0652 + Ravi HOLD 05:55): root clock maps JSON visual times +2.1333 s in film time, so v-cues already land on voices; executing would make visuals 2.133 s LATE. Recommend close.** | jobs/pending/P124.md | ravi |
| P120 | FIX | b041-045 | B042–045 pulse cues ~0.5 s before their words in the placed takes (measured on wavs; J0124 fixes not in live) — measure onsets, retime (review OBS 0552 R2, corrected; after P124) | pending — fast lane (no longer gated on P124: P124 invalid per OBS 0652, pulse cues are film-time values) | jobs/pending/P120.md | ravi |
| P125 | VERIFY→FIX | b036-040 | B040 shutter: 0.87 s sustained sound overlaps voice 0.73 s; file is not the 0.089 s click the why claims — ear-check + loudness vs voice (review OBS 0552 R3) | pending — verify-first, fast lane | jobs/pending/P125.md | ravi |
- 05:58 EST REVIEW (sz-review-loop): P101 FIXED (merged b5710e3; this pass's 160–240 s render ran clean through the new runner). NOTE: QUEUE carries P119 twice (05:38 B082a-d follow-ups; 05:51 sz_jobsync docstring) — one needs renumbering; review jobs P124/P120/P125 filed to avoid the collision.
- 05:58 EST REVIEW notes: B034–B035 13 s hold + B032 5 s freeze (160–240 s pictures) independently confirmed — already covered by P126 (OBS-backward2 J0173); B026–B030 statics (160–196 s) → b026-030 lock owner (P051-M2); B036–040 no pulses → P086-V041 verify.
| P129 | Tighten uncovered long voice gaps + check butted lines (learning loop topic 1, PACING.md) | pending (fix) | 06:06 |
| P129 | Warm review server goes stale/stuck after many wt refreshes (06:05–06:16 every fast hold killed at 120 s; restart fixed it: load 13.7 s, frame 0.9 s). Add health probe in render_slot/warm_png: if a png job exceeds 60 s or server older than live head by >N refreshes, auto-run J0067 restart.sh outside the lock; log restarts. | pending (tool) | 06:21 |
| P130 | Root-lock contention: root held 05:03–05:28 (P051-M2), 05:54→06:21+ (music). Rule+tool: take root ONLY for commit+integrate (≤2 min); builds/reviews never hold it; sz_job warns at 5 min hold and auto-flags in status. Consider making include lines in root auto-merged (additive) so integrates do not need root at all. | pending (tool) | 06:22 |
| P131 | Ravi-only B036–B045 — premise false, already Ravi in both modes (J0191, FINDING.md) | done (no effect) | 06:25 |
| P132 | Player bugs from phone check 06:46: Jump-to-beat resets to 0:00; paused ?t= view black until Play; load stall at sound 131/132. | done b001761 (J0199, review J0208 pass) | 06:47 |
| P133 | After VM replacement (~06:36) the async render_runner was not restarted (warm server was). Add runner + warm server to a startup unit / self-start in render_request.sh so frame jobs never wait on a dead runner. | pending (tool) | 06:55 |
| P132 | VERIFY→FIX | b021-025 | B022 galleon orbit + amber ring: pixel-verify at CORRECT film times 134.42–136.14 (frames 4033/4059/4084) after warm-server restart — timing already verified in film time (review OBS 0652 R1) | pending — verify-first, fast lane | jobs/pending/P132.md | ravi |
- 06:57 EST REVIEW (sz-review-loop): CORRECTION — first analysis of this pass (and OBS 0552 R1/P124) forgot the root clock: live root `clock` maps JSON visual times +2.1333 s in film time (clock_why + player.js build() + pixel proof: trace absent film 133.47, present film 134.00). P124 INVALID, do not execute. P122 orbit timing CORRECT in film time (far point 135.280 = "LAR-ger" onset); P110b slates correct on beat windows. P128 + P067m verified fixed in live. New job P132 only (B022 pixel re-check at correct film times). Runner was dead 06:19–06:53, restarted by main chat 06:53 (pid 6552, serving) — see P133 (filed 06:55, auto-start); warm-server loads 109 s twice — P129 symptom.
| P132 | sz_job.py job resume must work for REVIEW jobs (carry --of from the old row); now refuses "REVIEW jobs need --of" (J0204 workaround) | pending (tool) | 07:10 |
| P134 | sz_job.py: job resume must work for REVIEW jobs (keeps --of); refresh_wt.py must delete files removed on live. (Renumbered from V077 report "P132" — collision with player fix P132.) | pending (tool) | 07:13 |
| CND-7 | REVIEW CONDENSE due (6 jobs since CND-6) | pending | 07:13 |
| P135 | End table/camera-room/camera-props/two-numbers/word-map/wordmap-names at film 240.75 (B036 opaque plate in) — latent leak under any stretch fade without slate (B078 dissolve after V077) | pending (fix, root) — do before/with V077 integrate | 07:17 |
| P136 | Slate cards blink to bare room ~0.2 s at every one of ~74 switches — cross-fade cards in gen_slates.py | DONE J0224 live be319ab v83 | 07:17 |
| P137 | B038 amber ring enters during the speedboat pulse (254.75–255.10 film) — move entry to 255.42–255.65 | pending (fast fix) | 07:17 |
| P138 | B036 entry: doubled "Longer history"/"Size" (old ink under new plaque) 240.2–240.75; plaques vs ink-label rule | pending (fix) | 07:24 |
| P139 | B037 houseboat chip rests on the tray rim after the sink (254.3 → B038) | pending (fast fix) | 07:24 |
| CND-8 | COMPOSITE CONDENSE due (5 jobs) | pending | 07:21 |
| P140 | HQ mirror: +upload creates a NEW file (stray duplicate) instead of updating — always use `drive files update --params fileId` for HQ.json. (Noema was not seeing r-008 until fixed 07:24.) | pending (tool, Ravi) | 07:24 |
| P143 | B041 word map dumps 13 labels at once; B031 7 plaques in 2.77 s — stagger in groups of ~4 (learning loop topic 2, DENSITY.md) | pending (fix) | 08:10 |
| P135-R | RESUME J0210 after P051-M2 lands (plans/jobs/J0210-p135/RESUME.md) — 8:34 old-tray leak is LIVE | ready-on-P051 | 08:10 |
| P143 | B094b label crossings / safe dip (gen_b093 change) | pending | 08:26 |
| P144 | B078–B087 remaining label-vs-arrow pairs | pending | 08:35 |
| P145 | VERIFY→FIX | b082a-082d | B082a/B082c ball pulse amount 0.5 vs +10% standard (validator warns; timing correct) | pending — verify-first, fast lane | jobs/pending/P145.md | ravi |

## RV-LIVE1 findings (10:08)
- FIX-1 pending — B012 still 45.0–49.5 s
- FIX-2 pending — B013 bare static tray 55.5–60+ s
- FIX-3 pending — B012 blank chip disc ~44.5 s
- RV-LIVE1 RESUME: review 60–120 s (c60.mp4 done, c90 rendering) in plans/jobs/RV-LIVE1/
## RV-LIVE2 findings (10:16, live 3f47149, 60–150 s reviewed)
- FIX-4 pending — B014 still 71.0–75.0 s
- FIX-5 pending — B015 "anything" tag over tray right rim 76–78 s
- FIX-6 pending — B020 leaf/key cards cut by left frame edge from ~116 s (+ dark-card flash 115.5) — ASSIGNED noema (r-012 10:19, branch muse/sz-noema-fix-b016-025)
- FIX-21 pending (renamed from duplicate FIX-7) — B021 lift is a cross-dissolve + no room background (worse than cut) 128.5–130 s+
- FIX-8 pending — "[8,−5]" chip over "Size", "Size" on rim, faint ink 138–150 s — ASSIGNED noema (r-012 10:19, branch muse/sz-noema-fix-b016-025) — LIVE 3461337 (RV-N89)
- FIX-9 pending — still 117.5–123.0 s (+137–140 borderline) — ASSIGNED noema (r-012 10:19, branch muse/sz-noema-fix-b016-025) — LIVE 3461337 weak motion (RV-N89)
- FIX-10 pending — B032–B033 stills 216.8–220.3 (3.5 s), 222.8–228.8 (6.0 s), 210.8–213.8 (3.0) on fixed camera muse/sz-cam-lock e17114f — asset animation only (CAM-LOCK2)
- Not reviewed: 150–170.9 s (RESUME: render c150 150–171, same method)
## RV-LIVE2b findings (10:16)
- FIX-7 SUPERSEDED by LBL-1 (sz-lbl-1 944ebce) — B030 dimmed "galleon" tag 1.7:1, 194–207 s
- FIX-NUM-INK — B011–B015 numerals 2/4/8 ink contrast <4.5:1, darken (pending/FIX-NUM-INK.md)
- P-RAVI-STRICT — Ravi-only mode never falls back to clone (silent gap + log; generic audio.js) — pending, Ravi — plans/jobs/pending/P-RAVI-STRICT.md

## BEAT-ADD queue (Hadi 10:31: one beat per job, live every ~5 min; in order)

| id | stage | stretch | title | status | doc | assignee |
|---|---|---|---|---|---|---|
| BA-B046 | BEAT-ADD | B046 | Add B046: To give purpose a direction of its own, we’d need … | READY | jobs/pending/BA-B046.md | ravi |
| BA-B047 | BEAT-ADD | B047 | Add B047: Where could its arrow go? There’s no direction lef… | READY | jobs/pending/BA-B047.md | ravi |
| BA-B048 | BEAT-ADD | B048 | Add B048: Let’s step inside the computer and look at our map… | READY | jobs/pending/BA-B048.md | ravi |
| BA-B049 | BEAT-ADD | B049 | Add B049: Remember this photograph? We gave each boat word t… | READY | jobs/pending/BA-B049.md | ravi |
| BA-B050 | BEAT-ADD | B050 | Add B050: Then we gave speed its own axis. That third number… | READY | jobs/pending/BA-B050.md | ravi |
| BA-B051 | BEAT-ADD | B051 | Add B051: Those three properties help us tell boats apart. S… | READY | jobs/pending/BA-B051.md | ravi |
| BA-B052 | BEAT-ADD | B052 | Add B052: Look at the tips. Keep them where they are, and mo… | READY | jobs/pending/BA-B052.md | ravi |
| BA-B053 | BEAT-ADD | B053 | Add B053: We still have the same arrows. From the side, thei… | READY | jobs/pending/BA-B053.md | ravi |
| BA-B054 | BEAT-ADD | B054 | Add B054: On the workshop tile, those arrowheads looked far … | READY | jobs/pending/BA-B054.md | ravi |
| BA-B055 | BEAT-ADD | B055 | Add B055: This middle arrow is their average. Here in concep… | READY | jobs/pending/BA-B055.md | ravi |
| BA-B056 | BEAT-ADD | B056 | Add B056: Look back along boatness. As the shafts line up, t… | READY | jobs/pending/BA-B056.md | ravi |
| BA-B057 | BEAT-ADD | B057 | Add B057: Our workshop map had a limit. The houseboat and th… | READY | jobs/pending/BA-B057.md | ravi |
| BA-B058 | BEAT-ADD | B058 | Add B058: One was designed to be a home. The other was built… | READY | jobs/pending/BA-B058.md | ravi |
| BA-B059 | BEAT-ADD | B059 | Add B059: We could describe these boats with many more prope… | READY | jobs/pending/BA-B059.md | ravi |
| BA-B060 | BEAT-ADD | B060 | Add B060: Here we can choose a different view. Group the boa… | READY | jobs/pending/BA-B060.md | ravi |
- BLOCKED-ON TOOL-WARM: P051-T6 twice pulse re-probe; RV-B027 re-review (both saw stale identical frames)
- BLOCKED-ON TOOL-WARM: RV-B012c render 1395+1440 then integrate (FIX-1.md RESUME); B46-A2 per-prop cropped Blender renders (B46-A1.md RESUME) after render lane frees
- PENDING LBL-2: remove boat-name labels beside pictures B011–B025 (after Noema FIX-8/9 lands) — LIVE 3461337 (RV-N89)
- PENDING RV-N89: review Noema n-023 package (FIX-9 + FIX-8) — LIVE 3461337 (RV-N89) — LIVE 3461337 weak motion (RV-N89)
- P-STRETCH-JSON — status block per collection fragment (b001-005…); TLDR board reads it
- SPLIT-P051 — value-vs-direction lines get own beats (B0xxa), collections grow to 6 — RUNNING 11:39
