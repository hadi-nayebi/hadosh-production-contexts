import sys; sys.path.insert(0,'kit'); sys.path.insert(0,'unit5-ravi-v2/project')
import origin_grid as og
from mathutils import Vector
O=Vector((0,0,0)); AX=(Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))); L=1.0; r={}
def ref(**k):
    try: og.Spec(O,AX,L,**k); return False
    except ValueError: return True
r['quiet']=ref(appear=10,pulse_word=50,leave=160,quiet=[(52,70)])
r['long_ok']=not ref(appear=10,pulse_word=50,leave=600)
r['late']=ref(appear=60,pulse_word=50,leave=160)
r['word']=ref(appear=10,pulse_word=50,leave=160,words=[(110,125)])
r['ok']=not ref(appear=10,pulse_word=50,leave=160)
r['nopulse_ok']=not ref(appear=10,pulse_word=None,leave=160)
r['multi_ok']=not ref(appear=10,pulse_word=None,pulses=[40,90],leave=200)
r['short_notes']=bool(og.Spec(O,AX,L,appear=10,pulse_word=50,leave=95).notes)
print('GCHECK',r,'ALL',all(r.values()))
