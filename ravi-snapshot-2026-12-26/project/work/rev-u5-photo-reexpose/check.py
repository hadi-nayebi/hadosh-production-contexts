import json,hashlib,sys
sys.path.insert(0,'kit'); import photo_apply as pa
m=json.load(open('work/u5-photo-reexpose/manifest-B040.json')); r=json.load(open('draft/u4/c01/retime.json'))
cov=dict(m['capture_derivation']['blade_coverage'])
print('capture',m['capture_frame'],'cov697',cov[697],'cov698',cov[698])
print('retime source sha match', r['source_sha256']==m['blend_sha256'])
shift=sum(d for f,d in r['pauses'] if f<m['capture_frame']); print('retimed frame',m['capture_frame']+shift,'manifest',m['capture_frame_retimed_1950'])
sp=json.load(open('unit5-build/spec/photo.json'))['prints']
for p in sp:
    try: pa.validate_spec(p); print('raw entry valid', p['name'])
    except Exception as e: print('raw entry REFUSED', p.get('name'), '->', e)
    q={k:v for k,v in p.items() if k not in ('name','gen_frames')}; pa.validate_spec(q); print('stripped entry valid', p['name'])
u3=json.load(open('work/u3-photo-reexpose/manifest.json')); img=sp[0]['images']['final']
h=hashlib.sha256(open('work/u3-photo-reexpose/'+img,'rb').read()).hexdigest()
print('photo01 image',img,'exists, sha12',h[:12], 'capture', u3.get('capture_frame'))
