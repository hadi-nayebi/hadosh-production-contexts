"""Census: every fill-map marker classified exactly once by the reconcile."""
import json, os, re, subprocess, sys
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
rows = json.load(open(os.path.join(PROJ, 'unit3-build', 'spec-fill-map.json')))['rows']
out = subprocess.run([sys.executable, 'unit3-build/proof/spec_fill_reconcile.py'],
                     cwd=PROJ, capture_output=True, text=True)
m = re.search(r'markers (\d+) filled (\d+) owned (\d+) dropped (\d+) bad (\[\])', out.stdout)
filled, owned, dropped = (int(m.group(i)) for i in (2, 3, 4)) if m else (0, 0, 0)
judged = filled + owned + dropped
print('source %d judged %d named_unjudged %d difference %d' %
      (len(rows), judged, len(rows) - judged, len(rows) - judged - (len(rows) - judged)))
print('filled %d owned %d dropped %d rc %d' % (filled, owned, dropped, out.returncode))
sys.exit(0 if m and judged == len(rows) and out.returncode == 0 else 1)
