# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-12 02:07 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-12 02:07 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **124** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **4256** files — done 1263 · to review 167 · running 2 · pending 1007 · deferred 1132 · done-skip 1 · duplicate 65 · machine-checked 16 · skipped 201 · waiting-context 375 · waiting-hadi 27
- Ready to plan: **8 / 124** beats · average completeness 61.9%
- Noema findings folded in: 103 beat files have a `## NOEMA` section (raw, unreviewed)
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
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-12 02:02 `f036a1e` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-12 02:07 `6d18406` | this is the hub |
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
| 1 | Opening | B001–B008 | 8/8 | 49 | 0 | 49 | CTX-L-B001 (01:59) |
| 2 | 1D | B009–B020 | 12/12 | 43 | 0 | 50 | CTX-C-B016 (02:05) |
| 3 | 2D | B021–B035 | 15/15 | 47 | 0 | 90 | CTX-C-B022 (02:05) |
| 4 | 3D | B036–B048 | 13/13 | 99 | 7 | 41 | CTX-HAND-B047>B048-R (02:04) |
| 5 | Computer · local space | B049–B051 | 3/3 | 85 | 1 | 11 | ATOM-B050-2-X (02:01) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 70 | 0 | 20 | CTX-HAND-B054>B055 (01:53) |
| 7 | Boatness | B055–B055 | 1/1 | 67 | 0 | 3 | REVIEW-CTX-HAND-B055-B056 (01:57) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 58 | 0 | 35 | REVIEW-SKEL-FIX-B059 (04:36) |
| 9 | House tour | B065–B077 | 12/12 | 70 | 0 | 42 | TLDR-0200 (02:03) |
| 10 | Sphere | B078–B082c | 9/9 | 64 | 0 | 37 | RECIPE-HADI-B080 (01:46) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 62 | 0 | 3 | CTX-ASSET-B082d (01:43) |
| 12 | Language space | B083–B094 | 17/17 | 64 | 0 | 60 | SKEL-FIX-B086a-WORDS (01:43) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 69 | 0 | 16 | RECIPE-AUDIO-B094b (01:15) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 58 | 0 | 26 | RECIPE-AUDIO-B094j (01:17) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 55 | 0 | 13 | SKEL-FIX-B096 (02:02) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 43 | 0 | 19 | SKEL-FIX-B105 (00:47) |
| 17 | Prediction | B109–B109 | 1/1 | 38 | 0 | 3 | CTX-CLK-B051-B109 (01:40) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-12 02:07 EST):

- 12-12 02:07 `6d18406` Muse (Ravi): batch 02:07:01: 18 jobs (+3275 -2605 lines, 41 files)
- 12-12 02:04 `0fe079a` Muse (Ravi): batch 02:04:05: 7 jobs (+7472 -56 lines, 100 files)
- 12-12 02:02 `1163bbc` Muse (Ravi): batch 02:02:18: 21 jobs (+1087 -246 lines, 88 files)
- 12-12 01:52 `60b984a` Muse (Ravi): batch 01:51:58: 33 jobs (+3273 -443 lines, 157 files)
- 12-12 01:16 `e8fe988` Muse (Ravi): batch 01:15:57: 42 jobs (+1327 -150 lines, 90 files)
- 12-12 01:10 `99fbb52` Muse (Ravi): batch 01:09:58: 20 jobs (+700 -137 lines, 49 files)
- 12-12 01:07 `9bde2a9` Muse (Ravi): batch 01:06:59: 52 jobs (+1276 -127 lines, 107 files)
- 12-12 01:01 `322692d` Muse (Ravi): batch 01:00:56: 19 jobs (+807 -137 lines, 46 files)
- 12-12 00:57 `e2e94b6` Muse (Ravi): batch 00:57:57: 20 jobs (+1444 -1132 lines, 42 files)
- 12-12 00:55 `1fe80cb` Muse (Ravi): batch 00:54:59: 31 jobs (+769 -61 lines, 85 files)
- 12-12 00:51 `8c8f20c` Muse (Ravi): batch 00:51:55: 14 jobs (+749 -42 lines, 55 files)
- 12-12 00:49 `60f7ff8` Muse (Ravi): batch 00:49:04: 14 jobs (+697 -49 lines, 46 files)
- 12-12 00:46 `a733b41` Muse (Ravi): batch 00:45:58: 14 jobs (+974 -46 lines, 50 files)
- 12-12 00:43 `36506a6` Muse (Ravi): batch 00:43:01: 20 jobs (+1668 -311 lines, 80 files)
- 12-12 00:37 `209e3e7` Muse (Ravi): batch 00:37:33: 15 jobs (+582 -133 lines, 46 files)
- 12-12 00:34 `1b7fe19` Muse (Ravi): batch 00:34:37: 15 jobs (+2209 -604 lines, 422 files)
- 12-12 00:31 `82e31e9` Muse (Ravi): batch 00:31:42: 11 jobs (+734 -106 lines, 105 files)
- 12-12 00:28 `1763704` Muse (Ravi): batch 00:28:36: 28 jobs (+2043 -1105 lines, 75 files)
- 12-12 00:25 `2180607` Muse (Ravi): batch 00:25:31: 6 jobs (+305 -7 lines, 15 files)
- 12-12 00:22 `4729a24` Muse (Ravi): batch 00:22:34: 10 jobs (+414 -29 lines, 26 files)

Recently finished locally:

- 04:36 REVIEW-SKEL-FIX-B059 (B059, done)
- 02:06 PARITY-0200 (ALL, done-unreviewed)
- 02:05 CTX-C-B016 (B016, done)
- 02:05 CTX-C-B022 (B022, done)
- 02:04 CTX-HAND-B047>B048-R (B047>B048, done-unreviewed)
- 02:03 TLDR-0200 (B071-B072, done-unreviewed)
- 02:03 SKEL-CAP-FIX-B043-B045 (B043-B045, done-unreviewed)
- 02:03 CTX-B026-CLOCKFIX (B026, done-unreviewed)
- 02:00 ATOM-B056-1 (B056, done-unreviewed)
- 02:00 FIX-OVERWRITE-0151 (none, done-unreviewed)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
