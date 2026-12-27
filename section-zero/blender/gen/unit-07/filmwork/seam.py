"""Keep the old command path and use the same assembly implementation as the paired edit."""
from pathlib import Path
import runpy,sys
path=Path(__file__).resolve().parents[1]/'assembly'/Path(__file__).name
sys.path.insert(0,str(path.parent))
if __name__=='__main__':runpy.run_path(str(path),run_name='__main__')
