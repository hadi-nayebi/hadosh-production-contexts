# REVIEW-CTX-CODE-B006 — reviewer ravi, 2026-12-11 18:14–18:20 EST

Worker: CTX-CODE-B006 (row 2121, B006, CODE). Review block written first (commit ed9b319), verification agreed — no amend.

VERDICTS:
1. ok — review-opening.json (GitHub section-zero/opening-1d, R-093) lines 47–52: B006 "Find the next move", startFrame 609, endFrameExclusive 717, narration exact.
2. ok — opening/screen/render.py:21 `if 60<=i<675`, :37 `strength=np.clip((675-i)/7,0,1)` smoothstep → fade 668–675.
3. ok — render.py:12 'LLM' DejaVuSansMono-Bold 121; :16 colour [179,245,224].
4. ok — pages/render.py:6 TURNS=[(170,203),(185,216)]; :30 `170<=i<=235`; :32/:35 `i>=192` ENGLISH — all before 609.
5. ok — axes/labels.py:87 flat 4000–6721, :113 spatial 6721–7859 (cumulative master base).

verified_ok 5, verified_wrong 0. effective: yes (CODE rule: ≤1/5 wrong, PICTURE rows in B006.md, cites verified). events_added 0 per report; gap recorded (fork diagram unbuilt in these scripts).

playbook fix: CODE brief should say review-opening.json (R-093) is GitHub-only — fetch via gh.py contents API (its print truncates at 20,000 chars, so decode the body in-process), not `find` in assets-intake (slow, absent).
