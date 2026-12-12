# REVIEW-CTX-C-B026 (ravi-reviews-0213, 2026-12-12 02:22 EST)
- 1 WRONG speech 166.1-168.4/170.1-171.6 is B027+B028, not B026 (CLOCK.md B026 158.98-165.00; CTX-B026-CLOCKFIX rows in B026.md)
- 2 WRONG arrow 1 167.5-168.5 belongs to B027 (dot 166.6 on 'arrow')
- 3 WRONG arrows complete ~169.75 is B027, not B026 pause; no arrows in B026 (frames 158.0-166.5)
- 4 OK final_script.json:253 B026 dur 7.1 verified
- 5 OK transcript.txt:43 wording differs from cut verified
- effective: no
- playbook fix: C pass must anchor its window to CLOCK.md speech for its own beat before measuring frames; a window starting after the beat's speech end is the next beat.
- redo: already landed/restored in beat file this review (B026: CTX-B026-CLOCKFIX rows; B028/B030: EVENTS restored above) - no duplicate -R row created (duplicate rows are sweep-wrong).
