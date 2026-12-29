from pathlib import Path
src=Path('src/filmwork');p=src/'cue_motion07.py';s=p.read_text()
s=s[:s.index("  path0=curve(head,'scale'")]+s[s.index("  marks=[]"):]
s=s.replace("path0.evaluate(f)*m**(-.25 if i!=2 else .78)", "m**(-.25 if i!=2 else .80)").replace("keys(head,'scale',i,keep+marks","keys(head,'delta_scale',i,marks").replace(" retarget_profile(k,head)\n brighten(k,head)", " if k not in ('house','boat'):\n  retarget_profile(k,head)\n  brighten(k,head)")
if '# Guide pair' not in s:s+="""
# Guide pair for 'What if we choose axes ...?' A pair of light dashed lines
# rotates into the gaps between the four families while the new choices settle.
axes=empty('Axes | comparing concepts',base,'09 • Families')
axes.rotation_mode='QUATERNION'
vec(axes,'rotation_quaternion',[(F(ts(u)),stand@rot('Z',w))for u,w in [(80.30,-20),(80.88,-17),(83.58,0),(85.20,0)]])
for q0 in (0,90,180,270):
 d=rot('Z',q0)@V((1,0,0))
 for j in range(12):
  z=.11+j*.068
  handle=filament('Comparison | %03d | %02d'%(q0,j),[d*R*z,d*R*(z+.037)],mix(ink,milk,.58),.0035,'09 • Families')
  handle.parent=axes
  a=80.43+.043*j
  fade(handle,Q6([(a,0),(a+.32,.35),(83.42,.27),(84.45-.02*j,0)]))
"""
p.write_text(s)
p=Path('direct.py');s=p.read_text()
s=s.replace('save(orbit,k)',"k['word_times']=dict(size=72.95,age=73.38,speed=73.86,water=78.48,glass=79.37)\nsave(orbit,k)")
s=s.replace("s=read('framecheck07.py')",'''s=read('build07.py').replace('R8-candidate','R9').replace("exec((P/'concepts07.py').read_text())", "recall.update(orbitdata['word_times'])\\nexec((P/'concepts07.py').read_text())")
write('build07.py',s)
s=read('framecheck07.py')''')
s=s.replace('s=s.replace(\'growth\',\'growth\').replace("if k in recall else a", "if k in recall else a")', '''s=s.replace("recall[k]-.10 if k in recall", "recall[k]-.23 if k in recall")''')
p.write_text(s)
