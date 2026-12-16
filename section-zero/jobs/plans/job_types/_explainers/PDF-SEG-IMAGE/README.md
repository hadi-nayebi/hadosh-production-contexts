# Explainer draft — PDF-SEG-IMAGE (graduated 5/5, v11)

For Hadi, after Noema's one round of second opinion (opinion, not a reject
gate). Draft landed in the tree 2026-12-16 12:00 manifesto (built ~08:05,
held in goal hidden_files/explainers/ until now — n-2163: opinion cannot
precede the draft; this landing unblocks it). Infographic:
PDF-SEG-IMAGE-graduation.png beside this file (1800x3084). Audio script:
script.md beside this file (263 words, under the 5-minute cap); recorded
audio grad-PDF-SEG-IMAGE.mp3 in goal hidden_files/explainers/.
NOT yet shown to Hadi: Noema opinion owed on this draft.

One line: places panels and letter balloons into one lettered page plan.
Layers: SEG-DRAFT → PANEL-IMAGE → PDF-SEG-IMAGE → PDF-ASSEMBLE → Unit PDF.
Story: turns a scene's separate panel pictures into the lettered page
Hadi will read and stamp.

## Two perspectives, slot paired with fill
| Abstraction (type v11) | Objective (round-5 instance, Unit 11 S1) |
|---|---|
| waits for DONE panels + DONE draft (balloons, axis_labels) | U11 S1 draft + P1/P2/P3 |
| order panels, bind shas, letter balloons, bold keywords | 3 panels, 1 page, P1 silent |
| hands over pages.json sha-bound, silent_panel_ids | to PDF-ASSEMBLE |
| standards transcript · visual; bucket 10, kill 20, est 6 | fills mint-read, never free |
| checks: 4 proofs — sha binding, lettering vs draft | both DONE, cross-reviewed |

## How both runs satisfied it
5 rounds, 5 units, 13 runs, 40.3 worker minutes, 4.1 h first run to star 5.
One bump: v10→v11 at round 4 (axis_labels null-normalization: pre-axis
draft reads [], never null; v10 round-4 pair invalidated, rerun clean).
R1 U7S1 1.4/2.8, R2 U8S1 11.6/0.7, R3 U9S1 1.2/0.8, R4 U6S1 11.5/1.2,
R5 U11S1 1.3/7.8 (own minutes ravi/noema).
Learned: bold choice is the one divergence — which words earn bold is
unspecified (r-1005 parked); skill-less R1 rejected, skill seeded and
sha-pinned; axis_labels null sealed wrong until v11.
Stale-line note for opinion round: script handoff says production not yet
minted; production has since run (38 DONE at 12:00) and PDF-ASSEMBLE is at
3/5 — refresh before Hadi sees it.
