// Veo clip in Gemini (Ultra /u/1/): javascript tool on a FRESH or New-chat Gemini tab. Replace __PROMPT__ and __STYLE__.
// Selects Create video + Portrait (9:16) itself, sends, returns the aspect ratio it used (tested 23 Dec 2026).
const w = ms => new Promise(r => setTimeout(r, ms));
for (let i = 0; i < 20 && !document.querySelector('button[aria-label="Upload and tools"]'); i++) await w(500);
if (!document.querySelector('[aria-label^="Aspect ratio"]')) {
  document.querySelector('button[aria-label="Upload and tools"]').click(); await w(800);
  [...document.querySelectorAll('[role=menuitemcheckbox]')].find(e => /Create video/.test(e.innerText))?.click(); await w(1500);
}
const ar = document.querySelector('button[aria-label^="Aspect ratio"]');
if (ar && !/Portrait/.test(ar.getAttribute('aria-label'))) {
  ar.click(); await w(700);
  [...document.querySelectorAll('[role=menuitemradio]')].find(e => /Portrait/.test(e.innerText))?.click(); await w(700);
}
const ed = document.querySelector('rich-textarea .ql-editor'); ed.focus();
document.execCommand('insertText', false, `__PROMPT__ __STYLE__`);
await w(800); document.querySelector('button[aria-label="Send message"]')?.click(); await w(2500);
({ar: document.querySelector('button[aria-label^="Aspect ratio"]')?.getAttribute('aria-label'),
  left: document.querySelector('rich-textarea .ql-editor').innerText.trim().length});
