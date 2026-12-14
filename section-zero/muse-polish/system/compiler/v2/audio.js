// Supply typed binary files even when the raw host returns text/plain. The
// compiler inside the frame remains the only audio scheduler and mixer.
(() => {
  'use strict';
  const mime = {mp3:'audio/mpeg',wav:'audio/wav',ogg:'audio/ogg',flac:'audio/flac',m4a:'audio/mp4',
    jpg:'image/jpeg',jpeg:'image/jpeg',png:'image/png',webp:'image/webp',svg:'image/svg+xml',
    avif:'image/avif',woff2:'font/woff2',json:'application/json'};
  window.projectMedia = async (path, url) => {
    const response = await window.MuseScene.read(url);
    const blob = await response.blob();
    if (!blob.size) throw Error('Empty file '+path);
    const type = mime[path.split('.').pop().toLowerCase()] || blob.type;
    return blob.slice(0,blob.size,type);
  };
})();
