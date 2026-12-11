# SVG to Slides dev log

Working notes since May 17, 2026. Newest first.

## Every outline had round corners

Thu, Dec 10, 2026 17:55

Zoom into any bordered rectangle in Slides and the corners are slightly round. Slides has no menu for line joins, so it looked like a given. It isn't. The shape data carries a join; there's just no button for it.

Probed live: prop `23` is the join (0 miter, 1 round, 2 bevel), `21` the miter limit, `24` the cap (0 flat, 1 round, 2 square). Left unset, Slides draws round joins, a miter limit of 8 and flat ends. The canvas writes all three onto the path it draws, so DevTools shows exactly what a payload did.

DevTools: a stroked star drawn with stroke-linejoin=round and stroke-miterlimit=8 because prop 23 is unset.

Every unstroked shape this extension has pasted since July 16 carries `18,0,23,0`. That pair got read as “no stroke”, and 23 was dropped whenever a stroke went on. It was the join all along.

extension/slides-bridge.js · b12b2ef:

```
-    if (paint.hasStroke) props.push(18, 1, 19, paint.stroke, 22, Math.max(1, Math.round(paint.sw * scale)));
+    if (paint.hasStroke) props.push(18, 1, 19, paint.stroke, 22, Math.max(1, Math.round(paint.sw * scale)), JOIN_KEY, JOINS.miter);
     else props.push(18, 0, 23, 0);
 ...
+  const JOIN_KEY = 23, MITER_KEY = 21, CAP_KEY = 24;
+  const JOINS = { miter: 0, round: 1, bevel: 2 }, CAPS = { butt: 0, round: 1, square: 2 };
```

Anything the extension strokes now gets a miter join unless the shape already has one. A new Stroke corners and ends flyout sets joins and caps on any shape, Slides' own included.

What finding out cost: a batch of guessed keys (26, 29, 50 and up) put the scratch deck into “Can't sync your changes”. Revert changes was the only way out. Probe on a throwaway copy, a few keys at a time, and watch the sync banner.

Same evening, outlined bold Anton had soft corners too. Anton has no bold face, so Chrome fakes one by growing each glyph with miter joins, limit 4. Outline text grew it with round joins. It now lands on the same pixels as Chrome's.

Also an experiment: every extension window can be dragged out of the way. Alt-drag from anywhere, double-click to put it back.

Commits: [b12b2ef](https://github.com/joegelman/svg-to-g-slides/commit/b12b2ef4fc3ff26e3f79d29e38c638285dbeef51), [635e098](https://github.com/joegelman/svg-to-g-slides/commit/635e098d554256b8a44bf4efd7b37fedf12e1e73), [5ab3d2c](https://github.com/joegelman/svg-to-g-slides/commit/5ab3d2cfe0cea5e22fcf25a28eca35dcfe58c5cc)

## The July trick, inside Figma

Tue, Dec 8, 2026 19:23

Surveyed the open-license icon sets first: about 556,000 icons, 95% convert cleanly. 549,000 of them are on [/icons](https://svgslid.es/icons) now, searchable, and each one copies straight into Slides.

Then a Figma plugin. Figma's plugin panels have no `navigator.clipboard`, which puts us back where the extension was in July: convert ahead of time, then write the clipboard inside the click, with a copy event and `execCommand`.

figma-plugin/src/ui.html · 3a3e8fd:

```
// Must run inside the click: browsers only allow a clipboard write during a user gesture.
function writeClipboard(data) {
  const onCopy = (e) => { e.preventDefault(); for (const [k, v] of Object.entries(data)) e.clipboardData.setData(k, v); };
  document.addEventListener('copy', onCopy);
  const t = document.createElement('textarea');
  t.value = 'x'; t.style.cssText = 'position:fixed;left:-9999px;top:0;opacity:0';
  document.body.append(t); t.select();
  let ok = false;
  try { ok = document.execCommand('copy'); } catch (_) {}
  document.removeEventListener('copy', onCopy); t.remove();
  return ok;
}
```

Actual size maps 1 px to 0.75 pt and shrinks to fit the slide. The plugin has no network access.

Commits: [9736a7e](https://github.com/joegelman/svg-to-g-slides/commit/9736a7e6cd1e55785c92ddf235b645d1e6f96a85), [ee423a9](https://github.com/joegelman/svg-to-g-slides/commit/ee423a9d5043370794148613a1353550c7a355a4), [3a3e8fd](https://github.com/joegelman/svg-to-g-slides/commit/3a3e8fd3df63edc982f8b5a0a48a016ceebfeb43)

## Asking for a rating, at most twice (1.4.1)

Mon, Dec 7, 2026 21:26

1.4.1 asks for a Chrome Web Store rating after 5 confirmed inserts and 3 days. At most twice, never alongside the What's new card. The counts live in `chrome.storage.local`, and nothing is sent unless a link is clicked.

Uninstalling opens a short feedback page with the version in the URL. No new permissions.

Commits: [e8daa46](https://github.com/joegelman/svg-to-g-slides/commit/e8daa462df920e152cbddbe13c027442d7bdc6b7)

## Six builds before lunch (1.4)

Sun, Nov 22, 2026 12:14

1.4.0 dev at 09:49, 1.4.5 at 12:14. In between: a color picker and gradient builder, Replace a color across the deck, live previews, and masks that keep their shape.

Gradients came first, decoded in a live deck. Stops have to start at 0 and end at 1, or Slides drops prop 61 without a word.

decoded, Nov 22:

```
// shape props, decoded in a live deck
14 fill on        15 fill color      16 fill opacity
18 stroke on      19 stroke color    20 stroke opacity    22 weight
60 gradient kind (1 linear, 2 radial)
61 stops [[hex, 0..1], …]   62 angle (radians)   73 radial start
```

Live preview leans on how Slides draws a shape. Each object's group holds a visible path, then a hit-area path with both opacities at 0. Change the visible path's attributes and the slide repaints at once, until Slides redraws it.

DevTools: a shape draws as a visible path plus a transparent hit-area path.

Why 1.4.3 felt slow: the still copy of the slide that hides each intermediate step was also swallowing the extension's own clicks. Every selection fell back to tabbing through the slide, and objects inside groups couldn't be reached at all. 1.4.4 made the copy click-through.

Also a dev-only reload. Chrome doesn't re-read an unpacked content script when the tab reloads, so the page asks the background worker to reload the extension. Store installs have an `update_url` and ignore it.

extension/background.js · 50e8d4f:

```
// Unpacked (developer) copies only: let the page ask for a reload of the
// extension, so a new build on disk can be picked up without opening
// chrome://extensions. A store install has an update_url and ignores this.
chrome.runtime.onMessage.addListener((msg) => {
  if (msg && msg.dev === 'reload' && !chrome.runtime.getManifest().update_url) chrome.runtime.reload();
});
```

DevTools: dispatching svg2slides-dev-reload reloads the unpacked build.

Commits: [096f52f](https://github.com/joegelman/svg-to-g-slides/commit/096f52fa58bc9230bf63c04607005f6954b0e83d), [2803139](https://github.com/joegelman/svg-to-g-slides/commit/2803139706b0bb65aab4a80b0e0cb132cfde1dde), [6789b0d](https://github.com/joegelman/svg-to-g-slides/commit/6789b0d66ca8e969a2851ec5d3588605b6c28ce5), [3086f3e](https://github.com/joegelman/svg-to-g-slides/commit/3086f3eadf13cff77fc3084d957036d08d5c2126), [50e8d4f](https://github.com/joegelman/svg-to-g-slides/commit/50e8d4ff71fb9ae7283aa9194247715338db6c85), [c35db9f](https://github.com/joegelman/svg-to-g-slides/commit/c35db9f9e44f369fdc8e0de5c18fd03f3a2620f3)

## Zero of 600 (1.3.1)

Sat, Nov 21, 2026 22:03

Lucide, Feather, Heroicons outline and Tabler outline all set `stroke` on the root `` and let every path inherit it. 1.3.0 didn't inherit, so those icons pasted nothing. Sampled 200 from each set: 0 converted.

1.3.1 inherits `stroke` and `stroke-width`, reads `` class rules from Illustrator exports, `hsl()`, `currentColor` through `color`, and ``. Strokes become ribbons unioned into one outline, with real round caps and joins. Minified sets write arc flags with no separator, `a2 2 0 012 2`; those parse now too.

Measured on 150 icons from each of the four sets: 599 of 600 match their source. About 25 ms an icon.

Commits: [c25e064](https://github.com/joegelman/svg-to-g-slides/commit/c25e06465adbc0371b09bb33d5c0f359cdfaaa0f), [036b112](https://github.com/joegelman/svg-to-g-slides/commit/036b112de4ca9adabf171aeb007ae15346683c9b)

## 1.3.0 submitted (1.3.0)

Fri, Nov 20, 2026 06:58

Submitted to the Chrome Web Store: the toolbar, pen, masks, combine, align, Layers, outline stroke and text, and the command palette. Chrome access is Slides pages plus `storage`.

Shipped [/docs](https://svgslid.es/docs) the same morning, 57 pages, laid out like a 1990s Microsoft manual.

Commits: [cd54d3e](https://github.com/joegelman/svg-to-g-slides/commit/cd54d3ee8e7ed594d890ddd5dcc84a2ad5f7b125), [779550d](https://github.com/joegelman/svg-to-g-slides/commit/779550d2473005d24e00fdcb9a6ee06d2f6229b7)

## Python out

Thu, Nov 19, 2026 22:13

The extension was 14.9 MB. 13.8 MB of that was Pyodide, Python compiled to WebAssembly, starting up on every Slides tab to run two files of Python.

Ported both to JavaScript line for line, Python's habits included: `round()` ties to even, `float()` parsing, the same errors on a `10px` width or a zero-size viewBox, CPython 3.12's `math.hypot`.

extension/svg-convert.js · 779550d:

```
// round(x): nearest integer, ties to even. Errors on inf/nan like Python.
function pyRound(x) {
  if (!Number.isFinite(x)) fail('cannot convert float to integer');
  const f = Math.floor(x), d = x - f;
  if (d < 0.5) return f + 0;
  if (d > 0.5) return f + 1;
  return f % 2 === 0 ? f + 0 : f + 1;
}
```

Checked against the old Pyodide build in headless Chrome: all 138 SVGs in the repo produce byte-identical payloads. Of 3,000 random SVGs, 3 differ, all perfect half-ellipse arcs where the last bit of `pow()` picks a different number of curve pieces.

Figure: unpacked size 14.9 MB (13.8 MB Pyodide) in 1.2.0 vs 1.06 MB in 1.3.0.

The server fallback and its host permission went too. SVGs don't leave the browser.

One build wouldn't load: Chrome said the file “isn't UTF-8 encoded”. It was. A regex held a literal U+FFFF, and Chrome refuses content scripts that contain Unicode noncharacters.

22:40: small drops keep their detail. Slides stores pasted points as given and resizes by changing the transform, so points baked at drop size were all the detail a shape would ever have. Points now go in a frame of about 100,000 units and the transform scales them down. Slides keeps 4 decimals of scale (0.047625 came back 0.0476), so the scale gets rounded first.

Commits: [779550d](https://github.com/joegelman/svg-to-g-slides/commit/779550d2473005d24e00fdcb9a6ee06d2f6229b7)

## Same id, twice

Thu, Nov 19, 2026 20:33

Layers has to find each object's drawing. Slides draws the current page as `g#editor-`, with each object as a `g#editor-` inside it. Pages visited earlier stay in the DOM at zero size.

The ids aren't unique. A theme object is drawn on every page that uses it, under the same id each time. With the theme builder open, one object existed twice: in a hidden slide page and on the layout, 54 px wide. `getElementById` returned the hidden one.

DevTools: theme object editor-h2ecb9452e01d6573_45_0 appears twice; widths 0 and 54; getElementById returns the hidden one.

Rule since: look objects up inside the current page, never the document.

Also 20:33: “Couldn't find Theme builder in the View menu.” The menu was opened from a `pointerup` handler, then the rest of that same click arrived and closed it. Wait about 150 ms, then retry.

Commits: [779550d](https://github.com/joegelman/svg-to-g-slides/commit/779550d2473005d24e00fdcb9a6ee06d2f6229b7)

## MIT to PolyForm Strict

Mon, Nov 16, 2026 06:51

Relicensed the repo from MIT to [PolyForm Strict 1.0.0](https://polyformproject.org/licenses/strict/1.0.0/). The source stays public and readable. Use is noncommercial only. The extension stays free.

Commits: [2fa04ae](https://github.com/joegelman/svg-to-g-slides/commit/2fa04ae4b228dbda71a78cff51d18bacd33fcb70)

## Edit points has no curves (1.2.0)

Sat, Nov 14, 2026 13:42

The third slot of a shape entry is its type. Everything pasted so far was `1`, a plain custom shape. `138` is Slides' polyline tool: paste as 138 and Slides' own Edit points switches on.

Then drag a point. Slides' point editor has no Bézier model:

- Curves: the first drag rewrites the whole path as one Line run, `[0,2,1,222,5,0]` for an S. Every control point becomes a corner.
- Holes: subpaths merge into one, bridged by stray diagonal edges.
- Type `154`, the curve tool, ignores Cubic opcodes and draws its own spline through every coordinate. A four-cubic circle pastes as a lumpy squircle.

So 138 goes only to straight-line, single-outline shapes under 150 points.

cloud/slides_clip.py · 224d953:

```
def _shape_type(path_metadata):
    if not EDITABLE_POINTS:
        return _TYPE_CUSTOM
    ops = path_metadata[::2]
    if ops.count(_OP_MOVE) > 1:
        return _TYPE_CUSTOM
    if any(op not in (_OP_MOVE, _OP_LINE, _OP_CLOSE) for op in ops):
        return _TYPE_CUSTOM
    if EDITABLE_MAX_ANCHORS is not None and _anchor_count(path_metadata) > EDITABLE_MAX_ANCHORS:
        return _TYPE_CUSTOM
    return _TYPE_POLYLINE
```

Everything else gets our own editor. Double-click a shape and an overlay opens on the slide: anchors, handles, pen, undo, zoom. Done swaps the shape in place. The button said Edit as SVG at 13:32 and Edit Shape by 13:59.

Figure: The Vacay palm tree in Edit Shape at 225%, recorded for the 1.2 release.

13:42: at Slides zoom above Fit, `#workspace` is the whole zoomed page and runs off-screen. The editor measured it, clipped itself to a sliver, and the shape vanished. It measures `#workspace-container` now, clamped to the window.

1.2.0 also drops the ⌘V step. Dropped SVGs land on click.

Commits: [224d953](https://github.com/joegelman/svg-to-g-slides/commit/224d95387e7dcabb6bef8d53f391e5ec47801a3e), [b4e9e97](https://github.com/joegelman/svg-to-g-slides/commit/b4e9e978a40141a67b509000ff9245862c8aa850), [5a383cc](https://github.com/joegelman/svg-to-g-slides/commit/5a383cccb749741ca6716c40528ee2ca2a63c897), [07af23d](https://github.com/joegelman/svg-to-g-slides/commit/07af23d992283a537184e55ee8a524857ff58cc7)

## Three instances, light only

Sat, Nov 7, 2026 08:23

Capped Cloud Run at three instances so ad-driven traffic spikes can't run up the bill. The whole thing costs about $10 a month to run.

Reddit's in-app browser forced dark mode onto the site and broke it. The site is light only now: `color-scheme: light only`.

Commits: [3670c66](https://github.com/joegelman/svg-to-g-slides/commit/3670c6643ca0e38a9c42852d1df28580f0c85bd8), [7063cab](https://github.com/joegelman/svg-to-g-slides/commit/7063cab16f74a6f3aba4c7978c08d320ac138ce9), [6460522](https://github.com/joegelman/svg-to-g-slides/commit/64605220111429df8b2d8c36b62b5b3949b985f6)

## Launch film, new homepage

Sun, Oct 25, 2026 18:07

Final render of the launch film at 18:07, in 1080p60 and 2160p60. The full cut reached v9 this afternoon.

Six minutes earlier the extension's splash page became the homepage, with six Lottie loops from the film's scenes: install, drop, recolor, scale, reuse, sign-off. The converter moved to [/convert](https://svgslid.es/convert).

Commits: [0317b59](https://github.com/joegelman/svg-to-g-slides/commit/0317b59e251b2f3fe75ad62d8e5a6890fd2c47d0)

## Seven animatics, one night

Tue, Oct 20, 2026 23:04

Voiceover mix locked at 23:04. Animatic v1 at 23:26, v7 at 01:44.

`svgslides_mark_final.svg` saved at 23:41: the amber SVG + square. That's the mark.

## A droplet for PNGs

Sun, Aug 2, 2026 18:10

Not everything arrives as an SVG. Wrapped May's tracing script, `png_to_svg.sh` (ImageMagick and potrace), in an AppleScript droplet. Drag PNGs, or a folder of them, onto the app icon and get SVGs back.

png_to_svg_droplet.applescript:

```
-- PNG to SVG droplet
-- Drag PNG files (or folders of PNGs) onto the app icon to trace them to SVG.
-- Wraps ~/.local/bin/png_to_svg.sh

property scriptPath : "/Users/joe/.local/bin/png_to_svg.sh"
property toolPath : "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
```

## Live

Wed, Jul 29, 2026 05:35

SVG ➔ Slides is live on the Google Workspace Marketplace. The extension's Chrome Web Store listing is up, and [svgslid.es/chrome](https://svgslid.es/chrome) points at it.

Site type changed at 05:35: Overpass headlines, Verdana body. Early web 2.0, the Basecamp lineage. Barlow Semi Condensed and Inter lasted a week.

Commits: [04a49a1](https://github.com/joegelman/svg-to-g-slides/commit/04a49a185abfc1e1dea4012e8035e13a37269540), [7a5e069](https://github.com/joegelman/svg-to-g-slides/commit/7a5e069a6a1fe53a319ccc3fe64e078ad6809ff0)

## Review notes

Tue, Jul 28, 2026 22:12

Marketplace review asked for two things: a support page, and the backend listed in `urlFetchWhitelist`.

`svgslid.es/chrome` redirects to the Web Store listing. A bare redirect previews as nothing in chat apps, so it's a real page with OpenGraph tags and a JavaScript redirect. The meta refresh came out seven minutes later.

Commits: [c7326db](https://github.com/joegelman/svg-to-g-slides/commit/c7326db6c102a3e4566a4a56b18c66723880a6fc), [2879af7](https://github.com/joegelman/svg-to-g-slides/commit/2879af79d77ae3fc026b0d0a1e4ce65cd6dc2481), [c8fa21f](https://github.com/joegelman/svg-to-g-slides/commit/c8fa21f56d0b7f3e502ae2736035d5aa7fe67ca0), [80e93c4](https://github.com/joegelman/svg-to-g-slides/commit/80e93c4335a5c4683c72037cc12298f005c2b20a)

## Shot list

Sun, Jul 26, 2026 10:24

Planned the launch animations: Import, Edit, Reuse. 30 fps, 16:9, one simplified Slides set shared by all three. The demo is the Vacay.com pitch deck, and the file chip reads `vacay_com.svg`.

Exported each interaction state as its own layer: cursor, copy cursor, copy badge, selection, drop plus, fill popup, active swatch, snap guide.

## Rejected: activeTab (1.0.1)

Fri, Jul 24, 2026 22:53

The Chrome Web Store rejected 1.0.0 for requesting `activeTab` without using it. It was left over from the popup cut two days earlier. The extension calls no `chrome.*` API at all.

extension/manifest.json · 2be6a46:

```
-  "version": "1.0.0",
+  "version": "1.0.1",
-  "permissions": ["activeTab"],
   "host_permissions": ["https://svg-to-slides-jwxfsrfexq-uc.a.run.app/*"],
```

Commits: [2be6a46](https://github.com/joegelman/svg-to-g-slides/commit/2be6a4610a9dd3bcb5ffa8971fd6eec2bb77283c)

## One purpose (1.0.0)

Wed, Jul 22, 2026 22:35

Cut the popup and the bulk uploader. The extension does one thing: take an SVG dropped on a Slides tab. No toolbar icon. One purpose is easier to review and needs fewer permissions.

Pyodide is vendored into the extension, about 13 MB, so conversion runs in the page. The server endpoint is the fallback.

New icon set for the extension, a yellow SVG mark for the site, and site type in Barlow Semi Condensed and Inter.

Commits: [dd7fcce](https://github.com/joegelman/svg-to-g-slides/commit/dd7fcceb522d32632934d871411386ea237bb252), [fd77279](https://github.com/joegelman/svg-to-g-slides/commit/fd77279d9acbf2f6dd5928b6025ea8482beb4d6b)

## The paste target is inside an iframe

Sat, Jul 18, 2026 10:22

Started a Chrome extension at 09:52. By 10:22 the plan to find Slides' canvas in the DOM was gone. Placement is estimated from the window size and Slides' default layout, fitted to 20% of the slide. True native size was the worse default anyway: a 16 px icon pastes as a speck, a 2,000 px logo runs off the slide.

Drag and drop is the whole UI. A capture-phase `drop` listener on `document` claims .svg files before Slides sees them; every other drop goes through untouched. A ghost follows the cursor, click to place, click again to copy, ⌘V.

Then paste stopped working, for most of the day. Slides' paste target is a hidden iframe, `docs-texteventtarget-iframe`, and inside it a contenteditable div labeled “Document content”. Focusing the iframe from the parent page leaves the inner document sitting on `body`. The div has to be focused directly.

DevTools: Slides' paste target is div[role=textbox][aria-label='Document content'] inside iframe.docs-texteventtarget-iframe (src about:blank).

extension/content.js · dd7fcce:

```
function focusSlidesTextbox(iframeEl) {
  if (!iframeEl || iframeEl.tagName !== 'IFRAME') return false;
  try {
    const innerDoc = iframeEl.contentDocument;
    if (!innerDoc) return false;
    const textbox = innerDoc.querySelector('[contenteditable="true"][role="textbox"]');
    if (!textbox) return false;
    textbox.focus();
    return true;
  } catch (err) {
    console.warn('[svg2slides] focusSlidesTextbox threw:', err);
    return false;
  }
}
```

Any visible element the extension added that could take focus broke paste too. One of them was the hint tooltip: “It's the tooltip!” The UI is cursor states and a small HUD now, no buttons.

Two more rules. The async Clipboard API prefixes custom types with `web `, confirmed by reading one back, so it can't write the type Slides reads. And `execCommand('copy')` only works inside a synchronous user gesture, so the file converts in the page the moment it's dropped. A server round trip at click time would close the window.

Diagram: Why conversion runs in the page.

Commits: [753ac3c](https://github.com/joegelman/svg-to-g-slides/commit/753ac3cf6777a3d096f673cf014973adc35fbdf3), [e5f2c0b](https://github.com/joegelman/svg-to-g-slides/commit/e5f2c0bb9dd6dba37dde53cde5890e95dca2d237), [dd7fcce](https://github.com/joegelman/svg-to-g-slides/commit/dd7fcceb522d32632934d871411386ea237bb252)

## ⌘V is the feature

Thu, Jul 16, 2026 07:14

05:09, drafted the reply to the reviewer: `presentations` is gone from the project, the scope list included. Three scopes left: `presentations.currentonly`, `script.external_request`, `script.container.ui`.

The add-on can't paste for you; browsers block programmatic paste. So the dialog's whole job is getting someone to press ⌘V. It converts on drop, focuses Copy, then shows a green Paste to slide card that stays until the next keypress. A card on a timer could vanish before anyone read it.

Commits: [a9da6a0](https://github.com/joegelman/svg-to-g-slides/commit/a9da6a04815fe7d61e9d80aa8be59763bcf0e9b7), [639357d](https://github.com/joegelman/svg-to-g-slides/commit/639357d9c5d806fe7a42792cb1758f3796114dba), [9444d88](https://github.com/joegelman/svg-to-g-slides/commit/9444d88357784788be3ff85ac905502d098aba81)

## Copies fine, pastes nothing

Thu, Jul 16, 2026 00:42

The payload goes on the clipboard. Slides accepts the paste. Nothing appears. No error, nothing in the console. Midnight, by commit:

- 23:58 · matched a native copy harder: dct, ds, cses, sm, autotext_content. a0ad56a
- 00:05 · 4-decimal scale, integer positions. eeeb3b0
- 00:20 · threw that out for the minimal structure SketchyShapes uses. 1ca72c9
- 00:27 · dropped text/plain, text/html and the clip id. e4c31d6
- 00:42 · flat pathMetadata, plus a missing [1, 1] prefix. That was it. 17a0c25

Copying a native capture more faithfully was the wrong direction. The way out was [Tikolu/SketchyShapes](https://github.com/Tikolu/SketchyShapes), an open-source converter whose much smaller payload pastes fine. Compared byte for byte: path metadata has to be one flat array, and the path record starts `[1, 1, …]`.

cloud/slides_clip.py · 17a0c25:

```
     def emit(opcode, pts):
+        # path_metadata is a FLAT array of alternating (opcode, coordCount)
+        # numbers — NOT nested [opcode,count] pairs. Confirmed against a
+        # real working payload: [0,2,1,6,3,12,5,0], not [[0,2],[1,6],...].
         n = 2 * len(pts)
-        if path_metadata and path_metadata[-1][0] == opcode:
-            path_metadata[-1][1] += n
+        if path_metadata and path_metadata[-2] == opcode:
+            path_metadata[-1] += n
         else:
-            path_metadata.append([opcode, n])
+            path_metadata.append(opcode)
+            path_metadata.append(n)
```

Figure: clipboard inspector showing the 261-character payload for calibration-test.svg, path metadata [0,2,1,6,3,12,5,0].

Pasted: a real shape on the slide, editable. Kept going: thumbnails in the dialog to match Slides' own import picker, one group per SVG, a toolbar icon. Last commit 01:30.

Commits: [1ca72c9](https://github.com/joegelman/svg-to-g-slides/commit/1ca72c9a0995413c69e8477c9526d080bf95b8a0), [e4c31d6](https://github.com/joegelman/svg-to-g-slides/commit/e4c31d6629acbda0fe3969f78c3698608ec49cee), [17a0c25](https://github.com/joegelman/svg-to-g-slides/commit/17a0c25406956224f844ed10720b874ead9bed25), [cf59cce](https://github.com/joegelman/svg-to-g-slides/commit/cf59ccea5291423f4e3d09765ad6752a372d65ea), [eb68113](https://github.com/joegelman/svg-to-g-slides/commit/eb681138b6420c600d48b9dea676b305c77ac4cd)

## Scope denied. Write the clipboard.

Wed, Jul 15, 2026 22:25

Google refused the full `presentations` scope: “not a supported use case for Full Slides Access APIs.” The add-on opens a second file, so it needs it. Appeal, or find another way in.

Another way in: copy a shape in Slides and it goes on the clipboard under Slides' own MIME type, as JSON. Paste that back and Slides builds the shape. If the add-on writes that JSON and the user pastes, the insert never touches the Slides API.

what a native copy carries, as the first encoder mirrored it:

```
'text/plain': ' ',
'text/html': ... '<b style="font-weight:normal;" id="docs-internal-guid-…">' ...,
'application/x-vnd.google-docs-internal-clip-id': str(uuid.uuid4()),
'application/x-vnd.google-docs-drawings-object+wrapped': '{"data": …}'
```

Built `clipboard-inspector.html` to read them: a contenteditable box that dumps every type on paste.

Calibrated against a native rectangle, 75 × 75 px at the slide's top-left:

cloud/slides_clip.py · 5d15ee8:

```
- EMU_PER_UNIT=30: the Slides-internal position unit, confirmed via a
  controlled experiment — a native 75x75px rectangle placed at the slide's
  true top-left produced widthScale=0.2381 (=23812.5/100000) and x=y=0;
  75px * 9525 EMU/px = 714375 EMU; 714375 / 23812.5 = exactly 30.
```

Diagram: Same file, two routes into the open slide.

23:42: the container crashed on boot. The Dockerfile never copied `slides_clip.py`.

Commits: [5d15ee8](https://github.com/joegelman/svg-to-g-slides/commit/5d15ee82ca04a295ed0c7d9a731cb396478f5de2), [242d6b6](https://github.com/joegelman/svg-to-g-slides/commit/242d6b64301d29fe8389a838a9ee2f20ddaa8274)

## Seven days

Mon, Jul 6, 2026

Converted files expire after seven days, cleared out by a daily job. Files in a Shared Drive can't change owner, so the share message tells people to make a copy. Per-user OAuth would fix ownership and reopen the scope fight. Not now.

## Shelved: the brand library

Wed, Jul 1, 2026

Wrote `LIBRARY_SPEC.md`: brand kits in a Slides sidebar, Free, Team and Org tiers, Postgres and GCS behind it. Shelved the same day. Nothing built on insertion matters until insertion clears review.

## Withdrew the verification request

Mon, Jun 29, 2026

Restricted-scope review takes four to six weeks. Withdrew it and shared test deployments with friends instead. They can use it now; the review can wait.

## Into the open deck

Sun, Jun 28, 2026

The web version still ends with a file to import. Next: a Slides add-on that puts shapes straight into the deck that's open. The simpler alternative on the table was an image. No. The whole idea is vectors in Slides.

How it works for now: the add-on sends SVGs to Cloud Run and gets a .pptx back, uploads it to Drive, opens it with `SlidesApp.openById()`, clones the shapes into the current slide, groups them and sizes them to 25% of the slide height. It works. Opening a second file needs the full `presentations` scope.

Diagram: The June route.

None of this is committed until July 15.

## currentColor, and the letter t

Thu, Jun 4, 2026 14:10

`fill="currentColor"` went to the color parser, came back `None`, and the shape vanished. It resolves to the inherited fill now.

Material Symbols draws its circles with `t`, the smooth quadratic. There was no handler, so the pen never moved and every segment after it landed in the wrong place.

The bounding box counted Bézier control points, which sit outside the curve. The cancel icon's aspect ratio went from 0.78 to 1.0.

Inkscape runs only when a file has text or a real stroke. On clean fill-only icons it was rearranging things that didn't need it.

Figure: Six of the /specs samples rerun through the May 17 converter (db87da0), rendered from its .pptx. Top: the source. Bottom: May 17. Strokes fill solid black, arcs flatten to a hairline, the gradient disappears.

Wrote down the why, for the site: where there should be crisp icons and logos, there are crunchy PNGs.

Commits: [913041a](https://github.com/joegelman/svg-to-g-slides/commit/913041a2d34c5fd569b3ba066ab9400c3692cd5e), [73b2df5](https://github.com/joegelman/svg-to-g-slides/commit/73b2df585fff89d41e48a8b858243ac4e1e516f1)

## Strokes, arcs, gradients, text

Wed, Jun 3, 2026 22:04

Real SVGs from the wild broke it. Sixteen commits today; three of them just say “trigger build”.

Strokes become filled outlines, so they recolor like everything else. `stroke_to_outline()` samples each segment 20 times, offsets left and right with miter joins (bevel past 4×), and closes the ring. A closed path becomes two rings, which nonzero fill draws as a donut. Arcs convert to cubics first, one per 90° slice.

from the commit messages, 22308eb and 7697851:

```
# stroke_to_outline(): half-width miter offset at each vertex
offset = (n1 + n2) * hw / dot(n1, n1 + n2)

# _arc_to_cubics(): split at 90°, one cubic per slice
α = sin(dθ) · (√(4 + 3·tan²(dθ/2)) − 1) / 3
```

`defs`, `clipPath` and `mask` no longer render, and canvas-sized background rectangles are skipped. Gradients survive into the .pptx. Text and strokes with width go through Inkscape on the server, so nobody installs anything.

Commits: [22308eb](https://github.com/joegelman/svg-to-g-slides/commit/22308eb1717c428623a5527dd29df4e210df9e4d), [7697851](https://github.com/joegelman/svg-to-g-slides/commit/7697851cd25a6b524f1b6def182ed8c990c43f39), [09c580f](https://github.com/joegelman/svg-to-g-slides/commit/09c580f655c35e77bfe16ff4f84cab2b2b7a0864), [7b633c9](https://github.com/joegelman/svg-to-g-slides/commit/7b633c91a7bc9c2d41dcfa399a147db6da003027), [2dbc561](https://github.com/joegelman/svg-to-g-slides/commit/2dbc56112d2e939a3c8ca153af8866375e9db4e4)

## Cloud Run, three walls

Tue, Jun 2, 2026 23:47

A web version, so nobody needs the launchd setup: FastAPI on Cloud Run, upload SVGs, get a Drive link to the .pptx. First commit 22:27. Then, in order:

- The org policy forbids service-account keys. Workload Identity instead, no key file anywhere. 858f0a4
- gcr.io had no repository. The image went to Artifact Registry. 934fc15
- Uploads failed on quota. Service accounts have no Drive storage, so files go to a Shared Drive. 3baeaad

cloud/drive.py · 3baeaad:

```
-        .create(body=meta, media_body=media, fields="id,webViewLink")
+        .create(body=meta, media_body=media, fields="id,webViewLink",
+                supportsAllDrives=True)
```

Working at 23:47.

Commits: [5097372](https://github.com/joegelman/svg-to-g-slides/commit/50973720af1ce69d41d776dac105ff5cd0a8d39f), [858f0a4](https://github.com/joegelman/svg-to-g-slides/commit/858f0a4af32d126d1e72b21f5aaa389540de56ce), [934fc15](https://github.com/joegelman/svg-to-g-slides/commit/934fc15e2278f3952905c183281de61667b7ba0e), [3baeaad](https://github.com/joegelman/svg-to-g-slides/commit/3baeaad95f787c16bbd733ea9d6d3d9565c70c4a)

## Mac OS 9, briefly

Sun, May 31, 2026

Gave the converter page a Mac OS 9 skin in ChicagoFLF. Reverted it the next day for plain CSS, browser defaults, no logo.

`ChicagoFLF.ttf` still ships in `/static`. Nothing loads it.

## svgslid.es

Sat, May 30, 2026

svgsuite and svgenie were taken. svgslid.es says what it does, and it was available. Bought it the same day.

## A folder that makes slides

Sun, May 17, 2026 12:34

Slides can't import an SVG. Paste one and it lands as a flat picture. The ways around it run through EMF, Google Drawings or Keynote's break-apart, once per file.

What Slides does keep is custom geometry. A .pptx shape written as DrawingML `` survives import as an editable shape. So: one `` per SVG path, and Slides' own importer does the rest.

svg_to_slides.py · db87da0:

```
sp = etree.fromstring(
    f'<p:sp xmlns:p="{_P}" xmlns:a="{_A}">'
    ...
    f'<a:custGeom>'
    f'<a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/>'
    f'<a:rect l="0" t="0" r="r" b="b"/>'
    f'<a:pathLst/>'
    f'</a:custGeom>'
    f'<a:solidFill><a:srgbClr val="{hx}"/></a:solidFill>'
```

OAuth to the Drive API was out; wrangling cloud and OAuth is a royal pain. The trigger is a folder. Drop SVGs in, a launchd job converts them, the .pptx moves to Drive Desktop's sync folder.

Diagram: Version one, end to end.

Sequoia ignored both Folder Actions and launchd's `WatchPaths`. No error, nothing in the log. TCC also keeps launchd out of Documents, Desktop and CloudStorage. So the drop folder lives in `~/Library/Application Support`, and the job polls.

watch/com.user.svg-to-slides.plist · db87da0:

```
<key>StartInterval</key>
<integer>5</integer>
<key>ThrottleInterval</key>
<integer>1</integer>
```

First session with Claude Code. The README is a man page. Seven of today's twelve commits are about the README's icon.

Commits: [db87da0](https://github.com/joegelman/svg-to-g-slides/commit/db87da0344d0e3797d6d86d402216121e3750552), [1906099](https://github.com/joegelman/svg-to-g-slides/commit/1906099854130486af7ca4140741ef5e10cace08), [340f3a5](https://github.com/joegelman/svg-to-g-slides/commit/340f3a534c785ce6dc4ab5e11cf79a7b6c65fa5b)
