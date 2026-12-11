#!/usr/bin/env python3
"""doc_comments.py [keyword ...] — Hadi's Drive comments (with replies) on the Section Zero transcript Doc
1R4kEHMTSWb3mlEJ3_0LIwbmCt_YrkMTJOGH6EqW2yL0; filters by keywords (beat id, words) in quote/content.
Cached to doc_comments.json (refresh if older than 30 min). Read-only."""
import sys, os, json, time, subprocess
D=os.path.dirname(os.path.abspath(__file__)); C=os.path.join(D,'doc_comments.json')
if not os.path.exists(C) or time.time()-os.path.getmtime(C)>1800:
    out=subprocess.run(['/opt/hatch/bin/hatch_gws_cli','drive','comments','list','--params',json.dumps({'fileId':'1R4kEHMTSWb3mlEJ3_0LIwbmCt_YrkMTJOGH6EqW2yL0','fields':'comments(id,author/displayName,createdTime,content,quotedFileContent/value,resolved,replies(author/displayName,createdTime,content))','pageSize':100}),],capture_output=True,text=True).stdout
    cs=json.loads(out[out.index('{'):]).get('comments',[])
    json.dump(cs,open(C,'w'),indent=1)
cs=json.load(open(C)); kw=[k.lower() for k in sys.argv[1:]]
for c in cs:
    txt=(c.get('content','')+' '+(c.get('quotedFileContent') or {}).get('value','')).lower()
    if kw and not any(k in txt for k in kw): continue
    print('---',c.get('createdTime'),c.get('author',{}).get('displayName'),'resolved' if c.get('resolved') else 'open')
    print('QUOTE:',(c.get('quotedFileContent') or {}).get('value','')[:300].replace('\n',' '))
    print('COMMENT:',c.get('content','')[:600].replace('\n',' '))
    for r in c.get('replies',[]): print('  REPLY',r.get('createdTime'),r.get('author',{}).get('displayName'),':',r.get('content','')[:300].replace('\n',' '))
print('# total comments',len(cs))
