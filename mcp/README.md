# svgslides-mcp

MCP server for [svgslid.es](https://svgslid.es/mcp). Agents search about 550,000 open-license icons and put icons or any SVG into Google Slides as native, editable shapes.

Google Slides can't import SVG files, and its API only draws preset shapes. SVG to Slides writes shapes in Slides' own clipboard format; the user clicks a slide and presses Cmd+V (Ctrl+V on Windows). This server puts them on the clipboard for that step.

## Two servers, one catalog

| | Remote | Local (this package) |
|---|---|---|
| Where | `https://svgslid.es/mcp`, Streamable HTTP, no sign-in | Your computer, stdio (or HTTP on 127.0.0.1) |
| Code | `cloud/mcp_server.py` | `mcp/` |
| `search_icons`, `get_icon`, `list_icon_sets` | yes | yes (through the svgslid.es JSON API) |
| `copy_for_slides_link`: a link that copies with one click | yes | yes |
| `make_slides_file`: PowerPoint file in Drive, 7 days | yes | yes (through the Web Uploader) |
| `copy_for_slides`: straight to the clipboard | | yes |
| `svg_to_slides_payload`: raw Slides clipboard JSON | | yes |
| `search_help`: guides and docs | yes | |
| SVG files on disk (`files`) | | yes |

Names, descriptions and input schemas for both live in `tools.json`.

## Use it

Remote, in any MCP client: `https://svgslid.es/mcp`. Claude Code: `claude mcp add --transport http svg-to-slides https://svgslid.es/mcp`.

Local, in a client's JSON config:

```json
{ "mcpServers": { "svg-to-slides": { "command": "npx", "args": ["-y", "svgslides-mcp"] } } }
```

From a terminal:

```sh
npx svgslides-mcp copy logo.svg lucide:rocket --color "#0066FF"   # then Cmd+V on a slide
npx svgslides-mcp link tabler:star                                # a Copy for Slides link
npx svgslides-mcp payload logo.svg                                # raw clipboard JSON
npx svgslides-mcp --http --port 8787                              # MCP at http://127.0.0.1:8787/mcp
```

## How copy_for_slides reaches the clipboard

When a page copies a type of its own, Chrome stores it in one system clipboard item, "web custom data": a `base::Pickle` with a count, then each type and value as UTF-16. `src/clipboard.js` writes that item directly:

- macOS: NSPasteboard type `org.chromium.web-custom-data`, through `osascript` (JavaScript for Automation)
- Windows: clipboard format `Chromium Web Custom MIME Data Format`, through PowerShell
- Linux: target `chromium/x-web-custom-data`, through `wl-copy` or `xclip`

Checked on Linux (X11) against Chrome 158: the bytes match Chrome's own copy, and they paste into a page as `application/x-vnd.google-docs-drawings-object+wrapped`. Not yet run on macOS or Windows.

Paste in Chrome, Edge, Arc, Brave or another Chromium browser. Firefox and Safari keep custom clipboard types in their own formats.

## Converter

`src/convert.js` runs the site's own converter (`cloud/static/icons/vendor/svg-convert.js` and `geo-ops.js`, the files `/icons` and the Figma plugin load) in Node, with linkedom for the DOM and saxes to reject broken XML the way the browser does. Its output is byte-identical to Chrome's on every SVG in the repo, 300 fuzz files and 320 Iconify icons under Node 24 and 25 (`test/parity.py`). Node 22's older V8 differs on a few fuzz files with self-crossing strokes; real icons match.

Layout matches `/icons`: one item centered on a 16:9 slide (small 36 pt, medium 72 pt, large 144 pt), several in a centered grid.

## Tests

```sh
npm install
python3 test/serve_site.py 8080 &                       # the site, with Drive stubbed; needs cloud/data/icons.db
SVGSLIDES_URL=http://127.0.0.1:8080 xvfb-run -a npm test # stdio and HTTP servers, clipboard (Linux + xclip)
python3 test/test_remote.py                             # the remote server, in-process
CHROME=/path/to/chrome python3 test/parity.py --fuzz 300 --iconify DIR
SVGSLIDES_URL=http://127.0.0.1:8080 xvfb-run -a python3 test/e2e_chrome.py   # /copy links in real Chrome
```

## Publishing

`npm publish` from `mcp/` (prepack copies the converter into `vendor/` and the repo's LICENSE.md). The package carries the repo's license.
