// SVG to Slides — one-time "rate it" card.
// Asks for a Chrome Web Store rating after the extension has proved useful:
// at least 5 successful inserts, at least 3 days after the first one. It asks
// at most twice ("Not now" waits for 5 more inserts and 3 more days), never
// while the What's new card is due, and never again after "Rate it" or
// "Don't ask again". Everything is kept in chrome.storage.local on this
// computer; nothing is sent anywhere unless the person clicks a link.
(() => {
  const FONT = "'Google Sans', Roboto, Arial, sans-serif";
  const REVIEWS = 'https://chromewebstore.google.com/detail/svg-to-slides/bdhhnakellmdnbgbdokiojipaebdeioi/reviews';
  const HELLO = 'https://svgslid.es/hello';
  const NEED = 5, WAIT_MS = 3 * 24 * 3600 * 1000, MAX_ASKS = 2;
  const KEY = 'rateAsk';
  let shownThisPage = false;

  if (!chrome.storage || !chrome.storage.local) return;

  function el(tag, attrs = {}, ...kids) {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    n.append(...kids);
    return n;
  }

  function save(state) { chrome.storage.local.set({ [KEY]: state }); }

  function show(state) {
    shownThisPage = true;
    const r = (typeof SB !== 'undefined' && SB.visibleWorkspaceRect) ? SB.visibleWorkspaceRect()
      : { left: 0, top: 0, right: innerWidth, bottom: innerHeight };
    const host = el('div', { id: 'svg2slides-rate' });
    const root = host.attachShadow({ mode: 'open' });
    const style = document.createElement('style');
    style.textContent = `
      .c { position: fixed; z-index: 2147483000; width: 300px; box-sizing: border-box;
           background: #fff; color: #1f1f1f; border-radius: 16px; padding: 16px 16px 12px;
           font: 400 13px/19px ${FONT};
           box-shadow: 0 1px 3px rgba(60,64,67,.3), 0 4px 8px 3px rgba(60,64,67,.15);
           animation: in .18s ease-out; }
      @keyframes in { from { opacity: 0; transform: translateY(8px); } }
      .t { font: 500 15px/20px ${FONT}; margin: 0 24px 6px 0; }
      p { margin: 0 0 12px; color: #444746; }
      .row { display: flex; justify-content: flex-end; gap: 8px; }
      .btn { font: 500 13px/1 ${FONT}; height: 32px; padding: 0 14px; border-radius: 16px;
             display: inline-flex; align-items: center; cursor: pointer; user-select: none; text-decoration: none; }
      .text { color: #0b57d0; } .text:hover { background: rgba(11,87,208,.08); }
      .tonal { background: #c2e7ff; color: #004a77; } .tonal:hover { filter: brightness(.97); }
      .x { position: absolute; top: 10px; right: 10px; width: 28px; height: 28px; border-radius: 14px;
           display: flex; align-items: center; justify-content: center; cursor: pointer; color: #444746;
           font-size: 18px; line-height: 1; }
      .x:hover { background: rgba(68,71,70,.08); }
      .also { font-size: 12px; line-height: 17px; margin: 10px 0 0; color: #444746; }
      .also a { color: #0b57d0; }`;
    const close = el('div', { class: 'x', role: 'button', 'aria-label': "Close and don't ask again" }, '×');
    const later = el('div', { class: 'btn text', role: 'button' }, 'Not now');
    const rate = el('a', { class: 'btn tonal', href: REVIEWS, target: '_blank', rel: 'noopener' }, 'Rate it');
    const hello = el('a', { href: HELLO, target: '_blank', rel: 'noopener' }, 'Tell us how you found it');
    const card = el('div', { class: 'c', role: 'dialog', 'aria-label': 'Rate SVG to Slides' },
      close,
      el('div', { class: 't' }, 'Is SVG to Slides saving you time?'),
      el('p', {}, 'A rating on the Chrome Web Store helps other people find it. It takes a minute.'),
      el('div', { class: 'row' }, later, rate),
      el('div', { class: 'also' }, hello, ' (one optional question).'));
    root.append(style, card);
    card.style.left = Math.max(12, r.left + 16) + 'px';
    card.style.bottom = Math.max(12, innerHeight - r.bottom + 16) + 'px';
    // Clicks on the card must not move focus out of Slides.
    card.addEventListener('mousedown', (e) => { if (!e.target.closest('a')) e.preventDefault(); });
    const dismiss = () => host.remove();
    close.addEventListener('click', () => { save({ ...state, done: true }); dismiss(); });
    rate.addEventListener('click', () => { save({ ...state, done: true }); setTimeout(dismiss, 0); });
    later.addEventListener('click', () => { save({ ...state, n: 0, first: Date.now() }); dismiss(); });
    document.documentElement.appendChild(host);
  }

  // content.js fires this after Slides confirms an insert.
  document.addEventListener('svg2slides:success', () => {
    chrome.storage.local.get([KEY, 'whatsNew'], (got) => {
      const s = Object.assign({ n: 0, first: 0, asks: 0, done: false }, got[KEY] || {});
      if (s.done) return;
      s.n += 1;
      if (!s.first) s.first = Date.now();
      const due = s.n >= NEED && Date.now() - s.first >= WAIT_MS && s.asks < MAX_ASKS;
      if (due && !got.whatsNew && !shownThisPage && !document.getElementById('svg2slides-whats-new')) {
        s.asks += 1;
        save(s);
        // Let the inserted shapes settle before the card appears.
        setTimeout(() => show(s), 1500);
      } else {
        save(s);
      }
    });
  });
})();
