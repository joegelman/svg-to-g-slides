#!/usr/bin/env python3
"""The inline icon preview (mcp/ui/icons.html, MCP Apps) in real Chrome, driven by the official
host bridge from @modelcontextprotocol/ext-apps (test/apphost/host.html), with tool results and the
UI resource from the remote server at SVGSLIDES_URL.

    python3 mcp/test/serve_site.py 8080 &
    mcp/test/apphost/build.sh                  # once: bundles AppBridge into host-bundle.js
    SVGSLIDES_URL=http://127.0.0.1:8080 CHROME=/usr/bin/google-chrome xvfb-run -a python3 mcp/test/preview_e2e.py

Checks the handshake, rendering, size reports, model-context updates, the Slides payload Copy for
Slides writes (same as the local server's), the /copy fallback when the converter can't load, the
mobile layout, and the fallback without result _meta. Screenshots go to mcp/test/.shots/.
"""
import functools, http.server, json, os, re, struct, subprocess, sys, threading, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
SITE = os.environ.get("SVGSLIDES_URL", "http://127.0.0.1:8080")
MIME = "application/x-vnd.google-docs-drawings-object+wrapped"
SHOTS = HERE / ".shots"
SHOTS.mkdir(exist_ok=True)
CIRCLE = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><circle cx="5" cy="5" r="4" fill="currentColor"/></svg>'


def rpc(method, params=None):
    req = urllib.request.Request(SITE + "/mcp", data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}).encode(),
                                 headers={"content-type": "application/json"})
    return json.load(urllib.request.urlopen(req))["result"]


def local_payload(args):
    script = ("import { callTool } from './src/tools.js';"
              f"const r = await callTool('svg_to_slides_payload', {json.dumps(args)}); process.stdout.write(r.structuredContent.payload);")
    return subprocess.run(["node", "--input-type=module", "-e", script], cwd=HERE.parent, capture_output=True, text=True, check=True,
                          env={**os.environ, "SVGSLIDES_URL": SITE}).stdout


def clipboard():
    raw = subprocess.run(["xclip", "-selection", "clipboard", "-o", "-t", "chromium/x-web-custom-data"], capture_output=True).stdout
    if len(raw) < 8:
        return {}
    pos, out = 8, {}
    def s16():
        nonlocal pos
        n, = struct.unpack_from("<i", raw, pos); pos += 4
        s = raw[pos:pos + 2 * n].decode("utf-16-le"); pos += (2 * n + 3) // 4 * 4
        return s
    for _ in range(struct.unpack_from("<I", raw, 4)[0]):
        k = s16(); out[k] = s16()
    return out


def norm(p):
    seen = {}
    return re.sub(r"ga[0-9a-f]{10}", lambda m: seen.setdefault(m.group(0), f"id{len(seen) + 1}"), p)


def serve(directory, port):
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(directory))
    h.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


fails = 0
def check(cond, what):
    global fails
    print(("ok   " if cond else "FAIL ") + what)
    fails += not cond


def main():
    # --- the server side
    tools = {t["name"]: t for t in rpc("tools/list")["tools"]}
    uri = "ui://svg-to-slides/icons.html"
    check(all(tools[n].get("_meta", {}).get("ui", {}).get("resourceUri") == uri for n in ("search_icons", "get_icon", "copy_for_slides_link"))
          and "_meta" not in tools["make_slides_file"], "tools/list: preview tools carry _meta.ui.resourceUri")
    check(rpc("resources/list")["resources"][0]["mimeType"] == "text/html;profile=mcp-app", "resources/list: the view, as text/html;profile=mcp-app")
    content = rpc("resources/read", {"uri": uri})["contents"][0]
    check(content["_meta"]["ui"]["csp"]["resourceDomains"] == ["https://svgslid.es"], "resources/read: CSP declares svgslid.es")
    # Point the view at the local site for this test (the converter and fallback previews load from it).
    html = content["text"].replace("const SITE = 'https://svgslid.es';", f"const SITE = '{SITE}';")
    csp = {"resourceDomains": [SITE]}

    serve(HERE / "apphost", 8091)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, headless=False, args=["--no-sandbox"])
        ctx = b.new_context(viewport={"width": 700, "height": 900})

        def open_case(name, args, result, **opt):
            pg = ctx.new_page()
            pg.goto("http://127.0.0.1:8091/host.html")
            case = {"html": opt.get("html", html), "csp": opt.get("csp", csp), "args": args, "result": result,
                    "theme": opt.get("theme", "light"), "platform": opt.get("platform", "web"), "sandbox": opt.get("sandbox", "allow-scripts")}
            pg.evaluate("(C) => start(C)", case)
            pg.wait_for_function("() => LOG.initialized && LOG.sizes.length", timeout=15000)
            fr = pg.frame_locator("#frame")
            fr.locator(".tile").first.wait_for(timeout=10000)
            time.sleep(0.6)
            pg.locator("#frame").screenshot(path=str(SHOTS / f"preview-{name}.png"))
            return pg, fr

        # 1. search results: nothing selected; pick three, recolor, copy
        args = {"query": "gauge", "limit": 8}
        res = rpc("tools/call", {"name": "search_icons", "arguments": args})
        n = len(res["structuredContent"]["results"])
        pg, fr = open_case("search", args, res)
        check(fr.locator(".tile").count() == n, f"search: {n} tiles from _meta bodies")
        check(fr.locator("img[src^='data:image/svg+xml']").count() == n, "search: previews are inline data, no network")
        check(pg.evaluate("LOG.sizes.at(-1).height") > 100, f"size-changed reported ({pg.evaluate('LOG.sizes.at(-1)')})")
        check(fr.locator("#copy").is_disabled(), "search: Copy disabled until something is picked")
        ids = res["structuredContent"]["results"]
        for i in (0, 1, 2):
            fr.locator(".tile").nth(i).click()
        fr.locator(".sw[data-c='#1A73E8']").click()
        time.sleep(0.6)
        picked = [x["id"] for x in ids[:3]]
        last = pg.evaluate("LOG.context.at(-1)")
        check(last and all(i in last["content"][0]["text"] for i in picked) and "#1A73E8" in last["content"][0]["text"], "model context names the picks and color")
        check(fr.locator("#copy").inner_text() == "Copy 3 for Slides", "Copy button counts the picks")
        fr.locator("#copy").click()
        fr.locator("#msg b").wait_for(timeout=5000)
        got = clipboard().get(MIME, "")
        want = local_payload({"icons": picked, "color": "#1A73E8", "size": "medium"})
        check(norm(got) == norm(want), f"Copy for Slides wrote the same payload as the local server ({len(got)} chars)")
        pg.locator("#frame").screenshot(path=str(SHOTS / "preview-search-picked.png"))
        pg.close()

        # 2. one icon with a credit line, dark theme
        args = {"icon": "twemoji:rocket"}
        res = rpc("tools/call", {"name": "get_icon", "arguments": args})
        pg, fr = open_case("icon-dark", args, res, theme="dark")
        check(fr.locator(".tile[aria-pressed='true']").count() == 1, "get_icon: the icon starts picked")
        check("CC BY" in fr.locator("#credits").inner_text(), "get_icon: credit line shown")
        pg.close()

        # 3. a copy link with icons and an SVG, on mobile: Slides file instead of Copy
        args = {"icons": ["lucide:gauge", "lucide:shield-check", "lucide:headset", "lucide:piggy-bank", "lucide:trending-up", "lucide:refresh-cw"], "svg": [CIRCLE], "color": "#0F9D58"}
        res = rpc("tools/call", {"name": "copy_for_slides_link", "arguments": args})
        pg, fr = open_case("copy-mobile", args, res, platform="mobile")
        check(fr.locator(".tile").count() == 7 and fr.locator(".tile[aria-pressed='true']").count() == 7, "copy link: 6 icons + 1 SVG, all picked")
        check(not fr.locator("#copy").is_visible() and fr.locator("#file").is_visible(), "mobile: Slides file replaces Copy")
        fr.locator("#file").click()
        time.sleep(0.4)
        m = pg.evaluate("LOG.messages.at(-1)")
        check(m and m["role"] == "user" and "lucide:gauge" in m["content"][0]["text"] and "#0F9D58" in m["content"][0]["text"], f"Slides file sends a chat message: {m and m['content'][0]['text']}")
        pg.close()

        # 4. converter blocked by the host's CSP: Copy opens the /copy page through the host
        args = {"icons": ["lucide:gauge", "lucide:headset"]}
        res = rpc("tools/call", {"name": "copy_for_slides_link", "arguments": args})
        pg, fr = open_case("blocked", args, res, csp={"resourceDomains": []})
        fr.locator("#copy").click()
        time.sleep(0.6)
        link = pg.evaluate("LOG.links.at(-1)")
        check(bool(link) and "/copy?icons=lucide:gauge,lucide:headset" in link, f"CSP-blocked copy opens the /copy link: {link}")
        pg.close()

        # 5. a host that drops result _meta: previews load from the site
        args = {"query": "rocket", "set": "lucide", "limit": 4}
        res = rpc("tools/call", {"name": "search_icons", "arguments": args})
        res.pop("_meta")
        pg, fr = open_case("no-meta", args, res)
        time.sleep(0.8)
        loaded = fr.locator("img").evaluate_all("(xs) => xs.filter((x) => x.naturalWidth > 0).length")
        check(fr.locator(".tile").count() == len(res["structuredContent"]["results"]) and loaded == fr.locator("img").count(), f"no _meta: {loaded} previews loaded from the site")
        pg.close()
        b.close()
    print(f"{'all passed' if not fails else f'{fails} failed'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
