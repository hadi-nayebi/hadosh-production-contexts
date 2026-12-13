# QUEUE_TIERS — generated 2026-12-13 15:51 EST by context/queue_tiers.py (do not hand-edit; regenerate each run)

Slots shared (Hadi 20:07): vertical B036–B040 ≥2 · T0/T1 build ≥2 · TX transcript ≥1 (Hadi 21:10) · T2 recipe ≥1 (incl. UPDF unit-PDF creation, playbooks/UNIT.md) · UPDF-APPLY/VERIFY ≤1 slot (learning share, Hadi 13:46) · UPDF-ALT only in idle slots · T4 OBSERVE fills the rest. Claim the oldest row in a tier first.

| tier | what | open | pending | waiting-context | claimed/running | ravi | noema |
|---|---|---|---|---|---|---|---|
| T0 | AUDIO-U##/AUDIO-B### + LAYER-BG-U## (layer 1 background, LAYER1_BACKGROUND.md) + SKEL / SKEL-U — audio layer first: unit compartments, one take per beat, pause values, one music bed, pushed LIVE (Hadi 2026-12-13 14:04) | 15 | 15 | 0 | 0 | 13 | 0 |
| T1 | ATOM/LAYER/TX/ALT — build from existing context (TX = transcript line atoms, playbooks/TX.md, ≥1 slot; ALT = A/B versions, playbooks/ALT.md) | 411 | 194 | 213 | 2 | 338 | 71 |
| T2 | RECIPE — rows closing plan-ready | 42 | 42 | 0 | 0 | 40 | 1 |
| T3 | vertical PLAN/EXECUTE/VERIFY | 3 | 3 | 0 | 0 | 3 | 0 |
| T4 | breadth OBSERVE | 106 | 101 | 2 | 3 | 88 | 1 |
| all | | 577 | | | | | |

waiting-context = PLAN-ATOM/LAYER rows short of context (waiting_for: names the row/gap); context/rail_scan.py resumes them each cycle when it lands.

## T0 — AUDIO-U##/AUDIO-B### + LAYER-BG-U## (layer 1 background, LAYER1_BACKGROUND.md) + SKEL / SKEL-U — audio layer first: unit compartments, one take per beat, pause values, one music bed, pushed LIVE (Hadi 2026-12-13 14:04) (first 60 by row)

| row | id | beat | status | owner |
|---|---|---|---|---|
| 18859 | SKEL-U03-AUDIO | B036 | pending | context |
| 19233 | AUDIO-U06-PAUSE | B057 | pending | ravi |
| 19273 | AUDIO-U07-PAUSE | B066 | pending | ravi |
| 19313 | AUDIO-U08-PAUSE | B079.1 | pending | ravi |
| 19353 | AUDIO-U09-PAUSE | B083 | pending | ravi |
| 19393 | AUDIO-U10-PAUSE | B087 | pending | ravi |
| 19433 | AUDIO-U11-PAUSE | B095 | pending | ravi |
| 19473 | AUDIO-U12-PAUSE | B099 | pending | ravi |
| 19560 | AUDIO-U13-PAUSE | B103 | pending | ravi |
| 19600 | AUDIO-U14-PAUSE | B106 | pending | ravi |
| 19640 | AUDIO-LOAD | B040 | pending | ravi |
| 19720 | AUDIO-MUSIC | B049 | pending | ravi |
| 19760 | AUDIO-NOCLIPS | B040 | pending | ravi |
| 19800 | AUDIO-B103-4 | B103.4 | pending | ravi |
| 20308 | SKEL-U04-CAPTION-KEYS | B037-B048 | pending | ravi-ctxrev |

## T1 — ATOM/LAYER/TX/ALT — build from existing context (TX = transcript line atoms, playbooks/TX.md, ≥1 slot; ALT = A/B versions, playbooks/ALT.md) (first 60 by row)

| row | id | beat | status | owner |
|---|---|---|---|---|
| 10001 | ATOM-B084-1-X | B084 | pending | ravi |
| 10002 | ATOM-B085-1-X | B085 | pending | ravi |
| 10003 | ATOM-B086-1-X | B086 | pending | ravi |
| 10004 | ATOM-B106-1-X | B106 | pending | ravi |
| 10081 | U04-PANELS-PROPOSED-2256 | B043-B048 | pending | ravi |
| 10144 | UPDF-DUP-PANELS-2313 | B009-B035 | pending | ravi |
| 10360 | REV-FIX-2343 | B039-B047 | pending | ravi |
| 10514 | UPDF-U04-V3-BALLOON-0053 | B047 | pending | ravi |
| 10515 | UPDF-U06-V1-VISUALS-0053 | B057-B065 | pending | ravi |
| 11552 | ATOM-B056-1-V-R | B056 | pending | ravi |
| 11562 | TX-U06-EAR-CHECK | B059.1 | pending | ravi |
| 11966 | UPDF-FIX-U05-V4-KEEPOUT | B048 | pending | ravi |
| 11976 | UPDF-FIX-U10-V1-KEEPOUT | B087 | pending | ravi |
| 11986 | REVIEW-UNITS-DEF-R2 | B086.5 | pending | ravi |
| 12033 | LAYER-U07-3D | B066 | pending | ravi |
| 12296 | TX-B019-IDENT-R2 | B019 | pending | ravi |
| 12314 | TX-B019-IDENTITY-R2 | B019 | pending | ravi |
| 12701 | TX-B035-BRIDGE-R | B035 | pending | ravi |
| 12750 | UPDF-FIX-U13-PANELS | B103 | pending | ravi |
| 13168 | ASSET-U04-TRAY-AXES | B045 | pending | ravi |
| 13175 | ATOM-B036-GHOST-CHIPS-END-R | B036 | pending | ravi-ctxrev |
| 13192 | ATOM-B036-PERP-DRAW-ANCHOR-R | B036 | pending | ravi-ctxrev |
| 13222 | LESSONS-SPLIT | B001 | pending | ravi |
| 14110 | TX-B045-R | B045 | pending | ravi |
| 14150 | TX-B046-R | B046 | pending | ravi |
| 14190 | TX-B047-R | B047 | pending | ravi |
| 15753 | LAYER-B065-3-R | B065 | pending | ravi |
| 16931 | LAYER-B073-1-R | B073 | pending | ravi |
| 16971 | LAYER-B073-2-R | B073 | pending | ravi |
| 18428 | ASSET-U13-SPHERE-POINTS | B104.5 | waiting-context | ravi |
| 18468 | ASSET-U14-GLOWING-TRAY | B107.4 | waiting-context | ravi |
| 20395 | LAYER-B1072-PIC-1513 | B107.2 | claimed | ravi |
| 20435 | LAYER-B1073-PIC-1513 | B107.3 | pending | ravi |
| 20475 | LAYER-B1074-PIC-1513 | B107.4 | pending | ravi |
| 21275 | REF-U05-1543 | B049-B056 | claimed | ravi |
| 21395 | LAYER-B0681-PIC-1543 | B068.1 | pending | ravi |
| 21435 | LAYER-B0871-PIC-1543 | B087.1 | pending | ravi |
| 21475 | LAYER-B0872-PIC-1543 | B087.2 | pending | ravi |
| 21515 | LAYER-B0873-PIC-1543 | B087.3 | pending | ravi |
| 21555 | LAYER-B0874-PIC-1543 | B087.4 | pending | ravi |
| 21595 | LAYER-B099-PIC-1543 | B099 | pending | ravi |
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

## T2 — RECIPE — rows closing plan-ready (first 60 by row)

| row | id | beat | status | owner |
|---|---|---|---|---|
| 11572 | UPDF-99-U04-R | B036 | pending | ravi |
| 3007 | RECIPE-STYLE-B001-B005 | B001-B005 | pending | ravi |
| 3008 | RECIPE-STYLE-B006-B010 | B006-B010 | pending | ravi |
| 3009 | RECIPE-STYLE-B011-B015 | B011-B015 | pending | ravi |
| 3010 | RECIPE-STYLE-B016-B020 | B016-B020 | pending | ravi |
| 3011 | RECIPE-STYLE-B021-B025 | B021-B025 | pending | ravi |
| 3012 | RECIPE-STYLE-B026-B030 | B026-B030 | pending | ravi |
| 3013 | RECIPE-STYLE-B031-B035 | B031-B035 | pending | ravi |
| 4039 | N-237-R | B021 | pending | ravi |
| 4043 | N-249-R | B032 | pending | ravi |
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
| 6077 | N-310-R-R | B050 | pending | ravi |
| 6098 | CTX-ASSET-B060-R | B060 | pending | ravi |
| 6245 | MANIFESTO-0700 |  | pending | ravi |
| 6997 | UPDF-FRAMES-U02 | B009-B020 | pending | ravi |
| 6999 | UPDF-PANELS-U02 | B009-B020 | pending | ravi |
| 7000 | UPDF-COMIC-U02-A | B009-B014 | pending | ravi |
| 7001 | UPDF-COMIC-U02-B | B015-B020 | pending | noema |
| 8424 | UPDF-MATCH-U02 | B009-B020 | pending | ravi |
| 8464 | UALT-ABUNIT-1 | B001-B009 | pending | ravi |
| 8484 | UPDF-MATCH-U04 | B036s2-B048 | pending | ravi |
| 8494 | UPDF-MATCH-U05 | B049-B056 | pending | ravi |
| 8534 | UPDF-MATCH-U06 | B057-B065 (incl B059.1) | pending | ravi |
| 8924 | UPDF-DESC-U02-R | B009-B020 | pending | ravi-ctxrev |

## T3 — vertical PLAN/EXECUTE/VERIFY (first 60 by row)

| row | id | beat | status | owner |
|---|---|---|---|---|
| 5466 | GAP-1848-R | B036-B039 | pending | ravi |
| 5467 | NOEMA-5050-1906-R | none | pending | ravi |
| 7473 | IDENTITY-B047-1543 | B047 | pending | ravi |

## PIPELINE v2 — REF → SKEL-U → UPDF → ASSET → LAYER/APPLY (Hadi 2026-12-13 07:09, plans/hq/PIPELINE_V2.md)

Slot order every cycle: 1 SKEL-U (T0 TX-UNN-LOCK rows) · 1 REF · 1 UPDF (unit PDF in unit order) · 1 APPLY/ASSET (stamped units only). Parked T4 observe rows return only when a REF.md names their gap.

| row | id | family | tier | status | owner |
|---|---|---|---|---|---|
| 13168 | ASSET-U04-TRAY-AXES | ASSET | T1 | pending | ravi |
| 18428 | ASSET-U13-SPHERE-POINTS | ASSET | T1 | waiting-context | ravi |
| 18468 | ASSET-U14-GLOWING-TRAY | ASSET | T1 | waiting-context | ravi |
| 21275 | REF-U05-1543 | REF | T1 | claimed | ravi |

## TX — transcript line atoms (Hadi 21:10, playbooks/TX.md; ≥1 slot every cycle)

open 5 · pending 5 · ravi 5 · noema 0 · next: 12314 TX-B019-IDENTITY-R2, 12701 TX-B035-BRIDGE-R, 14110 TX-B045-R, 14150 TX-B046-R, 14190 TX-B047-R

## ALT — A/B versions in the video (Hadi 21:29, playbooks/ALT.md; TX change -> ALT-ADD, never a replacement)

open 0 · pending 0 · next: —

## UPDF — unit PDF storyboards (Hadi 2026-12-12 13:46, playbooks/UNIT.md): Unit N+1 build rows T2 · approved-unit APPLY/VERIFY T1 capped at 1 slot · ALT T4 idle only

| row | id | family | tier | status | owner |
|---|---|---|---|---|---|
| 11572 | UPDF-99-U04-R | UPDF-99 | T2 | pending | ravi |
| 11642 | UPDF-FIX-U09-KEEPOUT | UPDF | T4 | pending | ravi |
| 11966 | UPDF-FIX-U05-V4-KEEPOUT | UPDF-FIX | T1 | pending | ravi |
| 11976 | UPDF-FIX-U10-V1-KEEPOUT | UPDF-FIX | T1 | pending | ravi |
| 11986 | REVIEW-UNITS-DEF-R2 | UPDF-FIX | T1 | pending | ravi |
| 12394 | UPDF-U03-EVIDENCE-FIX | UPDF | T4 | pending | ravi |
| 12750 | UPDF-FIX-U13-PANELS | UPDF | T1 | pending | ravi |
| 12880 | UPDF-FIX-U11-FRESH | UPDF | T4 | pending | ravi |
| 13342 | UPDF-FIX-U14V1 | UPDF | T4 | pending | ravi |
| 13663 | UPDF-FIX-U07V2-OFF9 | UPDF | T4 | pending | ravi |
| 15108 | UPDF-MATCH-U10V2 | UPDF | T4 | pending | ravi |
| 6997 | UPDF-FRAMES-U02 | UPDF-FRAMES | T2 | pending | ravi |
| 6999 | UPDF-PANELS-U02 | UPDF-PANELS | T2 | pending | ravi |
| 7000 | UPDF-COMIC-U02-A | UPDF-COMIC | T2 | pending | ravi |
| 7001 | UPDF-COMIC-U02-B | UPDF-COMIC | T2 | pending | noema |
| 7004 | UPDF-APPLY-U01 | UPDF-APPLY | T1 | waiting-hadi | ravi |
| 7005 | UPDF-VERIFY-U01 | UPDF-VERIFY | T1 | waiting-hadi | ravi |
| 7173 | UPDF-VERIFY-U01-3 | UPDF-VERIFY | T1 | pending | ravi |
| 7175 | UPDF-VERIFY-U01-4 | UPDF-VERIFY | T1 | pending | ravi |
| 7177 | UPDF-VERIFY-U01-5 | UPDF-VERIFY | T1 | pending | ravi |
| 7179 | UPDF-VERIFY-U01-6 | UPDF-VERIFY | T1 | pending | ravi |
| 7181 | UPDF-VERIFY-U01-7 | UPDF-VERIFY | T1 | pending | ravi |
| 7183 | UPDF-VERIFY-U01-8 | UPDF-VERIFY | T1 | pending | ravi |
| 7185 | UPDF-VERIFY-U01-9 | UPDF-VERIFY | T1 | pending | ravi |
| 7186 | UPDF-APPLY-U01-10 | UPDF-APPLY | T1 | pending | ravi |
| 7187 | UPDF-VERIFY-U01-10 | UPDF-VERIFY | T1 | pending | ravi |
| 7188 | UPDF-APPLY-U01-11 | UPDF-APPLY | T1 | pending | ravi |
| 7189 | UPDF-VERIFY-U01-11 | UPDF-VERIFY | T1 | pending | ravi |
| 7190 | UPDF-APPLY-U01-12 | UPDF-APPLY | T1 | pending | ravi |
| 7191 | UPDF-VERIFY-U01-12 | UPDF-VERIFY | T1 | pending | ravi |
| 7193 | UPDF-VERIFY-U01-13 | UPDF-VERIFY | T1 | pending | ravi |
| 7194 | UPDF-APPLY-U01-14 | UPDF-APPLY | T1 | pending | ravi |
| 7195 | UPDF-VERIFY-U01-14 | UPDF-VERIFY | T1 | pending | ravi |
| 7196 | UPDF-APPLY-U01-15 | UPDF-APPLY | T1 | pending | ravi |
| 7197 | UPDF-VERIFY-U01-15 | UPDF-VERIFY | T1 | pending | ravi |
| 7198 | UPDF-APPLY-U01-16 | UPDF-APPLY | T1 | pending | ravi |
| 7199 | UPDF-VERIFY-U01-16 | UPDF-VERIFY | T1 | pending | ravi |
| 7208 | UPDF-VERIFY-U01-25 | UPDF-VERIFY | T1 | pending | ravi |
| 8424 | UPDF-MATCH-U02 | UPDF-MATCH | T2 | pending | ravi |
| 8484 | UPDF-MATCH-U04 | UPDF-MATCH | T2 | pending | ravi |
| 8494 | UPDF-MATCH-U05 | UPDF-MATCH | T2 | pending | ravi |
| 8534 | UPDF-MATCH-U06 | UPDF-MATCH | T2 | pending | ravi |
| 8924 | UPDF-DESC-U02-R | UPDF-DESC | T2 | pending | ravi-ctxrev |
| 9511 | UPDF-DESC-U03-MOVES | UPDF | T4 | pending | ravi |
| 9651 | UPDF-DESC-U02-KEEPOUT | UPDF | T4 | pending | ravi |
| 9799 | UPDF-U03-V2-RIM | UPDF | T4 | pending | ravi |

## T4 by family

AUD 23 · CLK 23 · ASSET 13 · FIX 11 · UPDF 9 · OBSERVE 5 · C 3 · TOOLS 3 · UALT 3 · BUILD 2 · GAPCLOSE 2 · DATA 1 · EXEC-ATOM 1 · DASH 1 · TLDR 1 · CTXREV 1 · REVIEW 1 · GAP 1 · DOC 1 · AUD-STEM 1
