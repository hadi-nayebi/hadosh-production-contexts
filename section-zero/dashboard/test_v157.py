# v157 planted: staging batch vs first-landed, stale staged verdict, ESC total,
# jobs view drift face, noema HQ-msg unit, REF cells/stale label, UPDF desc-ahead.
import pathlib, re
D=pathlib.Path(__file__).parent
c=(D/"collect.py").read_text(); u=(D/"unit_pipeline.py").read_text()
assert "VERSION = 157" in c
assert "no NEW beat first-landed" in c and "stage batches still landing" in c
assert "STALE read (staging head" in c and "re-read before any promotion verdict" in c
assert "esc_overdue_strategy" in c and "recomputed unclaimed overdue above governs" in c
assert "CTX_JOBLIST view stale since" in c and "files govern" in c
assert "HQ messages from Noema in last hour, not jobs done" in c
assert "ref_cells_ok" in u and "cells ok" in u and "REF stale" in u
assert "desc_ahead_chip" in u and "desc_ahead_chip" in u
# planted arithmetic: last batch after live, ahead empty -> label must not say no batch
assert not ("no landed stage batch" in c and "last_stage_batch" not in c)
print("test_v157 PASS")
