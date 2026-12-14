# NS-DIFF-TO-ROWS — diff_to_rows.py prototype (row 22823)

Built 2026-12-14 00:27 EST. Baseline (NORTHSTAR-GAP b): 0 tools propagate upstream diffs; every TX/UPDF-APPLY/LAYER row minted by hand.

## Tool
`plans/context/diff_to_rows.py OLD NEW [--unit NN] [--write] [--json]` — parses beat lines (transcript table `| B101.0a | narration | visual |`, shared-pack list `- **B001**: …`, split `- **B009 s1**: …`, plain `B001: …`), lists changed line ids, and prints (dry run) or mints (`--write` via rowmint.py, status pending) exactly one row per affected compartment x layer:

| layer | family | lane | target_file |
|---|---|---|---|
| audio-take | AUD | noema | plans/context/<beat>.md |
| caption | TX | noema | plans/context/<beat>.md |
| pdf-balloon | UPDF | context | newest plans/context/units/unit-NN/desc_v*.json |
| shared-pack | REF | context | plans/shared/TRANSCRIPT_LOCKED_ALL.md |

Narration change / added / removed beat = all 4 layers; visual-only change = pdf-balloon only; visual compared only when both formats carry one. Every row carries lane, target_file, claim_path, src (new file#beat, old/new wording in body). Duplicate ids refused by rowmint = skipped, never overwritten.

## consumer-check: python3 plans/context/diff_to_rows.py --test
```
PASS planted 1-line change -> changed ids == [B001] [('B001', 'narration-changed')]
PASS planted 1-line change -> exactly the 4 layer rows ['DIFF-B001-AUDIO', 'DIFF-B001-CAPTION', 'DIFF-B001-PDF', 'DIFF-B001-SHARED']
PASS every row carries lane/target_file/claim_path/src
PASS lanes: audio/caption noema, pdf/shared context
PASS identical files -> 0 changes, 0 rows
PASS visual-only -> exactly 1 pdf-balloon row [('B001', 'visual-only')]
PASS added beat -> [B003 added], 4 rows [('B003', 'added')]
PASS --write mints 4 rows via rowmint, 0 skipped minted=[('DIFF-B003-AUDIO', 53, '/tmp/tmpwp3g8vj7/jobs/53.md'), ('DIFF-B003-CAPTION', 106, '/tmp/tmpwp3g8vj7/jobs/106.md'), ('DIFF-B003-PDF', 146, '/tmp/tmpwp3g8vj7/jobs/146.md'), ('DIFF-B003-SHARED', 186, '/tmp/tmpwp3g8vj7/jobs/186.md')] skipped=[]
PASS minted row carries lane/target_file/claim_path/src in front matter
PASS re-mint same ids -> all skipped, none overwritten
diff_to_rows --test: ALL PASS
```

## Dry run: unit-12 TRANSCRIPT_v5.md -> TRANSCRIPT_v6.md
```
diff_to_rows: context/units/unit-12/TRANSCRIPT_v5.md -> context/units/unit-12/TRANSCRIPT_v6.md
changed line ids (1): B101.0a [added]
rows (4):
  DIFF-B101-0A-AUDIO family=AUD beat=B101.0a layer=audio-take lane=noema owner=noema
    target_file: plans/context/B101.0a.md
    claim_path: lane_queue.py noema -> claim; done = beat compartment take speaks the new wording (ASR/ear check)
    src: context/units/unit-12/TRANSCRIPT_v6.md#B101.0a (was context/units/unit-12/TRANSCRIPT_v5.md)
  DIFF-B101-0A-CAPTION family=TX beat=B101.0a layer=caption lane=noema owner=noema
    target_file: plans/context/B101.0a.md
    claim_path: lane_queue.py noema -> claim; done = caption text == new narration for the beat
    src: context/units/unit-12/TRANSCRIPT_v6.md#B101.0a (was context/units/unit-12/TRANSCRIPT_v5.md)
  DIFF-B101-0A-PDF family=UPDF beat=B101.0a layer=pdf-balloon lane=context owner=ravi
    target_file: plans/context/units/unit-12/desc_v2.json
    claim_path: lane_queue.py context -> claim; done = unit PDF balloon text == new narration for the beat
    src: context/units/unit-12/TRANSCRIPT_v6.md#B101.0a (was context/units/unit-12/TRANSCRIPT_v5.md)
  DIFF-B101-0A-SHARED family=REF beat=B101.0a layer=shared-pack lane=context owner=ravi
    target_file: plans/shared/TRANSCRIPT_LOCKED_ALL.md
    claim_path: lane_queue.py context -> claim; done = shared/TRANSCRIPT_LOCKED_ALL.md line == new narration (sharedpack_check.py exit 0)
    src: context/units/unit-12/TRANSCRIPT_v6.md#B101.0a (was context/units/unit-12/TRANSCRIPT_v5.md)
(dry run — pass --write to mint via rowmint.py)
```

Correct: v6 added exactly one beat (B101.0a, context-window link, Hadi 2026-12-13 06:44) and changed no other narration; header/changelog prose ignored. Dry run only — no rows minted for this historical diff (B101.0a already propagated by hand).
