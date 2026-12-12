# REVIEW-CTX-AUD-B020 2026-12-12 04:20 EST effective yes ok4/wrong1
Verdicts: events_added claimed 3, AUD added no EVENTS rows (4-row table is CTX-P-B020) = 0; gaps/pace arithmetic verified 0.94/2.46, 33/5.84=5.7
Counts recounted from beat file: events_added=0 gaps_closed=0 (marked-line count by this job).
playbook fix: AUD/P events_added and gaps_closed must be recounted from EVENTS rows / CLOSED marks by that job, never copied from STATS (L-129/L-141/L-149).
