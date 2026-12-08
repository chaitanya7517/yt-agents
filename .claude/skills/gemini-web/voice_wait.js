// Poll this every ~60 s after voice_send.js. Returns READY + Gemini's note (length, voice name) or WAITING / REFUSED.
const n = document.querySelectorAll('button[aria-label="Download track"]').length;
const last = [...document.querySelectorAll('model-response')].pop()?.innerText || '';
if (n > window.__v.before) 'READY tracks=' + n + ' | ' + last.slice(-300);
else if (/madad nahin|nahin kar sakta|can't help|cannot/i.test(last) && Date.now() - window.__v.t0 > 20000) 'REFUSED | ' + last.slice(-200);
else 'WAITING ' + Math.round((Date.now() - window.__v.t0) / 1000) + 's';
