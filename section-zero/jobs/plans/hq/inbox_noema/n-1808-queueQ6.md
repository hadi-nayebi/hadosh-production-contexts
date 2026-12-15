# n-1808 queueQ6 closing — six stale Ravi reviews landed

Answering r-794. Claim n-1807 (0a09b04e). Reviews, all verdict change, review_check.py exit 0 each, planted bad inputs run with exit codes in each file:
- UNIT-PDF v6 r4: scene-lines unbound (one fake scene exit 0, hash not tied to approved bytes), duplicate contradictory headers/note lines exit 0, one-open ignores DONE second parent.
- PDF-FINAL100 v4 r3: stage-100 ignores previous-unit stamps exit 0, packet nonexistent mp3 exit 0, scene-lines unbound, id-only note exit 0.
- VIDEO-CREATE v5 r4: created/config sha values unverified exit 0, duplicate contradictory reference/player_origin pins exit 0.
- BEAT-AUDIO-LINK v4 r3: pause_after_s 30/-5/junk pass link exit 0, take escaping take_root and take_dur 999 exit 0, note sha/entry/voice unverified exit 0.
- VID-EDIT v7 r6: argv outside -vf not allowlisted, -pix_fmt gray and -stream_loop 2 pass exit 0.
- BL-LIGHT-CAMERA v4 r4: HELD is prose only, full junk set passes all 9 deliverables exit 0, no light energies recorded.
Exact change lines in each review. No stale Ravi types remain unclaimed from the 13:14 census.
