# Unit 5 two-way representation: pacing (Dec 24, 2026, 12:16–12:40 EST)

The research worker wrote this file and made no renders and no scene edits. Frames are Unit 5 v5b frames (`unit5-ravi-v2/deliver/Unit-05-Ravi-v5b.mp4`). Words come from `../timing/words-u5.json`.

**Hadi, 12:14:57:** "you are very rushing through the two-way representation … you don't need to over explain what it is. You want to show it visually what it is and later we are going to add more details every time we are visiting the bent space."

## How it was measured

Picture motion is the mean absolute frame difference at 160×90, in 6-frame buckets, computed with ffmpeg on 1 thread (`/tmp/motion.py`). In this measure, "still" means 0.00–0.09 and "moving" means more than 0.2.

## What is rushed (measured)

1. **The transition is 66 frames (2.2 s), f1647–1712.** The slide toward the tips and the whole bend happen in one burst, with motion peaking at 5.29 around f1671. The C2a notes record that the camera runs at **2.13× its authored speed** here. At authored speed the same move takes about 140 frames (4.7 s). There is no dashed stage yet.
2. **The view never rests after landing.** "origin." ends at f1690, the picture is still moving until f1712, and "Their fourth coordinate…" starts at f1713. That leaves **0 still frames** before the local view is talked about.
3. **The local view lasts only 4.8 s,** f1713–1856, and narration covers all of it. The unbend starts at f1857 under "We'll stay…".
4. **The look-back handover happens while the narration is talking.** The slide runs f2854–2997 (4.8 s), at an acceptable camera speed. The landing (f2998) falls on "the pattern…" (f2986), so the dashed-to-curves handover would be spoken over.

What is not rushed: the global side view is still for **294 frames (9.8 s)**, f1353–1646, across "From the side…", "two ways…" and "straight lines from the distant origin". It needs no pause. Its only gap is that nothing marks the straight lines as they are named. That gap is a missing animation, not pacing (see the note at the end).

## Phase table: current vs proposed

The proposed timing uses the pauses in GRAMMAR-PLAN.md, with three corrections explained below the table (P2's picture method, P3, P4).

| Phase | Current frames | Current length | Proposed (v7 frames) | Proposed length | What changes |
|---|---|---|---|---|---|
| Pull-back, local → shared ("follow the arrows back … much farther away") | 1215–1352 | 4.6 s | 1215–1352 | 4.6 s | Nothing. The speed reads fine (peak 1.22). |
| Global view settle and hold (common origin, whole straight lines) | 1353–1646 | 9.8 s | 1353–1600 | 8.2 s | Nothing in the timing. The hold ends once "distant origin" is finished (f1584). |
| Slide toward the tips, arrows bunch, straight lines turn **dashed** | — (merged into the 2.2 s burst) | 0 s | ~1600–1752 | **5.0 s** | New stage. It plays in the silence after "distant origin", which grows from 51 to 156 frames (P1). The camera returns to about its authored speed. |
| Bend: curves grow from the hub ("or bend them at the local origin") | 1647–1712 | 2.2 s | ~1752–1810 | 1.9 s | The bend follows the words "or bend them at the local origin" (new frames 1752–1795) instead of racing them. |
| Landing: dashed lines vanish behind the curves, local grid finishes, common grid dissolves | 1701–1712 (inside the burst) | ~0.4 s | ~1800–1840 | 1.3 s | Made into a readable step (P2). |
| Still landed beat before talking | none | **0 s** | ~1840–1878 | **1.3 s** | New (P2). The angled local view holds before "Their fourth coordinate…". |
| Local view with narration ("identical … magnify the differences in the other three") | 1713–1856 | 4.8 s | 1878–2042 | 5.5 s | P3 adds a beat after "identical." The total local view, landed to unbend, grows from 4.8 to about **6.7 s**. |
| Unbend, local → shared ("We'll stay with the straight lines…") | 1857–1964 | 3.6 s | 2042–2149 | 3.6 s | Nothing. The speed reads fine. |
| Return settled before "On the tray…" | 1965–1988 | 0.8 s | 2150–2193 | 1.5 s | P4. |
| Look-back slide ("Now look back down that arrow toward the local origin") | 2854–2997 | 4.8 s | 3059–3232 | 5.8 s | P5 stretches the slide. The handover now lands before "As the shafts line up". |
| Look-back landed hold ("…comes back into view." to unit end) | 2998–3095 | 3.3 s | 3233–3330 | 3.3 s | Nothing. The grid holds and carries across the 5→6 join. |

**Passage f1472–1990 ("two ways" to settled):** now 518 frames (17.3 s); proposed 723 frames (24.1 s).

## Pauses (voice moves only; every word bit-identical)

Every pause is cut into room tone between words. The method is the same as the approved item-27 pause.

| # | Voice cut (v5b frame) | Words before / after | Gap now → after | Added | Reason |
|---|---|---|---|---|---|
| P1 | 1610 | "…from the distant **origin**" / "**or** bend them…" | 51 f (1.7 s) → 156 f (5.2 s) | **+105 f (3.5 s)** | The camera slides to the tips at about its authored speed (about 105–110 frames) and the straight lines turn dashed, which needs about 1.5 s to read. **Listening flag:** this is a long silence at the sentence hinge before "or". It suits the move and is Hadi's ear to judge. The fallback is +75 f (4.2 s gap), with a slightly faster slide. |
| P2 | 1704 | "…at the local **origin.**" / "**Their** fourth coordinate…" | 23 f → 83 f (2.8 s) | **+60 f (2.0 s)** | Landing plus a still beat. This is a picture pause, not a speech pause. |
| P3 | 1772 | "…is **identical.**" / "**Here** we magnify…" | 24 f → 44 f (1.47 s) | **+20 f (0.67 s)** | Changed from the plan's +30. +20 keeps it inside the researched idea-pause range (1.1–1.5 s). The landed beat in P2 already gives the fan its first still look. |
| P4 | 1980 | "…when we need **it.**" / "**On** the tray…" | 27 f → 47 f (1.57 s) | **+20 f (0.67 s)** | Changed from the plan's +30. This is a section-shift pause (local → shared comparison). The common grid returns during the unbend, so it is already settled. |
| P5 | 2944 | "…toward the local **origin.**" / "**As** the shafts line up…" | 26 f → 56 f (1.9 s) | **+30 f (1.0 s)** | The dashed lines vanish behind the curves and the local grid builds before the pattern sentence. |

**Total: +235 frames (+7.83 s). Unit 5 grows from 3,095 to 3,330 frames (1:43.2 → 1:51.0).** With the plan's original P3/P4 (+30 each), it would be +255 frames, giving 3,350 frames.

## Picture method at the cuts (OBJ: needed so nothing freezes)

The kit's pause insert (`retime_scene.py --pauses`) **holds** the picture at the cut frame. That is right only where the picture is already still.

- **P1 (f1610):** the picture is still (f1599–1646 measured 0.00). A hold is fine, and the new slide and dashing are new keys placed inside it.
- **P4 (f1980):** still (from f1965). A hold is fine.
- **P2 (f1704):** the picture is still moving (landing; bucket f1701 = 2.30). A hold here would **freeze mid-landing**. The voice cut stays at 1704 (room tone). The picture gets a smooth cubic time-warp across f1690–1712, the same method as C2a (0 mismatches), so the landing finishes inside the added frames.
- **P3 (f1772):** inside the light sweep (f1725–1789; bucket 0.14). Use a warp across the sweep, not a hold.
- **P5 (f2944):** the camera is mid-slide (motion peak 1.09–1.14). A hold would stop the camera dead. Warp the slide across f2854–2997.

Voice and picture insertion points do not have to be the same frame. Only the words must land on their frames in the retimed picture. Review checks that each warp has no speed jump.

## Music (rule kept: one continuous run per unit, volume only)

Recording `src/workshop-score.f32.wav`: 262.032 s long. Its own fade starts at about 256 s. The plan target is to end by **250 s or earlier** (TAIL-PLAN).

- Unit 5's run (in-point 59.372 s) simply plays 7.83 s longer, with no edit inside the unit.
- Unit 6 stays seamless. Its in-point moves +7.83 s (+376,000 samples) to wherever Unit 5 now stops, as was done for item 27.
- Unit 6 now: in-point sample 7,801,864 (162.539 s) + 2,346 frames → it **ends at 240.739 s**.
- Unit 6 after this change: **ends at 248.57 s**. That passes the target (margin 1.43 s) and is 7.4 s before the recording's fade. With the plan's +255 frames it would end at 249.24 s (margin 0.76 s).
- 6→7 was already a restart. The outgoing run plays 1 s past Unit 6's end (249.57 s), which is still before 256 s.
- **Flag (tight):** after this, Units 5 and 6 together can grow only about 1.4 more seconds before Unit 6's music crosses the 250 s target. They can grow about 7 s before the recording's own fade. Any further growth in Unit 6 (its fade-out or new pauses) has to be checked against this. If it doesn't fit, the clean fix is to move the 4→5 restart in-point earlier, which needs its own similarity check. Never cut or loop the music.
- Unit 6's voice is untouched; only its music offset changes. Joined-film times after Unit 5 f1610 shift by up to +7.83 s.

## Transcript

**No change needed.** Pauses and picture timing make it clear. Nothing goes to fal and no voice is generated.

## Note, not pacing (TASTE, Hadi's call)

During the 8–10 s global hold, nothing visibly answers "straight lines from the distant origin" (f1541–1584). By the missing-animation rule, a single glow run out along the straight shafts from the common origin on those words would acknowledge it with the minimum motion. That is new animation, so it is listed here and not proposed as part of the pacing.

> SUPERSEDED 12:40 by Hadi: no pause above its researched type range (sentence 0.7–0.95 s, idea/section 1.1–1.5 s, question ~1.6 s). P1 5.2 s and P2 ~2 s gaps are out; the slide runs under narration.
