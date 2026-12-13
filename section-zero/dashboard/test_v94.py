# v94: xchk age day-rollover
def age(now_min, stamp_min):
    a=now_min-stamp_min
    if a < -5: a+=1440
    return a
assert age(9, 22*60+46)==83  # 00:09 vs 22:46 yesterday
assert age(600, 590)==10
assert age(600, 603)==-3  # small future stamp stays visible
print("test_v94 ok")
