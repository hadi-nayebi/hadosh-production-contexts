import csv, importlib.util
spec=importlib.util.spec_from_file_location("audit","work/u4-pause-retime-audit/audit.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
rows=list(csv.DictReader(open("work/u4-pause-retime-audit/pauses.csv")))
claimed={"sentence","idea","rhetorical","phrase"}
outside=[r for r in rows if r["kind"] not in claimed]
print("rows",len(rows),"kinds",sorted({r["kind"] for r in rows}))
print("count_outside",len(outside))
# intra classification vs beat punctuation (live census of the classifier)
for bid,text,chunk in m.BEATS:
    intra=[r for r in rows if r["beat"]==bid and r["scope"]=="intra"]
    if intra:
        print(bid,"commas",text.count(","),"sentence_boundaries",len(m.sentences(text))-1,
              "intra",[(r["dur_s"],r["kind"]) for r in intra])
for kind,dur in [("section",1.3),("Sentence",2.0),("phrase",2.0)]:
    try: print("plant",kind,dur,"->",m.judge(kind,dur))
    except Exception as e: print("plant",kind,dur,"->",type(e).__name__,e)
