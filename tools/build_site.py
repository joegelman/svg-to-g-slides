#!/usr/bin/env python3
"""Build svgslid.es SEO/AEO assets. Idempotent: safe to re-run.

Generates into cloud/static/:
  - <slug>.html keyword landing pages (from tools/site_content.py)
  - md/<page>.md agent-readable markdown for every content page
  - sitemap.xml, robots.txt, llms.txt, llms-full.txt, 404.html
and patches existing pages in place:
  - title/description/OG/Twitter, canonical, robots noindex, markdown alternate link
  - JSON-LD, analytics head block, UTM-tagged + data-cta Chrome Web Store links,
    guides footer nav, /static/site.js

Usage: python3 tools/build_site.py   (reads GA4 measurement ID from tools/ga_id.txt if present)
"""
import datetime as dt
import html
import json
import re
from pathlib import Path

import product as PR
import site_content as C

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "cloud" / "static"
MD = STATIC / "md"
TODAY = dt.date.today().isoformat()

# ------------------------------------------------------------- lastmod
# Sitemap lastmod and BlogPosting dateModified move only when content changes.
# tools/lastmod.json maps a key to [content hash, date]; first sighting uses `seed`.
import hashlib, subprocess
LASTMOD_FILE = Path(__file__).parent / "lastmod.json"
try:
    _LM = json.loads(LASTMOD_FILE.read_text())
except (OSError, ValueError):
    _LM = {}

def git_date(path):
    """Last commit date of a file; today if it has uncommitted changes."""
    try:
        root = Path(__file__).parent.parent
        if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", str(path)], cwd=root).returncode != 0:
            return TODAY
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(path)], capture_output=True, text=True,
                             cwd=Path(__file__).parent.parent).stdout.strip()
        return out or TODAY
    except OSError:
        return TODAY

REBASE = False  # --rebase-lastmod: take the current content as unchanged since each stored date

def lastmod(key, content, seed=None):
    h = hashlib.sha256(content.replace(TODAY, "").encode()).hexdigest()[:16]
    prev = _LM.get(key)
    if prev and prev[0] == h:
        return prev[1]
    if prev and REBASE:
        _LM[key] = [h, prev[1]]
        return prev[1]
    date = TODAY if prev else (seed or TODAY)
    _LM[key] = [h, date]
    return date

def core(doc):
    """A page without the chrome every page shares (nav, footer, shared CSS), so that
    adding a nav link does not move every page's lastmod."""
    doc = re.sub(r'<nav class="nav">.*?</nav>', "", doc, count=1, flags=re.S)
    doc = re.sub(r"<!-- sitefoot:start -->.*?<!-- sitefoot:end -->", "", doc, flags=re.S)
    doc = re.sub(r'<style id="sw">.*?</style>', "", doc, flags=re.S)
    return re.sub(r"\n\s*\n+", "\n", doc)

def save_lastmod():
    LASTMOD_FILE.write_text(json.dumps(_LM, indent=1, sort_keys=True) + "\n")

def post_modified(p):
    src = json.dumps({k: v for k, v in p.items()}, sort_keys=True, default=str)
    return max(p["date"], lastmod("post:" + p["slug"], src, seed=p.get("updated") or p["date"]))
GA_FILE = ROOT / "tools" / "ga_id.txt"
GA_ID = GA_FILE.read_text().strip() if GA_FILE.exists() else ""
GTM_ID = "GTM-MTPNJHCL"

def esc(s):  # attribute-safe text from strings that may contain entities
    return html.escape(html.unescape(re.sub(r"<[^>]+>", "", s)), quote=True)

def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))

# ---------------------------------------------------------------- head pieces
def analytics_block():
    ga = ""
    if GA_ID:
        ga = (f'  <script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>\n'
              f"  <script>gtag('config', '{GA_ID}');</script>\n")
    return ("  <!-- analytics:start -->\n"
            "  <script>\n"
            "    window.dataLayer = window.dataLayer || [];\n"
            "    function gtag(){dataLayer.push(arguments);}\n"
            "    gtag('js', new Date());\n"
            "  </script>\n"
            f'  <script async src="https://www.googletagmanager.com/gtm.js?id={GTM_ID}"></script>\n'
            f"{ga}"
            "  <!-- analytics:end -->\n")

ANALYTICS_RE = re.compile(r"  <!-- (?:Google tag|analytics:start) -->.*?(?:</script>\n(?=  <meta name=\"viewport\")|<!-- analytics:end -->\n)", re.S)

def set_analytics(doc):
    if ANALYTICS_RE.search(doc):
        return ANALYTICS_RE.sub(lambda m: analytics_block(), doc, count=1)
    return doc.replace('<meta charset="utf-8">\n', '<meta charset="utf-8">\n' + analytics_block(), 1)

def org_ld(full=False):
    org = {"@type": "Organization", "@id": C.SITE + "/#org", "name": "SVG to Slides", "url": C.SITE + "/",
           "logo": {"@type": "ImageObject", "url": C.SITE + "/static/favicon.png"}}
    if full:
        org = {"@context": "https://schema.org", **org,
               "alternateName": "svgslid.es", "email": "shares@svgslid.es",
               "founder": {"@type": "Person", "name": "Joe Gelman"},
               "sameAs": [C.CWS, C.MARKETPLACE, C.GITHUB]}
    return org

def software_ld():
    return {
        "@context": "https://schema.org", "@type": "SoftwareApplication", "@id": C.SITE + "/#app",
        "name": "SVG to Slides", "url": C.SITE + "/",
        "applicationCategory": "DesignApplication", "operatingSystem": "Chrome",
        "description": "Free Chrome extension that inserts SVG files into Google Slides as native, editable shapes.",
        "downloadUrl": C.CWS, "installUrl": C.CWS, "sameAs": [C.CWS, C.MARKETPLACE],
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "image": C.SITE + "/static/og-image.png",
        "author": {"@type": "Person", "name": "Joe Gelman"},
        "publisher": org_ld(),
    }

def faq_ld(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": plain(q),
                            "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in faq]}

def crumbs_ld(name, path):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "SVG to Slides", "item": C.SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": plain(name), "item": C.SITE + path}]}

def crumbs_multi(items):
    out = [{"@type": "ListItem", "position": 1, "name": "SVG to Slides", "item": C.SITE + "/"}]
    out += [{"@type": "ListItem", "position": i + 2, "name": plain(n), "item": C.SITE + u} for i, (n, u) in enumerate(items)]
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": out}

def howto_ld(name, steps):
    return {"@context": "https://schema.org", "@type": "HowTo", "name": plain(name),
            "tool": [{"@type": "HowToTool", "name": "SVG to Slides Chrome extension"}],
            "step": [{"@type": "HowToStep", "position": i + 1, "name": plain(t), "text": plain(d)}
                     for i, (t, d) in enumerate(steps)]}

def ld_block(objs):
    body = "\n".join(f'  <script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>' for o in objs)
    return f"  <!-- ld:start -->\n{body}\n  <!-- ld:end -->\n"

def set_ld(doc, objs):
    doc = re.sub(r"  <!-- ld:start -->.*?<!-- ld:end -->\n", "", doc, flags=re.S)
    return doc.replace("</head>", ld_block(objs) + "</head>", 1) if objs else doc

def set_meta(doc, path, title=None, desc=None, noindex=False, md=None):
    url = C.SITE + path
    if title:
        doc = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title, quote=False)}</title>", doc, count=1, flags=re.S)
        for prop in ("og:title", "twitter:title"):
            attr = "property" if prop.startswith("og") else "name"
            doc = re.sub(rf'<meta {attr}="{prop}" content="[^"]*">', f'<meta {attr}="{prop}" content="{esc(title)}">', doc)
    if desc:
        doc = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">', doc)
        doc = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(desc)}">', doc)
        doc = re.sub(r'<meta name="twitter:description" content="[^"]*">', f'<meta name="twitter:description" content="{esc(desc)}">', doc)
    doc = re.sub(r'  <link rel="canonical" href="[^"]*">\n', "", doc)
    doc = re.sub(r'  <meta name="robots" content="[^"]*">\n', "", doc)
    doc = re.sub(r'  <link rel="alternate" type="text/markdown" href="[^"]*">\n', "", doc)
    extra = f'  <link rel="canonical" href="{url}">\n'
    if noindex:
        extra += '  <meta name="robots" content="noindex, follow">\n'
    if md:
        extra += f'  <link rel="alternate" type="text/markdown" href="{md}">\n'
    return doc.replace("  <meta name=\"viewport\"", extra + "  <meta name=\"viewport\"", 1)

# ------------------------------------------------------------- homepage FAQ
HOME_FAQ_CSS = ("  <style>/* homefaq */.hfaq{padding-block:72px}.hfaq h2{text-align:center;margin-bottom:28px}"
                ".hfaq .faq{max-width:46em;margin:0 auto}.hfaq details{border-bottom:1px solid var(--rule);padding:16px 0}"
                ".hfaq summary{cursor:pointer;font:600 18px var(--display)}.hfaq details p{color:var(--mute);margin-top:10px;font-size:15px}"
                ".hfaq .gl{max-width:46em;margin:36px auto 0;display:flex;flex-wrap:wrap;gap:10px;justify-content:center;list-style:none;padding:0}"
                ".hfaq .gl a{display:block;border:1.5px solid var(--rule);border-radius:999px;padding:8px 16px;text-decoration:none;font-size:14px}"
                ".hfaq .gl a:hover{border-color:var(--mute)}</style>\n")

def set_home_faq(doc):
    doc = re.sub(r"  <!-- homefaq:start -->.*?<!-- homefaq:end -->\n\n?", "", doc, flags=re.S)
    doc = re.sub(r"  <style>/\* homefaq \*/.*?</style>\n", "", doc, flags=re.S)
    qa = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in C.HOME_FAQ)
    links = "".join(f'<li><a href="/guides/{s}">{t}</a></li>' for s, t in C.HOME_GUIDE_LINKS)
    block = (f'  <!-- homefaq:start -->\n  <section class="wrap hfaq" id="faq"><h2>{C.HOME_FAQ_H2}</h2>'
             f'<div class="faq">{qa}</div><ul class="gl" aria-label="Guides">{links}</ul></section>\n'
             f'  <div class="wrap"><hr class="rule"></div>\n  <!-- homefaq:end -->\n')
    anchor = '  <ul class="wrap trust"'
    doc = doc.replace(anchor, block + "\n" + anchor, 1)
    return doc.replace("</head>", HOME_FAQ_CSS + "</head>", 1)

# ------------------------------------------------------------- CTA tagging
CWS_HREF = re.compile(r'href="' + re.escape(C.CWS) + r'(?:\?[^"]*)?"(?: data-cta="[^"]*")?')

def tag_ctas(doc, campaign):
    """UTM-tag every Chrome Web Store link. Position by order: nav, hero, body-N..., close (last)."""
    total = len(CWS_HREF.findall(doc))
    n = {"i": 0}
    def rep(m):
        i = n["i"]; n["i"] += 1
        has_nav = 'class="nav"' in doc[:m.start()] and i == 0
        pos = "nav" if has_nav else ("hero" if i == 1 or (i == 0 and total == 1) else
              ("close" if i == total - 1 and total >= 3 else f"body{i}"))
        q = f"utm_source=svgslid.es&amp;utm_medium=web&amp;utm_campaign={campaign}&amp;utm_content={pos}"
        return f'href="{C.CWS}?{q}" data-cta="{pos}"'
    return CWS_HREF.sub(rep, doc)

def add_sitejs(doc):
    if "/static/site.js" in doc:
        return doc
    return doc.replace("</body>", '<script src="/static/site.js" defer></script>\n</body>', 1)

# ------------------------------------------------------------- footer guides nav
def guides_nav():
    links = " &nbsp;&middot;&nbsp; ".join(f'<a href="/{p["slug"]}">{p["nav"]}</a>' for p in C.PAGES)
    return (f'  <!-- guides:start -->\n  <nav class="wrap foot guides" aria-label="Guides"><span>Guides: '
            f'<a href="/guide">SVG vs PNG in Slides</a> &nbsp;&middot;&nbsp; {links} &nbsp;&middot;&nbsp; <a href="/blog">Blog</a></span></nav>\n  <!-- guides:end -->\n')

def set_guides(doc):
    doc = re.sub(r"  <!-- guides:start -->.*?<!-- guides:end -->\n", "", doc, flags=re.S)
    return doc.replace("</main>", guides_nav() + "</main>", 1) if "</main>" in doc else doc

# ------------------------------------------------------------- landing pages
EXTRA_CSS = """
/* landing */
.crumb{font-size:13px;color:var(--mute);padding-top:8px} .crumb a{color:var(--mute);text-decoration:none} .crumb a:hover{text-decoration:underline}
.answer{max-width:46em;margin:56px auto 0;padding:22px 26px;border-left:4px solid var(--yellow);background:var(--tint);border-radius:0 14px 14px 0;font-size:17px;line-height:1.6}
.answer b{font-family:var(--display);font-weight:600}
.sec{padding-block:56px}
.sec h2{text-align:center;margin-bottom:32px}
.list{max-width:46em;margin:0 auto;padding:0;list-style:none;display:grid;gap:16px}
.list li{font-size:16px;line-height:1.55;color:var(--mute)} .list li b{color:var(--fg)}
.cmp{width:100%;max-width:46em;margin:0 auto;border-collapse:collapse;font-size:15px}
.cmp th,.cmp td{text-align:left;padding:12px 14px;border-bottom:1px solid var(--rule);vertical-align:top}
.cmp th{font:600 15px var(--display)} .cmp td:first-child{color:var(--mute)}
.cards3{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}
.cards3 .card{padding:28px} .cards3 .card .btn{margin-top:auto;align-self:flex-start;height:44px;font-size:15px;padding:0 18px}
.faq{max-width:46em;margin:0 auto}
.faq details{border-bottom:1px solid var(--rule);padding:16px 0}
.faq summary{cursor:pointer;font:600 18px var(--display)}
.faq details p{color:var(--mute);margin-top:10px;font-size:15px}
.related{display:flex;gap:12px;justify-content:center;flex-wrap:wrap}
.related a{border:1.5px solid var(--rule);border-radius:999px;padding:8px 16px;text-decoration:none;font-size:14px} .related a:hover{border-color:var(--mute)}
.gfig{max-width:46em;margin:32px auto 0} .gfig img{width:100%;height:auto;border-radius:14px;border:1px solid var(--rule);display:block}
.olist{list-style:decimal;padding-left:1.4em} .olist li::marker{font-family:var(--display);font-weight:700;color:var(--fg)}
.secnote{max-width:46em;margin:18px auto 0;color:var(--mute);font-size:15px}
@media (max-width:760px){ .cards3{grid-template-columns:1fr} }
"""

def OG(slug):
    if (STATIC / "guides" / "img" / f"{slug}.png").exists():
        return f"{C.SITE}/static/guides/img/{slug}.png"
    return f"{C.SITE}/static/og-image.png"

def figure(p):
    slug = p["slug"]
    if not p.get("img_alt") or not (STATIC / "guides" / "img" / f"{slug}.png").exists():
        return ""
    return (f'    <figure class="gfig"><picture><source type="image/webp" srcset="/static/guides/img/{slug}.webp">'
            f'<img src="/static/guides/img/{slug}.png" width="1200" height="630" alt="{esc(p["img_alt"])}" loading="lazy" decoding="async"></picture></figure>\n')

VB = {"svgslides_recolor.json": ' data-viewbox="0 0 2080 1440" style="aspect-ratio:2080/1440"'}

def shot(p):
    """Hero media: a Lottie loop, or a recorded clip from /static/whats-new when the guide sets "video"."""
    if p.get("video"):
        v = p["video"]
        return (f'<div class="shot"><video src="/static/whats-new/{v}.mp4" poster="/static/whats-new/{v}.jpg" autoplay muted loop '
                f'playsinline preload="metadata" aria-label="{esc(p["img_alt"])}" style="display:block;width:100%;height:auto"></video></div>')
    return f'<div class="shot"><div class="lot" data-lottie="/static/lottie/{p["lottie"]}"{VB.get(p["lottie"], "")}></div></div>'

def landing_html(p, css, head_icons):
    slug, path = p["slug"], "/guides/" + p["slug"]
    cta = lambda pos, label="Add to Chrome &mdash; free": (
        f'<a class="btn btn-primary" href="{C.CWS}"><img src="/static/chrome-glyph.svg" alt="">{label}</a>')
    body = []
    if p.get("howto"):
        steps = "".join(f'<div class="step"><div class="n">Step {i+1}</div><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(p["howto"]))
        body.append(f'<section class="wrap steps" id="how"><h2>How to do it</h2><div class="steprow">{steps}</div></section>')
    for th, heads, trs in ([p["table"]] if p.get("table") else []) + p.get("tables", []):
        hrow = "".join(f"<th>{h}</th>" for h in heads)
        rows = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in trs)
        body.append(f'<section class="wrap sec"><h2>{th}</h2><table class="cmp"><thead><tr>{hrow}</tr></thead><tbody>{rows}</tbody></table></section>')
    if p.get("compare"):
        rows = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in p["compare"])
        body.append(f'<section class="wrap sec"><h2>Flattened vs. converted</h2><table class="cmp"><thead><tr><th>Pasted as PNG (default)</th><th>Inserted with SVG to Slides</th></tr></thead><tbody>{rows}</tbody></table></section>')
    if p.get("cards"):
        cards = "".join(
            f'<article class="card"><h3>{t}</h3><p>{d}</p>'
            + (f'<a class="btn btn-primary" href="{C.CWS}"><img src="/static/chrome-glyph.svg" alt="">{lbl}</a>' if href == C.CWS
               else f'<a class="btn btn-ghost" href="{href}">{lbl}</a>')
            + "</article>" for t, d, href, lbl in p["cards"])
        body.append(f'<section class="wrap sec"><h2>Pick your route</h2><div class="cards3">{cards}</div></section>')
    if p.get("points"):
        items = "".join(f"<li><b>{t}</b> {d}</li>" for t, d in p["points"])
        body.append(f'<section class="wrap sec"><h2>What you can do</h2><ul class="list">{items}</ul></section>')
    for sec in p.get("sections", []):
        h, items = sec[0], sec[1]
        lis = "".join(f"<li>{x}</li>" for x in items)
        tag = "ol" if len(sec) > 2 and sec[2] == "ol" else "ul"
        note = f'<p class="secnote">{sec[3]}</p>' if len(sec) > 3 else ""
        body.append(f'<section class="wrap sec"><h2>{h}</h2><{tag} class="list{" olist" if tag == "ol" else ""}">{lis}</{tag}>{note}</section>')
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in p["faq"])
    body.append(f'<section class="wrap sec"><h2>Questions</h2><div class="faq">{faq}</div></section>')
    rel = {x["slug"]: x for x in C.PAGES}
    links = "".join(f'<a href="/guides/{s}">{rel[s]["nav"]}</a>' for s in p["related"] if s in rel)
    body.append(f'<section class="wrap sec"><h2>Related guides</h2><nav class="related" aria-label="Related guides">{links}<a href="/guides">All guides &rarr;</a></nav></section>')
    rule = '\n  <div class="wrap"><hr class="rule"></div>\n  '
    lds = [software_ld(), faq_ld(p["faq"]), crumbs_multi([("Guides", "/guides"), (p["nav"], path)])]
    if p.get("howto"):
        lds.append(howto_ld(p["h1"], p["howto"]))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
{analytics_block()}  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{html.escape(p["title"], quote=False)}</title>
  <meta name="description" content="{esc(p["desc"])}">
{head_icons}  <meta property="og:title" content="{esc(p["title"])}">
  <meta property="og:description" content="{esc(p["desc"])}">
  <meta property="og:image" content="{OG(slug)}">
  <meta property="og:url" content="{C.SITE}{path}">
  <meta property="og:type" content="article">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(p["title"])}">
  <meta name="twitter:description" content="{esc(p["desc"])}">
  <meta name="twitter:image" content="{OG(slug)}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Overpass:wght@600;700;800&display=swap" rel="stylesheet">
<style>{css}{EXTRA_CSS}{P.SHELL_CSS}</style>
{ld_block(lds)}</head>
<body>
{P.nav_html(slug, LOGO_SVG)}
<div class="wrap"><p class="crumb"><a href="/">SVG to Slides</a> &rsaquo; <a href="/guides">Guides</a> &rsaquo; {p["nav"]}</p></div>
<main>
  <section class="wrap hero">
    <h1>{p["h1"]}</h1>
    <p class="lede">{p["lede"]}</p>
    <div class="ctas">
      {cta("hero")}
      <a class="btn btn-ghost" href="{p.get("alt", ("/convert", "Convert online instead"))[0]}">{p.get("alt", ("/convert", "Convert online instead"))[1]}</a>
    </div>
    <p class="free">{C.FREE_LINE}</p>
    {shot(p)}
    <p class="answer"><b>Short answer:</b> {p["answer"]}</p>
{figure(p)}  </section>
  <div class="wrap"><hr class="rule" style="margin-top:56px"></div>
  {rule.join(body)}
  <div class="wrap"><hr class="rule"></div>
  <section class="wrap close">
    <h2>{p.get("close", "Bring your SVGs into Google Slides&trade;.")}</h2>
    {cta("close")}
    <p class="free" style="margin-top:16px">{C.FREE_LINE}</p>
  </section>
</main>
{P.footer_html(LOGO_SVG)}
{LOTTIE_JS}
</body>
</html>
"""

def landing_md(p):
    out = [f"# {plain(p['h1'])}", "", p_answer(p), "", f"_{C.FREE_LINE}_", "",
           f"- Install the Chrome extension: {C.CWS}",
           (f"- {plain(p['alt'][1])}: {C.SITE}{p['alt'][0]}" if p.get("alt") else f"- Online converter: {C.SITE}/convert"), ""]
    if p.get("howto"):
        out += ["## How to do it"] + [f"{i+1}. **{plain(t)}** {plain(d)}" for i, (t, d) in enumerate(p["howto"])] + [""]
    if p.get("compare"):
        out += ["## Flattened vs. converted", "", "| Pasted as PNG (default) | Inserted with SVG to Slides |", "|---|---|"]
        out += [f"| {plain(a)} | {plain(b)} |" for a, b in p["compare"]] + [""]
    if p.get("cards"):
        out += ["## Pick your route"] + [f"- **{t}** — {plain(d)} ({h if h.startswith('http') else C.SITE + h})" for t, d, h, _ in p["cards"]] + [""]
    if p.get("points"):
        out += ["## What you can do"] + [f"- **{plain(t)}** {plain(d)}" for t, d in p["points"]] + [""]
    for th, heads, trs in ([p["table"]] if p.get("table") else []) + p.get("tables", []):
        out += [f"## {plain(th)}", "", "| " + " | ".join(plain(h) for h in heads) + " |", "|" + "---|" * len(heads)]
        out += ["| " + " | ".join(plain(c) for c in r) + " |" for r in trs] + [""]
    for sec in p.get("sections", []):
        h, items = sec[0], sec[1]
        ol = len(sec) > 2 and sec[2] == "ol"
        out += [f"## {plain(h)}"] + [(f"{i+1}. " if ol else "- ") + plain(x) for i, x in enumerate(items)]
        out += ([plain(sec[3])] if len(sec) > 3 else []) + [""]
    out += ["## Questions", ""]
    for q, a in p["faq"]:
        out += [f"### {plain(q)}", plain(a), ""]
    return "\n".join(out)

def p_answer(p):
    return plain(p["answer"])

LOTTIE_JS = """<script>
(function(){
  // Lazy Lottie: the library and each animation load only when the element nears the viewport.
  if(matchMedia('(prefers-reduced-motion: reduce)').matches||!('IntersectionObserver' in window)) return;
  var els=[].slice.call(document.querySelectorAll('.lot[data-lottie]')); if(!els.length) return;
  var q=null;
  function lib(cb){ if(window.lottie) return cb(); if(q){q.push(cb);return;} q=[cb];
    var s=document.createElement('script'); s.src='https://cdnjs.cloudflare.com/ajax/libs/bodymovin/5.12.2/lottie.min.js'; s.async=true;
    s.onload=function(){q.forEach(function(f){f();});}; document.head.appendChild(s); }
  function start(el){ lib(function(){
    var a=lottie.loadAnimation({container:el,renderer:'svg',loop:true,autoplay:false,path:el.dataset.lottie,rendererSettings:Object.assign({preserveAspectRatio:'xMidYMid meet'},el.dataset.viewbox?{viewBoxSize:el.dataset.viewbox}:{})});
    if(el.dataset.viewbox){a.addEventListener('DOMLoaded',function(){var g=el.querySelector('svg > g[clip-path]'); if(g) g.removeAttribute('clip-path');});}
    var seg=el.dataset.segment; if(seg){var s=seg.split(',').map(Number); a.addEventListener('DOMLoaded',function(){a.playSegments([s[0],s[1]],true);});}
    el._a=a; if(el._vis) a.play();
  }); }
  var io=new IntersectionObserver(function(es){es.forEach(function(e){var el=e.target; el._vis=e.isIntersecting;
    if(e.isIntersecting&&!el._go){el._go=1; start(el);}
    if(el._a){ e.isIntersecting?el._a.play():el._a.pause(); }});},{rootMargin:'200px 0px'});
  els.forEach(function(el){io.observe(el);});
})();
</script>"""


GUIDE_MD = """# SVG in Google Slides: vector vs. flattened PNG

Drop an SVG onto a Slides canvas the normal way and Google flattens it into a raster image. Here's what that costs you, and how to avoid it.

## What you lose when Slides flattens your SVG

| Pasted as PNG (default) | Inserted as vector (svgslid.es) |
|---|---|
| Blurs or pixelates when resized | Resizes at any size, always crisp |
| One flattened image, single object | Every path is its own selectable shape |
| Can't recolor without re-exporting | Recolor any shape directly in Slides |
| Can't animate individual elements | Animate each shape independently |
| Can't edit points/paths | Right-click → Edit points, like any native shape |

## How svgslid.es keeps it a vector

Every `<path>` in your SVG is converted directly into Google Slides' own native shape format. It isn't re-rendered as an image or embedded by a third party. The result behaves exactly like a shape you drew in Slides yourself.

- **Web app** ({site}/convert): upload one or more SVGs, get back a Google Drive link to a ready-made Slides deck, one slide per file.
- **Google Slides add-on** ({site}/addon): insert SVGs from a dialog inside Slides.
- **Chrome extension** ({cws}): drag an SVG file straight onto an open Slides tab.

## Frequently asked
"""

CONVERT_MD = """# SVG to Google Slides converter (online)

Upload SVG files at {site}/convert and get a Slides-ready file with real, editable vector shapes.

1. Upload one or more .svg files.
2. Every `<path>` becomes a discrete, individually selectable vector shape in Google Slides, not a flattened image. Each SVG becomes one slide.
3. The file is uploaded to Google Drive and a shareable link is returned, optionally shared to a Google account email you provide.

The link is deleted after 7 days. To keep a file, open it in Drive and choose File → Make a copy.

Note: arc commands (A/a) in SVG paths are approximated as straight lines.

Prefer to drop SVGs straight onto a slide? Install the free Chrome extension: {cws}

_{free}_
"""

# ------------------------------------------------------------- main

# ------------------------------------------------------------------- blog
import blog_content as B
import site_pages as P
from PIL import Image

BLOG_IMG = STATIC / "blog" / "img"
BLOG_FONTS = '<link href="https://fonts.googleapis.com/css2?family=Overpass:wght@600;700;800&display=swap" rel="stylesheet">'
BLOG_CSS = """
.bnav{display:flex;gap:22px;align-items:center}
.bnav a.txt{color:var(--fg);text-decoration:none;font-family:var(--display);font-weight:700;font-size:16px}
.post{max-width:62ch;margin:0 auto;padding:8px 20px 0;font-family:var(--body);font-size:17px;line-height:1.7}
.post h1,.post h2,.post h3,.bindex h1,.pcard h2,.pcard h3,.lane-h{font-family:var(--display);font-weight:800;letter-spacing:-.02em;text-align:left}
.post h1{font-size:clamp(34px,5.4vw,52px);line-height:1.06;margin:14px 0 16px;max-width:none}
.post h2{font-size:clamp(24px,3.2vw,30px);line-height:1.15;margin:2.2em 0 .5em;scroll-margin-top:24px}
.post p,.post ul,.post ol{margin:0 0 1.05em}
.post ul,.post ol{padding-left:1.25em}.post li{margin:.35em 0}
.post a{color:var(--blue-ink);text-underline-offset:3px;text-decoration-thickness:1px}
.kick{font-family:var(--display);font-weight:800;font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:var(--blue)}
.dek{font-size:19px;line-height:1.55;color:var(--mute);margin:0 0 18px}
.meta{font-size:14px;color:var(--mute);margin:0 0 28px}
.tldr{background:var(--tint);border-left:5px solid var(--yellow);border-radius:0 12px 12px 0;padding:18px 22px 6px;margin:30px 0 8px}
.tldr b.h{display:block;font-family:var(--display);font-weight:800;letter-spacing:.1em;font-size:13px;text-transform:uppercase;margin-bottom:6px}
.tldr ul{margin:0 0 12px}
.post figure,.post .herofig{width:min(940px,calc(100vw - 24px));position:relative;left:50%;transform:translateX(-50%);margin:30px 0 34px}
.post figure img,.post .herofig img{width:100%;height:auto;display:block;border-radius:14px}
.post .herofig img{border:1px solid var(--rule)}
.post figure img{border-radius:0}
.post figcaption{max-width:62ch;margin:10px auto 0;padding:0 20px;font-size:14px;line-height:1.5;color:var(--mute);text-align:center}
.post ol.steps{counter-reset:s;list-style:none;padding:0}
.post ol.steps li{counter-increment:s;position:relative;padding:12px 0 12px 48px;border-bottom:1px solid var(--rule);margin:0}
.post ol.steps li::before{content:counter(s);position:absolute;left:0;top:10px;width:32px;height:32px;border-radius:50%;background:var(--yellow);color:#1c1e22;font-family:var(--display);font-weight:800;display:grid;place-items:center;font-size:16px}
.post a.btn{color:#fff;text-decoration:none}
.post figure.narrow{width:min(680px,calc(100vw - 24px))}
.jump{display:flex;gap:12px;align-items:center;margin:0 0 26px;padding:13px 16px;border-radius:12px;background:#fff6d6;border:1px solid #f5d67a;color:var(--fg)!important;text-decoration:none!important;font-size:15px;line-height:1.45}
.jump b{font-family:var(--display);font-weight:800}
.jump .ar{flex:none;width:28px;height:28px;border-radius:50%;background:var(--yellow);display:grid;place-items:center;font-weight:800}
.jump:hover{border-color:var(--yellow)}
.endcta{margin:48px 0 0;padding:24px;border:1px solid var(--rule);border-radius:16px}
.endcta p{margin:0 0 14px}
.sources{font-size:14px;line-height:1.6;color:var(--mute);margin-top:40px}
.sources h2{font-size:18px;margin:0 0 6px}
.bindex{max-width:760px;margin:0 auto;padding:10px 20px 40px}
.bindex h1{font-size:clamp(38px,6vw,60px);margin:10px 0 6px;max-width:none}
.bindex>p{font-size:18px;color:var(--mute);margin:0 0 34px;line-height:1.6}
.pcard{display:block;text-decoration:none;color:inherit;border:1px solid var(--rule);border-radius:18px;overflow:hidden;transition:transform .15s,box-shadow .15s}
.pcard:hover{transform:translateY(-2px);box-shadow:0 10px 30px rgba(0,0,0,.08)}
.pcard img{width:100%;height:auto;display:block;border-bottom:1px solid var(--rule)}
.pcard .in{padding:20px 24px 24px;font-size:16px;line-height:1.6}
.pcard h2,.pcard h3{font-size:28px;line-height:1.12;margin:6px 0 8px}
.lane{margin-top:40px}.lane-h{font-size:clamp(24px,3.4vw,32px);margin:0 0 6px}.lane-d{color:var(--mute);margin:0 0 18px}
.byline-end{margin:40px 0 0;padding-top:18px;border-top:1px solid var(--rule);color:var(--mute);font-size:15px}
.pcard p{margin:0;color:var(--mute)}
"""

PRODUCTS = {  # key: (label, chip bg, chip text, text color on white)
    "slides": ("Google Slides", "#F4B400", "#1C1E22", "#8A5A00"),
    "sheets": ("Google Sheets", "#188038", "#FFFFFF", "#137333"),
    "gemini": ("Gemini", "#3B5BDB", "#FFFFFF", "#3B5BDB"),
    "studio": ("Workspace Studio", "#E8710A", "#1C1E22", "#B4500A"),
    "meet": ("Google Meet", "#00897B", "#FFFFFF", "#00796B"),
    "forms": ("Google Forms", "#7248B9", "#FFFFFF", "#6A3FB0"),
    "appsscript": ("Apps Script", "#1A73E8", "#FFFFFF", "#1967D2"),
    "docs": ("Google Docs", "#4285F4", "#FFFFFF", "#1B5FCC"),
    "drive": ("Google Drive", "#455A64", "#FFFFFF", "#455A64"),
    "vids": ("Google Vids", "#C2185B", "#FFFFFF", "#AD1457"),
}
BLOG_CSS += """
.pchip{display:inline-block;font-family:var(--display);font-weight:800;font-size:12px;letter-spacing:.08em;text-transform:uppercase;border-radius:999px;padding:3px 10px 2px;margin-right:10px;vertical-align:1px;background:var(--pc,#f9c80e);color:var(--pci,#1c1e22)}
.post .kick,.pcard .kick{color:var(--pct,var(--blue))}
.post .kick .pchip{display:table;margin:0 0 10px}
.pcard .crow{display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px;margin:0 0 8px}.pcard .crow .pchip{margin:0}.pcard .crow .dt{font-size:13px;color:var(--mute)}
.post .crumb{margin-bottom:12px!important}
.post .tldr{border-left-color:var(--pc,var(--yellow))}
.post ol.steps li::before{background:var(--pc,var(--yellow));color:var(--pci,#1c1e22)}
.pcard{border-top:5px solid var(--pc,var(--rule))}
.pcard+.pcard{margin-top:22px}
.upd{display:block;font-size:14px;color:var(--mute);margin:-18px 0 26px}
.rel{margin:44px 0 0}.rel h2{font-size:20px;margin:0 0 12px}
.rel a.rc{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center;padding:12px 0;border-top:1px solid var(--rule);text-decoration:none;color:var(--fg);min-width:0}
.rel a.rc b{order:3;flex:1 1 100%;min-width:0;overflow-wrap:anywhere;line-height:1.35}
.rel a.rc:hover b{text-decoration:underline}
.rel a.rc .pchip{order:1;flex:none;font-size:10.5px;margin-right:0}
.rel a.rc span.d{order:2;margin-left:auto;flex:none;font-size:13px;color:var(--mute)}
.legend{display:flex;flex-wrap:wrap;gap:8px;margin:-14px 0 30px}
.legend .pchip{margin:0}
.post pre{background:var(--tint);border-radius:10px;padding:14px 16px;font-size:13.5px;line-height:1.55;white-space:pre-wrap;overflow-wrap:anywhere;margin:0 0 1.05em}
.post table.t{border-collapse:collapse;width:100%;font-size:15px;margin:0 0 1.2em}
.post table.t th,.post table.t td{border-bottom:1px solid var(--rule);padding:8px 10px;text-align:left;vertical-align:top}
.post table.t th{font-family:var(--display);font-weight:800;font-size:14px}
.post .tw{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:0 0 1.2em}.post .tw table.t{margin:0;min-width:560px}
.post h2#faq+h3{margin-top:.4em}
@media (max-width:560px){.post .tw table.t{font-size:14px;min-width:520px}.post .tw table.t th,.post .tw table.t td{padding:7px 8px}}
.post pre.code{background:#1C1E22;color:#E6E6E6;border-radius:12px;padding:16px 18px;font:13px/1.6 "Roboto Mono",ui-monospace,SFMono-Regular,Menlo,monospace;white-space:pre;overflow-x:auto;margin:0 0 1.2em}
.post pre.code .kw{color:#C792EA}.post pre.code .st{color:#C3E88D}.post pre.code .nu{color:#F78C6C}.post pre.code .fn{color:#82AAFF}
.post pre.code .cl{color:#FFCB6B}.post pre.code .pr{color:#89DDFF}.post pre.code .cm{color:#7F848E;font-style:italic}
.deckembed{width:min(940px,100vw);position:relative;left:50%;transform:translateX(-50%);margin:30px 0 0}
.deckembed .fr{position:relative;width:100%;padding-top:calc(56.25% + 34px);background:#1c1e22;border-radius:14px;overflow:hidden;border:1px solid var(--rule)}
.deckembed iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
@media (max-width:700px){.deckembed .fr{border-radius:0;border-left:0;border-right:0}}
.deckacts{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 30px}
.deckacts a,.deckacts button{display:inline-flex;align-items:center;gap:8px;font:600 15px var(--body);border:1.5px solid var(--rule);background:#fff;color:var(--fg)!important;text-decoration:none!important;border-radius:999px;padding:9px 16px;cursor:pointer}
.deckacts a:hover,.deckacts button:hover{border-color:var(--mute)}
.deckacts .pri{background:var(--pc,#0066ff);border-color:var(--pc,#0066ff);color:var(--pci,#fff)!important}
.cheat{display:flex;gap:18px;align-items:center;border:1px solid var(--rule);border-radius:16px;padding:18px 20px;margin:26px 0}
.cheat img{width:120px;height:auto;border:1px solid var(--rule);border-radius:6px;flex:none}
.cheat p{margin:0 0 10px}
@media (max-width:560px){.cheat{flex-direction:column;align-items:flex-start}}
.tease{background:#1c1e22;color:#fff;border-radius:16px;padding:22px 24px;margin:34px 0}
.tease h2{color:#fff;margin:0 0 10px!important}.tease ul{margin:0}.tease p{color:#c4c7cc}
"""

def pvars(p):
    k = p.get("product")
    if k not in PRODUCTS:
        return ""
    _, bg, ink, txt = PRODUCTS[k]
    return f' style="--pc:{bg};--pci:{ink};--pct:{txt}"'

def pchip(p):
    k = p.get("product")
    return f'<span class="pchip">{PRODUCTS[k][0]}</span>' if k in PRODUCTS else ""

def related_html(p):
    by = {q["slug"]: q for q in B.POSTS}
    rows = []
    for slug in p.get("related", []):
        q = by.get(slug)
        if not q:
            continue
        rows.append(f'<a class="rc" href="/blog/{slug}"{pvars(q)}>{pchip(q)}<b>{q["h1"]}</b><span class="d">{q["date_h"]}</span></a>')
    return f'<section class="rel"><h2>Related posts</h2>{"".join(rows)}</section>' if rows else ""

def blog_webp():
    for png in BLOG_IMG.glob("*.png"):
        wp = png.with_suffix(".webp")
        if not wp.exists() or wp.stat().st_mtime < png.stat().st_mtime:
            Image.open(png).save(wp, "WEBP", quality=86, method=6)

def fig(name, alt, cap, hero=False):
    w, h = Image.open(BLOG_IMG / f"{name}.png").size
    lazy = '' if hero else ' loading="lazy"'
    pic = (f'<picture><source type="image/webp" srcset="/static/blog/img/{name}.webp">'
           f'<img src="/static/blog/img/{name}.png" width="{w}" height="{h}" alt="{esc(alt)}"{lazy} decoding="async"></picture>')
    if hero:
        return f'<div class="herofig">{pic}</div>'
    cls = ' class="narrow"' if w < 1300 else ''
    return f'<figure{cls}><a href="/static/blog/img/{name}.png">{pic}</a><figcaption>{cap}</figcaption></figure>'

FIG_RE = re.compile(r"\{fig:([^|}]+)\|([^|}]+)\|([^}]*)\}")

def cws(campaign, pos):
    return f'{C.CWS}?utm_source=svgslid.es&amp;utm_medium=web&amp;utm_campaign={campaign}&amp;utm_content={pos}'

def blog_shell(title, desc, path, og, ld, body, css, head_icons, campaign, md, og_type="article", og_alt="", article=None):
    art = "".join(f'  <meta property="article:{k}" content="{esc(v)}">\n' for k, v in (article or []))
    alt = esc(og_alt or title)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
{analytics_block()}  <link rel="canonical" href="{C.SITE}{path}">
  <link rel="alternate" type="text/markdown" href="{md}">
  <link rel="alternate" type="application/rss+xml" title="SVG to Slides blog" href="/blog/feed.xml">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{html.escape(title, quote=False)}</title>
  <meta name="description" content="{esc(desc)}">
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">
  <meta name="author" content="Joe Gelman">
{head_icons}  <meta property="og:site_name" content="SVG to Slides">
  <meta property="og:locale" content="en_US">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:image" content="{C.SITE}/static/{og}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{alt}">
  <meta property="og:url" content="{C.SITE}{path}">
  <meta property="og:type" content="{og_type}">
{art}  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(desc)}">
  <meta name="twitter:image" content="{C.SITE}/static/{og}">
  <meta name="twitter:image:alt" content="{alt}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  {BLOG_FONTS}
{ld_block(ld)}<style>{css}{EXTRA_CSS}{BLOG_CSS}</style>
</head>
<body>
{P.nav_html(campaign, LOGO_SVG)}
<main>
{body}
</main>
{P.footer_html(LOGO_SVG)}
<script src="/static/site.js" defer></script>
</body>
</html>
"""

def jump(p):
    j = p.get("jump")
    if not j:
        return ""
    return f'<a class="jump" href="#{j[0]}"><span class="ar" aria-hidden="true">&darr;</span><span>{j[1]}</span></a>'

def post_html(p, css, head_icons):
    path = f"/blog/{p['slug']}"
    camp = f"blog-{p['slug']}"
    body_html = FIG_RE.sub(lambda m: fig(m.group(1), m.group(2), m.group(3)), p["body"])
    tldr = "".join(f"<li>{x}</li>" for x in p["tldr"])
    src = "".join(f'<li><a href="{u}">{html.escape(t)}</a></li>' for t, u in p["sources"])
    upd = f'<span class="upd">Updated {p["updated_h"]}</span>' if p.get("updated_h") else ""
    if B.uses_product(p):
        endcta = f"""<div class="endcta">
      <p><b>Building decks with real design assets?</b> SVG to Slides drops SVG logos and icons into Google Slides as native, editable shapes &mdash; recolor any part, no PNG blur. {C.FREE_LINE}</p>
      <a class="btn btn-primary" href="{cws(camp, 'post-end')}" data-cta="post-end"><img src="/static/chrome-glyph.svg" alt="">Add to Chrome &mdash; free</a>
    </div>"""
    else:
        endcta = '<p class="byline-end">Joe Gelman is a copywriter and competitive strategist. He also builds <a href="/">SVG to Slides</a>. <a href="/about">About</a></p>'
    body = f"""  <article class="post"{pvars(p)}>
    <p class="crumb" style="margin:0"><a href="/blog">Blog</a></p>
    <div class="kick">{pchip(p)}{p["kicker"]}</div>
    <h1>{p["h1"]}</h1>
    <p class="dek">{p["dek"]}</p>
    <p class="meta"><time datetime="{p["date"]}">{p["date_h"]}</time> &middot; {p["read"]} &middot; Joe Gelman</p>
    {upd}
    {jump(p)}
    {fig(p["hero"][0], p["hero"][1], "", hero=True)}
    <div class="tldr"><b class="h">TL;DR</b><ul>{tldr}</ul></div>
{body_html}
    {endcta}
    {related_html(p)}
    <section class="sources"><h2>Sources</h2><ul>{src}</ul></section>
  </article>"""
    modified = post_modified(p)
    words = len(plain(p["body"]).split())
    ld = [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": plain(p["h1"]), "name": plain(p["title"]),
           "description": plain(p["desc"]), "url": C.SITE + path, "inLanguage": "en-US",
           "datePublished": p["date"], "dateModified": modified,
           "image": {"@type": "ImageObject", "url": f"{C.SITE}/static/blog/img/{p['og']}", "width": 1200, "height": 630},
           "author": {"@type": "Person", "name": "Joe Gelman", "url": C.SITE + "/about"},
           "publisher": org_ld(), "articleSection": plain(p["kicker"]), "wordCount": words,
           "isPartOf": {"@type": "Blog", "@id": C.SITE + "/blog#blog", "name": "SVG to Slides blog", "url": C.SITE + "/blog"},
           "citation": [u for _t, u in p["sources"]],
           "mainEntityOfPage": C.SITE + path},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "SVG to Slides", "item": C.SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Blog", "item": C.SITE + "/blog"},
              {"@type": "ListItem", "position": 3, "name": p["h1"], "item": C.SITE + path}]}]
    if B.uses_product(p):
        ld[0]["mentions"] = {"@type": "SoftwareApplication", "name": "SVG to Slides", "url": C.SITE + "/",
                             "applicationCategory": "BrowserApplication", "operatingSystem": "Chrome"}
    if p.get("faq"):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "url": C.SITE + path + "#faq",
                   "mainEntity": [{"@type": "Question", "name": plain(q),
                                   "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in p["faq"]]})
    meta_title, meta_desc = B.META.get(p["slug"], (p["title"], p["desc"]))
    article = [("published_time", p["date"]), ("modified_time", modified), ("author", C.SITE + "/about"), ("section", plain(p["kicker"]))]
    return blog_shell(meta_title, meta_desc, path, f"blog/img/{p['og']}", ld, body, css, head_icons, camp, f"{path}.md",
                      og_alt=p["hero"][1], article=article)

def blog_index_html(css, head_icons):
    def card(p):
        return (f'<a class="pcard" href="/blog/{p["slug"]}"{pvars(p)}><picture><source type="image/webp" srcset="/static/blog/img/{p["og"][:-4]}.webp">'
                f'<img src="/static/blog/img/{p["og"]}" width="1200" height="630" alt="{esc(p["hero"][1])}"></picture>'
                f'<div class="in"><div class="crow">{pchip(p)}<span class="dt">{p["date_h"]}</span></div><div class="kick">{p["kicker"]}</div><h3>{p["h1"]}</h3><p>{p["dek"]}</p></div></a>')
    cards = "".join(
        f'<section class="lane" id="{key}"><h2 class="lane-h">{title}</h2><p class="lane-d">{desc}</p>'
        + "".join(card(p) for p in B.POSTS if B.lane_of(p["slug"]) == key) + "</section>"
        for key, title, desc, _ in B.LANES)
    used = []
    for p in B.POSTS:
        if p.get("product") in PRODUCTS and p["product"] not in used:
            used.append(p["product"])
    legend = "".join(f'<span class="pchip" style="--pc:{PRODUCTS[k][1]};--pci:{PRODUCTS[k][2]}">{PRODUCTS[k][0]}</span>' for k in used)
    body = f"""  <section class="bindex">
    <div class="kick">svgslid.es</div>
    <h1>Blog</h1>
    <p>Practical builds for product marketing in Google Workspace: new features, type, layout, and the Sheets, Slides and Gemini setups that keep collateral current.</p>
    <div class="legend">{legend}</div>
    {cards}
  </section>"""
    ld = [{"@context": "https://schema.org", "@type": "Blog", "@id": C.SITE + "/blog#blog", "name": "SVG to Slides blog", "url": C.SITE + "/blog", "inLanguage": "en-US", "publisher": org_ld(),
           "blogPost": [{"@type": "BlogPosting", "headline": plain(p["h1"]), "url": f"{C.SITE}/blog/{p['slug']}", "datePublished": p["date"]} for p in B.POSTS]},
          crumbs_multi([("Blog", "/blog")])]
    return blog_shell("Blog: Google Slides Design and Product Marketing | SVG to Slides",
                      "Two lanes: graphics, type and layout in Google Slides, and Sheets, Slides, Forms and Gemini setups for product marketing in Google Workspace.",
                      "/blog", f"blog/img/{B.POSTS[0]['og']}", ld, body, css, head_icons, "blog", "/blog.md", og_type="website")

def build_blog(css, head_icons):
    blog_webp()
    (STATIC / "blog").mkdir(exist_ok=True)
    (MD / "blog").mkdir(exist_ok=True)
    (STATIC / "blog" / "index.html").write_text(blog_index_html(css, head_icons))
    idx_md = ["# SVG to Slides blog", ""]
    for key, title, desc, _ in B.LANES:
        idx_md += [f"## {title}", desc, ""]
        idx_md += [f"- [{p['h1']}]({C.SITE}/blog/{p['slug']}.md) ({p['date']}): {p['dek']}" for p in B.POSTS if B.lane_of(p["slug"]) == key]
        idx_md.append("")
    items = []
    for p in B.POSTS:
        (STATIC / "blog" / f"{p['slug']}.html").write_text(post_html(p, css, head_icons))
        (MD / "blog" / f"{p['slug']}.md").write_text(p["md"])
        d = dt.datetime.fromisoformat(p["date"] + "T12:00:00+00:00").strftime("%a, %d %b %Y %H:%M:%S +0000")
        items.append(f"<item><title>{html.escape(p['h1'])}</title><link>{C.SITE}/blog/{p['slug']}</link>"
                     f"<guid>{C.SITE}/blog/{p['slug']}</guid><pubDate>{d}</pubDate><category>{html.escape(plain(p['kicker']))}</category>"
                     f"<description>{html.escape(plain(p['dek']))}</description></item>")
    (MD / "blog.md").write_text("\n".join(idx_md) + "\n")
    newest = dt.datetime.fromisoformat(B.POSTS[0]["date"] + "T12:00:00+00:00").strftime("%a, %d %b %Y %H:%M:%S +0000")
    feed = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>SVG to Slides blog</title>'
            f"<link>{C.SITE}/blog</link><atom:link href=\"{C.SITE}/blog/feed.xml\" rel=\"self\" type=\"application/rss+xml\"/>"
            f"<description>Google Slides design, and product marketing in Google Workspace.</description><language>en-gb</language><lastBuildDate>{newest}</lastBuildDate>"
            + "".join(items) + "</channel></rss>\n")
    (STATIC / "blog" / "feed.xml").write_text(feed)

# --------------------------------------------------------- sitewide polish
LOGO_SVG = re.sub(r'<svg[^>]*>', '<svg class="logo" viewBox="0 0 384 383" aria-hidden="true" focusable="false">',
                  (STATIC / "logo.svg").read_text().strip(), count=1).replace("\n", "")
DARK_RE = re.compile(r'@media \(prefers-color-scheme: dark\)\{ :root:not\(\[data-theme="light"\]\)\{[^}]*\} \}\s*')
def sw_css():
    return ('<style id="sw">.brand svg.logo{width:40px;height:40px;display:block;flex:none}'
            '.nav .sm{display:none}@media (max-width:560px){.nav .lg{display:none}.nav .sm{display:inline}'
            '.nav .btn{padding:0 16px}.nav .brand span{display:none}}html{scroll-behavior:smooth}'
            '.bnav{display:flex;gap:22px;align-items:center}.bnav a.txt{color:#1c1e22;text-decoration:none;font-family:Overpass,Verdana,sans-serif;font-weight:700;font-size:16px}'
            '.bnav a.txt:hover{text-decoration:underline}@media (max-width:560px){.bnav{gap:14px}.bnav a.txt{font-size:15px}}'
            '@media (max-width:359px){.bnav{gap:9px}.bnav a.txt{font-size:14px}.nav .btn{padding:0 11px}}'
            + P.FOOTER_CSS.replace("\n", "")
            + '@media (max-width:560px){.wrap{padding-left:max(24px,env(safe-area-inset-left,0px));padding-right:max(24px,env(safe-area-inset-right,0px))}'
              '.sfoot{padding-left:max(24px,env(safe-area-inset-left,0px));padding-right:max(24px,env(safe-area-inset-right,0px))}'
              '.post{padding-left:24px;padding-right:24px}.about{padding-left:24px;padding-right:24px}.bindex{padding-left:24px;padding-right:24px}'
              '.post figcaption{padding:0 24px}.answer{margin-left:0;margin-right:0}}'
            + '</style>')

HAND_PAGES = {"index.html", "privacy.html", "terms.html", "support.html", "features.html"}
MD_HAND = {"features.html", "privacy.html", "support.html", "terms.html"}
# Search titles and descriptions for pages whose generated ones run past what Google shows (~60 / ~155 characters).
SNIPPET_FIX = {
    "/docs": ("SVG to Slides Docs: User's Guide, Reference, Release Notes", None),
    "/docs/kb/edit-points-missing": ("Slides' Edit points offered for some inserted shapes only", None),
    "/docs/kb/shapes-land-away-from-pointer": ("Shapes landed away from the pointer in 1.0.0 and 1.0.1", None),
    "/guides/install-for-your-team": ("Install SVG to Slides for a Team or School | Google Admin", None),
    "/guides/svg-to-google-slides-converter": ("SVG to Google Slides Converter: Free Online and Extension", None),
    "/teachers": ("SVG to Slides for Teachers: Clipart and Shapes in Slides",
                  "Recolor clipart to class colors, make shapes the menu lacks, put photos in any shape, and change a color across a template in Google Slides. Free."),
    "/whats-new": ("What's New in 1.4.3: Icon Finder, Text Boxes That Fit",
                   "SVG to Slides 1.4.3 adds an icon finder with 550,000 open-license icons and text boxes that fit their words. 1.4 added a color picker and gradients."),
    "/docs/add-on": (None, "Insert SVG files into Google Slides with the SVG to Slides Workspace Add-on: pick files in a dialog, copy, and paste them as editable vector shapes."),
    "/docs/edit-points-and-polylines": (None, "Why Slides' own Edit points works on some inserted SVG shapes: straight-line shapes land as polylines; curved shapes need SVG to Slides' Edit Shape."),
    "/docs/keyboard-shortcuts": (None, "Every SVG to Slides keyboard shortcut on Mac and Windows: toolbar, icons, text boxes, Layers, pen, align, combine, mask, stroke and the Edit Shape editor."),
    "/docs/limits": (None, "Known limits of SVG to Slides in one list: files per drop, text, masks, combine and outline, color and gradients, rotated masks, undo, 7-day links."),
    "/docs/permissions-privacy": (None, "What the SVG to Slides extension, Web Uploader and add-on can access: Chrome permissions by version, what's stored locally, and what's sent."),
    "/docs/release-notes": (None, "SVG to Slides version history: what each Chrome extension release added, package sizes, permissions by version, and features from 1.0 to 1.4."),
    "/docs/snapping": (None, "Snapping in the SVG to Slides editor: snap points to other points, slide edges and center, whole pixels, or a grid of any size in Google Slides."),
    "/guides/layers-panel-google-slides": (None, "Google Slides has no layers panel. SVG to Slides adds one: list every object, select inside groups, restack, rename and hide. Free Chrome extension."),
    "/vector-editor": (None, "Edit points and curves, draw with a pen, combine shapes, mask images, outline text, manage layers and replace colors, all inside Google Slides. Free."),
}
ROBOTS_META = '<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">'
_IMG_SIZE = {}

def _img_size(url):
    if url not in _IMG_SIZE:
        size = None
        if url.startswith(C.SITE + "/static/"):
            f = STATIC / url[len(C.SITE + "/static/"):]
            if f.is_file() and f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
                try:
                    size = Image.open(f).size
                except Exception:
                    size = None
        _IMG_SIZE[url] = size
    return _IMG_SIZE[url]

def _trim_desc(d, limit=158):
    """Cut a long description at the last full sentence that fits; leave it if none does."""
    if len(d) <= 160:
        return d
    cut = max(d.rfind(". ", 0, limit), d.rfind("? ", 0, limit))
    return d[:cut + 1] if cut > 70 else d

def seo_polish(text):
    """Search and social tags every indexable page should carry. Adds what's missing; never removes."""
    head_end = text.find("</head>")
    if head_end < 0:
        return text
    head, rest = text[:head_end], text[head_end:]
    noindex = re.search(r'<meta name="robots" content="[^"]*noindex', head)
    if not noindex and 'name="robots"' not in head:
        head = head.replace('  <meta name="viewport"', f"  {ROBOTS_META}\n  <meta name=\"viewport\"", 1)
    canon = re.search(r'<link rel="canonical" href="([^"]*)">', head)
    fix_t, fix_d = SNIPPET_FIX.get(canon.group(1)[len(C.SITE):] if canon else "", (None, None))
    if fix_d:
        for attr, prop in (("name", "description"), ("property", "og:description"), ("name", "twitter:description")):
            head = re.sub(rf'<meta {attr}="{prop}" content="[^"]*">', f'<meta {attr}="{prop}" content="{html.escape(fix_d, quote=True)}">', head)
    m = re.search(r"<title>(.*?)</title>", head, re.S)
    if m:
        t = fix_t or html.unescape(m.group(1))
        for suf in (" | SVG to Slides Docs", " | SVG to Slides", " — svgslid.es", " | svgslid.es"):
            if len(t) > 60 and t.endswith(suf):
                t = t[: -len(suf)]
        head = head[:m.start()] + f"<title>{html.escape(t, quote=False)}</title>" + head[m.end():]
    for attr, prop in (("name", "description"), ("property", "og:description"), ("name", "twitter:description")):
        head = re.sub(rf'<meta {attr}="{prop}" content="([^"]*)">',
                      lambda mm: f'<meta {attr}="{prop}" content="{html.escape(_trim_desc(html.unescape(mm.group(1))), quote=True)}">', head)
    og = re.search(r'  <meta property="og:[a-z]', head)
    if og and "og:site_name" not in head:
        head = head[:og.start()] + '  <meta property="og:site_name" content="SVG to Slides">\n  <meta property="og:locale" content="en_US">\n' + head[og.start():]
    ot = re.search(r'<meta property="og:title" content="([^"]*)">', head)
    alt = ot.group(1) if ot else ""
    img = re.search(r'(  <meta property="og:image" content="([^"]*)">\n)', head)
    if img and alt:
        add = ""
        size = _img_size(html.unescape(img.group(2)))
        if size and "og:image:width" not in head:
            add += f'  <meta property="og:image:width" content="{size[0]}">\n  <meta property="og:image:height" content="{size[1]}">\n'
        if "og:image:alt" not in head:
            add += f'  <meta property="og:image:alt" content="{alt}">\n'
        head = head.replace(img.group(1), img.group(1) + add, 1)
    tw = re.search(r'(  <meta name="twitter:image" content="[^"]*">\n)', head)
    if tw and alt and "twitter:image:alt" not in head:
        head = head.replace(tw.group(1), tw.group(1) + f'  <meta name="twitter:image:alt" content="{alt}">\n', 1)
    return head + rest

def html_to_md(doc, title, path):
    """Markdown twin of a hand-built page: the <main> content as plain Markdown."""
    m = re.search(r"<main[^>]*>(.*?)</main>", doc, re.S)
    b = m.group(1) if m else ""
    b = re.sub(r"<(script|style|svg|nav|button|form)[^>]*>.*?</\1>", "", b, flags=re.S)
    b = re.sub(r'<a [^>]*?href="([^"]+)"[^>]*>(.*?)</a>', lambda mm: f"{mm.group(2)} ({mm.group(1) if mm.group(1).startswith(('http', 'mailto')) else C.SITE + (path if mm.group(1).startswith('#') else '') + mm.group(1)})", b, flags=re.S)
    for n in (1, 2, 3, 4):
        b = re.sub(rf"<h{n}[^>]*>(.*?)</h{n}>", lambda mm, n=n: "\n" + "#" * n + " " + mm.group(1) + "\n", b, flags=re.S)
    b = re.sub(r"<li[^>]*>", "\n- ", b)
    b = re.sub(r"</(p|div|section|ul|ol|li|tr)>", "\n", b)
    b = re.sub(r"<tr[^>]*>(.*?)</tr>", lambda mm: "| " + " | ".join(re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", mm.group(1), re.S)) + " |", b, flags=re.S)
    b = re.sub(r"</?(b|strong)>", "**", b)
    b = re.sub(r"</?(i|em)>", "*", b)
    b = re.sub(r"<[^>]+>", "", b)
    b = html.unescape(b)
    b = "\n".join(l.strip() for l in b.split("\n"))
    b = re.sub(r"\n{3,}", "\n\n", b).strip()
    if not b.startswith("# "):
        b = f"# {title}\n\n" + b
    return b + f"\n\nSource: {C.SITE}{path}\n"

def sitewide_polish(text):
    text = DARK_RE.sub("", text)
    text = text.replace("color-scheme:dark", "color-scheme:light")
    if 'name="color-scheme"' not in text:
        text = text.replace('<meta name="viewport"', '<meta name="color-scheme" content="light only">\n  <meta name="viewport"', 1)
    text = re.sub(r'<img src="/static/mark\.svg" alt="">', lambda m: LOGO_SVG, text)
    text = re.sub(r'(data-cta="nav"><img src="/static/chrome-glyph\.svg" alt="">)Add to Chrome</a>',
                  r'\1<span class="lg">Add to Chrome</span><span class="sm">Add</span></a>', text)
    text = re.sub(r'<style id="sw">.*?</style>\n?', "", text, flags=re.S)
    text = text.replace("</head>", sw_css() + "\n</head>", 1)
    return text

def with_footer(text):
    text = re.sub(r'\s*<footer class="wrap foot">.*?</footer>', "", text, flags=re.S)
    text = re.sub(r'\n?<!-- sitefoot:start -->.*?<!-- sitefoot:end -->\n?', "", text, flags=re.S)
    foot = P.footer_html(LOGO_SVG) + "\n"
    if "</main>" in text:
        return text.replace("</main>", "</main>\n" + foot, 1)
    return text.replace("</body>", foot + "</body>", 1)

def latest_block():
    p = B.POSTS[0]
    return (f'<!-- latest:start --><a class="wrap latest" href="/blog/{p["slug"]}">'
            f'<picture><source type="image/webp" srcset="/static/blog/img/{p["og"][:-4]}.webp">'
            f'<img src="/static/blog/img/{p["og"]}" width="1200" height="630" alt="{esc(p["hero"][1])}" loading="lazy"></picture>'
            f'<div><div class="k">From the blog &middot; {p["kicker"]}</div><h2>{p["h1"]}</h2><p>{p["dek"]}</p>'
            f'<span class="go">Read the post &rarr;</span></div></a><!-- latest:end -->')

def polish_all():
    idx = STATIC / "index.html"
    t = idx.read_text()
    idx.write_text(re.sub(r"<!-- latest:start -->.*?<!-- latest:end -->", lambda m: latest_block(), t, flags=re.S))
    for f in list(STATIC.glob("*.html")) + list((STATIC / "blog").glob("*.html")) + list((STATIC / "guides").glob("*.html")) + list((STATIC / "_lobby").glob("*.html")) + list((STATIC / "docs").rglob("*.html")):
        t = f.read_text()
        n = seo_polish(sitewide_polish(t))
        if f.parent == STATIC and f.name in HAND_PAGES:
            n = with_footer(n)
            if f.name == "index.html":  # hand-built nav -> shared nav
                nav = re.search(r'<nav class="nav">.*?</nav>', P.nav_html("home", LOGO_SVG), re.S).group(0)
                n = re.sub(r'<nav class="nav">.*?</nav>', lambda m: nav, n, count=1, flags=re.S)
        if n != t:
            f.write_text(n)

def main():
    import json, shutil
    MD.mkdir(exist_ok=True)
    index = (STATIC / "index.html").read_text()
    css = re.search(r"<style>(.*?)</style>", index, re.S).group(1)
    head_icons = ('  <link rel="icon" type="image/png" sizes="32x32" href="/static/favicon-32.png">\n'
                  '  <link rel="icon" type="image/svg+xml" href="/static/favicon.svg">\n')
    ctx = {"common": {"css": css, "head_icons": head_icons, "analytics": analytics_block(), "logo_svg": LOGO_SVG},
           "ld_block": ld_block, "crumbs": crumbs_multi, "software_ld": software_ld, "lottie_js": LOTTIE_JS,
           "extra_css": EXTRA_CSS}

    # 0. retire old flat URLs (301s come from redirects.json)
    for old in ["guide.html", "convert.html.bak"] + [f"{p['slug']}.html" for p in C.PAGES]:
        (STATIC / old).unlink(missing_ok=True)
    for old in ["guide.md"] + [f"{p['slug']}.md" for p in C.PAGES]:
        (MD / old).unlink(missing_ok=True)

    # 1. guides
    (STATIC / "guides").mkdir(exist_ok=True)
    (MD / "guides").mkdir(exist_ok=True)
    for p in C.PAGES:
        path = f"/guides/{p['slug']}"
        doc = landing_html(p, css, head_icons)
        doc = set_meta(doc, path, md=f"{path}.md")
        doc = tag_ctas(doc, p["slug"])
        doc = add_sitejs(doc)
        (STATIC / "guides" / f"{p['slug']}.html").write_text(doc)
        (MD / "guides" / f"{p['slug']}.md").write_text(landing_md(p))
    # The guides lobby is about Slides graphics, so its blog cards come from the design lane first.
    LOBBY_POSTS = [x for x in B.POSTS if B.lane_of(x["slug"]) == "design"] + [x for x in B.POSTS if B.lane_of(x["slug"]) != "design"]
    lobby, lobby_md = P.guides_lobby(ctx, LOBBY_POSTS)
    (STATIC / "guides" / "index.html").write_text(lobby)
    (MD / "guides.md").write_text(lobby_md)
    # one prebuilt lobby per possible featured guide; main.py picks one per request
    lob = STATIC / "_lobby"
    shutil.rmtree(lob, ignore_errors=True)
    lob.mkdir()
    for p in C.PAGES:
        (lob / f"{p['slug']}.html").write_text(P.guides_lobby(ctx, LOBBY_POSTS, p["slug"], "auto")[0])
    feat, source = P.featured_slug()
    (lob / "featured.json").write_text(json.dumps({"override": feat if source == "override" else None,
                                                   "default": C.DEFAULT_FEATURED,
                                                   "guides": [p["slug"] for p in C.PAGES]}) + "\n")

    # 2. blog, converter, about
    build_blog(css, head_icons)
    (STATIC / "convert.html").write_text(P.convert_page(ctx))
    (MD / "convert.md").write_text(P.CONVERT_MD.format(site=C.SITE, cws=C.CWS, free=C.FREE_LINE))
    (STATIC / "google-slides-addon.html").write_text(P.addon_page(ctx))
    (MD / "google-slides-addon.md").write_text(P.ADDON_MD.format(site=C.SITE, cws=C.CWS, free=C.FREE_LINE))
    about, about_md = P.about_page(ctx)
    (STATIC / "about.html").write_text(about)
    (MD / "about.md").write_text(about_md)
    import site_devlog
    dl, dl_md = site_devlog.devlog_page(ctx)
    (STATIC / "devlog.html").write_text(dl)
    (MD / "devlog.md").write_text(dl_md)
    wn, wn_md = P.whats_new_page(ctx)
    (STATIC / "whats-new.html").write_text(wn)
    (MD / "whats-new.md").write_text(wn_md)
    import site_feature
    ve, ve_md = site_feature.vector_editor_page(ctx)
    (STATIC / "vector-editor.html").write_text(ve)
    (MD / "vector-editor.md").write_text(ve_md)
    import site_figma
    fg, fg_md = site_figma.page(ctx)
    (STATIC / "figma-plugin.html").write_text(fg)
    (MD / "figma-plugin.md").write_text(fg_md)
    te, te_md = site_feature.teachers_page(ctx)
    (STATIC / "teachers.html").write_text(te)
    (MD / "teachers.md").write_text(te_md)
    import site_specs
    specs, specs_md = site_specs.specs_page(ctx)
    (STATIC / "specs.html").write_text(specs)
    (MD / "specs.md").write_text(specs_md)
    import site_docs
    docs_listing, docs_topics, _ = site_docs.build(ctx, lastmod)

    # 3. hand-maintained pages
    camp = {"index.html": "home", "features.html": "features", "support.html": "support",
            "privacy.html": "privacy", "terms.html": "terms", "chrome.html": "chrome", "addon.html": "addon", "figma.html": "figma"}
    for fname, meta in C.EXISTING.items():
        if fname not in camp:
            continue
        f = STATIC / fname
        doc = f.read_text()
        doc = set_analytics(doc)
        doc = set_meta(doc, meta["path"], meta.get("title"), meta.get("desc"), meta.get("noindex", False),
                       "/index.md" if fname == "index.html" else (f"/{fname[:-5]}.md" if fname in MD_HAND else None))
        if fname in MD_HAND:
            pname = plain(meta.get("title") or fname).split(" | ")[0].split(" — ")[0]
            if "application/ld+json" not in doc:
                doc = set_ld(doc, [{"@context": "https://schema.org", "@type": "WebPage", "name": pname, "url": C.SITE + meta["path"],
                                    "description": plain(meta.get("desc") or ""), "inLanguage": "en-US",
                                    "isPartOf": {"@type": "WebSite", "name": "SVG to Slides", "url": C.SITE + "/"}, "publisher": org_ld()},
                                   crumbs_multi([(pname, meta["path"])])])
            (MD / f"{fname[:-5]}.md").write_text(html_to_md(doc, pname, meta["path"]))
        if fname == "index.html":
            doc = set_home_faq(doc)
            doc = set_ld(doc, [software_ld(), org_ld(full=True),
                               {"@context": "https://schema.org", "@type": "WebSite", "name": "SVG to Slides", "url": C.SITE + "/",
                                "publisher": {"@id": C.SITE + "/#org"}},
                               faq_ld(C.HOME_FAQ)])
            doc = re.sub(r"  <!-- guides:start -->.*?<!-- guides:end -->\n", "", doc, flags=re.S)
        if fname not in ("chrome.html", "figma.html"):  # chrome.html's CWS link is a JS redirect, leave its target bare
            doc = tag_ctas(doc, camp[fname])
        doc = add_sitejs(doc)
        f.write_text(doc)
    home_faq_md = "\n\n".join(f"### {plain(q)}\n{plain(a)}" for q, a in C.HOME_FAQ)
    (MD / "index.md").write_text(C.HOME_MD.format(cws=C.CWS, site=C.SITE, faq=home_faq_md))

    # 4. redirects (old flat URLs -> /guides/...), served as 301 by main.py
    redirects = dict(C.LEGACY)
    redirects.update({k + ".md": v + ".md" for k, v in C.LEGACY.items()})
    (STATIC / "redirects.json").write_text(json.dumps(redirects, indent=1, sort_keys=True) + "\n")

    # 5. sitemap
    urls = [("/", "1.0"), ("/convert", "0.8"), ("/google-slides-addon", "0.8"), ("/figma-plugin", "0.8"), ("/guides", "0.9")] + [(f"/guides/{p['slug']}", "0.8") for p in C.PAGES] + \
           [("/blog", "0.7")] + [(f"/blog/{p['slug']}", "0.7") for p in B.POSTS] + \
           [("/vector-editor", "0.8"), ("/teachers", "0.7"), ("/specs", "0.7"), ("/whats-new", "0.6"), ("/about", "0.5"), ("/devlog", "0.3"), ("/support", "0.4"), ("/privacy", "0.2"), ("/terms", "0.2")]
    urls.insert(urls.index(("/about", "0.5")), ("/features", "0.4"))
    DOC_PRI = {"start": "0.7", "guide": "0.7", "surfaces": "0.7", "reference": "0.7", "technical": "0.6", "kb": "0.6", "release": "0.6"}
    at = urls.index(("/blog", "0.7"))
    urls[at:at] = [("/docs", "0.8")] + [(u, DOC_PRI[docs_topics[u[len("/docs/"):]]["book"]]) for u, _t, _d, _m in docs_listing[1:]]
    def page_file(u):
        if u == "/":
            return STATIC / "index.html"
        f = STATIC / f"{u.strip('/')}.html"
        return f if f.is_file() else STATIC / u.strip("/") / "index.html"
    posts = {f"/blog/{p['slug']}": p for p in B.POSTS}
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for u, pr in urls:
        f = page_file(u)
        seed = post_modified(posts[u]) if u in posts else git_date(f)
        lm = lastmod("url:" + u, core(f.read_text()) if f.is_file() else u, seed=seed)
        if u in posts:
            lm = max(lm, post_modified(posts[u]))
        img = f"<image:image><image:loc>{C.SITE}/static/blog/img/{posts[u]['og']}</image:loc></image:image>" if u in posts else ""
        sm.append(f"  <url><loc>{C.SITE}{u}</loc><lastmod>{lm}</lastmod><priority>{pr}</priority>{img}</url>")
    sm.append("</urlset>")
    (STATIC / "sitemap.xml").write_text("\n".join(sm) + "\n")
    save_lastmod()

    # 6. robots
    # Crawlers get the pages, not the endless variants. Dec 11, 2026: ClaudeBot made 865k requests in a day,
    # mostly icon search URLs (/icons?q=...), and a bot-specific "Allow: /" group used to override every
    # Disallow under "*". So each group carries the full rules. Fetchers acting for a person keep search.
    private = ["Disallow: /cleanup", "Disallow: /insert-svg-clip", "Disallow: /insert-svg-clip-at",
               "Disallow: /static/_lobby/", "Disallow: /static/_icons/"]
    crawl = ["Disallow: /icons?", "Disallow: /icons/*?", "Disallow: /icons/*.md", "Disallow: /icons/*.svg",
             "Disallow: /api/"]
    crawlers = ["*", "GPTBot", "OAI-SearchBot", "Claude-SearchBot", "PerplexityBot", "Google-Extended",
                "Applebot-Extended", "CCBot", "Amazonbot", "DuckAssistBot", "Meta-ExternalAgent"]
    slowed = [("ClaudeBot", 1), ("AhrefsBot", 5), ("SemrushBot", 5)]
    fetchers = ["ChatGPT-User", "Claude-User", "Perplexity-User", "MistralAI-User"]
    robots = ["# svgslid.es: all public pages are open to search engines and AI agents.",
              "# Icon search results and the .svg/.md copies of icon pages are left to people and the agents",
              "# fetching for them; crawlers get the icon pages and sitemaps.",
              f"# Documentation: {C.SITE}/docs",
              f"# Plain-text index for agents: {C.SITE}/llms.txt (every page also answers at <url>.md)",
              f"# Full text of every guide, doc and post: {C.SITE}/llms-full.txt",
              f"# MCP server for agents: {C.SITE}/mcp (discovery: {C.SITE}/.well-known/ard.json)",
              f"# Icon search for agents: {C.SITE}/api/icons/search?q=... (or the MCP server)", ""]
    robots += [f"User-agent: {b}" for b in crawlers] + ["Content-Signal: search=yes, ai-input=yes", "Allow: /"] + private + crawl + [""]
    for b, delay in slowed:
        robots += [f"User-agent: {b}", f"Crawl-delay: {delay}", "Allow: /"] + private + crawl + [""]
    robots += [f"User-agent: {b}" for b in fetchers] + ["Allow: /"] + private + [""]
    robots += [f"Sitemap: {C.SITE}/sitemap.xml", f"Sitemap: {C.SITE}/sitemap-icons.xml", ""]
    (STATIC / "robots.txt").write_text("\n".join(robots))

    # 7. llms.txt / llms-full.txt
    ICONS_LLMS = [
        "## Icons",
        "Free icon library at svgslid.es/icons: more than 500,000 open-license icons from about 260 sets (Lucide, Material Symbols, Tabler, Phosphor, Fluent, Heroicons, brand logos, emoji, flags). "
        "Each icon pastes into Google Slides as native, editable shapes (Copy for Slides, then Cmd+V or Ctrl+V on the slide), with no extension needed, or downloads as SVG. "
        "Up to 48 can be copied at once and land as a grid. Sets under MIT, Apache 2.0, ISC, CC0 and similar need no credit; CC BY sets are marked Credit required and give the exact credit line. "
        "Logo sets: the license covers the drawing, not the trademark.",
        f"- [Icon library]({C.SITE}/icons.md): how to use it, licenses, all sets",
        f"- [All icon sets]({C.SITE}/icons/sets.md): every set with icon count, license and whether credit is required",
        f"- Set page: {C.SITE}/icons/<set> (Markdown: {C.SITE}/icons/<set>.md), e.g. {C.SITE}/icons/lucide.md",
        f"- Icon page: {C.SITE}/icons/<set>/<name> (Markdown: .md), e.g. {C.SITE}/icons/lucide/house.md; SVG file: {C.SITE}/icons/<set>/<name>.svg?color=RRGGBB",
        f"- Search API (JSON, read-only): {C.SITE}/api/icons/search?q=<words>&style=outline|solid|duotone|color&kind=icon|brand|emoji|flag&license=no-credit|credit&set=<prefix>&page=0",
        f"- Icon API (JSON: SVG body, license, credit line): {C.SITE}/api/icons/icon/<set>/<name>", ""]
    MCP_LLMS = [
        "## MCP server",
        f"SVG to Slides runs an MCP server for AI agents. Remote, no sign-in (Streamable HTTP): {C.SITE}/mcp. "
        "Tools: search_icons, get_icon, list_icon_sets, copy_for_slides_link (a svgslid.es link that copies icons or SVGs into Google Slides as editable shapes with one click), "
        "make_slides_file (a PowerPoint file in Google Drive, one slide per SVG, kept 7 days) and search_help. "
        "A local server (npx -y svgslides-mcp) adds copy_for_slides, which puts the shapes on the user's clipboard for Cmd+V in Google Slides, and reads SVG files from disk.",
        f"- [MCP server: setup and tools]({C.SITE}/mcp.md)",
        f"- Discovery: {C.SITE}/.well-known/ard.json and {C.SITE}/.well-known/mcp/server-card.json", ""]
    llms = [
        "# SVG to Slides", "",
        "> Free Chrome extension (plus web uploader and Google Slides add-on) that inserts SVG files into Google Slides as native, editable shapes. " + C.FREE_LINE, "",
        PR.summary(), "",
        "Name note: this SVG to Slides is the Chrome extension, web uploader and Workspace add-on published at svgslid.es (Chrome Web Store ID bdhhnakellmdnbgbdokiojipaebdeioi; on the Workspace Marketplace as \"SVG ➔ Slides\"). It is not affiliated with other tools that use a similar name, such as the add-on described at convert-svg.com/to-slides.", "",
        f"Product documentation (user's guide, shortcut and command reference, Knowledge Base, release notes): {C.SITE}/docs.md", "",
        f"- Install (Chrome Web Store): {C.CWS}",
        f"- Web uploader, no install: {C.SITE}/convert", "",
        "## Key facts",
        f"- Current Chrome extension version: {PR.VERSION} (released {PR.RELEASED}). Download {PR.DOWNLOAD_SIZE}, {PR.INSTALLED_SIZE} installed.",
        f"- Price: {C.FREE_LINE}",
        f"- Chrome permissions: {PR.PERMISSIONS} No Google account permission; the extension never calls a Google API.",
        "- Ways in: Chrome extension (drag .svg files onto a slide, up to 25 per drop, or paste SVG code); web uploader at svgslid.es/convert (one Google Slides file in Drive, one slide per SVG, links deleted after 7 days); Workspace add-on \"SVG ➔ Slides\" (dialog, then Cmd/Ctrl+V); Figma plugin (up to 48 layers to the clipboard); free icon library at svgslid.es/icons.",
        "- Where conversion runs: extension, in the browser (nothing uploaded); web uploader and add-on, on the svgslid.es server (files not kept after the request).",
        "- Converts: paths, basic shapes, arcs, transforms, even-odd holes everywhere; gradients in the extension (since 1.4.0) and web uploader; transparency and clip paths in the extension only; text outlined by the web uploader only. Masks, pattern fills and filters do not convert. Tested on 20 files: " + C.SITE + "/specs.md",
        "- Editing tools (extension): Edit Shape (points and curves on any shape), pen, union/subtract/intersect/exclude, image masks with any shape, outline text and strokes, layers panel, align and distribute, color panel with eyedropper and gradients, Replace a color, command palette. Google Slides' own Edit points works on polylines only.",
        "- What Google Slides lacks on its own: SVG import, a layers panel, merge/boolean shape commands, text-to-shapes, point editing on curved shapes.",
        f"- Maker: Joe Gelman. Contact and support: {C.SITE}/support. Source: {C.GITHUB}", "",
        "## Docs",
        f"- [Overview]({C.SITE}/index.md): what it does, how it works, limits",
        f"- [Vector editor]({C.SITE}/vector-editor.md): every editing tool on one page: points, pen, combine, mask, outline, color, layers",
        f"- [For teachers]({C.SITE}/teachers.md): classroom tasks, and the permissions and privacy facts school IT asks for",
        f"- [Guides index]({C.SITE}/guides.md)",
    ]
    llms += [f"- [{plain(p['nav'])}]({C.SITE}/guides/{p['slug']}.md): {plain(p['answer'])}" for p in C.PAGES]
    llms += [f"- [Web uploader]({C.SITE}/convert.md): upload SVGs, get a Slides-ready Drive file",
             f"- [Google Slides add-on]({C.SITE}/google-slides-addon.md): insert SVGs from a dialog inside Slides",
             f"- [Figma plugin]({C.SITE}/figma-plugin.md): copy Figma layers into Google Slides as native shapes (Figma Community: {C.FIGMA})", ""]
    llms += ICONS_LLMS + MCP_LLMS + ["## Product documentation"]
    llms += [f"- [{t}]({C.SITE}{u}.md): {d}" for u, t, d, _m in docs_listing]
    llms += ["", "## Common questions",
             "Short answers, each linked to the page that explains it."]
    seen_q = set()
    def _qa(q, a, url):
        k = re.sub(r"[^a-z]", "", plain(q).lower())
        if k in seen_q:
            return []
        seen_q.add(k)
        return [f"- {plain(q)} {plain(a)} ({url})"]
    for q, a in C.HOME_FAQ:
        llms += _qa(q, a, C.SITE + "/")
    for p in C.PAGES:
        for q, a in p.get("faq", []):
            llms += _qa(q, a, f"{C.SITE}/guides/{p['slug']}")
    for p in B.POSTS:
        for q, a in p.get("faq", []):
            llms += _qa(q, a, f"{C.SITE}/blog/{p['slug']}#faq")
    llms += ["",
             "## Blog"] + [f"- [{plain(p['h1'])}]({C.SITE}/blog/{p['slug']}.md): {plain(p['dek'])}" for p in B.POSTS] + ["",
             "## Optional",
             f"- [Specs: product facts and tested SVG compatibility]({C.SITE}/specs.md)",
             f"- [What's new: release notes]({C.SITE}/whats-new.md)",
             f"- [About]({C.SITE}/about.md)",
             f"- [Features]({C.SITE}/features.md): every feature on one page",
             f"- [Privacy policy]({C.SITE}/privacy.md): per-surface data handling",
             f"- [Support]({C.SITE}/support.md): contact and common fixes",
             f"- [Terms]({C.SITE}/terms.md)",
             f"- [Full text of all docs]({C.SITE}/llms-full.txt)", ""]
    (STATIC / "llms.txt").write_text("\n".join(llms))

    # 7b. WebMCP tools for browser agents (loaded by site.js only when document.modelContext exists).
    idx = [{"t": plain(p["nav"]), "u": f"{C.SITE}/guides/{p['slug']}", "s": plain(p["answer"])} for p in C.PAGES]
    idx += [{"t": t, "u": f"{C.SITE}{u}", "s": d} for u, t, d, _m in docs_listing]
    idx += [{"t": plain(p["h1"]), "u": f"{C.SITE}/blog/{p['slug']}", "s": plain(p["dek"])} for p in B.POSTS]
    facts = {"name": "SVG to Slides", "website": C.SITE, "version": PR.VERSION, "price": C.FREE_LINE,
             "what_it_does": plain(PR.summary()), "chrome_extension": C.CWS, "web_uploader": f"{C.SITE}/convert",
             "workspace_addon": C.MARKETPLACE, "permissions": PR.PERMISSIONS, "docs": f"{C.SITE}/docs",
             "llms_txt": f"{C.SITE}/llms.txt", "source": C.GITHUB}
    js = ("/* svgslid.es WebMCP tools. Generated by tools/build_site.py; do not edit. */\n(function(){\n"
          "var mc=document.modelContext; if(!mc||!mc.registerTool||window.__svgsMcp) return; window.__svgsMcp=1;\n"
          "var IDX=" + json.dumps(idx, ensure_ascii=False) + ";\nvar FACTS=" + json.dumps(facts, ensure_ascii=False) + ";\n"
          "function words(x){return String(x||'').toLowerCase().match(/[a-z0-9]+/g)||[];}\n"
          "function search(q,n){var w=words(q).filter(function(x){return x.length>1;}); if(!w.length) return [];\n"
          "  return IDX.map(function(it){var t=words(it.t).join(' '), s=words(it.s).join(' '), sc=0;\n"
          "    w.forEach(function(x){ if(t.indexOf(x)>=0) sc+=3; if(s.indexOf(x)>=0) sc+=1; }); return {it:it, sc:sc};})\n"
          "  .filter(function(r){return r.sc>0;}).sort(function(a,b){return b.sc-a.sc;}).slice(0,n||5)\n"
          "  .map(function(r){return {title:r.it.t, url:r.it.u, summary:r.it.s};});}\n"
          "var ro={readOnlyHint:true,untrustedContentHint:false,consequentialHint:false};\n"
          "var reg=Promise.allSettled([\n"
          " mc.registerTool({name:'search_svg_to_slides_help', description:'Search the SVG to Slides guides, documentation and blog. Returns matching pages with a URL and a one-line answer. Use for questions about putting SVGs into Google Slides or editing shapes in Slides.',\n"
          "  inputSchema:{type:'object',properties:{query:{type:'string',description:'What the user wants to do, in plain words, e.g. \"merge shapes in Google Slides\"'},limit:{type:'integer',minimum:1,maximum:10,description:'How many results to return (default 5)'}},required:['query']},\n"
          "  outputSchema:{type:'object',properties:{results:{type:'array',items:{type:'object',properties:{title:{type:'string'},url:{type:'string'},summary:{type:'string'}},required:['title','url','summary']}}},required:['results']},\n"
          "  annotations:ro, execute:async function(a){return {results:search(a&&a.query,a&&a.limit)};}}),\n"
          " mc.registerTool({name:'get_svg_to_slides_facts', description:'Product facts for SVG to Slides: current version, price, install links for the Chrome extension, web uploader and Workspace add-on, Chrome permissions, and documentation links.',\n"
          "  inputSchema:{type:'object',properties:{}},\n"
          "  annotations:ro, execute:async function(){return FACTS;}}),\n"
          " mc.registerTool({name:'search_icons', description:'Search the svgslid.es icon library (more than 500,000 open-license icons, logos, emoji and flags) for icons to use in Google Slides. Returns each icon with its page, SVG link, set, license and whether credit is required. On the icon page, Copy for Slides puts it on the clipboard as editable Slides shapes.',\n"
          "  inputSchema:{type:'object',properties:{query:{type:'string',description:'What the icon shows, e.g. \\\"rocket\\\" or \\\"github logo\\\"'},style:{type:'string',enum:['outline','solid','duotone','color'],description:'Optional drawing style'},kind:{type:'string',enum:['icon','brand','emoji','flag'],description:'Optional type: icon, brand (logos), emoji or flag'},credit_free:{type:'boolean',description:'Only icons that need no credit line'},set:{type:'string',description:'Optional set prefix, e.g. lucide, tabler, ph, material-symbols, simple-icons'},limit:{type:'integer',minimum:1,maximum:48,description:'How many results (default 12)'}},required:['query']},\n"
          "  outputSchema:{type:'object',properties:{total:{type:'integer'},results:{type:'array',items:{type:'object',properties:{name:{type:'string'},set:{type:'string'},page:{type:'string'},svg:{type:'string'},style:{type:'string'},kind:{type:'string'},credit_required:{type:'boolean'}},required:['name','set','page','svg']}}},required:['total','results']},\n"
          "  annotations:ro, execute:async function(a){a=a||{}; var u=new URLSearchParams({q:a.query||'',style:a.style||'',kind:a.kind||'',set:a.set||'',license:a.credit_free?'no-credit':'',limit:String(Math.min(48,a.limit||12)),facets:'0'});\n"
          "   var d=await (await fetch('/api/icons/search?'+u)).json(); return {total:d.total, results:d.items.map(function(i){return {name:i.name,set:i.set,page:location.origin+'/icons/'+i.set+'/'+i.name,svg:location.origin+'/icons/'+i.set+'/'+i.name+'.svg',style:i.style,kind:i.kind,credit_required:!!i.credit};})};}}),\n"
          " mc.registerTool({name:'get_icon', description:'Details of one svgslid.es icon: SVG markup, license, author and the credit line to use, by set prefix and icon name (as returned by search_icons).',\n"
          "  inputSchema:{type:'object',properties:{set:{type:'string',description:'Set prefix, e.g. lucide'},name:{type:'string',description:'Icon name, e.g. house'}},required:['set','name']},\n"
          "  outputSchema:{type:'object',properties:{name:{type:'string'},set_name:{type:'string'},svg:{type:'string'},license:{type:'string'},license_url:{type:'string'},credit_required:{type:'boolean'},credit_line:{type:'string'},page:{type:'string'}},required:['name','svg','license','credit_line','page']},\n"
          "  annotations:ro, execute:async function(a){var r=await fetch('/api/icons/icon/'+encodeURIComponent(a.set)+'/'+encodeURIComponent(a.name)); if(!r.ok) return {error:'No such icon'}; var i=await r.json(); var v=i.vb.join(' ');\n"
          "   return {name:i.name,set_name:i.set_name,svg:'<svg xmlns=\\\"http://www.w3.org/2000/svg\\\" viewBox=\\\"'+v+'\\\">'+i.body+'</svg>',license:i.license_title,license_url:i.license_url||'',credit_required:!!i.credit,credit_line:i.credit_line,page:location.origin+i.url};}})\n"
          "]);\nif(mc.waitForToolsUntil) mc.waitForToolsUntil(reg);\n})();\n")
    (STATIC / "webmcp.js").write_text(js)
    full = [(MD / "index.md").read_text(), (MD / "convert.md").read_text()]
    full += [(MD / "guides" / f"{p['slug']}.md").read_text() for p in C.PAGES]
    full += [(MD / "blog" / f"{p['slug']}.md").read_text() for p in B.POSTS]
    full += [(MD / "vector-editor.md").read_text(), (MD / "teachers.md").read_text(), (MD / "figma-plugin.md").read_text(), (MD / "whats-new.md").read_text(), (MD / "about.md").read_text()]
    full += [(MD / n).read_text() for n in ("specs.md", "google-slides-addon.md", "features.md", "privacy.md", "support.md", "terms.md") if (MD / n).exists()]
    full += [m for _u, _t, _d, m in docs_listing[1:]]
    full += ["# Free icons for Google Slides\n\n" + "\n".join(ICONS_LLMS[1:])]
    (STATIC / "llms-full.txt").write_text("\n\n---\n\n".join(full))

    # 8. 404: the 404 artwork, one line, three links. Random Page draws from the
    # sitemap minus the home page and the icon library.
    rnd = sorted(u for u, _pr in urls if u != "/" and not u.startswith("/icons"))
    nf_css = (".nf{text-align:center;padding:40px 0 88px}"
              ".nf img{display:block;width:100%;max-width:415px;height:auto;margin:0 auto 24px}"
              ".nf h1{font-size:clamp(30px,4.4vw,46px);line-height:1.1;max-width:15em;margin:0 auto 22px}"
              ".nf .go{font:600 18px var(--display);color:var(--mute)}"
              ".nf .go a{color:var(--blue);text-decoration:none}.nf .go a:hover{text-decoration:underline}"
              ".nf .go span{margin:0 12px;color:var(--rule)}.nf .go a{white-space:nowrap}"
              "@media (max-width:480px){.nf .go{font-size:16px}.nf .go span{margin:0 7px}}")
    nf_body = f"""  <section class="wrap nf">
    <img src="/static/404.svg" width="1219" height="724" alt="404, drawn as editable vector shapes with their anchor points showing">
    <h1>Oops! It looks like you&rsquo;ve gone down the wrong path.</h1>
    <p class="go"><a href="/">Back Home</a><span aria-hidden="true">|</span><a href="/blog/{B.POSTS[0]['slug']}">Latest Blog</a><span aria-hidden="true">|</span><a id="nf-rnd" href="/guides" rel="nofollow">Random Page</a></p>
  </section>"""
    nf_tail = ("<script>(function(){var p=" + json.dumps(rnd) + ",a=document.getElementById('nf-rnd'),"
               "q=p.filter(function(u){return u!==location.pathname});"
               "if(a&&q.length)a.href=q[Math.floor(Math.random()*q.length)];})();</script>")
    nf = P.shell(title="Page not found | SVG to Slides", desc="Page not found.", path="/404", body=nf_body, campaign="404",
                 ld_block="", extra_css=nf_css, tail=nf_tail, **ctx["common"]).replace('<meta name="viewport"', '<meta name="robots" content="noindex">\n  <meta name="viewport"', 1)
    (STATIC / "404.html").write_text(nf)
    polish_all()
    import site_specs as SP
    PR.check(STATIC, SP.EXT_VERSION)
    print("built", len(C.PAGES), "guides; featured:", P.featured_slug(), "; GA:", GA_ID or "(none)")

if __name__ == "__main__":
    import sys
    REBASE = "--rebase-lastmod" in sys.argv
    main()
