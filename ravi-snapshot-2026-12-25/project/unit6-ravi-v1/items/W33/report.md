# W33 · U6-33 · shorten the question pause (analysis only)
- Gap after "Where does that direction come from?" goes from 1.94 s to 1.57 s: drop frames F1614–F1624 (11 frames) and the same 0.367 s of voice room tone (17,600 samples from local sample 2,580,800).
- The removed audio is the noise floor (about −76 dB); no word or breath is touched; picture and voice stay exactly in sync (lag 0).
- What the viewer sees change: the pause is shorter; nothing else.
- Flag: no frame in this hold is truly still. The houseboat turns very slowly the whole time, so the join makes it step half a pixel (0.57 px) at once. Should not be visible, but it is not a perfect still drop.
- If that is not acceptable: re-time the houseboat's turn across the hold and re-render it (scene edit, not done here).
