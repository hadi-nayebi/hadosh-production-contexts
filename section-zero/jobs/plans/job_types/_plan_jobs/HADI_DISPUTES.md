# HADI_DISPUTES.md — escalated severity disputes (Hadi decides)

Rule (Hadi 2026-12-15 18:48, supersedes 18:33): the reviewer brings problems only, no severity; the owner
assesses first (`major` = fixed now, no agreement needed; `minor` needs the reviewer to agree, else the
reviewer's major stands). A line comes here only if the owner refuses to fix after a reviewer `hold`
(`dispute_state.py <TYPE>` shows it disputed). Other lines keep moving.

Entry format (one block per line):
- <TYPE> r<N>-<k> — reviewer <ravi|noema> says major|minor L×I=s (evidence) · owner says major|minor L×I=s (evidence)

Hadi's ruling, written under the entry (read by dispute_state.py):
- <TYPE> r<N>-<k>: hadi major|minor <message ref>

## Open

_None._
