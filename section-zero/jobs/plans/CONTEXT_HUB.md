# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-12 03:58 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-12 03:36 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **125** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **4339** files — done 1450 · to review 194 · claimed 4 · pending 895 · deferred 1133 · done-skip 1 · duplicate 68 · ineffective 1 · machine-checked 16 · pending-redo 1 · review-failed 3 · reviewed-ineffective 1 · skipped 205 · waiting-context 339 · waiting-hadi 27 · withdrawn 1
- Ready to plan: **20 / 125** beats · average completeness 63.3%
- Noema findings folded in: 109 beat files have a `## NOEMA` section (raw, unreviewed)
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
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-12 03:32 `b8bad85` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-12 03:36 `3390bc5` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-12 03:18 `6ee694d` | reads hub; no context of its own |
| `muse/sz-noema-ctx` | HELD | Noema shared job docs + patches (N-SHARE 19:29, n-099; grew to 8c45088 21:14). | 12-11 21:14 `8c45088` | OPEN: integrate jobs/noema-ravi-fix/ into sz-jobs via job 2662, then archive · last check: 836 text files only here (e.g. JOB-B011-015.md, JOB-B016-020.md, JOB-B021-025.md), 349 older copies of files sz-jobs has |
| `muse/sz-beat-B040` | HELD | B040 build diverged from live. | 12-11 11:05 `6bcf6c5` | OPEN: merge into sz-next, then archive |
| `muse/sz-beat-B036-parity` | HELD | old B036 R2 snapshot, superseded by sz-next (B037+ landed there 2026-12-11 20:56). | 12-11 19:37 `20f0e19` | archive tag exists; branch delete pending Ravi (condition already met, not same commit as sz-next) |
| `section-zero/opening-1d` | CHATGPT ORIGINAL | ChatGPT/Codex's original build. Never push. | 12-10 22:23 `2b5818d` | source to read, never write |

Other branches (90): OTHER 89 · CHATGPT ORIGINAL 1. Build/tool branches hold video work, not context; what they mean for a beat is written in its beat file.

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
| 1 | Opening | B001–B008 | 8/8 | 50 | 0 | 49 | CTX-P-B001 (03:45) |
| 2 | 1D | B009–B020 | 12/12 | 44 | 0 | 48 | CTX-AUD-B019 (03:48) |
| 3 | 2D | B021–B035 | 15/15 | 48 | 0 | 90 | STD-B027 (03:48) |
| 4 | 3D | B036–B048 | 13/13 | 99 | 11 | 6 | GAPCLOSE-B044-0313-R (03:52) |
| 5 | Computer · local space | B049–B051 | 3/3 | 85 | 2 | 4 | ATOM-B050-2-V (03:53) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 70 | 0 | 13 | GAPCLOSE-B054-0345 (03:52) |
| 7 | Boatness | B055–B055 | 1/1 | 67 | 0 | 3 | CTX-CLK-B055 (02:12) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 62 | 1 | 30 | REVIEW-SKEL-FIX-B059 (04:36) |
| 9 | House tour | B065–B077 | 12/12 | 75 | 3 | 41 | GAPCLOSE-B071-0345 (03:52) |
| 10 | Sphere | B078–B082c | 9/9 | 66 | 1 | 37 | CTX-GAP-B079a-space (03:52) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 62 | 0 | 3 | CTX-CLK-B082d (02:47) |
| 12 | Language space | B083–B094 | 17/17 | 67 | 2 | 49 | SKEL-FIX-B088-B092-SHIFT (03:58) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 69 | 0 | 18 | CTX-CLK-B094a (03:06) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 58 | 0 | 28 | CTX-C-B094h (03:16) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 55 | 0 | 12 | N-292-R (03:33) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 49 | 0 | 17 | CTX-GAP-B105-space (03:42) |
| 17 | Prediction | B109–B109 | 1/1 | 50 | 0 | 3 | CTX-GAP-B109-space (03:42) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-12 03:36 EST):

- 12-12 03:36 `3390bc5` Muse (Ravi): batch 03:36:08: 11 jobs (+555 -178 lines, 75 files)
- 12-12 03:30 `60541b9` Muse (Ravi): batch 03:30:09: 3 jobs (+64 -12 lines, 7 files)
- 12-12 03:27 `c1ff8cd` Muse (Ravi): batch 03:27:05: 5 jobs (+88 -25 lines, 8 files)
- 12-12 03:24 `4fcd879` Muse (Ravi): batch 03:24:06: 8 jobs (+461 -146 lines, 31 files)
- 12-12 03:21 `8c244af` Muse (Ravi): batch 03:21:13: 9 jobs (+543 -113 lines, 54 files)
- 12-12 03:18 `dbf4da8` Muse (Ravi): batch 03:18:19: 10 jobs (+468 -135 lines, 28 files)
- 12-12 03:15 `59b851a` Muse (Ravi): batch 03:15:18: 2 jobs (+76 -41 lines, 40 files)
- 12-12 03:12 `04d33ae` Muse (Ravi): batch 03:12:24: 4 jobs (+190 -83 lines, 10 files)
- 12-12 03:09 `fc3c6f9` Muse (Ravi): batch 03:09:24: 8 jobs (+425 -182 lines, 54 files)
- 12-12 03:06 `39a36e9` Muse (Ravi): batch 03:06:13: 7 jobs (+170 -21 lines, 16 files)
- 12-12 03:03 `1d3ebfd` Muse (Ravi): batch 03:03:17: 4 jobs (+585 -337 lines, 314 files)
- 12-12 03:00 `12f5b80` Muse (Ravi): batch 03:00:24: 11 jobs (+743 -344 lines, 329 files)
- 12-12 02:54 `84fac42` Muse (Ravi): batch 02:54:18: 21 jobs (+1625 -718 lines, 354 files)
- 12-12 02:42 `a06cf61` Muse (Ravi): batch 02:42:02: 10 jobs (+504 -48 lines, 30 files)
- 12-12 02:40 `e119301` Muse (Ravi): batch 02:40:32: 9 jobs (+600 -143 lines, 44 files)
- 12-12 02:38 `4ff8ecf` Muse (Ravi): batch 02:37:47: 14 jobs (+1726 -1274 lines, 1254 files)
- 12-12 02:31 `06eed5f` Muse (Ravi): batch 02:31:02: 6 jobs (+146 -63 lines, 11 files)
- 12-12 02:28 `81df93d` Muse (Ravi): batch 02:28:10: 5 jobs (+93 -29 lines, 10 files)
- 12-12 02:24 `8aef368` Muse (Ravi): batch 02:24:56: 10 jobs (+224 -25 lines, 27 files)
- 12-12 02:22 `7fc74a9` Muse (Ravi): batch 02:22:09: 22 jobs (+499 -98 lines, 36 files)

Recently finished locally:

- 07:48 CTX-SCORER-CLOSED (ALL, done-unreviewed)
- 04:36 REVIEW-SKEL-FIX-B059 (B059, done)
- 03:58 SKEL-FIX-B086a-B086b-SMALL (B086a-B086b, done-unreviewed)
- 03:53 ATOM-B050-2-V (B050, done)
- 03:53 SKEL-FIX-B083 (B083, done)
- 03:53 SKEL-FIX-B084 (B084, done)
- 03:52 CTX-GAP-B053-space (B053, done)
- 03:52 CTX-GAP-B079a-space (B079a, done)
- 03:52 SKEL-FIX-MUSIC-B049-ANCHOR (B049, done-unreviewed)
- 03:52 GAPCLOSE-B054-0345 (B054, done-unreviewed)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
