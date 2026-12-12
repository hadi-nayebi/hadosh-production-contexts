# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-11 23:06 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-11 23:06 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **124** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **3735** files — done 539 · to review 296 · pending 1167 · deferred 1132 · duplicate 10 · machine-checked 16 · skipped 200 · waiting-context 374 · waiting-hadi 1
- Ready to plan: **8 / 124** beats · average completeness 39.2%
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

Plus `muse/sz-dashboard` (Dashboard Space mirror, Dashboard chat only). Rules: never create a per-beat, per-fix or per-lane branch; old branches are kept as tags `archive/<branch-with-dashes>` and deleted. Held for now: `muse/sz-beat-B040` (merge into sz-next), `muse/sz-noema-ctx` (integration job 2662), `muse/sz-beat-B036-parity` (same commit as sz-next; delete once B037 lands on sz-next).

Jump: [Where everything lives](#where-everything-lives) · [Lanes](#lanes) · [Story spine](#story-spine) · [ARC steps](#per-arc-step) · [Recent](#recent) · [Cross-project](#cross-project)

## Where everything lives

### GitHub branches (repo hadosh-production-contexts)

| branch | kind | holds | last commit | context merged into sz-jobs? |
|---|---|---|---|---|
| `muse/section-zero-polish` | LIVE | the film: player + scene JSON + assets, linked in the video description. Ravi fast-forwards it from sz-next after phone + ear check. | 12-11 11:02 `cc698c6` | n/a (video, not context) |
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-11 23:06 `2cb34ad` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-11 23:04 `ad78372` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-11 22:44 `28e1212` | reads hub; no context of its own |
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
| 1 | Opening | B001–B008 | 8/8 | 41 | 0 | 24 | TX-B006 (22:31) |
| 2 | 1D | B009–B020 | 12/12 | 34 | 0 | 73 | STD-B015 (22:39) |
| 3 | 2D | B021–B035 | 15/15 | 41 | 0 | 126 | ALT-ADD-B024 (22:42) |
| 4 | 3D | B036–B048 | 13/13 | 90 | 8 | 155 | CTX-ASSET-B042 (23:08) |
| 5 | Computer · local space | B049–B051 | 3/3 | 67 | 0 | 21 | SKEL-FIX-B051 (23:05) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 48 | 0 | 3 | SKEL-FIX-B053 (23:06) |
| 7 | Boatness | B055–B055 | 1/1 | 44 | 0 | 0 | ALT-ADD-B055 (22:48) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 32 | 0 | 40 | ALT-ADD-B056 (23:00) |
| 9 | House tour | B065–B077 | 12/12 | 31 | 0 | 66 | ALT-ADD-B068 (22:47) |
| 10 | Sphere | B078–B082c | 9/9 | 31 | 0 | 16 | ALT-ADD-B082b (22:51) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 11 | 0 | 1 | ALT-ADD-B082d (22:49) |
| 12 | Language space | B083–B094 | 17/17 | 24 | 0 | 32 | ALT-ADD-B092a (22:59) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 36 | 0 | 22 | ALT-ADD-B094c (22:59) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 20 | 0 | 21 | ALT-ADD-B094i (23:04) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 24 | 0 | 5 | ALT-ADD-B099 (23:02) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 33 | 0 | 8 | ALT-ADD-B105 (23:04) |
| 17 | Prediction | B109–B109 | 1/1 | 33 | 0 | 0 | SKEL-ASR (22:25) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-11 23:06 EST):

- 12-11 23:04 `ad78372` Muse (Ravi): batch 23:04:31: 10 jobs (+192 -33 lines, 12 files)
- 12-11 23:01 `1e33ae8` Muse (Ravi): batch 23:01:31: 15 jobs (+213 -34 lines, 20 files)
- 12-11 22:58 `0d74275` Muse (Ravi): batch 22:58:32: 6 jobs (+78 -13 lines, 7 files)
- 12-11 22:55 `0a57c9d` Muse (Ravi): batch 22:55:30: 6 jobs (+93 -15 lines, 8 files)
- 12-11 22:52 `849a56f` Muse (Ravi): batch 22:52:33: 35 jobs (+1447 -279 lines, 80 files)
- 12-11 22:49 `de1df88` Muse (Ravi): batch 22:49:37: 39 jobs (+3930 -330 lines, 148 files)
- 12-11 22:33 `a4672c5` Muse (Ravi): SWEEP-2233 sync/done: push 4 drifted text files (+76 -34 lines AGENTS.md AGENTS.md HQ.json
- 12-11 22:33 `d3c3842` ravi: SKEL-FIX-B086a-WORDS plan/pending: pending: ASR word mismatch B086a (SKEL-ASR) (+32 -0 lin
- 12-11 22:33 `7883532` ravi: SKEL-FIX-B082b-WORDS plan/pending: pending: ASR word mismatch B082b (SKEL-ASR) (+32 -0 lin
- 12-11 22:33 `d56ca7e` ravi: SKEL-FIX-B073-WORDS plan/pending: pending: ASR word mismatch B073 (SKEL-ASR) (+32 -0 lines
- 12-11 22:33 `934f53f` ravi: SKEL-FIX-B054-WORDS plan/pending: pending: ASR word mismatch B054 (SKEL-ASR) (+32 -0 lines
- 12-11 22:33 `f5ac727` ravi: TX-B094i plan/done: review: effective yes, ok6 wrong1 (caption target 4.9s->5.1s), new3 du
- 12-11 22:33 `f770db4` ravi: SKEL-FIX-B044 plan/done: review: effective yes, ok4 wrong1 new3 dup0 gaps2, local-only no-
- 12-11 22:33 `7266ba4` ravi: TX-B094g plan/done: review: effective yes, ok6 wrong0 new2 dup3, ALT-5401 verified, recoun
- 12-11 22:33 `2296801` ravi: TX-B094e plan/done: review: effective yes, ok6 wrong0 new2 dup3, ALT-ADD-B094e row5400 rea
- 12-11 22:30 `6b1d109` ravi: TX-B094c plan/done: review: ok6 wrong0 new1 dup0 effective yes, ALT-ADD 5399 real pending 
- 12-11 22:30 `37e0547` ravi: TX-B094a plan/done: review effective=yes new=3 dup=3 ok=7 wrong=0: change stands, OLD 19->
- 12-11 22:30 `82ea15f` ravi: TX-B092a plan/done: review: effective yes ok6 wrong0 new2 dup2, ALT-ADD-B092a 5396 real, p
- 12-11 22:30 `644ea4b` ravi: TX-B093 plan/done: review: effective=yes new=3 dup=3 ok=7 wrong=0, recount 34+6=40 syl 4.8
- 12-11 22:30 `aaa397b` ravi: TX-B089 plan/done: review: effective yes 5 ok/1 wrong caption-count, new 2 dup 0, ALT-5395

Recently finished locally:

- 23:08 CTX-ASSET-B042 (B042, done)
- 23:07 CTX-AUD-B043 (B043, done-unreviewed)
- 23:06 SKEL-FIX-B053 (B053, done-unreviewed)
- 23:06 CTX-ASSET-B041 (B041, done)
- 23:06 CTX-ASSET-B043 (B043, done-unreviewed)
- 23:06 CTX-ASSET-B044 (B044, done-unreviewed)
- 23:05 SKEL-FIX-MUSIC-B048 (B048, done)
- 23:05 SKEL-FIX-B050 (B050, done)
- 23:05 SKEL-FIX-B051 (B051, done)
- 23:05 SKEL-FIX-B052 (B052, done-unreviewed)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
