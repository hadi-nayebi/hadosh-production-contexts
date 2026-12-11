import sys; sys.argv=['x']
src=open('audit.py').read(); src=src[:src.index('for i in range(N + 1):')]
exec(src)
for t in [float(x) for x in sys.stdin.read().split()]:
    print('t',t, [(b[0].replace('b093-',''),round(b[1]),round(b[2]),round(b[3]),round(b[4])) for b in boxes(t)])
    print('   pts', {k:[round(v) for v in proj(P(k,t),t)[0][:2]] for k in ['o','c1','c2','c3','c4','t-make','l2-make-0','l2-make-1','l2-make-2','l3-boats-0','l3-boats-1','l3-boats-2']+['t-'+n for n in ['people','do','nature','qualities','time-places']]})
