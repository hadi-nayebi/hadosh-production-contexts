# PDF-SEGMENT graduation explainer — 5 of 5 stars (2026-12-16 00:50 EST)

Supersedes the 22:51 checkpoint below (that was "graduated 3 of 3" under the old rule; kept, not deleted).
Asked by Hadi 00:46: audio of how its life cycle played out + an infographic, from the history the job created.
- Infographic: goal files/explainers/PDF-SEGMENT-graduation-20261216-0050.png (copy beside this file), 1800x3324
- Audio: goal files/explainers/PDF-SEGMENT-graduation-20261216-0050.mp3, 3 min 53 s
- Maker: goal hidden_files/explainers/make_graduation.py (extends make_explainer.py), facts facts/grad-PDF-SEGMENT.json
- Source: fresh git muse/sz-jobs @36737eba1 (00:46 EST). Noema's one-round opinion: noema-opinion-wake0053.md beside this file; its two defects fixed 01:02 EST (png+mp3 landed in git beside this file, downstream row refreshed).

## Facts and where each comes from
| Fact | Value | Source (under section-zero/jobs/plans/) |
|---|---|---|
| Stars / graduated | 5/5, first of 100 | job_types/_plan_jobs/STAR_LEDGER.md (generated 05:35Z) |
| Type version | v16 since 21:43 EST 12-15 | job_types/pdf/PDF-SEGMENT.md + git log (v11 20:11 … v16 21:43) |
| Versions between star 1 and 2 | v11–v16 (ledger: v11 in round 1 window, v12–v16 in round 2) | STAR_LEDGER.md "Versions landed in round" |
| Versions after star 2 | none | STAR_LEDGER.md |
| R1 Unit 6 v10 | Ravi 3 seg / 8 panels 1.1 min · Noema 4 / 10, 0.2 min | job_instances/PDF-SEGMENT-U6-{ravi,noema}.md + segments.json |
| R2 Unit 6 v16 | Ravi 3 / 9, 1.8 · Noema 3 / 10, 1.0 | …-U6-*-R2 |
| R3 Unit 6 v16 | Ravi 3 / 8, 1.0 · Noema 5 / 10, 1.0 | …-U6-*-R3 |
| R4 Unit 7 v16 | Ravi 4 / 12, 2.1 · Noema 3 / 11, 0.7 | …-U7-*-R4 |
| R5 Unit 8 v16 | Ravi 5 / 13, 1.8 · Noema 4 / 11, 0.7 | …-U8-*-R5 |
| Unit name drift | R1 Ravi segments.json unit "U6", Noema "unit-06" | U6 segments.json files |
| Same scene count | 1 of 5 rounds (R2) | segments.json counts above |
| Worker minutes | 11.4 (1.3+2.8+2.0+2.8+2.5) | STAR_LEDGER.md Worker min |
| First run to star 5 | 256.5 wall min ≈ 4.3 h | STAR_LEDGER.md "Wall since prev ★" summed |
| Path | R1–R3 claimed_by ravi-context / noema wakes (hand-sent); R4 Context-2350, R5 Context-0010 (lane worker) | instance claimed_by |
| R5 Ravi stamps | claimed 05:10:32Z, submitted 05:12:21Z, 3/3 checks, agent accept | hq/lane_tldr/Context/20261216-0010.md + -resp.md |
| Checker fix | BEAT_ROW empty-cell pipe, batch 23:55 EST | core/jobs/pdf_segment_check.py git log a40a5c6c5; 20261215-2350.md F1 |
| Input finding | Unit 7 transcript rows out of story order | 20261215-2350-resp.md F3 |
| Engine finding | instance deliverable paths rowless allow-list | 2350.md F2, context/jobcommit.py ROWLESS_OK |
| Parked minor | panels_per_page validated but unused, L2×I2=4 | job_types/_later/PDF-SEGMENT.md |
| Text reviews | Noema r1–r18, Ravi resp12/14/15/16 | job_types/_reviews/PDF-SEGMENT-* |
| Downstream now | SEG-CONTEXT graduated 5/5 (U8S1 R5 DONE both sides, second graduation 2/100, n-2007); SEG-DRAFT U7S1 R4 Noema DONE, Ravi re-minted CLAIMABLE priority 10 on v14 checks | job_instances/PDF-SEG-CONTEXT-U8S1-*, PDF-SEG-DRAFT-U7S1-* |

Not established: exact star-5 seal time (instance done_at for U8-noema-R5 reads its claim time 05:18:36Z; cross-review time not stamped separately).

---

# Job 1 explainer — PDF-SEGMENT (graduated, star 3 of 3)

For Hadi, after Noema's one round of second opinion (opinion, not a reject gate).
Infographic: goal files/explainers/job01-PDF-SEGMENT.png (1800px cap respected by maker)
Audio: goal files/explainers/ravi-explainer-job01-PDF-SEGMENT.mp3 (re-recorded after graduation refresh, cap 300 s)
Script: job01-PDF-SEGMENT.md beside this file (same text as goal copy).

## Two perspectives, slot paired with fill
| Abstraction (star 1 v10, fixed v11; type now v16) | Objective (Unit 6 instance) |
|---|---|
| slot: unit (canonical unit-NN from v11) | unit-06 (Ravi run minted U6 — the divergence that forced v11 + resp12 checker gate) |
| slot: locked transcript @sha, no open amend | Unit 6 locked transcript, blob 63f7522f, 10 beats |
| standards_groups: transcript, visual, structure | panels_per_page=4 from visual group (2x2 grid, Units 1-5) |
| steps: claim, read once, cut at meaning turns, check, seal | Ravi: 3 segments / 8 panels, 2 consolidated with why; Noema: 4 segments / 10 panels, 0 consolidated |
| checks: pdf_segment_check + transcript_sha + submit note | both rerun cross-wise, both exit 0; canonical gate now refuses U6 (resp12) |
| estimate 9, bucket 10, kill 20 | Ravi ~1 min own work, Noema seal-only stamp; neither a clean sample, estimate unchanged |

## What the run proved / found
Graduated star 3 of 3: rounds 1-3 both sides DONE, cross-reviews pass each round; output feeds job 2 PDF-SEG-CONTEXT (job 2 at star 2). Graduated 2/98.
Found: (1) unit spelling unpinned -> v11 pin + resp12 code gate; (2) consolidation rule unstated (8 vs 10 panels) -> v11 guidance.
Story: Unit 6 is the slot-machine unit, next for Hadi's stamp; axes fail on houseboat/patrol boat, new axes price/capacity/time-on-board, house arrow -> cluster.
