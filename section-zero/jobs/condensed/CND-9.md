# CND-9: REVIEW (11 jobs) + JSON-M fixes (4) + TOOL (1) condensed · 2026-12-11 07:22–08:26 EST · J0231 · live ec7b72e (v78 B093–094d)

## A. REVIEW (J0211, J0215, J0216, J0218, J0219, J0220, J0221, J0222, J0225, J0228, J0229)
1. **SHOWN TO HADI (verified + merged):** B031–B035 no frozen frames a5b6c60 (J0215/J0218) · runner self-start + job tools
   0a2b214 (J0219) · B079/B082b labels inside frame c52929d (J0222) · B087→B088 no outline pop 05aaa93 (J0221) · B093–B094d
   six branches burst, rough ec7b72e (J0211/J0225/J0228). Passed, not live: P135 tray leak 9dee108 (J0216, waits root lock /
   P051) · P136 slate cross-fade (J0229). Not checked on a real phone with sound yet (all frames from the warm render path).
2. **EFFECTIVENESS** (11): effective **10** — J0211 slates→built, invisible pulses 2→0, mistimed 4→0, label hits 640→304
   samples · J0215 holds 3.4–8 s→longest 2.80 s · J0216 514.3 tray leak→none (fix not yet live) · J0218 merge keeps delta
   exactly · J0219 tests 6/17→17/17, 20/20 · J0221 outline pop 5,786 px→0 · J0222 safe-area frames 353→12 (fade-edge) ·
   J0225/J0228 joint redraw→continuous, root merge clean · J0229 slate blink frames 364→0. **J0220 FAIL** (Noema P071: visuals
   2.13 s late, no own background, validator 4 errors, 4 safe-area hits) — fix list sent r-010, counts effective only once
   acted on. Faked 0. Rate **10/11 = 91%** (CND-8 100%).
   - **Miss:** P071 was built off-live with no own background; slates hid both defects until a review dropped them.
3. **LESSONS → INSTRUCTIONS, edited in place (read back):**
   - `STANDARDS.md` l.95: new **Frame coverage** row — every frame has an opaque background owned by the current stretch.
   - `REVIEW.md` l.6–8 expected duration (CND-9 median 7:47). Already in place from reviewers (kept): l.127 space3d pulse
     gain ≥ +40% (J0211), l.128 placer.py, l.137–140 off-live stretch check (J0220).
   - `COMMON.md` l.22: fast lane **≤ 10 frames per call** (was ≤ 40; 20-frame call killed at 120 s, J0221).
   - `DISPATCH.md` l.236: card title ≤ 8 words, counted when Ravi writes a brief (J0211/J0213 had to cut titles).
4. **NEXT-RUN CHECKS:** Noema P071 resubmit: first node time = slate node, first 2 s slates-dropped frame shows its own
   background (TOOK EFFECT if both hold) · P072–P076 same check before review · next phone pass: sound on, ≥2 stills per pulse.
5. **MEASURED TIME:** REVIEW median **7:47** (3:39–16:38, n=11) — **on target** 8–15 (CND-8 35:46 lagging). One-stretch-per-job
   worked. Outlier J0211 63:05 (verify + joint re-gen + placer + base moved twice).
6. **NEW JOBS:** none: P143 (B094b label crossings, from J0211) already filed; P135-R resume queued.
7. **TASTE ITEMS FOR HADI:** none.

## B. JSON-M fixes (J0203 P126, J0210 P135, J0213 P141, J0217 P142) + TOOL (J0212 P133/P134)
1. **SHOWN TO HADI:** B032–B035 drift camera a5b6c60 · labels safe c52929d · outline pop gone 05aaa93 · tooling 0a2b214.
   P135 reviewed, paused on root lock (8:34 leak still live).
2. **EFFECTIVENESS** (5): effective **4 merged + 1 pending** — J0203 holds 7.9 s→2.80 s · J0213 353→12 · J0217 pop→0 ·
   J0212 17/17, 20/20, dead runner self-heals · J0210 leak→none on branch, not yet live (no effect on live until P135-R).
3. **LESSONS → INSTRUCTIONS, edited in place:**
   - `COMPOSITE.md` l.57–59: hand-edited fragment → same change in params/generator in the same commit (J0213 left b078/
     b086b params stale). l.60–63 **own opaque background + node clock** (film − 2.1333, J0220). l.64–65 **slate seam**: last
     slate holds opaque until the stretch background is (P135/P136).
   - `JSON-M.md` l.67: end a layer under an opaque plate, then check the next seam (P135).
   - Already in place (kept): JSON-M l.66 stills_cam.py (J0203), l.68 outline lines own fade (J0217), l.37–40 safe_audit
     y ≥ 58 (J0213); TOOL.md l.44 no systemd/crontab, self-start from tools (J0212). `CONDENSED.md`: check cross-cutting docs.
4. **NEXT-RUN CHECKS:** P135-R lands right after P051 (root ≤ 2 min) · P141 part 2 (J0227) keeps P142's outline fade
   (frames 630.2–631.3, 640.8–641.0) · any regen of b078/b086b keeps P141 offsets.
5. **MEASURED TIME:** JSON-M median **44:57** (18:47–56:44, n=4) — **lagging** vs 10:22; cause by row: J0210 47:09 lock
   waits + live moved under branch (paused correctly), J0213 waited on b086b lock held by P142, J0203 numeric camera design
   then one render batch. TOOL J0212 35:09 vs 6:18 median (two tools + 37 tests, one-off). Root lock held by P051 since 08:01.
6. **NEW JOBS:** none: P130 root-lock rule already pending (raise priority — blocked P135 integrate).
7. **TASTE ITEMS FOR HADI:** none.

CONDENSE GATE — PASS (STANDARDS l.95; REVIEW l.6–8; COMMON l.22; DISPATCH l.236; COMPOSITE l.57–65; JSON-M l.67; CONDENSED lessons)
