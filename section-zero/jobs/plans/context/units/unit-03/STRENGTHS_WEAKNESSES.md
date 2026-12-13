# Unit 3 — strengths and weaknesses of the CURRENT video (staging), with screen times
Ravi, 2026-12-12 ~21:20 EST, v1. Read from our own player frames (groundtruth/v1, staging scene) and ASR word times (groundtruth/words.json).

## Protect (works, keep in every rebuild)
- 126.3 s (P2): the readout growing [8] → [8, −5] makes "one more number" literal and visible before the tilt.
- 127–130 s (P3): the camera tilt from top-down to the low tray view lands on "a point on a plane". It is the unit's one big move, and it stays smooth.
- 138–145 s (P6): the galleon lifts up the dashed guide while "Longer history / More recent designs" write on, so the new axis is earned by an object moving.
- 170–174 s (P12): three arrows draw from the centre on "draw an arrow". Clean, and it pays off "direction".
- 186–190 s (P16): the kayak and canoe arrows point almost the same way while the others dim: a clear contrast.
- 198 s (P18): the dashed drops to the size axis with a chevron show "one number = bigger/smaller". A good callback to Unit 2.
- 205–208 s (P20): the boats turn into paper word tags, the bridge from objects to words.
- 220.7 s (P24): the shutter and photo thumbnail for "keep that picture for later" plant a payoff.
- 245–249 s (P29): the speedboat tag slides and its arrow swings, so "its size or history changes" is shown, not told.

## Weak (fix or A/B)
- 146–151 s (P7–P8), 179–185 s (P14–P15), 213–220 s (P21–P23), 230–243 s (P26–P28): long static holds. Frames are pixel-identical across whole questions (diff ≤1.1%). Questions sit on a still picture. A small pulse on the named object would fix this (Hadi 12-10: things pulse when narration mentions them).
- 214–220 s (P22): "Now look at the canoe and the hovercraft… almost opposite ways". On screen, the kayak+canoe green band from P21 is still the main highlight. The canoe–hovercraft opposition is not emphasised on its own. Weak payoff for the unit's key contrast.
- 237–249 s (P28–P29): **audio owed.** The video still plays the old B035 take ("Where could we show that difference on this map? … Its size or its history changes."). Locked wording is lettered. Row 9221.
- B035a (P30): **no audio, no slot, no motion.** B036 audio starts at 250.27 s, so the take needs ~+3 s inserted. The motion is PROPOSED only (appendix 1).
- 250.2 s (P31): hard look change. The tag fan (P30) jumps to a new speedboat/houseboat chip tray with "[6, 2]" during B036's camera drop. Watch whether the cut from tags to chips reads as the same map.
- 186–195 s (B029): ASR hears "Its larger" for "It's larger". Probably fine for a listener; check by ear on the clone swap.
- B027 (167.8–178.0 s) and B030 (196.0–204.6 s) still play the placeholder Ravi v3 takes in the mixed voice.

## Appendix: method notes
- Panel moments are the end of each balloon's spoken span minus 0.25 s (ASR). Frame = round(t × 30).
- Frame-identical panels are reused, not regenerated: P8=P7, P15=P14, P22=P23=P21, P25=P24, P27=P28=P26.
