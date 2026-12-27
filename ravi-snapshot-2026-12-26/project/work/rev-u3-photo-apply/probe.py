"""REV-U3-PHOTO-APPLY own plants. Temp worlds only, real copies, no live files.
Run from PROJ: python3 work/rev-u3-photo-apply/probe.py"""
import copy
import importlib.util
import os
import sys
import tempfile

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, 'kit'))
import photo_apply as PA  # noqa: E402

spec_t = importlib.util.spec_from_file_location(
    'tpa', os.path.join(PROJ, 'kit', 'test_photo_apply.py'))
T = importlib.util.module_from_spec(spec_t)
spec_t.loader.exec_module(T)

FAIL = []


def check(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name + ((' ' + str(detail)) if detail and not cond else ''))
    if not cond:
        FAIL.append(name)


old_root = PA.ROOT
with tempfile.TemporaryDirectory() as tmp:
    PA.ROOT = tmp
    try:
        spec = copy.deepcopy(T.SPEC)

        # 1 honest control
        blend, sp, _m, bpy, ob, _mat, exp = T.make_world(os.path.join(tmp, 'w1'))
        rec = PA.apply_in_blender(bpy, spec, sp, 'draft', exp)
        check('honest apply+check PASS',
              PA.check_record(spec, sp, 'draft', blend, rec, exp) == [])

        # 2 real bpy MaterialSlot has link/material/name, no slot_index:
        #    remove the fake-invented attribute; apply must still work or
        #    refuse by name (PhotoApplyError), never crash unnamed.
        blend2, sp2, _m2, bpy2, ob2, _mat2, exp2 = T.make_world(os.path.join(tmp, 'w2'))
        for s in ob2.material_slots:
            del s.slot_index
        try:
            PA.apply_in_blender(bpy2, spec, sp2, 'draft', exp2)
            check('slot without slot_index applies', True)
        except PA.PhotoApplyError as e:
            check('slot without slot_index refuses by name', True, e)
        except AttributeError as e:
            check('slot without slot_index applies or refuses by name', False,
                  'unnamed AttributeError: %s' % e)

        # 3 already_applied: old picture renamed to the exposure name, packed.
        blend3, sp3, _m3, bpy3, ob3, mat3, exp3 = T.make_world(os.path.join(tmp, 'w3'))
        node = mat3.node_tree.nodes[0]
        node.image.name = spec['images']['draft']
        node.image.pack()
        rec3 = PA.apply_in_blender(bpy3, spec, sp3, 'draft', exp3)
        probs3 = PA.check_record(spec, sp3, 'draft', blend3, rec3, exp3)
        print('already_applied record check problems:', probs3)
        check('already_applied record passes its own check', probs3 == [], probs3)

        # 4 exposure image / manifest deleted after honest apply
        img = os.path.join(tmp, exp, spec['images']['draft'])
        os.rename(img, img + '.gone')
        probs4 = PA.check_record(spec, sp, 'draft', blend, rec, exp)
        print('image deleted problems:', probs4)
        os.rename(img + '.gone', img)
        man = os.path.join(tmp, exp, spec['manifest'])
        os.rename(man, man + '.gone')
        probs5 = PA.check_record(spec, sp, 'draft', blend, rec, exp)
        print('manifest deleted problems:', probs5)
        os.rename(man + '.gone', man)

        # 5 hostile record shapes: problems by name, no crash
        for name, mutate in [
                ('surfaces dict', lambda r: r.update(surfaces={'a': 1})),
                ('applied_material list', lambda r: r.update(applied_material=['x'])),
                ('capture_frame bool', lambda r: r.update(capture_frame=True)),
                ('kind list', lambda r: r.update(kind=['draft'])),
                ('old_image list', lambda r: r.update(old_image=[1])),
                ('record list', None)]:
            r = copy.deepcopy(rec)
            if mutate:
                mutate(r)
            else:
                r = [1, 2]
            try:
                p = PA.check_record(spec, sp, 'draft', blend, r, exp)
                check('hostile record %s named' % name, bool(p), p)
            except Exception as e:  # noqa: BLE001
                check('hostile record %s named' % name, False, 'crash %r' % e)

        # 6 mutant: blend-sha-after check removed -> tampered blend passes
        src = open(os.path.join(PROJ, 'kit', 'photo_apply.py')).read()
        mutant_src = src.replace(
            "elif record.get('blend_sha256_after') != sha256_file(blend_path):",
            "elif False:")
        assert mutant_src != src
        mpath = os.path.join(tmp, 'photo_apply_mutant.py')
        with open(mpath, 'w') as f:
            f.write(mutant_src)
        mspec = importlib.util.spec_from_file_location('pam', mpath)
        M = importlib.util.module_from_spec(mspec)
        mspec.loader.exec_module(M)
        M.ROOT = tmp
        with open(blend, 'ab') as f:
            f.write(b'tamper')
        real = PA.check_record(spec, sp, 'draft', blend, rec, exp)
        mut = M.check_record(spec, sp, 'draft', blend, rec, exp)
        check('tampered blend FAILs real check', any('blend changed' in p for p in real), real)
        check('mutant without blend-sha check passes tampered (cases bite)',
              not any('blend changed' in p for p in mut), mut)
    finally:
        PA.ROOT = old_root

print('FAILURES', FAIL if FAIL else 'none')
sys.exit(1 if FAIL else 0)
