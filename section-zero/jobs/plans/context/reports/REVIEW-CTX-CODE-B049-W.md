# REVIEW-CTX-CODE-B049-W — review of CTX-CODE-B049-W (row 2340, B049, CODE, ARC-5)
Reviewer row 2385 · ravi · 18:24–18:27 EST · json_writes=0
Sources checked with wc -l + sed -n in assets-intake/computer/ (render.py = 238 lines, matches report).
1. cell2 = film('Radial-map-snapshot.png') @ render.py:57 — OK (exact line 57)
2. s2=.84 @ render.py:60 — OK (line 60 `s2=.84;s3=.64`)
3. halo call `if halo:glow(im,C,124,1)` @ render.py:111 — OK (line 111, inside plot() def at :109; cutter skip at :114 also confirmed)
4. void = Computer-void-start.png, mask circle (640,360) r=23, cv.inpaint TELEA @ render.py:17-19 — OK (lines 17,18,19 exact)
5. photo grow scale + `if t<9.7` + extraction=ease(t,5.65,8.75) @ render.py:166-168 — OK (166 if, 167 scale, 168 extraction; 170 name-colour addWeighted 4.95–5.6 also confirmed)
verified_ok=5 verified_wrong=0 · 6 rows present in B049.md `## PICTURE (from code)` → effective: yes (provisional block stands, no amendment)
Flipped raw→checked: photo.grow, photo.names-colour, photo.dissolve-halo, arrows.flat-2d, void.base. `words` stays raw (review-word-timing.json / clock offset not in the 5 claims; offset still OPEN).
playbook fix: CODE write-half reports should list one claim per pasted row (6 rows, 5 claims left `words` unverifiable this pass).
