# QUEUE_TIERS — generated 2026-12-12 13:49 EST by context/queue_tiers.py (do not hand-edit; regenerate each run)

Slots shared (Hadi 20:07): vertical B036–B040 ≥2 · T0/T1 build ≥2 · TX transcript ≥1 (Hadi 21:10) · T2 recipe ≥1 (incl. UPDF unit-PDF creation, playbooks/UNIT.md) · UPDF-APPLY/VERIFY ≤1 slot (learning share, Hadi 13:46) · UPDF-ALT only in idle slots · T4 OBSERVE fills the rest. Claim the oldest row in a tier first.

| tier | what | open | pending | waiting-context | claimed/running | ravi | noema |
|---|---|---|---|---|---|---|---|
| T0 | SKEL — blank beat units (film grows) | 9 | 9 | 0 | 0 | 9 | 0 |
| T1 | ATOM/LAYER/TX/ALT — build from existing context (TX = transcript line atoms, playbooks/TX.md, ≥1 slot; ALT = A/B versions, playbooks/ALT.md) | 522 | 239 | 279 | 2 | 406 | 116 |
| T2 | RECIPE — rows closing plan-ready | 56 | 49 | 4 | 3 | 46 | 7 |
| T3 | vertical PLAN/EXECUTE/VERIFY | 98 | 98 | 0 | 0 | 97 | 1 |
| T4 | breadth OBSERVE | 304 | 304 | 0 | 0 | 253 | 43 |
| all | | 989 | | | | | |

waiting-context = PLAN-ATOM/LAYER rows short of context (waiting_for: names the row/gap); context/rail_scan.py resumes them each cycle when it lands.

## T0 — SKEL — blank beat units (film grows) (first 60 by row)

| row | id | beat | status | owner |
|---|---|---|---|---|
| 3294 | SKEL-B072 | B072 | pending | ravi |
| 3300 | SKEL-B073 | B073 | pending | ravi |
| 3306 | SKEL-B074 | B074 | pending | ravi |
| 3312 | SKEL-B075 | B075 | pending | ravi |
| 3318 | SKEL-B075a | B075a | pending | ravi |
| 3324 | SKEL-B076 | B076 | pending | ravi |
| 3330 | SKEL-B077 | B077 | pending | ravi |
| 3348 | SKEL-B079a | B079a | pending | ravi |
| 3354 | SKEL-B080 | B080 | pending | ravi |

## T1 — ATOM/LAYER/TX/ALT — build from existing context (TX = transcript line atoms, playbooks/TX.md, ≥1 slot; ALT = A/B versions, playbooks/ALT.md) (first 60 by row)

| row | id | beat | status | owner |
|---|---|---|---|---|
| 3115 | LAYER-B040-1 | B040 | pending | ravi |
| 3116 | LAYER-B040-2 | B040 | pending | ravi |
| 3117 | LAYER-B040-3 | B040 | pending | ravi |
| 3118 | LAYER-B040-4 | B040 | pending | ravi |
| 3119 | LAYER-B040-5 | B040 | pending | ravi |
| 3121 | LAYER-B041-1 | B041 | pending | noema |
| 3122 | LAYER-B041-2 | B041 | pending | noema |
| 3123 | LAYER-B041-3 | B041 | pending | noema |
| 3124 | LAYER-B041-4 | B041 | pending | noema |
| 3125 | LAYER-B041-5 | B041 | pending | ravi |
| 3128 | LAYER-B042-2 | B042 | pending | ravi |
| 3129 | LAYER-B042-3 | B042 | pending | ravi |
| 3130 | LAYER-B042-4 | B042 | pending | ravi |
| 3131 | LAYER-B042-5 | B042 | pending | ravi |
| 3133 | LAYER-B043-1 | B043 | pending | noema |
| 3134 | LAYER-B043-2 | B043 | pending | noema |
| 3135 | LAYER-B043-3 | B043 | pending | noema |
| 3136 | LAYER-B043-4 | B043 | pending | noema |
| 3137 | LAYER-B043-5 | B043 | pending | ravi |
| 3140 | LAYER-B044-2 | B044 | pending | ravi |
| 3141 | LAYER-B044-3 | B044 | pending | ravi |
| 3142 | LAYER-B044-4 | B044 | pending | ravi |
| 3143 | LAYER-B044-5 | B044 | pending | ravi |
| 3146 | LAYER-B045-2 | B045 | pending | noema |
| 3147 | LAYER-B045-3 | B045 | pending | noema |
| 3148 | LAYER-B045-4 | B045 | pending | noema |
| 3149 | LAYER-B045-5 | B045 | pending | ravi |
| 3152 | LAYER-B046-2 | B046 | pending | ravi |
| 3153 | LAYER-B046-3 | B046 | pending | ravi |
| 3154 | LAYER-B046-4 | B046 | pending | ravi |
| 3155 | LAYER-B046-5 | B046 | pending | ravi |
| 3157 | LAYER-B047-1 | B047 | pending | noema |
| 3158 | LAYER-B047-2 | B047 | pending | noema |
| 3159 | LAYER-B047-3 | B047 | pending | noema |
| 3160 | LAYER-B047-4 | B047 | pending | noema |
| 3161 | LAYER-B047-5 | B047 | pending | ravi |
| 3163 | LAYER-B048-1 | B048 | claimed | ravi |
| 3164 | LAYER-B048-2 | B048 | pending | ravi |
| 3165 | LAYER-B048-3 | B048 | pending | ravi |
| 3166 | LAYER-B048-4 | B048 | pending | ravi |
| 3167 | LAYER-B048-5 | B048 | pending | ravi |
| 3188 | LAYER-B052-2 | B052 | pending | ravi |
| 3189 | LAYER-B052-3 | B052 | pending | ravi |
| 3190 | LAYER-B052-4 | B052 | pending | ravi |
| 3199 | LAYER-B054-1 | B054 | waiting-context | ravi |
| 3200 | LAYER-B054-2 | B054 | waiting-context | ravi |
| 3201 | LAYER-B054-3 | B054 | waiting-context | ravi |
| 3202 | LAYER-B054-4 | B054 | waiting-context | ravi |
| 3206 | LAYER-B055-2 | B055 | waiting-context | noema |
| 3207 | LAYER-B055-3 | B055 | waiting-context | noema |
| 3208 | LAYER-B055-4 | B055 | waiting-context | noema |
| 3211 | LAYER-B056-1 | B056 | pending | ravi |
| 3212 | LAYER-B056-2 | B056 | pending | ravi |
| 3213 | LAYER-B056-3 | B056 | pending | ravi |
| 3214 | LAYER-B056-4 | B056 | pending | ravi |
| 3223 | LAYER-B058-1 | B058 | waiting-context | ravi |
| 3224 | LAYER-B058-2 | B058 | waiting-context | ravi |
| 3225 | LAYER-B058-3 | B058 | waiting-context | ravi |
| 3226 | LAYER-B058-4 | B058 | waiting-context | ravi |
| 3229 | LAYER-B059-1 | B059 | waiting-context | noema |

## T2 — RECIPE — rows closing plan-ready (first 60 by row)

| row | id | beat | status | owner |
|---|---|---|---|---|
| 3007 | RECIPE-STYLE-B001-B005 | B001-B005 | pending | ravi |
| 3008 | RECIPE-STYLE-B006-B010 | B006-B010 | pending | ravi |
| 3009 | RECIPE-STYLE-B011-B015 | B011-B015 | pending | ravi |
| 3010 | RECIPE-STYLE-B016-B020 | B016-B020 | pending | ravi |
| 3011 | RECIPE-STYLE-B021-B025 | B021-B025 | pending | ravi |
| 3012 | RECIPE-STYLE-B026-B030 | B026-B030 | pending | ravi |
| 3013 | RECIPE-STYLE-B031-B035 | B031-B035 | pending | ravi |
| 4031 | N-220-R | B008 | pending | ravi |
| 4032 | N-223-R | B011 | pending | ravi |
| 4033 | N-226-R | B014 | pending | ravi |
| 4034 | N-229-R | B017 | pending | ravi |
| 4035 | N-232-R | B020 | pending | ravi |
| 4039 | N-237-R | B021 | pending | ravi |
| 4040 | N-240-R | B024 | pending | ravi |
| 4041 | N-243-R | B026 | pending | ravi |
| 4042 | N-246-R | B029 | pending | ravi |
| 4043 | N-249-R | B032 | pending | ravi |
| 4044 | N-252-R | B035 | pending | ravi |
| 4045 | N-255-R | B038 | pending | ravi |
| 4062 | N-307-R | B110 | pending | ravi |
| 5000 | CTX-GAP-B040-camera | B040 | pending | ravi |
| 5001 | CTX-GAP-B040-space | B040 | pending | ravi |
| 5002 | CTX-GAP-B040-text | B040 | pending | ravi |
| 5003 | CTX-GAP-B041-camera | B041 | pending | ravi |
| 5004 | CTX-GAP-B041-space | B041 | pending | ravi |
| 5005 | CTX-GAP-B042-camera | B042 | pending | ravi |
| 5006 | CTX-GAP-B042-space | B042 | pending | ravi |
| 5007 | CTX-GAP-B042-text | B042 | pending | ravi |
| 5008 | CTX-GAP-B043-camera | B043 | pending | ravi |
| 5009 | CTX-GAP-B044-camera | B044 | pending | ravi |
| 5010 | CTX-GAP-B044-space | B044 | pending | ravi |
| 5011 | CTX-GAP-B044-text | B044 | pending | ravi |
| 5012 | CTX-GAP-B046-space | B046 | pending | ravi |
| 5013 | CTX-GAP-B047-camera | B047 | pending | ravi |
| 5014 | CTX-GAP-B048-camera | B048 | pending | ravi |
| 5015 | CTX-GAP-B048-space | B048 | pending | ravi |
| 5016 | CTX-GAP-B048-text | B048 | pending | ravi |
| 5033 | CTX-GAP-B094a-space | B094a | pending | noema |
| 5034 | CTX-GAP-B095-text | B095 | pending | noema |
| 5602 | CTX-H-B036-040-R2 | B036-B040 | pending | ravi |
| 5895 | RECIPE-HADI-B051-RECALL | B051 | pending | unclaimed |
| 6077 | N-310-R-R | B050 | pending | ravi |
| 6098 | CTX-ASSET-B060-R | B060 | pending | ravi |
| 6103 | VERIFY-B092-plan | B092 | pending | noema |
| 6104 | CONDENSE-B107-lessons | B107 | pending | noema |
| 6111 | GAPCLOSE-B042-R | B042 | pending | noema |
| 6245 | MANIFESTO-0700 |  | pending | ravi |
| 6985 | CTXREV-1343 | ALL | running | ravi |
| 6986 | GAPCLOSE-B092b-1343 | B092b | claimed | ravi-ctxrev |
| 6988 | GAPCLOSE-B073-1343 | B073 | claimed | ravi-ctxrev |
| 6997 | UPDF-FRAMES-U02 | B009-B020 | pending | ravi |
| 6998 | UPDF-DESC-U02 | B009-B020 | waiting-context | noema |
| 6999 | UPDF-PANELS-U02 | B009-B020 | waiting-context | ravi |
| 7000 | UPDF-COMIC-U02-A | B009-B014 | waiting-context | ravi |
| 7001 | UPDF-COMIC-U02-B | B015-B020 | waiting-context | noema |
| 7002 | UPDF-BUILD-U02 | B009-B020 | pending | ravi |

## T3 — vertical PLAN/EXECUTE/VERIFY (first 60 by row)

| row | id | beat | status | owner |
|---|---|---|---|---|
| 2440 | PLAN-B036-PARITY | B036 | pending | ravi |
| 2518 | REVIEW-N-N-334 | B074 | pending | ravi |
| 2519 | REVIEW-N-N-337 | B077 | pending | ravi |
| 2520 | REVIEW-N-N-340 | B080 | pending | ravi |
| 2521 | REVIEW-N-N-343 | B083 | pending | ravi |
| 2522 | REVIEW-N-N-346 | B086 | pending | ravi |
| 2523 | REVIEW-N-N-349 | B089 | pending | ravi |
| 2524 | REVIEW-N-N-352 | B092 | pending | ravi |
| 2525 | REVIEW-N-N-355 | B095 | pending | ravi |
| 2526 | REVIEW-N-N-358 | B098 | pending | ravi |
| 2527 | REVIEW-N-N-361 | B101 | pending | ravi |
| 2528 | REVIEW-N-N-364 | B104 | pending | ravi |
| 2529 | REVIEW-N-N-367 | B107 | pending | ravi |
| 2530 | REVIEW-N-N-370 | B110 | pending | ravi |
| 2549 | REVIEW-N-N-427 | B002 | pending | ravi |
| 2550 | REVIEW-N-N-430 | B009 | pending | ravi |
| 2551 | REVIEW-N-N-433 | B012 | pending | ravi |
| 2552 | REVIEW-N-N-436 | B016 | pending | ravi |
| 2553 | REVIEW-N-N-439 | B019 | pending | ravi |
| 2554 | REVIEW-N-N-442 | B003 | pending | ravi |
| 2555 | REVIEW-N-N-445 | B006 | pending | ravi |
| 2556 | REVIEW-N-N-448 | B009 | pending | ravi |
| 2557 | REVIEW-N-N-451 | B012 | pending | ravi |
| 2558 | REVIEW-N-N-454 | B015 | pending | ravi |
| 2559 | REVIEW-N-N-457 | B018 | pending | ravi |
| 2560 | REVIEW-N-N-460 | B021 | pending | ravi |
| 2561 | REVIEW-N-N-463 | B024 | pending | ravi |
| 2562 | REVIEW-N-N-466 | B027 | pending | ravi |
| 2563 | REVIEW-N-N-469 | B030 | pending | ravi |
| 2564 | REVIEW-N-N-472 | B033 | pending | ravi |
| 2565 | REVIEW-N-N-475 | B036 | pending | ravi |
| 2566 | REVIEW-N-N-478 | B039 | pending | ravi |
| 2567 | REVIEW-N-N-481 | B042 | pending | ravi |
| 2568 | REVIEW-N-N-484 | B045 | pending | ravi |
| 2569 | REVIEW-N-N-487 | B048 | pending | ravi |
| 2570 | REVIEW-N-N-490 | B006 | pending | ravi |
| 2571 | REVIEW-N-N-493 | B015 | pending | ravi |
| 2573 | REVIEW-N-N-499 | B010 | pending | ravi |
| 2574 | REVIEW-N-N-505 | B017 | pending | ravi |
| 2575 | REVIEW-N-N-509 | B049 | pending | ravi |
| 2576 | REVIEW-N-N-512 | B049-B111 | pending | ravi |
| 2578 | REVIEW-N-N-518 | B023 | pending | ravi |
| 2579 | REVIEW-N-N-521 | B026 | pending | ravi |
| 2580 | REVIEW-N-N-524 | B029 | pending | ravi |
| 2581 | REVIEW-N-N-527 | B032 | pending | ravi |
| 2582 | REVIEW-N-N-530 | B035 | pending | ravi |
| 2583 | REVIEW-N-N-533 | B038 | pending | ravi |
| 2584 | REVIEW-N-N-536 | B041 | pending | ravi |
| 2585 | REVIEW-N-N-539 | B044 | pending | ravi |
| 2586 | REVIEW-N-N-542 | B047 | pending | ravi |
| 2587 | REVIEW-N-N-545 | B052 | pending | ravi |
| 2588 | REVIEW-N-N-548 | B055 | pending | ravi |
| 2589 | REVIEW-N-N-551 | B058 | pending | ravi |
| 2590 | REVIEW-N-N-554 | B061 | pending | ravi |
| 2591 | REVIEW-N-N-557 | B064 | pending | ravi |
| 2592 | REVIEW-N-N-560 | B067 | pending | ravi |
| 2593 | REVIEW-N-N-563 | B070 | pending | ravi |
| 2594 | REVIEW-N-N-566 | B073 | pending | ravi |
| 2595 | REVIEW-N-N-569 | B076 | pending | ravi |
| 2596 | REVIEW-N-N-572 | B079 | pending | ravi |

## TX — transcript line atoms (Hadi 21:10, playbooks/TX.md; ≥1 slot every cycle)

open 26 · pending 26 · ravi 23 · noema 3 · next: 5125 TX-B001, 5127 TX-B003, 5129 TX-B005, 5131 TX-B007, 5133 TX-B009, 5135 TX-B011

## ALT — A/B versions in the video (Hadi 21:29, playbooks/ALT.md; TX change -> ALT-ADD, never a replacement)

open 0 · pending 0 · next: —

## UPDF — unit PDF storyboards (Hadi 2026-12-12 13:46, playbooks/UNIT.md): Unit N+1 build rows T2 · approved-unit APPLY/VERIFY T1 capped at 1 slot · ALT T4 idle only

| row | id | family | tier | status | owner |
|---|---|---|---|---|---|
| 6997 | UPDF-FRAMES-U02 | UPDF-FRAMES | T2 | pending | ravi |
| 6998 | UPDF-DESC-U02 | UPDF-DESC | T2 | waiting-context | noema |
| 6999 | UPDF-PANELS-U02 | UPDF-PANELS | T2 | waiting-context | ravi |
| 7000 | UPDF-COMIC-U02-A | UPDF-COMIC | T2 | waiting-context | ravi |
| 7001 | UPDF-COMIC-U02-B | UPDF-COMIC | T2 | waiting-context | noema |
| 7002 | UPDF-BUILD-U02 | UPDF-BUILD | T2 | pending | ravi |
| 7003 | UPDF-ALT-U01-A | UPDF-ALT | T4 | pending | ravi |
| 7004 | UPDF-APPLY-U01 | UPDF-APPLY | T1 | waiting-hadi | ravi |
| 7005 | UPDF-VERIFY-U01 | UPDF-VERIFY | T1 | waiting-hadi | ravi |

## T4 by family

HAND 52 · CLK 40 · L 34 · W 31 · AUD 24 · P 23 · H 17 · C 16 · ASSET 13 · RES 11 · REVIEW 11 · STYLE 9 · GAPCLOSE 6 · S 4 · TOOLS 3 · DOC 3 · CPT 2 · CODE 1 · OBSERVE 1 · AUD-STEM 1 · JSON-AUDIT 1 · UPDF-ALT 1
