# CND-4: JSON-M lessons condensed (9 lesson rows / 7 jobs, 04:37–05:27 EST 2026-12-11) · J0169 P115
1. **PLAYBOOK CHANGED** (`plans/playbooks/JSON-M.md`, edited in place):
   - Duration: stretch builds/merges are COMPOSITE, not JSON-M (they skewed the median to 67:59).
   - Step 2: film→node clock (node = film − 2.1333 s after 33.466 s) and **x/y tracks are absolute** positions.
   - Step 2b NEW: read what an apply/retime script part actually changes before scoping to it.
   - Step 5 NEW: JSON audit before any render (audit.py pattern); outline vs labels at motion extremes; render only flagged spans.
2. **EFFECTIVENESS** (7 jobs): effective **2** (J0119 galleon circle live; J0097 B036–040 live via J0131, set merged now) ·
   no effect **1** (J0104: film times on node tracks) · pending **4** (J0115 B082a–d in verify; J0069/J0118 values → P051-M2
   running; J0098 superseded by J0115) · faked 0. Rate 2/7 = **29%** live so far.
3. **RECURRING DEFECTS → INSTRUCTION FIX** (done above): clock confusion (J0104, 100 min lost) → step 2 · absolute x/y
   (J0097) → step 2 · partial-script assumption (J0118) → 2b · render-first checking (J0115 fix) → step 5.
4. **NEXT-RUN CHECKS:** next JSON-M row states its clock conversion; no stretch build filed as JSON-M.
5. **TIME vs TARGET:** median **67:59** (16:54–127:32, n=7) vs target 2–5 min — category misuse + render waits; the true
   single-edit median stays 0:22 (n=4).
6. **NEW JOBS:** none: COMPOSITE.md already covers builds; P100 pause rule live.
7. **TASTE ITEMS FOR HADI:** none.
CONDENSE GATE — PASS
