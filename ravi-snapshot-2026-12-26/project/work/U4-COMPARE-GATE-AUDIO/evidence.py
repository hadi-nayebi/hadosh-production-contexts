"""Prints every number the U4-COMPARE-GATE-AUDIO README quotes, read from the stored logs/proofs. From PROJ."""
import json, re, os, sys
sys.path.insert(0, 'draft')
W = 'work/U4-COMPARE-GATE-AUDIO/'
kb = open(W + 'known_bads_compare_u4.log').read()
m = re.search(r'SUMMARY (\d+) probes all as expected', kb)
print('compare selftest summary:', m.group(0) if m else 'MISSING')
probes = re.findall(r'^  (\S+) -> (.*)$', kb, re.M)
print('compare probes listed', len(probes), 'honest PASS', sum(1 for _, v in probes if v == 'PASS'),
      'FAIL as expected', sum(1 for _, v in probes if v.startswith('FAIL')))
for n, v in probes:
    print('  probe', n, '->', v)
eq = open(W + 'equiv_u3.log').read()
print('u3-equivalence:', 'EQUIV PASS' in eq and 'EQUIV PASS' or 'EQUIV not PASS')
print('compare_gen_u4.py lines', sum(1 for _ in open('unit4-build/compare_gen_u4.py')),
      'gate_u4_gen.py lines', sum(1 for _ in open('unit4-build/gate_u4_gen.py')),
      'build_u4_audio.py lines', sum(1 for _ in open('unit4-build/build_u4_audio.py')))
g = open(W + 'gate_u4_selftest.log').read()
gm = re.search(r'SELFTEST PASS \((\d+)/(\d+)\)', g)
print('gate selftest:', gm.group(0) if gm else 'MISSING')
for tag, p in (('1962', 'unit4-build/proof/u4-audio.json'), ('1950-retimed', 'unit4-build/proof/u4-audio-retimed.json')):
    d = json.load(open(p))
    print('audio', tag, 'verdict', d['verdict'], 'frames', d['frames'], 'samples', d['samples'],
          'delta', d['frame_delta_vs_1962'], 'in_point', d['in_point']['p_sample'], 'seamless', d['in_point']['seamless'])
    print('   shutter flash frame', d['shutter']['flash_full_frame_v3'], 'offset', d['shutter']['offset_1962'],
          'shipped first sample', d['shutter']['shipped_effects_first_sample'])
    print('   known-bads', len(d['known_bads']), 'caught', sum(v == 'caught' for v in d['known_bads'].values()))
    print('   loudness', d['loudness'], 'clean bed vs formula LSB24', d.get('clean_bed_vs_formula_lsb24'))
    if d.get('dropped_frames'):
        print('   dropped frames', d['dropped_frames'])
    print('   takes old->new', [(os.path.basename(t['take']), t['old'], t['new']) for t in d['takes']])
    if 'joined' in d:
        j = d['joined']
        print('   joined full', j['full_1_4']['frames'], j['full_1_4']['samples'], 'c1', j['c1_joined']['frames'],
              j['c1_joined']['samples'], 'fade start', j['c1_tail_fade']['fade_start_sample'], 'fade len',
              j['c1_tail_fade']['fade_len_samples'])
kbw = open(W + 'audio-kb-word-cut.log').read().strip().splitlines()
print('audio retime word-cut known-bad:', kbw[0], '|', kbw[-1])
import draft_core as D
t = json.load(open('draft/u4/chunks.json'))
print('chunks.json frames', t['frames'], [(c['id'], c['start'], c['end']) for c in t['chunks']],
      'validate 1950', D.validate_chunks(t, 1950, 'u4') or 'OK')
