"""Self-probe: mutants of kit/build_unit.py selftest_info/main on temp kit copies; each must be caught by
kit/test_selftest_info.py run_main()/proceeded() cases. Never touches the live file."""
import os, sys, shutil, tempfile
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'); KIT = os.path.abspath(KIT)
sys.path.insert(0, KIT); import test_selftest_info as T
src = open(os.path.join(KIT, 'build_unit.py')).read()
M = {
 'reraise on crash': ("    except Exception as e:          # a crashing selftest is information too, never a refusal\n",
                      "    except Exception as e:          # a crashing selftest is information too, never a refusal\n        raise\n"),
 'no side file': ("        with open(out + '.selftest.json', 'w') as fh:\n            json.dump(info, fh, indent=1, default=str)\n",
                  "        pass\n"),
 'old assert back': ("    st_info = selftest_info(d, out)\n", "    st_info = selftest_info(d, out)\n    assert st_info['verdict'] == 'PASS'\n"),
 'failures dropped': ("for r in st.get('results', []) if not r['ok']]", "for r in [] if not r['ok']]"),
 'selftest not recorded in scene': ("selftest=st_info, verify=v,", "verify=v,"),
}
import types
_orig_load = T.load
def _load(kitdir, modname='build_unit_t'):
    B = _orig_load(kitdir, modname)
    fake = types.ModuleType('ci'); fake.check_fresh = lambda *a, **k: (False, 'stub (mutant run)')
    sys.modules['ci'] = fake
    return B
T.load = _load
killed = 0
for name, (a, b) in M.items():
    assert src.count(a) == 1, name
    d = tempfile.mkdtemp(prefix='stinfo-mut-')
    for f in os.listdir(KIT):
        if f.endswith('.py') and f != 'build_unit.py': os.symlink(os.path.join(KIT, f), os.path.join(d, f))
    open(os.path.join(d, 'build_unit.py'), 'w').write(src.replace(a, b))
    caught = []
    for mode in ('fail', 'crash'):
        r = T.run_main(d, mode); s = r['side'] or {}
        good = T.proceeded(r) and s.get('verdict') in ('FAIL', 'CRASH') and \
            (mode != 'fail' or len(s.get('failures', [])) == 2) and \
            ((r['build'] or {}).get('selftest') or {}).get('verdict') == s.get('verdict')
        caught.append(not good)
    shutil.rmtree(d, ignore_errors=True)
    k = any(caught); killed += k
    print('%-7s %s' % ('KILLED' if k else 'SURVIVED', name))
print('MUTANTS %d/%d killed' % (killed, len(M)))
sys.exit(0 if killed == len(M) else 1)
