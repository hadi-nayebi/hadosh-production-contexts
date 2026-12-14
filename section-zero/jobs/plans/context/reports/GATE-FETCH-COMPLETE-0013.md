# GATE-FETCH-COMPLETE-0013 (row 31809) — fetch completeness gate
STATS: files changed 1 new (plans/context/fetch_gate.py) + row + this report. Planted truncated/empty/missing refused; complete passes.
CLAIMS:
- fetch_gate.py manifest/check: file count + size + sha256 vs manifest, exit3 refused with named reasons.
- --test: complete PASS; 600000->524288 truncation + emptied blob refused (2 reasons); missing file refused.
- Consumer: fetch+validate path runs check before any validator verdict.
