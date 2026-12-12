# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-12 14:46 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-12 14:36 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **125** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **5175** files — done 2532 · to review 46 · running 1 · claimed 5 · pending 706 · deferred 1133 · blocked 8 · blocked-asset 2 · blocked-design 1 · done-skip 1 · duplicate 97 · ineffective 1 · machine-checked 16 · needs-target 23 · no-change 1 · pending-redo 1 · review-failed 83 · reviewed-ineffective 2 · reviewed-ineffective (redo row 6485 CTX-STYLE-ORPHAN-AUDIT-B056-B080-R) 1 · skipped 205 · waiting-context 273 · waiting-hadi 36 · withdrawn 1
- Ready to plan: **82 / 125** beats · average completeness 83.2%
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
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-12 14:29 `f773f67` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-12 14:35 `1f38710` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-12 13:06 `b496226` | reads hub; no context of its own |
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
| 3 | 2D | B021–B035 | 15/15 | 48 | 0 | 95 | LEARN-VERIFY-6189 (14:47) |
| 4 | 3D | B036–B048 | 13/13 | 99 | 13 | 0 | LAYER-B047-1 (14:24) |
| 5 | Computer · local space | B049–B051 | 3/3 | 100 | 3 | 0 | GAPCLOSE-B051-1445 (14:44) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 100 | 3 | 0 | LAYER-B054-1 (14:46) |
| 7 | Boatness | B055–B055 | 1/1 | 100 | 1 | 0 | LAYER-B055-1 (13:46) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 100 | 9 | 0 | LAYER-B058-1 (14:00) |
| 9 | House tour | B065–B077 | 12/12 | 100 | 12 | 0 | LAYER-B072-2 (13:56) |
| 10 | Sphere | B078–B082c | 9/9 | 99 | 8 | 12 | LAYER-B080-1 (14:35) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 100 | 1 | 0 | CTX-HAND-B082d>B083 (11:44) |
| 12 | Language space | B083–B094 | 17/17 | 98 | 15 | 22 | CTX-HAND-B086a>B086b (12:17) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 100 | 4 | 0 | CTX-HAND-B094>B094a (12:14) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 100 | 6 | 0 | CTX-ASSET-B094e (11:11) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 93 | 4 | 23 | CTX-ASSET-B102 (11:31) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 89 | 2 | 15 | CTX-ASSET-B107 (11:39) |
| 17 | Prediction | B109–B109 | 1/1 | 100 | 1 | 0 | CTX-ASSET-B109 (11:45) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-12 14:36 EST):

- 12-12 14:35 `4da0e50` Muse (Ravi): batch 14:35:08: 3 jobs (+120 -49 lines, 13 files)
- 12-12 14:31 `8c951ac` Muse (Ravi): batch 14:31:04: 3 jobs (+92 -14 lines, 5 files)
- 12-12 14:29 `b13626f` Muse (Ravi): batch 14:29:52: 6 jobs (+373 -114 lines, 14 files)
- 12-12 14:23 `bff4bb2` Muse (Ravi): batch 14:23:50: 3 jobs (+424 -149 lines, 17 files)
- 12-12 14:20 `5a3ddee` Muse (Ravi): batch 14:20:24: 8 jobs (+334 -133 lines, 21 files)
- 12-12 14:17 `23fed60` Muse (Ravi): batch 14:17:08: 3 jobs (+511 -57 lines, 17 files)
- 12-12 14:14 `d48763c` Muse (Ravi): batch 14:14:13: 3 jobs (+647 -33 lines, 13 files)
- 12-12 14:11 `295cd97` Muse (Ravi): batch 14:11:30: 5 jobs (+779 -169 lines, 66 files)
- 12-12 14:08 `066ff5a` Muse (Ravi): batch 14:08:20: 3 jobs (+135 -11 lines, 12 files)
- 12-12 14:05 `2643bd7` Muse (Ravi): batch 14:05:15: 5 jobs (+98 -17 lines, 12 files)
- 12-12 14:02 `3184ee4` Muse (Ravi): batch 14:02:15: 4 jobs (+142 -85 lines, 11 files)
- 12-12 13:59 `b2a3f6d` Muse (Ravi): batch 13:59:25: 3 jobs (+56 -21 lines, 9 files)
- 12-12 13:56 `3fe116f` Muse (Ravi): batch 13:56:17: 6 jobs (+478 -118 lines, 41 files)
- 12-12 13:53 `bb21eb9` Muse (Ravi): batch 13:53:17: 4 jobs (+310 -101 lines, 23 files)
- 12-12 13:50 `1b4d5a5` Muse (Ravi): batch 13:50:15: 17 jobs (+1020 -246 lines, 53 files)
- 12-12 13:47 `2b637d7` Muse (Ravi): batch 13:47:31: 4 jobs (+294 -78 lines, 28 files)
- 12-12 13:44 `ba4f8ba` Muse (Ravi): batch 13:44:18: 3 jobs (+98 -6 lines, 13 files)
- 12-12 13:41 `0242794` Muse (Ravi): batch 13:41:16: 3 jobs (+114 -28 lines, 8 files)
- 12-12 13:38 `e07e8d5` Muse (Ravi): batch 13:38:27: 3 jobs (+617 -170 lines, 13 files)
- 12-12 13:35 `19c6ce9` Muse (Ravi): batch 13:35:14: 8 jobs (+199 -24 lines, 19 files)

Recently finished locally:

- 14:46 LAYER-B054-1 (B054, done-unreviewed)
- 14:00 LAYER-B058-1 (B058, done-unreviewed)
- 13:58 LAYER-B048-1 (B048, done)
- 13:56 LAYER-B072-2 (B072, done)
- 13:50 LAYER-B068-2 (B068, done)
- 13:49 LAYER-B077-1-R (B077, done)
- 13:46 LAYER-B055-1 (B055, done)
- 12:17 CTX-HAND-B086a>B086b (B086a>B086b, done)
- 12:17 CTX-HAND-B086c>B086d (B086c>B086d, done)
- 12:14 CTX-HAND-B094>B094a (B094>B094a, done)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
