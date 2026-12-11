#!/usr/bin/env python3
"""Theme inference on fixture sites that look like what's out there: Tailwind v4 (oklch variables),
shadcn/Next.js (raw HSL variables, next/font names), a dark site with uppercase tracked headings, a
site serving its own font file (matched by measurement), and an old-school inline-styled page. No
network: fixtures are served from memory.

    python3 deck/test/test_infer.py

fixtures/acme-sans.woff2 is Work Sans 400 (OFL, from @fontsource/work-sans) under another name.
"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1]))
from deck import color as C, fonts as F, infer, theme as T  # noqa: E402
from deck.web import FetchError, fetch  # noqa: E402

SITES = {
    "https://tw.example/": ("""<!doctype html><html><head><title>Northwind | Analytics for teams</title>
<link rel="stylesheet" href="/app.css"></head><body class="font-sans bg-white text-gray-900 antialiased">
<header class="bg-white"><a href="/"><svg class="logo" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/></svg></a></header>
<main><h1 class="text-5xl font-semibold tracking-tight text-gray-950">Answers for every team</h1>
<p class="text-lg text-gray-600">Northwind turns the questions your team asks every week into dashboards that update themselves, with no SQL.</p>
<a class="bg-brand-600 text-white rounded-lg px-4 py-2" href="/start">Start free</a>
<h2 class="text-3xl font-semibold text-gray-950">Built for speed</h2><h3 class="text-xl font-medium">Connect</h3>
<p class="text-base">Read more in <a class="text-brand-600 underline" href="/docs">the docs</a> and the changelog, updated every week for everyone.</p>
<i class="lucide lucide-rocket"></i></main><footer class="bg-gray-950 text-white">©</footer></body></html>""", {
        "/app.css": """@layer theme{:root,:host{--font-sans:"Inter Variable",ui-sans-serif,system-ui,sans-serif;
--color-gray-600:oklch(44.6% 0.03 256.802);--color-gray-900:oklch(21% 0.034 264.665);--color-gray-950:oklch(13% 0.028 261.692);
--color-white:#fff;--color-brand-600:oklch(0.55 0.22 264);--text-lg:1.125rem;--text-xl:1.25rem;--text-3xl:1.875rem;--text-5xl:3rem;
--tracking-tight:-0.025em;--radius-lg:0.5rem}}
@layer base{html{font-family:var(--font-sans);line-height:1.5}}
@layer utilities{.font-sans{font-family:var(--font-sans)}.bg-white{background-color:var(--color-white)}.text-gray-900{color:var(--color-gray-900)}
.text-gray-950{color:var(--color-gray-950)}.text-gray-600{color:var(--color-gray-600)}.text-5xl{font-size:var(--text-5xl);line-height:1}
.text-3xl{font-size:var(--text-3xl)}.text-xl{font-size:var(--text-xl)}.text-lg{font-size:var(--text-lg)}.text-base{font-size:1rem}
.font-semibold{font-weight:600}.font-medium{font-weight:500}.tracking-tight{letter-spacing:var(--tracking-tight)}
.bg-brand-600{background-color:var(--color-brand-600)}.text-brand-600{color:var(--color-brand-600)}.text-white{color:var(--color-white)}
.rounded-lg{border-radius:var(--radius-lg)}.bg-gray-950{background-color:var(--color-gray-950)}
.hover\\:bg-brand-700:hover{background-color:oklch(0.45 0.2 264)}}
@media (prefers-color-scheme:dark){body{background-color:#000;color:#fff}}
@media (min-width:1920px){.text-5xl{font-size:6rem}}"""}),

    "https://shad.example/": ("""<!doctype html><html lang="en"><head><meta property="og:site_name" content="Lumen">
<style>:root{--background:0 0% 100%;--foreground:222.2 84% 4.9%;--primary:262.1 83.3% 57.8%;--primary-foreground:210 20% 98%;
--secondary:24 95% 53%;--muted:210 40% 96.1%;--radius:0.75rem}
body{background-color:hsl(var(--background));color:hsl(var(--foreground));font-family:'__Inter_d65c78','__Inter_Fallback_d65c78'}
h1,h2{font-family:'__Playfair_Display_a1b2c3','__Playfair_Display_Fallback_a1b2c3';font-weight:700}
h1{font-size:3.75rem;line-height:1.05}h2{font-size:2.25rem}p{font-size:1.125rem;line-height:1.7}
.bg-primary{background-color:hsl(var(--primary))}.text-primary-foreground{color:hsl(var(--primary-foreground))}
.rounded-md{border-radius:calc(var(--radius) - 2px)}.bg-muted{background-color:hsl(var(--muted))}</style></head>
<body><main><h1>Light for every room</h1><p>Lumen designs lamps that respond to the time of day and the people in the room, quietly and well.</p>
<button class="bg-primary text-primary-foreground rounded-md">Shop lamps</button><section class="bg-muted"><h2>Why Lumen</h2></section>
<p>Read <a href="/story">our story</a> to see how we started with one lamp in one apartment.</p></main></body></html>""", {}),

    "https://dark.example/": ("""<html><head><title>FORGE — Industrial software</title><link rel=stylesheet href="s.css"></head>
<body><nav class=nav><img class="site-logo" src="/img/forge.svg" alt="Forge"></nav>
<h1>BUILT FOR THE FLOOR</h1><p class=lede>Forge runs scheduling, maintenance and quality for plants that never stop, from one screen on the floor.</p>
<a class="btn btn-primary" href="/demo">Book a demo</a><h2>Uptime</h2></body></html>""", {
        "/s.css": """body{background:#0A0A0A;color:#EDEDED;font:400 17px/1.6 "GT America", "Helvetica Neue", Helvetica, Arial, sans-serif}
h1,h2{text-transform:uppercase;letter-spacing:.08em;font-weight:800}h1{font-size:72px}h2{font-size:40px}
.btn{border-radius:0;padding:12px 20px}.btn-primary{background:#FF4F00;color:#000}.nav{background-color:#111}a{color:#FF4F00}"""}),

    "https://acme.example/": ("""<html><head><title>Acme Co</title><link rel="stylesheet" href="/a.css"></head><body>
<h1>Acme makes it simple</h1><h2>Features</h2><p>A paragraph about the product that is long enough to count as body copy for the inference rules.</p>
<a class=button href=#>Try it</a></body></html>""", {
        "/a.css": """@font-face{font-family:"Acme Sans";src:url(/fonts/acme-sans.woff2) format("woff2");font-weight:400}
h1,h2{font-family:"Acme Sans",sans-serif;color:#0B3D2E}h1{font-size:52px}h2{font-size:32px}body{font-family:Georgia,serif;font-size:18px}
.button{background-color:#12A150;color:white;border-radius:999px}"""}),

    "https://classic.example/": ("""<html><body bgcolor=white style="font: 16px/1.5 Georgia, serif; color: #333">
<h1 style="font: bold 40px 'Helvetica Neue', Arial, sans-serif; color: #8B0000">The Daily Classic</h1>
<p>Since 1998 we have been publishing a page that looks exactly like this, and our readers would not have it any other way.</p>
<p><a href="/archive" style="color:#8B0000">Archive</a></p></body></html>""", {}),
}


def fetch_fn(site):
    def f(url, accept="*/*", max_bytes=3_000_000):
        path = "/" + url.split("/", 3)[3] if url.count("/") >= 3 else "/"
        if path.startswith("/fonts/"):
            return url, "font/woff2", (HERE / "fixtures" / path.split("/")[-1]).read_bytes()
        files = SITES[site][1]
        key = path if path in files else "/" + path.lstrip("/")
        if key not in files:
            raise FetchError(f"{url} returned HTTP 404")
        return url, "text/css", files[key].encode()
    return f


ok = 0
def check(cond, what):
    global ok
    assert cond, what
    ok += 1


def run(site):
    return infer.infer_html(SITES[site][0], site, fetch_fn=fetch_fn(site))


t = run("https://tw.example/")
c = t["colors"]
check(C.distance(c["accent1"], C.parse("oklch(0.55 0.22 264)")[0]) < 0.02, f"tailwind: brand from the button, {c['accent1']} {t['sources']['colors.accent1']}")
check(c["background"] == "#FFFFFF" and C.distance(c["text"], C.parse("oklch(21% 0.034 264.665)")[0]) < 0.02, f"tailwind: dark-mode rules ignored, {c['text']}")
check(t["fonts"]["heading"]["family"] == "Inter" and t["fonts"]["heading"]["weight"] == 600, f"tailwind: Inter 600 heading {t['fonts']['heading']}")
check(abs(t["type"]["tracking"]["heading"] + 0.025) < 1e-6, f"tailwind: tracking-tight {t['type']['tracking']}")
check(t["evidence"]["sizes_px"]["h"][0] == 48.0, f"tailwind: h1 48px, not the 1920px media query {t['evidence']['sizes_px']}")
check(t["radius"] == 4.8 and t["icons"]["set"] == "lucide" and t["logo"] and 'viewBox="0 0 24 24"' in t["logo"]["svg"], f"tailwind: radius, icons, logo {t['radius']} {t['icons']} {t['logo']}")
check(t["name"] == "Analytics for teams", t["name"])

t = run("https://shad.example/")
c = t["colors"]
check(C.distance(c["accent1"], C.parse("hsl(262.1 83.3% 57.8%)")[0]) < 0.02, f"shadcn: primary from raw HSL variables {c['accent1']}")
check(any(C.distance(c[f"accent{i}"], C.parse("hsl(24 95% 53%)")[0]) < 0.02 for i in range(2, 7)), f"shadcn: --secondary kept as an accent {c}")
check(t["fonts"]["body"]["family"] == "Inter" and t["fonts"]["heading"]["family"] == "Playfair Display", f"shadcn: next/font names {t['fonts']['heading']['family']} / {t['fonts']['body']['family']}")
check(t["radius"] == 6.0 and t["name"] == "Lumen", f"shadcn: radius calc(0.75rem - 2px)=10px → 6pt; name {t['radius']} {t['name']}")
check(C.distance(c["background2"], C.parse("hsl(210 40% 96.1%)")[0]) < 0.03, f"shadcn: muted section as second surface {c['background2']}")

t = run("https://dark.example/")
c = t["colors"]
check(t["dark"] and c["background"] == "#0A0A0A" and c["text"] == "#EDEDED", f"dark: {c['background']} {c['text']}")
check(c["accent1"] == "#FF4F00", f"dark: orange accent {c['accent1']}")
check(t["type"]["heading_case"] == "upper" and abs(t["type"]["tracking"]["heading"] - 0.08) < 1e-6, f"dark: caps + tracking {t['type']}")
check(t["fonts"]["heading"]["family"] == "Inter Tight" and t["fonts"]["heading"]["how"] == "equivalent", f"dark: GT America look-alike {t['fonts']['heading']}")
check(t["fonts"]["heading"]["weight"] == 800 and t["radius"] == 0, f"dark: weight 800, square corners {t['fonts']['heading']['weight']} {t['radius']}")
check(t["logo"]["url"] == "https://dark.example/img/forge.svg", f"dark: logo {t['logo']}")
check(t["name"] == "Industrial software" or t["name"].startswith("FORGE"), t["name"])

t = run("https://acme.example/")
h = t["fonts"]["heading"]
check(h["how"] == "nearest" and (h["family"] == "Work Sans" or "Work Sans" in [a["family"] for a in h["alternatives"]]),
      f"acme: unknown 'Acme Sans' measured from its file → {h['family']} {h['score']} {h['alternatives']}")
check(t["fonts"]["body"]["family"] == "Georgia", f"acme: Georgia body {t['fonts']['body']}")
check(t["radius"] == "pill" and t["colors"]["accent1"] == "#12A150", f"acme: pill button, green {t['radius']} {t['colors']['accent1']}")
check(t["colors"]["text2"] == "#0B3D2E", f"acme: deep green headings as text2 {t['colors']['text2']}")

t = run("https://classic.example/")
check(t["colors"]["text"] == "#333333" and t["colors"]["accent1"] == "#8B0000", f"classic: inline styles {t['colors']}")
check(t["fonts"]["body"]["family"] == "Georgia" and t["fonts"]["heading"]["family"] in ("Arimo", "Arial"), f"classic: {t['fonts']['heading']['family']} / {t['fonts']['body']['family']}")

# Every theme is complete and readable
for site in SITES:
    t = run(site)
    check(all(t["colors"].get(r) for r in T.ROLES), f"{site}: all roles")
    check(C.contrast(t["colors"]["text"], t["colors"]["background"]) >= 4.5, f"{site}: text contrast")
    check(len(set(T.to_scheme(t).values())) >= 10, f"{site}: distinct scheme colors {T.to_scheme(t)}")

# Fetching stays on the public internet
for bad in ("http://127.0.0.1/", "http://169.254.169.254/latest/", "http://localhost:8080/", "file:///etc/passwd"):
    try:
        fetch(bad)
        check(False, f"fetched {bad}")
    except FetchError:
        check(True, bad)

# Font ladder spot checks
for name, want in [("__Inter_d65c78", "Inter"), ("Helvetica", "Arimo"), ("Calibri", "Carlito"), ("Overpass SemiBold", "Overpass"),
                   ("Proxima Nova", "Montserrat"), ("Verdana", "Verdana")]:
    check(F.match(name)["family"] == want, f"match {name} → {F.match(name)}")

print(f"theme inference: {ok} checks passed")
