// Get pictures out WITHOUT any download / Save window: show each picture in 4 big pieces and screenshot each piece.
// Needs window.__p.blobs (image_loop keeps them: {name: PNG blob}). Run once in the Gemini page (Claude in Chrome).
// Then for every picture k and piece q=0..3: `(await __tile(k,q))[0]` + computer screenshot (the file path is in the result).
// Returns [box width, box height, dpr, page width, page height]; join_tiles.py needs box width / page width.
const K = Object.keys(__p.blobs);
window.__tile = async (k, q) => {
  document.getElementById('__t')?.remove();
  const bm = await createImageBitmap(__p.blobs[K[k]]), r = devicePixelRatio;
  const w = Math.min(innerWidth, Math.floor(innerHeight * 16 / 9)), h = Math.round(w * 9 / 16);
  const c = document.createElement('canvas'); c.id = '__t'; c.width = Math.round(w * r); c.height = Math.round(h * r);
  c.style = `position:fixed;left:0;top:0;width:${w}px;height:${h}px;z-index:2147483647`;
  const x = c.getContext('2d'), W = c.width * 2, H = c.height * 2; x.imageSmoothingQuality = 'high';
  x.translate(-(q % 2) * c.width, -(q >> 1) * c.height); x.translate(0, H); x.rotate(-Math.PI / 2);
  x.drawImage(bm, 0, 0, H, W); document.body.append(c);
  await new Promise(s => setTimeout(s, 400)); return [w, h, r, innerWidth, innerHeight];
};
K.join();
