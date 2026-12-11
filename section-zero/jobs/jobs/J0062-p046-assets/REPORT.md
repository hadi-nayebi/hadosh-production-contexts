# P046 / J0062 — "pictures missing" notice: diagnosis + asset guard
- The 3 named pictures are asset IDs badge-open, chip-speedboat-amber, chip-yacht (files assets/opening/muse/final/badge-open-ink.webp, chip-speedboat-amber.webp, chip-yacht.webp).
- They are ON the branch, added e69dc8f (2026-12-10 15:02 EST), same blobs at 4105928 (v29), f7d212f, fd2c6e7, 912edf6, 126711f; sha256 = scene's sha256; valid RGBA WebP (238x60, 492x126, 288x126).
- Full scan at head 126711f: root + 22 fragments, 1,678 asset srcs, 0 missing.
- So the notice is mislabelled: live.js says "not on GitHub yet" for ANY decode/fetch failure. The 3 are adjacent in load order (#1246, #1248, #1249 of 1,628) => transient burst failure (network/raw rate limit or phone decode memory with 1,628 decoded images kept), not missing files. Service worker caches only ok responses, so it doesn't stick.
- Nothing pushed as an asset (nothing was missing).
- Guard: sz_job.py missing_assets() + `assetcheck`; integrate refuses a merge if any referenced src is absent from the merged tree. Tested: head passes (1,678 srcs, 23 scene files); simulated delete of chip-yacht => refused. Commit 5721b16 on muse/sz-tools-p046 (not integrated; needs REVIEW pass).
- Live 412x915 check NOT done: headless Chromium on this VM gets net::ERR_INTERNET_DISCONNECTED; curl to raw.githubusercontent needs an approval card.
- Follow-up P047: live.js retry failed pictures (2 retries, backoff, lower concurrency) + honest message (404 vs load failure), verify on phone.
