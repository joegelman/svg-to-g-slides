# FIX: A line icon inserts nothing

Article ID: Q100104. Last reviewed: December 10, 2026.

Applies to: SVG to Slides Chrome extension, versions 1.0.0 through 1.3.0; SVG to Slides Workspace Add-on for Google Slides.

Extension versions before 1.3.1 did not convert icons that set their stroke once on the root svg element, often as stroke="currentColor". Update the extension to 1.3.1 or later, which turns those strokes into filled outline shapes, or convert the icons with the Web Uploader.

## Symptoms

You drop a line icon and click to place it. Nothing lands on the slide. Icon sets drawn with strokes, in the style of Lucide and Feather, are the usual case.

## Cause

These icons do not put a stroke on each path. They set it once on the root `<svg>` element, often as `stroke="currentColor"`. Extension versions before 1.3.1 did not pick up a stroke set there and did not resolve `currentColor`, so they found nothing to draw.

Strokes written on the elements themselves, with a stated colour, always converted. They land as filled outline shapes.

## Resolution

Use any of these methods.

- Update the extension to version 1.3.1 or later. Chrome does this on its own. To check, see [HOWTO: Find which version of the extension is installed](https://svgslid.es/docs/kb/which-version.md). Then insert the icon again: its strokes land as filled outline shapes.
- Convert the icons with the [Web Uploader](https://svgslid.es/docs/web-uploader.md). It converts strokes set on the whole SVG into filled outline shapes. A `currentColor` stroke comes out black, and you can recolour it in Slides.
- In your design tool, outline the strokes, then export again.

## Status

Fixed in version 1.3.1 of the Chrome extension. The add-on runs the earlier converter; if an icon inserts nothing there, use the extension or the Web Uploader. Test files 04 and 17 on the [Specs page](https://svgslid.es/specs#compatibility) cover it.

## See also

- [SVG feature support](https://svgslid.es/docs/svg-compatibility.md)
- [Web Uploader](https://svgslid.es/docs/web-uploader.md)
- [How conversion works](https://svgslid.es/docs/how-conversion-works.md#stages)
- [Guide: SVG logos and icons in Slides themes](https://svgslid.es/guides/svg-logos-icons-google-slides)

Source: https://svgslid.es/docs/kb/line-icon-inserts-nothing (SVG to Slides Documentation, Knowledge Base). Last reviewed December 10, 2026.
