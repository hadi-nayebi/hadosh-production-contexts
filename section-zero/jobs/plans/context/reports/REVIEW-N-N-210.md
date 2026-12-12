# REVIEW-N-N-210 — review of Noema row N-210 (W, B066)

Reviewer: REVIEW-N-N-210 (Ravi), 2026-12-11 19:56 EST. Verdict: **4 ok / 2 wrong, effective no**.

## Plain fact first
The beat file's `## NOEMA` section contains **no bullets citing N-210**. The only N-210 material in `plans/context/B066.md` is the counts line: "N-210 W 16:53–16:54 · new 3 / sourced 3 · gaps_closed 1 · authority_read y · pending-review (src n-048)". Noema's N-210 job doc is not on this machine (her docs live on `muse/sz-noema-ctx`, 740 files, not yet integrated into sz-jobs), so the 3 claimed items could not be checked against her own text. Only the counts line and the primary sources were verifiable; no claims were invented.

## Verdicts (6 checked against beat file + primary sources)
1. **OK** — W pass, B066, 16:53–16:54, 1 min: STATS-NOEMA.csv row N-210 and the B066.md counts line agree.
2. **OK** — json_writes=0: STATS row says 0; B066.md is OBSERVE-only context, no JSON touched.
3. **OK** — plan_ready=no: STATS row says no; B066.md front matter `plan_ready: no`.
4. **OK** — authority `computer/` is the primary source for B066: SOURCE_MAP.md rows 21–22 name `computer/` (R-159 `direction_details.py`) for B055–B067 and `grounded/` + `computer/` voice58–69 for B064–B067; the package exists in `assets-intake/computer/`; `home_space.py:7` lists 12 HOMES with floor area + age and `area_age` — exactly B066's subject ("compare homes by floor area and age", final_script.json:655, narration already verified verbatim by REVIEW-N-N-191).
5. **WRONG** — new 3 / sourced 3 items in the beat file: zero N-210-tagged rows exist in B066.md (no PROPOSED row carries pass N-210); the n-048 bullet itself says rows N-209..N-215 are "Missing … below exact from job docs". The 3 items were never pasted.
6. **WRONG** — gaps_closed 1: B066.md has 1 OPEN gap (thirteen-arrow, from CTX-ARC-TAG-1716) and no gap closed by N-210; `gaps_open` is still 1.

## Effective: no
CTX.md effective rule needs sourced ≥3 in-file + ≥1 event/gap + wrong ≤1/5. In-file sourced items = 0, no gap closed, wrong 2/6. A W job whose rows never landed in the beat file is not effective, whatever its filed counts say.

## Playbook fix
MERGE-1830 folded only a counts line for N-210 into B066.md — no claim bullets, no rows. A Noema row counts as filed only when its claim bullets (or pasted rows) are in the beat file; a counts-only fold leaves the reviewer nothing to verify and the next lane nothing to build on. Do not count N-209..N-215 as filed until their rows land in B066–B068.md.

## STATS-NOEMA.csv row N-210 updated
verified_ok 0→4, verified_wrong 0→2, effective pending-review→no. Filed counts (new 3 / sourced 3 / gaps_closed 1) left as filed; the verified gaps_closed is 0.
