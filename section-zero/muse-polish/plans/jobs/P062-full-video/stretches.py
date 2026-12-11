import json
rows=json.load(open('final_script.json')); idx={r['id']:i for i,r in enumerate(rows)}
S=[
('P069','B036','B040','Third number: speed axis, speedboat rises, mark stays put, 3D radial map, 2nd photo (shutter)','workshop'),
('P070','B041','B045','Houseboat and cutter: close in size/history/speed, home purpose, moves along each axis','workshop'),
('P071','B046','B050','Fourth number has no room; step inside the computer (CRT push); photographs recalled','workshop→computer'),
('P072','B051','B055','Shared part: tips held, origin pulled back, arrows travel together, boatness average (planted)','space3d'),
('P073','B056','B060','Look back along boatness; workshop limit; many properties, choose a view by purpose','space3d'),
('P074','B061','B065','Purposes; houseboat step copied to origin points toward house; house cluster','space3d'),
('P075','B066','B072','Home local map: floor area, age, material; pull back to shared direction','space3d'),
('P076','B073','B077','Cutter → patrol; sport/transport; kinds inside a category; house map materials','space3d'),
('P077','B078','B082','Concept space: directions for size/age/location/speed; every concept → ball; six branches','space3d'),
('P078','B082a','B082d','Shared steps in LOCAL MAPS (man→woman, brother→sister, king→queen, boat→boats, sail→sailed); thin to boat/houseboat/house (per PLN-P057)','space3d'),
('P079','B083','B086a','Language: English sheet, barco, follow meaning across languages; translation step house→casa','space3d'),
('P080','B086b','B087','Learned from translated text; directions align; text calculator named; token space; can a phrase reach boatness','space3d'),
('P081','B088','B092b','Phrase directions add; definition lands near boatness; dictionaries go in circles; ~12,000 directions','space3d'),
('P082','B093','B094d','Calculator: store → container; ball bursts into tree; categories inside categories; sketch caveat','space3d'),
('P083','B094e','B094j','Boatness ride / ness highway: boat+ness, houseness, phrases, things people make → inventions → newness → quality of being','space3d'),
('P084','B095','B099','Sentences and paragraphs: crossing, purpose, three sentences, prompt is a direction, book in one line','space3d'),
('P085','B102','B107','Borrowing from two directions; same word, changing context; bank by the river (ending)','space3d'),
]
def tc(x): return f"{int(x//60)}:{x%60:04.1f}"
out=[]
for p,a,b,desc,kind in S:
    i,j=idx[a],idx[b]; ids=[rows[k]['id'] for k in range(i,j+1)]
    st=rows[i]['start']; en=rows[j]['start']+rows[j]['dur']
    out.append(dict(job=p,first=a,last=b,ids=ids,n=len(ids),start=st,end=en,len=round(en-st,1),desc=desc,kind=kind))
    print(p,a,b,len(ids),tc(st),tc(en),round(en-st,1),kind)
json.dump(out,open('stretches.json','w'),indent=1)
