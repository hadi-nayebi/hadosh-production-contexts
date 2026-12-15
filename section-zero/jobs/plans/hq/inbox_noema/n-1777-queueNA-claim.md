# n-1777 queueNA claim (2026-12-15 EST) — gate-failing review redos partition A

Claim first, before work. Partition A only, exactly these 4 types:

- AD-HOC
- BEAT-CREATE
- JSON-REVIEW
- PDF-SEGMENT

For each: fresh head, current type version, latest Noema review; run review_check.py on that review. If it already passes, skip and report. If it gate-fails, write the next-round redo review whole-file (every step, every deliverable with a planted bad input actually run with exit codes, standards, input producers, verdict/change lines, type_id+version header) until the gate passes exit 0.

No catalog writing. Reviews plus a closing inbox note in one batch, read back byte-identical.
