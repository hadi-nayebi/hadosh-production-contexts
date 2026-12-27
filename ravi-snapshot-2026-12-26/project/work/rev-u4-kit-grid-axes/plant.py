"""REV-U4-KIT-GRID-AXES unseen plants (pure, scratch kit copy). PROJ cwd."""
import sys, os, json, importlib
PROJ=os.getcwd(); S=os.path.join(PROJ,'work/rev-u4-kit-grid-axes')
mode=sys.argv[1]
sys.path.insert(0, os.path.join(S,'kitmut'))
import grid_asset as G
assert G.__file__.startswith(S), G.__file__
if mode=='pop':   # exit that never retracts: lines held full then cut at leave (a pop, not a shrink)
    G.Occurrence.axes_reveal_keys=lambda self: G._clean([(self.appear,0.),(self.full,1.),(self.axes['leave']-1,1.),(self.axes['leave'],0.)])
if mode=='half':  # shrink that only retracts half way then pops
    G.Occurrence.axes_reveal_keys=lambda self: G._clean([(self.appear,0.),(self.full,1.),(self.axes['clock0'],G.PRINCIPAL_FULL),(self.axes['leave']-1,G.PRINCIPAL_FULL*.6),(self.axes['leave'],0.)])
sys.path.insert(1, os.path.join(PROJ,'work/u4-kit-grid-axes'))
import ne1_lib as N
sys.path[:]=[x for x in sys.path if os.path.abspath(x)!=os.path.join(PROJ,'kit')]
sys.path.insert(0, os.path.join(S,'kitmut'))
assert N.__file__.startswith(PROJ)
import arrow_layer as AL; assert AL.__file__.startswith(S), AL.__file__
spec=N.apply_fill(N.load_spec(), N.J(N.FILL)); wf,R=N.word_frames()
rows,fails=N.check(spec,wf,R)
for r in rows:
    if r[0][:2] in ('A2','A3','A4'): print(r)
print(mode,'FAILS',len(fails),[f[0][:3] for f in fails])
