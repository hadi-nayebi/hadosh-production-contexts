"""Derive the Unit 8 edit guide from the measured dialogue and the approved scenes."""
import csv, json, pathlib, textwrap
P=pathlib.Path(__file__).resolve().parent
d=P/'filmwork/unit8-build/spec'
timing=json.loads((d/'timing.json').read_text())
render=json.loads((d/'render.json').read_text())
approved=json.loads((P/'approved.json').read_text())
def code(t,sep='.'):
 t=round(t*1000)
 return f'{t//3600000:02}:{t//60000%60:02}:{t//1000%60:02}{sep}{t%1000:03}'
def assemble():
 cues=timing['cues'];out=P/'guide';out.mkdir(exist_ok=True)
 notes=[
 ("3", "13 registered bearings, 11 inherited names and swarms of new directions","Carry the eleven names forward. Water and glass complete the thirteen, then new words appear in stages as the sphere fills.","reveal08.inherit, sphere08.shell"),
 ("4", "Uniform reach and lit tips","Widen. Keep rotating examples readable until the tips define the sphere, then clear the names before the memory.","sphere08.density"),
 ("5–6", "One number, then two, then three","Reveal [6], [6, 2] and [6, 2, 4] in the original speedboat cards. Follow the moving sample to 12,288, then give three illustrated coordinates their own axes.","memories08.make, reveal08.number_lines"),
 ("7", "Cone heads to points","Back up to show the shell. Let the three axes withdraw completely before the arrowheads resolve into surface points.","sphere08.stars, reveal08.number_lines"),
 ("7–8", "A point and its path to the common origin","Trace the pale point backward through two small maps. Light the common origin before the curve reaches it, hold, then return to the surface.","interior08.make"),
 ("8–9", "Tilt toward the horizon","Descend into a grazing view. Keep the same arrow tips dimly visible as contour ink and type settle onto the sphere.","view08.path, sphere08.surface"),
 ("9", "Settlement and person neighborhoods","Read along the bending bands as they pass. Keep the surface smooth.","cartography08._labels"),
 ("10–11", "man → woman, brother → sister, king → queen","Lift from the printed word. Let eight bearings bend out from its own grid. Only the two named words receive labels.","lessons08.flower"),
 ("11–12", "Three pink steps, then gender","Rise and reframe all three. Let the names clear and give their shared direction room.","lessons08.comparisons"),
 ("12–13", "boat → boats, house → houses, then plurality","Let the boat comparison settle before house opens. Let the two matching steps register before naming plurality.","lessons08.flower, lessons08.comparisons"),
 ("13", "Return to the full sphere","Back away until the whole sphere fits. Leave its thirteen original tips lit while the other lights subside.","sphere08.stars, reveal08.inherit"),
 ("14", "Apparent origin","Trace the thirteen tips back to the hub. Reveal a horizontal grid and hold the local map through the boat reminder.","reveal08.inherit"),
 ("15–16", "True origin and live magnifier","Spend 7.54 seconds turning from the local origin to the side view. Magnify the spread for two seconds from the same live frame. Establish the distant origin before the gold arrow.","reveal08.inherit, reveal08.magnifier"),
 ("16", "What the words share","Recall boatness, then relight the original boat, house and sport arrows in spoken order. Start the gold arrow as the question opens.","reveal08.inherit, reveal08.languages"),
 ("16", "Gold mean","Allow the gold arrow to reach the average of the thirteen tips before naming the shared direction.","reveal08.languages"),
 ("17", "English at the common language origin","Name English at the gold tip. Hold the grid and camera steady. The boat stays in place for B083.","reveal08.languages, continuity.py")]
 assert len(notes)==len(cues)==len(approved['cues'])
 marks=render['markers'];ends=[x[1]-1 for x in marks[1:]]+[render['frame_end']]
 text=['# Direction · The concept sphere','','Unit 8 · Standalone · 30 fps · 48 kHz stereo','', 'The first frame contains the lead-in. Each cue below uses its measured local time. The ranges include the pause before the next cue.','']
 subs=[];words=[];rows=[]
 for i,(c,a,(k,start),end,note) in enumerate(zip(cues,approved['cues'],marks,ends,notes,strict=True)):
  assert k==c['id']==a['id'] and a['text']==c['text']
  assert round(c['start']*30)+1==start
  page,subject,action,control=note
  msg=c['text'] or f'Picture and score · {c["end"]-c["start"]:.2f} seconds'
  text+=['## '+k+' · '+code(c['start'])[3:]+' · '+subject,'',msg,'',action,'',f'Frames {start}–{end} · Storyboard {page} · `{control}`','']
  rows.append([k,start,end,end-start+1,c['start'],c['end'],page,c['text'] or '',subject,action,control])
  ws=c['words']
  for w in ws:
   words.append([k,w['word'],w['start'],w['end'],round(w['start']*30)+1,round(w['start']*30)+1-start])
  if not c['text']:continue
  assert ' '.join(w['word'] for w in ws)==c['text']
  # Breaks use phrases already present in the approved words.
  ends_at={
   'B079.1':['know,'],'B079.2':['ball.'],
   'B079.3':['number?','three.','GPT-3','numbers','word.','line,'],
   'B079.4':['point,'],'B079.5':['path','dimensions.','surface,','begins,','maps'],
   'B079.6':['looking,','later.'],'B080.1':['woman.','sister.'],
   'B082.1':['step.'],'B082.2':['too.','boats,','houses:'],
   'B082.5':['concepts.'],'B082.6':['boats,','away,'],'B082.6a':['boatness.','sport'],'B082.8':['English.']}.get(k,[])
  parts=[];tmp=[]
  for w in ws:
   tmp.append(w)
   if ends_at and w['word']==ends_at[0]:
    parts.append(tmp);tmp=[];ends_at.pop(0)
  if tmp:parts.append(tmp)
  assert not ends_at,(k,ends_at)
  for j,bit in enumerate(parts):
   t0=bit[0]['start']
   t1=parts[j+1][0]['start'] if j+1<len(parts) else min(c['end']+.16,end/30)
   line=' '.join(x['word'] for x in bit)
   body=line
   if len(line)>38:
    cut=min((j for j,x in enumerate(line) if x==' ' and j<=39 and len(line)-j<=40),key=lambda j:abs(j-len(line)*.5)-(6 if line[j-1]==',' else 0))
    body=line[:cut]+'\n'+line[cut+1:]
   subs.append(f'{len(subs)+1}\n{code(t0,",")} --> {code(t1,",")}\n{body}\n')
 (out/'Transcript.md').write_text('\n'.join(text)+'\n')
 (out/'Direction-Unit-08-R7.srt').write_text('\n'.join(subs)+'\n')
 for f,fields,r in [('Cues','cue first_frame last_frame frames start_sec stop_sec board_page narration subject camera_and_action control',rows),('Words','cue word start_sec end_sec frame cue_offset',words)]:
  with (out/(f+'.csv')).open('w',newline='') as h:
   wr=csv.writer(h);wr.writerow(fields.split());wr.writerows(r)
 print('Written',len(rows),'cues,',len(words),'words,',len(subs),'subtitles')
if __name__=='__main__':assemble()

