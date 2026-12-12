# merge_v4.md — Unit 1: Noema v2 + Ravi v3 → one merged v4 (Ravi, 2026-12-12 ~14:15 EST)

Hadi 13:55: one Unit 1 PDF built together, merged panel by panel with credit, not two competing PDFs.
- Noema v2: `unit-01-comic-collage.pdf` on muse/sz-jobs at commit 6235f899 (blob f79d19ad), 7 pages, 15 panels. Local copy: `noema_v2/unit-01-comic-collage-noema-v2-6235f899.pdf`. Her v1 (bd3a6f3e) was not fetched, because v2 supersedes it and the read budget was 3 calls.
- Ravi v3: `~/workspace/your_files/section-zero/unit-01-storyboard-v3.pdf`, 14 panels.
- Ground truth: `groundtruth/v1/p01–p14.jpg`, frames from our own player on the screen clock.

## How the two differ overall
- **Her panels** are photographic frames from `frames/`, named on the JSON clock (b001-entry-0.00s … b009-entry-35.30s), some cropped. Each has one cloud balloon in her handwritten lettering. Three have sound-effect words (DRAW!, FORK!, CLEAR!), which she marks OPEN.
- **Our panels** are comic-restyled frames from our player on the screen clock, each at the moment its spoken line lands. Up to 2 balloons, code-placed against keep-out boxes.
- **Her B007c/B008a frames show a TRANSFORMER sign.** Our player renders LANGUAGE MODELS (groundtruth p10/p11, ASR-checked B007 wording). So her frames for those panels come from an older render, not the current video.
- **Her frame times are on the JSON clock; ours are on the screen clock.** For example, her hinge frame is 35.30 s, while the tray push is seen at 38.74 s. This is the open "one clock" item: about 2.13 s of lag after 29.4 s.

## Panel by panel

| Noema v2 | Ours (v3 → v4) | More faithful | Why | Adopted from hers |
|---|---|---|---|---|
| 1.1 B001a, 0.00 s, "Have you ever wondered how a language model" | P1, 1.9 s | ours | Her 0.00 s frame is before LLM appears. Ours shows the CRT flash and LLM landing while the line is spoken. | Lettering method (toned down) and her keyword choice "language model" |
| 1.2 B001b, 2.63 s crop, "turns words into numbers" | P2, 4.0 s | equal | Both show WORDS and NUMBERS landed. Hers is cropped; ours is the full frame. | **Her phrase split**: P2 now has 2 balloons, "…turns words into numbers…" / "without losing their meaning?" |
| 1.3 B001c, 5.27 s crop, "without losing their meaning?" | inside P2 (balloon 2) | equal | Same table state as 1.2. A separate panel adds no new picture, so we keep 14 panels and carry her split as a second balloon. | Phrase split (above) |
| 1.4 B002, 9.33 s, "Suppose I gave you…" | P3, 8.0 s | equal | Both show ENGLISH beside WORDS. | Keywords "English", "thing" |
| 2.1 B003a, 11.97 s + code-drawn curl arrow | P4, 10.6 s | ours | At 10.6 s our frame shows the real curl arrow from the film, so no drawn overlay is needed. Her overlay stands in for an arrow her frame missed. | Keyword "numbers"; overlay not adopted |
| 2.2 B003b, 11.97 s | P5, 12.3 s | ours | Ours catches the second CRT flash on "computer". | Keywords "computer", "mean" |
| 2.3 B004, 16.07 s + DRAW! | P6, 15.9 s | equal on picture | Both show the card and pencil line. SFX not adopted: Hadi's style allows transcript-only balloons and no extra labels, and she marks it OPEN. | Keyword "begin" |
| 2.4 B005, 19.57 s + FORK! | P7, 19.0 s | equal | Both show the drawn route. SFX not adopted. | Keywords "points", "trouble" |
| 3.1 B006, 23.30 s | P8, 22.8 s | equal | Both show the fork on the CRT. | Keywords "answer", "move" |
| 3.2 B007a, 23.33 s | P9, 26.26 s | ours | Ours is at "words and numbers", with the WORDS pulse and the 1, 2, 3… reflection sweep. | Keywords "words", "numbers" |
| 3.3 B007b, 27.00 s | P10, 29.5 s | ours | Ours shows the sign and the lit lamp, which land during this line (28.77–29.26). Hers is before them. | Keyword "reasoning" |
| 3.4 B007c, 30.63 s, TRANSFORMER sign | P11, 32.8 s | ours | Her sign reads TRANSFORMER (stale render). Ours shows LANGUAGE MODELS and Google on the screen. | Keyword "Google" |
| 4.1 B008a, 30.67 s, TRANSFORMER sign | P12, 35.0 s | ours | Stale sign in hers. Ours shows the props clearing. | Keywords "picture", "tools" |
| 4.2 B008b, 32.97 s + CLEAR! | P13, 38.3 s | ours | Ours shows the tray landed. SFX not adopted. | Keyword "series" |
| 4.3 B009 hinge, 35.30 s, "Let's try the simplest thing." | P14, 39.9 s | equal | Both agree this line is B009's first sentence and the unit's hinge, ending on the tray push. Ours ends the unit at 40.09 s on the screen clock. | Keyword "simplest"; her "hinge" reading confirmed in the appendix |

## Adopted into v4 (credited "from Noema v2" in the change log)
1. Her lettering method: Patrick Hand / Kalam, keywords bigger and bold, small function words, per-glyph jitter. Toned down per Hadi and written as `../LETTERING_STANDARD.md`.
2. Her keyword markup for all 14 balloons, capped at 2 keywords per balloon.
3. Her B001 phrase split. P2 now carries her "…turns words into numbers…" / "without losing their meaning?" as 2 balloons.
4. Her cloud and colour rules: cream cloud at ≥0.90 opacity, dark brown-black ink. Her research cites go into the standard: BDA Dyslexia Style Guide 2018, WCAG 1.4.3/1.4.6 contrast, and the ~25-word comic balloon upper limit.

## Not adopted, with reasons
- **SFX DRAW!/FORK!/CLEAR!** Not sanctioned (transcript-only balloons, no extra labels), and OPEN in her own notes.
- **The code-drawn curl overlay.** Our frame at 10.6 s already holds the real arrow.
- **Her B007c/B008a frames.** They show TRANSFORMER, not the LANGUAGE MODELS sign the current video plays.
- **Photographic panels.** Hadi asked for comic-style panels, and ours are restyled from the same player frames.

## Where hers caught something ours had wrong or missing
- **Balloon rhythm.** Her split of B001's long sentence into two shorter clouds reads better than our single 9-word cloud.
- **Lettering.** Ours used uniform bold capitals, which the BDA guide advises against. Hers fixes that.
- No missed **event** was found. Every moving thing in her description table is already in our desc (ENGLISH flies out, curl arrow, pencil flies in, junction ring, fork redraw, sign, Google, clearing, tray).

## Film questions for Noema (for our next joint pass, not sent by this worker)
- P5 is the only panel where nothing new arrives except a flash on "computer". Does that moment land weakest in Unit 1? Would the computer "listening" (cursor blink) land harder?
- Her clock and ours differ by 2.13 s after 29.4 s. Which clock should the approved PDF print: screen times, which Hadi sees, or JSON times, which the jobs edit? We print screen times and list the JSON key beside them.

## Sent (v6, 2026-12-12 15:08 EST)
- Both film questions sent to Noema in Drive HQ r-128; answers due in noema_review_v6.md by 16:00 EST.
- Noema n-483/n-487: "Unit1 weakest panel P5 … add cursor-blink listening" — recorded as Noema's film PROPOSAL for P5 (after approval, via the A/B route); not a storyboard fidelity fault.
