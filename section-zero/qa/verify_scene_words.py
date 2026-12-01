from pathlib import Path
import json,threading,http.server,functools,os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
if root.name=='qa':root=root.parent
else:root=root/'film'
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)));threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME_BIN','chromium'),args=['--no-sandbox']);p=b.new_page(viewport={'width':1280,'height':720});p.goto(f'http://127.0.0.1:{srv.server_port}');p.wait_for_function('filmPlayer.ready || document.querySelector("#message").textContent.length')
 assert p.evaluate('filmPlayer.ready'),p.locator('#message').text_content()
 result=p.evaluate("""() => {
 const all=[...document.querySelectorAll('[data-item]')],words=all.filter(n=>n.dataset.item.startsWith('idea-'));
 const props=all.filter(n=>!words.includes(n)&&!n.querySelector('[data-item]')&&!['table-grain','workshop','fixed-tray','tray-light-mask','window-reflection'].includes(n.dataset.item)&&n.closest('[data-item="tabletop"]'));
 const backdrop=document.querySelector('[data-item=workshop]');const stack=document.createElement('div');stack.style.cssText='position:absolute;left:588px;top:330px;width:112px;height:73px;pointer-events:none';backdrop.append(stack);stack.dataset.item='painted-book-stack';const openBookCheck=props.concat(stack);let hits={}, checks=0,active=0,seen={},min=Infinity; const on=n=>{for(let a=n;a&&a.dataset.item;a=a.parentElement){let s=getComputedStyle(a);if(s.display==='none'||+s.opacity===0)return false}return true};
 for(let f=0;f<3827;f++){filmPlayer.seek(f/30);let word=words.find(on);if(!word)continue;active++;let a=word.getBoundingClientRect();seen[word.dataset.item]=(seen[word.dataset.item]||0)+1;
 for(let other of openBookCheck){if(other===stack&&f/30>22.27)continue;if(!on(other)||other.dataset.item==='rail'&&f/30<=39.0666667)continue;let b=other.getBoundingClientRect();if(!b.width||!b.height)continue;checks++;let dx=Math.max(b.left-a.right,a.left-b.right),dy=Math.max(b.top-a.bottom,a.top-b.bottom);min=Math.min(min,Math.hypot(Math.max(dx,0),Math.max(dy,0)));if(dx<0&&dy<0){let id=word.dataset.item+' / '+other.dataset.item;(hits[id]??=[]).push(f)}}}
 return {frames:3827,active,checks,minimumGap:min,seen,hits:Object.fromEntries(Object.entries(hits).map(([k,v])=>[k,[v[0],v.at(-1),v.length]]))}}""")
 print(result);(root/'qa/ceramic-clearance.json').write_text(json.dumps(result,indent=2));b.close()

assert len(result['seen'])==16 and not result['hits'],result
