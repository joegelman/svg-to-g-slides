// SVG to Slides — one-time "rate it" card.
// Asks for a Chrome Web Store rating after the extension has proved useful:
// at least 5 successful inserts, at least 3 days after the first one. It asks
// at most twice ("Not now" waits for 5 more inserts and 3 more days), never
// while the What's new card is due, and never again after "Rate it" or
// "Don't ask again". Everything is kept in chrome.storage.local on this
// computer; nothing is sent anywhere unless the person clicks a link.
(() => {
  const FONT = "'Google Sans', Roboto, Arial, sans-serif";
  // Fixed labels so the store dashboard and site analytics can tell these
  // visits came from the card; /hello also records the extension version.
  const TAG = 'utm_source=extension&utm_medium=rate_card';
  const VERSION = encodeURIComponent(chrome.runtime.getManifest().version);
  const REVIEWS = 'https://chromewebstore.google.com/detail/svg-to-slides/bdhhnakellmdnbgbdokiojipaebdeioi/reviews?' + TAG;
  const HELLO = 'https://svgslid.es/hello?v=' + VERSION + '&' + TAG;
  // "Copy link to share": the store page with its own fixed label, so shared
  // installs show up as source "extension", medium "share" in the dashboard.
  const SHARE = 'https://chromewebstore.google.com/detail/svg-to-slides/bdhhnakellmdnbgbdokiojipaebdeioi?utm_source=extension&utm_medium=share';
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

  // Five stars: gray outlines with blue fills that pop in one by one, and a
  // small wave while the pointer is on "Rate it". Once they have settled,
  // hovering a star fills it and the ones before it and empties the rest.
  // The row is a link to the reviews page, same as "Rate it"; the store
  // doesn't take a preset rating, so every star goes to the same place.
  const STAR = 'M12 2.6l2.83 5.73 6.32.92-4.57 4.46 1.08 6.3L12 17.03l-5.66 2.98 1.08-6.3-4.57-4.46 6.32-.92z';
  function stars() {
    const NS = 'http://www.w3.org/2000/svg';
    const row = el('a', { class: 'stars', href: REVIEWS, target: '_blank', rel: 'noopener',
                          'aria-label': 'Rate SVG to Slides on the Chrome Web Store' });
    setTimeout(() => row.classList.add('ready'), 1000);
    for (let i = 0; i < 5; i++) {
      const svg = document.createElementNS(NS, 'svg');
      svg.setAttribute('class', 's');
      svg.setAttribute('viewBox', '0 0 24 24');
      svg.setAttribute('aria-hidden', 'true');
      svg.style.setProperty('--i', i);
      for (const cls of ['o', 'f']) {
        const p = document.createElementNS(NS, 'path');
        p.setAttribute('class', cls);
        p.setAttribute('d', STAR);
        p.setAttribute('stroke-linejoin', 'round');
        p.setAttribute('stroke', cls === 'f' ? '#0b57d0' : '#e3e3e3');
        p.setAttribute('stroke-width', '1.2');
        svg.append(p);
      }
      row.append(svg);
    }
    return row;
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
      .stars { display: inline-flex; gap: 4px; margin: 0 0 12px; border-radius: 6px; outline-offset: 3px; }
      .stars:focus-visible { outline: 2px solid #0b57d0; }
      .s { width: 28px; height: 28px; overflow: visible; display: block; transition: transform .12s ease-out; }
      .ready .s .f { animation: none; transition: opacity .12s ease-out, transform .12s ease-out; }
      .ready .s:hover { transform: scale(1.12); }
      .ready .s:hover ~ .s .f { opacity: 0; transform: scale(.5); }
      .s .o { fill: #e3e3e3; }
      .s .f { fill: #0b57d0; transform-box: fill-box; transform-origin: 50% 55%;
              animation: pop .46s cubic-bezier(.2,.9,.3,1.25) both;
              animation-delay: calc(.2s + var(--i) * 75ms); }
      @keyframes pop { 0% { opacity: 0; transform: scale(.2) rotate(-40deg); }
                       55% { opacity: 1; transform: scale(1.18) rotate(8deg); }
                       100% { opacity: 1; transform: none; } }
      .c:has(.tonal:hover) .s { animation: wave .5s ease-in-out both; animation-delay: calc(var(--i) * 55ms); }
      @keyframes wave { 40% { transform: translateY(-3px) scale(1.08); } }
      @media (prefers-reduced-motion: reduce) {
        .c, .s .f, .c:has(.tonal:hover) .s { animation: none; }
        .s, .ready .s .f { transition: none; } .ready .s:hover { transform: none; } }
      .t { font: 500 18px/24px ${FONT}; margin: 0 24px 4px 0; }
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
      .also a, .also .lnk { color: #0b57d0; text-decoration: none; cursor: pointer; }
      .also a:hover, .also .lnk:hover { text-decoration: underline; }`;
    const close = el('div', { class: 'x', role: 'button', 'aria-label': "Close and don't ask again" }, '\u00d7');
    const later = el('div', { class: 'btn text', role: 'button' }, 'Not now');
    const rate = el('a', { class: 'btn tonal', href: REVIEWS, target: '_blank', rel: 'noopener' }, 'Rate it');
    const hello = el('a', { href: HELLO, target: '_blank', rel: 'noopener' }, 'How\u2019d you find us?');
    const share = el('span', { class: 'lnk', role: 'button', tabindex: '0' }, 'Copy a link');
    share.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(SHARE); }
      catch (e) {
        const ta = el('textarea'); ta.value = SHARE; root.append(ta); ta.select();
        document.execCommand('copy'); ta.remove();
      }
      share.textContent = 'Link copied';
    });
    const starRow = stars();
    const card = el('div', { class: 'c', role: 'dialog', 'aria-label': 'Rate SVG to Slides' },
      close,
      el('div', { class: 't' }, 'Loving SVG to Slides?'),
      el('p', {}, 'Drop us a rating or review. It means a lot.'),
      starRow,
      el('div', { class: 'row' }, later, rate),
      el('div', { class: 'also' }, hello, ' (let us know!)'),
      el('div', { class: 'also' }, 'Know someone who\u2019d use it? ', share));
    root.append(style, card);
    card.style.left = Math.max(12, r.left + 16) + 'px';
    card.style.bottom = Math.max(12, innerHeight - r.bottom + 16) + 'px';
    // Clicks on the card must not move focus out of Slides.
    card.addEventListener('mousedown', (e) => { if (!e.target.closest('a')) e.preventDefault(); });
    const dismiss = () => host.remove();
    close.addEventListener('click', () => { save({ ...state, done: true }); dismiss(); });
    for (const link of [rate, starRow]) {
      link.addEventListener('click', () => { save({ ...state, done: true }); setTimeout(dismiss, 0); });
    }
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
