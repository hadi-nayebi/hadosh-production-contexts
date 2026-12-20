#!/usr/bin/env python3
"""Planted test for vb_status.py (dashboard 20:34 follow-up).

Cases: -R9 suffix PASS with fresh cited shas counts; a later review-line FAIL
supersedes an older plans PASS; a PASS whose cited frame sha no longer matches
evidence does not count; a PASS beat failing G8 continuity does not count and is
listed beats_g8_fail (A-1628), the same PASS with G8 clean counts; scene/unit
refined flags come from SCENE/UNIT verdicts, not job status (a 'reviewed_pass'
job record with a FAIL unit verdict refines nothing).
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
        json.dump({"units": {"U1": {"beats_total": 7, "scenes_total": 4},
                             "U2": {"beats_total": 9, "scenes_total": 5}}},
                  open(H + 'STATUS.json', 'w'))
        for un in ('U1', 'U2'):  # job records claim pass for both; only verdicts refine
            json.dump({"job": f"SCENE-{un}", "kind": "SCENE", "unit": un,
                       "status": "reviewed_pass"}, open(H + f'jobs/SCENE-{un}.json', 'w'))
            json.dump({"job": f"UNIT-{un}", "kind": "UNIT", "unit": un,
                       "status": "reviewed_pass"}, open(H + f'jobs/UNIT-{un}.json', 'w'))
        open(VD + 'U1-SCENE-R1.md', 'w').write(
            "# Verdict U1-SCENE-R1 — PASS\n- reviewed_at: 2026-12-19 20:08 EST\n")
        open(VD + 'U1-UNIT-R1.md', 'w').write(
            "# Verdict U1-UNIT-R1 — PASS\n- reviewed_at: 2026-12-19 20:08 EST\n")
        open(VD + 'U2-UNIT-R1.md', 'w').write(
            "# Verdict U2-UNIT-R1 — FAIL\n- reviewed_at: 2026-12-20 05:30 EST\n")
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
        # G8 scan (continuity_scan --json shape): B001 PASS verdict but G8 FAIL ->
        # not counted, listed beats_g8_fail; B007 G8 clean -> counted (A-1628)
        scan = td + '/g8.json'
        json.dump({"beats": 7, "fail": 1, "rows": [
            {"beat": "B001", "pass": False, "findings": ["C1 B001: flat-arrow stand-in"]},
            {"beat": "B007", "pass": True, "findings": []}]}, open(scan, 'w'))
        # direct planted pair: same PASS, G8 clean counts / G8 fail does not
        sys.path.insert(0, os.path.dirname(VB))
        import vb_status as _vb
        assert ('U1', 'B001') in _vb.counted_pass_beats({'U1': {}}, VD, RL, H, g8_fail={})
        assert ('U1', 'B001') not in _vb.counted_pass_beats(
            {'U1': {}}, VD, RL, H, g8_fail={'B001': ['C1 B001: flat-arrow stand-in']})
        env = dict(os.environ, VB_STATUS_H=H, VB_VERDICTS_DIR=VD, VB_REVIEW_LINE_DIR=RL,
                   VB_G8_SCAN_JSON=scan)
        out = subprocess.run([sys.executable, VB], env=env, capture_output=True, text=True)
        assert out.returncode == 0, out.stderr
        st = json.load(open(H + 'STATUS.json'))
        u, u2 = st['units']['U1'], st['units']['U2']
        assert u['beats_reviewed_pass_verdicts'] == ['B004', 'B005', 'B007'], u
        assert u['beats_reviewed_pass'] == 3 and u['beats_g8_fail'] == ['B001'], u
        assert st['g8_scan']['fail'] == 1 and st['g8_scan']['stale'] is False, st['g8_scan']
        assert u['beats_record_status_stale'] == ['B004'], u
        assert u['beats_without_record'] == ['B005', 'B007'], u
        assert u['beats_built'] == 3 and u['beats_gate_pass'] == 3, u
        assert u['scenes_refined'] == 4 and u['unit_refined'] is True, u
        assert u['scene_verdict'] == 'PASS' and u['unit_verdict'] == 'PASS', u
        # job records say reviewed_pass, verdicts say FAIL/none -> nothing refined
        assert u2['scenes_refined'] == 0 and u2['unit_refined'] is False, u2
        assert u2['scene_verdict'] == 'NONE' and u2['unit_verdict'] == 'FAIL', u2
        # citation gate (M-VERDICT-CITATION): the U3 R17 shape (no backticks, no evidence/ prefix) is refused
        # at write/land time; counter format passes; FAIL needs no frames; baselined legacy does not refuse
        bad = ("# Verdict U1-B008-R1 \u2014 PASS 86\n- reviewed_at: 2026-12-20 17:00 EST\n"
               f"- after2/05460.png t=182.00s sha256:{shas['B001']}\n")
        assert _vb.citation_gate_errors(VD + 'U1-B008-R1.md', bad, H, set()), 'unreadable citation must refuse'
        assert not _vb.citation_gate_errors(VD + 'U1-B001-R9.md', None, H, set())
        assert not _vb.citation_gate_errors(VD + 'U1-B009.md', bad.replace('PASS 86', 'FAIL 40'), H, set())
        assert not _vb.citation_gate_errors(VD + 'U1-B008-R1.md', bad, H,
                                            {'U1-B008-R1.md\t# Verdict U1-B008-R1 \u2014 PASS 86'})
        cli = subprocess.run([sys.executable, VB, 'check-verdict', VD + 'U1-B008-R1.md'],
                             capture_output=True, text=True)
        open(VD + 'U1-B008-R1.md', 'w').write(bad)
        cli = subprocess.run([sys.executable, VB, 'check-verdict', VD + 'U1-B008-R1.md'],
                             capture_output=True, text=True)
        assert cli.returncode == 2 and 'evidence/<dir>' in cli.stdout, cli.stdout
    print("test_vb_status: PASS (suffix PASS counts, later FAIL supersedes, "
          "stale sha excluded, appended ## re-review PASS counts, appended later FAIL "
          "supersedes, blocked-after-PASS counts built, no-record beat listed, "
          "PASS+G8-fail not counted/listed, PASS+G8-clean counted, scene/unit flags "
          "from verdicts not job status, waiver PASS after FAIL not counted, "
          "cited-fix PASS after FAIL counted, unreadable frame citation refused at write time)")


if __name__ == '__main__':
    main()
