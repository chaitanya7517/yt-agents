// Like image_loop.js, but keeps every image as a PNG blob in the page (no per-image download, which the pane blocks)
// and then saves ALL of them in ONE store-only zip: window.__zip('<EP>_images.zip').
// Replace the P placeholder below with {suffix, images:[[NAME, prompt], ...]}. Progress: JSON.stringify({log:__p.log,done:__p.done,running:__p.running})
// Re-run only some names: set P.images to those entries (blobs already in window.__p.blobs are kept).
const P = __P__;
const prev = (window.__p && window.__p.blobs) || {};
window.__p = {log: [], done: 0, running: true, stop: false, blobs: prev};
const sleep = ms => new Promise(r => setTimeout(r, ms));
const REFUSED = /madad nahin|nahin kar sakta|samajh se baahar|can't help|cannot help|unable to create|I can't create/i;
function fill(text) {               // DOM fill: execCommand loses Devanagari after a newline
  const ed = document.querySelector('rich-textarea .ql-editor');
  while (ed.firstChild) ed.removeChild(ed.firstChild);
  for (const line of text.split('\n')) { const p = document.createElement('p'); p.textContent = line; ed.appendChild(p); }
  ed.dispatchEvent(new Event('input', {bubbles: true})); ed.focus();
}
(async () => {
  for (const [name, body] of P.images) {
    if (__p.stop) break;
    for (let attempt = 0; attempt < 2; attempt++) {
      try {
        const before = document.querySelectorAll('model-response').length;
        fill('Image banao: ' + body + ' ' + P.suffix);
        await sleep(1000);
        document.querySelector('button[aria-label="Send message"]')?.click();
        await sleep(3000);
        if (document.querySelectorAll('model-response').length === before)
          document.querySelector('button[aria-label="Send message"]')?.click();
        let img = null, refused = false;
        for (let i = 0; i < 100; i++) {
          await sleep(2000);
          const rs = document.querySelectorAll('model-response'); if (rs.length <= before) continue;
          const r = rs[rs.length - 1];
          const im = [...r.querySelectorAll('img')].find(x => x.naturalWidth > 500 && x.complete);
          if (im) { img = im; break; }
          if (i > 8 && REFUSED.test(r.innerText)) { refused = true; break; }
        }
        if (!img) { __p.log.push(name + (refused ? ': REFUSED' : ': NO IMAGE') + ' try' + attempt); continue; }
        await sleep(2500);
        const c = document.createElement('canvas'); c.width = img.naturalWidth; c.height = img.naturalHeight;
        c.getContext('2d').drawImage(img, 0, 0);
        __p.blobs[name] = await new Promise(res => c.toBlob(res, 'image/png'));
        __p.log.push(name + ': ok ' + img.naturalWidth + 'x' + img.naturalHeight); __p.done++;
        await sleep(2000); break;
      } catch (e) { __p.log.push(name + ': ERR ' + e); }
    }
  }
  __p.running = false;
})();
// ---- one store-only zip of all blobs ----
window.__zip = async (zipName, blobs = window.__p.blobs) => {
  const T = new Uint32Array(256).map((_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; });
  const crc = u => { let c = 0xFFFFFFFF; for (let i = 0; i < u.length; i++) c = T[(c ^ u[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };
  const parts = [], central = []; let off = 0;
  for (const [n, b] of Object.entries(blobs)) {
    const data = new Uint8Array(await b.arrayBuffer()), name = new TextEncoder().encode(n.endsWith('.png') || n.includes('.') ? n : n + '.png');
    const cr = crc(data), h = new DataView(new ArrayBuffer(30));
    h.setUint32(0, 0x04034b50, true); h.setUint16(4, 20, true); h.setUint32(14, cr, true);
    h.setUint32(18, data.length, true); h.setUint32(22, data.length, true); h.setUint16(26, name.length, true);
    parts.push(h.buffer, name, data);
    const c = new DataView(new ArrayBuffer(46));
    c.setUint32(0, 0x02014b50, true); c.setUint16(4, 20, true); c.setUint16(6, 20, true); c.setUint32(16, cr, true);
    c.setUint32(20, data.length, true); c.setUint32(24, data.length, true); c.setUint16(28, name.length, true); c.setUint32(42, off, true);
    central.push(c.buffer, name); off += 30 + name.length + data.length;
  }
  const csize = central.reduce((s, x) => s + (x.byteLength || x.length), 0), e = new DataView(new ArrayBuffer(22));
  const cnt = Object.keys(blobs).length;
  e.setUint32(0, 0x06054b50, true); e.setUint16(8, cnt, true); e.setUint16(10, cnt, true); e.setUint32(12, csize, true); e.setUint32(16, off, true);
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([...parts, ...central, e.buffer], {type: 'application/zip'}));
  a.download = zipName; document.body.appendChild(a); a.click();
  return cnt + ' files';
};
