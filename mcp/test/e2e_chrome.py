#!/usr/bin/env python3
"""End to end in real Chrome (Linux, X11): a Copy for Slides link from the MCP server, opened and
clicked, must put the same Slides payload on the system clipboard as the local server's
svg_to_slides_payload, and that clipboard must paste into a page as Slides' drawing type.

    python3 mcp/test/serve_site.py 8080 &
    SVGSLIDES_URL=http://127.0.0.1:8080 CHROME=/usr/bin/google-chrome xvfb-run -a python3 mcp/test/e2e_chrome.py

Needs playwright (Python), xclip, and Node for the local server. Saves screenshots of /copy and /mcp
to mcp/test/.shots/.
"""
import json, os, re, struct, subprocess, sys, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
SITE = os.environ.get("SVGSLIDES_URL", "http://127.0.0.1:8080")
MIME = "application/x-vnd.google-docs-drawings-object+wrapped"
SHOTS = HERE / ".shots"
SHOTS.mkdir(exist_ok=True)
CIRCLE = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><circle cx="5" cy="5" r="4" fill="currentColor"/></svg>'
LOGO = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 40"><defs><linearGradient id="g"><stop offset="0" stop-color="#FFC700"/>'
        '<stop offset="1" stop-color="#0066FF"/></linearGradient></defs><rect x="2" y="2" width="116" height="36" rx="8" fill="url(#g)" stroke="#1c1e22" stroke-width="3"/></svg>')


def rpc(name, args):
    req = urllib.request.Request(SITE + "/mcp", data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": args}}).encode(),
                                 headers={"content-type": "application/json"})
    return json.load(urllib.request.urlopen(req))["result"]


def local_payload(args):
    script = ("import { callTool } from './src/tools.js';"
              f"const r = await callTool('svg_to_slides_payload', {json.dumps(args)}); process.stdout.write(r.structuredContent.payload);")
    return subprocess.run(["node", "--input-type=module", "-e", script], cwd=HERE.parent, capture_output=True, text=True, check=True,
                          env={**os.environ, "SVGSLIDES_URL": SITE}).stdout


def read_clipboard():
    raw = subprocess.run(["xclip", "-selection", "clipboard", "-o", "-t", "chromium/x-web-custom-data"], capture_output=True).stdout
    size, = struct.unpack_from("<I", raw, 0)
    pos, out = 8, {}
    count, = struct.unpack_from("<I", raw, 4)
    def s16():
        nonlocal pos
        n, = struct.unpack_from("<i", raw, pos); pos += 4
        s = raw[pos:pos + 2 * n].decode("utf-16-le"); pos += (2 * n + 3) // 4 * 4
        return s
    for _ in range(count):
        k = s16(); out[k] = s16()
    assert size == len(raw) - 4
    return out


def norm(p):
    seen = {}
    return re.sub(r"ga[0-9a-f]{10}", lambda m: seen.setdefault(m.group(0), f"id{len(seen) + 1}"), p)


def main():
    cases = [
        ("one icon, recolored", {"icons": ["lucide:house"], "color": "#0066ff"}),
        ("multicolor emoji, large", {"icons": ["twemoji:rocket"], "size": "large"}),
        ("grid of icons and an SVG", {"icons": ["lucide:house", "tabler:star", "mdi:home", "simple-icons:github", "logos:figma"], "svg": [CIRCLE], "color": "#ea4335"}),
        ("an SVG with a gradient and a stroke", {"svg": [LOGO]}),
        ("exact size", {"icons": ["tabler:rocket"], "size_pt": 200}),
    ]
    failures = 0
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, headless=False, args=["--no-sandbox"])
        ctx = b.new_context(viewport={"width": 1100, "height": 900})
        pg = ctx.new_page()
        for i, (label, args) in enumerate(cases):
            url = rpc("copy_for_slides_link", args)["structuredContent"]["url"].replace("https://svgslid.es", SITE)
            pg.goto(url)
            pg.wait_for_function("() => window.SVG2S_CONVERT && document.querySelector('#copy-for-slides')", timeout=20000)
            if i in (2, 3):
                pg.screenshot(path=str(SHOTS / f"copy-{i}.png"), full_page=True)
            pg.click("#copy-for-slides")
            pg.wait_for_function("() => /Copied/.test(document.querySelector('#cp-msg').textContent)", timeout=5000)
            time.sleep(0.3)
            got = read_clipboard()
            want = local_payload(args)
            same = list(got) == [MIME] and norm(got[MIME]) == norm(want)
            failures += not same
            print(f"{'ok ' if same else 'FAIL'} {label}: page payload {len(got.get(MIME, ''))} chars, local {len(want)} chars")
        # The clipboard the page wrote pastes back into a page as Slides' drawing type.
        pg.set_content('<div id=t contenteditable style="width:300px;height:60px">x</div>')
        pg.evaluate("(m) => document.addEventListener('paste', (e) => { e.preventDefault(); window.__got = e.clipboardData.getData(m); })", MIME)
        pg.click("#t"); pg.keyboard.press("Control+V"); time.sleep(0.4)
        pasted = pg.evaluate("window.__got") or ""
        ok = pasted == got[MIME] and "resolved" in json.loads(json.loads(pasted)["data"])
        failures += not ok
        print(f"{'ok ' if ok else 'FAIL'} paste event receives {MIME} ({len(pasted)} chars)")
        pg.goto(SITE + "/mcp")
        pg.screenshot(path=str(SHOTS / "mcp-page.png"), full_page=True)
        b.close()
    print(f"{len(cases) + 1 - failures} of {len(cases) + 1} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
