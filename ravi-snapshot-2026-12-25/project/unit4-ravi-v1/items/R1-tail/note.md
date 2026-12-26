# R1 note — draft CHANGES-LOG text: film.py backdrop-mapping warning

Draft only. `film.py` itself was not edited (shared script; coordinator
decides whether/how to fix it). Paste-ready text for CHANGES-LOG:

---

**Warning — backdrop frame mapping in `opening/film.py` (found in Unit 4 v1
review, Fail 1).** For rendered frames f ≥ 1788 the fast renderer takes the
workshop backdrop from `full{f}.png`, and for f ≥ 1859 it uses that backdrop
complete (actors ignored). Those backdrops are rendered at the original
(Cut 16) frame numbers. After the C8 key pull (all keys ≥ 1279 shifted by
−8), rendered frame f shows actors/camera at original frame f+8, so it
needs backdrop `full{f+8}.png` — but `film.py` still loads `full{f}.png`.
Rendered 1788–1900 therefore showed the workshop of original 1788–1900
while the actors were at original 1796–1908, and the CRT dive never reached
original 1901–1908 (last frame 8 frames behind Cut 16; 4→5 join stepped).
Fixed in the delivered video by splicing Cut 16 local 1796–1908 into out
1816–1928, not by re-rendering. **For any future re-render of frames
≥ 1788 from a key-pulled scene, offset the backdrop index by the pull
amount (here +8) for f ≥ 1788, including the complete-backdrop range
f ≥ 1859 — or splice the unchanged Cut 16 tail as done here. Do not trust
a re-render of the dive from the pulled scene until the mapping is fixed.**

---
