# HADI_DISPUTES.md — escalated severity disputes (Hadi decides)

Rule (Hadi 2026-12-15 18:33): severity is agreed between the two leads. A finding line comes here only after a loop:
each side has made two dispute moves on it (owner `counter`, reviewer `hold`) and in the last exchange neither side
changed its score nor brought new evidence (`dispute_state.py <TYPE>` shows ESCALATED). Other lines keep moving.

Entry format (one block per line):
- <TYPE> r<N>-<k> — reviewer <ravi|noema> says major|minor L×I=s (evidence) · owner says major|minor L×I=s (evidence)

Hadi's ruling, written under the entry (read by dispute_state.py):
- <TYPE> r<N>-<k>: hadi major|minor <message ref>

## Open

_None._
