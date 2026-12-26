import os, shutil, subprocess, sys
SRC = os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build/preview')
code = open(os.path.join(SRC, 'preview.py')).read()
# (rule, exact text to replace, replacement that disables the check)
M = [
 ('F1 tiny', "if len(b) < min_bytes:", "if False:"),
 ('F2 sig', "if b[:8] != PNG_SIG:", "if False:"),
 ('F3 after IEND', "if i != len(b):", "if False:"),
 ('C1 trunc hdr', "if i + 12 > len(b):", "if False:"),
 ('C1 trunc data', "if i + 12 + ln > len(b):", "if False:"),
 ('C2 crc', "if zlib.crc32(typ + data) & 0xffffffff != crc:", "if False:"),
 ('C3 type letters', "if not all(65 <= c <= 90 or 97 <= c <= 122 for c in typ):", "if False:"),
 ('H0 first IHDR/len13', "if typ != b'IHDR' or ln != 13:", "if typ != b'IHDR' and False:"),
 ('H0 second IHDR', "return False, 'second IHDR at %d' % i", "pass"),
 ('H1/H2 size', "if (pw, ph) != (e['w'], e['h']):", "if False:"),
 ('H3-H7 fields', "if v != e[k]:", "if False:"),
 ('O1 no IDAT', "if not seen_idat:\n        return False, 'no IDAT'", "if False:\n        return False, 'no IDAT'"),
 ('O2 consecutive', "if idat_closed:", "if False:"),
 ('O3 IEND last', "if last != b'IEND':", "if False:"),
 ('O3 IEND len0', "if ln != 0:", "if False:"),
 ('O4 PLTE', "if plte > 1 or seen_idat:", "if False:"),
 ('O4 PLTE twice only', "if plte > 1 or seen_idat:", "if seen_idat:"),
 ('O5 APNG', "return False, 'APNG chunk %s (animated PNG, not a frame)' % t", "pass"),
 ('O5 unknown critical', "elif typ[0] < 97:", "elif False:"),
 ('D1 zlib eof', "if not z.eof or z.unconsumed_tail or z.unused_data:", "if False:"),
 ('D2 size', "if len(raw) != want:", "if False:"),
 ('D3 filter byte', "if any(raw[k] > 4 for k in range(0, want, row)):", "if False:"),
]
for name, a, b in M:
    if a not in code:
        print('NOTFOUND', name); continue
    d = '/tmp/revpm3/x/mut'
    shutil.rmtree(d, ignore_errors=True); shutil.copytree(SRC, d, ignore=shutil.ignore_patterns('scratch', '__pycache__'))
    open(os.path.join(d, 'preview.py'), 'w').write(code.replace(a, b, 1))
    r = subprocess.run([sys.executable, 'selftest_preview.py'], cwd=d, capture_output=True, text=True, timeout=300)
    fails = [l for l in r.stdout.splitlines() if l.startswith('FAIL')]
    print('%-22s %s  %s' % (name, 'CAUGHT' if (r.returncode or fails) else 'SURVIVED', (fails[:1] or [''])[0][:110]))
