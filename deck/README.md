# deck

The theme half of the Claude-to-Slides deck pipeline (plan: project doc `claude/deck-pipeline.md`).

| Module | Job |
|---|---|
| `theme.py` | The theme format; `complete()` fills any gaps by rule and records where each value came from; `to_scheme()` maps it to a Slides / PowerPoint color scheme; `summary()` for chat. |
| `infer.py` | Website → theme: reads the stylesheets, computes the styles of body, headings, body copy, links, the main button, header and footer, weights colors by the job they do, measures heading sizes, finds the logo and icon set. |
| `fonts.py` | Any font name or CSS stack → a font Google Slides has: same family, metric-compatible stand-in, look-alike, or nearest by measurement (x-height, cap height, average width), also from the site's own font file. |
| `css.py` | A small CSS engine: cascade, specificity, inheritance, custom properties, media queries at a 1440 px desktop, lengths with calc/clamp/min/max. |
| `color.py` | Every CSS color syntax → hex, OKLCH, WCAG contrast. |
| `web.py` | Fetching with public-address checks on every redirect. |
| `data/fonts.json` | 1,908 Google Fonts families (category, weights, metrics) and 78 other fonts sites name. Rebuilt by `data/build_fonts.py` from @capsizecss/metrics and google-font-metadata (both MIT). |

On the MCP server: `infer_theme` (URL and/or hints → theme) and `match_font`.

```sh
python3 deck/test/test_infer.py      # 5 fixture sites: Tailwind v4, shadcn/Next.js, dark, own font file, inline styles
```

Not yet: themes detected from an existing deck, the theme preview in chat, the layout and fit engines.
