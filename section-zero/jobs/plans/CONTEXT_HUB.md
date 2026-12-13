# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-12 19:58 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-12 19:36 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **125** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **5525** files — done 2858 · to review 18 · pending 769 · deferred 1133 · blocked 10 · blocked-asset 2 · blocked-design 1 · done-skip 1 · duplicate 100 · ineffective 1 · machine-checked 16 · needs-target 15 · no-change 1 · pending-redo 1 · redo 3 · review-failed 82 · reviewed-effective 11 · reviewed-ineffective 9 · reviewed-ineffective (redo row 6485 CTX-STYLE-ORPHAN-AUDIT-B056-B080-R) 1 · skipped 205 · waiting-boundary 19 · waiting-context 232 · waiting-hadi 29 · withdrawn 8
- Ready to plan: **106 / 125** beats · average completeness 91.5%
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
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-12 19:25 `485fa1b` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-12 19:34 `d499a8b` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-12 18:44 `6640f70` | reads hub; no context of its own |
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
| 1 | Opening | B001–B008 | 8/8 | 90 | 8 | 0 | UPDF-APPLY-U01-1 (19:44) |
| 2 | 1D | B009–B020 | 12/12 | 81 | 7 | 5 | UPDF-CTX-U02CLOCK-1944 (19:52) |
| 3 | 2D | B021–B035 | 15/15 | 58 | 2 | 73 | UPDF-CTX-U02CLOCK-1944 (19:52) |
| 4 | 3D | B036–B048 | 13/13 | 99 | 13 | 0 | LAYER-B047-2 (15:37) |
| 5 | Computer · local space | B049–B051 | 3/3 | 100 | 3 | 0 | LEARN-UNBLOCK-6228 (19:45) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 100 | 3 | 0 | LAYER-B052-3 (16:46) |
| 7 | Boatness | B055–B055 | 1/1 | 100 | 1 | 0 | LAYER-B055-1 (13:46) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 100 | 9 | 0 | LAYER-B059-4 (18:04) |
| 9 | House tour | B065–B077 | 12/12 | 100 | 12 | 0 | LAYER-B067-4 (18:26) |
| 10 | Sphere | B078–B082c | 9/9 | 100 | 9 | 0 | LAYER-B082-1 (16:12) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 100 | 1 | 0 | CTX-HAND-B082d>B083 (11:44) |
| 12 | Language space | B083–B094 | 17/17 | 100 | 17 | 0 | LAYER-B092b-1 (19:54) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 100 | 4 | 0 | LAYER-B094a-1 (19:53) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 100 | 6 | 0 | CTX-ASSET-B094e (11:11) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 100 | 6 | 0 | LAYER-B099-1 (19:52) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 100 | 4 | 0 | CTX-ASSET-B107 (11:39) |
| 17 | Prediction | B109–B109 | 1/1 | 100 | 1 | 0 | CTX-ASSET-B109 (11:45) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-12 19:36 EST):

- 12-12 19:34 `d499a8b` Muse (Ravi): batch 19:34:25: 5 jobs (+150 -40 lines, 35 files)
- 12-12 19:31 `c92de4c` Muse (Ravi): batch 19:31:14: 2 jobs (+719 -93 lines, 10 files)
- 12-12 19:28 `c830219` Muse (Ravi): batch 19:28:19: 2 jobs (+208 -117 lines, 5 files)
- 12-12 19:25 `0a869b4` Muse (Ravi): batch 19:25:17: 3 jobs (+455 -60 lines, 47 files)
- 12-12 19:22 `67848be` Muse (Ravi): batch 19:22:14: 6 jobs (+692 -33 lines, 46 files)
- 12-12 19:19 `cdcf2c8` Muse (Ravi): batch 19:19:23: 8 jobs (+966 -186 lines, 33 files)
- 12-12 19:16 `d6550cf` Muse (Ravi): batch 19:16:33: 5 jobs (+195 -51 lines, 46 files)
- 12-12 19:13 `6f02576` Muse (Ravi): batch 19:13:43: 5 jobs (+108 -4 lines, 8 files)
- 12-12 19:11 `62b7abd` Muse (Ravi): batch 19:11:38: 4 jobs (+521 -249 lines, 36 files)
- 12-12 18:57 `6941cc6` Muse (Ravi): batch 18:57:08: 8 jobs (+197 -31 lines, 21 files)
- 12-12 18:53 `8e109e7` Muse (Ravi): batch 18:53:46: 9 jobs (+137 -64 lines, 20 files)
- 12-12 18:51 `1e79fb3` Muse (Ravi): batch 18:51:08: 7 jobs (+510 -56 lines, 31 files)
- 12-12 18:48 `dea1f5c` Muse (Ravi): batch 18:48:03: 3 jobs (+61 -17 lines, 8 files)
- 12-12 18:45 `3f7a840` Muse (Ravi): batch 18:45:33: 5 jobs (+121 -45 lines, 15 files)
- 12-12 18:41 `659c08f` Muse (Ravi): batch 18:41:56: 2 jobs (+33 -0 lines, 3 files)
- 12-12 18:40 `b8ded87` Muse (Ravi): batch 18:39:59: 3 jobs (+799 -157 lines, 51 files)
- 12-12 18:35 `af67cfc` Muse (Ravi): batch 18:35:36: 7 jobs (+281 -104 lines, 18 files)
- 12-12 18:32 `ac4fd56` Muse (Ravi): batch 18:32:35: 3 jobs (+389 -124 lines, 53 files)
- 12-12 18:29 `5a77a84` Muse (Ravi): batch 18:29:45: 7 jobs (+312 -78 lines, 26 files)
- 12-12 18:26 `6576ada` Muse (Ravi): batch 18:26:48: 9 jobs (+125 -55 lines, 14 files)

Recently finished locally:

- 19:54 LAYER-B092b-1 (B092b, done-unreviewed)
- 19:53 LAYER-B094a-1 (B094a, done-unreviewed)
- 19:52 LAYER-B099-1 (B099, done)
- 19:44 UPDF-APPLY-U01-1 (B001-B003, done)
- 19:05 LAYER-B097a-1 (B097a, done)
- 18:55 LAYER-B097-1 (B097, done)
- 18:44 LAYER-B095-1 (B095, done)
- 18:26 LAYER-B067-4 (B067, done)
- 18:11 LAYER-B088-1 (B088, done)
- 18:04 LAYER-B059-4 (B059, done)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
