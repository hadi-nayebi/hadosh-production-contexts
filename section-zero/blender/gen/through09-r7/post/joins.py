"""Audit the exact splice neighborhoods of each final film against the standalone."""
from assembly import *
import numpy as np
def frames(movie,index):
    cmd=FF+['-threads','1','-ss',f'{index/30:.9f}','-i',movie,'-map','0:v','-an','-frames:v','4','-pix_fmt','yuv420p','-c:v','rawvideo','-threads','1','-f','rawvideo','-']
    data=subprocess.check_output(cmd)
    return np.frombuffer(data,dtype=np.uint8).reshape(4,1080,1280)
def mad(a,b):
    return float(np.mean(np.abs(a[:720].astype(np.int16)-b[:720])))
def main():
    solo=Path('Direction-Unit-09-R7.mp4')
    result={}
    for f,cuts in [(Path('Direction-Units-01-09-R7-Review.mp4'),(22386,23386)),(Path('Direction-Units-01-09-R7.mp4'),(22258,23508))]:
        checks=[]
        for c in cuts:
            original=frames(solo,c-FIRST-2)
            actual=frames(f,c-2)
            pairs=[mad(original[i],actual[i]) for i in range(4)]
            prev=[mad(original[i],original[i+1]) for i in range(3)]
            now=[mad(actual[i],actual[i+1]) for i in range(3)]
            if f.name.endswith('-Review.mp4'):
                check(max(pairs)<8,'Large luma error around review splice')
            else: check(np.array_equal(actual,original),'Lossless join differs')
            checks.append(dict(first_frame_zero_based=c,mean_absolute_luma_error=pairs,source_steps=prev,output_steps=now))
        result[f.name]=checks
    doc=json.dumps(result,indent=2)+'\n'
    Path('R7-Joins.json').write_text(doc)
    print(doc)
if __name__=='__main__':main()
