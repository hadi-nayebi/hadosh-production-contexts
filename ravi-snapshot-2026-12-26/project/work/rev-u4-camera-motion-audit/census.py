import json, re, sys
sys.path.insert(0, 'work/u4-camera-motion-audit')
import audit
meta = json.load(open('unit4-build/dump/v3.json'))
pat = re.compile(r'\bcam\b|gimbal|steadicam|\brig\b', re.I)
outside = [n for n in meta['keys'] if pat.search(n)
           and audit.classify(n, meta['types'][n]) == 'other']
print('synonym census word-cam/gimbal/steadicam/word-rig outside near-miss count_outside', len(outside), outside)
ch_out = [c for c in meta['channels']
          if re.search(r'lens|focal|sensor|shift|clip', c, re.I)
          and not c.startswith('camera|')]
print('channel census lens/focal/sensor/shift/clip outside camera| count_outside', len(ch_out), ch_out)
print('camera type keys', [n for n in meta['keys'] if meta['types'][n] == 'CAMERA'], 'camera_key', meta['camera_key'])
