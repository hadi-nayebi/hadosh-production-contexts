# Grid timing: what's wrong and the proposed fix

Hadi asked on Dec 24, 2026 at 01:31: *"The grid lines appear and they disappear too fast. They are not at pace of the narration."*

This report measures every local-origin grid event in the delivered films (Unit 5 v5b, Unit 6 v4b) against the spoken words. Grid numbers come from the kit's own state function, using the exact settings each unit was baked with. Words come from free local faster-whisper on the delivered voice tracks, cross-checked against the speech energy. Unit 4's approved source grid was measured from the delivered Unit 4 v4 picture.

## 1. What the viewer sees now

| Event | Sentence it serves (spoken frames) | On screen | Held at full strength | Exit starts | Problem |
|---|---|---|---|---|---|
| **Unit 4 source grid** (approved look) | "Let this grid mark a reference speed… without touching size or history." (134–504) | ~140–520, **~12.7 s** | **~10 s** | after "history." | none: this is the reference |
| Unit 5 A1 (0:10–0:18) | "That third number lifted some arrows above the plane and sent others below it." (417–530) | 303–537, 7.8 s | 5.4 s | 495, during "sent others below it" | small: the photo-02 crossfade at 530 forces the exit |
| Unit 5 A2 (0:23–0:29) | "…how one differs from the next." (627–717), then "But what makes them all boats?" | 694–880, 6.2 s | 3.8 s | 838 | none |
| **Unit 5 B (0:55–0:57)** | "Or bend them at the local origin." (1648–1699) | 1648–1726, **2.6 s** | **0.3 s** | **1684, on "origin"** | **rushed** |
| **Unit 5 C (1:36–1:39)** | "Now look back down that arrow, toward the local origin." (2841–2939) | 2895–2990, **3.2 s** | **0.8 s** | 2948, under 0.3 s after the sentence | **rushed** |
| **Unit 6 D2 (0:17–0:20)** | "We chose three because we can picture three dimensions at once." (507–591) | 505–594, **3.0 s** | **0.6 s** | **552, before "dimensions" is spoken (555)** | **rushed, and the pulse misses its word** |

Picture: [timeline-u5.png](timeline-u5.png), [timeline-u6.png](timeline-u6.png), [timeline-u4.png](timeline-u4.png). Words sit on top and grid strength below. Orange is now, teal is proposed.

## 2. Cause, in plain words (T3)

1. **The kit forces every new event to last 70–100 frames (2.3–3.3 s).** The guard in `kit/origin_grid.py` `Spec.check()` refuses anything longer unless the grid already existed. That length came from a research reading ("a short event"), not from the narration.
2. **Inside that window the grid has no hold.** The kit's opening grows from the centre outward for about 36 frames to near full (lines finish at about 55). The exit thins and retracts for 42 frames, and it starts at `leave − 42`. In a 78-frame event like B, the exit starts 36 frames after the grid appears, the same frame it reaches full strength. So the grid arrives and immediately leaves. Held time is 0.3 s (B), 0.8 s (C) and 0.6 s (D2).
3. **Each event is timed to one word, not to its sentence.** Every event was placed around the pulse word, so the exit lands on or just after that word while the narrator is still talking about the origin. In B the exit starts on "origin". In D2 it starts before "dimensions".
4. **Unit 6's pulse uses a stale word time.** D2 used "dimensions" at f543 from Cut 16's word list. In the delivered Unit 6 (after the lock-package pause changes) "dimensions" starts at **f555** (whisper 558, voice-energy onset 555). So the ring peaks at 547, on the second "three", and the grid is already fading when the word comes.
5. **The approved vocabulary was a sustained grid, not a flash.** Hadi's reference, Unit 4's grid, stays about 12.7 s and holds about 10 s through four sentences. Its pulse is a short accent while the grid holds. The kit copied the build, pulse and exit, but compressed the hold to zero.
6. **Unit 5 B also shrank to 42.5%** (the frame-edge fix). That is a size issue, not timing, but a small, brief grid reads as even more fleeting.

Sourced guidance ([T2-GUIDANCE.md](T2-GUIDANCE.md)) agrees on the missing piece: an explanatory graphic needs **in → a still, readable hold → out**.
- Viewers look at a named object about 200 ms after the word starts, so the grid must already be there.
- Broadcast graphics hold 3–5 s.
- The BBC subtitle rule allows a graphic to lead the speech by up to 1.5 s and outlast it by up to 1.5 s.
- A hold of 2 s or more and a total of 4–6 s fit a supporting element.

## 3. Proposed rule, one for the whole film (T4)

The grid is video-agnostic vocabulary, so the same timing rule applies in every unit. The look is unchanged: same centre-out build, same single pulse, same 42-frame thin-and-retract exit, same soft edges. Only *when* things happen changes.

1. **Anchor to the sentence.** Each event serves the sentence that names or uses that local origin. The key word is the word that names it ("local", "dimensions", "plane", "next").
2. **Open so it is fully there when the key word starts.** `appear = key word − 40`, but no earlier than 0.5 s before the sentence starts and never before the origin is on screen.
3. **Pulse on the key word** (ring peak 4 frames after the word starts, unchanged). Use the delivered unit's own word times, never an older cut's.
4. **Hold at full strength through the end of the sentence plus 20 frames (0.67 s).** The hold is at least 60 frames (2 s). If the sentence is too short for that, first open earlier (to the limit in rule 2), then keep holding into the next sentence while that local origin stays on screen. The exit never starts inside a word.
5. **Exit unchanged** (42 frames, thin, then outer lines retract). It must finish before a hard boundary: a photo, a change of origin, or the unit's last frame (so joins stay unchanged).
6. **Quiet pauses stay quiet:** no pulse in a question pause. A still, held grid is not an accent, so it may sit through a pause.
7. **A grid that already holds longer keeps its window** (Unit 5 A1, A2).

The kit change replaces the 70–100-frame guard with "held ≥ 60 frames at full, exit after the sentence ends". It is code only, and the self-test runs again.

## 4. Per-event new frames

| Event | Now: appear / pulse word / leave | Proposed: appear / pulse word / leave | Held at full | Notes |
|---|---|---|---|---|
| U5 A1 | 303 / 482 / 537 | unchanged | 5.4 s | bounded by the photo-02 crossfade |
| U5 A2 | 694 / 713 / 880 | unchanged | 3.8 s | leaves with the axes |
| **U5 B** | 1648 / 1676 / 1726 | **1634 / 1674 ("local") / 1804** | 0.3 → **3.3 s** | Full when "local" starts. Holds through "Their fourth coordinate is identical." (the bent fan sits still at the local origin) and starts leaving after "identical." (1762). The faint held grid sits under the light sweep (1725–1789). It stays below the dimmest shaft, so it is not a competing accent. |
| **U5 C** | 2895 / 2923 / 2990 | **2875 / 2913 ("local") / 3001** | 0.8 → **1.8 s** | Pulse moves from "origin" to "local", the same word as B. Opening earlier than 2875 is impossible: while the camera is still side-on (before ~2875) the grid plane runs off the frame at any size (measured: line ends 5.1/255 at the edge even at 0.5x). So C holds 1.8 s, short of the 2 s floor, and the alternative (fading through "the pattern…comes back into view") is Hadi's call. Gone before "the pattern…comes back into view". Unit 5's last frame and the 5→6 join stay unchanged. |
| **U6 D2** | 505 / 543 / 594 | **515 / 555 ("dimensions") / 653** | 0.6 → **2.2 s** | Pulse now lands on "dimensions". The three dashed axes hold until 611 and fade with the grid to 653 (they currently fade 560–594). Exit runs through the pause before "So let's choose a different three." (634). Label cards are masked as before. |
| Unit 7 (future) | — | same rule | — | B066 "local map again" opens the grid, B068 Z rises, B071 fades on the pull-back |

Overlap checks:
- **Photos:** A1 and A2 are untouched. B, C and D2 are nowhere near a photo.
- **Question pauses:**
  - U6 quiet range 358–428 is untouched.
  - U5 B's hold passes the pause 1699–1716. That is a sentence pause, not a question.
  - U5 C's exit runs 2959–3001, partly under "As the shafts line up".
- **Other accents:** the B pulse ring (1670–1724) ends before the light sweep starts (1725). The D2 ring (551–605) rides the existing glow on "dimensions", which the standard allows. Whether the axis glow itself sits on the right word is checked in the proof.
- **Music:** nothing is synced to music.

Cost to roll out after Hadi's yes (estimate, from tonight's measured rates):
- Unit 5: retime B and C with the splice method (about 5 min each, no full rebake), then a full render (about 12 min) and review (about 12 min).
- Unit 6: retime D2 and the axes (about 5 min), then a full render (about 9 min) and review (about 12 min).
- Kit guard change and self-test: about 10 min.
- Then rebuild joined Units 1–6 (about 2 min).
- Total about 1 h 10 min of slot time plus reviews.
