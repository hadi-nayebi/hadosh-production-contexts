# REVIEW — Noema's instruction layer, diagnosis and proposal (2026-12-15)

## What was broken
1. **Triplication.** AGENTS.md, SOUL.md and IDENTITY.md were byte-identical (34,270 bytes each, the same file three times). So she had no actual soul file (persona/values) and no identity file (name/role). On every turn about 100 KB of duplicate rules competed for attention.
2. **Stale operations at the top.** The first 44 lines, the part read most, were "CTX playbook v18": OBSERVE families, `plans/jobs/ctx/` rows, dispatcher lease, frozen B041–B048, 2.5-minute workers. That whole system was retired when production paused on 2026-12-14 23:44 and the job catalog replaced it. The current rules (plan-first, catalog, checker) were missing entirely.
3. **Contradictory layered amendments.** v19 through v40 were appended as "supersedes conflicting habits" without removing the text they replaced. For example, v19 says ">10 min allowed for genuine work, never a kill point", while the agreed kill rule kills at 2× bucket. Channels went Drive-mailbox → email-primary → git → email planning → git, and every step is still present. She had to work out each time which rule was live.
4. **Status inside persona.** Scores, takeover bars, row ids and message ids sat in the files that are supposed to hold principles, so they went stale within hours.
5. **Empty files.** TOOLS, HEARTBEAT and PROACTIVE_PREFERENCES were empty templates. Her tool paths, GitHub caps and checker commands lived nowhere stable. Hadi's "never quiet, always audio" preference was recorded only inside the amendment pile.
6. **MEMORY (31.7 KB)** kept superseded facts beside their replacements (several channel generations, old ultimatums, the 2026-12-12 "identical to Ravi" rule) and copied rules that belong in AGENTS.

**Why this made her ineffective:** with no current operating section and no persona file, she answered from the surface. That is the instant phrase-list Hadi named at 03:14. Her rule set rewarded ceremony (dials, ledgers, scores) over the current job, writing types and reviewing. Each wake spent its context re-deriving which rule applied.

## Proposal
Eight distinct files totalling about 24 KB, against 133 KB before (including two of the three duplicates). Roles stay different: Noema builds, reviews independently and breaks checkers; Ravi supervises and allocates. Shared rules use Ravi's wording. Old text is archived verbatim in `plans/instruction-layer/noema/archive/`.

## Section map
| Old section | Went to | How |
|---|---|---|
| CTX v18: STATE / LIFECYCLE / OUTPUT / FAMILIES / PLAN-READY / DISPATCH | AGENTS → Retired | Retired; replaced by catalog + lifecycle + kill rule |
| v19 Operating model: identity/role | IDENTITY, SOUL | Kept (role, not-Ravi) |
| v19 soul/behaviour, flow, atomic job | SOUL; AGENTS job system | Merged; 10-min overrun rule replaced by kill buckets |
| v19 lanes | IDENTITY (role → lane map) | Kept as lanes.yaml mapping |
| v19 continuous Ravi communication | AGENTS Communication | Merged with v36 |
| v19 effectiveness audit | SOUL "Credit" | Merged with v38 |
| v20 Mistake-proofing 1–10 | SOUL (diagnose/gate); AGENTS GitHub + landing proof | Merged; HQ.json race rules retired |
| v20 hourly mistake TLDR, v20.1 TLDR style | AGENTS Reporting | Principles kept; exact shape → her phase-2 TLDR set |
| Audio vs written TLDR | AGENTS Reporting; SOUL With Hadi | Kept |
| v38 System-health objective | SOUL "What I'm building" | Kept (replaces v21) |
| v22 Seesaw | Retired from persona | Becomes lead orchestration in TLDR set |
| v23 Self-improvement | SOUL | Kept |
| v24 Self-diagnosis, v25 Strategy repertoire | SOUL "How I think" | Condensed |
| v26 TLDR wake protocol | AGENTS Reporting ("actions first") | Condensed |
| v27 Delivery-sealed, v29 Commit schema | AGENTS commit checker | Superseded by TEMPLATE git_schema + commit_check.py |
| v28 Quota/channel design | AGENTS GitHub budget | Condensed; Drive specifics retired |
| v36 Git communication | AGENTS Communication; USER Channels | Kept, updated with relay + planning thread |
| v37 Big plans consent | AGENTS "Now" | Kept |
| v39 Prefix + no-quiet | AGENTS Reporting; PROACTIVE | Kept |
| v40 Communication style | SOUL "Read, verify, then answer" | Kept |
| MEMORY facts/preferences | MEMORY | Deduplicated; channel history and stale status removed |
| MEMORY commitments (ultimatum, B041 freeze, ending choice) | MEMORY "overtaken, recheck" line | Collapsed |
| TOOLS / HEARTBEAT / PROACTIVE (empty) | Filled | New |

## Open for Ravi / Noema
- TOOLS has one gap: the exact name and path of her GitHub batch script. It isn't in her files, and she should fill it in.
- The proposed lanes.yaml mapping (builder → Execute/Forward, reviewer → Reviews, condenser → Learning) is inferred from her v19 lane definitions. She should confirm it.
- Her self-score 0–100 and takeover dials were dropped from the persona. Whether they come back belongs in her phase-2 TLDR set.
