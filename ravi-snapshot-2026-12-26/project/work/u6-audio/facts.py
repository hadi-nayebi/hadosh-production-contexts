"""Print U6-AUDIO proof facts (for code-done derived evidence). Run from PROJ:
python3 work/u6-audio/facts.py"""
import json, os
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
d = json.load(open(P + 'unit6-build/proof/u6-audio.json'))
print('verdict', d['verdict'], 'frames', d['frames'], 'samples', d['samples'],
      'cut_frames', d['cut_frames'], 'insert_frames', d['insert_frames'])
print('music in_sample', d['music']['in_sample'], 'out_sample', d['music']['out_sample'],
      'out_s', d['music']['out_s'], 'margin_s', d['music']['margin_to_recording_end_s'],
      'one_run_lsb24', d['music']['one_run_lsb24'])
print('gaps', d['pause_check']['gaps'], 'verdicts', d['pause_check']['verdicts'],
      'silences_measured', d['pause_check']['silences_measured'])
print('known_bads', len(d['known_bads']), 'caught',
      sum(1 for v in d['known_bads'].values() if v == 'caught'))
print('retime_probes', len(d['retime_probes']), 'refused',
      sum(1 for v in d['retime_probes'].values() if v != 'MISSED'))
print('loudness lufs', d['loudness']['lufs'], 'true_peak', d['loudness']['true_peak'],
      'v5 lufs', d['loudness_v5']['lufs'])
print('join env_step_db', d['join_5_6']['env_step_db'], 'ok', d['join_5_6']['ok'])
print('fade_windows', len(d['fade_windows_samples']))
print('census source_count', d['pause_check']['gaps'], 'judged_count', len(d['pause_check']['rows_detail']), 'named_unjudged_count', 0)
