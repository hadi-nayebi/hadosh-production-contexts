# REVIEW-ALT-UX-2223 (row 5546) — worker ALT-UX-2223 row 5426, beat ALL
Verdict: effective yes. FIX-2155: 6 new sourced behaviours / 0 duplicates close the named gap (Hadi 22:23 big pop-up "garbage UX", FIX-2258): lettered circles, fork cue, rejoin cue, placement, idle dim, hold-keep. No -R redo.
1. ok no A/B pop-up/card/chip row: live.js alt UI is only #ml-altc circles (work/alt-wt/system/compiler/v2/live.js:122-154); ml-card is the changelog, not A/B.
2. ok lettered circles A/B/C, label=tooltip/aria, default filled: live.js:140-141 cur fill, 625-629 letter/title/aria-label.
3. ok fork: CUE=5 (live.js:561), ring+ceil number on current/default (646-649, altTick fork window), tap=altSwitch at G.fork, no tap=default plays (611).
4. ok rejoin: 5 s window, seen tick .ml-as (149-151,628-629), tap other=fork-BACK, BACK=4 (561,612-613), no tap=continue; altSkipFork suppresses re-cue.
5. ok placement: portrait after beat label in control row (altPlace 580-584); landscape right-margin row / column if >=46px / bottom margin / tight 26px 80% bottom-10% corner (588-597,140).
6. ok idle nearest group dim (altNear, .idle opacity .62) + all-watched hold HOLD=600ms -> ?pick=group:option (561,599-606,633-637). ALT-SELECT rows 5377,5440-5445,5455-5457 all waiting-hadi, parked, never blocking.
7. ok stills fork_390_v3.png (780x1688) + fork_land_v3.png (1688x780): filled A with countdown 3 + B circle in control strip / right letterbox column, no pop-up, no overlap with video frame.
8. ok jobgrowth ALT-UX-2223: 1 commit, +32 lines (ledger 849a56f) — not ceremonial.
wrong (1, documentation only): VARIANTS.md:60-61 says fallback 28px, visual 28-34px, tap 40x44; code is tight cue 26px, visual 28 idle/32 cue, tap 44x44 (live.js:134-140); altPlace comment :577 also says 28px. Job file's 26px is correct. Fix doc numbers at next VARIANTS touch; no UX effect.
Unverified (zero GitHub, disclosed by worker): staging commit bf3a241 on muse/sz-next, validator 0 errors, identity 12/12, tap-flow tests, GitHub Pages URL not opened.
playbook fix: VARIANTS.md UX numbers must match live.js CSS (26 tight / 28-32 visual / 44x44 tap) — correct at next touch.
STATS new_items=6 sourced_items=6 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
