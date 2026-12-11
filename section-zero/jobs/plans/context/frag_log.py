#!/usr/bin/env python3
"""frag_log.py <fragment e.g. b036-040.json> [n=15] — commit history (why things changed) of a live
fragment on muse/section-zero-polish: sha, date, message, +/- lines. Read-only."""
import sys, os
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin')); import gh
R='/repos/hadi-nayebi/hadosh-production-contexts'; f=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 15
p='section-zero/muse-polish/system/scenes/section-zero/'+f
st,cs=gh.call('GET',R+'/commits?sha=muse/section-zero-polish&path='+p+'&per_page=%d'%n)
for c in cs if st==200 else []:
    st2,d=gh.call('GET',R+'/commits/'+c['sha'])
    fl=[x for x in d.get('files',[]) if x['filename']==p]
    a=fl[0]['additions'] if fl else '?'; r=fl[0]['deletions'] if fl else '?'
    print(c['sha'][:7], c['commit']['author']['date'], '+%s/-%s'%(a,r), c['commit']['message'].splitlines()[0][:160])
if st!=200: print('ERR',st)
