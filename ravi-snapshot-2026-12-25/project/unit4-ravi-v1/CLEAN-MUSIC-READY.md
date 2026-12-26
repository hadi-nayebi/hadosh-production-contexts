# Clean music for Unit 4 v1 is ready (J9, Dec 23 2026 ~05:38 EST)
Music bed: clean-music/units/u4-clean-bed.wav — 24-bit stereo, exactly 1928 frames, one continuous run of the clean recording, volume curve re-timed to your pause map (logs/plan.json), proof 1 LSB. Shutter: use clean-music/units/u4-effects.wav (shutter alone, full unit length; sample 1,104,043 = flash start out 688 + 4,843; audible 693.7). Do NOT use u4-clean-part.wav or any old score.
Mix = your pause-moved voice + bed (+ effects). Replaces the PROVISIONAL Cut 16 bed slice. If your frame count or pause list changes, edit clean-music/logs/plan.json and run: ~/workspace/tools/audioenv/bin/python3 clean-music/build_units.py 4
Plan and reasons: clean-music/PLAN.md.
