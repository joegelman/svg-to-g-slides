#!/usr/bin/env python3
"""Builds deck/data/fonts.json: every Google Fonts family with its category, weights and metrics,
plus metrics for common system fonts that sites name (Arial, Helvetica, Georgia, Segoe UI...).

Sources (both MIT, from npm):
  @capsizecss/metrics   measured metrics per font (cap height, x-height, average width, ascent...)
  google-font-metadata  the Google Fonts catalog (families, categories, weights, styles)

    cd $(mktemp -d) && npm pack @capsizecss/metrics google-font-metadata && for f in *.tgz; do mkdir ${f%.tgz}; tar xzf $f -C ${f%.tgz}; done
    node -e "process.stdout.write(JSON.stringify(require('./capsizecss-metrics-*/package/dist/entireMetricsCollection.cjs').entireMetricsCollection))" > capsize.json
    python3 deck/data/build_fonts.py capsize.json google-font-metadata-*/package/data/api-response.json
"""
import json, sys
from pathlib import Path

cap = json.load(open(sys.argv[1]))
api = json.load(open(sys.argv[2]))


def metrics(m):
    u = m["unitsPerEm"]
    out = {}
    for key, src in (("xh", "xHeight"), ("ch", "capHeight"), ("w", "xWidthAvg"), ("asc", "ascent"), ("desc", "descent")):
        if m.get(src) is not None:
            out[key] = round(abs(m[src]) / u, 4)
    return out


by_family = {}
for m in cap.values():
    by_family.setdefault(m["familyName"].lower(), m)

google, system = [], []
for f in api:
    m = by_family.get(f["family"].lower())
    weights = sorted({int(v.replace("italic", "") or 400) if v not in ("regular", "italic") else 400 for v in f["variants"]})
    italic = any("italic" in v for v in f["variants"])
    row = {"family": f["family"], "cat": f["category"], "weights": weights, "italic": italic}
    if m:
        row.update(metrics(m))
    google.append(row)
gnames = {g["family"].lower() for g in google}
for fam, m in sorted(by_family.items()):
    if fam not in gnames:
        system.append({"family": m["familyName"], "cat": m["category"], **metrics(m)})

out = Path(__file__).with_name("fonts.json")
out.write_text(json.dumps({"google": google, "system": system}, separators=(",", ":")))
print(f"{len(google)} Google families ({sum('w' in g and 'xh' in g for g in google)} with full metrics), {len(system)} system fonts -> {out} ({out.stat().st_size // 1024} KB)")
