"""Reviewer census: join_music .py sites outside builder targeted roots."""
import subprocess
out = subprocess.run(['rg','-l','--glob','*.py','--glob','!work/**',
  '--glob','!**/ci-snapshot*/**','--glob','!**/*backup*/**','join_music','.'],
  capture_output=True,text=True).stdout.splitlines()
ROOTS=('kit','clean-music','cut17-prep','unit3-ravi-v1','unit3-ravi-v2','unit4-inventory','unit5-inventory','draft')
outside=[p[2:] for p in out if p[2:].split('/')[0] not in ROOTS]
for p in sorted(outside): print('site',p)
print('count_outside',len(outside))
