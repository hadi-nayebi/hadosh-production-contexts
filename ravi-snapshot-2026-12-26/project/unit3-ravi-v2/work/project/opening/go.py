from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import runpy
runpy.run_path(str(Path(__file__).resolve().parent/sys.argv[-1]),run_name='__main__')
