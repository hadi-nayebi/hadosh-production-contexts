# REVIEW-REV-0813-1213 — REF-U03/U05/U06/U08/U09 (Ravi 1-in-5 recount, all rows checked)
- REF-U03 row13008 effective:yes by concurrent REV-0813 08:15 (done) — my recount confirms 17 rows/387w verbatim 17/17, 102/102 cells; not overwritten. Fill row REF-U03-R row13811.
- REF-U05 row13033 effective:yes by concurrent REV-0813 08:15 (done) — my recount confirms 11 rows/299w verbatim 11/11, 66/66 cells, beat count 11 vs stale footer 12; not overwritten. Fill row REF-U05-R row13864.
- REF-U06 row13048 ok4/wrong1 effective:no — 10 rows/202w verbatim 10/10, 60/60 cells; mismatch unknown, cells unchecked, no report. Redo REF-U06-R row13917.
- REF-U08 row13073 ok3/wrong2 effective:no — 15 rows/226w verbatim 15/15, 90/90 cells; mismatch unknown + B081/B082.3 gaps unexplained, no report. Redo REF-U08-R row13970.
- REF-U09 row13088 ok4/wrong1 effective:no — 12 rows/193w verbatim 12/12, 72/72 cells; mismatch unknown, cells unchecked, no report. Redo REF-U09-R row14023.
Standard conflict named: REV-0813 accepted 'mismatch unknown' skeleton as effective:yes for U03/U05; REV-0808 and this recount count it wrong/incomplete for U06/U08/U09. Fill rows make the outcome identical either way.
playbook fix: REF skeleton rows must name context/reports/<JOB>.md in the objective and label unchecked cells 'unchecked', never 'missing', until beat file/PDF/JSON/audio was actually checked; one lane-wide ruling on mismatch-unknown vs effective.
