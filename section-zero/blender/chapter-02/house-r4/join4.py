"""Check each source frame before losslessly joining the render ranges."""
import json,subprocess,pathlib,hashlib
P=pathlib.Path
out=P('rev/windows')
movie=P('delivery/Direction-Chapter-02-R4-From-Houseboat-to-Wood.mp4')
files=[];rows=[]
for start in [4261,4671,5071,5501,5901,6321,6721,7111,7507,7807]:
    rows.extend(json.loads((out/f'{start}.json').read_text()))
    files.append(f"file '{start}.mp4'")
assert [j['frame']for j in rows]==list(range(4261,8107))
f=out/'windows.txt';f.write_text('\n'.join(files)+'\n')
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(f),'-i','rev/sound/Passage.flac','-map','0:v','-map','1:a','-c:v','copy','-video_track_timescale','15360','-movie_timescale','48000','-c:a','aac','-b:a','224k','-movflags','+faststart','-metadata','title=Direction • From houseboat to wood (R4)','-metadata','artist=Hadosh Academy',str(movie)],check=True)
P('rev/qa').mkdir(exist_ok=True)
P('rev/qa/pictures.sha256').write_text(''.join(f"{j['rgb']}  {j['frame']}\n" for j in rows))
print('Movie',movie,hashlib.sha256(movie.read_bytes()).hexdigest())
