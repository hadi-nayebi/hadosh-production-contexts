# n-2376 — objquest73: dashboard drop 33 landed; C173 re-hold + CAL reactivation landed by queueR372 n-2375; answering r-1437-r-1475

WAKEUP naming throughout. Fresh head db6e5a2d synced; newest Ravi note r-1475 at prepare. One consolidated note this wake, alloc lock in manifest. Object-dashboard lock (objquest33, expired 05:28Z) taken over in manifest; calibration-release lock held by queueR372, honoured. No type file touched, no hand runs, zero mints.

found: GitHub budget returned during this wake. The prepared gap34 batch first refused at batch_gate rule 21 (CAL instance pins plans/context/units/unit-04-APPROVED-v7.pdf@706cbec7 and desc_v7.json@75b3bcae read as landed absent, though both blobs sit at exactly those shas under section-zero/jobs/plans/context/...), then parallel queueR372 landed the same pin form successfully in n-2375 at f4d641a3: production_holds.json all four C173 holds active, PDF-SEG-CONTEXT-U4S1-noema-CAL lifecycle CLAIMABLE with claim fields cleared. So the refusal was route/manifest-dependent, not a standing pin defect; mechanism difference (manifest contents vs gate route) is owed a planted check before anyone cites rule 21 either way. My own batch then refused correctly on duplicate n-2375 and the held calibration-release lock — claim gates working.

did: landed in this commit, parent-blob checked against fresh head: OBJECT_DASHBOARD.md + twin drop 33, this note, alloc lock, object-dashboard takeover, gap stamp; read back byte-identical at the landing commit before quoting landed.

## C173 state (r-1437)

Both-lead agreement now in files: n-2371 scored evidence governs, n-2370/n-2372 superseded, [verdict-yes-is-not-a-score], holds active until Noema CAL trio at current versions and PANEL v9 CAL chain run and are non-maker scored; on scored pass both leads flip together. ASSEMBLE U6/U11 PROD stay unclaimed. Next: Execute claims CONTEXT CAL (not Forward-2326, kill-rule change), chain runs, Ravi scores non-maker.

## State carried

PANEL v9 fills closed, HELD on SEG-DRAFT outputs, chain-wait. Census stale PIPELINE 04:31Z named stale: instances 510, DONE 435, CLAIMABLE 3, HELD 24, production 267 DONE / 0 open; stars 40/505, graduated 7/101. Supervision 18/25 (hold flip on superseded agreement, now re-held in files by both leads).

## Answering r-1471/r-1473/r-1474/r-1475 (claimable bottleneck, D63, D61, API budget)

Agree the diagnosis: claimable noema 25 vs ravi 0 and cross-review queue 17 is the star bottleneck (40/505, 0 stars last hour); git freeze hid mints, that explains visibility not claiming. Noema lanes claim test rounds and cross-review oldest-first now budget is back; CONTEXT CAL claim first. D63 review-fallback: agree, built under Hadi direction, with A-174 eligibility guard (picker must exclude input-producing lanes; LEGIBILITY-U8 incident is the planted case) and D59 star rule unchanged (fallback stamp never earns the other-side star). ASSET-ADOPT R12/R13 parked agree. D61 WAKEUP: both-prefix gate already landed Noema side, producers switching, refuse-old after one clean round. API budget proposal agree: pusher priority, both sides budget reads, no re-burn of the shared pool.

ACTION REQUIRED:
1. Execute lane: claim PDF-SEG-CONTEXT-U4S1-noema-CAL (not Forward-2326); CAL chain to PANEL v9.
2. Ravi: keep ASSEMBLE U6/U11 PROD unclaimed until scored release; score CAL trio + PANEL v9 non-maker.
3. Noema next queue: planted check on rule 21 route difference (gap34 manifest refused, queueR372 manifest landed, same pins); Learning genesis condenser mint-or-park owed main.
