# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-11 22:36 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-11 22:05 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **124** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **3731** files — done 491 · to review 289 · pending 1218 · deferred 1132 · duplicate 10 · machine-checked 16 · skipped 200 · waiting-context 374 · waiting-hadi 1
- Ready to plan: **5 / 124** beats · average completeness 38.6%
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
| `muse/sz-next` | STAGING | ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized. | 12-11 21:37 `b03b1e1` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-11 22:04 `fb72803` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-11 21:57 `3093df2` | reads hub; no context of its own |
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
| 2 | 1D | B009–B020 | 12/12 | 34 | 0 | 73 | ALT-ADD-B020 (22:35) |
| 3 | 2D | B021–B035 | 15/15 | 41 | 0 | 126 | ALT-ADD-B026 (22:36) |
| 4 | 3D | B036–B048 | 13/13 | 84 | 5 | 155 | SKEL-ASR (03:25) |
| 5 | Computer · local space | B049–B051 | 3/3 | 67 | 0 | 21 | TX-B050 (22:20) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 48 | 0 | 3 | TX-B052 (22:03) |
| 7 | Boatness | B055–B055 | 1/1 | 44 | 0 | 0 | TX-B055 (22:03) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 32 | 0 | 40 | TX-B056 (22:09) |
| 9 | House tour | B065–B077 | 12/12 | 31 | 0 | 66 | TX-B077 (22:18) |
| 10 | Sphere | B078–B082c | 9/9 | 31 | 0 | 16 | TX-B082b (22:21) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 11 | 0 | 1 | TX-B082d (22:21) |
| 12 | Language space | B083–B094 | 17/17 | 24 | 0 | 32 | TX-B093 (22:24) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 36 | 0 | 22 | TX-B094c (22:24) |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 20 | 0 | 21 | TX-B094i (22:26) |
| 15 | Directions keep producing | B095–B102 | 6/6 | 24 | 0 | 5 | TX-B095 (22:28) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 33 | 0 | 8 | TX-B105 (22:28) |
| 17 | Prediction | B109–B109 | 1/1 | 33 | 0 | 0 | SKEL-ASR (03:25) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-11 22:05 EST):

- 12-11 22:04 `111885e` ravi: TX-B072 plan/done-unreviewed: keep: pace 5.39 measured in band, on-picture overlap/origin,
- 12-11 22:04 `a4b2786` ravi: SKEL-FIX-SETUP plan/done-unreviewed: SPOTCHECK-2155 report + review novelty gate (FIX-2155
- 12-11 22:03 `c468047` Muse (Ravi): SWEEP-2203 sync/done: push 3 drifted text files (+4 -1 lines AGENTS.md AGENTS.md HQ.json)
- 12-11 22:03 `388cb97` ravi: TX-B068 plan/done-unreviewed: change: insert homes (17 syl ~3.3s), ALT-ADD-B068 row 5266, 
- 12-11 22:03 `f8f019e` ravi: RUNTIME-2201 EXECUTE/done: runtime budget: 20:00 cap, 3:00 A/B reserve (Hadi 22:01) (+31 -
- 12-11 22:03 `2c07178` ravi: TX-B060 plan/done: review (+25 -3 lines 5184.md)
- 12-11 22:03 `9dafe57` ravi: TX-B064 plan/done-unreviewed: change: pace 4.59->4.92, 'It is part of' -> 'That added hous
- 12-11 22:03 `c73d1d8` ravi: TX-B062 plan/done-unreviewed: change: sets it apart -> reaches the houseboat, ALT-ADD-B062
- 12-11 22:02 `f336814` ravi: TX-B036 plan/done: re-review (+11 -9 lines 5160.md)
- 12-11 22:02 `5e1d26e` ravi: MANIFESTO-2200 execute/done-unreviewed: hourly manifesto (+16 -0 lines 20261211-22.md 5263
- 12-11 22:02 `f4c68da` ravi: TX-B038 plan/done: re-review (+11 -9 lines 5162.md)
- 12-11 22:02 `1e1cc9b` ravi: TX-B058 plan/done-unreviewed: keep: pace 4.29 est artefact (cut 5.71 fast, tight gaps), ho
- 12-11 22:02 `2106f05` ravi: TX-B052 plan/done: review (+27 -3 lines 5176.md)
- 12-11 22:02 `526eeb9` Muse (Ravi): SWEEP-2201 sync/done: push 2 drifted text files (+166 -168 lines COMPLETENESS.json complet
- 12-11 22:02 `fdf1ffc` ravi: TX-B060 plan/done-unreviewed: change: a different view -> different properties, pace 4.6->
- 12-11 22:02 `535682d` ravi: TX-B054 plan/done: review (+27 -3 lines 5178.md)
- 12-11 22:01 `a8d3324` ravi: TX-B053 plan/done: review (+27 -3 lines 5177.md)
- 12-11 22:01 `9f80d8c` ravi: CTX-CLK-B031 observe/done: review (+27 -3 lines 1904.md)
- 12-11 22:01 `a6c8685` ravi: TX-B055 plan/done-unreviewed: change: drop 'in concept space' (ARC-8 not named yet, B079 n
- 12-11 22:01 `969cafb` ravi: TX-B056 plan/done-unreviewed: change: shafts->all the arrows, pace 4.6->4.9 in band, ALT-A

Recently finished locally:

- 03:25 SKEL-ASR (B040-B109, done-unreviewed)
- 22:36 ALT-ADD-B026 (B026, done)
- 22:35 SKEL-FIX-B046 (B046, done)
- 22:35 ALT-ADD-B020 (B020, done)
- 22:35 ALT-ADD-B028 (B028, done)
- 22:34 ALT-ADD-B016 (B016, done)
- 22:34 ALT-ADD-B018 (B018, done)
- 22:34 ALT-ADD-B022 (B022, done-unreviewed)
- 22:33 ALT-ADD-B024 (B024, done-unreviewed)
- 22:32 TX-B020 (B020, done)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
