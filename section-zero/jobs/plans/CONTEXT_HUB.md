# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-11 21:07 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-11 21:05 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **124** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **3465** files — done 380 · to review 101 · running 9 · pending 1259 · deferred 1132
- Ready to plan: **5 / 124** beats · average completeness 30.1%
- Noema findings folded in: 103 beat files have a `## NOEMA` section (raw, unreviewed)
- Still open: Noema job docs shared on `muse/sz-noema-ctx` (740 files, N-SHARE 19:29) — OPEN: integrate into sz-jobs; B035 pulse change in tag `archive/muse-sz-noema-earlier-b031-035`; text files only on muse/sz-noema-ctx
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
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-11 20:56 `1810eb1` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-11 21:05 `0fa7fe5` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-11 20:49 `4e6f5fa` | reads hub; no context of its own |
| `muse/sz-noema-ctx` | HELD | Noema 740 shared job docs + patches (N-SHARE 19:29, n-099). | 12-11 19:29 `4be13cd` | OPEN: integrate jobs/noema-ravi-fix/ (740 files) into sz-jobs via job 2662, then archive · last check: 740 text files only here (e.g. JOB-B011-015.md, JOB-B016-020.md, JOB-B021-025.md), 30 older copies of files sz-jobs has |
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
| 1 | Opening | B001–B008 | 8/8 | 30 | 0 | 21 | CTX-C-B006 (21:00) |
| 2 | 1D | B009–B020 | 12/12 | 21 | 0 | 55 | CTX-C-B016 (21:02) |
| 3 | 2D | B021–B035 | 15/15 | 25 | 0 | 130 | CTX-C-B028 (21:07) |
| 4 | 3D | B036–B048 | 13/13 | 74 | 5 | 151 | CTX-H-B036-R (21:09) |
| 5 | Computer · local space | B049–B051 | 3/3 | 48 | 0 | 19 | REVIEW-N-N-310 (20:13) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 37 | 0 | 3 | CTX-C-B052 (21:05) |
| 7 | Boatness | B055–B055 | 1/1 | 44 | 0 | 0 | CTX-C-B055 (21:06) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 30 | 0 | 40 | CTX-C-B058 (21:09) |
| 9 | House tour | B065–B077 | 12/12 | 27 | 0 | 35 | CTX-C-B077 (21:06) |
| 10 | Sphere | B078–B082c | 9/9 | 26 | 0 | 8 | CTX-H-later-R0201-R (21:06) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 11 | 0 | 1 | CTX-CPT-B081-B085 (19:44) |
| 12 | Language space | B083–B094 | 17/17 | 18 | 0 | 23 | CTX-W-B093 (20:52) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 25 | 0 | 9 | CTX-W-B094c (20:52) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 17 | 0 | 9 | CTX-W-B094i (20:52) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 19 | 0 | 2 | CTX-W-B099 (20:50) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 28 | 0 | 1 | REVIEW-N-N-304 (20:13) |
| 17 | Prediction | B109–B109 | 1/1 | 33 | 0 | 0 | LAYERED-BC-JOBS (20:22) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-11 21:05 EST):

- 12-11 21:05 `0fa7fe5` ravi: CTX-C-B030 observe/done-unreviewed: C B030 cut events 186.6-192.3 ellipse 189.0 purple gui
- 12-11 21:05 `304a726` ravi: CTX-C-B028 observe/done-unreviewed: B028 cut frames: EVENTS 170.0-176.5 canoe+kayak fade-i
- 12-11 21:05 `922317b` ravi: CTX-C-B033 observe/done-unreviewed: C B033 cut frames: flash/inset/search-pause EVENTS (+4
- 12-11 21:05 `0d4bfda` ravi: CTX-C-B032 observe/done-unreviewed: cut frames B032 alike/opposite confirmed boundary 208.
- 12-11 21:04 `edc8178` ravi: CTX-C-B024 observe/done-unreviewed: C B024 cut frames: clock 144.99-149.78, events, neighb
- 12-11 21:04 `a53095a` ravi: CTX-C-B026 observe/done-unreviewed: C B026: cut events 8 rows, arrows in pause, PROPOSED A
- 12-11 21:03 `6f093d2` Muse (Ravi): SWEEP-2103 sync/done: push 2 drifted text files (+233 -0 lines rolling.py scale.py)
- 12-11 21:03 `9e9baea` ravi: CTX-C-B022 observe/done-unreviewed: C B022 cut frames 133.5-143: 8 events, sign conflict c
- 12-11 21:03 `e826b11` ravi: CTX-C-B016 observe/done-unreviewed: C cut frames B016: #37-39 confirmed 81.5-88.0, EVENTS 
- 12-11 21:02 `02ff413` Muse (Ravi): SWEEP-2102 sync/done: push 1 drifted text files (+2 -1 lines HQ.json)
- 12-11 21:01 `464228e` Muse (Ravi): SWEEP-2101 sync/done: push 2 drifted text files (+2 -0 lines AGENTS.md AGENTS.md)
- 12-11 21:01 `269859e` ravi: CTX-C-B015 observe/done-unreviewed: C B015: cut frames 68-85.5 EVENTS+PICTURE, ruler-fold 
- 12-11 21:01 `0d268b1` ravi: CTX-C-B013 observe/done-unreviewed: C B013 cut frames: rule 0-4->0-8 before boats, canoe p
- 12-11 21:01 `dd62900` ravi: CTX-C-B014 observe/done-unreviewed: cut frames B014: EVENTS 9 + PICTURE 5 + PROPOSED ghost
- 12-11 21:01 `8ad0027` ravi: MANIFESTO-2100 execute/done-unreviewed: hourly manifesto (+57 -0 lines 20261211-21.md 5123
- 12-11 21:01 `bc5ed0e` ravi: CTX-C-B009 observe/done-unreviewed: C cut frames B009: 10 events confirmed +0.9s offset, r
- 12-11 21:00 `15f609e` ravi: CTX-C-B012 observe/done-unreviewed: C B012 cut frames: EVENTS/CLOCK, pulse missing, silent
- 12-11 20:59 `ee4fbe3` Muse (Ravi): SWEEP-2059 sync/done: push 1 drifted text files (+348 -382 lines COMPLETENESS.json)
- 12-11 20:59 `7e13a80` ravi: CTX-C-B011 observe/done-unreviewed: C cut frames B011: EVENTS 6 rows, OBS25 confirmed, clo
- 12-11 20:59 `602f4bf` ravi: CTX-C-B010 observe/done-unreviewed: C B010 cut frames: lookup circled-4+yacht select confi

Recently finished locally:

- 21:09 CTX-C-B058 (B058, done-unreviewed)
- 21:09 CTX-H-B036-R (B036, done-unreviewed)
- 21:08 CTX-C-B063 (B063, done-unreviewed)
- 21:08 CONVERGE-2105 (ALL, done-unreviewed)
- 21:07 CTX-C-B028 (B028, done-unreviewed)
- 21:07 CTX-C-B060 (B060, done-unreviewed)
- 21:06 CTX-C-B026 (B026, done-unreviewed)
- 21:06 CTX-C-B030 (B030, done-unreviewed)
- 21:06 CTX-C-B055 (B055, done-unreviewed)
- 21:05 CTX-C-B033 (B033, done-unreviewed)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
