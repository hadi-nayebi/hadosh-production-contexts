# v95: plan_ready universe — all-files (incl point beats) vs canonical
ready_all = {'B001','B002','B035.1','B094.1','B094.10','B124'}
canon = {'B001','B002','B124'}
pr = [b for b in sorted(ready_all) if b in canon]
assert len(pr) == 3 and len(ready_all)-len(pr) == 3
# planted bad case: old code reported 6 beside a 3-beat denominator
assert len(ready_all) != len(pr)
import pathlib
src = (pathlib.Path(__file__).parent/'collect.py').read_text()
assert 'plan_ready_all_files' in src and 'never assume churn' in src
assert 'VERSION = 95' in src
print("test_v95 ok")
