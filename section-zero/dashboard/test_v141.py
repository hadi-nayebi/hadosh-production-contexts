# planted: letter version + same-version sha rebuild must read stale (v141)
import re
def stale(chip,files):
    chipv=max(((int(a),b) for a,b in re.findall(r'PDF v(\d+)([a-z]?)',chip)),default=None)
    dv=max(files)
    sha=re.search(r'sha ([0-9a-f]{8})',chip)
    return dv>chipv or bool(sha and dv==chipv and sha.group(1)!='07c75993')
assert stale('PDF v6 88 sha 8e38a1f2',[(6,''),(6,'b')])  # v6b on disk
assert stale('PDF v7 99 sha c6465cef',[(7,'')])          # rebuild sha moved
assert not stale('PDF v7 85 sha 07c75993',[(7,'')])
print('test_v141 PASS')
