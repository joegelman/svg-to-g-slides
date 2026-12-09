"""Landing page for the Figma plugin: /figma-plugin (+ .md twin).

Claims stay within figma-plugin/README.md (the Community listing copy) and the
plugin source: no network access, nothing stored, up to 48 layers, 1 px = 0.75 pt,
Fit slide inside a 24 pt margin on a 16:9 slide.
"""
import re

import site_content as C
import site_pages as P

PATH = "/figma-plugin"
TITLE = "Figma Plugin for Google Slides: Copy Layers as Shapes | SVG to Slides"
DESC = ("A free Figma plugin that copies selected layers into Google Slides as native shapes you can recolour "
        "and resize. Select, copy, paste. The plugin has no network access.")

STEPS = [
    ("Open the plugin.", "Run SVG to Slides from Figma&rsquo;s plugin menu. Get it once from Figma Community."),
    ("Select layers.", "A logo, a set of icons, a whole frame: up to 48 layers. The panel previews them and gets them ready as you select."),
    ("Copy and paste.", "Click <b>Copy for Google Slides</b>. Then click a slide in Google Slides and press &#8984;V (Ctrl+V on Windows)."),
]

OPTIONS = [
    ("Actual size", "1 px in Figma becomes 0.75 pt in Slides, so a 96 px icon lands at 72 pt, one inch. A selection bigger than the slide shrinks to fit."),
    ("Fit slide", "Scales the selection to fill a 16:9 slide, inside a 24 pt margin."),
    ("As arranged or Grid", "Several layers keep their positions relative to each other, or line up in a grid."),
    ("Copy SVG code", "Copies the SVG markup instead, for anything else that takes SVG."),
]

CARRIES = [
    ("Vectors", "Every vector lands as a native Slides shape. Change its fill with Slides&rsquo; own colour picker and resize it without blur."),
    ("Text", "Outlined, so it looks the same without the font. It arrives as shapes, not as text you can retype."),
    ("Gradients", "Come across as Slides gradients."),
    ("Left out", "Image fills, shadows and blurs. The panel tells you when a selection has them. Masks may not match exactly."),
]

FAQ = [
    ("How do I copy a Figma design into Google Slides as editable shapes?",
     "Select the layers in Figma, run the SVG to Slides plugin and click Copy for Google Slides. Then click a slide in "
     "Google Slides and press &#8984;V or Ctrl+V. Every vector arrives as a native Slides shape."),
    ("Why not use Copy as PNG?",
     "A PNG is a picture: its colours are fixed and it blurs when you enlarge it. The plugin pastes shapes, so you can "
     "recolour them with Slides&rsquo; fill picker and resize them at any size."),
    ("Can I edit the text after pasting?",
     "Not as text. Figma outlines it on export, so it looks the same without the font but arrives as shapes."),
    ("How many layers can I copy at once?",
     "Up to 48. They keep their arrangement, or you can lay them out in a grid."),
    ("Does the plugin upload my designs?",
     "No. The plugin has no network access, so Figma blocks it from sending anything. The conversion runs in the "
     "plugin panel, and nothing is stored."),
    ("Is it free?", "Yes. No account."),
]

CSS = """
.fdemo{max-width:900px;margin:40px auto 0;display:grid;grid-template-columns:280px 44px 1fr;align-items:center;gap:14px;text-align:left}
.fpanel{background:#fff;border:1px solid var(--rule);border-radius:14px;padding:14px 16px 16px;box-shadow:0 18px 48px rgba(20,24,40,.07);font:12px/1.45 Inter,system-ui,-apple-system,"Segoe UI",Verdana,sans-serif;color:#1c1e22}
.fpanel .fh{display:flex;align-items:center;gap:8px;font-weight:600;font-size:13px;margin-bottom:10px}
.fpanel .fh svg{width:20px;height:20px}
.fpanel .fsel{border:1px solid var(--rule);border-radius:8px;padding:10px}
.fpanel .fth{display:flex;gap:6px}
.fpanel .fth span{width:46px;height:46px;border:1px solid var(--rule);border-radius:6px;display:grid;place-items:center;background:repeating-conic-gradient(#f2f3f5 0 25%,#fff 0 50%) 0 0/10px 10px}
.fpanel .fth svg{width:26px;height:26px}
.fpanel .fst{color:#6b6f76;margin-top:8px}.fpanel .fst b{color:#1c1e22;font-weight:600}
.fpanel .frow{display:flex;align-items:center;gap:8px;margin-top:10px}
.fpanel .frow>i{width:44px;color:#6b6f76;font-style:normal}
.fpanel .fseg{display:inline-flex;border:1px solid var(--rule);border-radius:6px;overflow:hidden}
.fpanel .fseg span{padding:4px 9px}.fpanel .fseg span+span{border-left:1px solid var(--rule)}
.fpanel .fseg .on{background:#1c1e22;color:#fff}
.fpanel .fgo{margin-top:12px;height:34px;border-radius:6px;background:#0066ff;color:#fff;font-weight:600;font-size:13px;display:grid;place-items:center}
.farrow{display:grid;place-items:center;font:800 13px var(--display);color:var(--mute);gap:4px}
.farrow svg{width:28px;height:28px}
.fslide{aspect-ratio:16/9;background:#fff;border:1px solid var(--rule);border-radius:10px;box-shadow:0 18px 48px rgba(20,24,40,.07);position:relative;overflow:hidden}
.fslide .fbar{position:absolute;inset:0 0 auto;height:26px;border-bottom:1px solid var(--rule);background:#f8f9fa;display:flex;align-items:center;gap:6px;padding:0 10px;font:600 11px var(--body);color:var(--mute)}
.fslide .fbar b{width:8px;height:8px;border-radius:50%;background:#dadce0}
.fslide .fart{position:absolute;inset:26px 0 0;display:flex;align-items:center;justify-content:center;gap:5%}
.fslide .fart svg{width:16%;height:auto;overflow:visible}
.fslide .fpick{outline:1.5px solid #1a73e8;outline-offset:3px;position:relative}
.democap{max-width:640px;margin:12px auto 0;font-size:13px;color:var(--mute);text-align:center}
.facts4{display:grid;grid-template-columns:repeat(2,1fr);gap:22px 36px;max-width:52em;margin:0 auto}
.facts4 div{font-size:15.5px;line-height:1.55;color:var(--mute)}
.facts4 b{display:block;color:var(--fg);font:700 17px var(--display);margin-bottom:4px}
.priv{max-width:46em;margin:0 auto;font-size:16px;line-height:1.6;text-align:center;color:var(--mute)}
@media (max-width:760px){.fdemo{grid-template-columns:1fr;max-width:420px}.farrow{display:flex;justify-content:center}.farrow svg{transform:rotate(90deg)}.facts4{grid-template-columns:1fr}}
"""

_SHAPES = [
    '<svg viewBox="0 0 40 40"><circle cx="20" cy="20" r="16" fill="#1c1e22"/></svg>',
    '<svg viewBox="0 0 40 40"><rect x="5" y="5" width="30" height="30" rx="7" fill="#0066ff"/></svg>',
    '<svg viewBox="0 0 40 40"><defs><linearGradient id="fg{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd84d"/><stop offset="1" stop-color="#f29d0b"/></linearGradient></defs><path d="M20 4l16 30H4z" fill="url(#fg{k})"/></svg>',
    '<svg viewBox="0 0 40 40"><path d="M20 3l5 11 12 1-9 8 3 12-11-6-11 6 3-12-9-8 12-1z" fill="#34a853"/></svg>',
]
_MARK = ('<svg viewBox="0 0 384 383" aria-hidden="true"><path fill-rule="evenodd" fill="#FFC700" d="M303.6 0C323.3 0 339.2 15.9 339.2 35.5V236.2C365.7 248.4 384 275.1 384 306.1C384 348.6 349.5 383 307 383C280.5 383 257.2 369.6 243.3 349.3H35.6C15.9 349.3 0 333.4 0 313.8V35.5C0 15.9 15.9 0 35.6 0H303.6ZM306.9 248.8C275.3 248.8 249.7 274.4 249.7 306C249.7 337.5 275.3 363.1 306.9 363.1C338.5 363.1 364.1 337.5 364.1 306C364.1 274.4 338.5 248.8 306.9 248.8ZM306.4 259.8C311.5 259.8 315.6 263.9 315.6 269V297.5H345.5C350.6 297.5 354.7 301.6 354.7 306.7C354.7 311.7 350.6 315.9 345.5 315.9H315.6V342.9C315.6 348 311.5 352.1 306.4 352.1C301.3 352.1 297.2 348 297.2 342.9V315.9H268.7C263.6 315.9 259.5 311.7 259.5 306.7C259.5 301.6 263.6 297.5 268.7 297.5H297.2V269C297.2 263.9 301.3 259.8 306.4 259.8Z"/></svg>')
_ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'


def _demo():
    thumbs = "".join(f"<span>{s.format(k='a')}</span>" for s in _SHAPES)
    art = "".join((s.format(k="b").replace("<svg ", '<svg class="fpick" ', 1) if i == 2 else s.format(k="b"))
                  for i, s in enumerate(_SHAPES))
    return f"""<div class="fdemo" aria-hidden="true">
      <div class="fpanel"><div class="fh">{_MARK}SVG to Slides</div>
        <div class="fsel"><div class="fth">{thumbs}</div><div class="fst"><b>4 layers</b> ready</div></div>
        <div class="frow"><i>Size</i><span class="fseg"><span class="on">Actual size</span><span>Fit slide</span></span></div>
        <div class="frow"><i>Layout</i><span class="fseg"><span class="on">As arranged</span><span>Grid</span></span></div>
        <div class="fgo">Copy for Google Slides</div></div>
      <div class="farrow">{_ARROW}<span>&#8984;V</span></div>
      <div class="fslide"><div class="fbar"><b></b><b></b><b></b>Google Slides</div><div class="fart">{art}</div></div>
    </div>"""


def _plain(s):
    s = re.sub(r"<[^>]+>", "", s)
    for a, b in (("&rsquo;", "'"), ("&#8984;", "⌘"), ("&trade;", "™"), ("&amp;", "&"), ("&middot;", "·")):
        s = s.replace(a, b)
    return s


def page(ctx):
    fig = C.FIGMA
    cws = P.cws
    steps = "".join(f'<div class="step"><div class="n">Step {i}</div><h3>{h}</h3><p>{p}</p></div>'
                    for i, (h, p) in enumerate(STEPS, 1))
    opts = "".join(f"<div><b>{h}</b>{p}</div>" for h, p in OPTIONS)
    carries = "".join(f"<div><b>{h}</b>{p}</div>" for h, p in CARRIES)
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
    body = f"""  <div class="wrap"><p class="crumb"><a href="/">SVG to Slides</a> &rsaquo; Figma plugin</p></div>
  <section class="wrap phero">
    <div class="kick">Figma plugin</div>
    <h1>Figma to Google Slides&trade;, as shapes you can edit.</h1>
    <p class="lede">Select a logo, an icon or a whole frame in Figma and click Copy for Google Slides. Click a slide and press &#8984;V. Every vector lands as a native Slides shape you can recolour and resize.</p>
    <div class="ctas"><a class="btn btn-primary" href="{fig}" data-cta="figma-hero">Get the Figma plugin</a><a class="btn btn-ghost" href="#how">How it works</a></div>
    <p class="free">Free. No account. Nothing leaves your computer.</p>
    {_demo()}
    <p class="democap">The plugin panel and the pasted shapes. Illustration.</p>
  </section>
  <div class="wrap"><hr class="rule" style="margin-top:56px"></div>
  <section class="wrap steps" id="how"><h2>How it works</h2><div class="steprow">{steps}</div></section>
  <div class="wrap"><hr class="rule"></div>
  <section class="wrap sec"><h2>Options in the panel</h2><div class="facts4">{opts}</div></section>
  <div class="wrap"><hr class="rule"></div>
  <section class="wrap sec"><h2>What comes across</h2><div class="facts4">{carries}</div></section>
  <div class="wrap"><hr class="rule"></div>
  <section class="wrap sec"><h2>Your files stay in Figma</h2><p class="priv">The plugin has no network access: Figma blocks it from making any request. The conversion runs in the plugin panel, the result goes to your clipboard, and nothing is stored.</p>
    <div class="xsell"><span><b>Edit them in Slides.</b> The free Chrome extension adds point editing, combine, masks and layers to Google Slides.</span><a class="btn btn-primary" href="{cws('figma', 'xsell')}" data-cta="xsell"><img src="/static/chrome-glyph.svg" alt="">Add to Chrome</a></div>
  </section>
  <div class="wrap"><hr class="rule"></div>
  <section class="wrap sec"><h2>Questions</h2><div class="faq">{faq}</div>
    <p class="secnote" style="text-align:center">Have the Chrome extension? You can also <a href="/guides/figma-to-google-slides">Copy as SVG in Figma and paste</a>. No Figma file? <a href="/icons">500,000+ free icons</a> paste into Slides the same way.</p></section>
  <div class="wrap"><hr class="rule"></div>
  <section class="wrap close">
    <h2>Copy your next frame into Slides.</h2>
    <div class="ctas"><a class="btn btn-primary" href="{fig}" data-cta="figma-close">Get the Figma plugin</a><a class="btn btn-ghost" href="/icons">Browse free icons</a></div>
  </section>"""
    app = {"@context": "https://schema.org", "@type": "SoftwareApplication", "@id": C.SITE + PATH + "#plugin",
           "name": "SVG to Slides for Figma", "url": C.SITE + PATH,
           "applicationCategory": "DesignApplication", "operatingSystem": "Figma",
           "description": "Free Figma plugin that copies selected layers into Google Slides as native, editable shapes.",
           "downloadUrl": fig, "installUrl": fig, "sameAs": [fig],
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
           "image": C.SITE + "/static/figma-og.png",
           "author": {"@type": "Person", "name": "Joe Gelman"}, "publisher": {"@id": C.SITE + "/#org"}}
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": _plain(q),
                              "acceptedAnswer": {"@type": "Answer", "text": _plain(a)}} for q, a in FAQ]}
    ld = [app, faq_ld, ctx["crumbs"]([("Figma plugin", PATH)])]
    doc = P.shell(title=TITLE, desc=DESC, path=PATH, body=body, md=PATH + ".md",
                  extra_css=P.CONVERT_CSS + CSS + ctx["extra_css"], campaign="figma",
                  ld_block=ctx["ld_block"](ld), og_image=C.SITE + "/static/figma-og.png", **ctx["common"])

    md = ["# Figma to Google Slides, as shapes you can edit", "",
          "SVG to Slides for Figma is a free Figma plugin. Select a logo, an icon or a whole frame in Figma and click "
          "Copy for Google Slides. Click a slide and press Cmd+V (Ctrl+V on Windows). Every vector lands as a native "
          "Slides shape you can recolour and resize.", "", f"Get it (Figma Community): {fig}", "", "## How it works"]
    md += [f"{i}. {_plain(h)} {_plain(p)}" for i, (h, p) in enumerate(STEPS, 1)]
    md += ["", "## Options in the panel"] + [f"- {h}: {_plain(p)}" for h, p in OPTIONS]
    md += ["", "## What comes across"] + [f"- {h}: {_plain(p)}" for h, p in CARRIES]
    md += ["", "## Privacy", "The plugin has no network access: Figma blocks it from making any request. The conversion "
           "runs in the plugin panel, the result goes to your clipboard, and nothing is stored.", "",
           "## Questions"] + [f"### {_plain(q)}\n{_plain(a)}\n" for q, a in FAQ]
    md += ["## Related",
           f"- With the Chrome extension, Copy as SVG in Figma and paste: {C.SITE}/guides/figma-to-google-slides.md",
           f"- Chrome extension (point editing, combine, masks and layers in Google Slides): {C.CWS}",
           f"- Free icon library that pastes into Slides the same way: {C.SITE}/icons.md", ""]
    return doc, "\n".join(md)
