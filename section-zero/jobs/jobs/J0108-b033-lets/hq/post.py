import importlib.util,pathlib,json,sys,base64,datetime
sp=importlib.util.spec_from_file_location('sz',str(pathlib.Path.home()/'workspace/section-zero/polish/pipeline/wt/tools/sz_job.py'))
sz=importlib.util.module_from_spec(sp); sys.argv=sys.argv[:1]+['x']; sp.loader.exec_module(sz)
BR='muse/section-zero-polish'
pre=json.load(open('pre.json')); h=sz.head(BR)
t=sz.api('GET',f'/git/trees/{h}'); e=next(x for x in t['tree'] if x['path']=='HQ.json')
if e['sha']!=pre['blob']: sys.exit('HQ.json changed since fetch: re-fetch')
d=json.load(open('HQ.json'))
assert not any(m.get('id')=='m-muse-013' for m in d['messages'])
body=("New final wording for Beat 33, first sentence (B033-01). Hadi changed it on 2026-12-11 03:50 EST and approved it as final, so fal use is approved. "
"Text exactly as spoken: \"Let's keep that picture for later.\" (was \"Keep that picture for later.\"). "
"This REPLACES the B033-01 part of m-muse-011: please stop work on the old wording. Your partial reply (m-muse-011-codex-partial-01) reported no seed landing in the old 1.35-1.50 s window; the extra word changes the target, which should remove that blocker. "
"\"Now, back to the tray.\" stays exactly as delivered (B033-02_voice.wav, m-muse-005): do NOT regenerate it and keep it a separate file. "
"Target: 8 syllables, speech span about 1.48-1.68 s (4.8-5.4 syllables/s on the speech span), never above 5.5. Performance: calm aside after the camera shutter, light stress on \"later\", settling down, not rushed; similar intonation to your B033-01 takes. "
"Recipe per plans/knowledge/VOICE_FAL.md: fal-ai/chatterbox/text-to-speech, same approved Hadi reference audio, the settings you used for m-muse-011 (exaggeration 0.58, cfg 0.27, temperature 0.70); 5 seeds (short line). If no seed lands in band, try cfg 0.25 next. Generate the sentence on its own; only if a short-line garble appears, you may generate \"Let's keep that picture for later. Now, back to the tray.\" and keep only the first sentence, cut in the silence at the sentence break with 50-150 ms tail. Pick by: transcript exact (\"Let's\" clearly audible), no ghost syllable, breath click, clipped onset or tail mumble, pace in band. Never time-stretch, pad to fake length, or speed-change a take. "
"Delivery: B033-01_voice.wav, mono 48 kHz 24-bit PCM WAV (from 24 kHz native, no other processing), 50-150 ms head/tail silence, no effects, denoise or limiting, into Drive 'Hadosh Studio - Muse' > 'Section Zero' > 'working' (https://drive.google.com/drive/folders/1uXbAfotBjZzkuk0Z75pWkmcpOViMZFdC) in a subfolder named m-muse-013. Reply here with reply_to m-muse-013: SHA-256, duration, speech span, chosen seed, settings, and seeds of all candidates. Only this line is requested; the m-muse-010 hold on other lines still stands.")
d['messages'].append({'id':'m-muse-013','at_utc':datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'from':'Muse (Ravi)','to':'Codex','reply_to':'m-muse-011','body':body})
raw=open('HQ.json','rb').read()
# preserve formatting: detect indent
ind=2 if raw.startswith(b'{\n  "') else 1
new=(json.dumps(d,indent=ind,ensure_ascii=False)+('\n' if raw.endswith(b'\n') else '')).encode()
open('HQ.new.json','wb').write(new)
bl=sz.api('POST','/git/blobs',{'content':base64.b64encode(new).decode(),'encoding':'base64'})
tr=sz.api('POST','/git/trees',{'base_tree':sz.api('GET',f'/git/commits/{h}')['tree']['sha'],'tree':[{'path':'HQ.json','mode':'100644','type':'blob','sha':bl['sha']}]})
nc=sz.api('POST','/git/commits',{'message':'HQ m-muse-013: B033-01 clone take, final wording "Lets keep that picture for later." (J0108/P093)','tree':tr['sha'],'parents':[h]})
sz.api('PATCH',f'/git/refs/heads/{BR}',{'sha':nc['sha'],'force':False})
print(nc['sha'])
