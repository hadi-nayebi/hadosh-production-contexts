# QUEUE_TIERS — generated 2026-12-11 21:14 EST by context/queue_tiers.py (do not hand-edit; regenerate each run)

Slots shared (Hadi 20:07): vertical B036–B040 ≥2 · T0/T1 build ≥2 · TX transcript ≥1 (Hadi 21:10) · T2 recipe ≥1 · T4 OBSERVE fills the rest. Claim the oldest row in a tier first.

| tier | what | open | pending | waiting-context | claimed/running | ravi | noema |
|---|---|---|---|---|---|---|---|
| T0 | SKEL — blank beat units (film grows) | 101 | 101 | 0 | 0 | 101 | 0 |
| T1 | ATOM/LAYER/TX — build from existing context (TX = transcript line atoms, playbooks/TX.md, ≥1 slot) | 608 | 234 | 374 | 0 | 410 | 198 |
| T2 | RECIPE — rows closing plan-ready | 189 | 189 | 0 | 0 | 100 | 89 |
| T3 | vertical PLAN/EXECUTE/VERIFY | 142 | 141 | 0 | 1 | 142 | 0 |
| T4 | breadth OBSERVE | 693 | 691 | 0 | 2 | 278 | 415 |
| all | | 1733 | | | | | |

waiting-context = PLAN-ATOM/LAYER rows short of context (waiting_for: names the row/gap); context/rail_scan.py resumes them each cycle when it lands.

## T0 — SKEL — blank beat units (film grows) (first 60 by row)

| row | id | beat | status | owner |
|---|---|---|---|---|
| 3114 | SKEL-B040 | B040 | pending | ravi |
| 3120 | SKEL-B041 | B041 | pending | ravi |
| 3126 | SKEL-B042 | B042 | pending | ravi |
| 3132 | SKEL-B043 | B043 | pending | ravi |
| 3138 | SKEL-B044 | B044 | pending | ravi |
| 3144 | SKEL-B045 | B045 | pending | ravi |
| 3150 | SKEL-B046 | B046 | pending | ravi |
| 3156 | SKEL-B047 | B047 | pending | ravi |
| 3162 | SKEL-B048 | B048 | pending | ravi |
| 3168 | SKEL-B049 | B049 | pending | ravi |
| 3174 | SKEL-B050 | B050 | pending | ravi |
| 3180 | SKEL-B051 | B051 | pending | ravi |
| 3186 | SKEL-B052 | B052 | pending | ravi |
| 3192 | SKEL-B053 | B053 | pending | ravi |
| 3198 | SKEL-B054 | B054 | pending | ravi |
| 3204 | SKEL-B055 | B055 | pending | ravi |
| 3210 | SKEL-B056 | B056 | pending | ravi |
| 3216 | SKEL-B057 | B057 | pending | ravi |
| 3222 | SKEL-B058 | B058 | pending | ravi |
| 3228 | SKEL-B059 | B059 | pending | ravi |
| 3234 | SKEL-B060 | B060 | pending | ravi |
| 3240 | SKEL-B061 | B061 | pending | ravi |
| 3246 | SKEL-B062 | B062 | pending | ravi |
| 3252 | SKEL-B063 | B063 | pending | ravi |
| 3258 | SKEL-B064 | B064 | pending | ravi |
| 3264 | SKEL-B065 | B065 | pending | ravi |
| 3270 | SKEL-B066 | B066 | pending | ravi |
| 3276 | SKEL-B067 | B067 | pending | ravi |
| 3282 | SKEL-B068 | B068 | pending | ravi |
| 3288 | SKEL-B071 | B071 | pending | ravi |
| 3294 | SKEL-B072 | B072 | pending | ravi |
| 3300 | SKEL-B073 | B073 | pending | ravi |
| 3306 | SKEL-B074 | B074 | pending | ravi |
| 3312 | SKEL-B075 | B075 | pending | ravi |
| 3318 | SKEL-B075a | B075a | pending | ravi |
| 3324 | SKEL-B076 | B076 | pending | ravi |
| 3330 | SKEL-B077 | B077 | pending | ravi |
| 3336 | SKEL-B078 | B078 | pending | ravi |
| 3342 | SKEL-B079 | B079 | pending | ravi |
| 3348 | SKEL-B079a | B079a | pending | ravi |
| 3354 | SKEL-B080 | B080 | pending | ravi |
| 3360 | SKEL-B081 | B081 | pending | ravi |
| 3366 | SKEL-B082 | B082 | pending | ravi |
| 3372 | SKEL-B082a | B082a | pending | ravi |
| 3378 | SKEL-B082b | B082b | pending | ravi |
| 3384 | SKEL-B082c | B082c | pending | ravi |
| 3390 | SKEL-B082d | B082d | pending | ravi |
| 3396 | SKEL-B083 | B083 | pending | ravi |
| 3402 | SKEL-B084 | B084 | pending | ravi |
| 3408 | SKEL-B085 | B085 | pending | ravi |
| 3414 | SKEL-B086 | B086 | pending | ravi |
| 3420 | SKEL-B086a | B086a | pending | ravi |
| 3426 | SKEL-B086b | B086b | pending | ravi |
| 3432 | SKEL-B086c | B086c | pending | ravi |
| 3438 | SKEL-B086d | B086d | pending | ravi |
| 3444 | SKEL-B086e | B086e | pending | ravi |
| 3450 | SKEL-B087 | B087 | pending | ravi |
| 3456 | SKEL-B088 | B088 | pending | ravi |
| 3462 | SKEL-B089 | B089 | pending | ravi |
| 3468 | SKEL-B092 | B092 | pending | ravi |

## T1 — ATOM/LAYER/TX — build from existing context (TX = transcript line atoms, playbooks/TX.md, ≥1 slot) (first 60 by row)

| row | id | beat | status | owner |
|---|---|---|---|---|
| 3115 | LAYER-B040-1 | B040 | pending | ravi |
| 3116 | LAYER-B040-2 | B040 | pending | ravi |
| 3117 | LAYER-B040-3 | B040 | pending | ravi |
| 3118 | LAYER-B040-4 | B040 | pending | ravi |
| 3119 | LAYER-B040-5 | B040 | pending | ravi |
| 3121 | LAYER-B041-1 | B041 | waiting-context | noema |
| 3122 | LAYER-B041-2 | B041 | waiting-context | noema |
| 3123 | LAYER-B041-3 | B041 | waiting-context | noema |
| 3124 | LAYER-B041-4 | B041 | waiting-context | noema |
| 3125 | LAYER-B041-5 | B041 | pending | ravi |
| 3127 | LAYER-B042-1 | B042 | waiting-context | ravi |
| 3128 | LAYER-B042-2 | B042 | waiting-context | ravi |
| 3129 | LAYER-B042-3 | B042 | waiting-context | ravi |
| 3130 | LAYER-B042-4 | B042 | waiting-context | ravi |
| 3131 | LAYER-B042-5 | B042 | pending | ravi |
| 3133 | LAYER-B043-1 | B043 | waiting-context | noema |
| 3134 | LAYER-B043-2 | B043 | waiting-context | noema |
| 3135 | LAYER-B043-3 | B043 | waiting-context | noema |
| 3136 | LAYER-B043-4 | B043 | waiting-context | noema |
| 3137 | LAYER-B043-5 | B043 | pending | ravi |
| 3139 | LAYER-B044-1 | B044 | waiting-context | ravi |
| 3140 | LAYER-B044-2 | B044 | waiting-context | ravi |
| 3141 | LAYER-B044-3 | B044 | waiting-context | ravi |
| 3142 | LAYER-B044-4 | B044 | waiting-context | ravi |
| 3143 | LAYER-B044-5 | B044 | pending | ravi |
| 3145 | LAYER-B045-1 | B045 | waiting-context | noema |
| 3146 | LAYER-B045-2 | B045 | waiting-context | noema |
| 3147 | LAYER-B045-3 | B045 | waiting-context | noema |
| 3148 | LAYER-B045-4 | B045 | waiting-context | noema |
| 3149 | LAYER-B045-5 | B045 | pending | ravi |
| 3151 | LAYER-B046-1 | B046 | waiting-context | ravi |
| 3152 | LAYER-B046-2 | B046 | waiting-context | ravi |
| 3153 | LAYER-B046-3 | B046 | waiting-context | ravi |
| 3154 | LAYER-B046-4 | B046 | waiting-context | ravi |
| 3155 | LAYER-B046-5 | B046 | pending | ravi |
| 3157 | LAYER-B047-1 | B047 | waiting-context | noema |
| 3158 | LAYER-B047-2 | B047 | waiting-context | noema |
| 3159 | LAYER-B047-3 | B047 | waiting-context | noema |
| 3160 | LAYER-B047-4 | B047 | waiting-context | noema |
| 3161 | LAYER-B047-5 | B047 | pending | ravi |
| 3163 | LAYER-B048-1 | B048 | waiting-context | ravi |
| 3164 | LAYER-B048-2 | B048 | waiting-context | ravi |
| 3165 | LAYER-B048-3 | B048 | waiting-context | ravi |
| 3166 | LAYER-B048-4 | B048 | waiting-context | ravi |
| 3167 | LAYER-B048-5 | B048 | pending | ravi |
| 3169 | LAYER-B049-1 | B049 | waiting-context | noema |
| 3170 | LAYER-B049-2 | B049 | waiting-context | noema |
| 3171 | LAYER-B049-3 | B049 | waiting-context | noema |
| 3172 | LAYER-B049-4 | B049 | waiting-context | noema |
| 3173 | LAYER-B049-5 | B049 | pending | ravi |
| 3175 | LAYER-B050-1 | B050 | waiting-context | ravi |
| 3176 | LAYER-B050-2 | B050 | waiting-context | ravi |
| 3177 | LAYER-B050-3 | B050 | waiting-context | ravi |
| 3178 | LAYER-B050-4 | B050 | waiting-context | ravi |
| 3179 | LAYER-B050-5 | B050 | pending | ravi |
| 3181 | LAYER-B051-1 | B051 | waiting-context | noema |
| 3182 | LAYER-B051-2 | B051 | waiting-context | noema |
| 3183 | LAYER-B051-3 | B051 | waiting-context | noema |
| 3184 | LAYER-B051-4 | B051 | waiting-context | noema |
| 3185 | LAYER-B051-5 | B051 | pending | ravi |

## T2 — RECIPE — rows closing plan-ready (first 60 by row)

| row | id | beat | status | owner |
|---|---|---|---|---|
| 3001 | RECIPE-CHATGPT-B086a | B086a | pending | ravi |
| 3002 | RECIPE-CHATGPT-B086b | B086b | pending | noema |
| 3003 | RECIPE-CHATGPT-B086c | B086c | pending | ravi |
| 3004 | RECIPE-CHATGPT-B086d | B086d | pending | noema |
| 3005 | RECIPE-CHATGPT-B086e | B086e | pending | ravi |
| 3006 | RECIPE-CHATGPT-B087 | B087 | pending | noema |
| 3007 | RECIPE-STYLE-B001-B005 | B001-B005 | pending | ravi |
| 3008 | RECIPE-STYLE-B006-B010 | B006-B010 | pending | ravi |
| 3009 | RECIPE-STYLE-B011-B015 | B011-B015 | pending | ravi |
| 3010 | RECIPE-STYLE-B016-B020 | B016-B020 | pending | ravi |
| 3011 | RECIPE-STYLE-B021-B025 | B021-B025 | pending | ravi |
| 3012 | RECIPE-STYLE-B026-B030 | B026-B030 | pending | ravi |
| 3013 | RECIPE-STYLE-B031-B035 | B031-B035 | pending | ravi |
| 3014 | RECIPE-STYLE-B075a | B075a | pending | noema |
| 3015 | RECIPE-STYLE-B079a | B079a | pending | ravi |
| 3016 | RECIPE-STYLE-B082-B085 | B082-B085 | pending | noema |
| 3017 | RECIPE-STYLE-B086a-B089 | B086a-B089 | pending | ravi |
| 3018 | RECIPE-STYLE-B092-B095 | B092-B095 | pending | noema |
| 3019 | RECIPE-STYLE-B097a | B097a | pending | ravi |
| 3020 | RECIPE-HADI-B051 | B051 | pending | noema |
| 3021 | RECIPE-HADI-B052 | B052 | pending | ravi |
| 3022 | RECIPE-HADI-B053 | B053 | pending | noema |
| 3023 | RECIPE-HADI-B054 | B054 | pending | ravi |
| 3024 | RECIPE-HADI-B055 | B055 | pending | noema |
| 3025 | RECIPE-HADI-B056 | B056 | pending | ravi |
| 3026 | RECIPE-HADI-B057 | B057 | pending | noema |
| 3027 | RECIPE-HADI-B058 | B058 | pending | ravi |
| 3028 | RECIPE-HADI-B059 | B059 | pending | noema |
| 3029 | RECIPE-HADI-B060 | B060 | pending | ravi |
| 3030 | RECIPE-HADI-B061 | B061 | pending | noema |
| 3031 | RECIPE-HADI-B062 | B062 | pending | ravi |
| 3032 | RECIPE-HADI-B063 | B063 | pending | noema |
| 3033 | RECIPE-HADI-B064 | B064 | pending | ravi |
| 3034 | RECIPE-HADI-B065 | B065 | pending | noema |
| 3035 | RECIPE-HADI-B066 | B066 | pending | ravi |
| 3036 | RECIPE-HADI-B067 | B067 | pending | noema |
| 3037 | RECIPE-HADI-B068 | B068 | pending | ravi |
| 3038 | RECIPE-HADI-B071 | B071 | pending | noema |
| 3039 | RECIPE-HADI-B072 | B072 | pending | ravi |
| 3040 | RECIPE-HADI-B073 | B073 | pending | noema |
| 3041 | RECIPE-HADI-B074 | B074 | pending | ravi |
| 3042 | RECIPE-HADI-B075 | B075 | pending | noema |
| 3043 | RECIPE-HADI-B075a | B075a | pending | ravi |
| 3044 | RECIPE-HADI-B076 | B076 | pending | noema |
| 3045 | RECIPE-HADI-B077 | B077 | pending | ravi |
| 3046 | RECIPE-HADI-B078 | B078 | pending | noema |
| 3047 | RECIPE-HADI-B079 | B079 | pending | ravi |
| 3048 | RECIPE-HADI-B079a | B079a | pending | noema |
| 3049 | RECIPE-HADI-B080 | B080 | pending | ravi |
| 3050 | RECIPE-HADI-B081 | B081 | pending | noema |
| 3051 | RECIPE-HADI-B082 | B082 | pending | ravi |
| 3052 | RECIPE-HADI-B082a | B082a | pending | noema |
| 3053 | RECIPE-HADI-B082b | B082b | pending | ravi |
| 3054 | RECIPE-HADI-B082c | B082c | pending | noema |
| 3055 | RECIPE-HADI-B082d | B082d | pending | ravi |
| 3056 | RECIPE-HADI-B083 | B083 | pending | noema |
| 3057 | RECIPE-HADI-B084 | B084 | pending | ravi |
| 3058 | RECIPE-HADI-B085 | B085 | pending | noema |
| 3059 | RECIPE-HADI-B086 | B086 | pending | ravi |
| 3060 | RECIPE-HADI-B086a | B086a | pending | noema |

## T3 — vertical PLAN/EXECUTE/VERIFY (first 60 by row)

| row | id | beat | status | owner |
|---|---|---|---|---|
| 2074 | CTX-REVIEW-B039/B044-R2074 | B039/B044 | pending | ravi |
| 2075 | CTX-REVIEW-B041-045/B036/B037-R2075 | B041-045/B036/B037 | pending | ravi |
| 2077 | CTX-REVIEW-B036-R2077 | B036 | pending | ravi |
| 2092 | CTX-REVIEW-B040-R2092 | B040 | pending | ravi |
| 2093 | CTX-REVIEW-B046-R2093 | B046 | pending | ravi |
| 2096 | CTX-REVIEW-B039/B044-R2096 | B039/B044 | pending | ravi |
| 2097 | CTX-REVIEW-B041-045/B036/B037-R2097 | B041-045/B036/B037 | pending | ravi |
| 2098 | CTX-REVIEW-B038/B039-R2098 | B038/B039 | pending | ravi |
| 2099 | CTX-REVIEW-B036-R2099 | B036 | pending | ravi |
| 2100 | CTX-REVIEW-B040-R2100 | B040 | pending | ravi |
| 2101 | CTX-REVIEW-B046-R2101 | B046 | pending | ravi |
| 2102 | CTX-REVIEW-B039/B044-R2102 | B039/B044 | pending | ravi |
| 2103 | CTX-REVIEW-B041-045/B036/B037-R2103 | B041-045/B036/B037 | pending | ravi |
| 2104 | CTX-REVIEW-B038/B039-R2104 | B038/B039 | pending | ravi |
| 2105 | CTX-REVIEW-B036-R2105 | B036 | pending | ravi |
| 2106 | CTX-REVIEW-B040-R2106 | B040 | pending | ravi |
| 2107 | CTX-REVIEW-B046-R2107 | B046 | pending | ravi |
| 2108 | REVIEW-CLOSE-CODE-B039-B044-R5 | B039 | pending | ravi |
| 2109 | REVIEW-CLOSE-CODE-B044-R5 | B044 | pending | ravi |
| 2110 | REVIEW-CLOSE-DOC-B041-045-R4 | B041-045 | pending | ravi |
| 2111 | REVIEW-CLOSE-S-B036-B037-R4 | B036/B037 | pending | ravi |
| 2112 | REVIEW-S-B038-B039-R5 | B038 | pending | ravi |
| 2113 | REVIEW-S-B039-R5 | B039 | pending | ravi |
| 2114 | REVIEW-CLOSE-1337-R4 | B036 | pending | ravi |
| 2115 | REVIEW-CODE-B040-R-R4 | B040 | pending | ravi |
| 2140 | REVIEW-CODE-B046-RW-R5 | B046 | pending | ravi |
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
| 2531 | REVIEW-N-N-373 | ALL | pending | ravi |
| 2532 | REVIEW-N-N-376 | ALL | pending | ravi |
| 2533 | REVIEW-N-N-379 | ALL | pending | ravi |
| 2534 | REVIEW-N-N-382 | ALL | pending | ravi |
| 2535 | REVIEW-N-N-385 | ALL | pending | ravi |
| 2536 | REVIEW-N-N-388 | ALL | pending | ravi |
| 2537 | REVIEW-N-N-391 | ALL | pending | ravi |
| 2538 | REVIEW-N-N-394 | ALL | pending | ravi |
| 2539 | REVIEW-N-N-397 | ALL | pending | ravi |
| 2540 | REVIEW-N-N-400 | ALL | pending | ravi |
| 2541 | REVIEW-N-N-403 | ALL | pending | ravi |
| 2542 | REVIEW-N-N-406 | ALL | pending | ravi |
| 2543 | REVIEW-N-N-409 | ALL | pending | ravi |
| 2544 | REVIEW-N-N-412 | ALL | pending | ravi |
| 2545 | REVIEW-N-N-415 | ALL | pending | ravi |
| 2546 | REVIEW-N-N-418 | ALL | pending | ravi |
| 2547 | REVIEW-N-N-421 | ALL | pending | ravi |
| 2548 | REVIEW-N-N-424 | ALL | pending | ravi |
| 2549 | REVIEW-N-N-427 | B002 | pending | ravi |
| 2550 | REVIEW-N-N-430 | B009 | pending | ravi |

## TX — transcript line atoms (Hadi 21:10, playbooks/TX.md; ≥1 slot every cycle)

open 124 · pending 124 · ravi 62 · noema 62 · next: 5125 TX-B001, 5126 TX-B002, 5127 TX-B003, 5128 TX-B004, 5129 TX-B005, 5130 TX-B006

## T4 by family

ASSET 122 · HAND 121 · CLK 109 · C 61 · W 51 · AUD 46 · P 35 · L 35 · STD 28 · STYLE 21 · STD-T 17 · RES 11 · DOC 8 · REVIEW 8 · H 7 · CODE 5 · S 4 · TOOLS 3 · CPT 1
