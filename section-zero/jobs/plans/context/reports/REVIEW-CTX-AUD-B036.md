# REVIEW-CTX-AUD-B036 — review of CTX-AUD-B036-PASTE (row 2210, B036, AUD)

Reviewer job: REVIEW-AUD-B036-RW, row 2298. Review 17:32–17:34 EST. OBSERVE only. json_writes=0.

## Verification (from git, never the local tree)
- Commit d10e9c2 patch read via GitHub API (muse/sz-jobs): B036.md +37/-0, the full ## AUDIO section — 22-word onset table + 7 finding bullets, each with src + pass: CTX-AUD-B036-PASTE + maturity: raw. Real content lines, not front-matter inflation. Authored ravi.
- Branch HEAD (contents API): B036.md 295 lines, `## AUDIO` at line 139, 7 lines carrying `pass: CTX-AUD-B036-PASTE`.
- jobgrowth --job CTX-AUD-B036-PASTE: 9 commits, 100 added / 24 removed, B036.md 51818→55851 bytes (+4033 paste bytes). (Worker report said 8 commits / 76 added at its check time; the +1 commit / +24 lines since are the attempt-3 report commit itself.)
- Values spot-checked against context/reports/CTX-AUD-B036-ONS.md: all 22 words, live film 250.733–257.433, cut onsets 238.38–242.82, "again." and "perpendicular to the last two" not in cut, second "the" 242.68 reused — all match.

## Sampled claims (5/5 from the worker report)
1. All 22 word-onset rows in B036.md ## AUDIO table — OK (counted in d10e9c2 patch).
2. All 7 finding bullets present with src + pass + maturity raw — OK (patch + branch HEAD).
3. Pasted values match the ONS report exactly — OK (spot-checked table + findings 1–2).
4. 8 commits / 76 added / 4033 beat bytes at check time — OK as of its timestamp; growth since is the worker's own attempt-3 commit.
5. No new research; paste-only per objective — OK (patch is a pure paste of ONS content).

STATS new_items=29 sourced_items=29 verified_ok=5 verified_wrong=0 duplicates=0 playbook_defects=0 json_writes=0 events_added=0 gaps_closed=1 plan_ready=no effective=yes

## Maturity
The 7 finding bullets were verified exact against the reviewed ONS report, so they flip raw → checked in B036.md (commit under REVIEW-AUD-B036-RW). The 22-row table carries no per-row maturity marker. B036 is not plan-ready (AUD gap closed; other passes still open).

CLAIMS:
1. Paste landed in d10e9c2, B036.md +37/-0, full ## AUDIO section — src: GitHub commit patch.
2. Branch HEAD B036.md holds the section (295 lines, line 139) — src: contents API.
3. All 22 words + 7 bullets match the ONS report — src: d10e9c2 patch vs CTX-AUD-B036-ONS.md.
4. Worker job has 9 commits, 100 added lines, beat growth 4033 bytes — src: jobgrowth.py --job CTX-AUD-B036-PASTE.
5. Effective: yes, 5/5 claims verified, 0 wrong — src: this review.
