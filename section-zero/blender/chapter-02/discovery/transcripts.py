"""Turn actual speech cues into the continuous recording scripts. Reject leaked instructions."""
import csv,json,re
from pathlib import Path
def plain(text):return re.findall(r'[a-z0-9]+',text.lower().replace('’',"'"))
def script(k):
 p=Path('r3')
 t=list(csv.DictReader((p/f'sound/cues-{k}.csv').open()))
 starts=[0,1,3,5,8,11,15,19,23,25,28,30,34,37,40,43,46,48,49,51,52,55,56,57,59,60,63,65]
 starts+=([67,68,69,70,71,73,74,76,77,79,80,82,84,86,87] if k=='A' else [66,67,68,69,70,72,73,75,76,78,79,81,83,85,86])
 assert starts[-1]==len(t)
 ps=[]
 for i,j in zip(starts,starts[1:]):
  s=' '.join(r['text'] for r in t[i:j] if r['kind']=='speech')
  s=s.replace("'",'’').replace('houses: one direction','houses. One direction').replace('word cabin','word “cabin”').replace('When I said cabin,','When I said “cabin,”').replace('I’d give cabin a nine.', 'I’d give “cabin” a nine.').replace('This time, we start with the direction. House.', 'This time, we start with the direction. House.').replace('water under a boat, and','water under a boat and')
  if s:ps.append(s)
 out='\n\n'.join(ps)+'\n'
 assert plain(out)==plain(' '.join(r['text'] for r in t if r['kind']=='speech'))
 assert not re.search(r'\[|\]|\b(camera|zoom|fade|render|shot|cut to|score\]|caption|pan to)\b',out.lower())
 (p/f'Reading-{k}.txt').write_text(out)
 print(k,len(ps),len(out.split()),'words')
for k in 'AB':script(k)
