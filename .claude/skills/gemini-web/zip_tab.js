// Save files from Gemini with NO Save window (Claude in Chrome = the owner's Brave). Proven 15 Dec 2026.
// Brave allows ONE script download per tab, then blocks silently: so every zip gets its own FRESH tab.
// Blobs travel between tabs of gemini.google.com with BroadcastChannel.

// 1) FRESH tab (navigate newTab:true to gemini.google.com/u/1/app), one per zip:
new BroadcastChannel('zip').onmessage=e=>{const a=document.createElement('a');a.href=URL.createObjectURL(e.data.blob);a.download=e.data.name;document.body.appendChild(a);a.click();window.__got=e.data.blob.size;};'listening';

// 2) VOICE tab, after the take is ready (last response only; the page shows a limited number of old players, do not count them):
const v=[...document.querySelectorAll('model-response')].pop().querySelector('video,audio');
const bl=await (await fetch(v.currentSrc||v.src,{credentials:'include'})).blob();
new BroadcastChannel('voice').postMessage({name:'Q02_voice.wav',blob:bl});

// 3) IMAGE tab: receive the voice (run this BEFORE step 2), then make the zip:
window.__vo={};new BroadcastChannel('voice').onmessage=e=>{window.__vo[e.data.name]=e.data.blob;};
window.__zip=async(files,name)=>{const T=new Uint32Array(256).map((_,n)=>{for(let k=0;k<8;k++)n=n&1?0xEDB88320^(n>>>1):n>>>1;return n>>>0;});const crc=b=>{let c=~0;for(let i=0;i<b.length;i++)c=T[(c^b[i])&255]^(c>>>8);return(~c)>>>0;};const parts=[],cd=[];let off=0;for(const[n,bl]of Object.entries(files)){const b=new Uint8Array(await bl.arrayBuffer()),fn=new TextEncoder().encode(n),c=crc(b);const h=new DataView(new ArrayBuffer(30));h.setUint32(0,0x04034b50,true);h.setUint16(4,20,true);h.setUint32(14,c,true);h.setUint32(18,b.length,true);h.setUint32(22,b.length,true);h.setUint16(26,fn.length,true);parts.push(h.buffer,fn,b);const d=new DataView(new ArrayBuffer(46));d.setUint32(0,0x02014b50,true);d.setUint16(4,20,true);d.setUint16(6,20,true);d.setUint32(16,c,true);d.setUint32(20,b.length,true);d.setUint32(24,b.length,true);d.setUint16(28,fn.length,true);d.setUint32(42,off,true);cd.push(d.buffer,fn);off+=30+fn.length+b.length;await new Promise(r=>setTimeout(r,10));}const cs=cd.reduce((s,x)=>s+x.byteLength,0);const e=new DataView(new ArrayBuffer(22));const k=Object.keys(files).length;e.setUint32(0,0x06054b50,true);e.setUint16(8,k,true);e.setUint16(10,k,true);e.setUint32(12,cs,true);e.setUint32(16,off,true);const z=new Blob([...parts,...cd,e.buffer],{type:'application/zip'});new BroadcastChannel('zip').postMessage({name,blob:z});return z.size;};
// file names inside the zip: KEY.png / NAME.wav
const f={};for(const[k,b]of Object.entries(window.__p.blobs))f[k+'.png']=b;Object.assign(f,window.__vo);
await window.__zip(f,'Q02_all.zip');   // returns the size in bytes

// 4) laptop: python -I .claude/skills/gemini-web/grab_zip.py <size> episodes/<ch>/<ep>     (finds <uuid>.tmp by its exact size)
