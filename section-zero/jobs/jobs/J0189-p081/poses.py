import sys, audit_lib as A
names = ['o','boat','house','boatness','D','Hd','q-start','w-vessel','w-made','w-travel','w-water','ring-vessel','ring-ship','ring-craft']
for t in map(float, sys.argv[1:]):
    row=[]
    for n in names:
        (x,y,d),_=A.proj(A.P(n,t),t); row.append(f'{n}:{x:.0f},{y:.0f}')
    print(f'{t:.2f}',' '.join(row))
