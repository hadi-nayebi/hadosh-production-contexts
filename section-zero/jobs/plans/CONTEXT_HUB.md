# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-12 12:18 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-12 12:05 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **125** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **5005** files — done 2391 · to review 48 · running 1 · claimed 6 · pending 683 · deferred 1133 · blocked 7 · blocked-asset 2 · blocked-design 1 · done-skip 1 · duplicate 94 · ineffective 1 · machine-checked 16 · needs-target 23 · no-change 1 · pending-redo 1 · review-failed 77 · reviewed-ineffective 2 · reviewed-ineffective (redo row 6485 CTX-STYLE-ORPHAN-AUDIT-B056-B080-R) 1 · skipped 205 · waiting-context 283 · waiting-hadi 27 · withdrawn 1
- Ready to plan: **48 / 125** beats · average completeness 81.2%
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
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-12 12:04 `2a3444d` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-12 12:05 `352e541` | reads hub; no context of its own |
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
| 1 | Opening | B001–B008 | 8/8 | 50 | 0 | 59 | UNITS-DEF (08:42) |
| 2 | 1D | B009–B020 | 12/12 | 44 | 0 | 59 | CONVERGE-1105 (11:20) |
| 3 | 2D | B021–B035 | 15/15 | 48 | 0 | 95 | CTX-B026-CLOCKFIX (08:23) |
| 4 | 3D | B036–B048 | 13/13 | 99 | 13 | 0 | TLDR-0657 (11:18) |
| 5 | Computer · local space | B049–B051 | 3/3 | 100 | 3 | 0 | GAPCLOSE-B051-1200 (12:03) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 100 | 3 | 0 | CONVERGE-1205 (12:07) |
| 7 | Boatness | B055–B055 | 1/1 | 100 | 1 | 0 | GAPCLOSE-B055-1155 (11:58) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 98 | 8 | 0 | GAPCLOSE-B064-1205 (12:10) |
| 9 | House tour | B065–B077 | 12/12 | 99 | 10 | 39 | ATOM-B072-LABEL-CAP (12:17) |
| 10 | Sphere | B078–B082c | 9/9 | 96 | 4 | 31 | CTX-HAND-B078>B079 (11:49) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 100 | 1 | 0 | CTX-HAND-B082d>B083 (11:44) |
| 12 | Language space | B083–B094 | 17/17 | 95 | 2 | 90 | CTX-HAND-B086a>B086b (12:17) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 100 | 0 | 40 | CTX-HAND-B094b>B094c (12:14) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 94 | 2 | 12 | CTX-HAND-B094e>B094f (12:16) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 83 | 1 | 39 | CTX-ASSET-B102 (11:31) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 83 | 0 | 41 | CTX-ASSET-B107 (11:39) |
| 17 | Prediction | B109–B109 | 1/1 | 88 | 0 | 4 | CTX-ASSET-B109 (11:45) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-12 12:05 EST):

- 12-12 12:04 `2a3444d` Muse (Ravi): batch 12:03:58: 6 jobs (+365 -155 lines, 25 files)
- 12-12 12:01 `23255f4` Muse (Ravi): batch 12:01:12: 5 jobs (+385 -203 lines, 31 files)
- 12-12 11:57 `70351f7` Muse (Ravi): batch 11:57:44: 2 jobs (+105 -18 lines, 7 files)
- 12-12 11:55 `7711c51` Muse (Ravi): batch 11:54:58: 4 jobs (+205 -70 lines, 14 files)
- 12-12 11:51 `b103352` Muse (Ravi): batch 11:51:44: 4 jobs (+171 -35 lines, 19 files)
- 12-12 11:49 `6fbec8e` Muse (Ravi): batch 11:48:59: 11 jobs (+821 -594 lines, 50 files)
- 12-12 11:45 `26888cb` Muse (Ravi): batch 11:45:56: 6 jobs (+288 -59 lines, 42 files)
- 12-12 11:42 `7b7f51b` Muse (Ravi): batch 11:42:47: 1 jobs (+28 -5 lines, 4 files)
- 12-12 11:39 `cb8b9d6` Muse (Ravi): batch 11:39:48: 6 jobs (+253 -137 lines, 19 files)
- 12-12 11:37 `4312453` Muse (Ravi): batch 11:37:03: 3 jobs (+158 -64 lines, 13 files)
- 12-12 11:34 `4178b1a` Muse (Ravi): batch 11:34:16: 4 jobs (+211 -48 lines, 21 files)
- 12-12 11:31 `0e91e93` Muse (Ravi): batch 11:31:01: 6 jobs (+437 -254 lines, 49 files)
- 12-12 11:27 `0523587` Muse (Ravi): batch 11:27:47: 2 jobs (+94 -20 lines, 8 files)
- 12-12 11:25 `fb3c0ac` Muse (Ravi): batch 11:24:59: 3 jobs (+87 -22 lines, 8 files)
- 12-12 11:22 `371ecaf` Muse (Ravi): batch 11:21:59: 4 jobs (+215 -95 lines, 23 files)
- 12-12 11:18 `cfd5139` Muse (Ravi): batch 11:18:55: 8 jobs (+638 -264 lines, 41 files)
- 12-12 11:16 `815d4d0` Muse (Ravi): batch 11:16:14: 8 jobs (+456 -383 lines, 74 files)
- 12-12 11:12 `6f65b53` Muse (Ravi): batch 11:12:43: 3 jobs (+107 -22 lines, 7 files)
- 12-12 11:10 `1150fca` Muse (Ravi): batch 11:10:04: 4 jobs (+185 -145 lines, 12 files)
- 12-12 11:06 `7b680c2` Muse (Ravi): batch 11:06:43: 4 jobs (+117 -27 lines, 9 files)

Recently finished locally:

- 12:17 CTX-HAND-B086a>B086b (B086a>B086b, done)
- 12:17 CTX-HAND-B086c>B086d (B086c>B086d, done)
- 12:16 CTX-HAND-B094e>B094f (B094e>B094f, done-unreviewed)
- 12:14 CTX-HAND-B094b>B094c (B094b>B094c, done-unreviewed)
- 12:14 CTX-HAND-B094>B094a (B094>B094a, done-unreviewed)
- 12:11 CTX-HAND-B089>B092 (B089>B092, done)
- 12:09 CTX-HAND-B094c>B094d (B094c>B094d, done-unreviewed)
- 12:09 CTX-HAND-B086b>B086c (B086b>B086c, done)
- 12:07 CTX-HAND-B094a>B094b (B094a>B094b, done-unreviewed)
- 12:06 CTX-HAND-B086d>B086e (B086d>B086e, done)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
