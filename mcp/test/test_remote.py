#!/usr/bin/env python3
"""Protocol and tool checks for the remote MCP server (cloud/mcp_server.py), run in-process.

    python3 mcp/test/test_remote.py

Needs cloud/requirements.txt (plus httpx for FastAPI's TestClient) and an icon database at
cloud/data/icons.db (tools/icons/build_db.py; a few sets are enough: lucide, tabler, logos,
simple-icons, twemoji). Drive upload is replaced by a stub.
"""
import base64, json, os, sys, zipfile, zlib
from pathlib import Path

CLOUD = Path(__file__).resolve().parents[2] / "cloud"
os.chdir(CLOUD)
sys.path[:0] = [str(CLOUD), str(CLOUD.parent)]

import drive  # noqa: E402
uploaded, blobs = [], {}
drive.upload_and_share = lambda p, email=None: (uploaded.append(Path(p).name), blobs.__setitem__(Path(p).name, Path(p).read_bytes()),
                                                "https://drive.google.com/file/d/TEST/view")[2]

from fastapi.testclient import TestClient  # noqa: E402
import main  # noqa: E402

c = TestClient(main.app)
n = 0


def rpc(method, params=None, notify=False):
    global n
    n += 1
    msg = {"jsonrpc": "2.0", "method": method, **({} if notify else {"id": n}), **({"params": params} if params is not None else {})}
    r = c.post("/mcp", json=msg, headers={"Accept": "application/json, text/event-stream", "MCP-Protocol-Version": "2025-06-18"})
    return r


def call(name, args):
    r = rpc("tools/call", {"name": name, "arguments": args})
    assert r.status_code == 200, r.text
    return r.json()["result"]


ok = 0
def check(cond, what):
    global ok
    assert cond, what
    ok += 1


# --- protocol
r = rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}})
res = r.json()["result"]
check(res["protocolVersion"] == "2025-06-18" and res["serverInfo"]["name"] == "svg-to-slides", "initialize")
check(rpc("initialize", {"protocolVersion": "1999-01-01"}).json()["result"]["protocolVersion"] == "2025-11-25", "version fallback")
check(rpc("notifications/initialized", notify=True).status_code == 202, "notification -> 202")
check(rpc("ping").json()["result"] == {}, "ping")
tools = {t["name"]: t for t in rpc("tools/list").json()["result"]["tools"]}
check(set(tools) == {"search_icons", "get_icon", "list_icon_sets", "copy_for_slides_link", "make_slides_file", "search_help",
                     "infer_theme", "match_font", "build_deck", "check_deck", "get_presentation_skill",
                     "list_layouts", "make_grid", "unslop"}, f"tool list {sorted(tools)}")
check("files" not in tools["copy_for_slides_link"]["inputSchema"]["properties"], "local-only property stripped")
check("$ref" not in json.dumps(tools), "refs resolved")
check(rpc("nope").json()["error"]["code"] == -32601, "unknown method")
check(rpc("tools/call", {"name": "nope", "arguments": {}}).json()["error"]["code"] == -32602, "unknown tool")
check(c.post("/mcp", content=b"{bad").status_code == 400, "parse error")
batch = c.post("/mcp", json=[{"jsonrpc": "2.0", "id": "a", "method": "ping"}, {"jsonrpc": "2.0", "method": "notifications/initialized"}]).json()
check(isinstance(batch, list) and len(batch) == 1 and batch[0]["id"] == "a", "batch")
check(c.get("/mcp", headers={"Accept": "text/event-stream"}).status_code == 405, "GET event-stream -> 405")
page = c.get("/mcp", headers={"Accept": "text/html"})
check(page.status_code == 200 and "SVG to Slides MCP server" in page.text and "https://svgslid.es/mcp" in page.text, "GET /mcp page")
check("copy_for_slides" in c.get("/mcp.md").text, "/mcp.md")
pre = c.options("/mcp", headers={"Origin": "https://example.com", "Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "content-type,mcp-protocol-version"})
check(pre.status_code == 200 and pre.headers.get("access-control-allow-origin") == "*", "CORS preflight")

# --- discovery
ard = c.get("/.well-known/ard.json").json()
e = ard["entries"][0]
check(e["identifier"].startswith("urn:air:") and e["type"] == "application/mcp-server-card+json" and e["url"].endswith("server-card.json"), "ard")
check(2 <= len(e["representativeQueries"]) <= 5, "ard queries")
card = c.get("/.well-known/mcp/server-card.json").json()
check(card["remotes"][0]["url"] == "https://svgslid.es/mcp", "server card")

# --- icons
s = call("search_icons", {"query": "house", "limit": 5})
items = s["structuredContent"]["results"]
check(not s["isError"] and items and all(":" in i["id"] for i in items) and "lucide:house" in s["content"][0]["text"] + json.dumps(items), "search house")
s2 = call("search_icons", {"query": "github", "kind": "brand", "limit": 3})
check(all(i["kind"] == "brand" for i in s2["structuredContent"]["results"]), "kind filter")
s3 = call("search_icons", {"query": "star", "credit_free": True, "set": "twemoji"})
check(s3["structuredContent"]["total"] == 0, "twemoji is CC BY, so no credit-free results")
g = call("get_icon", {"icon": "lucide:house", "color": "#0066ff"})
d = g["structuredContent"]
check(d["svg"].startswith("<svg") and "#0066FF" in d["svg"] and "currentColor" not in d["svg"], "get_icon recolor")
check(d["copy_for_slides_link"] == "https://svgslid.es/copy?icons=lucide:house&color=0066ff", d["copy_for_slides_link"])
check(call("get_icon", {"icon": "https://svgslid.es/icons/tabler/star"})["structuredContent"]["id"] == "tabler:star", "icon URL form")
tw = call("get_icon", {"icon": "twemoji:rocket"})["structuredContent"]
check(tw["credit_required"] and "CC BY" in tw["credit_line"], "credit line")
bad = call("get_icon", {"icon": "lucide:not-a-real-icon-xyz"})
check(bad["isError"] and "search_icons" in bad["content"][0]["text"], "missing icon is a tool error")
check(call("get_icon", {"icon": "lucide:house", "color": "blue"})["isError"], "bad color")
sets = call("list_icon_sets", {"collection": "Logos"})["structuredContent"]["sets"]
check(sets and all(x["collection"] == "Logos" for x in sets), "sets by collection")

# --- copy links
L = call("copy_for_slides_link", {"icons": ["lucide:house", "twemoji:rocket"], "color": "#FF0000", "size": "large"})
url = L["structuredContent"]["url"]
check(url == "https://svgslid.es/copy?icons=lucide:house,twemoji:rocket&color=ff0000&size=l", url)
check(L["structuredContent"]["credit_lines"] and "Credit lines" in L["content"][0]["text"], "credits in link result")
svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><circle cx="5" cy="5" r="4" fill="currentColor"/></svg>'
L2 = call("copy_for_slides_link", {"svg": [svg], "size_pt": 100})["structuredContent"]["url"]
frag = L2.split("#svg=")[1]
back = zlib.decompress(base64.urlsafe_b64decode(frag + "=" * (-len(frag) % 4)), -15).decode()
check(back == svg and "?size=100" in L2, "svg travels in the fragment")
check(call("copy_for_slides_link", {})["isError"], "empty request")
check(call("copy_for_slides_link", {"svg": ["not svg"]})["isError"], "not svg")
check(call("copy_for_slides_link", {"files": ["/tmp/a.svg"]})["isError"], "files refused remotely")
big = '<svg xmlns="http://www.w3.org/2000/svg">' + "".join(f'<path d="M{i} {i*7%13} L{i*3%17} {i}"/>' for i in range(20000)) + "</svg>"
check(call("copy_for_slides_link", {"svg": [big]})["isError"], "oversize link refused")
for u in ("http://127.0.0.1/x.svg", "http://169.254.169.254/computeMetadata/v1/", "http://localhost:8080/icons/lucide/house.svg", "file:///etc/passwd", "ftp://example.com/a.svg"):
    rr = call("copy_for_slides_link", {"urls": [u]})
    check(rr["isError"], f"blocked {u}: {rr}")
check(c.get("/copy?icons=lucide:house").status_code == 200 and "copy.js" in c.get("/copy").text, "/copy page")
check('noindex' in c.get("/copy").text, "/copy is noindex")

# --- Slides file (Drive stubbed)
f = call("make_slides_file", {"icons": ["lucide:house", "tabler:star"], "svg": [svg], "title": "Team icons"})
check(not f["isError"] and f["structuredContent"]["slides"] == 3 and uploaded[-1] == "Team icons.pptx", f)

# --- help
h = call("search_help", {"query": "combine shapes"})
check(h["structuredContent"]["results"] and "svgslid.es" in h["structuredContent"]["results"][0]["url"], "help search")

# --- themes
th = call("infer_theme", {"colors": {"accent1": "oklch(0.62 0.2 25)"}, "heading_font": "Proxima Nova", "name": "Hints only"})
d = th["structuredContent"]
check(not th["isError"] and d["fonts"]["heading"]["family"] == "Montserrat" and d["fonts"]["body"]["family"] == "Montserrat"
      and d["colors"]["accent1"].startswith("#") and len(d["colors"]) == 11, f"infer_theme from hints {th['content'][0]['text'][:200]}")
check("Show the user this theme" in th["content"][0]["text"], "infer_theme asks for review")
check(call("infer_theme", {})["isError"], "infer_theme needs a url or hints")
check(call("infer_theme", {"colors": {"primary": "#f00"}})["isError"], "unknown color role")
blocked = call("infer_theme", {"url": "http://127.0.0.1:8080/"})
check(blocked["isError"] and "public address" in blocked["content"][0]["text"], f"infer_theme won't read private addresses {blocked}")
mf = call("match_font", {"font": "'Helvetica Neue', Arial, sans-serif", "weight": 700})
check(mf["structuredContent"]["family"] in ("Arimo", "Arial"), f"match_font {mf}")

# --- decks
import io  # noqa: E402
from pptx import Presentation  # noqa: E402
deck = {"title": "Pilot deck", "colors": {"accent1": "#0066FF"}, "heading_font": "Overpass", "body_font": "Inter", "slides": [
    {"title": "A pilot deck", "subtitle": "Built from content and a theme."},
    {"title": "Three things", "items": [{"icon": "gauge", "title": "Fast", "text": "One call."},
                                        {"icon": "shield-check", "title": "Safe", "text": "Public addresses only."},
                                        {"icon": "lucide:refresh-cw", "title": "Repeatable", "text": "Same content, same deck."}]},
    {"title": "Numbers", "stats": [{"value": "6", "label": "layouts in the file"}, {"value": "14", "label": "slide layouts in the builder"}]},
    {"title": "Thanks", "cta": "svgslid.es"}]}
b = call("build_deck", deck)
bd = b["structuredContent"]
check(not b["isError"] and uploaded[-1] == "Pilot deck.pptx" and [x["layout"] for x in bd["slides"]] == ["cover", "cards", "stats", "closing"]
      and not bd["warnings"], f"build_deck {b['content'][0]['text'][:400]}")
prs = Presentation(io.BytesIO(blobs["Pilot deck.pptx"]))
check(len(prs.slides) == 4 and [l.name for l in prs.slide_layouts][:6] == ["Cover", "Title and Body", "Section", "Two Column", "Title Only", "Blank"],
      "deck slides and base layouts")
check(bd.get("fonts", {}).get("tied_runs", 0) > 0 and "Theme and grid:" in b["content"][0]["text"], "build_deck reports the theme ties")
grps = [sh for sh in prs.slides[1].shapes if sh.shape_type == 6]
check(len(grps) == 3, f"three icons as shape groups, got {len(grps)}")
long = dict(deck, slides=[deck["slides"][0], {"title": "Too much", "items": [{"title": "x", "text": "word " * 120}] * 3}])
lw = call("build_deck", long)
check(not lw["isError"] and lw["structuredContent"]["warnings"] and "characters" in lw["content"][0]["text"], "overflow reported with a budget")
check(call("build_deck", {"slides": []})["isError"], "empty deck refused")

# --- the presentation-reasoning skill in the flow
init = rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}}).json()["result"]
check("get_presentation_skill" in init["instructions"] and "prompts" in init["capabilities"], "server instructions point to the skill")
pl = rpc("prompts/list").json()["result"]["prompts"]
check([p["name"] for p in pl] == ["presentation-reasoning"], f"prompt listed {pl}")
pg = rpc("prompts/get", {"name": "presentation-reasoning", "arguments": {"material": "Q3 churn notes", "audience": "CFO"}}).json()["result"]
check("Pyramid Principle" in pg["messages"][0]["content"]["text"] and "Q3 churn notes" in pg["messages"][0]["content"]["text"]
      and pg["messages"][1]["content"]["resource"]["mimeType"] == "application/schema+json", "prompt carries the skill, the material and the schema")
check("error" in rpc("prompts/get", {"name": "nope"}).json(), "unknown prompt refused")
uris = [r["uri"] for r in rpc("resources/list").json()["result"]["resources"]]
check({"skill://presentation-reasoning/SKILL.md", "skill://presentation-reasoning/REFERENCE.md", "skill://presentation-reasoning/deck.schema.json"} <= set(uris), f"skill resources {uris}")
rd = rpc("resources/read", {"uri": "skill://presentation-reasoning/deck.schema.json"}).json()["result"]["contents"][0]
check(json.loads(rd["text"])["$id"] == "urn:presentation-reasoning:deck:1.0", "schema resource")
sk = call("get_presentation_skill", {})
check(not sk["isError"] and "Operating mandate" in sk["content"][0]["text"] and "check_deck" in sk["content"][0]["text"], "skill tool with renderer notes")
check("Framework router" in call("get_presentation_skill", {"part": "reference"})["content"][0]["text"], "reference part")
check(call("get_presentation_skill", {"part": "x"})["isError"], "bad part refused")
pilot = json.loads((CLOUD.parent / "deck" / "test" / "fixtures" / "validation-pilot.deck.json").read_text())
ck = call("check_deck", {"deck": pilot, "colors": {"accent1": "#0066FF"}})
cd = ck["structuredContent"]
check(not ck["isError"] and cd["status"] == "provisional" and len(cd["headlines"]) == 5
      and any(d["component"] == "S6c1" for d in cd["deviations"]), f"check_deck on the worked example: {ck['content'][0]['text'][:300]}")
check([x["layout"] for x in cd["slides"]] == ["cover", "statement", "chart", "stats", "table", "closing", "bullets"], f"layouts {[x['layout'] for x in cd['slides']]}")
check(cd["validation"]["render_status"] == "spec_only" and next(g for g in cd["gates"] if g["id"].startswith("G12"))["status"] == "pass", "check makes no file")
broken = dict(pilot, root_claim_id="NOPE", slides=pilot["slides"] + [{"id": "S0", "role": "evidence", "headline": "x", "claim_ids": ["C9"], "components": []}])
bk = call("check_deck", {"deck": broken})
check(bk["structuredContent"]["status"] == "blocked" and "duplicate id S0" in bk["content"][0]["text"] and "C9" in bk["content"][0]["text"], "broken references block")
check(call("build_deck", {"deck": broken})["isError"], "build_deck refuses a deck that fails G12")
bdk = call("build_deck", {"deck": pilot, "colors": {"accent1": "#0066FF"}})
bv = bdk["structuredContent"]
check(not bdk["isError"] and uploaded[-1] == "Request approval cycle time.pptx" and bv["validation"]["render_status"] == "rendered_unverified"
      and bv["validation"]["status"] == "provisional" and bv["slides"][2]["slide"] == "S2", f"build_deck with the deck object: {bdk['content'][0]['text'][:400]}")
pp = Presentation(io.BytesIO(blobs["Request approval cycle time.pptx"]))
check(any(sh.has_table for sh in pp.slides[4].shapes) and "Source: Request log" in "".join(sh.text_frame.text for sh in pp.slides[2].shapes if sh.has_text_frame),
      "table and sources on the slides")

# --- layout library, grid and unslop
ll = call("list_layouts", {})
ids = [x["id"] for x in ll["structuredContent"]["layouts"]]
check(not ll["isError"] and {"cover", "exec_summary", "heatmap", "scr", "people", "persona_pair"} <= set(ids) and "Planned" in ll["content"][0]["text"], "list_layouts")
check(all(x["family"] in ("pitch", "both") for x in call("list_layouts", {"family": "pitch", "built_only": True})["structuredContent"]["layouts"]), "family filter")
check(call("list_layouts", {"family": "x"})["isError"], "bad family")
mg = call("make_grid", {"columns": 12, "rows": 4, "body": 18, "show": ["margins", "columns", "baseline"]})
gd = mg["structuredContent"]
check(not mg["isError"] and gd["grid"]["type_area"] == [36, 36, 648, 312] and gd["findings"] == [] and gd["type"]["body"]["leading"] == 24, f"make_grid {gd['grid']}")
url = gd["copy_for_slides_link"]
check(url.startswith("https://svgslid.es/copy?size=720#svg=") and gd["svg"].count("<rect") == 13, "grid paste link")
back = zlib.decompress(base64.urlsafe_b64decode(url.split("#svg=")[1] + "==="), -15).decode()
check(back == gd["svg"], "grid SVG travels in the link")
check(any("32" in f for f in call("make_grid", {"rows": 8})["structuredContent"]["findings"]), "Brockmann field count")
check(call("make_grid", {"show": ["nope"]})["isError"] and call("make_grid", {"columns": 40})["isError"], "make_grid input checks")
mt = call("make_grid", {"theme": th["structuredContent"], "type_system": "canon", "columns": 6, "rows": 3})
check(not mt["isError"] and mt["structuredContent"]["grid"]["columns"] == 6 and mt["structuredContent"]["type"]["title"]["size"] == 2 * mt["structuredContent"]["type"]["body"]["size"], "theme grid, canon type")
us = call("unslop", {})
check(not us["isError"] and len(us["structuredContent"]["tells"]) >= 12 and us["structuredContent"]["sources"], "unslop catalog")
ut = call("unslop", {"titles": ["Churn: the silent killer"], "text": "It's not about price, it's about trust"})
check({f["tell"] for f in ut["structuredContent"]["findings"]} >= {"formula_title", "contrast_formula"}, f"unslop text {ut['content'][0]['text']}")
check(call("unslop", {"titles": "Churn fell to 4% after the pricing change"})["content"][0]["text"] == "No tells found.", "clean title")
usl = call("unslop", {"slides": [{"title": "Cover"}] + [{"eyebrow": "Note", "title": f"Point {i}", "body": "Text."} for i in range(5)]})
check("above_title" in {f["tell"] for f in usl["structuredContent"]["findings"]}, "unslop on slides")
check("Unslop" in call("get_presentation_skill", {})["content"][0]["text"], "skill lists the tells")
gb = call("build_deck", {"title": "Grid deck", "colors": {"accent1": "#0066FF"}, "type_system": "canon", "grid": {"columns": 6},
                          "slides": [{"title": "Cover"}, {"title": "Findings", "tracker": "Summary",
                                      "findings": [{"headline": "Usage plans grow fastest.", "points": ["Mid-market most"]},
                                                   {"headline": "Churn sits in irregular accounts.", "points": ["One in five"]}]}]})
gbd = gb["structuredContent"]
check(not gb["isError"] and [x["layout"] for x in gbd["slides"]] == ["cover", "exec_summary"] and "unslop" in gbd, f"build_deck with grid {gb['content'][0]['text'][:300]}")
gp = Presentation(io.BytesIO(blobs["Grid deck.pptx"]))
gz = zipfile.ZipFile(io.BytesIO(blobs["Grid deck.pptx"]))
gpres = gz.read("ppt/presentation.xml").decode()
check(gpres.count("<p15:guide ") == 12 + 8, f"6 × 4 grid as Slides guides: {gpres.count('<p15:guide ')}")
check(not [sh for sh in gp.slides[1].shapes if sh.name.startswith("Grid · ")] and any(sh.name == "Tracker" for sh in gp.slides[1].shapes),
      "no grid shapes; tracker on the section's first slide")
check(call("build_deck", {"slides": [{"title": "x"}], "type_system": "golden"})["isError"], "bad type_system")

print(f"remote MCP: {ok} checks passed")
