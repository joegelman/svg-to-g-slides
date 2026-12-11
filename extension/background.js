// SVG to Slides — service worker.
// Its only job: when an existing install updates across a release with
// something worth announcing, leave a flag for the content script, which
// shows a one-time "What's new" card inside Slides. A fresh install gets a
// different flag: first-run.js asks once, after the first insert, how the
// person found the extension (see that file).
const ANNOUNCE = '1.4.2'; // bump when a release deserves the card again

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
