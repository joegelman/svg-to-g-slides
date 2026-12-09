# SVG to Slides for Figma

Published: https://www.figma.com/community/plugin/1712296789522100789 · Landing page: https://svgslid.es/figma-plugin (short link https://svgslid.es/figma)

Copies the selected Figma layers to the clipboard in Google Slides' own drawing format. Paste into a slide and every vector arrives as a native Slides shape. Nothing goes over the network.

- `src/`: the plugin source (`code.js` main thread, `ui.html` panel).
- `build/`: what Figma loads. Rebuild with `python3 tools/figma/build_plugin.py`, which inlines the converter from `cloud/static/icons/vendor/` (the same copy `/icons` uses) into `ui.html`.
- `listing/`: Community icon (128×128) and cover (1920×1080).

## How it works
1. The main thread exports each selected layer with `exportAsync({ format: 'SVG_STRING', svgOutlineText: true })` whenever the selection or a selected layer changes (up to 48 layers).
2. The panel converts the SVGs to a Slides clipboard payload ahead of time. Placement is in points on a 16:9 slide (720 × 405 pt):
   - **Actual size** uses 1 px = 0.75 pt and shrinks to fit if the selection is bigger than the slide.
   - **Fit slide** scales the selection to fill the slide inside a 24 pt margin.
   - Several layers keep their arrangement, or go into a grid.
3. **Copy for Google Slides** writes the payload with `document.execCommand('copy')` and a `copy` event `setData`, inside the click. Figma's plugin panel has no `navigator.clipboard`, and a write only works during a click, which is why the conversion runs first.

Text is outlined by Figma's export. Image fills, shadows and blurs are left out; the panel says so when a selection has them. Masks may not match exactly.

## Try it (Figma desktop app)
1. Plugins → Development → **Import plugin from manifest…** and pick `figma-plugin/build/manifest.json`.
   - If Figma refuses the ID, create a blank plugin with Plugins → Development → New plugin and copy the ID it generates into `build/manifest.json`. The build keeps that ID from then on.
2. Select a logo, an icon or a frame, then run Plugins → Development → **SVG to Slides**.
3. Click **Copy for Google Slides**. In Google Slides (Chrome), click the slide and press ⌘V.

Not yet tested in Figma itself, and the browser version of Figma is the bigger unknown. The panel and the clipboard payload were tested in headless Chromium with Figma-style SVG exports: single layer, four layers kept in arrangement, grid, and fit slide.

## Publish to Community
Plugins → Manage plugins (or the plugin's menu in Development) → **Publish**. Figma needs two-factor authentication on the account. Use the files in `listing/` and the copy below. The published ID (1712296789522100789) is in `build/manifest.json`; the build keeps it.

**Name:** SVG to Slides

**Tagline:** Copy Figma layers into Google Slides™ as native shapes you can recolour and resize.

**Description:**

> Select a logo, an icon or a whole frame and click Copy for Google Slides. Then click a slide in Google Slides and press ⌘V (Ctrl+V on Windows). Every vector lands as a native Slides shape. Recolour it with Slides' own fill picker, resize it without blur, and edit it like a shape you drew.
>
> - Several layers at once: keep their arrangement, or lay them out in a grid.
> - Actual size (1 px = 0.75 pt) or fit to the slide.
> - Text is outlined, so it looks the same without the font.
> - Gradients come across as Slides gradients.
>
> Image fills, shadows and blurs are left out: only vector shapes come across.
>
> Nothing leaves your computer. The plugin has no network access; the conversion runs in the plugin panel.
>
> From the makers of SVG to Slides, the free Chrome extension that adds point editing, combine, masks and layers to Google Slides: https://svgslid.es
>
> Google Slides is a trademark of Google LLC.

**Tags:** google slides, slides, presentation, export, svg, copy paste, icons, logo

**Support:** shares@svgslid.es · https://svgslid.es/support
