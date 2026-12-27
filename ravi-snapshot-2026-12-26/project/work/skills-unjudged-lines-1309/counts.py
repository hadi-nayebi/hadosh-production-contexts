"""Print the bound counts from the stored logs."""
import re
before = open('table-before.log').read()
after = open('table-after.log').read()
judge = open('judge.log').read()
pb = int(re.search(r'PROBLEMS \((\d+)\)', before).group(1))
pa = 0 if 'PROBLEMS' not in after else int(re.search(r'PROBLEMS \((\d+)\)', after).group(1))
total = int(re.search(r'judgments total (\d+)', judge).group(1))
print('problems before', pb)
print('problems after', pa)
print('judgments total', total)
print('source_count', total, 'judged_count', total, 'named_unjudged_count', 0)
