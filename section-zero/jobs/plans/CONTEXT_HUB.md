# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-12 00:10 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-12 00:06 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **124** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **3933** files — done 798 · to review 201 · running 14 · pending 1164 · deferred 1132 · done-skip 1 · duplicate 10 · machine-checked 16 · skipped 200 · waiting-context 374 · waiting-hadi 23
- Ready to plan: **15 / 124** beats · average completeness 40.4%
- Noema findings folded in: 102 beat files have a `## NOEMA` section (raw, unreviewed)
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
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-12 00:03 `800e545` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-12 00:04 `03b7d8e` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-11 22:44 `28e1212` | reads hub; no context of its own |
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
| 1 | Opening | B001–B008 | 8/8 | 41 | 0 | 24 | REVIEW-CTX-C-B003 (23:36) |
| 2 | 1D | B009–B020 | 12/12 | 34 | 0 | 73 | STD-B018 (23:42) |
| 3 | 2D | B021–B035 | 15/15 | 41 | 0 | 125 | REVIEW-CTX-H-B032-R (23:38) |
| 4 | 3D | B036–B048 | 13/13 | 98 | 13 | 154 | REVIEW-EXEC-B042 (00:02) |
| 5 | Computer · local space | B049–B051 | 3/3 | 74 | 2 | 21 | ALT-ADD-B049 (23:37) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 48 | 0 | 3 | REVIEW-SKEL-FIX-B054-WORDS (00:05) |
| 7 | Boatness | B055–B055 | 1/1 | 44 | 0 | 0 | REVIEW-PLAN-VERT-B052-B055 (23:29) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 32 | 0 | 40 | REVIEW-SKEL-FIX-B059 (04:36) |
| 9 | House tour | B065–B077 | 12/12 | 32 | 0 | 66 | SKEL-FIX-B066 (00:06) |
| 10 | Sphere | B078–B082c | 9/9 | 31 | 0 | 16 | SKEL-FIX-B082b-WORDS (00:07) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 11 | 0 | 1 | ALT-ADD-B082d (22:49) |
| 12 | Language space | B083–B094 | 17/17 | 24 | 0 | 32 | SKEL-FIX-B086a-WORDS (00:05) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 36 | 0 | 22 | REVIEW-CTX-W-B094c (23:33) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 24 | 0 | 20 | SKEL-FIX-B094j-WORDS (23:53) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 24 | 0 | 5 | CTX-W-B099 (23:30) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 33 | 0 | 8 | CTX-AUD-B107-R (23:57) |
| 17 | Prediction | B109–B109 | 1/1 | 33 | 0 | 0 | REVIEW-SKEL-ASR (23:43) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-12 00:06 EST):

- 12-12 00:04 `03b7d8e` Muse (Ravi): batch 00:04:42: 10 jobs (+414 -25 lines, 33 files)
- 12-12 00:01 `a6af444` Muse (Ravi): batch 00:01:37: 7 jobs (+311 -25 lines, 26 files)
- 12-11 23:58 `bbe3237` Muse (Ravi): batch 23:58:40: 6 jobs (+183 -15 lines, 20 files)
- 12-11 23:55 `454d8f5` Muse (Ravi): batch 23:55:37: 17 jobs (+885 -52 lines, 61 files)
- 12-11 23:49 `5a210c7` Muse (Ravi): batch 23:49:34: 11 jobs (+731 -34 lines, 34 files)
- 12-11 23:46 `bfb4022` Muse (Ravi): batch 23:46:29: 15 jobs (+766 -48 lines, 40 files)
- 12-11 23:43 `48f12ef` Muse (Ravi): batch 23:43:33: 10 jobs (+1049 -184 lines, 38 files)
- 12-11 23:40 `b7f5994` Muse (Ravi): batch 23:40:35: 9 jobs (+422 -89 lines, 31 files)
- 12-11 23:37 `7d9270a` Muse (Ravi): batch 23:37:33: 9 jobs (+580 -111 lines, 34 files)
- 12-11 23:34 `63222e8` Muse (Ravi): batch 23:34:34: 41 jobs (+2127 -160 lines, 128 files)
- 12-11 23:31 `8568e14` Muse (Ravi): batch 23:31:29: 2 jobs (+416 -132 lines, 34 files)
- 12-11 23:28 `b34bd99` Muse (Ravi): batch 23:28:31: 24 jobs (+814 -87 lines, 54 files)
- 12-11 23:25 `dfe2c3c` Muse (Ravi): batch 23:25:29: 15 jobs (+553 -67 lines, 37 files)
- 12-11 23:22 `57b3878` Muse (Ravi): batch 23:22:32: 7 jobs (+240 -22 lines, 13 files)
- 12-11 23:19 `2167cbb` Muse (Ravi): batch 23:19:32: 16 jobs (+481 -135 lines, 30 files)
- 12-11 23:16 `be7239d` Muse (Ravi): batch 23:16:29: 11 jobs (+424 -105 lines, 25 files)
- 12-11 23:13 `b68d297` Muse (Ravi): batch 23:13:40: 19 jobs (+2738 -47 lines, 39 files)
- 12-11 23:10 `6faf50c` Muse (Ravi): batch 23:10:28: 13 jobs (+317 -47 lines, 20 files)
- 12-11 23:07 `15fa491` Muse (Ravi): batch 23:07:30: 15 jobs (+564 -264 lines, 25 files)
- 12-11 23:04 `ad78372` Muse (Ravi): batch 23:04:31: 10 jobs (+192 -33 lines, 12 files)

Recently finished locally:

- 04:36 REVIEW-SKEL-FIX-B059 (B059, done)
- 00:10 NOEMA-SYNC (ALL, done)
- 00:10 REVIEW-LAYERED-SKEL-PUSH (ALL-SKEL, done)
- 00:08 TLDR-0005-HQ-ACK (ALL, done-unreviewed)
- 00:07 SKEL-FIX-B082b-WORDS (B082b, done)
- 00:07 MANIFESTO-0000 (ALL, done-unreviewed)
- 00:06 REVIEW-ALT-ADD-B064-LANDING (B064, done)
- 00:05 TX-SETUP (ALL, done)
- 00:05 SKEL-FIX-B063 (B063, done)
- 00:05 SKEL-FIX-B086a-WORDS (B086a, done)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
