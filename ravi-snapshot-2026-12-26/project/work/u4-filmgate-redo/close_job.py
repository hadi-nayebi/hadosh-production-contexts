import sys, datetime
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import jobsdb
from zoneinfo import ZoneInfo
now = datetime.datetime.now(ZoneInfo("America/New_York")).replace(microsecond=0).isoformat()
def f(d):
    j = [x for x in d['jobs'] if x['id'] == 'U4-FILMGATE-RETIME-REDO'][0]
    assert j['status'] == 'running', j['status']
    j['status'] = 'code-done'; j['finished_at'] = now
    j['note'] = ("Both REV-U4-FILMGATE-RETIME must-fixes applied. (1) kit/retime_scene.py report carries src_sha256 (hashed before editing) "
      "and dst_sha256 (hashed after save, report written after save; mismatch-failure report has no dst_sha256); draft/retime_record.py "
      "refuses by name on either hash mismatch or missing hash binding (re-run retime); output-older-than-report mtime refusal superseded "
      "by dst hash. (2) retime_record.py --pauses exact-match pin, malformed refused by name; DRAFT-METHOD documented command ends "
      "--expect 1950 --pauses '[[119,-9],[1290,-3]]'. Selftest ALL PASS 615/615 (was 608/608; +7 net) under cpulock; isolated probe: good "
      "record written, out-replaced/out-edited/src-replaced-old-mtime and [[119,-12]]/[[500,-9],[1290,-3]] at --expect 1950 all refuse by "
      "name, nothing written. Spans unchanged c01 1-671->1-680 c02 672-1286->681-1298 c03 1287-1950->1299-1962. Live draft/u4/c01/retime.json "
      "appeared during job AFTER patch (22:28 UTC vs patch 22:27 UTC): report hashes match source/output, pauses exact [[119,-9],[1290,-3]], "
      "so no re-record needed; not touched. Evidence work/u4-filmgate-redo/README.md + probe.log + selftest_draft.log + census.log; backups backup/.")
    j['code_done'] = {"derived": [
      {"claim": "selftest_draft ALL PASS 615/615", "source": "draft/selftest_draft.py output", "basis": "all selftest cases incl. new retime hash/pauses plants, run under cpulock --job U4-FILMGATE-RETIME-REDO", "cwd": "PROJ", "command": "python3 draft/selftest_draft.py", "log": "work/u4-filmgate-redo/selftest_draft.log"},
      {"claim": "live retime records 1", "source": "draft/u*/c*/retime.json census", "basis": "every live retime record, hash/pauses judged", "cwd": "PROJ", "command": "python3 work/u4-filmgate-redo/census.py", "log": "work/u4-filmgate-redo/census.log"}],
     "hostile": [
      {"shape": "output replaced by unretimed bytes after report", "result": "refused by name: output sha256 != retime report dst_sha256 (not the blend that run saved)"},
      {"shape": "output edited after report", "result": "refused by name: output sha256 != retime report dst_sha256 (not the blend that run saved)"},
      {"shape": "source replaced with restored old mtime", "result": "refused by name: source sha256 != retime report src_sha256 (not the blend that run retimed)"},
      {"shape": "same-total wrong pauses [[119,-12]] at --expect 1950", "result": "refused by name: retime report pauses [[119, -12]] != --pauses [[119, -9], [1290, -3]]"},
      {"shape": "same-total wrong pause point [[500,-9],[1290,-3]] at --expect 1950", "result": "refused by name: retime report pauses [[500, -9], [1290, -3]] != --pauses [[119, -9], [1290, -3]]"},
      {"shape": "report without dst_sha256 (predates hash binding)", "result": "refused by name: retime report dst_sha256 is not a SHA-256, re-run kit/retime_scene.py"},
      {"shape": "malformed --pauses [[10.0,-5]]", "result": "refused by name: --pauses is not a non-empty [[frame, delta], ...] list of integers"}]}
    j['prose_count_evidence'] = {"files": [{"path": "work/u4-filmgate-redo/README.md", "cwd": "PROJ",
      "logs": ["work/u4-filmgate-redo/selftest_draft.log", "work/u4-filmgate-redo/probe.log", "work/u4-filmgate-redo/census.log"],
      "exempt": [{"token": "26", "reason": "date"}, {"token": "2026", "reason": "date"}]}]}
    j['census_evidence'] = {"censuses": [{"source": "every live draft/u*/c*/retime.json record", "source_count": 1, "judged_count": 1,
      "named_unjudged_count": 0, "unjudged_reasons": [], "command": "python3 work/u4-filmgate-redo/census.py", "cwd": "PROJ",
      "log": "work/u4-filmgate-redo/census.log"}]}
jobsdb.update(f); print('code-done', now)
