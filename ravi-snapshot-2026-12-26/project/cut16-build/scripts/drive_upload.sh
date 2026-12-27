set -e
D=/opt/hatch/bin/hatch_gws_cli
up(){ $D drive +upload "$1" --parent "$2" 2>&1 | python3 -c "import json,sys;t=sys.stdin.read();
try:
  d=json.loads(t[t.index('{'):]);print('UP',d.get('id'),d.get('name'))
except Exception: print('UPERR',t[:400])"; }
up /home/hatch/workspace/projects/section-zero-blender/cut16-build/out/Direction-Units-01-06-Cut-16.mp4 1qgRFNUIaan5VVnEFHgIUhSZvB9-sdgk3
up /home/hatch/workspace/projects/section-zero-blender/units-01-02-final/Units-01-02-FINAL-v2.mp4 1qgRFNUIaan5VVnEFHgIUhSZvB9-sdgk3
up /home/hatch/workspace/projects/section-zero-blender/cut16-build/drive/Direction-02-FINAL.mp4 1qgRFNUIaan5VVnEFHgIUhSZvB9-sdgk3
up /home/hatch/workspace/projects/section-zero-blender/cut16-build/drive/Direction-02-FINAL.blend 11uz2B2kjqeoDjegpsuQaxcvyBCwBk0CJ
up /home/hatch/workspace/projects/section-zero-blender/cut16-build/drive/Direction-Cut-16.srt 1X0ddqwSgDXXaoOmx1UMM2VsIXriq21ie
up /home/hatch/workspace/projects/section-zero-blender/cut16-build/drive/SHA256SUMS 1X0ddqwSgDXXaoOmx1UMM2VsIXriq21ie
echo ALLDONE
