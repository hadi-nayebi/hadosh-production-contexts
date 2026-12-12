# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-12 04:36 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-12 04:36 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **125** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **4373** files — done 1494 · to review 193 · running 5 · pending 905 · deferred 1133 · blocked-asset 1 · done-skip 1 · duplicate 73 · ineffective 1 · machine-checked 16 · pending-redo 3 · review-failed 3 · reviewed-ineffective 1 · skipped 205 · waiting-context 311 · waiting-hadi 27 · withdrawn 1
- Ready to plan: **28 / 125** beats · average completeness 65.4%
- Noema findings folded in: 111 beat files have a `## NOEMA` section (raw, unreviewed)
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
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-12 04:34 `058d649` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-12 04:35 `93d27be` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-12 04:30 `339afd1` | reads hub; no context of its own |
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
| 1 | Opening | B001–B008 | 8/8 | 50 | 0 | 48 | ATOM-B007-SYNC-107MS (04:26) |
| 2 | 1D | B009–B020 | 12/12 | 44 | 0 | 48 | ATOM-B012-PULSE-SPACING-R (04:35) |
| 3 | 2D | B021–B035 | 15/15 | 48 | 0 | 90 | ATOM-GAP-B021 (04:25) |
| 4 | 3D | B036–B048 | 13/13 | 99 | 13 | 0 | ATOM-B046-RETIRE-SKEL-CAP (04:37) |
| 5 | Computer · local space | B049–B051 | 3/3 | 89 | 2 | 3 | CTX-AUD-B049 (04:16) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 93 | 2 | 7 | TLDR-0412 (04:20) |
| 7 | Boatness | B055–B055 | 1/1 | 78 | 0 | 3 | SKEL-B055 (04:32) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 67 | 1 | 30 | REVIEW-SKEL-FIX-B059 (04:36) |
| 9 | House tour | B065–B077 | 12/12 | 81 | 5 | 42 | SKEL-FIX-B065-CAPTION-END (04:32) |
| 10 | Sphere | B078–B082c | 9/9 | 69 | 2 | 34 | SKEL-FIX-MUSIC-CUE-B078-B087-B095 (04:30) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 62 | 0 | 2 | CTX-GAP-B082d-space (04:03) |
| 12 | Language space | B083–B094 | 17/17 | 68 | 3 | 50 | SKEL-FIX-MUSIC-CUE-B078-B087-B095 (04:30) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 69 | 0 | 25 | SKEL-FIX-B092-B094D-SUBGAPS (04:26) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 58 | 0 | 27 | SKEL-FIX-B094E-B097A-SUBGAPS (04:35) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 55 | 0 | 15 | SKEL-FIX-B099-B109-SUBGAPS (04:37) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 49 | 0 | 18 | TX-B106 (04:12) |
| 17 | Prediction | B109–B109 | 1/1 | 50 | 0 | 3 | UNITS-DEF (04:01) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-12 04:36 EST):

- 12-12 04:35 `93d27be` Muse (Ravi): batch 04:35:25: 7 jobs (+202 -69 lines, 12 files)
- 12-12 04:31 `4d19f81` Muse (Ravi): batch 04:31:56: 5 jobs (+248 -78 lines, 58 files)
- 12-12 04:29 `6364792` Muse (Ravi): batch 04:29:11: 2 jobs (+45 -8 lines, 3 files)
- 12-12 04:26 `4f2c121` Muse (Ravi): batch 04:26:10: 4 jobs (+65 -2 lines, 5 files)
- 12-12 04:23 `09c2443` Muse (Ravi): batch 04:23:17: 3 jobs (+212 -34 lines, 18 files)
- 12-12 04:20 `2b52bf9` Muse (Ravi): batch 04:20:00: 10 jobs (+738 -280 lines, 35 files)
- 12-12 04:16 `a932e0f` Muse (Ravi): batch 04:16:48: 16 jobs (+692 -165 lines, 41 files)
- 12-12 04:14 `1ac2661` Muse (Ravi): batch 04:14:13: 3 jobs (+145 -19 lines, 50 files)
- 12-12 04:11 `0f301a3` Muse (Ravi): batch 04:10:59: 3 jobs (+134 -76 lines, 4 files)
- 12-12 04:08 `d78f046` Muse (Ravi): batch 04:08:11: 9 jobs (+249 -61 lines, 30 files)
- 12-12 04:05 `81580e5` Muse (Ravi): batch 04:05:04: 7 jobs (+825 -86 lines, 62 files)
- 12-12 04:02 `e3cf41e` Muse (Ravi): batch 04:02:10: 10 jobs (+298 -86 lines, 24 files)
- 12-12 03:59 `b351690` Muse (Ravi): batch 03:59:13: 3 jobs (+82 -11 lines, 7 files)
- 12-12 03:56 `61177a2` Muse (Ravi): batch 03:56:27: 4 jobs (+124 -63 lines, 7 files)
- 12-12 03:52 `0e572a2` Muse (Ravi): batch 03:52:52: 4 jobs (+418 -238 lines, 55 files)
- 12-12 03:50 `204480c` Muse (Ravi): batch 03:50:09: 5 jobs (+206 -26 lines, 21 files)
- 12-12 03:48 `c938c8e` Muse (Ravi): batch 03:48:47: 12 jobs (+890 -165 lines, 56 files)
- 12-12 03:45 `d80679e` Muse (Ravi): batch 03:45:21: 3 jobs (+93 -27 lines, 12 files)
- 12-12 03:42 `95c9d5f` Muse (Ravi): batch 03:42:40: 6 jobs (+69 -13 lines, 8 files)
- 12-12 03:39 `0dc1016` Muse (Ravi): batch 03:39:07: 6 jobs (+231 -127 lines, 30 files)

Recently finished locally:

- 07:48 CTX-SCORER-CLOSED (ALL, done-unreviewed)
- 04:40 CONVERGE-0435 (ALL, done)
- 04:37 ATOM-B046-RETIRE-SKEL-CAP (B046, done-unreviewed)
- 04:36 REVIEW-SKEL-FIX-B059 (B059, done)
- 04:35 SKEL-FIX-B094E-B097A-SUBGAPS (B094e, done)
- 04:33 CTX-CLK-B097 (B097, done-unreviewed)
- 04:32 SKEL-B055 (B055, done-unreviewed)
- 04:32 SKEL-B056 (B056, done-unreviewed)
- 04:32 SKEL-FIX-B046-BLACK-HANDOFF (B046, done)
- 04:30 SKEL-FIX-MUSIC-CUE-B078-B087-B095 (B078,B087,B095, done)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
