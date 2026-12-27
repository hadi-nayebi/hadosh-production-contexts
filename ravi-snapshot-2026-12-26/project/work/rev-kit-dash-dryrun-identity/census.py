import glob, re
claimed = {'SINGLE_PROP','TRANSFORMS','ROTATION_DIFF','LOC_DIFF'}
found=set()
for p in glob.glob('kit/*.py'):
    found |= set(re.findall(r"'([A-Z][A-Z_]*_DIFF|SINGLE_PROP|TRANSFORMS)'", open(p).read()))
print('found', sorted(found))
print('count_outside', len(found-claimed))
