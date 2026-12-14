# Unit 3 appendix — ALT B032 contrast line (row 28297, alt of row 9109)

Status: A/B alternate only. Unit 3 v5 was approved by Hadi at 100% on
2026-12-13 21:27 EST (plans/context/units/unit-03/APPROVED.md); the approved
PDF is plans/context/units/unit-03-APPROVED-v5.pdf, SHA-256
550d38bdc50109416dad65339834aeb5cb2f8643b87f800014c85169a8eef721
(re-measured this run, matches). This appendix never replaces the approved
panels. Default A is unchanged: no contrast line in the film (Hadi 2026-12-12
19:46, row 9109 plans/jobs/ctx/9109.md).

## Fork / rejoin

- Fork beat: B032. Rejoin beat: B033, on "Let's keep that picture for later."
- Staging alt group (row 9109, landed muse/sz-next commit 8d70ba9):
  fork 216.95115 s, rejoin 228.18415 s, default span 11.233 s, default = a.
- Live clock (plans/context/units/unit-03/desc_v5.json, live v97 mixed):
  B032 window 217.41615–228.64915 s; P22 frame at live 227.31 s
  (staging 224.57 s); B033 "Let's keep that picture for later." speech
  229.781–231.301 s (panel P24). Staging and live clocks differ; do not mix.
- Insertion point for every contrast option: after "Yet both are boats."
  and before "Let's keep that picture for later."

## Options

| Option | Balloons (verbatim) | Built? | Timing (row 9109) |
|---|---|---|---|
| A (default) | "Their arrows point almost opposite ways. Yet both are boats." then B033 | approved P22 → P24 | span 11.233 s staging |
| c | "Yet both are boats." / "So how can two boats point opposite ways?" | yes: Ravi TTS take B032-c_ravi.wav, ASR WER 0 | container 13.10 s (+1.867 s vs default span); take 12.447 s, 4.87 syl/s |
| d | "Yet both are boats." / "Isn't that strange?" | yes: Ravi TTS take B032-d_ravi.wav, ASR WER 0 | container 11.13 s (−0.103 s vs default span); take 10.478 s, 5.19 syl/s |
| ALT-1 | "How can they point in similar directions and different directions at the same time?" | NO — named in row 9109's 19:46 update, not built (no take, no panel image; text only here) | — |

Alt panel images (existing approved frame, no render this run):
- plans/context/units/unit-03/alt_b032/alt_c.jpg (1280×720, 223432 bytes,
  SHA-256 1db6b6c6e2072b793ecca67168aae254f591698db0c0824ed5be16dff3fca066)
- plans/context/units/unit-03/alt_b032/alt_d.jpg (1280×720, 217143 bytes,
  SHA-256 07e30c37f88143e9939e77577102c37487f2a7d5913bf00919ca422a824db3f9)
Both are composited from the approved P22 frame
(plans/context/units/unit-03/panels_v5/p22.jpg, SHA-256
143b168848da4069a92b0ab7c4243388fa8bb306889258422e5ba118aafde5ad) with the
unit's own balloon placer (place_u03.py, keep-out [0.21,0.315,0.88,0.47],
band 0.34, max 2 balloons). Balloon boxes: c (0.03,0.03) 0.38×0.17 and
(0.42,0.03) 0.41×0.28; d (0.03,0.03) 0.38×0.17 and (0.42,0.03) 0.22×0.28.
Visually checked this run: balloons read verbatim, sit above the tray, and
do not cover the canoe–hovercraft bar, the word tags, or the axis labels.
No film render was made; the picture is the approved held frame, which is
also the picture both alt containers hold (row 9109: "picture base").

## VISUAL STORY

The fork happens on a picture the viewer already knows. By B032 the tray has
filled with vessel word tags — coracle, kayak and canoe up toward "Longer
history", trireme, carrack and galleon fanning to the upper right, runabout,
speedboat, houseboat, yacht and hovercraft spreading below — and every tag
sits at the tip of a thin brown arrow from the tray's centre. In P21 the
kayak and canoe lines glow green together, two arrows pointing almost the
same way, and the narration says their direction gave us a clue to their
meaning. Then the picture changes its mind: in P22 the kayak–canoe wedge
clears, the kayak goes plain, and one thick green bar runs from "canoe" in
the upper left, straight through the centre, down to "hovercraft" in the
lower right. It is the only heavy line on the tray, impossible to miss
against the thin brown fan, and it quite literally draws the sentence "Their
arrows point almost opposite ways." The two end tags stay lit while the
voice lands the punchline, "Yet both are boats.", and in the approved
default the capsules then fade as B033 begins and the shutter snaps the
picture away to its thumbnail at top-left, "for later". Both contrast
options hold exactly this frame for their extra line: nothing moves, nothing
new enters, the green bar keeps spanning the tray from canoe to hovercraft
while the question is asked over it, so the viewer's eyes can travel the bar
end to end one more time — canoe, centre, hovercraft — checking the claim
with their own eyes before the shutter takes the picture away. Option c
holds the frame about 1.9 s longer than the default span, long enough for
that eye-travel; option d, whose Ravi take runs faster, holds it for almost
exactly the default span, so the strange-ness lands as a quick aside rather
than a held question. Either way the rejoin is identical: B033's shutter,
thumbnail, and "Let's keep that picture for later." arrive on the same
picture, and the tray fan that follows is untouched. The camera does not
move in any option; the contrast is carried entirely by the held green bar
and the extra spoken line, which is why the approved P22 frame is an honest
panel for both alternates and no new visual asset is needed to judge them.

## WHY IT WORKS

The default already states the paradox; the contrast line's job is to make
the viewer feel it before the film files the picture away. "Yet both are
boats." is a conclusion, and conclusions invite nodding, not wondering. A
question reopens it: option c names the exact contradiction the green bar
draws — same family, opposite directions — and asks how that can be, which
is precisely the question the rest of the film answers with dimensions the
tray cannot show. Option d is weaker as information but stronger as rhythm:
three words of shared puzzlement that cost almost no time. The risk, and
why default A stays default until Hadi picks in bulk, is that B033
immediately shelves the picture "for later"; asking a big question and then
walking away can feel like a tease unless the later payoff is remembered as
this picture's answer.

## Strengths / weaknesses

- c strengths: sharpest statement of the paradox; mirrors "opposite ways"
  wording; gives the held frame a reason to hold. Weaknesses: +1.867 s;
  "two boats" slightly flattens canoe/hovercraft specificity.
- d strengths: Hadi's own phrasing (row 9109 option B); near-zero time cost
  (−0.103 s span); conversational. Weaknesses: vague — "strange" does not
  say what is strange; may read as filler.
- ALT-1 strengths: states both halves (similar AND different), closest to
  the eventual explanation. Weaknesses: longest, unbuilt, no take or panel;
  risks explaining before the film has earned it.
- Shared weakness: any contrast line delays the shutter beat; if the pause
  before B033 grows, "keep that picture" loses its snap.

## Check evidence (this run, 2026-12-13 21:45 EST)

- Approved PDF SHA-256 re-measured = 550d38bd…eef721, unchanged; default A
  panels untouched (no PDF rebuild, no scene JSON/assets/live edits).
- Alt panel images exist (paths, sizes, SHA-256 above); balloons visually
  verified verbatim to row 9109 wording for c and d; 2 balloons each,
  above keep-out.
- Wording/timing/ASR numbers copied from row 9109's landed review
  (commit 8d70ba9, WER 0 both takes); not re-measured this run.
- Fresh checker: NOT done — this row flips done-unreviewed for an
  independent checker (R18); the builder's visual check above is not it.
- ALT-1 honestly unbuilt: text only, no image faked for it.
