import sys
sys.path.insert(0,'/home/hatch/workspace/custom-connectors/custom.github-pat/bin')
import gh
R='/repos/hadi-nayebi/hadosh-production-contexts'
for s,b in [('9c49d79','muse/section-zero-polish'),('0b7cf67','muse/sz-plans'),('edf7f23','muse/sz-plans'),('cde2be9','muse/sz-b016-020'),('04f9675','muse/sz-plans'),('c58a579','muse/sz-plans'),('46e622b','muse/sz-plans'),('a82e042','muse/sz-plans'),('2bd5997','muse/section-zero-polish'),('e04c1fb','muse/sz-plans')]:
    st,d=gh.call('GET',f'{R}/compare/{s}...{b.replace("/","%2F")}?per_page=1')
    if isinstance(d,dict) and 'body' in d: d=d['body']
    print(s,b,st,d.get('status'),'ahead_by',d.get('ahead_by'),'behind',d.get('behind_by'))
