# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-12 18:37 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-12 18:36 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **125** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **5463** files — done 2784 · to review 34 · claimed 3 · pending 762 · deferred 1133 · blocked 11 · blocked-asset 2 · blocked-design 1 · done-skip 1 · duplicate 99 · ineffective 1 · machine-checked 16 · needs-target 22 · no-change 1 · pending-redo 1 · redo 3 · review-failed 82 · reviewed-effective 4 · reviewed-ineffective 9 · reviewed-ineffective (redo row 6485 CTX-STYLE-ORPHAN-AUDIT-B056-B080-R) 1 · skipped 205 · waiting-boundary 19 · waiting-context 238 · waiting-hadi 29 · withdrawn 2
- Ready to plan: **95 / 125** beats · average completeness 87.4%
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
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-12 18:33 `c0dd4f7` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-12 18:35 `af67cfc` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-12 17:43 `eac4df4` | reads hub; no context of its own |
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
| 1 | Opening | B001–B008 | 8/8 | 72 | 4 | 0 | UPDF-APPLY-U01-1 (18:31) |
| 2 | 1D | B009–B020 | 12/12 | 53 | 1 | 20 | TLDR-1812 (18:26) |
| 3 | 2D | B021–B035 | 15/15 | 56 | 1 | 79 | LEARN-VERIFY-6009 (18:21) |
| 4 | 3D | B036–B048 | 13/13 | 99 | 13 | 0 | LAYER-B047-2 (15:37) |
| 5 | Computer · local space | B049–B051 | 3/3 | 100 | 3 | 0 | CONVERGE-1835 (18:37) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 100 | 3 | 0 | LAYER-B054-4 (17:27) |
| 7 | Boatness | B055–B055 | 1/1 | 100 | 1 | 0 | LAYER-B055-1 (13:46) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 100 | 9 | 0 | LAYER-B059-4 (18:04) |
| 9 | House tour | B065–B077 | 12/12 | 100 | 12 | 0 | LAYER-B067-4 (18:26) |
| 10 | Sphere | B078–B082c | 9/9 | 100 | 9 | 0 | LAYER-B082-1 (16:12) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 100 | 1 | 0 | CTX-HAND-B082d>B083 (11:44) |
| 12 | Language space | B083–B094 | 17/17 | 100 | 17 | 0 | LAYER-B089-1 (18:36) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 100 | 4 | 0 | CTX-HAND-B094>B094a (12:14) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 100 | 6 | 0 | CTX-ASSET-B094e (11:11) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 100 | 6 | 0 | LAYER-B097-1 (18:32) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 100 | 4 | 0 | CTX-ASSET-B107 (11:39) |
| 17 | Prediction | B109–B109 | 1/1 | 100 | 1 | 0 | CTX-ASSET-B109 (11:45) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-12 18:36 EST):

- 12-12 18:35 `af67cfc` Muse (Ravi): batch 18:35:36: 7 jobs (+281 -104 lines, 18 files)
- 12-12 18:32 `ac4fd56` Muse (Ravi): batch 18:32:35: 3 jobs (+389 -124 lines, 53 files)
- 12-12 18:29 `5a77a84` Muse (Ravi): batch 18:29:45: 7 jobs (+312 -78 lines, 26 files)
- 12-12 18:26 `6576ada` Muse (Ravi): batch 18:26:48: 9 jobs (+125 -55 lines, 14 files)
- 12-12 18:24 `431d2f0` Muse (Ravi): batch 18:24:01: 6 jobs (+181 -105 lines, 21 files)
- 12-12 18:20 `1cbc660` Muse (Ravi): batch 18:20:47: 6 jobs (+360 -26 lines, 23 files)
- 12-12 18:17 `a369357` Muse (Ravi): batch 18:17:57: 4 jobs (+182 -98 lines, 11 files)
- 12-12 18:15 `cbb965a` Muse (Ravi): batch 18:15:00: 2 jobs (+32 -4 lines, 4 files)
- 12-12 18:11 `9b62076` Muse (Ravi): batch 18:11:48: 5 jobs (+183 -80 lines, 14 files)
- 12-12 18:08 `496df0b` Muse (Ravi): batch 18:08:38: 1 jobs (+171 -25 lines, 13 files)
- 12-12 18:05 `7d4c17e` Muse (Ravi): batch 18:05:32: 11 jobs (+340 -71 lines, 56 files)
- 12-12 18:02 `7e454ec` Muse (Ravi): batch 18:02:48: 6 jobs (+140 -32 lines, 17 files)
- 12-12 18:01 `cbd337e` Muse (Ravi): batch 18:01:45: 12 jobs (+1170 -475 lines, 82 files)
- 12-12 17:33 `f1104ae` Muse (Ravi): batch 17:33:13: 3 jobs (+40 -11 lines, 7 files)
- 12-12 17:32 `498e54c` Muse (Ravi): batch 17:32:07: 4 jobs (+236 -56 lines, 37 files)
- 12-12 17:24 `a5290ba` Muse (Ravi): batch 17:24:35: 4 jobs (+77 -9 lines, 7 files)
- 12-12 17:22 `8db41f1` Muse (Ravi): batch 17:22:13: 9 jobs (+369 -199 lines, 30 files)
- 12-12 17:19 `e57d0fb` Muse (Ravi): batch 17:19:05: 10 jobs (+496 -78 lines, 32 files)
- 12-12 17:15 `fedd4f2` Muse (Ravi): batch 17:15:38: 5 jobs (+220 -193 lines, 9 files)
- 12-12 17:09 `5071836` Muse (Ravi): batch 17:09:37: 5 jobs (+336 -146 lines, 30 files)

Recently finished locally:

- 18:34 LAYER-B093-1 (B093, done-unreviewed)
- 18:30 LAYER-B095-1 (B095, done-unreviewed)
- 18:26 LAYER-B067-4 (B067, done-unreviewed)
- 18:26 LAYER-B094-1 (B094, done-unreviewed)
- 18:23 LAYER-B096-1 (B096, done-unreviewed)
- 18:11 LAYER-B088-1 (B088, done)
- 18:04 LAYER-B059-4 (B059, done-unreviewed)
- 18:02 LAYER-B066-4 (B066, done-unreviewed)
- 17:57 LAYER-B061-4 (B061, done-unreviewed)
- 17:49 LAYER-B061-3 (B061, done)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
