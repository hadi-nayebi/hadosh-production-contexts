REV-SYS-REWORK-GATE-VOCAB-FIX — verdict: shortcut (17:49 EST Dec 25 2026)
Held: test_rework_gate.py ALL PASS 137 (identity harness, cpu.lock). 13/13 own jobsdb.validate mutants killed:
M1 no vocab 34 FAIL, M2 casefold 5, M3 scheduled exempt 31, M4 lists exempt 14, M5 widen 3, M6 id dropped from msg 34,
M7 None ok 8, M8 historical exempt 7, M9 any-token 18, M10 running-only 31, M11 bool ok 2, M12 no repr 23, M13 narrow (drop research+build) crash/FAIL.
research+build keeps old claim-gate rows; decided refusal rows named; VOCAB_TYPES set-equality ties to jobsdb.TYPES.
Hole: the two consumers now disagree and the test says they agree. focus.gated_ready launch-orders non-vocabulary types
('Research + Build', lists, 'Build', None, 'build+review', '' ...) whenever claim_proof has no focus problem, while
jobsdb.validate refuses them at every status. In the 4872-cell enumeration 798 cells have launch=True and validate raising;
the final chk still prints 'gated_ready == validate predicate'. Docstring/comment claim 'the focus predicate still fails
closed on the in-memory shape' is false for single-boundary (and class-complete) rows; the old gated_ready!=[] reference
for single-boundary non-vocab spellings was dropped with no replacement assertion, contradicting self_review
'no launch-order case lost (gated_ready assertions kept on every spelling)'.
Live risk: none — validate refuses such types at scheduled, so the register cannot hold one; CI is not blocked (test green).
