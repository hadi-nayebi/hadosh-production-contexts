# VER-P047 — live.js picture retry + failure notice — **PASS**

Reviewer: J0096 (ravi-sub P047-R, separate from fixer J0066) · 2026-12-11 03:24–03:36 EST
Verdict applies to branch `muse/sz-p047-live` head **e33f052** (= e90e670 synced onto live 9fc5e35; P066 `playUntil` block present, P047 hunks unchanged, `node --check` OK). Only file: `section-zero/muse-polish/system/compiler/v2/live.js`.

## Code read (diff vs live 126711f, line by line)
- **Pool counter**: `while (i < list.length) await fn(list[i++])` — check and increment run in the same synchronous step (JS single thread), so no double-take/skip. Empty list → 0 workers, fine. Concurrency 8 (pass 1) / 4 (retry) as specified.
- **Ticks**: pass 1 ticks only on success; retry pass ticks once on success or once on final failure → exactly one tick per asset (progress reaches nAssets). Verified: 1636/1636.
- **retried** counts attempts (2 per still-failing asset), `recovered = again.length − failed` counts assets. Flaky run: retried 6, recovered 3, failed 0 — consistent.
- **HEAD + CORS**: launcher `sw.js` only handles GET, so HEAD goes straight to raw.githubusercontent.com. Checked with curl + Origin header: raw returns `404` WITH `Access-Control-Allow-Origin: *` for both HEAD and GET on a missing path at a SHA, so the browser can read status 404 → "missing on GitHub" classification works on the real site. HEAD throwing (offline) → st 0 → "network" notice. Correct.
- **Blob hand-over (5)**: without o.spec and any failure, all asset srcs made absolute against the scene URL and the prepared spec passed as a blob. player.js only resolves `assets[].src` against the base (line 851), and resolveIncludes returns an already-resolved spec unchanged → safe. Audio still uses o.sceneUrl. OK.
- **Notice**: tap handler stops propagation (no play/pause toggle), reloads page; positioned under the badge at call time.

### Minor (non-blocking, follow-up candidates)
1. Notice `top` is computed once when shown; not recomputed on rotate/resize (portrait↔landscape change after load could misplace it).
2. A file that downloads (HEAD 200) but fails to decode (corrupt webp) is reported as "network — tap to reload", which won't help. Rare.
3. `retriedFetches` counts attempts not pictures — label only, fine.

## Runs
- **Mine — SPEC=1 "flaky land" (915×412), heavy queue** (waited 457 s, load 166.4 s, ran on the merged e33f052 file): assets 1636, failed 0, retried 6, recovered 3, missing [], notLoaded [], each flaky picture GET×3 (2 aborts + 1 success), waitingForPlay true and t=0 for 2 s (no autoplay), t=2.31 s after tap, no notice, no errors. Screenshots: `plans/jobs/J0096-ver-p047/out/flaky-land-spec-1-ready.png` (Play button page), `flaky-land-spec-2-playing.png` (B001 playing, badge top-left, no notice). Looked at both.
- **Fixer's, inspected by me**: `J0066-p047-live/out/down-land-spec-2-playing.png` — "3 picture(s) couldn't load (network) — tap to reload" sits just under the green header, fully readable, film playing 1:07. `gone-port-spec-2-playing.png` — "3 picture(s) missing on GitHub: shown as gaps (chip-speedboat-amber, chip-yacht, badge-open…)" under the header at 412×915, film playing. `down-port-2-playing.png` shows the notice overlapping the header, but it predates patch3 (08:00, the positioning fix); the down-land shot after patch3 shows it fixed. Fixer saved no JSON results (only PNGs) — normal/flaky/down-port screenshots predate the last (positioning-only) patch.
- Second run of mine ("gone land", non-spec) cancelled for speed per parent's note; (5) non-spec blob path covered by fixer's down-port run + code read only.

## Checklist
| # | behaviour | result |
|---|---|---|
| 1 | normal load unchanged, no autoplay, plays after tap | PASS (flaky run: same path, 0 failed, no notice; fixer normal-port) |
| 2 | transient failure retried 0.5 s/2 s, silent recovery | PASS (my landscape run) |
| 3 | 404 → missing notice; other → network notice, tap reloads | PASS (fixer gone/down shots; CORS verified on raw) — tap-reload asserted by harness, not re-run by me |
| 4 | notice under header, readable port + land | PASS (gone-port-spec, down-land-spec) |
| 5 | prepared spec handed over when no o.spec | PASS by code read + fixer down-port (non-spec) playing |
