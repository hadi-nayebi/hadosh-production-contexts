# CTX-AUD-B036-PASTE — B036 ## AUDIO paste verified (attempt 3)

Job: CTX-AUD-B036-PASTE, row 2210. Attempt 3 (resume 17:22 EST): verify-from-git only — the paste itself landed in attempt 1 (commit d10e9c2, 16:11–16:12). OBSERVE only. json_writes=0.

## Verification (from git, not the local tree)
- Commit d10e9c2 patch read via GitHub API: B036.md +37/-0, the full ## AUDIO section — 22-word onset table + 7 finding bullets, each with src + pass: CTX-AUD-B036-PASTE + maturity: raw. Real content lines, not front-matter inflation.
- Branch HEAD (contents API, muse/sz-jobs): B036.md 289 lines, `## AUDIO (CTX-AUD-B036-PASTE` present.
- Row-by-row check of the pasted table vs context/reports/CTX-AUD-B036-ONS.md: all 22 words match (live film 250.733–257.433, cut onsets 238.38–242.82, "again." and "perpendicular to the last two" marked not in cut, second "the" 242.68 reused). All 7 finding bullets match the report's findings (voice span, added clause, "We" ASR artifact, cut-onset reuse, no pulses, voice, music).
- jobgrowth: 8 commits, 76 added / 20 removed, beat growth 4033 bytes, last commit 1.4 min before check. Nothing missing — no re-paste needed.

STATS new_items=29 sourced_items=29 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

CLAIMS:
1. All 22 word-onset rows from CTX-AUD-B036-ONS.md are in B036.md ## AUDIO table — src: commit d10e9c2 patch (GitHub API); branch HEAD contents B036.md 289 lines.
2. All 7 finding bullets present with src + pass: CTX-AUD-B036-PASTE + maturity: raw — src: d10e9c2 patch.
3. Pasted values match the report exactly (live 250.733–257.433; cut 238.38–242.82) — src: CTX-AUD-B036-ONS.md table vs B036.md lines 134–169.
4. Job has 8 commits, 76 added lines, beat growth 4033 bytes — src: jobgrowth.py --job CTX-AUD-B036-PASTE.
5. No new research; paste-only per the job objective — src: jobs/ctx/2210.md objective.
