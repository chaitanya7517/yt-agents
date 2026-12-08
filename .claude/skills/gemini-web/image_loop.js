// Paste into the Gemini chat page (javascript tool). Replace P with {suffix, images:[[NAME, prompt], ...]}.
// Runs in the background; read progress with: JSON.stringify(window.__p). Stop with: window.__p.stop = true
const P = __P__;
window.__p = {log: [], done: 0, running: true, stop: false};
const sleep = ms => new Promise(r => setTimeout(r, ms));
const REFUSED = /madad nahin|nahin kar sakta|samajh se baahar|can't help|cannot help|unable to create|I can't create/i;
(async () => {
  for (const [name, body] of P.images) {
    if (__p.stop) break;
    for (let attempt = 0; attempt < 2; attempt++) {
      try {
        const before = document.querySelectorAll('model-response').length;
        const ed = document.querySelector('rich-textarea .ql-editor');
        ed.focus(); document.execCommand('insertText', false, 'Image banao: ' + body + ' ' + P.suffix);
        await sleep(800);
        document.querySelector('button[aria-label="Send message"]')?.click();
        await sleep(3000);
        if (document.querySelectorAll('model-response').length === before)
          document.querySelector('button[aria-label="Send message"]')?.click();   // first click sometimes lost
        let img = null, refused = false;
        for (let i = 0; i < 90; i++) {
          await sleep(2000);
          const rs = document.querySelectorAll('model-response'); if (rs.length <= before) continue;
          const r = rs[rs.length - 1];
          const im = [...r.querySelectorAll('img')].find(x => x.naturalWidth > 800 && x.complete);
          if (im) { img = im; break; }
          if (i > 8 && REFUSED.test(r.innerText)) { refused = true; break; }
        }
        if (!img) { __p.log.push(name + (refused ? ': REFUSED' : ': NO IMAGE') + ' try' + attempt); continue; }
        await sleep(2000);
        const c = document.createElement('canvas'); c.width = img.naturalWidth; c.height = img.naturalHeight;
        c.getContext('2d').drawImage(img, 0, 0);
        const b = await new Promise(res => c.toBlob(res, 'image/png'));
        const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = name + '.png';
        document.body.appendChild(a); a.click();
        __p.log.push(name + ': ok ' + img.naturalWidth + 'x' + img.naturalHeight); __p.done++;
        await sleep(3000); break;
      } catch (e) { __p.log.push(name + ': ERR ' + e); }
    }
  }
  __p.running = false;
})();
'started ' + P.images.length;
