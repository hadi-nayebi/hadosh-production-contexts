import sys
exec(open('facing2.py').read().split('# ---- B.')[0].replace('fails_A.append((W, H, lens, elev, kind, pr[:2]))','fails_A.append((W,H,lens,elev,kind,[p for p in pr if "safe edge" not in p]))'))
bad=[f for f in fails_A if f[5]]
print("configs with non-safe-edge (facing/other) failures:",len(bad)); print(bad[:5])
print("lens of in-frame-only failures:",sorted({f[2] for f in fails_A}))
