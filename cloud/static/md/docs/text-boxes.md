# Text boxes that fit their words

Applies to: SVG to Slides Chrome extension, version 1.4.3 and later.

Availability: Version 1.4.3 is not in the Chrome Web Store yet. The store installs version 1.4.2. See [what each version has](https://svgslid.es/docs/release-notes.md#matrix).

**New text box** (Option+Shift+T) makes a box that grows sideways with its words, the way Figma does. One toolbar button opens a bar with size, line height, letter spacing, padding, alignment, case and the resizing modes.

**To make a text box**

1. Press Option+Shift+T, or click **New text box** on the toolbar.
2. Click on the slide for a box that hugs its words, or drag to draw a box of a fixed size.
3. Type. The outline follows the words. Click off, or press Esc, when you are done; the box fits its text.

A new box left empty is removed when you press Esc or click off.

## Resizing modes

| Mode | What the box does |
|---|---|
| Auto width | Grows sideways with its words. Lines break only where you press Enter. |
| Auto height | Keeps its width, wraps, and grows down. |
| Fixed size | Stays the size you set. |
| Shrink text on overflow | Slides' own mode, the default for titles. |

Option+Shift+R switches between auto width, auto height and fixed size. Dragging a side handle of an auto width box makes it auto height. Double-clicking a side handle fits the width to the text; double-clicking the top or bottom handle sets auto height.

## The text bar

With a text box selected, the text button on the toolbar shows the box's resizing mode. Click it to open a bar under the box:

| Control | Sets |
|---|---|
| Font size | Points. |
| Line height | A multiple of the font size. |
| Letter spacing | Points. |
| Padding | Inches, all sides. 0 removes it. |
| Alignment | Left, center, right, justified; and top, middle, bottom. |
| Aa | UPPERCASE, lowercase, Title Case. |
| Resizing | The modes above. |

Type a value and press Enter, or drag a field's icon sideways (Shift for bigger steps). An auto width box refits after each change.

## Keys

| To do this | Press |
|---|---|
| New text box | Option+Shift+T |
| Switch resizing mode | Option+Shift+R |
| Step through left, center, right, justified | Option+Shift+A |
| Step through top, middle, bottom | Option+Shift+B |
| Align left, center, right, justified | Shift+Command+L, Shift+Command+E, Shift+Command+R, Shift+Command+J (Slides' own) |

## Undo

A new text box, its typing and its fit undo in one press of Command+Z. So does a change from the text bar with the refit after it. See [Undo and redo](https://svgslid.es/docs/undo-redo.md).

## Limits

- Slides snaps handle drags to guides, so a fitted box can end a few pixels wider than its text, never narrower.
- A corner drag on an auto width box makes it auto height. Slides always refits the height of a box set to grow.
- Line height, letter spacing, vertical alignment and case go through Slides' Format menu, which the extension reads in English only. In other languages it says so.
- Which boxes are auto width is remembered on this computer.

## See also

- [The toolbar](https://svgslid.es/docs/toolbar.md)
- [Undo and redo](https://svgslid.es/docs/undo-redo.md)
- [Find a tool](https://svgslid.es/docs/command-palette.md)

Source: https://svgslid.es/docs/text-boxes (SVG to Slides Documentation, User's Guide). Last reviewed December 19, 2026.
