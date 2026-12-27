# U4-COMPARE-FIX-REDO

Redo of the review must-fixes only. The scalar declaration fields were
validated by name, but the nested dicts the two head judges dereference were
not: a rod placement without its end crashed on a missing key, and a static
boat overlap without its factor crashed the same way, so no verdict or proof
could exist.

Fix in `unit4-build/compare_gen_u4.py`, enumerated from the judges' read
sites: a declared rod placement must be an object whose start and end are
finite pairs with distinct ends (the placement container itself must be an
object; no entry stays undeclared, as before). A declared boat overlap must
be an object with timing static or episode, and a static overlap must carry
a finite factor; the clearance the boat plan adds must be finite when
declared. Overlap absent or null stays undeclared, as before. Every
malformed shape refuses by name as head-geometry-refused, naming the object
and the field, with the proof written and no traceback. Booleans, strings,
non-finite and huge-integer values are not finite numbers here.

Evidence beside this file: the plant log, the live census and chunk-one
rerun log with its proof, and the backup hash. Reproduce from PROJ
`python3 work/u4-compare-fix-redo/plants_nested.py` and from PROJ
`python3 work/u4-compare-fix-redo/c1_counts.py`.
