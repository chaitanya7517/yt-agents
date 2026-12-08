// Voice in Gemini (javascript tool on the channel's voice chat). Replace __PROMPT__ (from voice.yaml) and __SCRIPT__.
// Remembers how many audio tracks exist now, so voice_wait.js can tell when the new one is ready.
window.__v = {before: document.querySelectorAll('button[aria-label="Download track"]').length, t0: Date.now()};
const ed = document.querySelector('rich-textarea .ql-editor');
ed.focus(); document.execCommand('insertText', false, `__PROMPT__\n\nScript:\n__SCRIPT__`);
await new Promise(r => setTimeout(r, 800));
document.querySelector('button[aria-label="Send message"]')?.click();
await new Promise(r => setTimeout(r, 3000));
if (!document.querySelector('button[aria-label="Stop response"]') && document.querySelector('rich-textarea .ql-editor').innerText.trim())
  document.querySelector('button[aria-label="Send message"]')?.click();   // first click lost
'sent';
