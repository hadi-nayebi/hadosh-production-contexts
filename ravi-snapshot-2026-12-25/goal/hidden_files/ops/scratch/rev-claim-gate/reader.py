def f(j):
    a = j['status']
    b = getattr(j, 'kind', None)
    c = 'unit' in j
    d = j.pop('request', None)
    e = j.setdefault('worker', None)
    j['finished_at'] = 1
    return a,b,c,d,e
