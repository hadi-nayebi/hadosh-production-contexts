import pathlib
roots=['kit','origin-grid','unit5-build','unit6-build']
hits=[]
for r in roots:
    for p in pathlib.Path(r).rglob('*.py'):
        for i,line in enumerate(p.read_text(errors='ignore').splitlines(),1):
            if 'make_dash_line' in line and 'def make_dash_line' not in line:
                hits.append(f'{p}:{i}:{line.strip()}')
print('\n'.join(hits))
outside=[h for h in hits if not h.startswith(('kit/grid_asset.py','origin-grid/stability/dashes/'))]
print('count_outside',len(outside))
