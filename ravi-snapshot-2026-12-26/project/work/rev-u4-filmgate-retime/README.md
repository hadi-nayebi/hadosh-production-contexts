# REV-U4-FILMGATE-RETIME (Dec 26 2026) — verdict: shortcut

Independent probes on an isolated copy tree (film_gate.py + retime_record.py + kit/retime_scene.py copied to
/tmp, real files never touched): from PROJ `python3 work/rev-u4-filmgate-retime/probe.py` -> probe.log.
Census: from PROJ `python3 -c "import glob;print(len(glob.glob('draft/u*/c*/retime.json')))"` -> census.log
(no live retime record exists yet, so the fix lands before first real use).

Verified right: good record 1962->1950 with pauses [[119,-9],[1290,-3]]; source_span c01 1-671->1-680,
c02 672-1286->681-1298, c03 1287-1950->1299-1962 (matches draft/u4/chunks.json); wrong --expect, swapped
src/out, missing src, no report (unretimed out), src edited after report, float pause frame and pause
frame 0 all refuse by name, nothing written. Builder logs: selftest ALL PASS 608/608, U3 required checks
SAME 12 DIFF 0 (work/u4-filmgate-retime/). Double-retime through kit/retime_scene.py itself is refused by
its scene['retime'] assert, and the documented --expect 1950 refuses a 1950->1938 second application.

MUST-FIX 1 (a/c, provenance not bound at production time): retime_record.py hashes src/out at record time
and trusts report + mtime order for the src->out link. Probe: out replaced by unretimed bytes (or edited)
after the report, newer mtime, still writes a record (rc 0); src replaced with restored old mtime also
passes. The gate then passes a compare for a blend never proven retimed from the GEN source. The builder's
named limit covers only src replacement and proposes a between-units job; the out side is unnamed and is
the ordinary accident (rebuild/manual save overwriting the retimed copy path before recording). Fix:
kit/retime_scene.py writes src_sha256 and dst_sha256 into its report (dst hashed after save; report
written/rewritten after save), retime_record.py refuses by name when either file's hash differs from the
report; selftest plants out-replaced, out-edited, src-replaced-old-mtime. Birthplace: brief scoped the
record to film_gate acceptance and left the producer (retime_scene) unbound; lesson folded into
worker_build rule 7.

MUST-FIX 2 (a/c, intended edit list not pinned): --expect pins only the total. Probe: pauses [[119,-12]]
and [[500,-9],[1290,-3]] both write records at --expect 1950; the gate maps coverage through the wrong
list and passes, picture trimmed at the wrong point vs narration. Nothing checks the record's pauses
against the declared basis (draft/u4/chunks.json / DRAFT-METHOD [[119,-9],[1290,-3]]). Fix: the documented
record command pins the intended pauses from that independent source (e.g. retime_record.py --pauses
'[[119,-9],[1290,-3]]', refused by name on mismatch, DRAFT-METHOD updated), selftest plants same-total
wrong-point pauses. Duplicate pause frame [[119,-9],[119,-3]] is the same class and is refused by the pin
on the documented path.

ARCHIVE: (1) draft-selftest wall 291 s incl. cpulock wait vs ci.py budget 300 s: budget starts after
cpu.lock is held (kit/ci.py serial timeout), so runtime < 291 s; film_gate draft/still always admit and
only log CI state, delivery reads film-checks not CI, so a timeout reddens the CI signal but blocks no
draft or delivery (pipeline freeze). Dropped, remeasure/split between units if it tips. (2) Gate does not
verify produced_by / retime_report_sha256: a hand-written record with matching hashes passes
retime_problem. Forgery, not accident; cross-chunk copy is refused by unit/chunk + output hash; gates are
accident guards, never forgery-proof. Dropped.
