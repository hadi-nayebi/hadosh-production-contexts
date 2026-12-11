# J0167 REVIEW of J0132 P110b @ 59b6c97 (rev-j0132b) — FAIL
1 validator 0 errors (2 warn) PASS · 2 slates 89, beat-contiguous 240.145→825.768 in FILM time, no gaps PASS (but see F1)
3 drift: min edge margin 2.81 px h / 7.21 v, longest <0.05 px/frame run 1.5 s (~684 s) PASS
4 voice: 0 new overlaps; B082a–d silence 23.6 s (555.36→578.96) expected; slate clip lengths = wav lengths PASS
5 text = narration+title by construction, contrast over white 11.7/8.2/8.0 PASS; cap heights 26 (narration) / 28 (title) / 18 (tag) px → FAIL (floor 27, target 34)
6 playUntil B109 = 825.768 = duration PASS · 7 files as expected, BUT branch is 8 behind sz-p110a (B036–045 builds, playUntil B045) FAIL
8 pixels: plate fills, card legible on 1280; frames 7203–7266 still B035 tray, 7272 plate hard-cuts in → F1
F1 slates sit under root clock (film-local = T−2.1333): every card/plate is 2.13 s late vs voice.
Fixes: rebase on sz-p110a head; gen_slates map times through inverse root.clock; fonts 48/48/48 px, W_PANEL 1200 (max card 555 px).
