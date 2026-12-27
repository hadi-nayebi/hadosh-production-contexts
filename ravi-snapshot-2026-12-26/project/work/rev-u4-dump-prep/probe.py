import re, subprocess, os
src = open('unit4-build/run_u4_dump.sh').read()
fails=[]
def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ')+name, detail)
    if not ok: fails.append(name)
# 1. wrong REF_SHA (v7 hash) -> hash_ok logic refuses
v7='3fb571e7d575'  # prefix only; use full wrong sha below
import hashlib
def sha(p):
    h=hashlib.sha256(); h.update(open(p,'rb').read()); return h.hexdigest()
ref='unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend'
v7full=sha('unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v7.blend')
mut=src.replace('e6ecc3aafe98557c0d0aa69472a14cc98b487729cd687cd3354fb0f38dc24901', v7full)
check('plant wrong-sha: script hash gate would refuse', sha(ref)!=v7full and v7full in mut)
# execute the gate lines in bash with mutated REF_SHA
gate='\n'.join(l for l in mut.splitlines() if l.startswith(('REF=','REF_SHA=','hash_ok','sha256sum $REF | tee','hash_ok ||')))
gate=gate.replace(' | tee -a $LOG','').replace('die "reference hash is not the recorded one"','echo REFUSED; exit 3')
r=subprocess.run(['bash','-c',gate],capture_output=True,text=True)
check('plant wrong-sha: bash gate exits refused', r.returncode==3 and 'REFUSED' in r.stdout, f'rc={r.returncode}')
# 2. save call inserted -> dry_check regex catches
mut2=src+'\npython3 -c "import bpy; bpy.ops.wm.save_mainfile()"\n'
check('plant save call: regex catches', bool(re.search(r'save_as|save_mainfile|bpy\.ops\.wm\.save', mut2)))
check('honest script: no save call', not re.search(r'save_as|save_mainfile|bpy\.ops\.wm\.save', src))
# 3. timeout at estimate (560) -> 2x comparison fails
mut3=src.replace('timeout 1200','timeout 560')
tos=[int(t) for t in re.findall(r'^timeout (\d+) ', mut3, re.M)]
check('plant timeout-at-estimate: 2x check fails', not (tos[1] >= 1120), str(tos))
# 4. missing reference -> sha256sum fails, hash_ok false
r=subprocess.run(['bash','-c','REF=/nonexistent.blend; REF_SHA=abc; hash_ok() { [ "$(sha256sum $REF 2>/dev/null | cut -d" " -f1)" = "$REF_SHA" ]; }; hash_ok || echo REFUSED'],
                 capture_output=True,text=True)
check('plant missing ref: gate refuses', 'REFUSED' in r.stdout)
# 5. no Blender run evidence
check('no dump dir (Blender never ran)', not os.path.exists('unit4-build/dump'))
check('proof dir empty', os.listdir('unit4-build/proof')==[])
print('FAILURES', fails if fails else 'none')
