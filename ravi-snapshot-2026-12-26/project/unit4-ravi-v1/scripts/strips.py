import subprocess as sp, os
FILM='../cut16-build/out/Direction-Units-01-06-Cut-16.mp4'; V='deliver/Unit-04-Ravi-v1.mp4'
# (name, orig_frame, out_frame)
items=[('C1-names-shrink',10,10),('C1-names-grow',571,571),('C2-readout',29,29),('C2-digit3',239,239),
('C4-flash-keep',711,694),('C6-glow-close',1067,1058),('C7-size-highlight',1374,1357),('C3-grid-exit',1761,1744)]
os.makedirs('deliver/strips',exist_ok=True)
for name,orig,out in items:
    for tag,src,idx in [('before',FILM,8249+orig-1),('after',V,out-1)]:
        sp.run(['ffmpeg','-v','error','-y','-i',src,'-vf',f'select=eq(n\\,{idx}),scale=640:360','-frames:v','1',f'deliver/strips/{name}-{tag}.png'],check=True)
    sp.run(['ffmpeg','-v','error','-y','-i',f'deliver/strips/{name}-before.png','-i',f'deliver/strips/{name}-after.png',
      '-filter_complex','[0][1]hstack,drawtext=text=BEFORE:x=10:y=10:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.6,drawtext=text=AFTER:x=650:y=10:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.6',
      f'deliver/strips/{name}.png'],check=True)
print('strips done')
