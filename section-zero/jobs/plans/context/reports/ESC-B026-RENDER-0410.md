# ESC-B026-RENDER-0410 (row 38764, 2026-12-14 04:21 EST)

STATS: Drive file 281522B sha256 a57ac1ef exact; direct enqueue refused stale base
3bb0348d vs current c3cda54b; rebased 286497B sha256 912e5b50 enqueued
1797240056197 spool!=base; render 4 frames meanabs P10 1.351% P11 1.376%
P18 1.477% P19 1.959% (all FAIL, other-fragment blockers); gaps_closed=0
json_writes=1 (enqueued, not landed).

CLAIMS:
- Only nodes differ Drive fix vs pristine wt2 b026-030 (a46d9151); current staging
  copy (work/34740-root, blob c3cda54b) nodes identical to pristine, so rebase =
  current + fix nodes, all else == current, all fix cue refs present in current cues.
- stage_writer enqueue --base-from pristine current copy; spool sha256 912e5b50
  == rebased != base b47ed821; staging only, never live, no GitHub.
- Render render_slot RENDER_SLOTS=1 warm_png, wt2 tree + exact Drive fragment,
  frames work/esc-b026-38764/frames-wt2/, contact eyeballed: P10 guides still
  dashed/absent, P11 no centre dot/full axes, P18 full opacity, P19 boats missing.
  Exact blockers: guides/axes/vessels in other fragment(s), +2.133333s shift owed
  there (30712 caveat); VERIFY.md by different worker after.
- Current-tree render blocked pre-existing: unresolved cue say-canoe-b032 in root
  camera tracks, undefined in b031-035 fragment; unrelated to b026-030.
