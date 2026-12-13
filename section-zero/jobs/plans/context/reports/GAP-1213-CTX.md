# GAP-1213-CTX producer report 2026-12-13 12:19 EST (row 17251)

## STATS
- Beats: B095.1, B095.2, B095.3 (next counted gaps after B092-B095 counted 0); gap lines touched 9; gaps_closed=0; re-anchored=9; build-owed=9 (all stay OPEN honestly, L-573 no fake-close).
- Counted gaps before->after: 3/3/3 -> 3/3/3 (completeness.py --gaps); plan_ready unchanged no/no/no.
- Stale fm fixed: B094.3 gaps_open 21->0, B094.6 3->0, B094.7 2->0 (completeness.py --gaps --fix-fm). json_writes=0.

## CLAIMS
- B095.1/B095.2/B095.3 gap-voice + gap-staging-window (plans/context/B095.1.md:26) re-anchored to owner row 11822 TX-U11-LOCK status: pending src plans/jobs/ctx/11822.md:7; locked lines src plans/context/units/unit-11/TRANSCRIPT_LOCKED.md:11; proof owner ravi (row 11822), dl 2026-12-13 13:17 EST.
- B095.1/B095.2/B095.3 gap-picture re-anchored: storyboard row 11832 UPDF-MATCH-U11V1 status: done src plans/jobs/ctx/11832.md:8, film picture owed after SKEL row 11822 pending src plans/jobs/ctx/11822.md:7; proof owner ravi, dl 2026-12-13 13:17 EST.
- No landed take/window/frames claimed; no waiting_dl in touched beats; row 11822 not in NOEMA_NEXT.md.
