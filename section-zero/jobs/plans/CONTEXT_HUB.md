# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-12 10:06 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-12 10:06 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **125** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **4851** files — done 2143 · to review 119 · claimed 1 · pending 737 · deferred 1133 · blocked 7 · blocked-asset 2 · blocked-design 1 · done-skip 1 · duplicate 87 · ineffective 1 · machine-checked 16 · needs-target 20 · no-change 1 · pending-redo 1 · review-failed 62 · reviewed-ineffective 2 · reviewed-ineffective (redo row 6485 CTX-STYLE-ORPHAN-AUDIT-B056-B080-R) 1 · skipped 205 · waiting-context 283 · waiting-hadi 27 · withdrawn 1
- Ready to plan: **53 / 125** beats · average completeness 77.1%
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
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-12 10:06 `3491a81` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-12 09:40 `b3cbf6a` | reads hub; no context of its own |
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
| 4 | 3D | B036–B048 | 13/13 | 99 | 12 | 5 | GAPCLOSE-B043-B044-0413 (09:46) |
| 5 | Computer · local space | B049–B051 | 3/3 | 100 | 3 | 0 | GAPCLOSE-B051-1000 (10:03) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 100 | 3 | 0 | GAPCLOSE-B053-1000 (10:03) |
| 7 | Boatness | B055–B055 | 1/1 | 100 | 1 | 0 | GAPCLOSE-B055-0855 (09:59) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 98 | 8 | 2 | MANIFESTO-1000 (10:10) |
| 9 | House tour | B065–B077 | 12/12 | 99 | 7 | 50 | CONVERGE-1005 (10:08) |
| 10 | Sphere | B078–B082c | 9/9 | 83 | 3 | 19 | CTX-ASSET-B079a (10:06) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 100 | 1 | 0 | GAPCLOSE-B082d-0915 (09:18) |
| 12 | Language space | B083–B094 | 17/17 | 82 | 8 | 42 | GAPCLOSE-B083-0905 (10:03) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 88 | 2 | 25 | GAPCLOSE-B094a-PACE-0920 (09:22) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 90 | 4 | 8 | GAPCLOSE-B094f-0830 (09:48) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 74 | 1 | 35 | CTX-STYLE-B097-B105-R (08:05) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 72 | 0 | 32 | CTX-STYLE-B097-B105-R (08:05) |
| 17 | Prediction | B109–B109 | 1/1 | 75 | 0 | 4 | CTX-C-B109 (09:38) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-12 10:06 EST):

- 12-12 10:06 `3491a81` Muse (Ravi): batch 10:06:42: 5 jobs (+181 -46 lines, 16 files)
- 12-12 10:03 `1c5bb93` Muse (Ravi): batch 10:03:54: 5 jobs (+251 -168 lines, 13 files)
- 12-12 10:01 `7dbe4dd` Muse (Ravi): batch 10:01:02: 4 jobs (+276 -157 lines, 65 files)
- 12-12 09:57 `65f1cea` Muse (Ravi): batch 09:57:44: 3 jobs (+178 -23 lines, 14 files)
- 12-12 09:54 `aa9a1a4` Muse (Ravi): batch 09:54:52: 6 jobs (+182 -46 lines, 17 files)
- 12-12 09:51 `35338d9` Muse (Ravi): batch 09:51:42: 3 jobs (+63 -8 lines, 9 files)
- 12-12 09:49 `51fe509` Muse (Ravi): batch 09:49:01: 21 jobs (+875 -263 lines, 63 files)
- 12-12 09:46 `3eb5f09` Muse (Ravi): batch 09:46:09: 2 jobs (+446 -88 lines, 19 files)
- 12-12 09:42 `0ee09ed` Muse (Ravi): batch 09:42:43: 3 jobs (+323 -136 lines, 99 files)
- 12-12 09:39 `ab6bb19` Muse (Ravi): batch 09:39:52: 6 jobs (+247 -96 lines, 16 files)
- 12-12 09:36 `20f5d19` Muse (Ravi): batch 09:36:41: 4 jobs (+187 -27 lines, 13 files)
- 12-12 09:33 `83d8146` Muse (Ravi): batch 09:33:53: 7 jobs (+340 -141 lines, 22 files)
- 12-12 09:27 `da3d582` Muse (Ravi): batch 09:27:40: 5 jobs (+342 -202 lines, 11 files)
- 12-12 09:24 `b1bdf6a` Muse (Ravi): batch 09:24:53: 9 jobs (+739 -138 lines, 95 files)
- 12-12 09:18 `4b04c8f` Muse (Ravi): batch 09:18:45: 11 jobs (+530 -93 lines, 41 files)
- 12-12 09:16 `ce1ae30` Muse (Ravi): batch 09:16:04: 2 jobs (+443 -143 lines, 30 files)
- 12-12 09:12 `8b58d19` Muse (Ravi): batch 09:12:40: 5 jobs (+171 -55 lines, 11 files)
- 12-12 09:09 `b3d0125` Muse (Ravi): batch 09:09:56: 4 jobs (+227 -106 lines, 16 files)
- 12-12 09:06 `57a95b1` Muse (Ravi): batch 09:06:53: 8 jobs (+413 -133 lines, 24 files)
- 12-12 09:03 `588ba19` Muse (Ravi): batch 09:03:41: 4 jobs (+285 -109 lines, 14 files)

Recently finished locally:

- 08:25 FIX-B061-LIVE-CLOSURE-SELFCITE (, done)
- 08:10 FIX-STALE-CITES-B094h-B092b-B102 (, done)
- 08:09 CTX-STYLE-ORPHAN-AUDIT-B082d-B094g (, done)
- 08:05 CTX-STYLE-B097-B105-R (B097-B105, done)
- 07:59 REVIEW-B068-GAPCLOSE-0645 (, done)
- 10:10 MANIFESTO-1000 (B061, done-unreviewed)
- 10:08 CONVERGE-1005 (B067, done-unreviewed)
- 10:05 CTX-ASSET-B077 (B077, done-unreviewed)
- 10:05 CTX-ASSET-B079 (B079, done-unreviewed)
- 10:05 CTX-ASSET-B078 (B078, done-unreviewed)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
