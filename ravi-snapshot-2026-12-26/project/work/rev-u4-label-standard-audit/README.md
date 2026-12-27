# REV-U4-LABEL-STANDARD-AUDIT

Verdict: **right way** — no must-fix. Evidence beside this file:
known-bad-rerun.log, plants.py/plants.log.

## Critical list covered
- Known-bad first stands: re-ran `--known-bad` (nice 15),
  diff-empty vs builder log — planted lowercase axis FAIL, 12 px
  boat FAIL (floor 18), CAPS boat and pale ink FAIL; style-B
  reference rows PASS through same judge(). Locked reference is
  kit/style.py LABEL_ROLES (axis Oswald CAPS 16, boat Lora lower
  20/crowded floor 18, readout >=24 kit/labels.py), named because
  Unit 3 dump has no body/font metadata.
- Derived re-run: `--u4` to scratch CSV byte-identical (193 rows);
  FONT keys 193 rows 193 difference 0; roles axis 16 boat 37
  readout 38 other 102; verdicts PASS 44 FAIL 36 OTHER 80
  NEVER-DRAWN 33. Settled median cap px, material-diffuse colour,
  extent named unjudged (G7 in GEN build) all as claimed.
- Style-B findings stand: boat settled 19.03 px lowercase Lora
  dark ink (26 drawn + 11 never-drawn Clear plate named); early
  axis SIZE 15.49 EARLIER 15.26 RECENT 15.68 SPEED 15.99 under
  16 floor; SMALLER teal #00595B not PAPER; register axis 23.03;
  readout 19.74-23.33 under 24. All six decisions in
  U4-GEN-INPUTS task, depends_on includes the audit.
- Unseen-spelling census + plants (plants.log): live axis/boat
  bodies (case-insensitive) outside judged role count_outside 0,
  so no live label is misclassified and no consumer number is
  wrong. Own plants through classify()+judge(): lowercase axis
  'speed' at 24 px classifies readout PASS, CAPS boat 'CANOE'
  classifies other — known-bad plants preset the role and bypass
  classify(). Archived as lesson (below); audit.py has no
  consumer outside its evidence dir.
- Named limits accepted on builder evidence (cap px projected
  up-vector x CAP_RATIO not glyph pixels; pill/card colours and
  focus accent in GEN build; Bfont/Fraunces size unjudged;
  animated material colour not read; #2 duplicates own rows).
  Intro beat 'not in story table' on 21 prop/sign rows, named.

## Archive (2 rows, disposition lesson/dropped)
1. classify() role patterns require exact case/font/body, so a
   wrong-case axis/boat label escapes its role (plants.log);
   known-bad presets role. Live census outside = 0, conclusions
   unchanged. Lesson folded into worker_research census line.
2. README/consumer SPEED 15.97 px vs CSV/log 15.99 px prose
   drift; decision (under 16 floor) unchanged. Dropped.
