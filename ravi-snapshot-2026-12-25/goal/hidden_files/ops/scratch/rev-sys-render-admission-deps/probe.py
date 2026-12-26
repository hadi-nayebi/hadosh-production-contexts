import json, sys
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import drift_check as D
def ctx(jobs): return {'reg': {'jobs': jobs}, 'now': 0}
def n(jobs):
    try: return [f['evidence'] for f in D.r_render_deps(ctx(jobs))]
    except Exception as e: return [f'RAISED {e!r}']
G = dict(id='GATE-U2-PRERENDER', type='ops', status='done', depends_on=[])
R = dict(id='REV-U2-COMPARE-3', type='review', status='running')
cases = {
 'reference gate-only + parallel review': [dict(id='RENDER-U2', type='build', status='running', depends_on=['GATE-U2-PRERENDER']), G, R],
 'known-bad live pre-fix': [dict(id='RENDER-U2', type='build', status='running', depends_on=['REV-U2-COMPARE-3','GATE-U2-PRERENDER']), dict(G, depends_on=['REV-U2-COMPARE-3']), R],
 'render id suffix spelling U3-render + review dep': [dict(id='U3-render', type='build', status='running', depends_on=['REV-U2-COMPARE-3']), G, R],
 'render dep = check-code SYS-VIDEO-CLAIM-GATE-2 sole': [dict(id='RENDER-U3', type='build', status='running', depends_on=['SYS-VIDEO-CLAIM-GATE-2']), dict(id='SYS-VIDEO-CLAIM-GATE-2', type='build', status='done', depends_on=[])],
 'render dep = U2-INVESTIGATE build sole': [dict(id='RENDER-U3', type='build', status='running', depends_on=['U2-INVESTIGATE']), dict(id='U2-INVESTIGATE', type='build', status='done', depends_on=[])],
 'render dep = GATE-X type build+review': [dict(id='RENDER-U3', type='build', status='running', depends_on=['GATE-X']), dict(id='GATE-X', type='build+review', status='running', depends_on=[])],
 'running render, gate dep still scheduled': [dict(id='RENDER-U3', type='build', status='running', depends_on=['GATE-U3-PRERENDER']), dict(id='GATE-U3-PRERENDER', type='ops', status='scheduled', depends_on=[])],
 'malformed job entries in list': ['RENDER-U3', None, 42, dict(id='RENDER-U3', type='build', status='running', depends_on=['REV-U2-COMPARE-3']), R],
 'gate done, dep on itself': [dict(id='GATE-U3-PRERENDER', type='ops', status='done', depends_on=['GATE-U3-PRERENDER'])],
 'non-render RENDER-STATE-EVAL scheduled, no deps': [dict(id='RENDER-STATE-EVAL', type='build', status='scheduled', depends_on=[])],
}
for name, jobs in cases.items():
    print(name, '->', n(jobs))
live = json.load(open('/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json'))
print('live register ->', [f['evidence'] for f in D.r_render_deps({'reg': live, 'now': 0})])
