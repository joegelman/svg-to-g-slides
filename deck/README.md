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
| `canonical.py` | The presentation-reasoning skill's deck object in the flow: schema and reference checks, the gates a machine can check (G1–G9 structure and evidence checks, G11 from fitting, G12), and the adapter from canonical slides (roles, components, exhibits) to these layouts. What the renderer can't show faithfully is reported as a deviation by component id, never dropped. |
| `skill/presentation-reasoning/` | The skill itself (SKILL.md, REFERENCE.md, deck.schema.json), served by the MCP server as a tool, a prompt and resources. |
| `build.py` | Deck spec + theme → .pptx and a report: layout per slide, one title size for the deck, variation (image sides alternate, card arrangements don't repeat), warnings with character budgets, notes when text had to go small. |
| `layouts.py` | 14 layouts: cover, section, statement, bullets, two_column, text_image, stats, cards, process, comparison, quote, agenda, chart, closing. Each fits its text with the real fonts and tries other arrangements before it reports a budget. |
| `fit.py` | Wrapping and fitting with glyph widths; matches Google Slides' line breaks and line height (checked against a Slides PDF export). |
| `fontfiles.py` | Google Fonts files from the Fontsource packages on the npm registry (cached); a scaled stand-in for fonts Slides has that Google Fonts doesn't (Verdana, Georgia). |
| `pptx_out.py` | The file: theme (colors, fonts, name, no shadow effects), master text styles, six layouts with full placeholder geometry, theme-linked fills (dk1/lt1/dk2/lt2/accents; never tx2/bg2), icons through the converter with their color linked to the theme. |
| `data/fonts.json` | 1,908 Google Fonts families (category, weights, metrics) and 78 other fonts sites name. Rebuilt by `data/build_fonts.py` from @capsizecss/metrics and google-font-metadata (both MIT). |

On the MCP server, the flow is:

1. `infer_theme`: the user's site (or hints) → theme; show it to the user.
2. `get_presentation_skill` (also the `presentation-reasoning` prompt and `skill://presentation-reasoning/…` resources): Claude reasons the material into an argument and a deck object.
3. `check_deck`: schema, references, structural and evidence gates, headline-only test input, and a dry-run fit with the theme. No file.
4. `build_deck` with `deck` (or simple `slides`) and the theme: a deck link plus the skill's validation object (`render_status: rendered_unverified` until someone reads the deck back from Slides).

`match_font` resolves a single font.

```sh
python3 deck/test/test_infer.py                 # 5 fixture sites: Tailwind v4, shadcn/Next.js, dark, own font file, inline styles
python3 deck/test/test_build.py [--render dir]  # fitting vs Slides, the probe's file rules, every layout, overflow, dark theme
python3 deck/test/test_canonical.py             # deck object: schema, references, gates, adapter, validation after a build
```

Not yet: themes detected from an existing deck, the theme preview in chat, the review loop on Slides' own render, imagery.
