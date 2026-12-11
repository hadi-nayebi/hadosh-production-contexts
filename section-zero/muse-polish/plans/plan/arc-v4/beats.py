# Arc v4 beat map (+P034 boatness arc, J0043: b094e-094j merged; B055 reword outside this range, same length), B078-B107 (P033 / J0037). Data only; prints tables. Durations are TARGETS until takes are measured.
import json,sys
TODAY={'B078':6.67,'B079':7.1,'B080':8.6,'B081':7.47,'B082':6.37,'B083':7.0,'B084':6.67,'B085':7.33,'B086':5.93,'B087':7.67,'B088':6.8,'B089':7.2,'B090':9.5,'B091':8.3,'B092':7.8,'B093':9.03,'B094':7.7,'B095':7.73,'B096':7.6,'B097':9.3,'B098':8.7,'B099':8.93,'B100':8.17,'B101':8.2,'B102':8.77,'B103':8.77,'B104':8.7,'B105':7.53,'B106':7.4,'B107':8.4}
# status: keep = existing take, same timing · tighten = existing take, gaps tightened (speech never cut) · cut2 = existing take, 2nd sentence removed by JSON clip instance · reword = new take · new = new beat + new take
S=[
('b078-082','From the familiar graph to the sphere',[
 ('B078','keep',6.67,None),('B079','keep',7.1,None),
 ('B079a','new',6.0,"Now add every concept we know. Keep only where each arrow points: the tips cover a ball."),
 ('B080','tighten',7.5,None),('B081','tighten',6.5,None),('B082','tighten',5.5,None)]),
('b082a-082d','Directions across the sphere, then thin it out',[
 ('B082a','new',7.0,"Some directions run right across the ball. The step from man to woman also takes brother to sister, and even king to queen."),
 ('B082b','new',4.5,"Others do too: one boat to many boats, sail to sailed."),
 ('B082c','new',3.5,"Each step is one direction, shared by many words."),
 ('B082d','new',7.0,"Let's thin it out. Hundreds of thousands of arrows, then just a handful: boat, houseboat, house.")]),
('b083-086','Same idea, another language',[
 ('B083','keep',7.0,None),('B084','keep',6.67,None),('B085','keep',7.33,None),('B086','cut2',4.6,None)]),
('b086a-086d','Text calculator = translation',[
 ('B086a','new',6.0,"That step is a translation. Take the same step from house, and you land on casa."),
 ('B086b','new',6.5,"How does a model learn steps like this? Its training text holds millions of translated sentences."),
 ('B086c','new',5.5,"Directions are so alike across languages that each translated pair helps line up many at once."),
 ('B086d','new',5.0,"Keep the meaning, change the language. That's a text calculator, and translation is its first job.")]),
('b086e-092','Token space: same meaning, same direction',[
 ('B086e','new',6.0,"Back in concept space. A model reads pieces of text called tokens, so let's call this token space."),
 ('B087','tighten',6.0,None),('B088','tighten',5.5,None),('B089','tighten',5.0,None),('B092','keep',7.8,None)]),
('b092a-094','Circles and one changed word',[
 ('B092a','new',7.0,"Dictionaries go in circles. Every word is explained with other words, and each explanation should point where its word points."),
 ('B092b','new',6.0,"Different words, same meaning: in about twelve thousand directions, they point nearly the same way."),
 ('B093','keep',9.03,None),
 ('B094','reword',6.0,"That's the calculator again. Change what goes in, and the direction that comes out changes.")]),
('b094a-094d','The sphere bursts into a tree',[
 ('B094a','new',5.0,"Back to our ball. This time, give every arrow its length back, and it bursts open."),
 ('B094b','new',6.0,"Some directions hold whole categories of finer directions inside them, and their tips lead on to others."),
 ('B094c','new',4.5,"The deeper you go into a category, the more directions there are."),
 ('B094d','new',5.0,"It's a sketch: each category gets its own starting point. A real model uses one.")]),
('b094e-094j','Boatness, a possible word (P034: merged ness highway + phrase chain)',[
 ('B094e','new',6.0,"Remember boatness? A rare word. But boat is a token, ness is a token, and their directions simply add."),
 ('B094f','new',5.0,"Take boat away, and the ness step is left. Move that step to house: houseness."),
 ('B094g','new',6.0,"In plain words: what makes a boat a boat, or a house a house. Each phrase points the same way."),
 ('B094h','new',6.0,"The roads join: things people make. Sort them by how new the idea is, and they lean toward inventions."),
 ('B094i','new',6.0,"An invention is something new. One word carries it, new, and new plus ness is a real word."),
 ('B094j','new',6.5,"Small and quick join too. Every ness points one far way: the quality of being. That's where boatness pointed all along.")]),
('b095-097a','Sentences and paragraphs',[
 ('B095','tighten',7.0,None),('B096','keep',7.6,None),('B097','tighten',8.5,None),
 ('B097a','new',8.0,"Tell the same story with different sentences, and it lands in the same place. Even what you type to a model, your prompt, becomes a direction.")]),
('b099-107','Borrow and context',[
 ('B099','reword',6.0,"Across three journeys, somebody finds the way home. That's what the book is about."),
 ('B102','tighten',8.0,None),
 ('B105','reword',6.0,"Hear the same word twice. If the words around it change, could its direction change too?"),
 ('B106','tighten',6.5,None),('B107','keep',8.4,None)]),
]
RETIRED={'B094k':'P034: merged into b094e-094j (technology stop dropped)','B094l':'P034: generalization said at B094g','B090':'tokens split moves into B094e (ness highway)','B091':'superseded by the ness highway B094e–h','B098':'chapter dropped (Hadi 00:33 yes #3)','B100':'cut (yes #3); the tree shows the original map','B101':'cut (yes #3)','B103':'cut (yes #3); \"3 of many\" said at B094i','B104':'cut (yes #3); 12,288 moves to B092b'}
WPS=3.6
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'md'
    tot=0;today=sum(TODAY.values())
    if mode=='md':
        print('| Stretch (talking point) | Beat | Status | Today s | Target s | Speech s @3.6 w/s (new lines) |'); print('|---|---|---|---|---|---|')
        for sid,tp,bs in S:
            st=0
            for b,s,t,l in bs:
                sp=f"{len(l.split())/WPS:.1f}" if l else ''
                print(f"| {sid} · {tp} | {b} | {s} | {TODAY.get(b,0):.2f} | {t:.2f} | {sp} |"); st+=t
            print(f"| **{sid} subtotal** | {len(bs)} beats | | {sum(TODAY.get(b,0) for b,*_ in bs):.2f} | **{st:.2f}** | |"); tot+=st
        for b,why in RETIRED.items(): print(f"| retired | {b} | retired: {why} | {TODAY.get(b,0):.2f} | 0 | |")
        print(f"| **Total B078–B107** | | | **{today:.2f}** | **{tot:.2f}** | Δ **{tot-today:+.2f}** |")
        for sid,tp,bs in S:
            for b,s,t,l in bs:
                if l and len(l.split())/WPS>t-0.5: print(f"WARN {b} speech {len(l.split())/WPS:.1f}s vs target {t}",file=sys.stderr)
    elif mode=='voice':
        n=0
        for sid,tp,bs in S:
            for b,s,t,l in bs:
                if l: n+=1; print(f"| {n} | {b} | {s} | {l} | {t:.1f} | {len(l.split())} |")
    elif mode=='config':
        print(json.dumps([{'id':sid,'from':bs[0][0],'to':bs[-1][0],'talking_point':tp} for sid,tp,bs in S],indent=1))
