"""Code-done batch for SYS-CPULOCK-NO-RENDER-NO-QUEUE via jobsdb (OPS)."""
import os, sys
sys.path.insert(0, os.path.expanduser(
    '~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import jobsdb  # noqa: E402
from datetime import datetime, timezone, timedelta  # noqa: E402

now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
W = 'work/sys-cpulock-no-render-no-queue'
claim = {
    'scope': 'single',
    'boundary': 'render-slot/cpulock admission only: exclusive queue iff a render process is actually running; out of scope Blender admission, render frame rates, estimates, film/draft gates',
    'reference': 'heavy step with no render running starts immediately (no queue) beside a sibling heavy step, nice applied',
    'known_bad': 'heavy step beside a planted render-identity process still queues and yields to a critical waiter; a cmdline merely naming blender/render does not trigger queueing',
    'live_shape': 'live census of cpulock callers (scripts, skill run-lines, cron bodies) plus jobs.json overrun_cause queue waits in window 07:39-09:39 Dec 26',
}
review = {
    'id': 'REV-SYS-CPULOCK-NO-RENDER-NO-QUEUE', 'kind': 'system', 'type': 'review',
    'unit': 'U3', 'request': 'H132', 'status': 'scheduled', 'est_min': 6,
    'depends_on': ['SYS-CPULOCK-NO-RENDER-NO-QUEUE'],
    'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
               '~/workspace/custom-skills/worker_build/SKILL.md',
               '~/workspace/custom-skills/worker_ops/SKILL.md'],
    'reviews': ['SYS-CPULOCK-NO-RENDER-NO-QUEUE'],
    'task': 'Review SYS-CPULOCK-NO-RENDER-NO-QUEUE against its task, claim_proof and evidence in work/sys-cpulock-no-render-no-queue/: no render = wrapper runs without queue beside siblings; planted render identity queues and critical beats normals; cmdline mention and dump session do not queue; census callers named. Verdict right way or shortcut, must-fix/archive split; spelling_shape_evidence on close. Read-only; no Blender/film/pins/delivery.',
    'claim_proof': claim, 'created': now,
}
code_done = {
    'derived': [
        {'claim': 'probe: 10 passed, 0 failed',
         'source': 'probe.py planted render/mention/dump + wrapper queue cases',
         'basis': 'temp lock, compiled blender-named sleeper, forced override cases',
         'cwd': 'PROJ', 'command': 'python3 %s/probe.py' % W, 'log': '%s/probe.log' % W},
        {'claim': 'cpulock: 67 passed, 0 failed',
         'source': 'kit/test_cpulock.py identity plants + priority/timeout/wrapper cases',
         'basis': 'fake /proc identity cases plus real flock concurrency, temp locks',
         'cwd': 'PROJ', 'command': 'python3 kit/test_cpulock.py', 'log': '%s/test.log' % W},
        {'claim': 'ci render-detect + serial lock: 81 passed, 0 failed',
         'source': 'kit/test_ci_render_detect.py consumer suite',
         'basis': 'ci serial acquire path unchanged, library acquire always queues',
         'cwd': 'PROJ', 'command': 'python3 kit/test_ci_render_detect.py',
         'log': '%s/consumer.log' % W},
        {'claim': 'register jobs whose overrun_cause names cpulock/cpu.lock/queue: 39',
         'source': 'jobs.json overrun_cause fields',
         'basis': 'every register job, cause text naming cpulock, cpu.lock or queue',
         'cwd': 'PROJ', 'command': 'python3 %s/census.py' % W, 'log': '%s/census.log' % W},
    ],
    'hostile': [
        {'shape': 'cmdline merely naming blender/render/-a (shell, flock wrapper)',
         'result': 'refused by name: not a render process, exe basename judged never substring (test.log identity cases)'},
        {'shape': 'render flag after -- separator',
         'result': 'refused by name: flag after -- is a script argument, not a render flag'},
        {'shape': 'blender dump session, no render flags',
         'result': 'refused by name: dump session has no render flags, not a render (probe.log)'},
        {'shape': 'SZ_CPULOCK_RENDER=yes/empty/2/true',
         'result': 'refused by name: SZ_CPULOCK_RENDER only 1, 0 or unset; wrapper rc 2 runs nothing'},
        {'shape': 'zombie/empty cmdline, missing /proc, empty pid filter',
         'result': 'refused by name: empty cmdline/missing proc yields no renders, no raise (test.log)'},
        {'shape': 'notblender / blender.py / argv0 merely containing blender',
         'result': 'refused by name: basename must be exactly blender, not a render'},
    ],
}
prose = {'files': [{'path': '%s/README.md' % W, 'cwd': 'PROJ',
                    'logs': ['%s/probe.log' % W, '%s/probe-before.log' % W,
                             '%s/test.log' % W, '%s/consumer.log' % W,
                             '%s/census.log' % W],
                    'exempt': [{'token': '117.2', 'reason': 'register evidence on the job, quoted as such'},
                               {'token': 'SZ_CPULOCK_RENDER=1/0', 'reason': 'env override values, not a count'}]}]}
census = {'censuses': [{
    'source': 'cpulock callers in kit+draft scripts, ops code, cron bodies and skills (live surfaces; archives/scratch/sync excluded by name in census.py)',
    'cwd': 'PROJ', 'command': 'python3 %s/census.py' % W, 'log': '%s/census.log' % W,
    'source_count': 39, 'judged_count': 39, 'named_unjudged_count': 0,
    'unjudged_reasons': []}]}


def f(d):
    assert not any(j['id'] == review['id'] for j in d['jobs']), 'review exists'
    d['jobs'].append(review)
    for j in d['jobs']:
        if j['id'] == 'SYS-CPULOCK-NO-RENDER-NO-QUEUE':
            j.update(status='code-done', code_done=code_done,
                     prose_count_evidence=prose, census_evidence=census)


jobsdb.update(f)
print('code-done + review registered', now)
