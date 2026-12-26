import subprocess, struct, collections, json, os
def census(path):
    raw=open(path,'rb').read()
    if raw[:4]==bytes([0x28,0xb5,0x2f,0xfd]):
        raw=subprocess.check_output(['zstd','-dc',path])
    assert raw[:7]==b'BLENDER', path
    ps=8 if raw[7:8]==b'-' else 4; e='<' if raw[8:9]==b'v' else '>'
    hs=16+ps; off=12; out=collections.defaultdict(list)
    codes={b'OB\x00\x00':'objects',b'MA\x00\x00':'materials',b'GR\x00\x00':'collections'}
    while off < len(raw):
        code=raw[off:off+4]; ln,=struct.unpack(e+'i',raw[off+4:off+8])
        sdna,cnt=struct.unpack(e+'ii',raw[off+8+ps:off+hs])
        if code in codes and cnt:
            sz=ln//cnt
            for k in range(cnt):
                at=off+hs+k*sz
                name=raw[at+40:raw.index(b'\0',at+40)].decode('utf-8','replace')
                out[codes[code]].append(name[2:])
        if code==b'ENDB': break
        off+=hs+ln
    return dict(out)
for unit in ['unit1-build/spec','unit2-build/spec']:
    a=json.load(open(unit+'/assets.json')); anim=json.load(open(unit+'/anim.json')); look=json.load(open(unit+'/look.json')); lay=json.load(open(unit+'/layout.json'))['objects']
    cen=census(a['library'])
    members=set(); 
    for g,v in a['groups'].items(): members.update(v['members'])
    chans=anim['channels']+anim['static']+look['params']
    print(unit,a['library'],{k:len(v) for k,v in cen.items()},'dup obj',[k for k,c in collections.Counter(cen['objects']).items() if c>1],'dup mat',[k for k,c in collections.Counter(cen['materials']).items() if c>1])
    print(' members not in census',sorted(members-set(cen['objects'])))
    print(' census objs not members',sorted(set(cen['objects'])-members)[:20],len(set(cen['objects'])-members))
    matowners=sorted(set(c['owner'] for c in chans if c['owner_kind']=='MATERIAL'))
    for m in matowners:
        users=[n for n,o in lay.items() if m in (o.get('materials') or [])]
        print('  mat',m,'census',cen['materials'].count(m),'users',len(users),'users_in_members',sum(u in members for u in users))
    objowners=sorted(set(c['owner'] for c in chans if c['owner_kind']!='MATERIAL'))
    print(' obj owners in members but census!=1',[(o,cen['objects'].count(o)) for o in objowners if o in members and cen['objects'].count(o)!=1])
    print(' obj owners not members',[(o,cen['objects'].count(o)) for o in objowners if o not in members])
