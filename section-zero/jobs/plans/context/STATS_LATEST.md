# CTX stats — 14:50 EST (loop run 14:42 cycle)
- STATS rows: 72 (2 added 14:50 by REVIEW-CODE-B047-RW) · median 1.6 min · effective 54/72 = 75% · sourced 1397 (reviewer-counted) · wrong 10/339 = 2.9% · json_writes since 12:01: 0 · events +161 · gaps closed 171 · authority_read y 28/70 · plan-ready 0/15
- RUNNING now: 3/8 (2094 flipped done 14:50) (2091 CODE-B048-W, 2092 REVIEW-CODE-B040-RW, 2093 REVIEW-CODE-B046-RW, 2094 REVIEW-CODE-B047-RW spawned this run)
- This run: 1 reviewer spawned (row 2094, B047 R+W). Rows 2074–2077 flipped RUNNING→pending (timed-out 14:45): their agents returned incomplete with verification done but no STATS rows; partial verification saved in context/REVIEW-PARTIAL-1445.md for the retry reviewers. Noema pull NOT run this cycle (time cap) — next run picks it up.
- Families (job-list rows): CODE done 18/pending 21/running 1 · DOC done 2/pending 5 · REVIEW done 25/pending 5/running 3 · C done 7/pending 121 · S done 4/pending 120 · CPT done 9/pending 1 · W done 18 · H done 4 + 74 partial · L done 4 · STYLE done 3 · G done 2 · P done 1 · AUD/ASSET done 2 each · HAND pending 122.
- Sources in B*.md: live 16 · cut 62 · intake 29 · code 224 · git 1 · Doc 36 · chat 39 · memory 256 · none 430 · other (file cites) ~700. Intake folders: count from SOURCE_MAP, not tallied here.
- BLOCKERS.md 14:47: S blocked 120 (needs C+W 74, C+W+H 32, C 11) · W2 blocked 106 (needs W) · H2 blocked 35 (needs H) · N+A blocked 84 each (needs neighbour S) · CPT-MERGE blocked 1 (needs 1 CPT part).
- No new proposed_jobs for HQ this run. No P148/P150 re-proposal.

- Update 14:51: reviewer REVIEW-CODE-B047-RW done — B047-R and B047-W both effective yes, 0 wrong. Flag: parent row 2023 (CTX-CODE-B047) was flipped plain done by the W worker before STATS rows existed and has NO STATS row of its own — needs an HQ/dispatcher decision (parent STATS row or accept half-rows only).
- Noema: pull_hq.sh ran but drive_fresh.json was not found under hq/ afterwards; no n-03x message checked this run — retry next cycle.
