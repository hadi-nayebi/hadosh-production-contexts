# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-11 21:37 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-11 21:35 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **124** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **3591** files — done 384 · to review 290 · running 0 · pending 1201 · deferred 1132
- Ready to plan: **5 / 124** beats · average completeness 36.1%
- Noema findings folded in: 101 beat files have a `## NOEMA` section (raw, unreviewed)
- Still open: Noema job docs shared on `muse/sz-noema-ctx` (836 text files only there, N-SHARE 19:29, head 8c45088 21:14) — OPEN: integrate into sz-jobs; B035 pulse change in tag `archive/muse-sz-noema-earlier-b031-035`; text files only on muse/sz-noema-ctx
- Video edits never happen here: EXECUTE jobs work on `muse/sz-next`; only Ravi fast-forwards `muse/section-zero-polish` (live).

## Branch model

BRANCHES-2025 (Hadi 2026-12-11 20:24: no random branches). Three long-lived Section Zero branches, nothing else:

| Branch | Role | Who writes |
|---|---|---|
| `muse/section-zero-polish` | LIVE film (linked in the video description, feeds the Pages player) | Ravi only, fast-forward from `muse/sz-next` after phone + ear check |
| `muse/sz-next` | Staging for ALL video work: parity, skeletons, atoms, assets, player | EXECUTE jobs, one at a time per file, serialized commits |
| `muse/sz-jobs` | Context + job files (this hub) | every job, through the single pusher |

Plus `muse/sz-dashboard` (Dashboard Space mirror, Dashboard chat only). Rules: never create a per-beat, per-fix or per-lane branch; old branches are kept as tags `archive/<branch-with-dashes>` and deleted. Held for now: `muse/sz-beat-B040` (merge into sz-next), `muse/sz-noema-ctx` (integration job 2662), `muse/sz-beat-B036-parity` (same commit as sz-next; delete once B037 lands on sz-next).

Jump: [Where everything lives](#where-everything-lives) · [Lanes](#lanes) · [Story spine](#story-spine) · [ARC steps](#per-arc-step) · [Recent](#recent) · [Cross-project](#cross-project)

## Where everything lives

### GitHub branches (repo hadosh-production-contexts)

| branch | kind | holds | last commit | context merged into sz-jobs? |
|---|---|---|---|---|
| `muse/section-zero-polish` | LIVE | the film: player + scene JSON + assets, linked in the video description. Ravi fast-forwards it from sz-next after phone + ear check. | 12-11 11:02 `cc698c6` | n/a (video, not context) |
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-11 21:17 `fa19b6f` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-11 21:35 `8573a28` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-11 21:29 `6e83e46` | reads hub; no context of its own |
| `muse/sz-noema-ctx` | HELD | Noema shared job docs + patches (N-SHARE 19:29, n-099; grew to 8c45088 21:14). | 12-11 21:14 `8c45088` | OPEN: integrate jobs/noema-ravi-fix/ into sz-jobs via job 2662, then archive · last check: 836 text files only here (e.g. JOB-B011-015.md, JOB-B016-020.md, JOB-B021-025.md), 349 older copies of files sz-jobs has |
| `muse/sz-beat-B040` | HELD | B040 build diverged from live. | 12-11 11:05 `6bcf6c5` | OPEN: merge into sz-next, then archive |
| `muse/sz-beat-B036-parity` | HELD | same commit as sz-next (B036 R2). | 12-11 19:37 `20f0e19` | delete once B037 lands on sz-next (tag archive/muse-sz-beat-B036-parity exists) |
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
| 1 | Opening | B001–B008 | 8/8 | 41 | 0 | 24 | CTX-CLK-B001 (21:38) |
| 2 | 1D | B009–B020 | 12/12 | 34 | 0 | 71 | CTX-ASSET-B016 (21:37) |
| 3 | 2D | B021–B035 | 15/15 | 37 | 0 | 131 | CTX-ASSET-B033 (21:38) |
| 4 | 3D | B036–B048 | 13/13 | 76 | 5 | 150 | EXEC-B038-PARITY (21:40) |
| 5 | Computer · local space | B049–B051 | 3/3 | 52 | 0 | 21 | CTX-ASSET-B051 (21:36) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 44 | 0 | 3 | CTX-ASSET-B054 (21:36) |
| 7 | Boatness | B055–B055 | 1/1 | 44 | 0 | 0 | SKEL-B055 (21:18) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 32 | 0 | 40 | CTX-ASSET-B057 (21:38) |
| 9 | House tour | B065–B077 | 12/12 | 31 | 0 | 66 | SKEL-B077 (21:18) |
| 10 | Sphere | B078–B082c | 9/9 | 31 | 0 | 16 | SKEL-B082c (21:18) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 11 | 0 | 1 | SKEL-B082d (21:18) |
| 12 | Language space | B083–B094 | 17/17 | 22 | 0 | 32 | SKEL-B094 (21:18) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 31 | 0 | 22 | SKEL-B094d (21:18) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 19 | 0 | 21 | SKEL-B094j (21:18) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 20 | 0 | 5 | SKEL-B102 (21:18) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 33 | 0 | 8 | CTX-C-B108 (21:19) |
| 17 | Prediction | B109–B109 | 1/1 | 33 | 0 | 0 | SKEL-B109 (21:18) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-11 21:35 EST):

- 12-11 21:35 `4ae2486` ravi: CTX-ASSET-B005 observe/done-unreviewed: ASSET B005 inventory 9 rows no-missing PROPOSED AR
- 12-11 21:35 `77a4a41` ravi: CTX-ASSET-B010 observe/done-unreviewed: ASSET B010 inventory: lookup counter/trace/selecte
- 12-11 21:35 `97e2fbd` ravi: CTX-ASSET-B006 observe/done-unreviewed: ASSET B006: 8 asset rows voice/score/crt-fork-choi
- 12-11 21:35 `9c7eb7c` ravi: CTX-ASSET-B003 observe/done-unreviewed: ASSET B003 asset inventory count/arrow/english/crt
- 12-11 21:35 `c66914a` ravi: CTX-ASSET-B004 observe/done-unreviewed: ASSET B004 inventory: voice/card/pencil atlases/sh
- 12-11 21:35 `6977a82` ravi: CTX-ASSET-B038 observe/done-unreviewed: ASSET B038: 14-row inventory cut->glaze/live/MISSI
- 12-11 21:35 `c638c48` ravi: CTX-ASSET-B002 observe/done-unreviewed: ASSET B002 inventory: 10 sourced rows, open_q0+2 c
- 12-11 21:35 `5056fc4` ravi: CTX-AUD-B035 observe/done-unreviewed: AUD B035 cut voice 225.48-237.07 5 segments gaps inc
- 12-11 21:35 `7bdb0a8` ravi: CTX-ASSET-B039 observe/done-unreviewed: ASSET B039 inventory: 11 chips present, carried sp
- 12-11 21:35 `81fe7c3` ravi: CTX-P-B022 observe/done-unreviewed: P B022 our frames 131.5-139.0 vs cut: ends at question
- 12-11 21:35 `ea327e8` ravi: CTX-AUD-B025 observe/done-unreviewed: AUD B025 cut speech 150.89-158.08 measured -35/-40dB
- 12-11 21:35 `4c56b50` ravi: CTX-ASSET-B040 observe/done-unreviewed: ASSET B040 inventory: 6 measured rows, duplicates 
- 12-11 21:35 `70010a4` ravi: CTX-AUD-B031 observe/done-unreviewed: AUD B031 voice 193.87-195.46 gaps 1.54/1.48 (+43 -16
- 12-11 21:35 `c03b5fc` ravi: CTX-AUD-B049 observe/done-unreviewed: AUD B049 audio table: take voice/49.wav @307.94 onse
- 12-11 21:35 `cd53d0f` ravi: CTX-AUD-B050 observe/done-unreviewed: AUD B050 audio/pulse table: speech 317.91-323.49 pau
- 12-11 21:35 `e50e797` ravi: CTX-AUD-B027 observe/done-unreviewed: AUD B027 cut speech 172.12-174.03 gaps 0.48/0.44 6.3
- 12-11 21:35 `c804e6c` ravi: CTX-AUD-B029 observe/done-unreviewed: AUD B029 cut voice 177.17-185.21 segments pace pacin
- 12-11 21:35 `1118293` ravi: CTX-P-B035 observe/done-unreviewed: P B035 render blocked, cut sheet + live JSON rows (+79
- 12-11 21:35 `2d79405` ravi: CTX-AUD-B023 observe/done-unreviewed: AUD B023 cut scan -35dB speech 137.33-143.78 gaps 1.
- 12-11 21:35 `0bc9178` ravi: CTX-AUD-B020 observe/done-unreviewed: AUD B020: voice 112.78-119.38 pause 0.76 gaps 0.94/2

Recently finished locally:

- 21:40 EXEC-B038-PARITY (B038, done-unreviewed)
- 21:38 CTX-ASSET-B033 (B033, done-unreviewed)
- 21:38 CTX-ASSET-B057 (B057, done-unreviewed)
- 21:38 CTX-CLK-B001 (B001, done-unreviewed)
- 21:37 CTX-ASSET-B016 (B016, done)
- 21:37 CTX-ASSET-B056 (B056, done)
- 21:37 VERIFY-SKEL-b040-045 (SKEL-b040-045, done-unreviewed)
- 21:37 VERIFY-SKEL-b051-055 (SKEL-b051-055, done-unreviewed)
- 21:36 CTX-ASSET-B028 (B028, done-unreviewed)
- 21:36 CTX-ASSET-B030 (B030, done-unreviewed)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
