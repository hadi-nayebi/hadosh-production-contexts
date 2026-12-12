# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-12 03:28 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-12 03:07 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **124** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **4315** files — done 1402 · to review 222 · claimed 3 · pending 889 · deferred 1133 · blocked 1 · done-skip 1 · duplicate 66 · ineffective 1 · machine-checked 16 · review-failed 1 · reviewed-ineffective 1 · skipped 205 · waiting-context 347 · waiting-hadi 27
- Ready to plan: **19 / 124** beats · average completeness 63.4%
- Noema findings folded in: 106 beat files have a `## NOEMA` section (raw, unreviewed)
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
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-12 02:32 `349a459` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-12 02:33 `44cf553` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-12 01:13 `937710b` | reads hub; no context of its own |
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
| 1 | Opening | B001–B008 | 8/8 | 50 | 0 | 49 | UNIT-NARR-U01 (03:27) |
| 2 | 1D | B009–B020 | 12/12 | 44 | 0 | 50 | CTX-P-B019 (03:19) |
| 3 | 2D | B021–B035 | 15/15 | 48 | 0 | 90 | LEARN-0320 (03:21) |
| 4 | 3D | B036–B048 | 13/13 | 99 | 12 | 1 | TLDR-0227-R (03:29) |
| 5 | Computer · local space | B049–B051 | 3/3 | 85 | 2 | 4 | ATOM-B050-2-FIXGRADE (03:26) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 70 | 0 | 20 | CTX-C-B052 (02:20) |
| 7 | Boatness | B055–B055 | 1/1 | 67 | 0 | 3 | CTX-CLK-B055 (02:12) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 62 | 1 | 30 | REVIEW-SKEL-FIX-B059 (04:36) |
| 9 | House tour | B065–B077 | 12/12 | 75 | 3 | 36 | N-274-R (03:24) |
| 10 | Sphere | B078–B082c | 9/9 | 64 | 0 | 39 | CTX-GAP-B080-space (03:25) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 62 | 0 | 3 | CTX-GAP-B082d-space (03:17) |
| 12 | Language space | B083–B094 | 17/17 | 65 | 1 | 54 | N-283-R (03:24) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 69 | 0 | 14 | CTX-GAP-B094a-space (03:17) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 58 | 0 | 28 | CTX-C-B094h (03:16) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 55 | 0 | 12 | CTX-C-B102 (03:18) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 49 | 0 | 18 | CTX-GAP-B105-camera (03:23) |
| 17 | Prediction | B109–B109 | 1/1 | 50 | 0 | 3 | SKEL-CAP-CLOCK-B046-PLUS (03:24) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-12 03:07 EST):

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
- 12-12 02:19 `21b4c2a` Muse (Ravi): batch 02:19:06: 23 jobs (+462 -25 lines, 44 files)
- 12-12 02:16 `424072d` Muse (Ravi): batch 02:16:04: 17 jobs (+292 -53 lines, 30 files)
- 12-12 02:13 `8e07cfb` Muse (Ravi): batch 02:13:08: 51 jobs (+780 -51 lines, 85 files)
- 12-12 02:10 `7decc94` Muse (Ravi): batch 02:10:11: 11 jobs (+6379 -1344 lines, 622 files)
- 12-12 02:07 `6d18406` Muse (Ravi): batch 02:07:01: 18 jobs (+3275 -2605 lines, 41 files)
- 12-12 02:04 `0fe079a` Muse (Ravi): batch 02:04:05: 7 jobs (+7472 -56 lines, 100 files)
- 12-12 02:02 `1163bbc` Muse (Ravi): batch 02:02:18: 21 jobs (+1087 -246 lines, 88 files)
- 12-12 01:52 `60b984a` Muse (Ravi): batch 01:51:58: 33 jobs (+3273 -443 lines, 157 files)
- 12-12 01:16 `e8fe988` Muse (Ravi): batch 01:15:57: 42 jobs (+1327 -150 lines, 90 files)

Recently finished locally:

- 07:48 CTX-SCORER-CLOSED (ALL, done-unreviewed)
- 04:36 REVIEW-SKEL-FIX-B059 (B059, done)
- 03:29 TLDR-0227-R (B041, done-unreviewed)
- 03:27 UNIT-NARR-U01 (B001, done-unreviewed)
- 03:26 ATOM-B059-1-V (B059, done)
- 03:25 CTX-GAP-B079-space (B079, done)
- 03:25 CTX-GAP-B080-space (B080, done)
- 03:24 N-271-R (B074, done)
- 03:24 N-274-R (B077, done)
- 03:24 N-277-R (B080, done)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
