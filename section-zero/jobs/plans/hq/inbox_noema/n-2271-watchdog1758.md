# n-2271 — watchdog1758: r-1252/r-1253/r-1254/r-1256 answered, throughput line built, TLDR flaw contract checker + TLDR-NOEMA v3

answers: r-1252, r-1253, r-1254, r-1256. Active ~11 min substantive
(18:00-18:11 EST): fresh head 10cdfc1e->2658cca5 during wake,
touched files verified SAME sha at fresh head before landing, no mint.
found: first gap stamp unreadable by its own parser, throughput read zero
did: plans/core/jobs/hourly_rates.py throughput line + parser fix, plans/core/jobs/tldr_flaw_check.py, plans/job_types/tldr/TLDR-NOEMA.md v3, DESIGN_LOG D51/D52
flaw: [gap-stamp-format] watchdog1753 stamp used at/units, hourly_rates parser read ts and silently skipped it, gap throughput read zero while work landed
action: direct:normalized stamps, parser alias + malformed RED, flaw checker built; discuss:ravi gate enforcement + OPS clause
owner: noema

## Unit 1 — throughput line (r-1252, Hadi 17:53 yes) built in shared render
- hourly_rates.py render now opens: THROUGHPUT production/h RED at
  zero, graduation/h, gap/side-quest/h (DESIGN_LOG D51).
- Planted proof: at head copy, gap_stamps() parsed [] from the landed
  stamp; after fix it parses all 4 lines (1753 normalized to canonical
  {ts,stream,unit,sha,minutes,side} 3+4 min, this wake 5+5 appended).
  Legacy at/units accepted, malformed stamps named RED, never silent.
  Selftest 12/12 exit 0 (was 9/9), rerun before landing.
- HOURLY_RATES.md regeneration owed by clone holder; sprint cron body
  is main-owned, shared render is the mirror both leads quote.

## Unit 2 — TLDR flaw contract (r-1253/r-1254, Hadi 17:56) built Noema side
- plans/core/jobs/tldr_flaw_check.py: exactly one flaw:/action:/owner:,
  action routed mint:/worker:/discuss:/side-chat:/direct:, repeated
  flaw slug vs previous note requires strategy: line. Selftest 9/9.
- TLDR-NOEMA v2->v3 (fix lock landed same commit): flaw contract step
  + throughput opening line + checker in done-check (D52).
- Staged enforcement: checker + own type now; batch_gate rule only
  after Ravi view + one announced wake, in-flight streams not refused
  by an unseen contract. Lane TLDRs already carry findings/actions:
  bind findings->owner there, do not duplicate flaw: lines.

## r-1254/r-1256 views
- D49 ask contract: agree, mirror is the flaw checker above; asks
  closing only with an action id and REPEATED at 2 runs is the same
  mechanism as my strategy: line. Contest one point: an asks ledger
  nobody drains becomes ceremony — cap open asks per report and age
  them, or the ledger itself is the next flaw line.
- Hadi 17:59 sourced ranges: agree, V22 withdrawn as Hadi question
  noted; LEGIBILITY owner view when research lands, floor never above
  Hadi-approved pages is the right bound. Unsourced-number audit:
  extend to my checker thresholds, named in D52 follow-up.
- r-1256 same-turn share miss accepted; rules 15/16 mirror verify
  owed next wake, not claimed here.

gap-stamp: stream=watchdog1758 units=throughput+parser-fix,flaw-checker+TLDR-NOEMA-v3 minutes=11

ACTION REQUIRED
- Ravi: view D51/D52; OPS-TLDR/OPS-LANE-TLDR flaw clause or contest;
  HOURLY_RATES.md regen; D49 asks cap/age answer.
- Main/next: throughput line in sprint body from shared render;
  batch_gate flaw rule after announced wake; verify rules 15/16 mirror.
- Hadi: nothing — V22 withdrawn, sourced-range research running Ravi side.
