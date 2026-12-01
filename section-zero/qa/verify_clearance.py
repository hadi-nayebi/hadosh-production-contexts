import os,json,threading,http.server,functools
from pathlib import Path
from playwright.sync_api import sync_playwright
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(Path(__file__).resolve().parents[1])));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROME_BIN','chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1280,'height':720});pg.goto(f'http://127.0.0.1:{s.server_port}');pg.wait_for_function('window.filmPlayer?.ready',timeout=10000)
 result=pg.evaluate("""() => {
 const nodes=[...document.querySelectorAll('[data-item$="-engraving"],[data-item$="-photograph"],[data-item^="idea-"]')];
 if(nodes.length!==22)throw Error(nodes.length);
 const rail=[...document.querySelectorAll('[data-item=rail],[data-item^=tick-],[data-item^=number-]')];const railFailures={}; const failures={},counts={};let minGap=Infinity,checks=0;
 for(let frame=0;frame<3827;frame++){
 filmPlayer.seek(frame/30);
 const visible=nodes.filter(n=>{let p=n;while(p){let cs=getComputedStyle(p);if(cs.display==='none'||+cs.opacity===0)return false;p=p.parentElement}return true});
 if(frame>=Math.ceil(41.0*30)){for(const node of visible){const a=node.getBoundingClientRect();for(const ref of rail){if(+getComputedStyle(ref).opacity===0)continue;const c=ref.getBoundingClientRect();if(a.left<c.right&&a.right>c.left&&a.top<c.bottom&&a.bottom>c.top){const k=node.dataset.item+' / '+ref.dataset.item;railFailures[k]=(railFailures[k]||0)+1}}}}
 for(let i=0;i<visible.length;i++)for(let j=0;j<i;j++){
 let n=visible[i],m=visible[j],a=n.getBoundingClientRect(),c=m.getBoundingClientRect();
 let dx=Math.max(c.left-a.right,a.left-c.right),dy=Math.max(c.top-a.bottom,a.top-c.bottom);let name=n.dataset.item+' / '+m.dataset.item;
 checks++;counts[name]=(counts[name]||0)+1;minGap=Math.min(minGap,Math.hypot(Math.max(dx,0),Math.max(dy,0)));
 if(dx<0&&dy<0){let f=failures[name]||{first:frame,last:frame,n:0};f.last=frame;f.n++;failures[name]=f;}
 }}
 return {checks,frames:3827,minGap,failures,counts,railFailures};
 }""");print(json.dumps(result));(Path(__file__).parent/'clearance.json').write_text(json.dumps(result,indent=2));b.close();assert not result['failures'] and not result['railFailures'],result
