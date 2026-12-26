import sys,os,re,glob
sys.path.insert(0,os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import drift_check as dc, render_policy as rp
res=[]
def chk(c,m): res.append((c,m)); print('OK  ' if c else 'HOLE',m)
# P1 every RENDER POLICY skill line carries the 16:31 step wording
for f in sorted(glob.glob(os.path.expanduser('~/workspace/custom-skills/*/SKILL.md'))):
    for n,l in enumerate(open(f),1):
        if 'RENDER POLICY:' in l and 'SUPERSEDED' not in l[:40]:
            chk('every 3rd' in l and '15 fps' not in l, f'{f.split("/")[-2]}:{n} render-policy line step wording')
# P2 id-less job with render_kind: two identity tests
j={'render_kind':'draft','status':'scheduled'}
chk(dc._is_render_job(j)==rp.is_render(j), f'id-less render_kind job: _is_render_job={dc._is_render_job(j)} is_render={rp.is_render(j)}')
# P3 review job carrying render_kind
r={'id':'REV-DRAFT-U3-C1','type':'review','unit':'U3','status':'scheduled','render_kind':'draft'}
print('INFO review+render_kind admission_role =',dc._admission_role(r))
# P4 prefix asymmetry
for i in ['RENDER-STATE-EVAL','RENDER-SPEED']:
    print('INFO',i,'drift render=',dc._is_render_job({'id':i}),'(focus/wrangler prefix=True)')
print(sum(not c for c,_ in res),'holes of',len(res))
