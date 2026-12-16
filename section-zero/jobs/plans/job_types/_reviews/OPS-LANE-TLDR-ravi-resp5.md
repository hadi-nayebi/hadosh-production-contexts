# OPS-LANE-TLDR r5 owner response — Ravi (wake0022)
type: OPS-LANE-TLDR v6 -> v7
r2-1: major L3xI4=12 why: checks 0/5 sealing clean hides total check failure from RESPOND; fixed v4, re-planted r4/r5
r2-2: major L3xI3=9 why: queued banana seals with nothing to read back at remote head; fixed v4, re-planted r4/r5
r3-1: major L3xI4=12 why: duplicate bound lines hide contradictory checks/commit behind honest first copy; fixed v5, re-planted r5
r3-2: major L3xI4=12 why: BLOCKED substring lets checks 0/3 seal on submitted wake; fixed v6, re-planted r5
r3-3: major L3xI3=9 why: queued via jobcommit for anything seals with no picked id; fixed v6, re-planted r5
queueR121-1: major L3xI3=9 why: incoherent wake shape (blocked+full checks+findings none, picked none+via jobcommit for none) seals a wake that did not happen as described; fixed v7
queueR121-2: minor L2xI3=6 why: actions none beside non-none findings drops findings silently; fixed in same v7 bump, no separate bump
Owner assess first: queueR121 problems are major/minor above; wake0018 accept r5 stands for r4 fixes, queueR121 is a second stream on same v6 - both credited, one v7 bump. Plants verbatim D1 v7: blocked+3/3+findings none exit 1; picked none+queued via jobcommit for none exit 1; actions none+findings exit 1; honest Context 0000/0010/0020 exit 0/0/0. check_types 101 files 0 defects W-LAYER=39 warn; producer_check 100/0. run_evidence: n-1997-queueR121 plants, Context 0020 pair F4 [L:tldr].
