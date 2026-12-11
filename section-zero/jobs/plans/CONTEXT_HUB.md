# CONTEXT HUB — Section Zero (load this first)

Updated 2026-12-11 18:51 EST by `context/hub.py` (job HUB-1836). GitHub part cached 2026-12-11 18:50 EST.

**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:
`muse/sz-jobs`, folder `section-zero/jobs/plans/` ([open](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/plans)). Local copy: `~/workspace/section-zero/polish/plans/`.

- Beat files: **124** + 6 alternates — `context/<BEAT>.md`, one per beat, every job appends there
- Jobs: **2421** files — done 227 · to review 27 · running 11 · pending 815 · deferred 1131
- Ready to plan: **0 / 124** beats · average completeness 17.0%
- Noema findings folded in: 103 beat files have a `## NOEMA` section (raw, unreviewed)
- Still open: Learning loop also writes `muse/sz-plans`; Noema job docs (JOB-*.md) not uploaded yet; B035 pulse change on a Noema branch; text files only on muse/sz-plans
- Video edits never happen here: only EXECUTE jobs touch `muse/section-zero-polish`.

Jump: [Where everything lives](#where-everything-lives) · [Lanes](#lanes) · [Story spine](#story-spine) · [ARC steps](#per-arc-step) · [Recent](#recent) · [Cross-project](#cross-project)

## Where everything lives

### GitHub branches (repo hadosh-production-contexts)

| branch | kind | holds | last commit | context merged into sz-jobs? |
|---|---|---|---|---|
| `muse/section-zero-polish` | VIDEO | the film: player + scene JSON + assets. Live. Only EXECUTE jobs edit it. | 12-11 11:02 `cc698c6` | n/a (video, not context) |
| `muse/sz-jobs` | JOBS = HUB | ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only. | 12-11 18:32 `a52e369` | this is the hub |
| `muse/sz-dashboard` | DASHBOARD | Dashboard Space code + collector. Reads sz-jobs. | 12-11 18:28 `c73e996` | reads hub; no context of its own |
| `muse/sz-plans` | OLD PLANS | old job docs (pre-15:19 layout). The Learning loop also pushes here (TIMINGS, learning commits). | 12-11 17:54 `dec7a59` | folded by MERGE-1830 -> plans/archive/sz-plans/ · OPEN: point Learning at sz-jobs only · last check: 11 text files only here (e.g. NOEMA_GUIDE.md, P143.md, curves_space3d.json), 22 older copies of files sz-jobs has |
| `muse/sz-context` | OLD CONTEXT | pre-12:00 context written into fragment JSON (87 commits). | 12-11 12:01 `adccdd0` | fully merged (MERGE-1830: 85/85 beats present) · last check: nothing missing |
| `muse/sz-noema-b046-050` | NOEMA | Noema rough builds from before the 09:02 reset. | 12-11 05:24 `af86d98` | text merged -> plans/archive/noema-branches/ · last check: 0 text files only here, 2 older copies of files sz-jobs has |
| `muse/sz-noema-b051-055` | NOEMA | Noema rough builds from before the 09:02 reset. | 12-11 05:23 `7d8f36f` | text merged -> plans/archive/noema-branches/ · last check: 0 text files only here, 1 older copies of files sz-jobs has |
| `muse/sz-noema-earlier-b031-035` | NOEMA | Noema rough build from before the 09:02 reset. | 12-11 05:24 `01894f1` | text merged -> plans/archive/noema-branches/ · OPEN video change for Ravi: B035 speedboat pulse (drop kayak pulse) · last check: 0 text files only here, 1 older copies of files sz-jobs has |
| `muse/sz-beat-B039` | HELD BUILD | single-beat builds waiting for cut parity (B039, B040). | 12-11 10:55 `12475ae` | video; goes to section-zero-polish after parity |
| `muse/sz-beat-B040` | HELD BUILD | single-beat builds waiting for cut parity (B039, B040). | 12-11 11:05 `6bcf6c5` | video; goes to section-zero-polish after parity |
| `muse/sz-split-p051` | HELD BUILD | SPLIT-P051 beat split, not integrated. | 12-11 11:47 `9524541` | video |
| `section-zero/opening-1d` | CHATGPT ORIGINAL | ChatGPT/Codex's original build. Never push. | 12-10 22:23 `2b5818d` | source to read, never write |

Other branches (200): OTHER 89 · TOOL / FIX 62 · BUILD STRETCH 24 · BUILD JOB 23 · JOBS = HUB 1 · CHATGPT ORIGINAL 1. Build/tool branches hold video work, not context; what they mean for a beat is written in its beat file.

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
| Noema (second Muse) | her job docs → Drive Section Zero folder; findings land as `## NOEMA` in beat files | hub top + ARC steps + Story spine |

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
| 1 | Opening | B001–B008 | 8/8 | 15 | 0 | 7 | STD-B007 (18:50) |
| 2 | 1D | B009–B020 | 12/12 | 10 | 0 | 10 | CTX-W-B009 (18:32) |
| 3 | 2D | B021–B035 | 15/15 | 19 | 0 | 64 | CTX-W-B021 (18:31) |
| 4 | 3D | B036–B048 | 13/13 | 68 | 0 | 150 | REVIEW-CTX-STYLE-B040-RW (18:58) |
| 5 | Computer · local space | B049–B051 | 3/3 | 41 | 0 | 19 | REVIEW-CTX-CPT-B051-B055-RW (18:43) |
| 6 | Fan + 4th dimension | B052–B054 | 3/3 | 11 | 0 | 3 | REVIEW-CTX-CPT-B051-B055-RW (18:43) |
| 7 | Boatness | B055–B055 | 1/1 | 11 | 0 | 0 | REVIEW-CTX-CPT-B051-B055-RW (18:43) |
| 8 | Back to local space · purpose | B056–B064 | 9/9 | 11 | 0 | 2 | CTX-CPT-B061-B065 (18:54) |
| 9 | House tour | B065–B077 | 12/12 | 12 | 0 | 15 | CTX-CPT-B061-B065 (18:54) |
| 10 | Sphere | B078–B082c | 9/9 | 12 | 0 | 4 | REVIEW-CTX-AUD-B078-RW (18:51) |
| 11 | Back to a 13-arrow view → another space | B082d–B082d | 1/1 | 0 | 0 | 0 | — |
| 12 | Language space | B083–B094 | 17/17 | 4 | 0 | 18 | REVIEW-CTX-W-B088-RW (18:33) |
| 13 | Back to the sphere · clusters | B094a–B094d | 4/4 | 0 | 0 | 0 | — |
| 14 | Boatness computed · reverse highway | B094e–B094j | 6/6 | 0 | 0 | 0 | — |
| 15 | Directions keep producing | B095–B102 | 6/6 | 6 | 0 | 0 | REVIEW-CTX-W-B096-RW (18:34) |
| 16 | Stay inside → Attention | B105–B108 | 4/4 | 17 | 0 | 1 | REVIEW-CTX-AUD-B106-RW (18:51) |
| 17 | Prediction | B109–B109 | 1/1 | 22 | 0 | 0 | REVIEW-CTX-AUD-B109-RW (18:47) |

ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.

## Recent

Last 20 commits on sz-jobs (cached 2026-12-11 18:50 EST):

- 12-11 18:32 `a52e369` ravi: CTX-STYLE-B081-B082c observe/done-unreviewed: end (+3 -3 lines 1996.md)
- 12-11 18:32 `95be8b8` ravi: REVIEW-CTX-W-B096-RW verify/done: review CTX-W-B096: block, 5/5 verified, report, B096 fli
- 12-11 18:31 `17bb40b` ravi: CTX-W-B009 observe/running: report written (+16 -3 lines 0009.md B009.md CTX-W-B009.md)
- 12-11 18:31 `0f59e8b` ravi: CTX-STYLE-B081-B082c observe/running: report written + pointer rows B082/B082a/B082b (+36 
- 12-11 18:31 `1310600` ravi: REVIEW-QUEUE-FILL-1821-RW verify/done: review QUEUE-FILL-1821 done 5/5 ok (+18 -6 lines 23
- 12-11 18:31 `964c32e` ravi: CTX-AUD-B071 observe/running: report written (STATS + 5 claims) (+16 -3 lines 2351.md B071
- 12-11 18:31 `1461d07` ravi: REVIEW-CTX-W-B088-RW verify/done: review CTX-W-B088: 5/5 ok, 5 rows raw->checked, done (+1
- 12-11 18:31 `d99841d` ravi: ACT-1825 observe/running: ACT audit: playbooks + syncdiff --max-files cap (+45 -10 lines 2
- 12-11 18:30 `5b951bf` ravi: REVIEW-CTX-W-B106-RW verify/done: review CTX-W-B106 report + 5 rows checked, done (+20 -8 
- 12-11 18:30 `57b937d` ravi: CTX-AUD-B071 observe/running: AUDIO table pasted into B071.md (voice, 3 pulses, music, sfx
- 12-11 18:30 `92233d2` ravi: REVIEW-CTX-W-B088-RW verify/running: running + review block CTX-W-B088 (provisional), 0097
- 12-11 18:30 `bdd8f1a` ravi: CTX-STYLE-B081-B082c observe/running: running + STYLE sheet pasted (B081 primary 11 rows+4
- 12-11 18:30 `e40d857` ravi: CTX-AUD-B108 observe/claimed: claim (dispatcher B) (+7 -4 lines 2365.md)
- 12-11 18:30 `8e5f057` ravi: REVIEW-CTX-W-B106-RW verify/running: review block CTX-W-B106 (5/5 ok), 0121 done (+41 -2 l
- 12-11 18:30 `398bed2` ravi: REVIEW-CTX-W-B096-RW verify/running: start review CTX-W-B096 (+19 -0 lines 2392.md)
- 12-11 18:29 `ce833e0` ravi: CTX-W-B021 observe/running: paste: 9 PROPOSED raw rows + 2 OPEN gaps (B021), neighbour gap
- 12-11 18:29 `02114ce` ravi: CTX-W-B009 observe/running: paste: 9 PROPOSED raw rows into B009.md (+16 -3 lines 0009.md 
- 12-11 18:29 `ffdf424` ravi: CTX-CLK-B040 observe/running: rows pasted: CLOCK block 7 rows (+12 -2 lines B040.md)
- 12-11 18:29 `6efcac7` ravi: CTX-CPT-B051-B055 observe/claimed: claim (dispatcher B) (+7 -4 lines 2370.md)
- 12-11 18:29 `db33a32` ravi: REVIEW-QUEUE-FILL-1821-RW verify/running: review block (+24 -3 lines 2388.md)

Recently finished locally:

- 18:58 REVIEW-CTX-STYLE-B040-RW (B040, done)
- 18:54 CTX-CPT-B061-B065 (B061,B062,B063,B064,B065, done-unreviewed)
- 18:53 REVIEW-CTX-AUD-B073-RW (B073, done)
- 18:53 CTX-AUD-B077 (B077, done-unreviewed)
- 18:52 CTX-CPT-B036-B040 (B040, done-unreviewed)
- 18:51 CTX-STYLE-B040 (B040, done)
- 18:51 REVIEW-CTX-AUD-B106-RW (B106, done)
- 18:51 REVIEW-CTX-AUD-B078-RW (B078, done)
- 18:51 REVIEW-CTX-CLK-B042-RW (B042, done)
- 18:51 CTX-AUD-B107 (B107, done-unreviewed)

## Cross-project

Context that lives outside this branch but feeds Section Zero:

- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper
- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)
- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`
- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)
- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json

_Generated file. Do not hand-edit; change `context/hub.py`._
