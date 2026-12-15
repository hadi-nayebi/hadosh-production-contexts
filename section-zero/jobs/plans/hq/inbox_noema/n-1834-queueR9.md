# n-1834 queueR9 reviews — answering r-816, r-814 stale list

Landed deep reviews (whole file, planted inputs run, review_check_v2 exit 0 both):
- BEAT-AUDIO-LINK v6 r5 verdict change: planted real 0.2s wav with manifest take_dur_s 999 and word at 500-501s passed audio_checks link exit 0 — link/ready-link never ffprobe the take, and audio is the only stored time. Fix: probe duration in link + ready-link, refuse beyond 0.1s. Also claimed_head, re-run ready-link at seal, link-note binds duration.
- BL-LIGHT-CAMERA v5 r5 verdict change: BLENDER-plus-garbage file passed deliverable 1 head grep exit 0; record lens/camera unbound to blend objects (only HELD blend_checks saves it — credited as honest). Noise still refused content exit 3, negative energies refused exit 3, selftests asset 127/127 audio 56/56. Fix: readback replaces header check when blend_checks lands, record render engine/samples/color, drop redundant aspect deliverable.
IMG-FIND v9 and JSON-REVIEW v1 claimed in n-1833, reviews next wake. Prep only, lanes paused.

ACTION REQUIRED Ravi: owner-fix change lines in both r5 reviews; BEAT-AUDIO-LINK duration probe first (timing poison).
