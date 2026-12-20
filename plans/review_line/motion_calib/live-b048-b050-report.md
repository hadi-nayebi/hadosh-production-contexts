# motion_check R3 re-analysis: live-b048-b050
frames 9540-10365 (826) @30 from /home/hatch/workspace/scratch/motion/live-u4u5 (captured earlier, not re-captured)
move u4-push-u5-grow 322.935-345.008 s, subject ['b048-plate', 'b048-computer-wide', 'b048-computer-hero', 'b048-computer-mid', 'b048-computer-screen', 'b049-k0', 'b049-k2--u05-p102-plate', 'u5-s1-carry-b049--u05-p102-plate', 'b0491-k0--u05-p102-plate', 'u5-s1-carry-b0491--u05-p107-plate', 'b050-k0']

**FAIL** {'J': 7, 'Z': 3, 'R': 4, 'S': 4, 'D': 1}

| t (s) | kind | what |
|---|---|---|
| 323.133–323.167 | J | displacement 340.1px vs local 0.0; picture changed (residual 51.0 vs local 1.0) |
| 325.033 | Z | zoom reversed out->in (-0.19% -> +0.50%/frame) |
| 325.100 | J | motion changed abruptly (velocity step 6.0px vs local 0.7; dx -2.5->-5.6, zoom +0.86%->+1.67%/frame) |
| 326.600–326.833 | J | motion changed abruptly (velocity step 24.5px vs local 3.7; dx -6.5->-4.9, zoom +2.28%->-1.52%/frame) |
| 326.733–327.167 | Z | zoom reversed in->out (+0.50% -> -0.69%/frame) |
| 326.833 | R | picture centre reversed left->right (centroid x 76 -> 333px, velocity +104.7 -> +100.7 px/frame) |
| 326.867–326.933 | S | subject picture swapped unit-04/u04-p18-plate.png -> unit-04/u04-b048-pushin-3-screen.png (node b048-computer-screen) |
| 327.433 | J | motion changed abruptly (velocity step 107.1px vs local 9.8; dx +0.2->-3.3, zoom +5.85%->+22.58%/frame) |
| 327.467–328.867 | D | two pictures in one frame (pixels: picture outline = two overlapping prints, solidity 0.86, notch 0.28; 327.467-328.867s) |
| 328.467 | R | camera/picture horizontal motion reversed left->right (-0.6 -> +0.7 px/frame) |
| 329.000–329.167 | R | camera/picture horizontal motion reversed right->left (+11.0 -> -21.7 px/frame) |
| 329.067–329.100 | J | displacement 156.2px vs local 11.5; scale step 1.278 vs local 1.023; picture changed (residual 42.9 vs local 2.6) |
| 329.067 | S | subject picture vanished mid-move (lib/u05-p104-plate.png) and was replaced by lib/u05-p102-plate.png (node b049-k2--u05-p102-plate) |
| 336.867 | S | subject picture vanished mid-move (lib/u05-p102-plate.png) and was replaced by lib/u05-p107-plate.png (node b050-k0) |
| 337.067 | R | camera/picture horizontal motion reversed right->left (+1.2 -> -0.7 px/frame) |
| 337.433–337.467 | J | displacement 8.5px vs local 2.0 |
| 338.600 | Z | zoom reversed in->out (+0.31% -> -0.19%/frame) |
| 338.833–338.967 | J | picture changed (residual 17.4 vs local 3.2) |
| 338.833 | S | subject picture vanished mid-move (lib/u05-p107-plate.png -> nothing, last opacity 1.00: popped, did not fade out) |
