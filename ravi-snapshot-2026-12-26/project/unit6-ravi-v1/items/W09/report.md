W09 / U6-09: rhetorical pause after "on our three axes?" 1.04 s -> 1.61 s (+17 frames, voice moved only).
No truly still frame exists in the silence: the inventory's "still F338-397" is wrong; fades run F321-437 and the boats turn slowly the whole time. First truly still frame is F440.
Recommended (B): hold F365 x17 (last frame before any fade; only a 0.07 deg/frame boat turn pauses, ~0.15 px/frame, judged invisible), insert 27,200 zero samples at Unit 6 local sample 620800 (12.933 s, F389 start, in the -75 dB floor).
Viewer sees: a slightly longer beat after the question; the role labels start fading at the end of "axes?" instead of on "three". Sync is exact again from output F406.
Rejected (A): hold truly-still F440 -> 16-frame offset lands on "We could describe these", error 3x larger.
Clean alternative (C): scene retime of the same 17 frames with boat turn stretched, ~92-frame render; zero frozen motion.
Files: pause.json, verify.txt, times.json. No scene edits, no renders. Time 5.5 min vs 8 min estimate.
