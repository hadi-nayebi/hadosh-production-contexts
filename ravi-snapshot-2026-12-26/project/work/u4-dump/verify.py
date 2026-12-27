"""U4-DUMP derived numbers, re-derived from dump header + inventory + probe log."""
import json, re
PROJ = '/home/hatch/workspace/projects/section-zero-blender'
h = json.load(open(PROJ + '/unit4-build/dump/v3.json'))
inv = json.load(open(PROJ + '/unit4-build/dump/dump-v3.json'))
probe = json.loads(re.search(r'^PROBE (.*)$', open(PROJ + '/work/u4-dump/probe-compositor.log').read(), re.M).group(1))
mix = [n for n in probe['nodes'] if n['type'] == 'CompositorNodeMixRGB'][0]
print('frames', h['frames'], 'n_frames', h['n_frames'])
print('keys', len(h['keys']), 'channels', len(h['channels']))
print('not_evaluated', len(h['not_evaluated']),
      'all Clear plate', all(n.startswith('Clear plate | ') for n in h['not_evaluated']))
print('unreadable', len(h['unreadable']), sorted(set(v.split('@')[1].split(':')[0] for v in h['unreadable'].values())))
print('sha_before==sha_after', h['sha256_before'] == h['sha256_after'], h['sha256_before'][:12])
print('eval_mode', h['eval_mode'], 'late_keys', h['late_keys'], 'camera', h['camera_key_exact'])
print('inventory objects', len(inv['objects']), 'view_layers', inv['scene']['view_layers'])
print('compositor types', inv['scene']['compositor_nodes']['types'],
      'tree fcurves', inv['scene']['compositor_nodes']['anim']['fcurves'])
print('mix fac_default', mix['fac_default'], 'fac_linked', mix['fac_linked'],
      'tree drivers', probe['tree_anim']['drivers'], 'nla', probe['tree_anim']['nla_tracks'])
print('excluded ViewLayer', probe['view_layers']['ViewLayer']['excluded_or_hidden'])
print('excluded Under the prints', probe['view_layers']['Under the prints']['excluded_or_hidden'])
sdna = json.load(open(PROJ + '/work/u4-dump/sdna-v3-probe.json'))
print('sdna objects', len(sdna['objects']), 'meshes', len(sdna['meshes']),
      'strips', len(sdna['sequencer']['strips']))
