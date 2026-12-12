# REVIEW-PLAN-VERT-B044-B047-RW — review of PLAN-VERT-B044-B047 (row 2450), plan plan/PLN-B044-047-v2.md
Reviewer row 2455, ravi, 19:06–19:20 EST. Read-only: no scene JSON, fragment, asset or branch writes. I made 12 edits in the plan, each marked `[REVIEW fix]`. Evidence I added: jobs/PLAN-VERT-B044-B047/review_cut_8.jpg (8 cut frames).

**VERDICT: PASS-WITH-FIXES.** The plan has the right spine: code is the timetable, the cut is the check, the camera stays fixed, only the arrow moves in B045, there is one writer per fragment, and G-B1 is correct. Five facts were wrong and two rows are too big. All five wrong facts are fixed in place. The rows still need splitting before EXECUTE.

## Five checks
1. **Landed / not-landed (§1–2): ok, with 1 wrong claim.**
   - The F5 shell `jobs/F5/wt/system/scenes/section-zero/b041-045.json` places ravi-b044 [295.386633, 298.787258] and ravi-b045 [299.237258, 305.547675] ✓.
   - The F5 wt lists b001…b041-045 only ✓.
   - BA-B044 validate.txt:1 shows `ERROR beat B043 … not contiguous` ✓.
   - B41-A4 MANIFEST has houseboat_b044 (+@2x, _lit, _lit@2x) and contact_shadow ✓. The @2x is a Lanczos upscale of the 420×280 source. That is fine: at 1080p the hull needs about 261 px.
   - Caveat: "no b046-050 fragment exists anywhere locally" is not literally true. Pre-reset copies sit in `_archive-2026-12-11-reset/…` and `.sz_jobs_base/jobs/J0118-values-merge/…`. Those are the garbage era the 09:02 reset deleted, so T1 is still right not to use them.
   - **WRONG:** row F3-A3 says "NOT LANDED — no files". F3-A2 already made the strip set, including the slot-4 variant `tag_shsq.png` (jobs/F3-A2/MANIFEST.json:196), but in the wrong palette (see the PLN-B040-043-v2:24 review fix). Fixed in place: A2 means re-making it with jobs/F3-A2/make_chips.py.
2. **BEFORE numbers: mostly ok, 1 arithmetic error.**
   - M1 and M2 are 0/43 (280.0→301.0 @0.5 s is 43 slots ✓; nothing is built).
   - Cut gaps check out: 285.19−283.94 = 1.25, 291.68−290.90 = 0.78, 295.46−294.62 = 0.84, 300.96−300.10 = 0.86 ✓.
   - From cut_diff_0p5.txt, a 0 at t means no change over t−0.5→t. That gives stills of 283.0→284.5 = 1.5 s ✓ and 294.5→298.5 = 4.0 s ✓ (the B047 cut defect is real; the corner shows from 299.0).
   - **WRONG:** zeros at 292.0–293.5 mean 291.5→293.5 = **2.0 s**, not ≈2.5. Fixed.
   - The sheet matches the code's states: strip still there at 280.5 and gone at 281.0; hull visible 281.5–284.5 with the houseboat plate below it; strip back at 285.5; `?` open at 294.5; strip gone at 301.0 ✓.
3. **Execution rows: owner, dependency and done-when on every row ✓, but two rows are oversized.**
   - J1 has 7 keyed items (strip out, hull in, leader, ring, trace, cross-fade, hull out). J2 has 3 gestures × 4 prims, plus strip-in, highlights and 3 pulses. Neither fits in about 5 min. Split noted in place: J1a/J1b and J2a/J2b, run sequentially on b041-045.
   - T1 didn't name its validator. Fixed in place: tools/validate_scene.py.
   - T1 writes into `jobs/PLAN-VERT-B040-B043/wt`, which doesn't exist yet. It depends on sibling T0, which is correct.
4. **Decisions vs Hadi, ARC and code.**
   - Walkthrough `context/HADI_WALKTHROUGH_20261211-1352.md:13` (cutter + houseboat, argue similarities) and `:14` (step inside for the fourth number) ✓.
   - ARC `context/HADI_ARC_20261211-1635.md:25` puts ARC-4 at B034/36–B048 ✓.
   - D5 (arrow only) matches B045.md:146 (Hadi 10:21) and ending.py:78–92 ✓.
   - D10/G-H1 (hull + plate) is backed by B044.md:130 (Hadi 10:15 rule) against cut 281.5. It is correctly left OPEN.
   - These code timings are verified against `assets-intake/workshop/ending.py`: strip out at B044 line start −.53→−.05 and back in at moves −.04→+.42 (:131–132); hull out at moves −.70→−.12 (:129); gestures launch→word+.08 with return min(tm+.43, next−.36)→next−.01 (:83–86); the `this` index-1 is the second "This" = take 2.68 → cut ≈287.71 ✓; slot fourth −.15→+.32 with a 24 px edge (:50, :62–66); corner start perpendicular −.16, end entry −.15, lengths .63/.76/.50 with draws staggered .15 (:94–114).
   - **WRONG (3):**
     - (a) Strip colours were written in BGR order. strip() draws with PIL in RGB, so rust = (149,70,32), `?` = (147,67,30), words = (58,65,57) (ending.py:37–40). As written, the rust would have rendered blue. Fixed in §3.11, §3.12 and the A2 done-when. The cv2 prims (leader (172,211,142), arrow (29,103,74), dashed (91,117,100), corner (78,120,112)/(94,141,135)) were flipped correctly.
     - (b) Glow onset: clip(t1+.52,0,2.15) only saturates at t1 = 1.63, so glow runs from ≈282.53 to 282.74 cut (≈ "home" −0.05 → +0.16), not 282.45–282.80. On our clip the onset depends on the spacing of both "houseboat" and "home". M4 "−0.22 ±0.05" was the ramp start, not the glow start. Fixed: J1 keys the formula.
     - (c) Hull-in is effectively 0.60 s, not 0.37: the outer mix of .37 multiplies the inner vis smooth(param,.30,1.12) (beat41.py:79). Fixed in §3.2 and §6.
5. **Boundary + census: ok.**
   - G-B1 is correct: ending.py:131 uses `T['home']['start']`, which is the B044 line start. The dispatcher already put the r2 note into PLN-B040-043-v2:112, so the sibling's J5 must not key a strip fade-out.
   - Sibling G1 (lifted-grid exit) doesn't touch B044–B047: the grid is gone by B040 in the cut, and this plan inherits a grid-free B043 end frame.
   - Sibling G2/G2b (speedboat/cutter ray colour): the speedboat dims with the 11 from B042. The cutter is half of the selected pair in B044–B047, so **whatever colour G2b settles for the cutter ray (amber (193,131,36) at 265.1 vs green) has to carry through B047**. The plan's D11 doesn't say this. EXECUTE should sample the cutter shaft in cut 281.5/286.5 before J1a.
   - Census: all nine are named in §6, with planned counts, and are explicitly deferred to VERIFY because there are 0 nodes ✓. PACING (D7, 0.9 s), DENSITY (≤4 per beat, staggered) and CLUTTER are hand-counted ✓.
- **13-arrow rule:** it holds. B045 draws stripped() (12 others) plus the moving houseboat arrow (ending.py:70–92). Added G-13: B047's end frame is the 13-direction hand-off into the next vertical's 4th-dimension switch. The "11 dimmed to 30 %" claim during B045 is unverified, because stripped() and `selected` are both flower(1068) (ending.py:12, :75). J2a must sample cut 286.5 before keying any dim.

## Fixes needed before EXECUTE
- F1 (done) F3-A3 → F3-A2 assets exist; A2 = re-make with code palette.
- F2 (done) Strip colours RGB (149,70,32)/(147,67,30).
- F3 (done) Glow formula and M4 target. Hull-in 0.60 s.
- F4 (done) Still 2.0 s. T1 validator named.
- F5 (open) Split J1→J1a/J1b and J2→J2a/J2b as new rows (sequential on b041-045, after sibling J5).
- F6 (open) Cutter ray colour carries the G2b decision through B047. Sample cut 281.5/286.5.
- F7 (open) Check the dim state of the 11 during B045 on cut 286.5 before J2a.
- Dependencies stay: sibling T0, J6, A1 and J5 (r2) first.

playbook fix (PLAN.md step 2): every colour cited from ChatGPT code names its library. cv2 tuples are BGR and PIL tuples are RGB; convert only the cv2 ones.
