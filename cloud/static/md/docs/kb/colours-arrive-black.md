# PRB: Shapes arrive black

Article ID: Q100105. Last reviewed: December 10, 2026.

Applies to: SVG to Slides Chrome extension, versions 1.0.0 through 1.4.0; SVG to Slides Workspace Add-on for Google Slides; SVG to Slides Web Uploader.

Pattern fills arrive black in every product. Colours set by CSS classes in a style block, or written as hsl(), arrive black in the Web Uploader and in extension versions before 1.3.1; extension 1.3.1 and later read them. Export with colours written on each element, or recolour the shapes in Slides.

## Symptoms

The shapes land with the right outlines but filled black.

## Cause

| In the SVG | Chrome extension 1.3.1 and later | Web Uploader, and extension versions before 1.3.1 |
|---|---|---|
| Colours set by CSS classes in a `<style>` block, as some Illustrator exports write them | Colours kept. | Shapes kept, colours black. |
| Colours written as `hsl()` | Exact. | Black. `rgb()`, named colours and short hex values are exact. |
| A pattern fill | Shape kept, filled black. | Shape kept, filled black. |

## Resolution

- In your design tool's SVG export settings, choose the option that writes each colour on its own element instead of in a style sheet. It is often called presentation attributes.
- Or select the shapes in Slides and set their colours with the fill picker. Each path is its own shape.

## Status

Pattern fills are a known limit in all three products. Colours from CSS classes and `hsl()` were fixed in version 1.3.1 of the Chrome extension.

## See also

- [SVG feature support](https://svgslid.es/docs/svg-compatibility.md#partly)
- [Quick start](https://svgslid.es/docs/quick-start.md#next)
- [Guide: Recolor SVGs in Google Slides](https://svgslid.es/guides/recolor-svg-in-google-slides)

Source: https://svgslid.es/docs/kb/colours-arrive-black (SVG to Slides Documentation, Knowledge Base). Last reviewed December 10, 2026.
