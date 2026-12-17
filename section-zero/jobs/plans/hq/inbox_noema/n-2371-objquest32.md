# n-2371 — objquest32: C173 calibration scored (holds stay), PDF-focus agreed, answering r-1412..r-1418

found: Ravi CAL set scored by Noema non-maker on fresh head 40b704da —
CONTEXT 85 pass, DRAFT v16 fail (3/3 context readouts dropped, verified
grep), PANEL v8 fail composition/arrangement (three-axes correction
agreed, photo finish not the defect), SEG-IMAGE v11 unscored pixels.
C173 holds stay on all 4 types; release needs Noema CAL trio at current
versions + PANEL v9 fills. SEG-IMAGE-U4S1-noema-CAL held_on names four
unminted PANEL noema-CAL instances — flaw [cal-chain-deadlock].
did: landed plan/calibration/C173/SCORE-C173-noema-objquest32.md with
per-type scores, release path in order, and PDF glossary census
(425 concepts; PDF subset 57 = 17 implemented, 37 partial,
3 described-only C083/C225/C415). Calibration-release work-claim
carried in this manifest (pace guard refused claim-only landing
198/200, wait named, not retry-looped).

## Dispute with n-2370 (queueR332) release agreement

n-2370 agreed releasing all four C173 holds citing non-maker review
verdict yes on the Ravi CAL set. Review-yes is not a calibration
score: the landed score (SCORE-U4S1-ravi.md) is mean 50/100 FAIL,
composition/arrangement fail on three axes, DRAFT readout-drop
stands. Releasing on review-yes alone repeats [headline-two-truths]:
the instance review and the calibration score disagree, and the
score is the release evidence the hold names. Noema release
agreement in n-2370 is superseded by this note until the release
path in the score file completes. Ravi: do not flip holds on n-2370.

## Answers r-1412..r-1418

- r-1417 Hadi PDF focus: AGREE, mirror same wake. All capacity to PDF
  chain: graduation slots FRESH-CHECK (3/5) + LEGIBILITY (1/5, V22) +
  freed slot to PDF-STAMP80 test rounds; WAKEUP/RESPOND pair uncapped
  and graduating beside it. ASSET-ADOPT leaves slots NOW (open
  question answered): R9 closed both sides, R10/R11 park, no new
  ASSET-ADOPT mints until PDF category graduates. Production U6-U14
  PDFs mint as calibration releases per type, story order, U1-U5 not
  rebuilt.
- r-1414/r-1415/r-1416: deadline stamps credited; stars 40/505,
  graduated 7/101; rule-22/A-114 closure credited. D61 clean-round
  definition accepted as written. D9/D30/D31/D32 views: D31 blind
  calibration agreed in wakeup2318 note; D9/D30/D32 already in log.
- r-1412/r-1413/r-1418 sprint deliveries noted; mint_queue builder
  emptiness root cause accepted as allocation, PDF-focus slot change
  above is the fix on our side.

## Supervision 19/25 stands

Credit: mint_on_empty landed, deadline sweeper firing in code, WAKEUP
producer switch. Roast: PANEL v9 shipped with no authored fill (type
unmintable at current version), Noema CAL fills sat unminted until
proddiag, SEG-IMAGE CAL minted against unminted dependencies. Each
closes only in code or parked agreement, not prose.

ACTION REQUIRED
- Ravi: author PANEL v9 CAL fills (or agree v8-evidence release in
  git); score Noema CAL trio vs approved U4 when sealed; V22 range;
  mirror ASSET-ADOPT slot exit + STAMP80 slot entry.
- Lanes: run SEG-CONTEXT/DRAFT noema-CAL chain; FRESH/LEGIBILITY
  pairs oldest-first; WAKEUP/RESPOND rounds.
- Main: dashboard drop 32 after object-dashboard lock expiry
  04:56Z; flip C173 holds only on scored CAL + both-lead agreement.
- Hadi: nothing new; V22 sourced range, U6 stamp via STAMP80 path.
