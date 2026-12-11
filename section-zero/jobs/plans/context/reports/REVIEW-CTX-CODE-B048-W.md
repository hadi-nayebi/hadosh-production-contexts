# REVIEW-CTX-CODE-B048-W — review of CTX-CODE-B048-W (row 2091, beat B048, pass CODE)

Reviewer: REVIEW-CTX-CODE-B048-W-RW (ravi), 18:13–18:17 EST. Block written + committed first (7bba298), then verified by sed under assets-intake/workshop/. json_writes=0.

## Verdicts (5 sampled PICTURE bullets in B048.md)
1. Entry switch — ending.py:135 `if t>=entry_start:im=enter(im,min(1,(t-entry_start)/entry_duration))` — **OK**
2. Lighting — beat file cites entry.py:105,109: formula at :109 ✓, but light dir (−.5,.86,−.41) is at **:107** — **WRONG** (cite off by 2; report's own bullet cited 99-100, off by 10)
3. Void look — weights :24 ✓, coeffs :26 ✓, but base BGR (9,7,5) is at **void_scene.py:27**, outside 23-26 — **WRONG** (off by 1)
4. The dot — r at :29 ✓, but glow [123,174,142] at **:37** and disk [193,221,195] at **:38**, not :33/:35 — **WRONG**
5. Beat note — beat_notes.py:24 id '44' "Step through the screen", [39.56,43.28], text matches — **OK**

verified_ok 2, verified_wrong 3 → effective: no (CTX.md: off-by-a-few = WRONG). Values themselves are all correct; only cites are off. The W worker flagged all three defects itself but pasted them unchanged.

playbook fix: CODE-W brief — when the W half's own sed shows a cite is off, it must correct the line number in the pasted bullet (keeping the claim text verbatim) and log the correction, not paste the known-wrong cite for the reviewer.
