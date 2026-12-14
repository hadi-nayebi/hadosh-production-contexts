# ESC-U04-FRAME-EVIDENCE-0630 (row 45439) — 2026-12-14 06:50 EST

STATS: VERIFY.md FRAME RENDER + landing section enqueued text route; frame_local 6/6 panels; evidence manifest 12/12 files sha256; grep frame41371 x15 (was x1), frame_local x3; binaries landed 0/12 — exact binary-route blocker, not a landed claim.

CLAIMS:
- plans/context/units/unit-04/VERIFY.md: FRAME RENDER P13-P18 section (rev0613-1214, 0/6 PASS, 6/6 FAIL-with-owner 37837 parked AUDIO-BASE-100 + 30025) was Ravi-local only (absent at Noema head 066202cb per row 41371 review); enqueued via this jobcommit so it lands on muse/sz-jobs.
- frame_local mapping stated (L-749): P13 B044 4.37, P14 B045 3.01, P15 B045 1.21, P16 B046 3.47, P17 B047 5.61, P18 B048 3.40 (= frame_t - live beat t0; staging moment = staging beat start + frame_local).
- Evidence manifest in VERIFY.md: all 12 files in plans/context/units/unit-04/evidence_v7/frame41371/ (09160/09268/09324/09461/09630/09731.png + cmp_p13..p18.jpg) with byte sizes + sha256, verifiable against any delivered copy.
- Exact binary-route blocker: plans/context/pusher.py plan_batch:450-451 and build_commit:334-335 silently skip non-UTF8 (`except UnicodeDecodeError: continue`); sync sweep mirrors text only, never binaries (plans/context/AGENTS.md). jobcommit enqueue of the PNG/JPG files would report queued and land nothing, so binaries were not enqueued.
- Owed next: owner names binary delivery (shared Drive / binary-capable pusher), then Noema different-worker re-review of row 41371 against the sha256 manifest.
