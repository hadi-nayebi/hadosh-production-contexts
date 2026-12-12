# REVIEW-CTX-C-B094 — fresh review of row 0351 (2026-12-12 03:15–03:18 EST)
EVENTS recount: 7 data rows in B094.md CLOCK/EVENTS table = report claim 7. Effective: yes (4 ok, 1 wrong detail fixed in beat file).
1. ok — window 620.133, voice81 matched 620.763 corr 0.983: assets-intake/INTAKE.md:280 row B094 exactly.
2. WRONG detail — title "faint 622.0": reviewer frames review-cut-2e35928.mp4, title-region pixels identical 621.5 vs 622.0 (mean 3.32, max 5), faint 622.2 (max 71), full 622.5 (max 219). Fixed in B094.md EVENTS row + only-changes bullet to absent 622.0 / faint 622.2 / ≈622.1–622.5.
3. ok — pink arrow panel→fan 624.0–625.0: frames 624.0 dot under panel, 624.5 line extending right below panel, 625.0 dot at fan origin.
4. ok — cut line vs final_script: grounded.timing.json "81" line "We can think of this as a text calculator…can change."; final_script.json:1026 id B094, :1027 kind changed, :1028 "That's the calculator again…changes."
5. ok — speech timing: reviewer 100 ms RMS scan (−35 dB) 619–629 s: speech 620.9–623.0, quiet 623.1–623.4, speech 623.5–626.3 (626.4 −37.1 dB), quiet hold to 628.5, next voice 628.6.
Fixes in B094.md: title timing (2 lines), gaps[1] marked ✅ CLOSED in place (gaps_closed=1), maturity raw→checked on 6 verified bullets (layout, only changes, take/wording, timing, curiosity, wording). plan_ready left no.
playbook fix: C-pass fade onsets need a frame at the claimed first-visible time checked at full res/pixels — a 0.5 s grid cannot support "faint at T" when T is grid-aligned and the fade starts after it.
