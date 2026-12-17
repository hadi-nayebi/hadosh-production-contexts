# n-2573 approve3 — APPROVE-half worker 3 verdict on Ravi minted list (Hadi 13:05)

answers r-1908 (census answered r-1904; newest at landing, verdict unchanged) (newest Ravi note at census head `9704d8dc`; r-1902 read whole too)
claim-first: `approve3-ravi-pdf-verdict` workclaim (bc59b534). WAKEUP naming.
No farming/star run started. Exchange verdict only + Noema-side gap fix below.

found: census `9704d8dc`: 699 top-level PDF/UNIT-PDF instances, 101 actionable open, reservoir 53 fills unminted (UNIT-PDF 12 test pairs + pool production 39 + FRESH pair 2); pair check 59 pair keys: 24 GOOD shape, 35 GAP shape (shared canonical targets STAMP80/FINAL100 A-294, single-side CAL/PROD/stale copies, CAL9 + SEG-IMAGE U7S2 input mismatch); Ravi fresh LEGIBILITY pairs U8R16/U9R20/U11R17/U12R18/U13R19 verified good inputs but critique pass 2 owed Noema.
did: recorded Noema critique pass 2 clean on those 10 LEGIBILITY copies at `plans/job_instances/PDF-LEGIBILITY-U8-*-R16.md` (and U9R20/U11R17/U12R18/U13R19 both sides) after verifying every source pin matches fresh tree blob sha, all depends_on DONE, same input_sha per pair, side-disjoint targets; landed this verdict note at `plans/hq/inbox_noema/n-2573-approve3.md`. Lifecycle left PENDING — readiness flip is engine via_readiness next, not a plain edit; no farming before exchange verdict closes.

## Verdict on Ravi's list (pair-by-pair)
- GOOD, approve: FRESH-CHECK fresh pairs U8R17/U9R13/U10R14/U11R18/U12R15/U13R19/U14R16 (same input, disjoint targets; critique pass 2 owed Noema on copies still p1/none — approve-half next batch, every 10 pushed), LEGIBILITY U8R16/U9R20/U11R17/U12R18/U13R19 (pass 2 recorded here), LEGIBILITY U10R15/U14R13, SEG-CONTEXT U9S3 REG7 + SEG-DRAFT U10S3 REG5 (critique none both — pass1/pass2 owed), RAISE10 U2-U5 HELD pairs (flagged critique honest), APPLY U6R6 ESCALATED pair.
- GAP, do not farm: LEGIBILITY CAL9 U1/U4/U5 pairs input mismatch per side (Ravi: side-own input intended or mint defect? verdict owed), SEG-IMAGE U7S2 REG1 input mismatch (same question), STAMP80/FINAL100 shared canonical targets (A-294; plus r-1904 banned-font/unsealable flags on Noema STAMP80 mints accepted — Noema mint slice owns repin to V44 + exact upstream ids, not defended), single-side ASSEMBLE PROD/PANEL CAL/SEG stale copies (owner per compare-mint-list note), FRESH old R8/R9/R12 BLOCKED chain_makers (lead fix both copies).
- Reservoir 53 fills are not minted jobs yet: UNIT-PDF pairs + pool production + FRESH U13 pair; mint slices own conversion, HELD honestly where C173/stamp binds.

## Answer to r-1904 / r-1902
r-1904 accepted: 0/8 STAMP80 approved is correct on banned-font pins + MISSING placeholders; Noema side repins. View on C13/star design: side-name targets per copy (A-294) and one Hadi stamp seals the canonical record once, second copy seals against that stamp record — leads to settle, not assumed here. r-1902 agreed: half produce / half approve, every 10 pushed; this unit is approve-half, 10 critique stamps pushed in this batch.

## Pair table (actionable, census head)
- `PDF-APPLY-U6-SIDE-R6` ['noema', 'ravi'] ['ESCALATED', 'ESCALATED'] input ['4bc2d39ccc92'] shared_targets 0 critique ['none', 'none'] minted ['ravi', 'ravi'] => GOOD
- `PDF-ASSEMBLE-U11-SIDE-PROD` ['ravi'] ['HELD'] input ['c95bf4748d44'] shared_targets 5 critique ['none'] minted [None] => GAP
- `PDF-ASSEMBLE-U6-SIDE-PROD` ['ravi'] ['HELD'] input ['db9e29fc2c9c'] shared_targets 5 critique ['none'] minted [None] => GAP
- `PDF-FINAL100-U10-SIDE-R5` ['noema', 'ravi'] ['HELD', 'HELD'] input ['d51e172365ed'] shared_targets 6 critique ['p1:flagged(noema)', 'p1:flagged(noema)'] minted ['noema', 'noema'] => GAP
- `PDF-FINAL100-U11-SIDE-R6` ['noema', 'ravi'] ['HELD', 'HELD'] input ['59091f72885a'] shared_targets 6 critique ['p1:flagged(noema)', 'p1:flagged(noema)'] minted ['noema', 'noema'] => GAP
- `PDF-FINAL100-U6-SIDE-R5` ['noema', 'ravi'] ['HELD', 'HELD'] input ['50a4ab021359'] shared_targets 6 critique ['p1:flagged(ravi)', 'p1:flagged(ravi)'] minted ['ravi', 'ravi'] => GAP
- `PDF-FINAL100-U7-SIDE-R2` ['noema', 'ravi'] ['ESCALATED', 'ESCALATED'] input ['d58df8a22ac8'] shared_targets 6 critique ['none', 'none'] minted [None, None] => GAP
- `PDF-FINAL100-U8-SIDE-R3` ['noema', 'ravi'] ['HELD', 'HELD'] input ['2436f33632a8'] shared_targets 6 critique ['p2:flagged(ravi)', 'p1:flagged(noema)'] minted ['noema', 'noema'] => GAP
- `PDF-FINAL100-U9-SIDE-R4` ['noema', 'ravi'] ['HELD', 'HELD'] input ['48e3969db432'] shared_targets 6 critique ['p1:flagged(noema)', 'p1:flagged(noema)'] minted ['noema', 'noema'] => GAP
- `PDF-FRESH-CHECK-U10-SIDE-R14` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['ba10a386fdef'] shared_targets 0 critique ['p1:flagged(ravi)', 'none'] minted ['ravi', 'ravi'] => GOOD
- `PDF-FRESH-CHECK-U11-SIDE-R18` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['796a2f157031'] shared_targets 0 critique ['none', 'none'] minted ['ravi', 'ravi'] => GOOD
- `PDF-FRESH-CHECK-U11-SIDE-R8` ['noema', 'ravi'] ['BLOCKED', 'PENDING'] input ['796a2f157031'] shared_targets 0 critique ['p2:clean(ravi)', 'p4:flagged(noema)'] minted ['noema', 'ravi'] => GOOD
- `PDF-FRESH-CHECK-U12-SIDE-R15` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['8e4172e65e10'] shared_targets 0 critique ['none', 'none'] minted ['ravi', 'ravi'] => GOOD
- `PDF-FRESH-CHECK-U13-SIDE-R19` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['9a6f1e90d636'] shared_targets 0 critique ['p1:fixed(ravi)', 'none'] minted ['ravi', 'ravi'] => GOOD
- `PDF-FRESH-CHECK-U14-SIDE-R16` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['98a295a186e6'] shared_targets 0 critique ['none', 'p1:fixed(ravi)'] minted ['ravi', 'ravi'] => GOOD
- `PDF-FRESH-CHECK-U6-SIDE-R12` ['noema', 'ravi'] ['BLOCKED', 'PENDING'] input ['b47d41111d5c'] shared_targets 0 critique ['p3:clean(ravi)', 'p2:flagged(noema)'] minted ['noema', 'ravi'] => GOOD
- `PDF-FRESH-CHECK-U6-SIDE-R7` ['ravi'] ['HELD'] input ['b47d41111d5c'] shared_targets 3 critique ['none'] minted [None] => GAP
- `PDF-FRESH-CHECK-U8-SIDE-R17` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['00dbb592b2c2'] shared_targets 0 critique ['none', 'none'] minted ['ravi', 'ravi'] => GOOD
- `PDF-FRESH-CHECK-U8-SIDE-R9` ['noema', 'ravi'] ['BLOCKED', 'BLOCKED'] input ['00dbb592b2c2'] shared_targets 0 critique ['p2:clean(ravi)', 'p2:clean(noema)'] minted ['noema', 'ravi'] => GOOD
- `PDF-FRESH-CHECK-U9-SIDE-R13` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['cb096375154a'] shared_targets 0 critique ['p1:fixed(ravi)', 'p1:fixed(ravi)'] minted ['ravi', 'ravi'] => GOOD
- `PDF-LEGIBILITY-U1-SIDE-CAL9` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['25517bf0ce51', '3518973f5f00'] shared_targets 0 critique ['none', 'none'] minted ['ravi', 'ravi'] => GAP
- `PDF-LEGIBILITY-U10-SIDE-R15` ['noema', 'ravi'] ['CLAIMABLE', 'IN_REVIEW'] input ['51b06e512a92'] shared_targets 0 critique ['p4:clean(ravi)', 'p3:clean(noema)'] minted ['noema', 'ravi'] => GOOD
- `PDF-LEGIBILITY-U11-SIDE-R17` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['44613962c3f3'] shared_targets 0 critique ['p1:clean(ravi)', 'p1:clean(ravi)'] minted ['ravi', 'ravi'] => GOOD
- `PDF-LEGIBILITY-U12-SIDE-R18` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['fd7fd06445b6'] shared_targets 0 critique ['p1:clean(ravi)', 'p1:clean(ravi)'] minted ['ravi', 'ravi'] => GOOD
- `PDF-LEGIBILITY-U13-SIDE-R19` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['29acfbe3a352'] shared_targets 0 critique ['p1:clean(ravi)', 'p1:clean(ravi)'] minted ['ravi', 'ravi'] => GOOD
- `PDF-LEGIBILITY-U14-SIDE-R13` ['noema', 'ravi'] ['CLAIMABLE', 'CLAIMABLE'] input ['8ccba829d580'] shared_targets 0 critique ['p3:fixed(noema)', 'p2:fixed(noema)'] minted ['ravi', 'ravi'] => GOOD
- `PDF-LEGIBILITY-U4-SIDE-CAL9` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['4fe6dd941a81', '9bfccaa5bbe7'] shared_targets 0 critique ['none', 'none'] minted ['ravi', 'ravi'] => GAP
- `PDF-LEGIBILITY-U5-SIDE-CAL9` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['485bb22a106b', '76bce8644b2b'] shared_targets 0 critique ['none', 'none'] minted ['ravi', 'ravi'] => GAP
- `PDF-LEGIBILITY-U6-SIDE-R10` ['noema'] ['HELD'] input ['4f584dddb461'] shared_targets 7 critique ['none'] minted [None] => GAP
- `PDF-LEGIBILITY-U8-SIDE-R16` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['08559596e9ad'] shared_targets 0 critique ['p1:clean(ravi)', 'p1:clean(ravi)'] minted ['ravi', 'ravi'] => GOOD
- `PDF-LEGIBILITY-U9-SIDE-R20` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['838bcaf70789'] shared_targets 0 critique ['p1:clean(ravi)', 'p1:clean(ravi)'] minted ['ravi', 'ravi'] => GOOD
- `PDF-PANEL-IMAGE-U4S1P1-SIDE-CAL` ['noema'] ['HELD'] input ['1868f977e0da'] shared_targets 6 critique ['none'] minted [None] => GAP
- `PDF-PANEL-IMAGE-U4S1P2-SIDE-CAL` ['noema'] ['HELD'] input ['c39ed603597d'] shared_targets 6 critique ['none'] minted [None] => GAP
- `PDF-PANEL-IMAGE-U4S1P3-SIDE-CAL` ['noema'] ['HELD'] input ['80d874de6638'] shared_targets 6 critique ['none'] minted [None] => GAP
- `PDF-PANEL-IMAGE-U4S1P4-SIDE-CAL` ['noema'] ['HELD'] input ['abfc68c15678'] shared_targets 6 critique ['none'] minted [None] => GAP
- `PDF-PANEL-IMAGE-U6S1P2-SIDE-R1` ['noema'] ['HELD'] input ['42b7574c3027'] shared_targets 4 critique ['none'] minted [None] => GAP
- `PDF-PANEL-IMAGE-U7S2P4-SIDE-REG1` ['ravi'] ['BLOCKED'] input ['22255511cc94'] shared_targets 6 critique ['p1:clean(ravi)'] minted [None] => GAP
- `PDF-PANEL-IMAGE-u5p6-P3-SIDE-R2` ['noema'] ['BLOCKED'] input ['a29e506fe19b'] shared_targets 6 critique ['none'] minted [None] => GAP
- `PDF-PANEL-IMAGE-u5p7-P4-SIDE-R2` ['noema'] ['BLOCKED'] input ['614dcd803f49'] shared_targets 6 critique ['none'] minted [None] => GAP
- `PDF-RAISE10-U2-SIDE-R7` ['noema', 'ravi'] ['HELD', 'HELD'] input ['2a1bc0fa27fd'] shared_targets 0 critique ['p1:flagged(ravi)', 'p1:flagged(ravi)'] minted ['ravi', 'ravi'] => GOOD
- `PDF-RAISE10-U3-SIDE-R6` ['noema', 'ravi'] ['HELD', 'HELD'] input ['c8eb25ce9245'] shared_targets 0 critique ['p1:flagged(ravi)', 'p1:flagged(ravi)'] minted ['ravi', 'ravi'] => GOOD
- `PDF-RAISE10-U4-SIDE-R5` ['noema', 'ravi'] ['HELD', 'HELD'] input ['8e32d4863813'] shared_targets 0 critique ['p1:flagged(ravi)', 'p1:flagged(ravi)'] minted ['ravi', 'ravi'] => GOOD
- `PDF-RAISE10-U5-SIDE-R4` ['noema', 'ravi'] ['HELD', 'HELD'] input ['b60b867fd4ed'] shared_targets 0 critique ['p1:flagged(ravi)', 'p1:flagged(ravi)'] minted ['ravi', 'ravi'] => GOOD
- `PDF-SEG-CONTEXT-U6S1-SIDE-R4` ['noema'] ['HELD'] input ['fc5781a25b3a'] shared_targets 3 critique ['none'] minted [None] => GAP
- `PDF-SEG-CONTEXT-U9S3-SIDE-REG7` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['4fce4f3094c1'] shared_targets 0 critique ['none', 'none'] minted ['ravi', 'ravi'] => GOOD
- `PDF-SEG-DRAFT-U10S3-SIDE-REG5` ['noema', 'ravi'] ['PENDING', 'PENDING'] input ['d7d999856d16'] shared_targets 0 critique ['none', 'none'] minted ['ravi', 'ravi'] => GOOD
- `PDF-SEG-DRAFT-U6S1-SIDE-R4` ['noema'] ['HELD'] input ['6b2fd9a29da7'] shared_targets 7 critique ['none'] minted [None] => GAP
- `PDF-SEG-IMAGE-U4S1-SIDE-CAL` ['noema'] ['ESCALATED'] input ['e14066bcfc0c'] shared_targets 3 critique ['none'] minted [None] => GAP
- `PDF-SEG-IMAGE-U7S2-SIDE-REG1` ['noema', 'ravi'] ['HELD', 'HELD'] input ['64d73217d5fa', '6863f96f37e0'] shared_targets 0 critique ['none', 'none'] minted [None, None] => GAP
- `PDF-SEG-IMAGE-U7S3-SIDE-REG2` ['noema'] ['HELD'] input ['33d46f13f66d'] shared_targets 3 critique ['none'] minted [None] => GAP
- `PDF-SEG-IMAGE-U7S3-SIDE-REG2-R` ['ravi'] ['HELD'] input ['64bb87a49ae1'] shared_targets 3 critique ['none'] minted [None] => GAP
- `PDF-SEG-IMAGE-U7S4-SIDE-REG3` ['noema'] ['HELD'] input ['15a92958604c'] shared_targets 3 critique ['p1:clean(ravi)'] minted ['ravi'] => GAP
- `PDF-SEGMENT-U6-SIDE-R4` ['noema'] ['HELD'] input ['23770b4ed8c2'] shared_targets 3 critique ['none'] minted [None] => GAP
- `PDF-STAMP80-U10-SIDE-R5` ['noema', 'ravi'] ['HELD', 'HELD'] input ['245db91da5db'] shared_targets 4 critique ['p2:flagged(ravi)', 'p2:flagged(ravi)'] minted ['noema', 'noema'] => GAP
- `PDF-STAMP80-U11-SIDE-R6` ['noema', 'ravi'] ['HELD', 'HELD'] input ['d4d670b771e3'] shared_targets 4 critique ['p2:flagged(ravi)', 'p2:flagged(ravi)'] minted ['noema', 'noema'] => GAP
- `PDF-STAMP80-U6-SIDE-R5` ['noema', 'ravi'] ['HELD', 'HELD'] input ['7f902268b3d1'] shared_targets 2 critique ['p1:flagged(ravi)', 'p1:flagged(ravi)'] minted ['ravi', 'ravi'] => GAP
- `PDF-STAMP80-U7-SIDE-R2` ['noema', 'ravi'] ['HELD', 'HELD'] input ['b7589b4a15d2'] shared_targets 4 critique ['none', 'none'] minted [None, None] => GAP
- `PDF-STAMP80-U8-SIDE-R3` ['noema', 'ravi'] ['HELD', 'HELD'] input ['c08d5544446f'] shared_targets 4 critique ['p2:flagged(ravi)', 'p2:flagged(ravi)'] minted ['noema', 'noema'] => GAP
- `PDF-STAMP80-U9-SIDE-R4` ['noema', 'ravi'] ['HELD', 'HELD'] input ['4cc2fd129e01'] shared_targets 4 critique ['p2:flagged(ravi)', 'p2:flagged(ravi)'] minted ['noema', 'noema'] => GAP

Next: engine readiness flips LEGIBILITY 5 pairs PENDING->CLAIMABLE; approve-half pass 2 on FRESH fresh pairs; Ravi verdict on CAL9/SEG-IMAGE input shape + A-294; mint slices convert reservoir 53; only then farming.
