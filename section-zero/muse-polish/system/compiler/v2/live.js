'use strict';
// Transport and controls for the existing branch-aware Pages launcher.
// All assets stay separate. Send a folder of typed files to the very same
// isolated HTML player that opens the local project.
window.MuseLive = {
  async start({spec,sceneUrl,badge}) {
    const boot=document.getElementById('boot');
    const origin=new URL(sceneUrl).origin;
    const entries=Object.entries(spec.assets), count=entries.length;
    const version=new URL(sceneUrl).pathname.match(/\/([a-f0-9]{40})\//)?.[1]?.slice(0,7);
    document.title=spec.title || document.title;
    document.getElementById('ver').style.display='none';
    boot.innerHTML='<main style="width:min(31em,100%);margin:auto"><div id="source" style="font-size:.83em;color:#bfe1da"></div><h1 style="font-size:1.4em;line-height:1.28;margin:1em 0"></h1><progress style="width:100%;accent-color:#95ddd0" aria-label="Loading"></progress><p role="status" style="margin:.45em 0;font-size:.9em"></p><button type="button" hidden style="padding:12px 24px;font:inherit">Try again</button></main>';
    const label=[spec.label,version||'Latest version unconfirmed'].filter(Boolean).join(' · ');
    boot.querySelector('#source').textContent=label;
    boot.querySelector('h1').textContent=spec.title||'Loading';
    const meter=boot.querySelector('progress'), status=boot.querySelector('p');
    meter.max=count||1; meter.value=0;
    const fail=err=>{
      window.museError=String(err.message||err);
      boot.style.display='flex';
      status.textContent='Could not load this project. '+window.museError;
      const retry=boot.querySelector('button');
      retry.hidden=false;retry.onclick=()=>location.reload();
    };
    const badgeHost=document.createElement('div');
    badgeHost.id='ml-badge';
    badgeHost.hidden=true;
    badgeHost.append(badge);
    document.body.append(badgeHost);
    const iframe=document.createElement('iframe');
    iframe.title=spec.title||'Film';
    iframe.setAttribute('sandbox','allow-scripts');
    iframe.allow='fullscreen; autoplay';
    iframe.allowFullscreen=true;
    iframe.style.cssText='position:fixed;inset:0;width:100%;height:100%;border:none;background:#000';
    document.body.prepend(iframe);
    const options=Object.fromEntries(new URLSearchParams(location.search));
    const send=data=>iframe.contentWindow.postMessage(data,'*');
    let projectSent=false;
    const frameLoaded=new Promise(resolve=>{
      window.addEventListener('message',e=>{
        if(e.source!==iframe.contentWindow) return;
        if(e.data?.type==='project:waiting') resolve();
        if(e.data?.type==='project:ready' && projectSent){
          boot.style.display='none';window.museReady=true;
          iframe.focus();
        }
        if(e.data?.type==='project:failed')fail(e.data.error);
      });
    });
    iframe.srcdoc=spec.html;
    let next=0,done=0,failed=false;
    const worker=async()=>{
      while(next<count && !failed){
        const [path,record]=entries[next++];
        if (new URL(record.src).origin!==origin) throw Error('Unexpected media host');
        const binary=await window.projectMedia(path,record.src);
        spec.files.set(path,binary);
        meter.value=++done;
        status.textContent='Loading '+done.toLocaleString()+' of '+count.toLocaleString()+' files';
      }
    };
    try {
      status.textContent='Loading artwork and sound…';
      await Promise.all(Array.from({length:10},worker));
      status.textContent='Preparing the timeline…';
      const timeout=new Promise((_,reject)=>setTimeout(()=>reject(Error('Player did not start')),15000));
      await Promise.race([frameLoaded,timeout]);
      projectSent=true;
      send({type:'project:files',files:spec.files,options,label});
      spec.files.clear();
      new MutationObserver(()=>{
        if(badge.classList.contains('old'))send({type:'project:update',label:'New edit available · Reload'});
      }).observe(badge,{attributes:true,attributeFilter:['class']});
    }catch(e){failed=true;fail(e)}
  }
};
