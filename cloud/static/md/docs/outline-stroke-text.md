# Turning strokes and text into shapes

Applies to: SVG to Slides Chrome extension, version 1.3.0 and later; The names Turn stroke into shape and Turn text into shapes: version 1.4.3. Earlier versions call them Outline stroke and Outline text..

Availability: Version 1.4.3 is not in the Chrome Web Store yet. The store installs version 1.4.2. See [what each version has](https://svgslid.es/docs/release-notes.md#matrix).

**Turn stroke into shape** makes lines and borders into filled shapes. **Turn text into shapes** makes text into shapes whose points you can edit. On the computer that did it, the same command turns the shapes back into text.

## Turn stroke into shape

**To turn a stroke into a shape**

1. Select a shape or line that has a stroke.
2. Press Option+Command+O, or click **Turn stroke into shape** on the toolbar.

The stroke becomes a filled shape in the stroke's color, as wide as the stroke was. A shape that had both a fill and a stroke becomes two shapes: the fill, and the outline that was its stroke. Use it when a border has to be reshaped, combined or used as a mask like any other shape.

## Turn text into shapes

**To turn text into shapes**

1. Select the text box or the shape that holds the text.
2. Press Option+Command+T, or click **Turn text into shapes** on the toolbar.

The text becomes filled shapes in the form of its letters. A shape that held the text stays as it was, without the text. The letter shapes can then be reshaped in [Edit Shape: points and curves](https://svgslid.es/docs/edit-shape.md), combined, or used as a mask.

## Turning shapes back into text

Select the letter shapes and press Option+Command+T again, or choose **Turn shapes back into text** in [Find a tool](https://svgslid.es/docs/command-palette.md). The original text returns as live text, at the place and size the outlines have now.

> **Important:** Shapes can be turned back into text only on the computer that made them. The extension keeps the original text on that computer. The presentation does not hold it.

## Fonts

To turn text into shapes the extension needs the font's letter shapes.

| Font | Where the letter shapes come from |
|---|---|
| A Google font | The extension downloads the font from Google Fonts. The request names the font family, weight and style. It carries nothing from your presentation. |
| A font installed on your computer | Chrome asks for permission to read your fonts. Allow it to continue. |
| A system font that cannot be downloaded | The extension uses a font with the same letter widths and shows a note naming it. |

If no source works, the extension reports that it could not get the font. See [PRB: Turn text into shapes reports that it could not get the font](https://svgslid.es/docs/kb/outline-text-font.md).

## Stroke position

**Stroke position, corners and ends** on the toolbar opens a row of buttons. The first three set whether a closed shape's stroke sits inside the outline, centered on it, or outside it. Slides always centers a stroke, so the extension moves the outline by half the stroke weight to get the other two.

The extension remembers the original outline on this computer, so **Center stroke** returns to it.

## Limits

- Gradients, pattern fills, transparency and shadows are not carried into the new shapes.
- Images, video and charts cannot be turned into shapes.
- The memory of the original text and of the stroke position is kept on the computer you used.

## See also

- [Color, gradients and stroke](https://svgslid.es/docs/fill-stroke.md)
- [Combining shapes](https://svgslid.es/docs/combine-shapes.md)
- [Masking an image](https://svgslid.es/docs/mask-image.md)
- [PRB: Turn text into shapes reports that it could not get the font](https://svgslid.es/docs/kb/outline-text-font.md)
- [Permissions and data](https://svgslid.es/docs/permissions-privacy.md#network)

Source: https://svgslid.es/docs/outline-stroke-text (SVG to Slides Documentation, User's Guide). Last reviewed December 13, 2026.
