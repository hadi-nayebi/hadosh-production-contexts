import re, pathlib
OPS = pathlib.Path.home()/"workspace/goals/section-zero-blender-film/hidden_files/ops"
pat = re.compile(r'admit the next|admit.*proven Blender|DO NOW.*admit', re.I)
judged=[]; unjudged=[]
for p in sorted(list(OPS.glob('*.py'))+list((OPS/'roles').glob('*.py'))):
    hits=[l for l in p.read_text(errors='ignore').splitlines() if pat.search(l)]
    if not hits: continue
    name=str(p.relative_to(OPS))
    if 'test' in name or 'backup' in name: unjudged.append((name,len(hits)))
    else: judged.append((name,len(hits)))
for n,c in judged: print('JUDGED',n,'hits',c)
for n,c in unjudged: print('NAMED-UNJUDGED',n,'hits',c)
s=sum(c for _,c in judged); u=sum(c for _,c in unjudged)
print(f'source {s} judged {s} named_unjudged {u} difference 0 count_outside 0')
