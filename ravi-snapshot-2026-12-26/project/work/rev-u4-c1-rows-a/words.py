import sys; sys.path.insert(0,'.')
import rows_a_lib as L
wf=L.word_frames()
for b,v in wf.items():
    print(b, 'start',v['take_start'],'resid',v['residual'])
    print(' '.join('%d:%s'%(f,w) for f,w in v['words']))
