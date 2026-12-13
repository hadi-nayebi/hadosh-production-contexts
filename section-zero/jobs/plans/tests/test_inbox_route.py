"""NOEMA-ROUTE-0030 planted cases: (1) a mirror copy that differs from the entry's base_blob is HELD, not rejected;
(2) an asset whose sha256 differs from meta is rejected with a fix line; (3) a correct planted asset passes."""
import os, sys, json, hashlib, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'context'))
import stage_inbox as s

def test():
    with tempfile.TemporaryDirectory() as t:
        mir = os.path.join(t, 'mirror'); os.makedirs(mir + '/system/scenes/section-zero')
        open(mir + '/system/scenes/section-zero/b001-005.json', 'w').write('{"old": 1}')
        s.VAL_ROOT = mir
        import inbox_val_mirror; inbox_val_mirror.sync = lambda maxcalls=20: {}
        base = 'f' * 40
        lag = s.sync_mirror([('system/scenes/section-zero/b001-005.json', base, None)])
        assert lag == ['system/scenes/section-zero/b001-005.json'], lag
        data = b'\x89PNGtest'
        good = hashlib.sha256(data).hexdigest()
        def fetch(job, bn, outp): open(outp, 'wb').write(data); return True
        rel = 'system/scenes/assets/computer/test/x.png'
        e, a = s.fetch_assets('T', {'assets': [{'path': rel, 'size': len(data), 'sha256': '0' * 64}]}, t + '/a', fetch)
        assert e and 'sha256' in e[0] and '->' in e[0], e
        e, a = s.fetch_assets('T', {'assets': [{'path': rel, 'size': len(data), 'sha256': good}, 'existing-id']}, t + '/b', fetch)
        assert not e and a and a[0][0] == rel, (e, a)
        e, a = s.fetch_assets('T', {'assets': [{'path': '../etc/x.png', 'size': 1, 'sha256': good}]}, t + '/c', fetch)
        assert e and 'system/scenes/assets' in e[0], e
    print('test_inbox_route: 4/4 planted cases pass')

if __name__ == '__main__':
    test()
