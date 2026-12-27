import csv, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit as A
PROJ=A.PROJ
tr=A.parse_transcript(f"{A.GUIDE}/Transcript.md")
for s in sorted(set(x for x,_ in tr)):
    print("transcript section",s,"beats",sorted(b for ss,b in tr if ss==s))
cues=list(csv.DictReader(open(os.path.join(PROJ,A.GUIDE,"Cues.csv"),encoding="utf-8-sig")))
words=list(csv.DictReader(open(os.path.join(PROJ,A.GUIDE,"Words.csv"),encoding="utf-8-sig")))
for u in (3,4):
    c=[r["Cue"] for r in cues if int(r["Unit"])==u]
    w=sorted(set(r["Cue"] for r in words if int(r["Unit"])==u))
    print(f"unit{u} cues {len(c)} {c} words-cues {len(w)} {w} cues-minus-words {sorted(set(c)-set(w))} words-minus-cues {sorted(set(w)-set(c))}")
    # per-cue word counts cues-text vs alignment
    from collections import Counter
    wc=Counter(r["Cue"] for r in words if int(r["Unit"])==u)
    print(f"unit{u} wordcount mismatches",[(r["Cue"],len(A.norm(r["Words"])),wc[r["Cue"]]) for r in cues if int(r["Unit"])==u and len(A.norm(r["Words"]))!=wc[r["Cue"]]])
# term variants outside TERMS in full transcript
alltxt=" ".join(tr.values()).lower()
variants=["axes","z-axis","z axes","cutters","purposes","grids","houseboats","speedboats","galleons","vessels","photographs","pictures","patterns","patrol","coasts","rooms","homes","trays","arrows","directions","numbers","thirds","fourths"]
print("variant counts",{v:len(re.findall(r'\b'+re.escape(v)+r'\b',alltxt)) for v in variants})
print("count_outside",sum(len(re.findall(r'\b'+re.escape(v)+r'\b',alltxt)) for v in variants))
# beat-id spellings in sources outside B### / B###.#
ids=set(b for _,b in tr)|set(r["Cue"] for r in cues)|set(r["Cue"] for r in words)
print("beat ids",sorted(ids))
print("ids outside Bddd(.d)?",sorted(i for i in ids if not re.fullmatch(r"B\d{3}(\.\d)?",i)))
# inventory fragments spanning beat boundary?
inv=list(csv.DictReader(open(os.path.join(PROJ,"unit4-inventory/unit4-inventory.csv"))))
t4={b:t for (s,b),t in tr.items() if s==4}
perbeat=[" "+" ".join(A.norm(t4[b]))+" " for b in A.EXPECTED]
frag=[r for r in inv if r["Words spoken"].strip()]
span=[r["ID"] for r in frag if not any(" "+" ".join(A.norm(r["Words spoken"]))+" " in p for p in perbeat)]
print("inventory fragments",len(frag),"not within single beat",span)
# GEN-INPUTS duplicate segment
d=json.load(open(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json")))
t=[j for j in d["jobs"] if j["id"]=="U4-GEN-INPUTS"][0]["task"]
print("GEN-INPUTS transcript segment occurrences",t.count("Consumer requirement from U4-TRANSCRIPT-WORDING-AUDIT"))
# unseen plants through judge/judge_set
base=A.norm("We need a third number")
print("plant empty-energies",A.judge("B036",base,base,base,[]))
print("plant short-energies-silent-tail",A.judge("B036",base,base,base,[0.1]))
print("plant empty-texts",A.judge("B036",[],[],[],[]))
print("plant unit-float",A.classify("B036",4.0),"unit-str",A.classify("B036","4"),"padded-id",A.classify(" B036",4),"B36",A.classify("B36",4),"B0036",A.classify("B0036",4))
print("plant inf-energy",A.judge("B036",base,base,base,[float('inf')]*5))
print("plant bool-energy",A.judge("B036",base,base,base,[True]*5))
