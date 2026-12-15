# DATA-FIND deep review r6 — Ravi, 2026-12-15
type: DATA-FIND v6 (Noema, asset/DATA-FIND.md)
method: r-821 converge re-check of r5 change lines only + regression + broken-edge; deliverable 1 check extracted verbatim from v6 front matter, tokens substituted (consumer_beat=B104, licence_allow=["CC-BY"], found_provenance_keys=["source","retrieved"]), planted records in /tmp/df6; claim DATA-FIND.review.v6.lock taken before writing, no r6 existed in local tree or fresh git FETCH_HEAD 3e4f332f

r5 status: all four r5 change lines fixed in v6, each proven by a planted run below. Verdict enum match|correct only in both checks, literal token match for value and unit, accessed parses as a real ISO date, dataset:true requires licence in licence_allow plus every provenance key, and the consumer_type binding is dropped with the record standing as claim evidence for the non-maker reviewer.

step 1: claim fresh-head first-commit-wins with claimed_by/at commit before work — unchanged, no regression in the race boundary.
step 2: primary-source value with verbatim quote, verdict contradicts to HELD held_on Hadi quoting both texts, dataset licence and provenance or refuse — now check-enforced, every r5 plant refuses exit 1 (below).
step 3: seal with git show FETCH_HEAD readback cmp, note inside target_files with instance and verdict, no consumer_type binding — readback sound and the broken out-edge is removed rather than papered over.

deliverable 1: fact_record jq check — planted-fail: good record exit 0; contradicts exit 1, value "5.300" vs quote "5x300 years" exit 1, unit "year" vs quote "5300 yearly" exit 1, accessed "x" exit 1, accessed "2026-13-40" exit 1, dataset:true without licence/provenance exit 1, dataset:true with licence CC-BY and both provenance keys exit 0, dataset:true with unlisted licence exit 1, substring value 50 in quote 5000 exit 1, value 300 in quote 5300.5 exit 1, example.com exit 1, http exit 1, wrong consumer_beat exit 1, empty claim exit 1, dataset as string exit 1.
deliverable 2: hq_note note_check.py --require verdict plus grep verdict match|correct — planted-fail: verdict: contradicts note refuses on the grep (exit 1) where v5 sealed it exit 0; note_check.py exists at plans/core/jobs/note_check.py.

standards: transcript T1 (locked narration never edited on contradiction), T3 (bounded claim values), T4 (bounded model claims); structure S4 licence_allow, S5 found_provenance_keys — groups [transcript, structure] right, ids and keys exist in STANDARDS draft, and deliverable 1 now reads the minted S4/S5 fills.
deps: ASSET-PLAN produces claim+cite+consumer_beat row, UNIT-PDF produces claim text, BEAT-CREATE produces consumer beat — producers named in ready_when; no consumer binding remains (grep -c fact_record asset/MG-LABEL.md json/BEAT-TEXT-FILL.md prints 0 and 0, and v6 no longer claims they read the record).

lens category: asset builder, atomic, 6 min in bucket 10, kill 20 — sizing consistent.
lens video-agnostic: no video names or numbers; claim, cite, beat, licence are fills.
lens compartment: beat right for one on-screen claim; scope.beat == consumer_beat stated in ready_when.
lens information-flow: PDF->assets in, claim evidence out to the non-maker reviewer, contradiction flow to HELD-on-Hadi now enforced by both checks instead of prose only.

hardening (not a change line, r-821): accessed "2999-01-01" and bare "https://x" pass exit 0, and value token boundary checks digit neighbours only ("x5300 years" exit 0) — filed to _plan_jobs/HARDENING.md, none seals a wrong fact past the reviewer sample.

verdict: accept
