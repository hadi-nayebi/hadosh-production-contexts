import os, sys
sys.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import jobsdb
from datetime import datetime
from zoneinfo import ZoneInfo
now = datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%dT%H:%M:%S-05:00')
print('now', now)

def fn(d):
    j = [x for x in d['jobs'] if x['id'] == 'U5-ARCS-DASHES'][0]
    j['status'] = 'code-done'
    j['code_done_at'] = now
    j['overrun_cause'] = ('est 40 min, started 17:46 EST: design had to be derived from the dump '
                          '(v7 arc segments mostly invisible dots; dash objects deleted from census) and '
                          'Blender proof queued ~11 min behind the U4 C2 draft render on blender.lock '
                          '(as-is/production priority, never jumped).')
    j['overrun_fix'] = ('arc/dash/glow/mean design + measurements now in extract_arcs_u5.py docstring and '
                        'work/u5-arcs-dashes/README.md; GN node-existence lesson in worker_build skill.')
    j['code_done'] = {
        'derived': [
            {'claim': 'arcs 13 dashes 13 glow 13 landed 6 mean 1',
             'source': 'extract_arcs_u5.py fill of spec/arrows.json from accepted v7 dump',
             'basis': 'GEN 3380, 13 boats', 'cwd': 'PROJ',
             'command': 'python3 unit5-build/extract_arcs_u5.py',
             'log': 'work/u5-arcs-dashes/extract.log'},
            {'claim': 'bend_keys first (1816, 0.0) last (1840, 1.0)',
             'source': 'v7 bend-front fraction resampled onto F10 bend window',
             'basis': 'GEN frames, bend word 1816', 'cwd': 'PROJ',
             'command': 'python3 work/u5-arcs-dashes/proof.py',
             'log': 'work/u5-arcs-dashes/proof.log'},
            {'claim': 'arc canoe max one-frame step 0.01551 u at frame 1824',
             'source': 'arc_curve_point t=0.5 frame to frame while drawn 1814-2155',
             'basis': 'GEN frames', 'cwd': 'PROJ',
             'command': 'python3 work/u5-arcs-dashes/proof.py',
             'log': 'work/u5-arcs-dashes/proof.log'},
            {'claim': 'landed half-axis len 0.056823 dash/gap 20.0 16.0',
             'source': 'O +/- 1.5L, L = Grid local 3 size from sets.json',
             'basis': 'GEN 3219-3380', 'cwd': 'PROJ',
             'command': 'python3 work/u5-arcs-dashes/proof.py',
             'log': 'work/u5-arcs-dashes/proof.log'},
            {'claim': 'camera.json sha256 8489664066f0c5831b6f174c5a7bece61eaba827f58e3c96543dcf0a2d25151e',
             'source': 'hash after fill vs before/sha256.txt',
             'basis': 'byte-equal', 'cwd': 'PROJ',
             'command': 'python3 work/u5-arcs-dashes/proof.py',
             'log': 'work/u5-arcs-dashes/proof.log'},
            {'claim': 'ARROW LAYER TESTS PASS 197/197',
             'source': 'kit test suite incl bend hostile shapes',
             'basis': 'plain Python', 'cwd': 'PROJ',
             'command': 'python3 kit/test_arrow_layer.py',
             'log': 'work/u5-arcs-dashes/test-arrow-layer.log'},
            {'claim': 'frozen equiv IDENTICAL',
             'source': 'equiv harness before/after kit on frozen specs',
             'basis': 'u1-full u2-full u3-full u3-c1 u4-full', 'cwd': 'PROJ',
             'command': 'python3 work/kit-multi-hub/compare.py work/u5-arcs-dashes/equiv/before work/u5-arcs-dashes/equiv/after2',
             'log': 'work/u5-arcs-dashes/compare.log'},
            {'claim': 'BLENDER PROOF PASS',
             'source': 'evaluated arc/dash/glow/mean/common/landed geometry in real Blender',
             'basis': 'frames 1613-3380 sampled while drawn', 'cwd': 'PROJ',
             'command': 'bash work/u5-arcs-dashes/blender_proof.py via flock blender.lock',
             'log': 'work/u5-arcs-dashes/blender-proof.log'},
        ],
        'hostile': [
            {'shape': 'arc id not a tip arrow', 'result': 'refused by name: arcs id not a tip arrow id (test-arrow-layer.log)'},
            {'shape': 'bend outside drawn run (bend before window)', 'result': 'refused by name: bend outside drawn_runs'},
            {'shape': 'bend s not starting at 0 / not monotone / NaN', 'result': 'refused by name in plan_bend'},
            {'shape': 'dash width_px 1.0 below floor', 'result': 'refused by name: below the 1.5 px solid-line floor'},
            {'shape': 'dash unknown key colour', 'result': 'refused by name: key not consumed'},
            {'shape': 'mean id colliding with tip / missing head_len', 'result': 'refused by name'},
            {'shape': 'arc control hub undeclared', 'result': 'refused by name: hub not declared in sets.hubs'},
            {'shape': 'bend pieces without named hubs', 'result': 'refused by name: need named hubs'},
            {'shape': 'GN node type undefined in Blender 4.3.2', 'result': 'refused by name: node type undefined in real Blender proof; rebuilt by formula, BLENDER PROOF PASS'},
        ],
    }
    j['prose_count_evidence'] = {'files': [{
        'path': 'work/u5-arcs-dashes/README.md', 'cwd': 'PROJ',
        'logs': ['work/u5-arcs-dashes/extract.log', 'work/u5-arcs-dashes/plan.log',
                 'work/u5-arcs-dashes/dryrun-c1.log', 'work/u5-arcs-dashes/dryrun-c4.log',
                 'work/u5-arcs-dashes/test-arrow-layer.log', 'work/u5-arcs-dashes/proof.log',
                 'work/u5-arcs-dashes/compare.log', 'work/u5-arcs-dashes/blender-proof.log'],
        'exempt': [
            {'token': '5', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '1816–1840', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': "v7's", 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '1743–1785', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '1814–2155', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '20/16/8/2', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '1715–1942', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '1715–1772', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '1891–1942', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '1.5L', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '3219–3380', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '3219–3280', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '1613–1654', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '0.07', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '2446–3380', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': 's=0', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': 's=1', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '1–4', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '33-rod', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '0–31', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '2', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '20/16', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '1.5', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '4', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': 'colour>0', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '15', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': 'unit5-build/spec', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '32', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '0.0393', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '0.0006', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
            {'token': '0.03', 'reason': 'range/parameter printed in component form in extract/proof logs or quoted source (FINDINGS/INSERT-LATER), README design note'},
        ]}]}
    j['census_evidence'] = {'censuses': [{
        'source': 'bend pieces declared in spec/arrows.json vs planned vs built in Blender proof',
        'source_count': 46, 'judged_count': 46, 'named_unjudged_count': 0, 'unjudged_reasons': [],
        'command': 'python3 work/u5-arcs-dashes/proof.py', 'cwd': 'PROJ',
        'log': 'work/u5-arcs-dashes/proof.log'}]}
    if not any(x['id'] == 'REV-U5-ARCS-DASHES' for x in d['jobs']):
        d['jobs'].append({
            'id': 'REV-U5-ARCS-DASHES', 'kind': 'video', 'type': 'review', 'unit': ['U5'],
            'request': 'H201',
            'title': 'Review U5-ARCS-DASHES: FAR arcs bend GEN 1816-1840, GN dashes, glow, mean arrow',
            'status': 'scheduled', 'est_min': 20, 'created': now,
            'depends_on': ['U5-ARCS-DASHES'], 'reviews': ['U5-ARCS-DASHES'],
            'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
                       '~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md',
                       '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
            'film_consumer': 'Unit 5 GEN build bend passage',
            'film_use': '13 curved FAR arcs reading straight locally, screen-constant dashes, bend on "bend" GEN 1816-1840',
            'task': ('Judge work/u5-arcs-dashes/README.md + logs against F3/F6/F9/F10: arc construction '
                     '(quadratic Bezier FAR->control->tip vs v7 literal picture), bend timing/profile, '
                     'dash 20/16px choice + overlay-vs-replace, landed axes 1.5L + alpha window, glow '
                     're-keying, mean head/alpha-thinning, kit plan/build refusals, dry runs, frozen '
                     'U1-4 IDENTICAL, camera.json byte-equal, Blender proof. MUST-FIX vs ARCHIVE; '
                     'write work/rev-u5-arcs-dashes/README.md.'),
            'claim_proof': {
                'scope': 'single',
                'boundary': 'arcs/dashes/glow/mean/landed axes only; out of scope tip arrows, camera, props, photos',
                'reference': 'work/u5-arcs-dashes/README.md + logs; FINDINGS F3/F6/F9/F10',
                'known_bad': 'dash screen length varying, arc tail off FAR, bend before GEN 1816, double-drawn shaft, snap at hand-offs 1814/2156',
                'live_shape': '13 boats, FAR hub, GEN 3380'},
        })
    return d

jobsdb.update(fn)
print('registered code-done + REV-U5-ARCS-DASHES')
