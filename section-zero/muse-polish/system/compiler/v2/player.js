// GitHub Pages adapter. Resolve a project pointer without copying a second timeline.
// The host can pin and cache each asset independently by its Git blob ID.
(() => {
  'use strict';
  async function read(url) {
    let err;
    for (let i = 0; i < 4; i++) {
      try {
        const result = await fetch(url, {credentials:'omit'});
        if (result.ok) return result;
        err = new Error(result.status + ' · ' + new URL(url).pathname.split('/').pop());
        if (result.status === 404 && i > 0) break;
      } catch (e) { err = e; }
      await new Promise(ok => setTimeout(ok, 400 * 2 ** i + Math.random() * 220));
    }
    throw err;
  }
  window.MuseScene = {
    read,
    async resolveIncludes(pointer, sceneUrl) {
      const root = new URL(pointer.project, sceneUrl);
      if (root.origin !== new URL(sceneUrl).origin || !root.href.endsWith('/')) throw Error('Invalid project root');
      const files = new Map(), assets = Object.create(null);
      const active = new Map();
      function link(name, parent = 'video.json'){
        const url = new URL(name, new URL(parent, root));
        if (!url.href.startsWith(root.href)) throw Error('Outside project: '+name);
        return decodeURIComponent(url.href.slice(root.href.length));
      }
      function unit(name) {
        if (!active.has(name)) active.set(name, (async () => {
          const response = await read(new URL(name, root));
          const source = await response.text();
          const data = JSON.parse(source);
          files.set(name, new Blob([source], {type:'application/json'}));
          for (const entry of Object.values(data.assets || {})) {
            const path = link(entry.src,name);
            if (!path.startsWith('assets/') || /\.(mp4|webm|mov|avi|m4v)$/i.test(path)) throw Error('Unsupported input '+path);
            assets[path] = {src:new URL(path,root).href};
          }
          return data;
        })());
        return active.get(name);
      }
      const [html, film] = await Promise.all([read(new URL('index.html',root)).then(r=>r.text()),unit('video.json')]);
      await Promise.all(film.units.map(async entry=>{
        const file = link(entry.src);
        const scene = await unit(file);
        await Promise.all((scene.layerFiles || []).map(p=>unit(link(p,file))));
      }));
      return {html,files,assets,label:pointer.label,title:film.title,revision:film.revision};
    }
  };
})();
