// SVG to Slides — one-time "how did you find us?" card for new installs.
// background.js leaves a flag on a fresh store install. After the first
// insert that Slides confirms, this card asks once, then never again. Each
// answer is a link: tapping it opens svgslid.es/hello in a new tab, which
// records that one answer. Nothing is sent unless the person taps. Closing
// the card ends it too. The flag lives in chrome.storage.local.
(() => {
  const FONT = "'Google Sans', Roboto, Arial, sans-serif";
  const KEY = 'firstRun';
  const VERSION = encodeURIComponent(chrome.runtime.getManifest().version);
  const TAG = 'utm_source=extension&utm_medium=first_run';
  const ANSWERS = [
    ['colleague', 'A colleague or friend'],
    ['team_admin', 'My team or IT'],
    ['web_store', 'Web Store search'],
    ['search', 'A search engine'],
    ['ai_assistant', 'An AI assistant'],
    ['other', 'Somewhere else'],
  ];

  if (!chrome.storage || !chrome.storage.local) return;

  function el(tag, attrs = {}, ...kids) {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    n.append(...kids);
    return n;
  }

  function show() {
    const r = (typeof SB !== 'undefined' && SB.visibleWorkspaceRect) ? SB.visibleWorkspaceRect()
      : { left: 0, top: 0, right: innerWidth, bottom: innerHeight };
    const host = el('div', { id: 'svg2slides-first-run' });
    const root = host.attachShadow({ mode: 'open' });
    const style = document.createElement('style');
    style.textContent = `
      .c { position: fixed; z-index: 2147483000; width: 320px; box-sizing: border-box;
           background: #fff; color: #1f1f1f; border-radius: 16px; padding: 16px 16px 14px;
           font: 400 13px/19px ${FONT};
           box-shadow: 0 1px 3px rgba(60,64,67,.3), 0 4px 8px 3px rgba(60,64,67,.15);
           animation: in .18s ease-out; }
      @keyframes in { from { opacity: 0; transform: translateY(8px); } }
      @media (prefers-reduced-motion: reduce) { .c { animation: none; } }
      .t { font: 500 18px/24px ${FONT}; margin: 0 24px 4px 0; }
      p { margin: 0 0 12px; color: #444746; }
      .chips { display: flex; flex-wrap: wrap; gap: 6px; }
      .chip { font: 500 12.5px/1 ${FONT}; height: 30px; padding: 0 12px; border-radius: 8px;
              border: 1px solid #c4c7c5; color: #1f1f1f; display: inline-flex; align-items: center;
              text-decoration: none; }
      .chip:hover { background: #f1f4f8; border-color: #747775; }
      .chip:focus-visible { outline: 2px solid #0b57d0; outline-offset: 2px; }
      .note { font-size: 12px; line-height: 17px; margin: 10px 0 0; color: #5e5e5e; }
      .x { position: absolute; top: 10px; right: 10px; width: 28px; height: 28px; border-radius: 14px;
           display: flex; align-items: center; justify-content: center; cursor: pointer; color: #444746;
           font-size: 18px; line-height: 1; }
      .x:hover { background: rgba(68,71,70,.08); }`;
    const close = el('div', { class: 'x', role: 'button', 'aria-label': 'Close' }, '×');
    const chips = el('div', { class: 'chips', role: 'group', 'aria-label': 'How you found SVG to Slides' });
    const dismiss = () => host.remove();
    for (const [key, label] of ANSWERS) {
      const a = el('a', { class: 'chip', target: '_blank', rel: 'noopener',
        href: `https://svgslid.es/hello?a=${key}&v=${VERSION}&${TAG}` }, label);
      a.addEventListener('click', () => setTimeout(dismiss, 0));
      chips.append(a);
    }
    const card = el('div', { class: 'c', role: 'dialog', 'aria-label': 'How did you find SVG to Slides?' },
      close,
      el('div', { class: 't' }, 'Your first graphic is in.'),
      el('p', {}, 'One quick question: how did you find SVG to Slides?'),
      chips,
      el('div', { class: 'note' }, 'Tapping an answer opens svgslid.es in a new tab to record it. Nothing else is sent.'));
    root.append(style, card);
    card.style.left = Math.max(12, r.left + 16) + 'px';
    card.style.bottom = Math.max(12, innerHeight - r.bottom + 16) + 'px';
    // Clicks on the card must not move focus out of Slides.
    card.addEventListener('mousedown', (e) => { if (!e.target.closest('a')) e.preventDefault(); });
    close.addEventListener('click', dismiss);
    document.documentElement.appendChild(host);
  }

  // Asked in a pause, never mid-flow: not while the icon finder or the
  // editor is open (placing icons counts as inserting, so the card used to
  // land over the finder after the first one), and only once the person
  // has stopped clicking and typing for a moment.
  let lastInput = performance.now();
  const note = () => { lastInput = performance.now(); };
  ['pointerdown', 'keydown', 'wheel'].forEach((t) => document.addEventListener(t, note, true));
  const busyUi = () => (self.SVG2S_ICONS && self.SVG2S_ICONS.isOpen()) || (self.SVG2S_EDIT && self.SVG2S_EDIT.isOpen());
  function showWhenQuiet(tries = 0) {
    if (document.getElementById('svg2slides-rate') || document.getElementById('svg2slides-whats-new')) return;
    if (tries < 600 && (busyUi() || performance.now() - lastInput < 2500)) { setTimeout(() => showWhenQuiet(tries + 1), 500); return; }
    if (!busyUi()) show();
  }

  // content.js fires this after Slides confirms an insert.
  document.addEventListener('svg2slides:success', () => {
    chrome.storage.local.get(KEY, (got) => {
      if (!got[KEY]) return;
      chrome.storage.local.remove(KEY); // ask once, whatever happens next
      setTimeout(showWhenQuiet, 1500); // let the inserted shapes settle first
    });
  });
})();
