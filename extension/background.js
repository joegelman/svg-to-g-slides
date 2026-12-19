// SVG to Slides — service worker.
// When an existing install updates across a release with something worth
// announcing, it leaves a flag for the content script, which shows a
// one-time "What's new" card inside Slides. It also fetches the icon
// finder's searches (below). A fresh install gets a
// different flag: first-run.js asks once, after the first insert, how the
// person found the extension (see that file).
const ANNOUNCE = '1.4.3'; // bump when a release deserves the card again

function older(a, b) {
  const pa = String(a).split('.').map(Number);
  const pb = String(b).split('.').map(Number);
  for (let i = 0; i < Math.max(pa.length, pb.length); i++) {
    const d = (pa[i] || 0) - (pb[i] || 0);
    if (d) return d < 0;
  }
  return false;
}

chrome.runtime.onInstalled.addListener(({ reason, previousVersion }) => {
  if (reason === 'update' && previousVersion && older(previousVersion, ANNOUNCE)) {
    chrome.storage.local.set({ whatsNew: ANNOUNCE });
  }
  if (reason === 'install') chrome.storage.local.set({ firstRun: Date.now() });
});

// Unpacked (developer) copies only: let the page ask for a reload of the
// extension, so a new build on disk can be picked up without opening
// chrome://extensions. A store install has an update_url and ignores this.
chrome.runtime.onMessage.addListener((msg) => {
  if (msg && msg.dev === 'reload' && !chrome.runtime.getManifest().update_url) chrome.runtime.reload();
});

// Store installs only: when the extension is removed, Chrome opens a short page on
// svgslid.es that asks one optional question about why. The address carries only the
// version number. Unpacked (developer) copies have no update_url and skip this.
if (chrome.runtime.getManifest().update_url && chrome.runtime.setUninstallURL) {
  chrome.runtime.setUninstallURL('https://svgslid.es/uninstalled?v=' + encodeURIComponent(chrome.runtime.getManifest().version));
}

// The icon finder's searches (icon-finder.js): public svgslid.es API, no
// cookies; only its /api/icons/ paths.
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (!msg || typeof msg.icons !== 'string' || !/^\/api\/icons\/[\w\-/?=&%.,+:]*$/.test(msg.icons)) return undefined;
  fetch('https://svgslid.es' + msg.icons, { credentials: 'omit' })
    .then((r) => (r.ok ? r.json() : Promise.reject(new Error('HTTP ' + r.status))))
    .then((json) => sendResponse({ ok: true, json }))
    .catch((e) => sendResponse({ ok: false, error: String(e) }));
  return true;
});
