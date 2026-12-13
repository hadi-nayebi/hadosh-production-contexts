import re
# planted bad case: yesterday 23:55 cycle + today 20:12 cycle + STATUS after it.
# Old max(_ct)='23:55' > '20:12' refused STATUS; position must accept.
lines=["23:55 slots 4 busy 1/2/3/4","20:12 dispatcher E | slots 4 load 1 | busy rev 7168","STATUS slots=4 busy=4 at=20:12"]
st=max(i for i,l in enumerate(lines) if l.startswith('STATUS '))
cy=max(i for i,l in enumerate(lines) if 'slots ' in l and re.match(r'-? ?\d{2}:\d{2} ',l))
assert st>cy, (st,cy)
# planted stale STATUS before a newer cycle must NOT win
lines2=["STATUS slots=4 busy=4 at=18:13","18:16 slots 4 busy 1/2/3/4"]
st=max(i for i,l in enumerate(lines2) if l.startswith('STATUS '))
cy=max(i for i,l in enumerate(lines2) if 'slots ' in l and re.match(r'-? ?\d{2}:\d{2} ',l))
assert st<cy
# trend row parse
w='trend|1797122700|1.31|4.02|1.29|30'; p=w.split('|')
assert [int(p[1]),float(p[2]),float(p[3]),float(p[4]),int(float(p[5]))]==[1797122700,1.31,4.02,1.29,30]
print("test_v84 ok")
