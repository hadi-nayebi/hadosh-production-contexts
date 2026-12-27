"""Census: layout objects whose name contains 'speedboat' (any case), parent chain to 'Word | speedboat', own transform channels in spec-v3. Run from PROJ."""
import json, os
R = os.path.expanduser('~/workspace/projects/section-zero-blender/work/rev-u4-c1-rows-b')
L = json.load(open(R + '/spec-v3/layout.json'))['objects']; A = json.load(open(R + '/spec-v3/anim.json'))
claimed = {'Word | speedboat', 'Rim | speedboat', 'Glaze | speedboat'}
names = [n for n in L if 'speedboat' in n.lower()]
def under(n):
    p = L[n]['parent']
    while p:
        if p == 'Word | speedboat': return True
        p = L[p]['parent']
    return False
out = []
for n in names:
    tch = sorted({c['path'] for c in A['channels'] if c['owner'] == n and c['path'] in ('location', 'rotation_euler', 'scale', 'delta_location')})
    rides = n == 'Word | speedboat' or under(n)
    print('%-34s parent=%-28s rides_word=%s own_transform_ch=%s' % (n, L[n]['parent'], rides, tch))
    if n not in claimed: out.append((n, rides, tch))
print('count_outside_claimed', len(out), 'not riding word:', [o[0] for o in out if not o[1]])
