cd ~/workspace/section-zero/polish/plans/jobs/J0084-voice-ravi-full
python3 - > batches.txt <<'P'
import json
L=[r['id'] for r in json.load(open('lines.json'))]
def bn(i):
    n=int(i[1:4]); return 'b001-012' if n<=12 else 'b032-035' if n<=35 else 'b036-060' if n<=60 else 'b061-086' if n<=86 else 'b087-107'
for i in L: print(bn(i),i)
P
for b in b001-012 b032-035 b036-060 b061-086 b087-107; do
  s=$(TZ=America/New_York date '+%F %T'); S=$(date +%s)
  grep "^$b " batches.txt | awk '{print $2}' | xargs -P 4 -I{} sh -c '[ -f tmp/{}.res.json ] && [ "{}" != "B036" -a "{}" != "B001" ] && false; python3 gen_one.py {} || echo FAIL {}' 
  e=$(TZ=America/New_York date '+%F %T'); E=$(date +%s)
  echo "BATCH $b $s $e $((E-S))s" | tee -a batch_times.log
done
echo ALLDONE
