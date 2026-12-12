# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-12 07:58 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-12 07:37 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **125** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **4606** files — done 1854 · to review 192 · claimed 3 · pending 769 · deferred 1133 · blocked 7 · blocked-asset 2 · blocked-design 1 · done-skip 1 · duplicate 81 · ineffective 1 · machine-checked 16 · needs-target 20 · no-change 1 · pending-redo 1 · review-failed 3 · reviewed-ineffective 1 · skipped 205 · waiting-context 287 · waiting-hadi 27 · withdrawn 1
- Ready to plan: **43 / 125** beats · average completeness 72.1%
- Noema findings folded in: 120 beat files have a `## NOEMA` section (raw, unreviewed)
- Still open: Noema job docs shared on `muse/sz-noema-ctx` (836 text files only there, N-SHARE 19:29, head 8c45088 21:14) — OPEN: integrate into sz-jobs; B035 pulse change in tag `archive/muse-sz-noema-earlier-b031-035`; text files only on muse/sz-noema-ctx
- Video edits never happen here: EXECUTE jobs work on `muse/sz-next`; only Ravi fast-forwards `muse/section-zero-polish` (live).

## Branch model

BRANCHES-2025 (Hadi 2026-12-11 20:24: no random branches). Three long-lived Section Zero branches, nothing else:

| Branch | Role | Who writes |
|---|---|---|
| `muse/section-zero-polish` | LIVE film (linked in the video description, feeds the Pages player) | Ravi only, fast-forward from `muse/sz-next` after phone + ear check |
| `muse/sz-next` | Staging for ALL video work: parity, skeletons, atoms, assets, player | EXECUTE jobs, one at a time per file, serialized commits |
| `muse/sz-jobs` | Context + job files (this hub) | every job, through the single pusher |

Plus `muse/sz-dashboard` (Dashboard Space mirror, Dashboard chat only). Rules: never create a per-beat, per-fix or per-lane branch; old branches are kept as tags `archive/<branch-with-dashes>` and deleted. Held for now: `muse/sz-beat-B040` (merge into sz-next), `muse/sz-noema-ctx` (integration job 2662), `muse/sz-beat-B036-parity` (old B036 R2 snapshot superseded by sz-next; archive tag exists, delete pending Ravi).

Jump: [Where everything lives](#where-everything-lives) · [Lanes](#lanes) · [Story spine](#story-spine) · [ARC steps](#per-arc-step) · [Recent](#recent) · [Cross-project](#cross-project)

## Where everything lives

### GitHub branches (repo hadosh-production-contexts)

| branch | kind | holds | last commit | context merged into sz-jobs? |
|---|---|---|---|---|
| `muse/section-zero-polish` | LIVE | the film: player + scene JSON + assets, linked in the video description. Ravi fast-forwards it from sz-next after phone + ear check. | 12-11 11:02 `cc698c6` | n/a (video, not context) |
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-12 07:32 `c0bcb3d` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-12 07:36 `9e81358` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-12 06:42 `525209b` | reads hub; no context of its own |
| `muse/sz-noema-ctx` | HELD | Noema shared job docs + patches (N-SHARE 19:29, n-099; grew to 8c45088 21:14). | 12-11 21:14 `8c45088` | OPEN: integrate jobs/noema-ravi-fix/ into sz-jobs via job 2662, then archive · last check: 836 text files only here (e.g. JOB-B011-015.md, JOB-B016-020.md, JOB-B021-025.md), 349 older copies of files sz-jobs has |
| `muse/sz-beat-B040` | HELD | B040 build diverged from live. | 12-11 11:05 `6bcf6c5` | OPEN: merge into sz-next, then archive |
| `muse/sz-beat-B036-parity` | HELD | old B036 R2 snapshot, superseded by sz-next (B037+ landed there 2026-12-11 20:56). | 12-11 19:37 `20f0e19` | archive tag exists; branch delete pending Ravi (condition already met, not same commit as sz-next) |
| `section-zero/opening-1d` | CHATGPT ORIGINAL | ChatGPT/Codex's original build. Never push. | 12-10 22:23 `2b5818d` | source to read, never write |

Other branches (91): OTHER 90 · CHATGPT ORIGINAL 1. Build/tool branches hold video work, not context; what they mean for a beat is written in its beat file.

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
| 1 | Opening | B001–B008 | 8/8 | 50 | 0 | 54 | CTX-ASSET-B008 (05:20) |
| 2 | 1D | B009–B020 | 12/12 | 44 | 0 | 57 | CTX-ASSET-B012 (05:20) |
| 3 | 2D | B021–B035 | 15/15 | 48 | 0 | 95 | ATOM-B035-GAP-MAX (07:58) |
| 4 | 3D | B036–B048 | 13/13 | 99 | 11 | 9 | ATOM-B036-HB-INTERIOR-STOPS (07:53) |
| 5 | Computer · local space | B049–B051 | 3/3 | 100 | 3 | 0 | CTX-ASSET-B050 (06:50) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 100 | 3 | 0 | CTX-CODE-B053-R (07:56) |
| 7 | Boatness | B055–B055 | 1/1 | 100 | 1 | 0 | GAPCHK-B055-AUDIO72 (07:09) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 91 | 7 | 6 | CTX-DOC-B061-065-R (07:56) |
| 9 | House tour | B065–B077 | 12/12 | 92 | 9 | 47 | CTX-DOC-B066-070-R (07:58) |
| 10 | Sphere | B078–B082c | 9/9 | 71 | 2 | 34 | GAPCLOSE-B082b-0750 (07:53) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 75 | 0 | 0 | GAPCLOSE-B082d-0745 (07:52) |
| 12 | Language space | B083–B094 | 17/17 | 75 | 4 | 72 | PLAN-B089-executable (07:53) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 84 | 2 | 24 | GAPCLOSE-B094d-COLLAPSE-0720 (07:53) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 65 | 0 | 19 | CTX-STYLE-B094h-B096-R (07:58) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 66 | 1 | 34 | CTX-STYLE-B097-B105-R (07:56) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 66 | 0 | 33 | CTX-STYLE-B097-B105-R (07:56) |
| 17 | Prediction | B109–B109 | 1/1 | 62 | 0 | 3 | CTX-STYLE-B106-B109 (07:50) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-12 07:37 EST):

- 12-12 07:36 `9e81358` Muse (Ravi): batch 07:36:43: 10 jobs (+260 -73 lines, 20 files)
- 12-12 07:33 `087a49e` Muse (Ravi): batch 07:33:55: 7 jobs (+414 -215 lines, 71 files)
- 12-12 07:31 `895ad8a` Muse (Ravi): batch 07:30:58: 9 jobs (+414 -306 lines, 22 files)
- 12-12 07:27 `359b7d7` Muse (Ravi): batch 07:27:41: 7 jobs (+151 -32 lines, 14 files)
- 12-12 07:24 `2ba24b3` Muse (Ravi): batch 07:24:53: 9 jobs (+472 -101 lines, 39 files)
- 12-12 07:21 `c40c138` Muse (Ravi): batch 07:21:41: 5 jobs (+383 -271 lines, 31 files)
- 12-12 07:18 `eedd038` Muse (Ravi): batch 07:18:54: 16 jobs (+564 -274 lines, 44 files)
- 12-12 07:15 `c4e5ce0` Muse (Ravi): batch 07:15:57: 7 jobs (+395 -192 lines, 63 files)
- 12-12 07:12 `c8cb7be` Muse (Ravi): batch 07:12:43: 9 jobs (+97 -33 lines, 14 files)
- 12-12 07:09 `e549fbb` Muse (Ravi): batch 07:09:55: 9 jobs (+466 -160 lines, 32 files)
- 12-12 07:06 `28ae4f4` Muse (Ravi): batch 07:06:55: 4 jobs (+312 -158 lines, 25 files)
- 12-12 07:03 `8e94803` Muse (Ravi): batch 07:03:55: 14 jobs (+656 -274 lines, 37 files)
- 12-12 07:00 `0cef3a0` Muse (Ravi): batch 07:00:46: 19 jobs (+907 -205 lines, 166 files)
- 12-12 06:58 `7480e27` Muse (Ravi): batch 06:57:57: 11 jobs (+1937 -635 lines, 98 files)
- 12-12 06:31 `e019f2b` Muse (Ravi): batch 06:31:52: 29 jobs (+4306 -1468 lines, 215 files)
- 12-12 05:34 `f000daa` Muse (Ravi): batch 05:34:28: 4 jobs (+472 -346 lines, 75 files)
- 12-12 05:31 `99c5df7` Muse (Ravi): batch 05:31:40: 5 jobs (+153 -48 lines, 8 files)
- 12-12 05:28 `742b2b1` Muse (Ravi): batch 05:28:57: 4 jobs (+136 -29 lines, 32 files)
- 12-12 05:25 `a5e0c43` Muse (Ravi): batch 05:25:12: 6 jobs (+216 -91 lines, 33 files)
- 12-12 05:22 `bd9e5c5` Muse (Ravi): batch 05:22:15: 3 jobs (+266 -244 lines, 6 files)

Recently finished locally:

- 07:58 ATOM-B035-GAP-MAX (B035, done-unreviewed)
- 07:58 CTX-STYLE-B094h-B096-R (B094h-B096, done-unreviewed)
- 07:56 CTX-CODE-B053-R (B053, done-unreviewed)
- 07:54 CTX-STYLE-B066-B072-R-R (B066-B072, done-unreviewed)
- 07:53 GAPCLOSE-B081-STAGE-0725 (B081, done)
- 07:53 GAPCLOSE-B082a-FANBALL-0725 (B082a, done)
- 07:53 GAPCLOSE-B094-TRANSITION-0725 (B094, done)
- 07:53 GAPCLOSE-B094c-CUT-0725 (B094c, done)
- 07:53 GAPCLOSE-B094j-PERP-0725 (B094j, done)
- 07:53 ATOM-B036-HB-INTERIOR-STOPS (B036, done)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
