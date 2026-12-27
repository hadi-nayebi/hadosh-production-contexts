"""Census: kit modules outside the split's assigned module set."""
import glob
import os
import sys

sys.path.insert(0, 'work/kit-preflight-arrow-graph-split')
import plan as PL

assigned = {m for p in PL.PLAN for m in p['modules']}
kit = {os.path.basename(f) for f in glob.glob('kit/*.py')}
outside = sorted(kit - assigned)
print('kit modules', len(kit), 'assigned', len(assigned),
      'count_outside', len(outside))
print('outside sample', outside[:8])
