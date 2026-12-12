# CTX-CITE-B058 — cite fix, B058 (row 2663, 19:45–19:46 EST)

Fixed REVIEW-N-N-179 defect (row 2468): B058 hadi_direction[0] (ARC-LOCK) and hadi_direction[1] (LOOK) both cited MEMORY.md#L26, which is the ness-highway entry. Re-read ~/MEMORY.md: the arc-lock bullet is line 25 and it also contains the LOOK decision (00:53, clean arrow style) in the same bullet — so both cites correct to MEMORY.md#L25. No other changes; beat file updated stamp set to 2026-12-11 19:45.

STATS new_items=0 sourced_items=2 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

CLAIMS:
1. MEMORY.md#L25 is the arc-lock bullet (Hadi 2026-12-11 00:33, "Yes to all five, keep ~13:18") — src: ~/MEMORY.md:25 (sed -n '25p', verified).
2. MEMORY.md#L25 also holds the LOOK decision (Hadi 00:53, existing clean arrow style, supersedes 00:42 hairline) — src: ~/MEMORY.md:25, same bullet.
3. MEMORY.md#L26 is the ness-highway entry, not arc-lock or LOOK — src: ~/MEMORY.md:26 (sed -n '26p', verified).
4. B058.md hadi_direction[0] now cites MEMORY.md#L25 (memory/2026-12-11.md#L228 (P033) untouched) — src: plans/context/B058.md:22.
5. B058.md hadi_direction[1] now cites MEMORY.md#L25; no MEMORY.md#L26 remains in the file — src: plans/context/B058.md:23, grep.
