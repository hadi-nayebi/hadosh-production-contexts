import csv, importlib.util, re, sys
spec=importlib.util.spec_from_file_location("audit","work/u4-pause-retime-audit-2/audit.py")
a=importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
rows=list(csv.DictReader(open("work/u4-pause-retime-audit-2/pauses.csv")))
kinds={r["kind"] for r in rows}
print("csv rows",len(rows),"kinds",sorted(kinds))
print("kind count_outside",sum(1 for r in rows if r["kind"] not in a.KINDS))
from collections import Counter
print("kinds census",dict(Counter(r["kind"] for r in rows)))
print("verdicts census",dict(Counter(r["verdict"] for r in rows)))
punct=Counter(ch for _,t,_ in a.BEATS for ch in t if not ch.isalnum() and ch!=" ")
print("beat punctuation census",dict(punct))
claimed=set(",;:?!.")
outside={c:n for c,n in punct.items() if c not in claimed}
print("punctuation count_outside",sum(outside.values()),outside)
# basis position distances for matched intra rows
d=[]
for r in rows:
    m=re.search(r"frac ([\d.]+), gap mid frac ([\d.]+)",r["basis"])
    if m: d.append(abs(float(m.group(1))-float(m.group(2))))
print("matched intra rows",len(d),"max basis distance",round(max(d),3))
# unseen plants (not in builder known-bad)
for bad in ["section","Sentence ","SENTENCE","idea/section"]:
    try:
        a.judge(bad,0.5); print("plant judge",repr(bad),"ACCEPTED")
    except ValueError as e: print("plant judge",repr(bad),"refused_by_name:",e)
print("plant ellipsis boundaries",a.boundaries("Wait... then go."))
print("plant decimal boundaries",a.boundaries("It is 3.2 units. Done."))
print("plant em-dash boundaries",a.boundaries("One thing — another thing."))
print("plant semicolon classify",a.classify_intra("One part; another part.",[(0.9,1.3)],(0,2.5)))
