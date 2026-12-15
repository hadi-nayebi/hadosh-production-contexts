# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-14 20:28 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-13 01:07 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **217** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **7539** files — done 5176 · to review 12 · claimed 27 · pending 140 · deferred 1134 · blocked 2 · done-partial 1 · done-skip 1 · duplicate 146 · ineffective 1 · machine-checked 16 · no-change 1 · parked 295 · pending-redo 4 · redo 3 · retired 6 · review-failed 93 · reviewed-effective 11 · reviewed-ineffective 12 · reviewed-ineffective (redo row 6485 CTX-STYLE-ORPHAN-AUDIT-B056-B080-R) 1 · skipped 362 · superseded 82 · waiting-context 1 · withdrawn 12
- Ready to plan: **120 / 217** beats · average completeness 55.7%
- Noema findings folded in: 127 beat files have a `## NOEMA` section (raw, unreviewed)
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
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-13 00:19 `8e9338e` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-13 00:37 `4fba3f9` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-12 23:53 `6c791cd` | reads hub; no context of its own |
| `muse/sz-noema-ctx` | HELD | Noema shared job docs + patches (N-SHARE 19:29, n-099; grew to 8c45088 21:14). | 12-11 21:14 `8c45088` | OPEN: integrate jobs/noema-ravi-fix/ into sz-jobs via job 2662, then archive · last check: 836 text files only here (e.g. JOB-B011-015.md, JOB-B016-020.md, JOB-B021-025.md), 349 older copies of files sz-jobs has |
| `muse/sz-beat-B040` | HELD | B040 build diverged from live. | 12-11 11:05 `6bcf6c5` | OPEN: merge into sz-next, then archive |
| `muse/sz-beat-B036-parity` | HELD | old B036 R2 snapshot, superseded by sz-next (B037+ landed there 2026-12-11 20:56). | 12-11 19:37 `20f0e19` | archive tag exists; branch delete pending Ravi (condition already met, not same commit as sz-next) |
| `section-zero/opening-1d` | CHATGPT ORIGINAL | ChatGPT/Codex's original build. Never push. | 12-10 22:23 `2b5818d` | source to read, never write |

Other branches (91): OTHER 90 · CHATGPT ORIGINAL 1. Build/tool branches hold video work, not context; what they mean for a beat is written in its beat file.

### Google Drive (EarthOne account)

- Hadosh Studio - Muse: `1Rmmhmf52K8arPaOz8aRWDGxQknj_nOzZ` — heavy files, renders, review clips
- Section Zero folder: `1H7WcTWvJmE_EzMvZiAQPz2TcbNFoERqa` — review-clips/, renders/, working/, hq/, Noema tarballs
- Noema HQ: Drive folder HQ-mailbox `1gxWo__E4zCYKfa-djfpjb_7plobOlHQx` — one create-only file per Ravi ↔ Noema message (ESC-HQ-MAILBOX-1255, L-806); legacy file `1Y5vRRoQM7WdBWpLSlboyd58L4EDOdVFV` = read-only archive; read both via hq/noema/pull_hq.sh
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
| 1 | Opening | B001–B008 | 8/8 | 91 | 8 | 0 | C3-MIGRATE-U01 (17:47) |
| 2 | 1D | B009–B020 | 12/12 | 92 | 12 | 0 | C3-MIGRATE-U02 (17:01) |
| 3 | 2D | B021–B035 | 15/15 | 92 | 15 | 0 | C3-MIGRATE-U03 (20:26) |
| 4 | 3D | B036–B048 | 13/13 | 99 | 13 | 0 | FILM-U04-PICTURE-B040-B042-R (20:17) |
| 5 | Computer · local space | B049–B051 | 3/3 | 100 | 3 | 0 | FILM-U05-B051-ORBIT (20:03) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 100 | 3 | 0 | FILM-U05-B052-SWING-ROOM (20:03) |
| 7 | Boatness | B055–B055 | 1/1 | 100 | 1 | 0 | ESC-ANCHOR-ABSENT-0900 (09:32) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 100 | 9 | 0 | FILM-U05-B056-SECOND-PRINT (20:26) |
| 9 | House tour | B065–B077 | 12/12 | 100 | 12 | 0 | LAYER-B067-3 (20:20) |
| 10 | Sphere | B078–B082c | 9/9 | 100 | 9 | 0 | UPDF-NARR-U08-1843 (18:49) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 100 | 1 | 0 | ATOM-B082D-PULSE (12:31) |
| 12 | Language space | B083–B094 | 17/17 | 100 | 17 | 0 | CAPTION-CPS-B0861-1843 (18:49) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 100 | 4 | 0 | LAYER-B094c-5 (11:42) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 100 | 6 | 0 | CTX-HAND-B094g>B094h (05:45) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 100 | 4 | 2 | REF-U12-RECOUNT-1913 (19:19) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 100 | 2 | 2 | C3-MIGRATE-U14 (17:47) |
| 17 | Prediction | B109–B109 | 1/1 | 100 | 1 | 0 | UPDF-U14-NARR-FWD2233-1213 (00:20) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-13 01:07 EST):

- 12-13 01:04 `5a419eb` Muse (Ravi): batch 01:04:57: 7 jobs (+219 -61 lines, 18 files)
- 12-13 01:02 `582e8c2` Muse (Ravi): batch 01:02:12: 2 jobs (+65 -41 lines, 26 files)
- 12-13 00:58 `01b28fc` Muse (Ravi): batch 00:58:56: 6 jobs (+1584 -133 lines, 31 files)
- 12-13 00:56 `dc3396c` Muse (Ravi): batch 00:56:08: 12 jobs (+512 -111 lines, 40 files)
- 12-13 00:52 `466f05b` Muse (Ravi): batch 00:52:28: 6 jobs (+433 -96 lines, 34 files)
- 12-13 00:50 `e229277` Muse (Ravi): batch 00:50:01: 9 jobs (+1461 -79 lines, 39 files)
- 12-13 00:46 `18fbbd6` Muse (Ravi): batch 00:46:41: 2 jobs (+116 -4 lines, 7 files)
- 12-13 00:44 `61d0b41` Muse (Ravi): batch 00:44:03: 1 jobs (+580 -40 lines, 19 files)
- 12-13 00:40 `df75c19` Muse (Ravi): batch 00:40:51: 3 jobs (+3250 -73 lines, 33 files)
- 12-13 00:38 `ae4c76f` Muse (Ravi): batch 00:38:03: 2 jobs (+625 -65 lines, 27 files)
- 12-13 00:35 `399545c` Muse (Ravi): batch 00:35:12: 3 jobs (+542 -77 lines, 47 files)
- 12-13 00:31 `a9060fb` Muse (Ravi): batch 00:31:56: 2 jobs (+692 -38 lines, 16 files)
- 12-13 00:28 `71e8e99` Muse (Ravi): batch 00:28:50: 4 jobs (+174 -23 lines, 16 files)
- 12-13 00:25 `c31f81f` Muse (Ravi): batch 00:25:32: 2 jobs (+2293 -2195 lines, 8 files)
- 12-13 00:22 `fc39e19` Muse (Ravi): batch 00:22:36: 6 jobs (+304 -63 lines, 26 files)
- 12-13 00:20 `77964c2` Muse (Ravi): batch 00:20:18: 10 jobs (+1644 -140 lines, 75 files)
- 12-13 00:16 `d2cc50d` Muse (Ravi): batch 00:16:38: 11 jobs (+1813 -91 lines, 45 files)
- 12-13 00:13 `25c015e` Muse (Ravi): batch 00:13:29: 7 jobs (+839 -161 lines, 36 files)
- 12-13 00:10 `3d7ddc3` Muse (Ravi): batch 00:10:33: 10 jobs (+2042 -53 lines, 37 files)
- 12-13 00:07 `68c21f8` Muse (Ravi): batch 00:07:33: 5 jobs (+127 -47 lines, 16 files)

Recently finished locally:

- 20:28 ESC-ALARM-DASH-FLAG-20261214-1744-3 (ALL, done-unreviewed)
- 20:27 ESC-ALARM-DASH-FLAG-20261214-1744-1 (ALL, done-unreviewed)
- 20:21 FILM-STAGING-CUE-RENDER-2000 (B052.1, done-unreviewed)
- 20:20 LAYER-B067-3 (B067, done-unreviewed)
- 20:19 TLDR-2012-1214 (ALL, done-unreviewed)
- 20:18 TLDR-1935-NOEMA-QUEUE (GEN, done-unreviewed)
- 20:18 GATE-INBOX-ID-TAIL-1947 (ALL, done-unreviewed)
- 20:18 GATE-REVIEWING-STAMP-2013 (ALL, done-unreviewed)
- 20:17 FILM-U04-PICTURE-B040-B042-R (B040-B042, done-unreviewed)
- 20:17 LAYER-B067-STUB-INFRAME-R (B067, done)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
