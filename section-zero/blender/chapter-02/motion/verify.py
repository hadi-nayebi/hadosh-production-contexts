"""Check the authored controls independently of Blender. Run from any directory."""
from pathlib import Path
import json
import math
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import motion


def expect(value, reason):
    if not value:
        raise AssertionError(reason)


def near(a, b, epsilon, reason):
    expect(np.allclose(a, b, atol=epsilon, rtol=0), reason)


def pure_checks():
    base = motion.tracks()
    expect(len(base) == 46, 'One persistent identity for every arrow')
    expect(len(motion.BOATS) == len(motion.CONCEPTS) == 13, 'Distinct populations')
    expect(len(motion.HOMES) == 12, 'Retain all twelve readings')
    expect(len(set(motion.BOATS) & set(motion.CONCEPTS)) == 0, 'Do not map by ordinal')
    for n, tr in base.items():
        clock = [k.frame for k in tr.keys]
        expect(clock[0] == 1 and clock[-1] == 11608 and clock == sorted(set(clock)), n+' chronology')
        for k in tr.keys:
            expect(abs(math.dist(k.direction, (0,0,0))-1) < 1.e-6, n+' axis')
            if k.visible:
                expect(min(k.head_radius, k.head_length) > 0, n+' cone')
            if k.shaft_visible:
                expect(k.shaft_radius > 0, n+' shaft')
                expect(k.visible, n+' unseated shaft')
                if k.bend:
                    expect(len(k.bend) == 10, n+' cubic degree')
                    if n.startswith('home.'):
                        near(k.bend[3],motion.HOUSE,.004101,n+' sharp incoming elbow')
                        near(k.bend[6],motion.HOUSE,.004101,n+' sharp outgoing elbow')
                        near(np.cross(np.subtract(k.tip,motion.HOUSE),k.direction),0.,1.e-6,n+' radial house tip')
                    near(k.bend[0], k.tail, 1.e-6, n+' start')
                    near(k.bend[-1], k.neck, 1.e-6, n+' end')
                else:
                    expect(math.dist(k.tip, k.tail) > k.head_length, n+' backwards')
        for f in (2808, 5154, 8314):
            a, b = tr.at(f), tr.at(f+1)
            expect((a.visible, a.shaft_visible) == (b.visible, b.shaft_visible), n+' join')
            if a.visible:
                for x, y in zip(a[1:9], b[1:9]):
                    near(x, y, 1.e-6, n+' join')
    house = base['concept.house']
    for f in (4459, 4700, 5154):
        k = house.at(f)
        if f == 4459:
            near(k.tip, motion.HOUSEBOAT, 2.e-7, 'Measured step')
            near(k.tail, motion.LOCAL, 1.e-7, 'Source local origin')
        else:
            near(k.tip, motion.HOUSE, 1.e-7, 'Carried step')
            near(k.tail, motion.COMMON, 1.e-7, 'Shared origin')
    rows = motion.M['dwellings']['examples']
    expect(rows['cabin'][2] == 9 and rows['high-rise'][2] == 1, 'Wood scores')
    normal = np.asarray(motion.M['dwellings']['basis'])[:, 2]
    for n in motion.HOMES:
        tr = base['home.'+n]
        d = np.subtract(tr.at(6603).tip, tr.at(6377).tip)
        expect(abs(d @ normal) < 1.e-6, 'Wood dimension changed '+n)
    for name, source in [('patrol', 'cutter'), ('transport', 'carrack')]:
        selected = base['boat.'+source].at(3980)
        sample = base['step.'+name].at(7225)
        near(selected.direction, sample.direction, 1.e-5, 'Local '+name+' derivation')
    tips = [base['concept.'+n].at(11608).tip for n in motion.CONCEPTS]
    near(base['english'].at(11608).tip, np.mean(tips, axis=0), 1.e-8, 'English arithmetic mean')
    # Automatic invalidation forecast. The gain envelope vanishes at both
    # ends of the copy, so only chapter frames 4460 to 4699 can move.
    edit = motion.tracks(copy_scale=1.1)
    for name in base:
        if name != 'concept.house':
            expect(base[name].keys == edit[name].keys, 'Unrelated bearing changed '+name)
    change = [f for f in range(1, motion.LAST+1)
              if base['concept.house'].at(f) != edit['concept.house'].at(f)]
    expect(change and min(change) >= 4460 and max(change) <= 4699, 'Copy escaped its interval')
    restored = motion.tracks()
    expect(all(restored[n].keys == base[n].keys for n in base), 'Restoration')
    return dict(identities=len(base), keys=sum(len(t.keys) for t in base.values()),
                changed_identity='concept.house', changed_interval=[min(change), max(change)],
                edited_integer_frames=len(change), restored=True)


if __name__ == '__main__':
    print(json.dumps(pure_checks(), indent=2))
