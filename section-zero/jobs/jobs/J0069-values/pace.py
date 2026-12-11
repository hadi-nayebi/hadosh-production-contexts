import sys,re,subprocess,json
def syl(w):
    w=w.lower().strip(".,?!’'\""); 
    if not w: return 0
    w=re.sub(r"’s$|'s$","",w)
    g=re.findall(r'[aeiouy]+',w); n=len(g)
    if w.endswith('e') and not w.endswith(('le','ee','ye')) and n>1: n-=1
    return max(1,n)
def speech_time(f):
    o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','silencedetect=n=-40dB:d=0.15','-f','null','-'],capture_output=True,text=True).stderr
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
    st=[float(x) for x in re.findall(r'silence_start: (-?[\d.]+)',o)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
    sil=sum((en[i] if i<len(en) else d)-max(0,st[i]) for i in range(len(st)))
    return d-sil,d
def pace(f,text):
    s=sum(syl(w) for w in text.split()); t,d=speech_time(f); return s,round(t,2),round(d,2),round(s/t,2)
if __name__=='__main__': print(pace(sys.argv[1],sys.argv[2]))
