# CTX-CODE-B006 report — B006 "Find the next move" (attempt 3)

CODE pass, 2026-12-11 17:22–17:25 EST. Attempts 1–2 were cut off by dispatcher timeout with no paste; jobgrowth before this attempt showed 3 commits, 0 beat growth. This attempt pasted from scratch.

Sources: review-opening.json (R-093) B006 frames 609–717 @30 fps = 20.3–23.9 s; opening/screen/render.py, opening/pages/render.py, opening/axes/labels.py, opening/mix.py (all read in full); opening/README.md; INTAKE.md:113.

Findings: the beat's one code event is the CRT LLM lettering fading out over frames 668–675 (22.27–22.50 s), giving way to the fork. Dictionary leaves (turns 170–216) and ENGLISH flight (from 192) are all before B006. Ceramic axis labels run on the cumulative master (frames 4000–7859), a different frame base — no label action in B006. Audio is the whole-film mix (score −19 dB then ×0.5); B006 voice stem clean-dialogue.wav 20.3–23.9, ncc 0.998. The branching diagram itself is built by no script in this pass — recorded as an OPEN gap.

STATS new_items=10 sourced_items=10 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

CLAIMS:
1. B006 spans review-opening.json frames 609–717 (20.3–23.9 s), narration "Before the answer appears, try to find the next move." — src: section-zero/direction/editable-cut/review-opening.json:47-52
2. LLM matte fades out frames 668–675 (22.27–22.50 s) via strength=(675-i)/7 — src: opening/screen/render.py:21,37
3. "LLM" lettering is DejaVuSansMono-Bold 121, mint BGR (179,245,224) — src: opening/screen/render.py:12,16
4. Dictionary leaf turns (170,203)/(185,216) and ENGLISH flight (from 192) all precede B006 — src: opening/pages/render.py:6,30,34
5. Ceramic labels run on master frames 4000–6721 flat / 6721–7859 spatial, not the opening clip — src: opening/axes/labels.py:87,113
