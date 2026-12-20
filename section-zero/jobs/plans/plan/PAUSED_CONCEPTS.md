# Paused concepts (graduation paused, Hadi 2026-12-20 00:42-00:44)

Concepts that exist only for graduation, minting, stars, test rounds or Noema co-design.
Tagged `paused: true` in `glossary.json`; status unchanged; never picked as gap closers
until Hadi un-pauses graduation. Gate: `glossary_tools.py selftest` fails if this list
and the glossary tags disagree, or if a paused concept is IMPLEMENTED on post-pause
(>=2026-12-20) graduation/star/mint/test-round evidence. C486, 2026-12-20.

## Paused (tagged `paused: true`)

| id | term | status | reason |
|---|---|---|---|
| C105 | Counted type | PARTIAL | type counting requires cross-review (graduation-era catalog rule) |
| C121 | Graduated-version gate | PARTIAL | gate on the version a type graduated at |
| C135 | First-run testing | IMPLEMENTED | both leads run same job/input (test rounds) |
| C136 | Ambiguity detector | PARTIAL | two-run comparison is the test-round ambiguity detector |
| C137 | Star | PARTIAL | star = both-sides pass round |
| C138 | Five stars to graduate | PARTIAL | five stars to graduate |
| C139 | Star hold | IMPLEMENTED | withheld star accounting |
| C140 | Real-path confirmation | IMPLEMENTED | graduation real-path confirmation through both lane pairs |
| C141 | No star loops | IMPLEMENTED | star-round version-bump rule |
| C142 | Two failed rounds → park | PARTIAL | failed test rounds parking rule |
| C143 | Vary the input | PARTIAL | input variation across test rounds |
| C144 | Test output is real film material | IMPLEMENTED | test-round output handling |
| C145 | Divergent pair gate | PARTIAL | divergent pair earns no star |
| C146 | Test slots (3 + lanes) | PARTIAL | testing slots allocation |
| C147 | Mint ahead | PARTIAL | minting rounds ahead for test lanes |
| C148 | Rolling refill | PARTIAL | refilling empty testing slots |
| C149 | Starved lane = minting fault | PARTIAL | starved lane defined as minting fault |
| C150 | Graduated production | PARTIAL | production unlocked by graduation, minted |
| C151 | Follow-on minting | PARTIAL | automatic follow-on minting |
| C152 | One production pool | IMPLEMENTED | graduated production minted into one pool |
| C153 | Pool conflict | IMPLEMENTED | duplicate minted production chains |
| C154 | Duplicate production | PARTIAL | same production job on both sides |
| C155 | Graduated coverage | PARTIAL | graduated-type coverage accounting |
| C156 | NEXT-TO-TEST ranking | IMPLEMENTED | ranking types to test next for graduation |
| C157 | Two flows | IMPLEMENTED | testing flow + graduated flow |
| C158 | Gap review every 10 graduations | PARTIAL | catalog gap review at every 10 graduations |
| C173 | Graduated visual calibration | PARTIAL | calibration round for graduated visual types |
| C174 | Explainer | PARTIAL | explainer owed after graduation |
| C226 | 10-hour push | PARTIAL | dated push to graduate more types |
| C228 | Priorities P1/P2 | PARTIAL | P1 graduate / P2 graduated production priorities |
| C236 | Wait vs work per star | IMPLEMENTED | wait-vs-work measured per star |
| C237 | Star ledger | PARTIAL | star ledger |
| C247 | Hadi share gate | IMPLEMENTED | sharing Hadi messages to Noema |
| C260 | Nothing designed alone | PARTIAL | Noema view before shared mechanisms settle (co-design) |
| C261 | Never keep Noema in the dark | IMPLEMENTED | Noema kept informed same turn (co-design) |
| C262 | Design log | PARTIAL | design log with Noema view column (co-design) |
| C263 | Client read | PARTIAL | client read with Noema read (co-design) |
| C264 | Debate before building | PARTIAL | debate with Noema before building (co-design) |
| C265 | Why jobs exist | IMPLEMENTED | why test jobs exist, read before minting |
| C266 | Git inboxes | PARTIAL | Ravi/Noema git inboxes |
| C272 | Peer audit both ways | PARTIAL | Ravi/Noema peer audit both ways |
| C274 | Roles: abstraction vs supervising | IMPLEMENTED | Noema vs Ravi role split |
| C275 | Three layers per side | IMPLEMENTED | per-side layers: lead mints and cross-reviews |
| C278 | Cross-lead review | PARTIAL | cross-lead review is the star gate |
| C279 | Ready for use | PARTIAL | both leads' mint-to-cross-review readiness |
| C281 | Shared instructions | IMPLEMENTED | identical instructions for both leads |
| C294 | Projection ahead | IMPLEMENTED | dashboard projection of stars/graduations |
| C302 | Liaison | IMPLEMENTED | Noema liaison sweep |
| C307 | Explainer infographic | PARTIAL | explainer infographic after each graduation |
| C402 | OPS-LIAISON-SWEEP | PARTIAL | Noema liaison sweep job type |
| C422 | Two mint lines; graduation proves side-chat review | PARTIAL | two mint lines; graduation proves side-chat review |
| C428 | Mint all PDF test rounds (dependency order) | PARTIAL | minting all PDF test rounds both sides |
| C429 | Mint lands in git (no local-only jobs) | PARTIAL | mint landing in git |
| C431 | Minted-job funnel census | PARTIAL | minted-job funnel census |
| C433 | 100 minted PDF jobs, shared target | PARTIAL | 100 minted PDF test instances, Ravi+Noema target |
| C434 | Cross-approve minted jobs; same mint strategy | PARTIAL | cross-approving each other's minted jobs |
| C436 | Minute stat: pushes, approvals, mints | PARTIAL | minute stat of Noema/Ravi mints and approvals |
| C439 | Continuous mint-approve-release pipeline | PARTIAL | continuous mint-approve-release pipeline |
| C445 | Flow + bottleneck dedicated diagram | PARTIAL | flow diagram over minted/star stages per side |
| C451 | PDFs made only by graduated jobs | PARTIAL | PDFs only by graduated jobs |
| C452 | Best output carries forward from test rounds | IMPLEMENTED | best output carried forward from test rounds |
| C456 | PDF competition: Ravi vs Noema, winner supervises | PARTIAL | Ravi vs Noema PDF competition |
| C461 | Noema review role: U1-U5 flags self-reviewed five times | PARTIAL | Noema U1-U5 review role assignment |
| C462 | Noema notes land direct same turn, not behind pusher queue | PARTIAL | notes to Noema landed same turn |
| C469 | Noema reviews all video builds | PARTIAL | Noema reviews all video builds (Noema-specific reviewer) |

Total paused: 65 of 487 concepts.

## Left untagged (in doubt, per C486 brief: when in doubt leave untagged and list it)

- C098-C104, C106: job type/instance/catalog/ASSIGNMENT: type definitions also describe deliverable work
- C110, C112, C116-C118, C120: lifecycle/claim/version machinery: also governs deliverable jobs, not only test rounds
- C188, C192: picker/engine: claim machinery, not solely graduation
- C204: shared GitHub token pool: landing still serves deliverables
- C207-C211: lanes: deliverable lines also run in lanes/workers
- C257-C259, C476: Noema person / runnable-without-Noema / Noema stopped: current operating facts, not paused mechanisms
- C267: GitHub issues for threads: general channel, not only co-design
- C276, C406, C407: side-chat agent / lane wakeup types: review and deliverable lines use them
- C293, C417, C418: joint dashboard / rates / TLDR asks: also measure deliverables
- C309-C409 (type: *): job types owned by Noema in definition: the types describe deliverable transformations (PDF/JSON/asset/review/delivery), owner name alone does not make them graduation-only
- C412-C414: judge skill/stage inputs/three-axis judging: deliverable review calibration
- C420, C424: hand-off mark / review deadline: deliverable review also uses them
- C426, C427: PDF-chain focus / feedback intake: also produce PDFs and route Hadi feedback
- C430, C432, C435, C441: create-criticize / do-now / right-first-time / batch-flaw: apply to replies and deliverable batches too
- C442-C444, C446: multitasking / output-not-activity / right-first-time: streams were redefined to deliverables 2026-12-20
- C448: approval-deadline bypass: pass-2 approval also gates deliverable work
