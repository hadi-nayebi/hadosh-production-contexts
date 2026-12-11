import json,os
W=os.path.expanduser('~/workspace/section-zero/polish/pipeline/wt/system/scenes/')
I=os.path.expanduser('~/workspace/section-zero/assets-intake/')
O=json.load(open(os.path.expanduser('~/workspace/section-zero/polish/plans/jobs/J0057-wording-context/order.json')))
D={b['id']:b for b in O}
import importlib.util
sp=importlib.util.spec_from_file_location('ch',os.path.expanduser('~/workspace/section-zero/polish/plans/jobs/J0057-wording-context/changes.py'));ch=importlib.util.module_from_spec(sp);sp.loader.exec_module(ch);CH=ch.CH
for k,v in CH.items():
    if k in D and v.get('kind') in ('changed','new','trimmed') and v.get('new'): D[k]['new']=v['new']; D[k]['kind']=v['kind']
txt=lambda b:(D[b]['new'] or D[b]['old'])
OVR={'B082a':"Some steps work all across the ball. Among people, the step from man to woman also takes brother to sister, and even king to queen.",'B082b':"Other steps do the same: among things people make, boat to boats; among things people do, sail to sailed.",'B082c':"Each step is one direction, shared by many pairs of words, all over the ball.",'B007':"Starting with what you already know about words and numbers, you can discover some of the reasoning behind the language model that researchers at Google built.",
     'B099':"In one line, the book is about somebody finding the way home. Each sentence adds a direction, and together they carry the whole journey."}
scene={'B001':'assets/opening/assets/voice-01.wav','B002':'assets/opening/assets/voice-02.wav','B003':'assets/opening/assets/voice-03.wav','B004':'assets/opening/assets/voice-04.wav','B005':'assets/opening/assets/voice-05.wav','B006':'assets/voice/lines/B006_find-the-next-move.wav','B008':'assets/opening/assets/voice-08.wav','B009':'assets/opening/assets/one-number/voice-09.wav','B010':'assets/opening/review-source/voice-10-revised.wav','B011':'assets/opening/review-source/voice-11-revised.wav','B012':'assets/opening/assets/numbers-only/voice-12.wav'}
intake={'B036':'flower/voice-level.wav','B039':'flower/38.wav','B040':'workshop/voice/snapshot.wav','B041':'flower/39-search.wav','B042':'flower/39-pair.wav','B043':'workshop/voice/cutter.wav','B044':'workshop/voice/home.wav','B045':'workshop/voice/moves.wav','B046':'workshop/voice/fourth.wav','B047':'workshop/voice/perpendicular.wav','B048':'workshop/voice/entry.wav','B049':'review/voice/49.wav','B050':'computer/voice46.wav','B051':'review/voice/51.wav','B052':'review/voice/52.wav','B053':'five/five/assets/053.wav','B054':'computer/voice49a.wav','B055':'computer/voice50.wav','B056':'computer/voice51.wav','B057':'computer/voice52.wav','B058':'computer/voice53.wav','B059':'computer/voice53a.wav','B060':'computer/voice54.wav','B061':'computer/voice54a.wav','B062':'review/voice/62.wav','B063':'computer/voice56.wav','B064':'grounded/takes/voice57.wav','B065':'computer/voice58.wav','B066':'computer/voice59.wav','B067':'computer/voice60.wav','B068':'comment/cont-takes/68.wav','B071':'computer/voice63.wav','B072':'computer/voice63a.wav','B073':'grounded/takes/voice64.wav','B074':'grounded/takes/voice65.wav','B075':'computer/voice65a.wav','B076':'computer/voice66.wav','B077':'computer/voice66a.wav','B078':'computer/voice67.wav','B079':'selected_dry_079/selected_dry_079.wav','B080':'grounded/takes/voice167.wav','B081':'grounded/takes/voice68.wav','B082':'computer/voice69.wav','B083':'review/voice/83.wav','B084':'review/voice/84.wav','B085':'review/voice/85.wav','B086':'review/voice/86.wav','B087':'comment/cont-takes/87.wav','B088':'comment/cont-takes/88.wav','B089':'comment/cont-takes/89.wav','B092':'five/five/assets/092.wav','B093':'grounded/takes/voice80.wav','B094':'grounded/takes/voice81.wav','B095':'grounded/takes/voice82.wav','B096':'grounded/takes/voice83.wav','B097':'grounded/takes/voice84.wav','B099':'grounded/takes/voice86.wav','B102':'continuity/rel/assets/wood.wav','B105':'grounded/takes/voice91.wav','B106':'grounded/takes/voice92.wav','B107':'grounded/takes/voice93.wav'}
CD=W+'assets/opening/workshop-mix-source/voicework/clean-dialogue.wav'
L=[]
def add(id,file,text,clone=None,seg=None,why=''):
    L.append(dict(id=id,file=file,text=text,clone=clone,clone_seg=seg,mode='match' if clone else 'pace',why=why))
skip={'B013','B014','B015','B016','B017','B018','B019','B020','B021','B022','B023','B024','B025','B026','B027','B028','B029','B030','B031'}
for b in O:
    i=b['id']
    if b['kind'] in ('removed','archived') or i in skip: continue
    t=OVR.get(i,txt(i))
    if i in scene: add(i,os.path.basename(scene[i]),t,W+scene[i]); continue
    if i=='B007': add(i,'B007_voice_language-model.wav',t,None,why='no clean take of ticked wording (m-muse-012 pending)'); continue
    if i=='B032':
        s=["The canoe and kayak pointed almost the same way.","Their direction gave us a clue to their meaning.","Now look at the canoe and the hovercraft.","Their arrows point almost opposite ways.","Yet both are boats."]
        for k,x in enumerate(s,1):
            f=f'B032-0{k}_voice.wav'
            if k in (1,2): add(f'B032-0{k}',f,x,None,why='clone too fast, re-take pending (m-muse-011)')
            else: add(f'B032-0{k}',f,x,W+'assets/voice/lines/'+f)
        continue
    if i=='B033':
        add('B033-01','B033-01_voice.wav','Keep that picture for later.',None,why='clone too fast, re-take pending (m-muse-011)')
        add('B033-02','B033-02_voice.wav','Now, back to the tray.',W+'assets/voice/lines/B033-02_voice.wav')
        add('B033b','B033b_back-to-the-tray.wav','Can you spot another pair whose arrows point in similar directions?',W+'assets/voice/lines/B033b_back-to-the-tray.wav'); continue
    if i=='B034': add(i,'B034_houseboat-and-speedboat.wav',t,W+'assets/voice/lines/B034_houseboat-and-speedboat.wav'); continue
    if i=='B035': add(i,'B035_slide-the-speedboat.wav',t,W+'assets/voice/lines/B035_slide-the-speedboat.wav'); continue
    if i=='B037': add(i,'B037_voice.wav',t,CD,[229.53,236.4]); continue
    if i=='B038': add(i,'B038_voice.wav',t,CD,[236.4,245.6]); continue
    same = b['kind'] in ('same','tight','recorded') and i not in OVR
    if same and i in intake: add(i,f'{i}_voice.wav',t,I+intake[i]); continue
    add(i,f'{i}_voice.wav',t,None,why=b['kind']+(' (trimmed: clone has extra sentence)' if b['kind']=='trimmed' else ''))
for r in L:
    if r['clone'] and not os.path.exists(r['clone']): print('MISSING',r['id'],r['clone'])
json.dump(L,open('lines.json','w'),indent=1)
print(len(L),'lines;',sum(r['mode']=='match' for r in L),'match;',sum(r['mode']=='pace' for r in L),'pace')
