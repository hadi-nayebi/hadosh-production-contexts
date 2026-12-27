import os,re
H=os.path.dirname(os.path.abspath(__file__))
b=open(os.path.join(H,'table-known-bad.log')).read(); a=open(os.path.join(H,'table-after.log')).read()
pb=int(re.search(r'PROBLEMS \((\d+)\)',b).group(1))
pa=int(re.search(r'PROBLEMS \((\d+)\)',a).group(1)) if 'PROBLEMS' in a else 0
print('problems before',pb,'problems after',pa)
print('landed line named before', 'OPS-DASH-ADMIT-ORDER-REPEAT' in b, 'named after', 'OPS-DASH-ADMIT-ORDER-REPEAT' in a)
