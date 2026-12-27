# REV-U4-FONT-AUDIT — verdict: right way (Dec 26, 2026)

No must-fix. Evidence beside this file: audit.py (scratch copy),
known-bad.log, run.log, fonts.csv, probes.log, census.py/census.log.

## Critical list covered
- Known-bad re-run from scratch copy diff-empty vs builder log:
  wrong/missing/unknown/builtin font, lowercase axis, CAPS boat,
  Lora CAPS title, Oswald readout FAIL by name through
  classify()+judge(); reference axis/boat/readout/title/sign PASS;
  synonym + two-char print near-miss named; extra axis member judged.
- Audit re-run diff-empty (run.log + fonts.csv byte-identical):
  census keys 1516 = judged FONT 193 + named unjudged 1323, keys
  unique 1516, csv objects unique 193; texty non-FONT near-miss 32;
  classes prop 76 boat 37 readout 38 title 20 axis 16 terminal 4
  sign 2 near-miss 0; verdicts PASS 109 FAIL 8 PROP-BUILTIN 76.
- FAIL rows re-derived: ENGLISH title Lora Bold CAPITALS x6 rows
  never drawn; Ink | ? Oswald x2 drawn f1594-1902. Title bodies
  WORDS/NUMBERS/ENGLISH/1, 2, 3… only; terminal LLM/Google DM Mono
  PASS; sign LANGUAGE MODELS Oswald CAPITALS PASS.
- Contract checked against kit/style.py live: FONTS axis/boat_tag
  Oswald, word Lora, readout DM Mono, title Fraunces, title_caps
  Oswald; LABEL_ROLES axis Oswald, boats Lora. Audit CONTRACT matches.
- Nothing linked re-derived: libraries [], lib local 193/193 rows,
  102/102 source FONT; font_path = datablock path, mismatches 0;
  film fonts packed, Bfont unpacked builtin.
- Bfont slot arithmetic re-derived stronger: unique text datablocks
  per regular font Bfont 38 / DM Mono 20 / Lora 16 / Oswald 13 /
  Fraunces 4 = 91, exactly the non-Bfont datablock users; Bfont
  users 311 = 91x3 extra slots + 38 regular. No text datablock
  carries two regular fonts.
- Decisions (1)-(6) verified verbatim in U4-GEN-INPUTS task text;
  depends_on includes U4-FONT-AUDIT.
- Unseen-spelling census (census.py): synonym non-FONT keys outside
  the texty pattern count_outside 30 (dictionary/keyboard/brass/
  enamel/heading prop geometry). Unseen plants Glyph | canoe and
  Caption | SPEED land near-miss NEAR-MISS named; Cover |
  English.001, Print | A B, B004 title, Ink | . all near-miss named.

## Archive (3 rows, archive_report.py --check rc 0)
1. Title/terminal body case/content not judged: lowercase/mixed
   title body PASS and terminal body 'goggle' PASS plants, though
   README states title CAPITALS. Live title bodies are CAPS/digits
   and consumer decision (2) carries CAPITALS, so no wrong data
   downstream. Lesson folded into worker_research census line.
2. Synonym census count_outside 30: dictionary/keyboard/enamel/
   heading non-FONT members sit outside the texty near-miss naming.
   FONT census is by type and complete; all 30 are named unjudged
   in the census arithmetic and no decision changes.
3. NaN world matrices on B001 | LLM#2 / B007 | Google#2 f1865-1962
   (the unreadable tail) end their drawn span at f1864 silently.
   Font verdicts unaffected; consumer uses no terminal span.

Named limits accepted on builder evidence: regular slot only in
dump (slot state from users arithmetic, re-derived above),
weight/style by datablock name, size/colour/extent label-audit
scope, packed font contents not hashed against kit/fonts.
