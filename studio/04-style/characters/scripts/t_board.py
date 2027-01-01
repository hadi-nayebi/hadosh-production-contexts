import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import csheets as C
src = open(C.__file__).read()
# run only section D of poses: exec the poses function body between markers
import types
code = src[src.index('    # D writing on the board'):src.index('    # E passing a dish')]
code = 'def _d(spp):\n' + code
ns = dict(C.__dict__)
exec(code, ns)
ns['_d'](int(sys.argv[1]) if len(sys.argv) > 1 else 24)
C.save_times('board')
