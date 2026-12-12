# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-12 09:23 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-12 09:06 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **125** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **4782** files — done 2060 · to review 124 · claimed 4 · pending 754 · deferred 1133 · blocked 7 · blocked-asset 2 · blocked-design 1 · done-skip 1 · duplicate 86 · ineffective 1 · machine-checked 16 · needs-target 20 · no-change 1 · pending-redo 1 · review-failed 52 · reviewed-ineffective 2 · reviewed-ineffective (redo row 6485 CTX-STYLE-ORPHAN-AUDIT-B056-B080-R) 1 · skipped 205 · waiting-context 283 · waiting-hadi 27 · withdrawn 1
- Ready to plan: **49 / 125** beats · average completeness 74.9%
- Noema findings folded in: 122 beat files have a `## NOEMA` section (raw, unreviewed)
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
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-12 08:17 `95b2218` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-12 09:06 `57a95b1` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-12 08:57 `43825cf` | reads hub; no context of its own |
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
| 1 | Opening | B001–B008 | 8/8 | 50 | 0 | 58 | UNITS-DEF (08:42) |
| 2 | 1D | B009–B020 | 12/12 | 44 | 0 | 58 | CTX-ASSET-B012 (05:20) |
| 3 | 2D | B021–B035 | 15/15 | 48 | 0 | 95 | CTX-B026-CLOCKFIX (08:23) |
| 4 | 3D | B036–B048 | 13/13 | 99 | 12 | 5 | GAPCLOSE-B040-B081-0920 (09:22) |
| 5 | Computer · local space | B049–B051 | 3/3 | 100 | 3 | 0 | N-310-R (09:19) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 100 | 3 | 0 | GAPCLOSE-B053-0820 (09:05) |
| 7 | Boatness | B055–B055 | 1/1 | 100 | 1 | 0 | CONVERGE-0905 (09:05) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 94 | 7 | 5 | TLDR-0427 (09:17) |
| 9 | House tour | B065–B077 | 12/12 | 95 | 9 | 41 | TLDR-0912 (09:21) |
| 10 | Sphere | B078–B082c | 9/9 | 76 | 2 | 20 | GAPCLOSE-STALE-STAMPS-0920 (09:22) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 100 | 1 | 0 | STD-B082d (08:17) |
| 12 | Language space | B083–B094 | 17/17 | 79 | 5 | 54 | GAPCLOSE-STALE-STAMPS-0920 (09:22) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 88 | 2 | 25 | GAPCLOSE-B094a-PACE-0920 (09:22) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 90 | 3 | 10 | CTX-C-B094i (09:19) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 66 | 1 | 36 | CTX-STYLE-B097-B105-R (08:05) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 66 | 0 | 33 | CTX-STYLE-B097-B105-R (08:05) |
| 17 | Prediction | B109–B109 | 1/1 | 62 | 0 | 3 | CTX-ENDING-LINES-RAVI (08:48) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-12 09:06 EST):

- 12-12 09:06 `57a95b1` Muse (Ravi): batch 09:06:53: 8 jobs (+413 -133 lines, 24 files)
- 12-12 09:03 `588ba19` Muse (Ravi): batch 09:03:41: 4 jobs (+285 -109 lines, 14 files)
- 12-12 09:01 `aeff0cf` Muse (Ravi): batch 09:01:05: 4 jobs (+413 -263 lines, 63 files)
- 12-12 08:57 `11f5189` Muse (Ravi): batch 08:57:47: 4 jobs (+81 -22 lines, 8 files)
- 12-12 08:54 `666467a` Muse (Ravi): batch 08:54:56: 9 jobs (+191 -40 lines, 20 files)
- 12-12 08:52 `6c47045` Muse (Ravi): batch 08:52:00: 6 jobs (+364 -47 lines, 22 files)
- 12-12 08:49 `f6f9f1d` Muse (Ravi): batch 08:48:57: 15 jobs (+873 -469 lines, 48 files)
- 12-12 08:46 `b630649` Muse (Ravi): batch 08:46:03: 4 jobs (+278 -78 lines, 61 files)
- 12-12 08:43 `949b453` Muse (Ravi): batch 08:42:46: 2 jobs (+274 -35 lines, 42 files)
- 12-12 08:39 `e1ee7b3` Muse (Ravi): batch 08:39:56: 11 jobs (+345 -135 lines, 32 files)
- 12-12 08:36 `939f361` Muse (Ravi): batch 08:36:43: 5 jobs (+170 -33 lines, 19 files)
- 12-12 08:33 `11b08eb` Muse (Ravi): batch 08:33:54: 13 jobs (+340 -76 lines, 31 files)
- 12-12 08:31 `9434d5a` Muse (Ravi): batch 08:30:57: 20 jobs (+687 -271 lines, 112 files)
- 12-12 08:27 `08c50e8` Muse (Ravi): batch 08:27:56: 35 jobs (+569 -261 lines, 78 files)
- 12-12 08:18 `e7b5878` Muse (Ravi): batch 08:18:41: 14 jobs (+774 -164 lines, 41 files)
- 12-12 08:15 `5e84366` Muse (Ravi): batch 08:15:56: 2 jobs (+552 -421 lines, 62 files)
- 12-12 08:12 `65f7f81` Muse (Ravi): batch 08:12:43: 9 jobs (+213 -20 lines, 18 files)
- 12-12 08:09 `ca07f42` Muse (Ravi): batch 08:09:54: 12 jobs (+395 -252 lines, 41 files)
- 12-12 08:06 `1c6e2f5` Muse (Ravi): batch 08:06:52: 8 jobs (+497 -260 lines, 84 files)
- 12-12 08:03 `7ff46ec` Muse (Ravi): batch 08:03:44: 12 jobs (+1084 -102 lines, 27 files)

Recently finished locally:

- 08:25 FIX-B061-LIVE-CLOSURE-SELFCITE (, done)
- 08:10 FIX-STALE-CITES-B094h-B092b-B102 (, done)
- 08:09 CTX-STYLE-ORPHAN-AUDIT-B082d-B094g (, done)
- 08:05 CTX-STYLE-B097-B105-R (B097-B105, done)
- 07:59 REVIEW-B068-GAPCLOSE-0645 (, done)
- 09:22 CTXREV-0920 (ALL, done)
- 09:22 GAPCLOSE-B094a-PACE-0920 (B094a, done)
- 09:22 GAPCLOSE-B040-B081-0920 (B040+B081, done)
- 09:22 GAPCLOSE-STALE-STAMPS-0920 (B080+B081+B086e+B092a, done)
- 09:22 REVIEW-CTXREV-0920 (ALL, done)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
