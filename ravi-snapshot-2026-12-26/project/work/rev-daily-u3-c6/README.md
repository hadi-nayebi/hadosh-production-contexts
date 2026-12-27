# REV-DAILY-U3-C6 — verdict: right way

No must-fix. Joined Units 1–2 + Unit 3 C1–C6, 8,188 frames, delivered only
through film_gate; c04 classified FAIL carried openly for Hadi; delivered
files frozen. Ravi sends the joined film and logs dailies.json (not yet
logged at review time; dailies.json last entry is the C6 chunk, 06:28 EST).

## Critical list, own evidence (heavy steps under cpulock)

- Derived re-runs identical to builder logs modulo cpulock wait line:
  from PROJ `python3 work/daily-u3-c6/verify.py` rc 0 VERIFY PASS
  (verify-rerun.log, diff clean); from PROJ
  `~/workspace/tools/audioenv/bin/python3 work/daily-u3-c6/check_joined_audio.py`
  rc 0 PASS, 13,100,800 samples, 0 differing (joined-audio-rerun.log, diff
  clean; joined-audio-proof.json SHA unchanged before/after).
- Own probe (probe.py / probe.log, ALL PASS): delivered joined SHA
  `e34c02b5…` == report out_sha256 == work copy; parts live SHA == report
  part_sha256, frame counts 1356+2748+842+460+886+760+513+623 = 8188;
  Units 1–2 parts match draft/locked-parts.json by SHA (locked, not
  re-judged); C1–C6 parts byte-identical in full SHA-256 to the delivered
  chunk files Hadi has (corrected C1 in unit3-c2/; the pre-fix C1 in
  unit3-c1/ `2e06dec5…` is superseded and not a part).
- Film checks live: c01–c06 draft-frames + every-frame-compare PASS and
  film_gate's own run (required_problem None, pin/script/dump binding
  current); every recorded check bound to its chunk's current
  blend/manifest; the only recorded FAIL anywhere is c04 unit-gate, bound
  current.
- C4 classification: record well-formed, 19 class B + 5 class C, class A 0,
  judgment pending-hadi, classified by U3-REBIND-C04-BEAD, reviewed by
  REV-U3-REBIND-C04-BEAD; classified_unit_gate fresh gate re-judgement
  admits with the pending-hadi note — never re-recorded PASS.
- Audio: joined wav sample-exact (builder proof re-run); delivered MP4
  audio decodes to exactly 13,100,800 samples, correlation 0.999993 at
  lag 0 vs the joined wav (AAC, so correlation not sample-exact).
- Story order: assembly introduces no new picture — every part is
  byte-identical to a locked unit or a delivered, reviewed chunk, so
  story-order judgments from those reviews carry unchanged. Q4 overlapping
  arrows and fleet-thread keep/drop remain Hadi's, as flagged.
- Boundary: your_files/unit3-c6/ holds exactly C6 chunk + still + joined;
  delivered C5/C6 SHAs frozen (verify re-run); nothing sent to Hadi.

## Hostile plants (scratch real copies, inode asserted, removed after)

- Wrong out_sha256 in report: film_gate deliver refused rc 4 by name,
  nothing copied. Tampered C1 part (one byte flipped): refused rc 4 by
  name, nothing copied.
- Classification plants refused by name: class-A pair, judgment
  'approved', stale blend SHA, stale manifest SHA; dropped pair refused
  on fresh gate coverage ('unclassified pair Rim | speedboat vs
  Head | kayak').
- Stale pin record plant (pin_sha256 zeroed): required_problem refuses
  by name.

## Archive

1 row dropped: builder verify.py proves byte-identity by 8-hex SHA prefix
against hardcoded prefixes rather than hashing delivered files; claim true
in full on live bytes (probe hashed delivered files), delivery gated by
film_gate full-SHA part checks, no consumer reads verify.py. Archive
--check rc 0.

Builder named limits accepted on their evidence, not re-archived: joined
parts draft resolution except locked Units 1–2 (render policy until lock);
no new still (C6 still f3960 already delivered).
