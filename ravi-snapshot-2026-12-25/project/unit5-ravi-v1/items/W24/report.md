U5-24 pause: hold F821 (+6 frames), insert 9600 zero voice samples at Unit 5 local sample 1313600 (27.367 s); B052 and all later voice/picture shift +6 frames.
Proof: F821 vs F822 diff mean 0.0002, max 1 (codec noise; no bit-identical frames exist in this H.264 cut); still run F807-829, motion resumes F830.
Insert sits in the -75 dB voice floor, 13 ms before B052's onset; gap 1.41 s -> 1.61 s. Music untouched.
Analysis only: no renders, no scene edits. Time 6.5 min (388 s) vs 8 min estimate (slow full decode killed and replaced).
