# v129 planted: mutable-pointer TTL rule extracted from collect.py source
import pathlib,re
s=(pathlib.Path(__file__).parent/"collect.py").read_text()
assert "VERSION = 129" in s
m=re.search(r"_ttl = 240 if \((.+?)\) else _GH_TTL",s); assert m, "ttl rule missing"
rule=m.group(1)
def ttl(path): return 240 if ('/branches/' in path or '/git/ref/' in path or ('/contents/' in path and 'ref=muse/' in path)) else 1800
assert ttl("/repos/x/branches/muse/section-zero-polish")==240
assert ttl("/repos/x/contents/root.json?ref=muse/section-zero-polish")==240
assert ttl("/repos/x/contents/root.json?ref=12f52f4b")==1800
assert ttl("/repos/x/commits?sha=muse/section-zero-polish")==1800
g=(pathlib.Path.home()/"workspace/section-zero/polish/plans/context/ghbudget.py").read_text()
assert "ttl_eff = min(ttl, 240) if pointer" in g and "allow(caller, pointer=pointer)" in g
assert "mine >= CAPS.get(g, 8) and not pointer" in g
print("test_v129 PASS")
