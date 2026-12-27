"""Problem counts from the stored table logs (known-bad before judgment,
clean after)."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
before = open(os.path.join(HERE, 'table-known-bad.log')).read()
after = open(os.path.join(HERE, 'table-after.log')).read()
m = re.search(r'PROBLEMS \((\d+)\)', before)
problems_before = int(m.group(1)) if m else 0
problems_after = 0 if 'PROBLEMS' not in after else int(
    re.search(r'PROBLEMS \((\d+)\)', after).group(1))
print('problems before', problems_before, 'problems after', problems_after)
m2 = re.search(r'live-new (\d+)', after)
print('live-new after', m2.group(1) if m2 else 'absent')
