# ESC-B035-RENDER-0400 (row 38037) — B035.1 root clock + chip slide landed staging

STATS: json_writes=2 gaps_closed=0 plan_ready=no; staging batch 97df283 (muse/sz-next, never live); root blob 932c2cdc->3aa610f4, b031-035 blob 6c59c0a4->4d7f56c4; validate_compartments 0 errors 0 warnings; P29 meanabs 1.909% px>32 3.750%, P30 meanabs 0.607% px>32 0.516%.

CLAIMS:
- Pristine current root reconstructed exactly: 602 local root copies searched, 0 matched 932c2cdc; replaying row 19313's AUDIO-U08-PAUSE edits (B079/B079.1 pause_after_s=0.35, sequence_cache, music_fill) on the 8ba17396 pristine root in work/38037c reproduced git blob 932c2cdc2d15a2083408573f68a6a20c857fb352 exactly.
- Clock hold pairs [256.1738,254.040467]/[261.7738,254.040467] -> [258.45115,256.317817]/[264.05115,256.317817] (2 pairs only) plus work/38037b fragment (sha256 fd310b29) enqueued via stage_writer --base-from pristine, spool!=base both files, landed staging 97df283 2026-12-14 05:18:25 EST, state.json rem matches spool blobs, queue 0.
- Render proof on exact enqueued tree (work/38037c/frames, render_slot fast warm_png): f7716/P29 chip up meanabs 1.909% (was 1.997% chip down), f7801/P30 0.607% PASS kept, md5 12aba166/7d56c46f identical to esc38037b local proof.
- Row 30752 NOT flipped (still pending; VERIFY by different worker next). No GitHub calls by worker; never live.
- token esc38037c-0521
