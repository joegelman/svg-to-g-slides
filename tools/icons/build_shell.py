"""Make cloud/static/_icons/shell.html: the site's head, nav and footer around {{MAIN}}, taken from a
generated guide page so the icon pages match the rest of the site. Rerun after the site chrome changes.

    python3 tools/icons/build_shell.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'cloud/static/guides/combine-shapes-google-slides.html'
OUT = ROOT / 'cloud/static/_icons/shell.html'

h = SRC.read_text()
head, body = h.split('</head>', 1)
# Page-specific head tags become placeholders.
head = re.sub(r'\s*<link rel="canonical"[^>]*>', '\n  <link rel="canonical" href="{{CANONICAL}}">', head)
head = re.sub(r'\s*<link rel="alternate" type="text/markdown"[^>]*>', '', head)
head = re.sub(r'<title>.*?</title>', '<title>{{TITLE}}</title>', head, flags=re.S)
head = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="{{DESC}}">\n  <meta name="robots" content="{{ROBOTS}}">', head)
head = re.sub(r'<meta (property|name)="(og|twitter):(title|description)" content="[^"]*">',
              lambda m: f'<meta {m[1]}="{m[2]}:{m[3]}" content="{{{{{"TITLE" if m[3] == "title" else "DESC"}}}}}">', head)
head = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="{{CANONICAL}}">', head)
head = re.sub(r'<meta property="og:type" content="[^"]*">', '<meta property="og:type" content="website">', head)
head = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
head += '  {{JSONLD}}\n  <link rel="stylesheet" href="/static/icons/icons.css">\n'
# Body: keep the nav and the footer, drop the guide.
nav_end = body.index('</nav>') + len('</nav>')
nav_end = body.index('</div>', nav_end) + len('</div>')
foot = body.index('<!-- sitefoot:start -->')
nav = re.sub(r'utm_campaign=[a-z0-9-]+', 'utm_campaign=icons', body[:nav_end])
if 'href="/icons"' not in nav:
    nav = nav.replace('<a class="txt" href="/guides">Guides</a>', '<a class="txt" href="/icons">Icons</a><a class="txt" href="/guides">Guides</a>')
tail = body[foot:].replace('</body>', '  <script src="/static/icons/icons.js" defer></script>\n</body>')
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(head + '</head>' + nav + '\n<main id="icons-main">\n{{MAIN}}\n</main>\n' + tail)
print(OUT, len(OUT.read_text()))
