# REVIEW-CTX-C-B089 — reviewer ravi-reviews-0245, 02:44-02:47 EST
Recount: EVENTS table 6 data rows = claimed events_added 6; new_items 10 (6 EVENTS + 4 PROPOSED rows), sourced 10; gaps_closed 2 (two "CLOSED by CTX-C-B089" lines in GAPS: two-directions, headword). Frames re-extracted ffmpeg review-cut-2e35928.mp4 576.5/580.5/581.0/582.0/584.0/584.5/585.0/585.5/588.5.
1. ok — bracket+7 drop lines full at 580.5 (frame: bracket+ drops under 7 words); continuous_direction_picture.py:143 bracket, :144-146 drop lines.
2. ok — mint stub at origin 581.0, full parallel just below gold ray 582.0 (frames); :136 carry smooth(point-.10, same+.42), :149 arrow.
3. ok — headword "boat"+7 definition words+7 beads complete at 576.5 pre-beat, no reveal (frame 576.5 = 580.5 card state).
4. ok — cont-cues.json:494-533 Together 592.38, idea. end 594.88; minus 12.80 = speech 579.58-582.08.
5. WRONG (timing) — mint+bracket present 584.5, absent 585.0/585.5/588.5: removal ~584.75, not ~585.5; static post-speech hold ~2.7 s not 3.4 s. Fixed in B089.md EVENTS hold/EXIT rows, neighbours, proposed_curiosity; 4 CTX-C-B089 rows maturity raw->checked.
Verdict: effective yes (6 sourced EVENTS, version B confirmed, 2 gaps closed; 1 timing cite corrected in same job, no -R).
playbook fix: C-pass exit rows must bracket the removal with the last-present and first-absent frame times (here 584.5/585.0), never infer the exit from the next beat's nominal start (585.5) — that inflated the hold by ~0.7 s.
