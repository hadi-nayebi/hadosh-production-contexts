"""U5-AUDIO derived facts from the proof. Run from PROJ: python3 work/u5-audio/facts.py > work/u5-audio/facts.log"""
import json
p = json.load(open('unit5-build/proof/u5-audio.json')); m = p['music']
print('verdict', p['verdict'], 'frames', p['frames'], 'inserts', len(p['edits']), 'plus_frames', sum(d for _, d in p['edits']))
print('in_sample', m['in_sample'], 'out_sample', m['out_sample'], 'end_extension_s', m['end_extension_s'])
print('xfade_from', m['restart_xfade_from_sample'], 'unit4_frames', m['unit4_frames'], 'plan_xf', m['plan_xf_from_sample'])
u6_end = m['unit6_in_sample_next'] + 2346 * 1600
print('unit6_frames 2346 unit6_run_end_s', round(u6_end / 48000, 3), 'recording_s', round(m['recording_samples'] / 48000, 3))
print('word_blocks', p['word_blocks']['count'], 'identical', p['word_blocks']['identical'])
rd_ = p['pause_check']['rows_detail']; print('pause_rows', p['pause_check']['rows'], 'judged', sum(r['measured_on_built_voice'] for r in rd_), 'unjudged', sum(not r['measured_on_built_voice'] for r in rd_), 'verdicts', p['pause_check']['verdicts'])
print('known_bads_caught', sum(v == 'caught' for v in p['known_bads'].values()), 'of', len(p['known_bads']))
print('lufs', p['loudness']['lufs'], 'true_peak', p['loudness']['true_peak'], 'v7a_envelope_lsb24', p['v7a_envelope_vs_shipped_bed_lsb24'])
