# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-11 20:06 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-11 20:06 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **124** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **2762** files — done 346 · to review 22 · running 3 · pending 1050 · deferred 1131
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
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-11 20:05 `6bca762` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-11 19:53 `c4a3572` | reads hub; no context of its own |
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
| 1 | Opening | B001–B008 | 8/8 | 15 | 0 | 11 | LAYERED-A-RECIPE (20:12) |
| 2 | 1D | B009–B020 | 12/12 | 10 | 0 | 10 | REVIEW-N-N-232 (19:56) |
| 3 | 2D | B021–B035 | 15/15 | 19 | 0 | 65 | REVIEW-N-N-252 (20:04) |
| 4 | 3D | B036–B048 | 13/13 | 74 | 5 | 152 | REVIEW-N-N-255 (20:05) |
| 5 | Computer · local space | B049–B051 | 3/3 | 48 | 0 | 19 | REVIEW-N-N-169 (19:41) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 11 | 0 | 3 | REVIEW-N-N-195 (19:47) |
| 7 | Boatness | B055–B055 | 1/1 | 11 | 0 | 0 | REVIEW-N-N-198 (19:48) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 11 | 0 | 2 | REVIEW-N-N-207 (19:51) |
| 9 | House tour | B065–B077 | 12/12 | 22 | 0 | 16 | REVIEW-N-N-210 (19:56) |
| 10 | Sphere | B078–B082c | 9/9 | 23 | 0 | 4 | CTX-CPT-B081-B085 (19:44) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 11 | 0 | 1 | CTX-CPT-B081-B085 (19:44) |
| 12 | Language space | B083–B094 | 17/17 | 15 | 0 | 19 | CTX-CPT-B081-B085 (19:44) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 11 | 0 | 0 | REVIEW-CTX-CPT-B091-B095-RW (19:07) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 11 | 0 | 0 | REVIEW-CTX-CPT-B091-B095-RW (19:07) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 17 | 0 | 0 | REVIEW-CTX-CPT-B101-B105-RW (19:36) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 28 | 0 | 1 | REVIEW-CTX-CPT-B101-B105-RW (19:36) |
| 17 | Prediction | B109–B109 | 1/1 | 33 | 0 | 0 | LAYERED-A-RECIPE (20:12) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-11 20:06 EST):

- 12-11 20:05 `6bca762` Muse (Ravi): SWEEP-2005 sync/done: push 3 drifted text files (+56 -55 lines AGENTS.md AGENTS.md COMPLET
- 12-11 20:03 `73f2cd7` ravi: FIX-1906 execute/done-unreviewed: WORKER_BRIEF: curiosity rule (Hadi 20:02) — every job le
- 12-11 20:02 `206aec1` ravi: REVIEW-N-N-246 verify/done: review N-246 (+48 -2 lines 2488.md REVIEW-N-N-246.md)
- 12-11 20:02 `b658980` ravi: REVIEW-N-N-243 verify/done: review N-243: 2 ok / 2 wrong, effective no (+68 -4 lines 2487.
- 12-11 20:02 `344b736` ravi: PLAN-READY-RECIPE plan/pending: create PLAN-READY-RECIPE row 2668 (Hadi 20:00: B036-B040 r
- 12-11 20:01 `a7019a7` ravi: REVIEW-N-N-240 verify/done: review N-240: no N-240 bullets in B024.md, 0 verifiable claims
- 12-11 20:01 `920c74b` ravi: REVIEW-N-N-249 verify/done: review N-249: 1 ok / 0 wrong / 1 duplicate, effective no (+75 
- 12-11 20:00 `981d87d` ravi: REVIEW-N-N-237 verify/done: review N-237: 0 ok / 0 wrong, effective no — no N-237 claim bu
- 12-11 19:58 `bc1255b` ravi: REVIEW-N-N-210 verify/done: review N-210: 4 ok / 2 wrong, effective no; B066 W rows never 
- 12-11 19:57 `35a153c` ravi: REVIEW-N-N-213 verify/done: review N-213: 0 ok / 0 wrong, effective no — no N-213 claim bu
- 12-11 19:57 `5b3fdd6` ravi: REVIEW-N-N-234 verify/done: review N-234: 0 ok / 0 wrong, effective no — no N-234 claims f
- 12-11 19:56 `528343a` ravi: REVIEW-N-N-232 verify/done: review N-232: 0 ok / 0 wrong, effective no — no N-232 content 
- 12-11 19:54 `a13fc63` ravi: REVIEW-N-N-217 verify/done: review N-217: verified 3/3 ok, effective yes (+55 -3 lines 247
- 12-11 19:54 `3d0f82d` ravi: REVIEW-N-N-229 verify/done: review N-229: 0 ok / 0 wrong, effective no; no N-229 bullets f
- 12-11 19:53 `29389e2` ravi: REVIEW-N-N-220 verify/done: review N-220: 0 verified, effective no — no claim bullets in B
- 12-11 19:52 `3a5858c` ravi: REVIEW-N-N-223 verify/done: review N-223: 0 ok / 0 wrong, effective no; no bullets cite N-
- 12-11 19:52 `30dd98c` ravi: REVIEW-N-N-226 verify/done: review N-226: 0 ok / 0 wrong, effective no; no N-226 claim bul
- 12-11 19:51 `33f67ca` ravi: LEARN-1950 condense/done: done: hourly learning run — STORY.md topic 10, STD-B009/B010, WO
- 12-11 19:50 `8f43406` ravi: REVIEW-N-N-204 verify/done: review N-204: no claim bullets filed, 0 ok / 0 wrong, effectiv
- 12-11 19:50 `3a5368d` ravi: REVIEW-N-N-207 verify/done: review N-207: 0 verifiable claims (no N-207 bullets in B064.md

Recently finished locally:

- 20:04 REVIEW-N-N-252 (B035, done)
- 20:04 PLAN-READY-RECIPE (ALL, done-unreviewed)
- 20:02 REVIEW-N-N-246 (B029, done)
- 20:01 REVIEW-N-N-240 (B024, done)
- 20:00 REVIEW-N-N-243 (B026, done)
- 20:00 REVIEW-N-N-249 (B032, done)
- 19:59 REVIEW-N-N-237 (B021, done)
- 19:57 REVIEW-N-N-213 (ALL, done)
- 19:57 REVIEW-N-N-234 (B021-B035, done)
- 19:56 REVIEW-N-N-232 (B020, done)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
