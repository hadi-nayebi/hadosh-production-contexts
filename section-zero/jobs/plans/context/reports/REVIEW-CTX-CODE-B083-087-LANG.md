# REVIEW-CTX-CODE-B083-087-LANG — reviewer REVIEW-CTX-CODE-B083-087-LANG-RW (ravi), 18:20–18:24 EST
Worker job CTX-CODE-B083-087-LANG (row 2326), CODE, ARC-12, B083–B087. Sources in ~/workspace/section-zero/assets-intake (wc -l: INTAKE.md 303, computer/review-clock.json 166, computer/language_space.py 192).

1. OK — INTAKE.md L269–273: B083 536.900, B084 543.900, B085 550.567, B086 557.900, B087 563.833 exact.
2. OK — review-clock.json L136–166: 70=7.0, 71=6.4, 72=7.333…, 73=5.933…, 74=5.9 exact (entries at L138–156, inside cited range).
3. OK — language_space.py:144 `show=ease(t,.035,.12) if i==0 else ease(t,.40,.50)`, :150 label ['boat','barco'] exact lines.
4. OK — language_space.py:14–15 LANGUAGES (12 names), :24–31 MAP={…} authored positions, exact.
5. OK — language_space.py:156 'English word relationships', :158 ('man','woman'),('king','queen') exact.

Rows in beat files: 18 PICTURE rows present (B083 5, B084 4, B085 4, B086 3, B087 2) + 1 OPEN per beat, matches report.
verified_ok 5 · verified_wrong 0 · effective: yes (CODE rule: 0 wrong, rows in beat files).
Flipped raw→checked (claim-backed): code_beat ×5, events B083–B086, objects B084, unused_code B087 (10 rows). camera/colours/emphasis rows + OPEN gaps stay raw (not verified by these claims).
playbook fix: CTX.md CODE line — add "map code beat → our beat by matching review-clock.json durations to INTAKE cut-start deltas; record Δ and flag ⚠ >0.1 s" (worker's defect, confirmed useful: 3 of 4 exact, B084 Δ0.267).
