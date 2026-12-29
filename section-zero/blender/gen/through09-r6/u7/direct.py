from pathlib import Path
from zipfile import ZipFile
import json,glob
sc=Path('src/filmwork');z=ZipFile(glob.glob('input/*/*.zip')[0])
def read(name):return z.read('Direction-Unit-07-R8-Blender/filmwork/'+name).decode()
def write(name,data):(sc/name).write_text(data)
def save(name,data):write(name,json.dumps(data,indent=2,ensure_ascii=False)+'\n')
orbit='unit7-build/spec/orbit.json'
k=json.loads(read(orbit))
for name,a,b in [('nature',83.64,85.24),('make',86.97,88.64),('describe',90.25,91.79),('do',93.4,95.45)]:
 k['families'][name].update(start=a,settle=b)
k['word_times']=dict(size=72.95,age=73.38,speed=73.86,water=78.48,glass=79.37)
save(orbit,k)
revision='unit7-build/spec/revision.json'
r=json.loads(read(revision))
r['cut']='Unit 7 R9 • Measurement to concept'
r['intake']='R8 • held through frame 1,810, persistent camera and Unit 8 exit'
r['asterisk']='Directional pulses come from the cone and its existing shaft. Only the common origin, scale guides, and transient home cues carry light markers.'
save(revision,r)
for p in ['audit07.py','storycheck07.py','reverse07.py','portability07.py','build07.py','lesson07.py','test_continuity07.py','test_edit07.py']:
 s=read(p)
 if 'R8-candidate' in s:write(p,s.replace('R8-candidate','R9'))
s=read('build07.py').replace('R8-candidate','R9').replace("exec((P/'concepts07.py').read_text())", "recall.update(orbitdata['word_times'])\nexec((P/'concepts07.py').read_text())")
write('build07.py',s)
s=read('framecheck07.py').replace("'build07.py','concepts07.py'","'build07.py','cue_motion07.py','families07.py','concepts07.py'")
write('framecheck07.py',s)
s=read('concepts07.py')
s=s[:s.index('def focuslight')]+'''def focuslight(tip,k,a,b=.94):
 # Drive the material of the actual arrow, independent of its angle to camera.
 focus_marks.setdefault(k,[]).append((a-.24,a+.05,a+b))
focus_marks={}
'''+s[s.index('# Alias the inherited'):]
s=s[:s.index(' # Local step')]+''' # The travelling bearing brightens once. Its moving tip remains a single cone.
 focus_marks.setdefault(k,[]).append((a,a+.30,b))
 focuslight(main[k],k,b)
'''+s[s.index('for k,(a,b)in K'): ]
s=s.replace("recall[k]-.10 if k in recall", "recall[k]-.23 if k in recall")
s=s.replace("('size',71.54),('age',72.13),('speed',72.81),('water',76.42),('glass',78.26)","('size',72.81),('age',73.14),('speed',73.60),('water',78.04),('glass',79.15)")
s=s.replace("tag(name,dx,dy,a,ts(75.94)","tag(name,dx,dy,a,ts(76.0)").replace("ts(75.94),0","ts(76.00),0")
s=s.replace("exec((P/'families07.py').read_text())","exec((P/'families07.py').read_text())\nexec((P/'cue_motion07.py').read_text())")
write('concepts07.py',s)
s=read('families07.py').replace('Four families in A5 narration order','Four relationships on the revised performance clock')
s=s.replace("('size',60,0,72.20,76.28),('age',62,11,72.76,76.26),('speed',2,40,73.35,76.31)","('size',60,0,73.42,78.06),('age',62,11,73.84,78.05),('speed',2,40,74.36,78.06)").replace("('water',-86,-4,77.04,80.72),('glass',63,-12,78.94,80.75)","('water',-86,-4,78.75,82.29),('glass',63,-12,79.83,82.37)")
s=s.replace("ts(97.95),1","ts(97.06),1")
s=s.replace(" dot('Rising point %02d'%i,p,spot,[(startat,.002),(startat+.32,.019),(finish-.23,.016),(finish,.004)],[(startat,0),(startat+.28,amp),(finish-.25,amp*.85),(finish,0)])"," # Growing lines signal the expansion. Preserve the 28 thin bare rays for Unit 8.")
write('families07.py',s)
