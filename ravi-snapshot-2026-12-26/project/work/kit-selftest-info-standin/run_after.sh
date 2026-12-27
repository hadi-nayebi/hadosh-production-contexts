#!/bin/bash
cd ~/workspace/projects/section-zero-blender || exit 9
python3 kit/test_selftest_info.py > work/kit-selftest-info-standin/after.log 2>&1; echo after_rc=$?
python3 work/kit-selftest-info-standin/probe.py > work/kit-selftest-info-standin/probe.log 2>&1; echo probe_rc=$?
python3 kit/test_selftest_info.py > work/kit-selftest-info-standin/rerun.log 2>&1; echo rerun_rc=$?
grep -E '^(PASS|FAIL|SELFTEST|     derived|     real)' work/kit-selftest-info-standin/after.log > /tmp/standin-a.txt
grep -E '^(PASS|FAIL|SELFTEST|     derived|     real)' work/kit-selftest-info-standin/rerun.log > /tmp/standin-b.txt
diff /tmp/standin-a.txt /tmp/standin-b.txt && echo rerun-identical
grep -E '^(PASS|FAIL|SELFTEST)' work/kit-selftest-info-standin/after.log
cat work/kit-selftest-info-standin/probe.log
cd ~/workspace/goals/section-zero-blender-film/hidden_files/ops || exit 9
python3 skills-audit/run_skill_commands.py judge > ~/workspace/projects/section-zero-blender/work/kit-selftest-info-standin/judge.log 2>&1; echo judge_rc=$?
grep -i 'selftest_info' ~/workspace/projects/section-zero-blender/work/kit-selftest-info-standin/judge.log || echo judge-no-selftest-problem-line
tail -3 ~/workspace/projects/section-zero-blender/work/kit-selftest-info-standin/judge.log
