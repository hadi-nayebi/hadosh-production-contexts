# v128 planted: REF ok= parse, SKEL caption-keys apart, mmss tenths, age clamp
import re
assert re.search(r"lines\s+(\d+).*?ok[=\s](\d+)", "lines 13 · ok=9 missing=0 mismatch=4").groups()==("13","9")
assert "SKEL-U01-CAPTION-KEYS".endswith("-CAPTION-KEYS")
def mmss(x):
    return ('%d:%04.1f' % (int(x)//60, x % 60)) if abs(x-round(x))>0.05 else '%d:%02d' % (int(x)//60, int(x)%60)
assert mmss(292.8)=="4:52.8" and mmss(930.0)=="15:30"
assert max(0, round(-2.7))==0
print("test_v128 PASS")
