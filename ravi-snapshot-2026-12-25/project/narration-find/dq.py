import json,subprocess,sys
def q(qs,maxpages=5):
    out=[];tok=None
    for _ in range(maxpages):
        p={"q":qs,"pageSize":1000,"fields":"nextPageToken,files(id,name,mimeType,size,parents,createdTime,md5Checksum)"}
        if tok: p["pageToken"]=tok
        r=subprocess.run(['timeout','90','/opt/hatch/bin/hatch_gws_cli','drive','files','list','--params',json.dumps(p)],capture_output=True,text=True)
        try: d=json.loads(r.stdout)
        except: print('ERR',qs,r.stdout[:200],r.stderr[:200]); return out
        out+=d.get('files',[]); tok=d.get('nextPageToken')
        if not tok: break
    return out
allf={}
for qs in ["mimeType contains 'audio'","name contains '.wav'","name contains '.mp3'","name contains '.flac'","name contains '.m4a'","name contains 'voice'","name contains 'reference'","name contains 'clone'","name contains 'chatterbox'","name contains 'narration'","name contains 'fal'","fullText contains 'fal.media'","fullText contains 'approved-unit-one-voice'"]:
    r=q("trashed=false and "+qs); print(qs,len(r),flush=True)
    for f in r: f.setdefault('hits',[]); allf.setdefault(f['id'],f)['hits']=allf.get(f['id'],f).get('hits',[])+[qs]
json.dump(list(allf.values()),open('drive-hits.json','w'),indent=0)
print('unique',len(allf))
