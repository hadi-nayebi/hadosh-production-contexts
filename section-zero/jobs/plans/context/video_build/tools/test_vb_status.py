#!/usr/bin/env python3
"""Planted test for vb_status.py (dashboard 20:34 follow-up).

Cases: -R9 suffix PASS with fresh cited shas counts; a later review-line FAIL
supersedes an older plans PASS; a PASS whose cited frame sha no longer matches
evidence does not count; SCENE/UNIT job status 'reviewed_pass' refines all
scenes_total scenes + unit (was: unmatched status -> scenes_refined 0).
"""
import hashlib, json, os, subprocess, sys, tempfile

VB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vb_status.py')


def verdict(path, title, at, frames):
    lines = [f"# Verdict {title}", f"- reviewed_at: {at} EST", "- capture frames:"]
    lines += [f"  - `evidence/{b}/{n}.png` `{sh}`" for b, n, sh in frames]
    lines += ["", "## Verdict: " + title.rsplit("— ", 1)[-1]]
    open(path, 'w').write("\n".join(lines) + "\n")


def main():
    with tempfile.TemporaryDirectory() as td:
        H, VD, RL = td + '/vb/', td + '/verdicts/', td + '/rl/'
        for d in (H + 'jobs', H + 'evidence/B001', H + 'evidence/B002',
                  H + 'evidence/B003', H + 'evidence/B004', H + 'evidence/B005',
                  H + 'evidence/B006', H + 'evidence/B007', VD, RL):
            os.makedirs(d)
        shas = {}
        for b in ('B001', 'B002', 'B003', 'B004', 'B005', 'B006', 'B007'):
            p = f"{H}evidence/{b}/00001.png"
            open(p, 'wb').write(b'frame-' + b.encode())
            shas[b] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        json.dump({"units": {"U1": {"beats_total": 7, "scenes_total": 4}}},
                  open(H + 'STATUS.json', 'w'))
        json.dump({"job": "SCENE-U1", "kind": "SCENE", "unit": "U1",
                   "status": "reviewed_pass"}, open(H + 'jobs/SCENE-U1.json', 'w'))
        json.dump({"job": "UNIT-U1", "kind": "UNIT", "unit": "U1",
                   "status": "reviewed_pass"}, open(H + 'jobs/UNIT-U1.json', 'w'))
        # B001: suffix re-review PASS, fresh shas -> counts
        verdict(VD + 'U1-B001-R9.md', 'U1-B001-R9 — PASS', '2026-12-19 20:23',
                [('B001', '00001', shas['B001'])])
        # B002: plans PASS, later review-line FAIL -> superseded, excluded
        verdict(VD + 'U1-B002.md', 'U1-B002 — PASS', '2026-12-19 17:00',
                [('B002', '00001', shas['B002'])])
        json.dump({"job": "BEAT-B002", "verdict": "FAIL",
                   "reviewed_est": "2026-12-19 19:46"}, open(RL + 'BEAT-B002.json', 'w'))
        # B003: PASS citing a stale sha (evidence recaptured) -> excluded
        verdict(VD + 'U1-B003.md', 'U1-B003 — PASS', '2026-12-19 17:00',
                [('B003', '00001', '0' * 64)])
        # B004: original PASS sha-stale, re-review appended as a '## Verdict'
        # section citing the current sha -> counts (U2-B020/B021 AB45-R1 case);
        # its record still says 'blocked' -> built + gate-pass anyway, listed stale.
        verdict(VD + 'U1-B004.md', 'U1-B004-R3 — PASS', '2026-12-19 17:20',
                [('B004', '00001', '1' * 64)])
        open(VD + 'U1-B004.md', 'a').write(
            "\n## Verdict U1-B004-AB-R1 — PASS (2026-12-19 23:15 EST, re-review)\n"
            f"- frames:\n  - `evidence/B004/00001.png` sha256 `{shas['B004']}`\n")
        json.dump({"job": "BEAT-B004", "kind": "BEAT", "unit": "U1", "beat": "B004",
                   "status": "blocked", "commit": "abc"}, open(H + 'jobs/BEAT-B004.json', 'w'))
        # B005: PASS with fresh sha but no job record -> counts, built, listed without_record
        verdict(VD + 'U1-B005.md', 'U1-B005 — PASS', '2026-12-19 17:00',
                [('B005', '00001', shas['B005'])])
        # appended FAIL section later than a fresh PASS supersedes it (B001 copy check)
        open(VD + 'U1-B003-R2.md', 'w').write(
            f"# Verdict U1-B003-R2 — PASS\n- reviewed_at: 2026-12-19 18:00 EST\n"
            f"  - `evidence/B003/00001.png` sha256 `{shas['B003']}`\n"
            "\n## Verdict U1-B003-R3 — FAIL (2026-12-19 19:00 EST)\n- note: regressed\n")
        # B006 (planted U5 waiver): independent FAIL, then a coordinator PASS with fresh shas "under current
        # precedent" -> NOT counted (R-PASS-CITES-FAIL)
        open(VD + 'U1-B006.md', 'w').write(
            "# Verdict RV-B2c-B006 \u2014 FAIL\n- reviewer: RV-B2c independent\n- reviewed_at: 2026-12-19 19:40 EST\n"
            "\n## Verdict U56-COORD-B006 \u2014 PASS (2026-12-19 21:33 EST)\n- structural note for asset line, not a "
            "beat-picture fail under current precedent\n"
            f"  - `evidence/B006/00001.png` sha256 `{shas['B006']}`\n")
        # B007: FAIL, then a re-review PASS that cites the FAIL and lists the fix -> counted
        open(VD + 'U1-B007.md', 'w').write(
            "# Verdict U1-B007-R1 \u2014 FAIL\n- reviewed_at: 2026-12-19 19:40 EST\n"
            "\n## Verdict U1-B007-R2 \u2014 PASS (2026-12-19 21:40 EST)\n- supersedes U1-B007-R1 FAIL\n"
            "- fixed_findings: R1 major 1 (arrow colour) fixed in commit abc\n"
            f"  - `evidence/B007/00001.png` sha256 `{shas['B007']}`\n")
        env = dict(os.environ, VB_STATUS_H=H, VB_VERDICTS_DIR=VD, VB_REVIEW_LINE_DIR=RL)
        out = subprocess.run([sys.executable, VB], env=env, capture_output=True, text=True)
        assert out.returncode == 0, out.stderr
        u = json.load(open(H + 'STATUS.json'))['units']['U1']
        assert u['beats_reviewed_pass_verdicts'] == ['B001', 'B004', 'B005', 'B007'], u
        assert u['beats_reviewed_pass'] == 4, u
        assert u['beats_record_status_stale'] == ['B004'], u
        assert u['beats_without_record'] == ['B001', 'B005', 'B007'], u
        assert u['beats_built'] == 4 and u['beats_gate_pass'] == 4, u
        assert u['scenes_refined'] == 4 and u['unit_refined'] is True, u
    print("test_vb_status: PASS (suffix PASS counts, later FAIL supersedes, "
          "stale sha excluded, appended ## re-review PASS counts, appended later FAIL "
          "supersedes, blocked-after-PASS counts built, no-record beat listed, "
          "reviewed_pass refines 4/4 scenes + unit, waiver PASS after FAIL not counted, "
          "cited-fix PASS after FAIL counted)")


if __name__ == '__main__':
    main()
