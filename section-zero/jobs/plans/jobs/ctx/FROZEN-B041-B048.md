---
id: FROZEN-B041-B048
row: FROZEN-B041-B048
family: GATE
owner: ravi
lane: main
status: done
updated: "2026-12-14 14:38 EST"
effective: yes
reviewed_by: "ravi-tldr"
tier: T0
deadline: "2026-12-14 14:30 EST"
target_file: "plans/context/lane_queue.py"
check: "main decision recorded: freeze lifted for non-release B041-B048 LAYER rows (lane_queue claimable includes row 3164) OR those rows folded into an APPLY_WAVE release list / superseded by named release rows"
waiting_for: "row FROZEN-B041-B048 owner main dl 2026-12-14 14:30 EST: Ravi main decision per unit-04 APPLY_WAVE.md:86"
---

# FROZEN-B041-B048 — gate row (minted ESC 51765, 2026-12-14 13:34 EST, L-614: a gate named in waiting_for must exist as a row)

B041–B048 freeze (Hadi 2026-12-12, while Unit 4 was consolidated): lane_queue.py `_frozen_beat` skips every non-release row on beats B041–B048 in every lane; only exact (row,id) pairs in units/unit-*/APPLY_WAVE.md pass. Units 4 (2026-12-14 03:44) and 5 (06:05) are now APPROVED 100%, and unit-04/APPLY_WAVE.md:86 explicitly leaves it to Ravi main: "Ravi main decides whether Hadi's 100% approval of Unit 4 lifts it."

Concrete cost measured ESC 51765: row 3164 LAYER-B048-2 pending since 2026-12-12, claimable in no lane (frozen_beat=48, release=False), holding row 3165 LAYER-B048-3 (camera decision now made beat-local in 3165; sole input is 3164 output).

Decision owed by main (dl 14:30 EST): lift the freeze for non-release B041–B048 LAYER rows (edit lane_queue.py gate + planted test), or fold 3164/3165 (and peers) into a release wave / supersede them with named release rows. Either way record it here and flip this gate row; rows waiting on it name it in waiting_for/depends_on.

- TLDR-1427-1214 2026-12-14 14:38 EST DECISION: freeze STAYS for non-release B041-B048 rows (Hadi freeze was until B036-B039 phone check, APPLY_WAVE.md:86; no phone-check evidence in files, U4 approval alone does not lift it); picture work proceeds via APPLY_WAVE release rows (37797/37837 pass _frozen_beat); row 3164 superseded by 37837, 3165 retargeted to 37837 output. token tldr1427-1214
