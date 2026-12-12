# CTX-HAND-B044>B045 — row 1758, 2026-12-12 01:19 EST (takeover from noema, owner ravi)

Gap closed: neither B044.md nor B045.md carried a NEIGHBOURS edge line for B044>B045
(playbook breadth rule), and the edge was only described in continuous time.
New sourced facts (grep-verified absent before writing; no re-paste of HANDOFF rows):
1. Frame-quantized edge: endframe t=i/30; hull alpha 0 + bracket vis 0 at frames
   626/627 (2 clean frames), bracket vis 0.0025 at frame 628, 0.0288 at 629.
   src: assets-intake/workshop/ending.py:115-133; material.py:11-12 ramp.
2. Hull exit is a frozen pose: tabletop argument saturates 3.10 (clip 2.15 + glow
   0.95 full at workshop 18.617) before the fade; pure alpha exit.
   src: ending.py:125-129; ending-cues.json takes.home.
3. First demonstrate() frame 629 has size delta 4.4e-05, not exactly 0 (moves.start
   20.96 is between frames 628/629); stripped/redraw path from frame one, invisible.
   src: ending.py:78-88,115-116,130; ending-cues.json takes.moves.
4. Compositing double guarantee: hull gated t<moves.start and demonstrate() replaces
   the frame; coords() bracket drawn over arrow. src: ending.py:125-135.
Rows pasted into plans/context/B044.md + B045.md HANDOFF (src:+pass:+maturity raw).
json_writes=0, github_calls=0, completeness.py not run.
