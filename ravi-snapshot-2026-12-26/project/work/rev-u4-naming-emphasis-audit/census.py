import json, re
keys=json.load(open('unit4-build/dump/v3.json'))['keys']
rx=re.compile(r"^(Vector|Shaft|Head|Word|Rim|Ink) \| (speedboat|houseboat|cutter)(#\d+)?$",re.I)
outside=[k for k in keys if re.search(r'(speedboat|houseboat|cutter)',k,re.I) and not rx.match(k)]
print('keys',len(keys))
print('count_outside',len(outside))
for k in outside: print(k)
