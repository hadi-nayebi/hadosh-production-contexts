from render import D,frame,sp
start,end=912,1578  # Complete beats 49–51; offsets in the continuation.
def excerpt(factor,out):
 enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','30','-i','-','-ss',str(start/30),'-i',str(D/'mix.wav'),'-t',str((end-start)/30),'-map','0:v','-map','1:a','-c:v','libx264','-threads','3','-preset','fast','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(D/out)],stdin=sp.PIPE)
 for i in range(start,end):enc.stdin.write(frame(i,factor).tobytes())
 enc.stdin.close();assert enc.wait()==0
if __name__=='__main__':
 excerpt(2,'Depth-test-2x.mp4')
 excerpt(3,'Depth-reveal-3x.mp4')
