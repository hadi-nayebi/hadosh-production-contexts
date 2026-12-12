# REVIEW-CTX-W-B107 — review of CTX-W-B107 (row 0122, B107 W pass, ARC-16)
23:25–23:27 EST. Block written first into jobs/ctx/0122.md, then verified.
1. INTAKE.md:293 → B107 727.633, voice93, onset 729.733, ncc 0.984 — ok
2. Grounded-Narration.txt:115 + final_script.json:1215-1224 → text word for word, dur 8.4, start 825.36 — ok
3. rel/timeline.json:2894ff + five/five/timeline.json:2786ff → clip "93" 8.4 s, offset 163.8, voice_start 0.98, source 0.0–4.5, identical — ok
4. rel/timeline.json → "bank." 1.72–1.96, "river," 4.16–4.34 — ok
5. spec.json:533-537 12:15.600–12:24.000; rel/README.md:19 stops on bank question at 12:24.400 — ok
verified_ok 5, verified_wrong 0, new_items 8, duplicates 0, gaps_closed 2 (gaps[0] W intake unread; narration src none) → effective yes (FIX-2155: new sourced facts closed named gaps).
Beat file: rows 29–32, 35 in context/B107.md raw→checked.
Caveat: worker never committed (18:33 rate-limit HARD STOP); this commit carries the job + report files only, B107.md + worker report still need their own sync.
playbook fix: none — cites were exact file:line; no defect found.
