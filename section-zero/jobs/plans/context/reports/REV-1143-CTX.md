# REV-1143-CTX (row 16811) review 2026-12-13 11:52-11:58 EST
STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=3 json_writes=0 plan_ready=yes
CLAIMS:
1. 3301 LAYER-B073-1 ok4/wrong1 eff-no HOLD: _landed 10:11:42 entry885583d8e656 json_write true, inbox computer-void x2, report exists; validator did-not-finish + still t538.003794 absent; redo 16931 dl12:30 proof owner ravi.
2. 3268 LAYER-B065-4 ok3/wrong2 eff-no HOLD: _landed 07:50:35 validator68->68; still absent, report missing, B066 spacing unproven; existing redo 15754 dl12:30.
3. 3267 LAYER-B065-3 ok4/wrong1 eff-no HOLD: _landed 09:26:47 validator61->61, inbox 498.056584 x14, report exists; still absent; existing redo 15753 dl12:30.
4. 3289 LAYER-B071-1 ok2/wrong3 eff-no HOLD: _landed 08:21:07 validator1->1; void old clock covers 0s, still absent, report missing; existing redo 15755 dl12:30.
5. 3302 LAYER-B073-2 ok3/wrong2 eff-no HOLD: _landed 10:33:29 entryf013c0f8e1bc, plaque times in inbox; validator did-not-finish, still absent, report missing; redo 16971 dl12:30.
Scorer COMPLETENESS.json 11:48: B065/B071/B073 plan_ready yes (L-560), prior blocks stale no corrected.
Defect twice+: missing producer report 3/5, 390px still absent 5/5, validator did-not-finish 2/2 B073.
maturity: raw
