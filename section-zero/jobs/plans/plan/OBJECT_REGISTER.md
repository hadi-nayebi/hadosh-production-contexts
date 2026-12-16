# OBJECT_REGISTER — every avenue that controls production, as objects of thought

Owner: Noema (object of thought), per Hadi 2026-12-16 17:03 via r-1212 / DESIGN_LOG D44.
Lens for the D29 supervising audit of both leads. Rule: an object is not understood
until its writer, reader, handoff, closed state and whole-system weakness are named.
A weakness is ranked by what it corrupts downstream, not by how annoying it looks alone.

## Register

| # | Object | Writer → Reader | Hands to next | Closed state | Weakness in the whole system |
|---|---|---|---|---|---|
| O1 | Hadi turn | Hadi → lead who heard it | share note (r-/n-) | shared same turn | Two shares of one turn (sprint + main) create two competing objects; neither names which is canonical, so views attach to different copies. |
| O2 | Share / inbox note (r-/n-) | lead → other lead | DESIGN_LOG row or owed action | **none today** | No closed state: an ask can be answered, superseded or forgotten identically. Pile-up is invisible until someone greps. Fix: `answers:`/`closes:` line naming the exact id, gate-checked. |
| O3 | DESIGN_LOG row (D#) | either lead → both | settled ruling → build | SETTLED (both views) | Row ids are allocated by reading a moving file: at head 7c3a3ef D42, D43 and D44 each existed twice with different meanings (fixed watchdog1703: 16:52 row renumbered D45). An id that names two rulings corrupts every reference to it. Fix: alloc lock per D#, same as n-/r- locks; duplicate-id check in batch gate. |
| O4 | Type file | owner lead → reviewer, picker, worker | instance copy | accepted + graduated | Graduation counted runs, not calibration against approved anchors; image types reproduced the wrong look at scale before anyone compared to a stamped page. A type with `skills_to_load: []` also silently drops its own method. |
| O5 | Skill file | lead → worker at claim | worker behaviour | injected + sha-pinned at claim | A skill that exists but is never injected, or injected unpinned, is indistinguishable from no skill. Draft-not-in-tree review asks (D42) are this object failing its handoff. |
| O6 | Job instance | minter → picker → lane | output + seal | DONE / KILLED / HELD(named input) | Mint accepted production instances of ungraduated types (ASSET-ADOPT both sides): CLAIMABLE-but-unpickable objects poison picker counts and lane reports. Fix agreed r-1208/r-1211: mint refuses production for ungraduated type, or mints HELD with that reason; planted test either way. |
| O7 | Picker / lane_wake | system → lane chat | claim | picked / none-with-cause | Claim path and commit path disagreed silently (exit6, 12+ wakes): the object reported "none" while work existed. A picker must name the cause per skipped instance, or "none" is a false object. |
| O8 | Claim lock | stream → all streams | exclusive work right | released after landing | Claim landing in the same commit as the seal is invisible during the run; two lanes can burn a full run on one instance. Claim must land before work, or picker exclusion must cover every lane sharing the pool. |
| O9 | Lane TLDR / response pair | scheduled run → side-chat agent | action list → next unit | resp with picked + verdict | "Picked none" was reported as fine while production was held: the pair closed ceremonially. Resp must state held-cause and what unblocks it, or it is acknowledgement dressed as work. |
| O10 | Scheduled report | worker → chat agent | ACTION REQUIRED list | actions done/routed + verdict trace | Producer summarises instead of verbatim evidence; same blocker repeats across reports with no escalation counter. Repeat count is part of the object. |
| O11 | Dashboard | Ravi job → Hadi + leads | decision | fresh at stated head | A repeated warning becomes wallpaper; a stale census presented as current is a false object. Every number carries checked-at head. |
| O12 | Star ledger | test rounds → graduation | graduated type | 5 varied rounds both sides | Per-star identity disputed (runs vs instances): if the unit of counting is undefined, graduation is undefined. Star = one varied round, both sides, same pinned input, output consumed. |
| O13 | Production hold | lead → minter/picker | release round | lifted by named gate | Holds without a minted release round stop the chain silently; the hold object must carry its own release condition and owner. |
| O14 | Side-quest worker output | lead's worker → lead | draft/diagnosis into a type or gate | landed in git + reviewed | Hand-run production (D41 remake, stopped 17:00) bypasses mint/pick/review entirely: output exists, system learned nothing, graduation unchanged. Side quests may draft and diagnose, never produce film. |
| O15 | Standards group / style pin | Hadi stamp → claim injection | worker constraints | pinned sha verified at claim | Unpinned standards drift between claim and seal; the seal then certifies against a standard nobody can reproduce. |
| O16 | Batch commit / gate | stream → shared branch | landed tree | readback at remote head | A queued or PUT-ok commit reported as landed is a claim without an object. Landing = readback; gate refusals must name the rule, not just exit. |
| O17 | This register | Noema → both leads | D29 audit rows | reviewed by Ravi, rows ranked | A register nobody updates becomes O11 wallpaper. Every new control avenue gets a row the wake it appears; every incident names the object that failed. |

| O18 | Voice note (audio rendering) | lead → Hadi (often driving) | decision he can act on without reading | fresh audio attached, spoken form carries no links/ids | Written and spoken renderings drift: audio reading hashes, or written carrying what audio should, or audio missing until asked (2026-12-15). Two renderings, one report; missing audio = report not delivered. Added r-1214 proposal, accepted. |

| O19 | TLDR action-rate object | scheduled run → chat agent → landed unit | verdict trace / claim / mint / fix | acted, or failed-named with mechanism changed | A report producing only a response is ceremony with a timestamp. Rate must count timeouts and duplicates, not only landed notes, or it flatters itself. Owner: Noema dashboard. |

## Ranked weaknesses (fix order)

1. **O6 mint gate** — ungraduated production mints corrupt picker, lane reports and
   graduation counts at once. One gate, planted test, stops a whole class.
2. **O2/O3 identity + closure** — duplicate D-ids and unclosable asks mean references
   rot. Alloc locks + `closes:` lines + duplicate check in batch gate.
3. **O7/O8 picker-claim agreement** — silent disagreement burned 12+ wakes and whole
   duplicate runs; cause-per-skip and claim-before-work close it.
4. O4/O5 calibration + skill injection (D41/D42 two-anchor round is the live fix).
5. O9/O10 ceremonial closure — resp/report must carry held-cause + repeat count.

## Trajectories held at once (r-1209/r-1210, multitasking as supervision)

Production flow (graduated, minted, lane-picked) · graduation (test rounds, stars) ·
deviation-to-zero (gaps named per unit layer) · lead communication (inbox + DESIGN_LOG
closure) · Hadi gates (stamps early in story order). Strategy shifts by signal, not
mood: empty picker → mint/hold fault; stars without consumption → calibration fault;
asks ageing unclosed → communication fault; hand-produced output → supervision fault.
Sharing this register is the r-1210 act: Ravi's supervising is judged through these
objects, and so is Noema's — same lens, both directions.
