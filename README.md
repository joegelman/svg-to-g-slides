<p align="center">
  <a href="https://svgslid.es"><img src="assets/readme/hero.png" alt="Dragging vacay.svg from Finder onto a Google Slides pitch deck, where it lands as an editable vector logo" width="880"></a>
</p>

<h1 align="center">SVG to Slides</h1>

<p align="center">
  <b>Vector graphics in Google Slides™ that stay vector.</b><br>
  Drop an SVG on a slide and it arrives as native shapes you can recolor, resize and edit point by point.
</p>

<p align="center">
  <a href="https://chromewebstore.google.com/detail/svg-to-slides/bdhhnakellmdnbgbdokiojipaebdeioi"><img alt="Chrome Web Store version" src="https://img.shields.io/chrome-web-store/v/bdhhnakellmdnbgbdokiojipaebdeioi?label=Chrome%20Web%20Store&color=FFC800&labelColor=1f2328"></a>
  <a href="https://chromewebstore.google.com/detail/svg-to-slides/bdhhnakellmdnbgbdokiojipaebdeioi"><img alt="Chrome Web Store users" src="https://img.shields.io/chrome-web-store/users/bdhhnakellmdnbgbdokiojipaebdeioi?color=FFC800&labelColor=1f2328"></a>
  <a href="https://chromewebstore.google.com/detail/svg-to-slides/bdhhnakellmdnbgbdokiojipaebdeioi/reviews"><img alt="Chrome Web Store rating" src="https://img.shields.io/chrome-web-store/rating/bdhhnakellmdnbgbdokiojipaebdeioi?color=FFC800&labelColor=1f2328"></a>
  <a href="https://www.figma.com/community/plugin/1712296789522100789"><img alt="Figma plugin" src="https://img.shields.io/badge/Figma-plugin-FFC800?labelColor=1f2328&logo=figma&logoColor=white"></a>
  <a href="https://svgslid.es/mcp"><img alt="MCP server" src="https://img.shields.io/badge/MCP-svgslid.es%2Fmcp-FFC800?labelColor=1f2328"></a>
  <a href="LICENSE.md"><img alt="License: PolyForm Strict 1.0.0" src="https://img.shields.io/badge/license-PolyForm%20Strict%201.0.0-lightgrey?labelColor=1f2328"></a>
</p>

<p align="center">
  <a href="https://chromewebstore.google.com/detail/svg-to-slides/bdhhnakellmdnbgbdokiojipaebdeioi"><b>Install for Chrome</b></a> ·
  <a href="https://svgslid.es/icons">Icon library</a> ·
  <a href="https://svgslid.es/docs">Docs</a> ·
  <a href="https://svgslid.es/whats-new">What's new</a> ·
  <a href="https://svgslid.es/specs">Compatibility</a> ·
  <a href="https://svgslid.es/devlog">Dev log</a>
</p>

---

Google Slides can't import an SVG. Insert one and you get a picture: it blurs when you scale it, and you can't change its color. The Slides API won't help either; it only draws preset shapes.

But Slides has its own clipboard format for shapes. SVG to Slides converts your SVG into that format in the browser and hands it to Slides as a paste. Every path becomes a real Slides shape. Free, no sign-up, and nothing is uploaded.

## Contents

- [Everywhere it works](#everywhere-it-works)
- [What the extension adds to Slides](#what-the-extension-adds-to-slides)
- [See it](#see-it)
- [Icon library](#icon-library)
- [For agents: the MCP server](#for-agents-the-mcp-server)
- [How it works](#how-it-works)
- [Keyboard shortcuts](#keyboard-shortcuts)
- [Privacy and permissions](#privacy-and-permissions)
- [What's in this repo](#whats-in-this-repo)
- [Develop](#develop)
- [Command line](#command-line)
- [License](#license)

## Everywhere it works

| | What it does | Get it |
|---|---|---|
| **Chrome extension** | Drop SVGs on a slide. Edit any shape's points. Pen, combine, masks, layers, a color panel and gradients, right in the Slides editor. | [Chrome Web Store](https://chromewebstore.google.com/detail/svg-to-slides/bdhhnakellmdnbgbdokiojipaebdeioi) |
| **Icon library** | More than 500,000 open-license icons, logos, emoji and flags from about 260 sets. Copy one, paste it as shapes. | [svgslid.es/icons](https://svgslid.es/icons) |
| **Figma plugin** | Copy selected layers, paste them into Slides as native shapes. Nothing goes over the network. | [Figma Community](https://www.figma.com/community/plugin/1712296789522100789) |
| **Workspace add-on** | *Extensions → SVG ➔ Slides → Insert SVG…* in any deck. Narrowest possible scope: the current presentation only. | [Google Workspace Marketplace](https://workspace.google.com/marketplace/app/svg_%E2%9E%94_slides/477942279738) |
| **Web Uploader** | Drop SVGs in a browser, get a PowerPoint file in Google Drive, one slide per SVG. No install. | [svgslid.es/convert](https://svgslid.es/convert) |
| **MCP server** | Lets Claude, ChatGPT and other agents find icons, put them on your clipboard as Slides shapes, and build themed decks. | [svgslid.es/mcp](https://svgslid.es/mcp) |
| **Command line** | `svg_to_slides.py a.svg b.svg` → `slides.pptx`, plus a macOS drop folder. | [Below](#command-line) |

## What the extension adds to Slides

Slides has no point editing, no merge or subtract, no layers panel and no SVG import. The extension adds a toolbar at the left edge of the slide, and these:

| | |
|---|---|
| **Insert** | Drag `.svg` files onto the slide and click where they go. Or copy SVG code from any site and paste it as shapes. Gradients and opacity come across. |
| **Edit Shape** | Double-click any shape, including Slides' own presets and text boxes, and drag its points and curve handles. Pen, multi-select, undo, zoom. |
| **Pen** | Click for corners, drag for curves. Points and handles snap. |
| **Combine** | Union, subtract, intersect, exclude. Undo in one step. |
| **Masks** | Mask an image with any shape, then double-click to move the picture under it. |
| **Outline** | Turn a stroke into a shape, or text into shapes, so it looks the same without the font. Restore the text later. |
| **Layers** | Nested groups, rename, hide, restack, and ⌘-click to select deep inside a group. Theme objects are marked and open in the theme builder. |
| **Color** | Spectrum, opacity, eyedropper, the colors already on the slide, linear and radial gradients, and **Replace a color** across one slide or the whole deck. |
| **Strokes** | Exact weights, inside, center or outside, and since 1.4.2 sharp, round or beveled corners and line ends. Slides draws every outline with rounded corners and has no setting for it. |
| **Align** | Align and distribute, even a single object to the slide. |
| **Command palette** | Every command and its shortcut, one search away (⌘\\). |
| **Out of the way** | Since 1.4.2, drag the toolbar or any panel aside. Double-click to put it back. |

Full guide: [svgslid.es/docs](https://svgslid.es/docs). Release notes: [svgslid.es/whats-new](https://svgslid.es/whats-new).

## See it

<table>
  <tr>
    <td width="50%"><img src="assets/readme/edit-points.gif" alt="Editing a shape's points and curve handles directly on a Google Slides slide"><br><sub><b>Edit Shape.</b> Points and curves on any shape, on the slide.</sub></td>
    <td width="50%"><img src="assets/readme/round-corners.gif" alt="Rounding the corners of three cards at once with an exact pixel radius"><br><sub><b>Corner radius.</b> Exact to the pixel, on several shapes at once.</sub></td>
  </tr>
</table>

<table>
  <tr>
    <td width="33%"><img src="cloud/static/whats-new/tile-beach.webp" alt="The word BEACH outlined, then used to mask a beach photo"><br><sub>Outline the text, then mask a photo with it.</sub></td>
    <td width="33%"><img src="cloud/static/whats-new/tile-combine.webp" alt="Shapes combined into a cloud on a slide"><br><sub>Combine shapes. Undo in one step.</sub></td>
    <td width="33%"><img src="cloud/static/whats-new/tile-layers.webp" alt="The Layers panel with nested groups beside a travel card"><br><sub>Drill into nested groups, or go straight in.</sub></td>
  </tr>
  <tr>
    <td><img src="cloud/static/whats-new/tile-mask.webp" alt="A photo masked to an arch on a slide"><br><sub>Mask any image with any shape.</sub></td>
    <td><img src="cloud/static/whats-new/tile-pen.webp" alt="Drawing a curve with the pen tool on a slide"><br><sub>Pen: drag for curves. Points and handles snap.</sub></td>
    <td><img src="cloud/static/whats-new/tile-lossless.webp" alt="A small logo scaled up on a slide without blurring"><br><sub>Small SVGs scale up without losing an edge.</sub></td>
  </tr>
  <tr>
    <td><img src="cloud/static/whats-new/tile-paste.webp" alt="SVG code pasted onto a slide as a sunset icon"><br><sub>Copy SVG code from any site. Paste it as shapes.</sub></td>
    <td><img src="cloud/static/whats-new/tile-stroke.webp" alt="Setting a stroke weight and position on a shape"><br><sub>Scrub, type, or set the stroke inside or outside.</sub></td>
    <td><img src="cloud/static/whats-new/tile-align.webp" alt="Aligning an image to the slide"><br><sub>Align even one image to the slide.</sub></td>
  </tr>
</table>

## Icon library

[svgslid.es/icons](https://svgslid.es/icons): more than 500,000 open-license icons from about 260 sets, including Lucide, Material Symbols, Tabler, Phosphor, Fluent, Heroicons, brand logos, emoji and flags. Search, pick a color and size, click **Copy for Slides**, then press ⌘V (Ctrl+V) on a slide. No extension needed. Icons under CC BY show their credit line; logos belong to their owners.

There's a JSON API too:

```sh
curl "https://svgslid.es/api/icons/search?q=rocket&style=outline&limit=5"
curl "https://svgslid.es/api/icons/icon/lucide/rocket"
```

## For agents: the MCP server

Remote, no sign-in, Streamable HTTP:

```sh
claude mcp add --transport http svg-to-slides https://svgslid.es/mcp
```

Or paste `https://svgslid.es/mcp` into any MCP client's connector settings.

| Tool | Does |
|---|---|
| `search_icons`, `get_icon`, `list_icon_sets` | Search the icon library |
| `copy_for_slides_link` | A link that copies icons or SVGs for Slides in one click |
| `make_slides_file` | A PowerPoint file in Google Drive, one slide per SVG |
| `infer_theme`, `match_font` | A slide theme from a website: colors, fonts matched to ones Google Slides has |
| `get_presentation_skill`, `check_deck`, `build_deck` | Material → an argued deck → a Google Slides deck in your theme, text fitted with the real fonts |
| `list_layouts`, `make_grid` | General and consulting-style layouts on a Brockmann / Vignelli grid, written as Slides guides |
| `unslop` | Checks slides or copy for what makes a deck read as machine-made |
| `search_help` | The guides and docs |

In hosts that support [MCP Apps](https://github.com/modelcontextprotocol/ext-apps), icon results come with an inline preview: a grid with swatches, sizes and a Copy for Slides button. The local package (`mcp/`, npm `svgslides-mcp`) adds `copy_for_slides`, which writes straight to the system clipboard. See [`mcp/README.md`](mcp/README.md) and [`deck/README.md`](deck/README.md).

## How it works

```mermaid
flowchart LR
  A["SVG file, pasted SVG code,<br>library icon or Figma layer"] --> B["svg-convert.js<br>(in your browser)"]
  B --> C["Slides' own clipboard format<br>application/x-vnd.google-docs-<br>drawings-object+wrapped"]
  C -->|"synthetic paste<br>(or ⌘V)"| D["Native Google Slides shapes"]
```

1. **Parse.** Paths, basic shapes, transforms, `<use>`, gradients and opacity are read from the SVG. Arcs become curves, strokes become filled outlines, so nothing depends on Slides' stroke rendering.
2. **Convert.** Each piece becomes an entry in the same JSON Slides writes when you copy a shape: geometry, fill, and frame in Slides' page units.
3. **Paste.** The extension dispatches a paste of that payload into Slides' own text-event frame, so it lands without a keypress. If Slides refuses, a prompt asks for ⌘V. The library, the Figma plugin and the MCP server put the same payload on your clipboard instead.

The editor works the other way round: it reads the shape Slides has drawn (`g#editor-<id>` in the canvas), lets you change it, and pastes it back in place. Findings about the Slides page, like the stroke corner property Slides keeps but has no menu for, are written up in the [dev log](https://svgslid.es/devlog).

What converts and what doesn't, file by file: [svgslid.es/specs](https://svgslid.es/specs) and [svgslid.es/docs/svg-compatibility](https://svgslid.es/docs/svg-compatibility).

## Keyboard shortcuts

<details>
<summary>The extension's shortcuts (Mac keys; on Windows use Ctrl for ⌘ and Alt for ⌥)</summary>

| Command | Keys |
|---|---|
| Show or hide the toolbar | ⌥ \\ |
| Command palette | ⌘ \\ |
| Layers | ⌥ 1 |
| Pen | ⌥ ⇧ P |
| Theme builder, and back | ⌥ ⇧ M |
| Fill color / Stroke color | ⌥ ⇧ F / ⌥ ⇧ L |
| Stroke on or off | ⌥ ⇧ / |
| Thinner / thicker stroke | ⌥ ⇧ [ / ⌥ ⇧ ] |
| Union / Subtract / Intersect / Exclude | ⌥ ⇧ U / S / I / E |
| Mask image with shape | ⌥ ⇧ K |
| Outline stroke | ⌥ ⌘ O |
| Outline text, and restore it | ⌥ ⌘ T |
| Align left / center / right | ⌥ A / ⌥ H / ⌥ D |
| Align top / middle / bottom | ⌥ W / ⌥ V / ⌥ S |
| Distribute horizontally / vertically | ⌥ ⇧ H / ⌥ ⇧ V |
| Group / ungroup | ⌘ ⌥ G / ⇧ ⌘ ⌥ G |
| Rotate 15° / 1° | ⌥ ← → / ⌥ ⇧ ← → |
| Make larger / smaller | ⌘ ⌃ K / ⌘ ⌃ J |
| Undo / redo an extension change | ⌘ Z / ⇧ ⌘ Z |

All of them: [svgslid.es/docs/commands](https://svgslid.es/docs/commands).
</details>

## Privacy and permissions

- **Chrome extension:** asks for `storage` only, for settings kept on your computer. It runs on Google Slides editor pages. No host permissions, no server calls for conversion, no Google account access. Outline text downloads the font file from Google Fonts.
- **Figma plugin:** no network access.
- **Add-on:** `presentations.currentonly`, to read the size of the deck you're in.
- **Web Uploader:** SVGs are converted on the server and the file goes to Google Drive behind a link.

Details: [svgslid.es/privacy](https://svgslid.es/privacy) and [svgslid.es/docs/permissions-privacy](https://svgslid.es/docs/permissions-privacy).

## What's in this repo

| Path | |
|---|---|
| [`extension/`](extension) | The Chrome extension (Manifest V3, plain JavaScript, no build step for its own code). `main` carries 1.3.1; 1.4 work lives on the `tools-1.4` branch. |
| [`cloud/`](cloud) | svgslid.es on Cloud Run: FastAPI app, Web Uploader (`/convert`), add-on backend, icon library and API, remote MCP server, and the static site in `cloud/static/`. |
| [`mcp/`](mcp) | The local MCP server and CLI, npm `svgslides-mcp`. Runs the site's own converter in Node. |
| [`deck/`](deck) | The deck pipeline behind `build_deck`: theme inference, font matching, fitting, layouts, grid, unslop. |
| [`figma-plugin/`](figma-plugin) | The Figma plugin. The build inlines the same converter the icon library uses. |
| [`addon/`](addon) | The Google Workspace add-on (Apps Script). |
| [`tools/`](tools) | Site and docs builder, docs checker, icon database builder, converter parity checks, the fake-Slides test harness. |
| [`svg_to_slides.py`](svg_to_slides.py), [`png_to_svg.sh`](png_to_svg.sh), [`watch/`](watch) | The original command-line converter and macOS drop folder. |

## Develop

**Run the extension from source.** `chrome://extensions` → Developer mode → **Load unpacked** → `extension/`. Open a Google Slides deck.

**Test it without Google Slides.** `tools/fake-slides/` is a stand-in Slides page with the same clipboard and canvas behavior:

```sh
python3 tools/fake-slides/run.py          # the main suite (Playwright + Chromium)
python3 tools/convert-parity/check.py     # svg-convert.js against the Python converter
```

The converter exists twice, `extension/svg-convert.js` and `cloud/slides_clip.py` / `svg_to_slides.py`. Change both together; the parity check holds them to the same output.

**Build the site.** Pages, docs, sitemaps, `llms.txt` and `robots.txt` are generated:

```sh
python3 tools/build_site.py
python3 tools/docs_check.py               # every internal link and anchor
```

**Deploy.** Pushes to `main` build and deploy to Cloud Run through Cloud Build (`cloudbuild.yaml`). First-time setup: `cloud/deploy.sh`.

## Command line

The project started as a script. It still works:

```sh
git clone https://github.com/joegelman/svg-to-g-slides.git
cd svg-to-g-slides
./install.sh

svg_to_slides.py a.svg b.svg c.svg     # → slides.pptx, one slide per SVG, every path its own shape
png_to_svg.sh icons/*.png               # trace PNGs to SVG (brew install imagemagick potrace)
```

`install.sh` also sets up a **SVG to Slides Drop** folder on the Desktop: drop SVGs in, and a `.pptx` appears in Google Drive (for Desktop) within about 10 seconds.

<details>
<summary>Notes on the macOS drop folder</summary>

- It polls every 5 seconds with launchd's `StartInterval`. Folder Actions and `WatchPaths` don't fire reliably on macOS Sequoia.
- macOS keeps launchd out of `~/Documents`, `~/Desktop` and `~/Library/CloudStorage`, so the drop folder lives in `~/Library/Application Support/svg-to-slides-drop/` and the Desktop item is an alias.
- Files: `~/.local/bin/svg_to_slides.py`, `~/.local/bin/png_to_svg.sh`, `~/Library/Scripts/svg_to_slides_watch.sh`, `~/Library/LaunchAgents/com.$USER.svg-to-slides.plist`, config in `~/.config/svg-to-slides.conf`, log in `/tmp/svg-to-slides.log`.
- `uninstall.sh` removes all of it.
</details>

## License

Source-available under the [PolyForm Strict License 1.0.0](LICENSE.md): noncommercial use only, no redistribution or modification. The MCP package in `mcp/` has its own license ([`mcp/LICENSE.md`](mcp/LICENSE.md)). Third-party components keep their licenses ([`extension/THIRD_PARTY_NOTICES.txt`](extension/THIRD_PARTY_NOTICES.txt), [`mcp/THIRD_PARTY_NOTICES.md`](mcp/THIRD_PARTY_NOTICES.md)).

Built by [Joe Gelman](https://svgslid.es/about). Questions: [svgslid.es/support](https://svgslid.es/support).

<sub>Google Slides, Google Drive and Google Workspace are trademarks of Google LLC. SVG to Slides is not made or endorsed by Google.</sub>
