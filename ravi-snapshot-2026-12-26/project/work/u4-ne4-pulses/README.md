# U4-NE4-AXIS-PULSES — NE-4 B043 axis tag pulses fill

Fill: `unit4-build/spec-rows-NE4-pulse-fill.json`, entries 9 (replace_channel, same shape as
the NE-1 fill; apply after NE-1). Pulse 1 to 1.12 to 1, up 14 down 14, peak_after_word 4.

- Tag | SIZE word 1100 peak 1104 window 1090 1118
- Tag | EARLIER word 1114 peak 1118 window 1104 1132
- Tag | RECENT word 1114 peak 1118 window 1104 1132
- speed NO PULSE: Tag | SPEED runs [[84, 514]], word 1139 would-be peak 1143 — the tag is
  not drawn then and has no anim channel (build.log), so pulsing it changes nothing seen;
  scaling the story prop axis was not invented. Evidence in the fill values.speed.

Rebuild, from PROJ `python3 work/u4-ne4-pulses/build_fill.py` (log build.log).
Proof, from PROJ `python3 work/u4-ne4-pulses/proof_ne4.py` (log proof.log): CHECK PASS on a
copy of spec-c2, census files 19 anim channels+static 1067 judged 1067 unjudged 0,
PROOF PASS known-bads caught 5 / 5 (pre-fill, +10 shift, dropped entry, outside-window
change, empty fill). Per-frame outside-window diff is zero; every untargeted channel and
every other file identical.

Named limit: no Blender/picture proof — fill values only, judged on spec curves; the merge
owner applies NE-1 then this fill and the chunk build shows it. No real input reaches a
drawn SPEED tag at B043 (runs above), so no must-fix is hidden by the no-pulse declaration;
if Hadi wants the speed axis itself to pulse, that is a new decision for the coordinator,
not invented here.
