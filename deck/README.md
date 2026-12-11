# deck

The Claude-to-Slides deck pipeline (plan: project doc `claude/deck-pipeline.md`): themes, then decks built from content.

| Module | Job |
|---|---|
| `theme.py` | The theme format; `complete()` fills any gaps by rule and records where each value came from; `to_scheme()` maps it to a Slides / PowerPoint color scheme; `summary()` for chat. |
| `infer.py` | Website → theme: reads the stylesheets, computes the styles of body, headings, body copy, links, the main button, header and footer, weights colors by the job they do, measures heading sizes, finds the logo and icon set. |
| `fonts.py` | Any font name or CSS stack → a font Google Slides has: same family, metric-compatible stand-in, look-alike, or nearest by measurement (x-height, cap height, average width), also from the site's own font file. |
| `css.py` | A small CSS engine: cascade, specificity, inheritance, custom properties, media queries at a 1440 px desktop, lengths with calc/clamp/min/max. |
| `color.py` | Every CSS color syntax → hex, OKLCH, WCAG contrast. |
| `web.py` | Fetching with public-address checks on every redirect. |
| `build.py` | Deck spec + theme → .pptx and a report: layout per slide, one title size for the deck, variation (image sides alternate, card arrangements don't repeat), warnings with character budgets, notes when text had to go small. |
| `layouts.py` | 14 layouts: cover, section, statement, bullets, two_column, text_image, stats, cards, process, comparison, quote, agenda, chart, closing. Each fits its text with the real fonts and tries other arrangements before it reports a budget. |
| `fit.py` | Wrapping and fitting with glyph widths; matches Google Slides' line breaks and line height (checked against a Slides PDF export). |
| `fontfiles.py` | Google Fonts files from the Fontsource packages on the npm registry (cached); a scaled stand-in for fonts Slides has that Google Fonts doesn't (Verdana, Georgia). |
| `pptx_out.py` | The file: theme (colors, fonts, name, no shadow effects), master text styles, six layouts with full placeholder geometry, theme-linked fills (dk1/lt1/dk2/lt2/accents; never tx2/bg2), icons through the converter with their color linked to the theme. |
| `data/fonts.json` | 1,908 Google Fonts families (category, weights, metrics) and 78 other fonts sites name. Rebuilt by `data/build_fonts.py` from @capsizecss/metrics and google-font-metadata (both MIT). |

On the MCP server: `infer_theme` (URL and/or hints → theme), `match_font`, and `build_deck` (slides + theme → a deck link, like `make_slides_file`).

```sh
python3 deck/test/test_infer.py                 # 5 fixture sites: Tailwind v4, shadcn/Next.js, dark, own font file, inline styles
python3 deck/test/test_build.py [--render dir]  # fitting vs Slides, the probe's file rules, every layout, overflow, dark theme
```

Not yet: themes detected from an existing deck, the theme preview in chat, the review loop on Slides' own render, imagery.
