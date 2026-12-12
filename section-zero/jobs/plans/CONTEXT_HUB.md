# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-11 20:36 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-11 20:35 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **124** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **3442** files — done 368 · to review 28 · running 1 · pending 1329 · deferred 1132
- Ready to plan: **5 / 124** beats · average completeness 23.2%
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
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-11 19:37 `20f0e19` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-11 20:32 `660d33f` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-11 20:06 `b5791ce` | reads hub; no context of its own |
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
| 1 | Opening | B001–B008 | 8/8 | 15 | 0 | 11 | LAYERED-A-RECIPE (20:12) |
| 2 | 1D | B009–B020 | 12/12 | 10 | 0 | 10 | REVIEW-N-N-232 (19:56) |
| 3 | 2D | B021–B035 | 15/15 | 19 | 0 | 65 | REVIEW-N-N-252 (20:04) |
| 4 | 3D | B036–B048 | 13/13 | 74 | 5 | 152 | LAYERED-BC-JOBS (20:22) |
| 5 | Computer · local space | B049–B051 | 3/3 | 48 | 0 | 19 | REVIEW-N-N-310 (20:13) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 11 | 0 | 3 | REVIEW-N-N-195 (19:47) |
| 7 | Boatness | B055–B055 | 1/1 | 11 | 0 | 0 | REVIEW-N-N-198 (19:48) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 11 | 0 | 2 | REVIEW-N-N-207 (19:51) |
| 9 | House tour | B065–B077 | 12/12 | 22 | 0 | 16 | REVIEW-N-N-274 (20:10) |
| 10 | Sphere | B078–B082c | 9/9 | 23 | 0 | 4 | REVIEW-N-N-277 (20:11) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 11 | 0 | 1 | CTX-CPT-B081-B085 (19:44) |
| 12 | Language space | B083–B094 | 17/17 | 15 | 0 | 19 | REVIEW-N-N-289 (20:12) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 11 | 0 | 0 | REVIEW-CTX-CPT-B091-B095-RW (19:07) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 11 | 0 | 0 | REVIEW-CTX-CPT-B091-B095-RW (19:07) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 17 | 0 | 0 | REVIEW-N-N-292 (20:12) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 28 | 0 | 1 | REVIEW-N-N-304 (20:13) |
| 17 | Prediction | B109–B109 | 1/1 | 33 | 0 | 0 | LAYERED-BC-JOBS (20:22) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-11 20:35 EST):

- 12-11 20:32 `660d33f` ravi: BRANCHES-2025 execute/done-unreviewed: playbooks PLAN/OBSERVE/REVIEW/CONDENSED: commit tar
- 12-11 20:31 `91ec4c8` Muse (Ravi): SWEEP-2031 sync/done: push 3 drifted text files (+36 -2 lines AGENTS.md AGENTS.md HQ.json)
- 12-11 20:30 `3687acb` Muse (Ravi): SWEEP-2030 sync/done: push 1 drifted text files (+1 -1 lines COMPLETENESS.json)
- 12-11 20:27 `9e7385f` ravi: LAYERED-BRANCH-NEXT plan/done-unreviewed: sz-skeleton -> sz-next in 574 job/doc files (Had
- 12-11 20:24 `94dfcb1` ravi: LAYERED-RAIL plan/done-unreviewed: atomic rail: rail_scan.py, 59 PLAN-ATOM (38 waiting-con
- 12-11 20:23 `00d4f3c` ravi: LANE-D-REDO plan/done-unreviewed: LANE-D redo: 72 ineffective jobs -> 64 new pending redo 
- 12-11 20:18 `cf5a1a6` Muse (Ravi): SWEEP-2018 sync/done: push 1 drifted text files (+28 -0 lines HQ.json)
- 12-11 20:17 `7d3419f` Muse (Ravi): SWEEP-2017 sync/done: push 2 drifted text files (+2 -1 lines AGENTS.md AGENTS.md)
- 12-11 20:16 `20a1b89` ravi: REVIEW-N-N-298 verify/done: review N-298: 0 ok / 0 wrong, effective no — beat B101 cut fro
- 12-11 20:15 `6ff08a6` Muse (Ravi): SWEEP-2015 sync/done: push 1 drifted text files (+1 -1 lines COMPLETENESS.json)
- 12-11 20:15 `e5f5475` ravi: REVIEW-N-N-301 verify/done: review N-301: 0 ok / 0 wrong, effective no — B104 cut, no beat
- 12-11 20:15 `f60a366` ravi: REVIEW-N-N-304 verify/done: review N-304: 0 ok / 0 wrong, effective no — no N-304 claim bu
- 12-11 20:14 `a144a02` ravi: LAYERED-BC-JOBS plan/done-unreviewed: SKEL 85 + LAYER 425 + ATOM 59 job files, QUEUE_TIERS
- 12-11 20:14 `661c222` ravi: REVIEW-N-N-307 verify/done: review N-307: 0 ok / 0 wrong, effective no — beat B110 does no
- 12-11 20:14 `8e4f1e2` ravi: REVIEW-N-N-310 verify/done: review N-310: 0 ok / 0 wrong, effective no — no N-310 claim bu
- 12-11 20:12 `c79d26c` ravi: REVIEW-N-N-295 verify/done: review N-295: 0 ok / 0 wrong, effective no — B098 does not exi
- 12-11 20:12 `d44127e` ravi: SKEL-B040-BATCH execute/pending: execute/blocked: muse/sz-skeleton does not exist and no b
- 12-11 20:12 `2529cef` ravi: REVIEW-N-N-292 verify/done: review N-292: 0 ok / 0 wrong, effective no — no N-292 claim bu
- 12-11 20:12 `2b16bbe` ravi: REVIEW-N-N-289 verify/done: review N-289: 0 ok / 0 wrong, effective no (+55 -2 lines 2503.
- 12-11 20:12 `fcc50d2` ravi: REVIEW-N-N-283 verify/done: review N-283: 0 ok / 0 wrong, effective no — no N-283 claim bu

Recently finished locally:

- 20:31 BRANCHES-2025 (ALL-BRANCH, done-unreviewed)
- 20:30 LAYERED-BRANCH-NEXT (ALL-BRANCH, done-unreviewed)
- 20:27 LAYERED-RAIL (ALL-RAIL, done-unreviewed)
- 20:23 LANE-D-REDO (ALL-REDO, done-unreviewed)
- 20:22 LAYERED-BC-JOBS (B040-B109, done-unreviewed)
- 20:15 REVIEW-N-N-298 (B101, done)
- 20:14 REVIEW-N-N-301 (B104, done)
- 20:13 REVIEW-N-N-304 (B107, done)
- 20:13 REVIEW-N-N-307 (B110, done)
- 20:13 REVIEW-N-N-310 (B050, done)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
