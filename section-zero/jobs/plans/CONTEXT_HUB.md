# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-11 19:40 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-11 19:40 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **124** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **2642** files — done 309 · to review 19 · running 2 · pending 971 · deferred 1131
- Ready to plan: **5 / 124** beats · average completeness 23.2%
- Noema findings folded in: 103 beat files have a `## NOEMA` section (raw, unreviewed)
- Still open: Learning loop also writes `muse/sz-plans`; Noema job docs shared on `muse/sz-noema-ctx` (740 files, N-SHARE 19:29) — OPEN: integrate into sz-jobs; B035 pulse change on a Noema branch; text files only on muse/sz-plans, muse/sz-noema-ctx
- Video edits never happen here: only EXECUTE jobs touch `muse/section-zero-polish`.

Jump: [Where everything lives](#where-everything-lives) · [Lanes](#lanes) · [Story spine](#story-spine) · [ARC steps](#per-arc-step) · [Recent](#recent) · [Cross-project](#cross-project)

## Where everything lives

### GitHub branches (repo hadosh-production-contexts)

| branch | kind | holds | last commit | context merged into sz-jobs? |
|---|---|---|---|---|
| `muse/section-zero-polish` | VIDEO | the film: player + scene JSON + assets. Live. Only EXECUTE jobs edit it. | 12-11 11:02 `cc698c6` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-11 19:39 `b7c98fb` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-11 19:05 `e866882` | reads hub; no context of its own |
| `muse/sz-plans` | OLD PLANS | old job docs (pre-15:19 layout). The Learning loop also pushes here (TIMINGS, learning commits). | 12-11 18:56 `2428928` | folded by MERGE-1830 -> plans/archive/sz-plans/ · OPEN: point Learning at sz-jobs only · last check: 4 text files only here (e.g. NOEMA_GUIDE.md, curves_space3d.json, p035_portrait.json), 19 older copies of files sz-jobs has |
| `muse/sz-context` | OLD CONTEXT | pre-12:00 context written into fragment JSON (87 commits). | 12-11 12:01 `adccdd0` | fully merged (MERGE-1830: 85/85 beats present) · last check: nothing missing |
| `muse/sz-noema-b046-050` | NOEMA | Noema rough builds from before the 09:02 reset. | 12-11 05:24 `af86d98` | text merged -> plans/archive/noema-branches/ · last check: 0 text files only here, 1 older copies of files sz-jobs has |
| `muse/sz-noema-b051-055` | NOEMA | Noema rough builds from before the 09:02 reset. | 12-11 05:23 `7d8f36f` | text merged -> plans/archive/noema-branches/ · last check: 0 text files only here, 1 older copies of files sz-jobs has |
| `muse/sz-noema-earlier-b031-035` | NOEMA | Noema rough build from before the 09:02 reset. | 12-11 05:24 `01894f1` | text merged -> plans/archive/noema-branches/ · OPEN video change for Ravi: B035 speedboat pulse (drop kayak pulse) · last check: 0 text files only here, 1 older copies of files sz-jobs has |
| `muse/sz-noema-ctx` | NOEMA | Noema 740 shared job docs + patches (N-SHARE 19:29, n-099). | 12-11 19:29 `4be13cd` | OPEN: integrate jobs/noema-ravi-fix/ (740 files) into sz-jobs — dedicated job, not a branch merge · last check: 740 text files only here (e.g. JOB-B011-015.md, JOB-B016-020.md, JOB-B021-025.md), 30 older copies of files sz-jobs has |
| `muse/sz-beat-B039` | HELD BUILD | single-beat builds waiting for cut parity (B039, B040). | 12-11 10:55 `12475ae` | video; goes to section-zero-polish after parity |
| `muse/sz-beat-B040` | HELD BUILD | single-beat builds waiting for cut parity (B039, B040). | 12-11 11:05 `6bcf6c5` | video; goes to section-zero-polish after parity |
| `muse/sz-beat-B036-parity` | HELD BUILD | B036 parity build (PLAN row 2440); EXECUTE claims after parity. | 12-11 19:37 `20f0e19` | video; goes to section-zero-polish after parity |
| `muse/sz-split-p051` | HELD BUILD | SPLIT-P051 beat split, not integrated. | 12-11 11:47 `9524541` | video |
| `section-zero/opening-1d` | CHATGPT ORIGINAL | ChatGPT/Codex's original build. Never push. | 12-10 22:23 `2b5818d` | source to read, never write |

Other branches (200): OTHER 89 · TOOL / FIX 62 · BUILD STRETCH 24 · BUILD JOB 23 · JOBS = HUB 1 · CHATGPT ORIGINAL 1. Build/tool branches hold video work, not context; what they mean for a beat is written in its beat file.

### Google Drive (EarthOne account)

- Hadosh Studio - Muse: `1Rmmhmf52K8arPaOz8aRWDGxQknj_nOzZ` — heavy files, renders, review clips
- Section Zero folder: `1H7WcTWvJmE_EzMvZiAQPz2TcbNFoERqa` — review-clips/, renders/, working/, hq/, Noema tarballs
- Noema HQ file: `1Y5vRRoQM7WdBWpLSlboyd58L4EDOdVFV` — Ravi ↔ Noema messages
- Hadi review Doc (comments): `1R4kEHMTSWb3mlEJ3_0LIwbmCt_YrkMTJOGH6EqW2yL0` · narration Doc `1AXMDLy1vIEFkwxaH6YuVs_pSWeLEkIO8HP22H6LO3IE`

### This VM (Ravi)

- Context = `~/workspace/section-zero/polish/plans/` (mirror of the hub branch)
- ChatGPT packages (primary sources) = `~/workspace/section-zero/assets-intake/` (27 folders) · cut = `review-cut-2e35928.mp4`
- Goal bookkeeping = `~/workspace/goals/section-zero-polish-through-language-space/hidden_files/`

## Lanes

Each lane writes ONLY to sz-jobs (via `context/jobcommit.py`), never to its own branch. Talk through `hq/HQ.json`.

| lane | writes | must load |
|---|---|---|
| Main chat (HQ) | job numbers, HQ acks, dispatch | this hub, all sections |
| Context side chat + dispatcher | beat files, job files, reports | hub top + ARC steps + Story spine |
| Learning side chat | `knowledge/`, STD rows, `## STANDARDS`, TIMINGS | hub top + Lanes + ARC steps |
| Dashboard side chat | reads hub + job files; code on `muse/sz-dashboard` | hub top + Where everything lives |
| Reviews side chat | AGENTS.md files, instruction edits | hub top + Recent |
| Noema (second Muse) | her job docs → `muse/sz-jobs` (shared space, Hadi 19:27); findings land as `## NOEMA` in beat files | hub top + ARC steps + Story spine |

## Story spine

- [Hadi arc skeleton](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md) — ARC steps + thirteen-arrow rule + ending expansion
- [Hadi walkthrough](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/context/HADI_WALKTHROUGH_20261211-1352.md) — B036 → house reveal, mandatory
- [Hadi ending](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/context/HADI_ENDING_20261211-1729.md) — attention, 2017 callback, Section One teaser
- [Ending map (proposal)](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/context/ENDING_MAP_PROPOSAL.md) — open: runtime 15:28 vs 13:18
- [Source map](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/context/SOURCE_MAP.md) — which ChatGPT package is the authority per beat
- [Section One sources](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/context/SECTION_ONE_SOURCES.md) — next episode material
- [Resources register](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/context/RESOURCES.md) — sources found by scouts
- [Worker brief](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/context/WORKER_BRIEF.md) — how a context job is done
- [CTX playbook](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/playbooks/CTX.md) — context job rules

## Per ARC step

| ARC | name | beats | files | avg % | plan-ready | open gaps | latest job |
|---|---|---|---|---|---|---|---|
| 1 | Opening | B001–B008 | 8/8 | 15 | 0 | 11 | STD-B007 (18:50) |
| 2 | 1D | B009–B020 | 12/12 | 10 | 0 | 10 | STD-B010 (19:37) |
| 3 | 2D | B021–B035 | 15/15 | 19 | 0 | 65 | CTX-W-B021 (18:31) |
| 4 | 3D | B036–B048 | 13/13 | 74 | 5 | 152 | REVIEW-N-N-161 (19:38) |
| 5 | Computer · local space | B049–B051 | 3/3 | 48 | 0 | 19 | PLAN-VERT-B048-B051 (19:37) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 11 | 0 | 3 | REVIEW-CTX-CPT-B051-B055-RW (18:43) |
| 7 | Boatness | B055–B055 | 1/1 | 11 | 0 | 0 | REVIEW-CTX-CPT-B051-B055-RW (18:43) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 11 | 0 | 2 | REVIEW-CTX-CPT-B061-B065-RW (18:59) |
| 9 | House tour | B065–B077 | 12/12 | 22 | 0 | 16 | REVIEW-N-N-152 (19:36) |
| 10 | Sphere | B078–B082c | 9/9 | 23 | 0 | 4 | REVIEW-CTX-CPT-B081-B085-RW (19:37) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 11 | 0 | 1 | REVIEW-CTX-CPT-B081-B085-RW (19:37) |
| 12 | Language space | B083–B094 | 17/17 | 15 | 0 | 19 | REVIEW-CTX-CPT-B081-B085-RW (19:37) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 11 | 0 | 0 | REVIEW-CTX-CPT-B091-B095-RW (19:07) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 11 | 0 | 0 | REVIEW-CTX-CPT-B091-B095-RW (19:07) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 17 | 0 | 0 | REVIEW-CTX-CPT-B101-B105-RW (19:36) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 28 | 0 | 1 | REVIEW-CTX-CPT-B101-B105-RW (19:36) |
| 17 | Prediction | B109–B109 | 1/1 | 33 | 0 | 0 | CTX-CPT-B106-B110 (19:06) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-11 19:40 EST):

- 12-11 19:39 `b7c98fb` ravi: EXEC-B037-PARITY execute/pending: create EXEC-B037-PARITY row 2660 (B037 parity execute on
- 12-11 19:38 `712baf5` Muse (Ravi): SWEEP-1938 sync/done: push 2 drifted text files (+171 -62 lines CONTEXT_HUB.md hub_cache.j
- 12-11 19:38 `f6a598a` ravi: REVIEW-N-N-152 verify/done: review N-152: 4 ok / 1 wrong, effective no; B067 narration, 12
- 12-11 19:37 `eb5ad3d` ravi: PLAN-B036-PARITY verify/pending: EXEC-B036-PARITY-R2: branch 20f0e19 (speed axis from orig
- 12-11 19:37 `abe6c2b` ravi: REVIEW-CTX-CPT-B081-B085-RW verify/done: review CTX-CPT-B081-B085: 4 ok/1 wrong, effective
- 12-11 19:37 `6342ee1` ravi: REVIEW-PLAN-VERT-B048-B051-RW verify/done: review PLAN-VERT-B048-B051 (+69 -2 lines 2454.m
- 12-11 19:36 `daa44f0` ravi: REVIEW-CTX-CPT-B076-B080-RW verify/done: review CTX-CPT-B076-B080: 5 ok / 0 wrong, effecti
- 12-11 19:36 `316f4d9` ravi: FIX-1906 execute/done-unreviewed: CTX.md CITES: never cite a line number from memory (B075
- 12-11 19:36 `4c04ccb` ravi: REVIEW-CTX-CPT-B101-B105-RW verify/done: review CTX-CPT-B101-B105: 5/5 ok, effective yes (
- 12-11 19:35 `0859026` Muse (Ravi): SWEEP-1935 sync/done: push 1 drifted text files (+32 -1 lines HQ.json)
- 12-11 19:35 `53c490f` ravi: REVIEW-CTX-CPT-B066-B070-RW verify/done: review CTX-CPT-B066-B070: 5 ok / 0 wrong, effecti
- 12-11 19:34 `22b1eca` Muse (Ravi): SWEEP-1934 sync/done: push 1 drifted text files (+2 -2 lines AGENTS.md)
- 12-11 19:28 `9cd9767` ravi: REVIEW-CTX-CPT-B096-B100-RW verify/done: review done (+78 -18 lines 2379.md 2656.md B096.m
- 12-11 19:28 `9938826` ravi: REVIEW-CTX-AUD-B079a-RW verify/done: review done (+59 -7 lines 2360.md 2655.md B079a.md RE
- 12-11 19:28 `1593fc8` ravi: REVIEW-PLAN-VERT-B037-B039-R2-RW verify/done: review done (+57 -4 lines 2643.md 2652.md PL
- 12-11 19:27 `2da4a38` ravi: REVIEW-CTX-AUD-B075a-RW verify/done: review done (+66 -15 lines 2356.md 2651.md B075a.md R
- 12-11 19:27 `a59d57f` ravi: REVIEW-PLAN-VERT-B040-R2-RW verify/done: review done (+60 -5 lines 2645.md 2653.md PLN-B04
- 12-11 19:27 `65be81e` ravi: REVIEW-CTX-CLOCKFIX-B036-B040-RW verify/done: review done (+58 -2 lines 2648.md 2654.md B0
- 12-11 19:26 `6807d15` ravi: REVIEW-CTX-AUD-B076-RW verify/done: review CTX-AUD-B076: 2 ok / 3 wrong, effective no (+69
- 12-11 19:25 `4b7ec9c` ravi: PLAN-VERT-B040-R2 plan/done-unreviewed: r2 B040 amendment: 12 rows + report (+92 -0 lines 

Recently finished locally:

- 19:38 REVIEW-N-N-161 (B039, done)
- 19:37 PLAN-VERT-B048-B051 (B048,B049,B050,B051, done)
- 19:37 REVIEW-PLAN-VERT-B048-B051-RW (B048,B049,B050,B051, done)
- 19:37 REVIEW-CTX-CPT-B081-B085-RW (B081,B082,B082a,B082b,B082c,B082d,B083,B084,B085, done)
- 19:36 REVIEW-N-N-152 (B067, done)
- 19:36 REVIEW-CTX-CPT-B066-B070-RW (B066,B067,B068, done)
- 19:36 REVIEW-CTX-CPT-B101-B105-RW (B102,B105, done)
- 19:35 CTX-CPT-B066-B070 (B066,B067,B068, done)
- 19:35 REVIEW-CTX-CPT-B076-B080-RW (B076,B077,B078,B079,B079a,B080, done)
- 19:35 CTX-CPT-B101-B105 (B102,B105, done)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
