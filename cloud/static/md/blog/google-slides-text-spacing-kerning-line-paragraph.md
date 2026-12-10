# Google Slides has four kinds of text spacing. You can set three of them.

*Dec 10, 2026 · svgslid.es blog*

Letter spacing, line spacing and paragraph spacing each have a control in Slides. Kerning doesn’t: the font sets it. Here’s where each control lives, what unit it takes, and how to translate a brand guide into it.

## TL;DR
- Letter spacing, or tracking, is on the toolbar and under Format › Text › Letter spacing, in points. The presets are 6, 3, 0 and −1.5.
- Kerning has no control. The font sets it, and in our tests Slides kept it in PDF exports.
- Line spacing is a multiple of single spacing. The presets are Single, 1.15, 1.5 and Double, and custom values can go below 1.
- Paragraph spacing is set before and after a paragraph, in points, in the Custom spacing dialog.
- Brand guides give tracking in thousandths of an em. Multiply by the font size and divide by 1,000 to get points.

A brand guide’s type page usually reads like a spec: headline tracking −20, body leading 1.2, 12 pt after each paragraph. Setting that in Google Slides means finding four separate controls, and finding out that one of them doesn’t exist.
The last of the three that do exist arrived in autumn 2026, when Slides gained letter spacing (https://svgslid.es/blog/letter-spacing-google-slides). So, as of December 2026, here’s where each kind of spacing lives and what unit it takes.

## The four kinds

| Spacing | Also called | In Slides | Unit |
|---|---|---|---|
| Letter spacing | Tracking | Toolbar, or **Format › Text › Letter spacing** | Points |
| Kerning | Pair kerning | No control; the font sets it | — |
| Line spacing | Leading | **Line & paragraph spacing** button, or the Format menu | A multiple of single spacing |
| Paragraph spacing | Space before, space after | **Custom spacing** dialog | Points |

The terms are worth keeping straight, because brand guides and tools use them loosely. *Tracking* adds the same space after every letter in a selection. *Kerning* adjusts the gap between one particular pair of letters, like *AV*, and comes from the font. *Leading* is the distance between lines. And *paragraph spacing* adds space before or after a whole paragraph, on top of the leading.

## Letter spacing

Select some text, or click the edge of a text box to select all of it. Then use the letter spacing button on the toolbar, or **Format › Text › Letter spacing**. The presets are 6, 3, 0 and −1.5, and **Custom spacing** takes any value, decimals and negatives included.
The unit is points, and that has a consequence. A fixed amount of space is a bigger share of a small letter than of a large one, so +3 on 10 pt text is far more visible than +3 on 60 pt. Brand guides usually give tracking in thousandths of an em, which scales with the type. To convert, multiply the value by the font size and divide by 1,000. Tracking of −20 on a 40 pt headline is −0.8 pt, and +50 on 12 pt capitals is +0.6 pt.
Use it on capitals and large headlines. Body text should stay at 0, because fonts are already spaced for reading sizes. Our letter spacing post (https://svgslid.es/blog/letter-spacing-google-slides) goes into where it helps.

## Kerning

There’s no kerning control in Slides, and for most work that’s fine. Kerning is built into the font, so pairs like *To* and *AV* sit closer than the rest without you doing anything.
Two things came out of our PDF export test (https://svgslid.es/blog/letter-spacing-google-slides-pdf-export) of 10 Google Fonts. Slides kept each font’s kerning in the exported PDF, even with letter spacing applied: tight pairs moved by the same amount as every other pair. And not every font has kerning to keep. Open Sans, in our test, had none.
If one pair looks wrong in a large headline, the only fix is letter spacing on that pair alone. Because the space is added after each letter, select the first letter of the pair and give it a small negative value.

## Line spacing

Line spacing is set with the **Line & paragraph spacing** button on the toolbar, or from the Format menu. The presets are Single, 1.15, 1.5 and Double, and **Custom spacing** takes any multiple. Since September 2019 (https://workspaceupdates.googleblog.com/2019/09/line-spacing-docs-slides.html), that multiple can be less than 1, a change Google made for teams matching brand guidelines.
The catch is the unit. Slides measures line spacing as a multiple of a font’s single spacing, while a brand guide may give leading as a ratio of the font size, or in points. Those aren’t the same thing, because each font sets its own single spacing. So treat the guide’s number as a starting point: set a custom value close to it, then compare the result with a reference layout.

## Paragraph spacing

The same menu has quick options to add space before or after a paragraph, and the **Custom spacing** dialog takes exact values. Under **Paragraph spacing**, set **Before** and **After** in points.
Use paragraph spacing, not empty lines, to separate paragraphs. An empty line is a full line at the current size, so the gap changes whenever the size does, and it can end up at the top of a column when text is edited. Space after is a fixed amount that stays with its paragraph.

## Autofit, the hidden spacing control

One more setting changes how spacing looks without touching it. *Autofit* decides what happens when text outgrows its box, and Slides has three settings: **Do not autofit**; **Shrink text on overflow**, the default for theme placeholders; and **Resize shape to fit text**, the default for text boxes. You’ll find them under **Format › Format options › Text fitting**, or by right-clicking the box.
Shrink on overflow is the one to watch. It makes the text smaller to fit, so a headline you tracked at −0.8 pt for 40 pt type may be drawn smaller than 40 pt, where the same tracking is relatively tighter. For type you’ve tuned, set the box to **Do not autofit** and size it yourself.

## From brand guide to Slides

Putting it together, a typical type spec translates like this:

| The brand guide says | Set in Slides |
|---|---|
| Tracking −20, in thousandths of an em | Letter spacing of −20 × the font size ÷ 1,000, in points |
| Kerning: metric | Nothing to set. Slides uses the font’s kerning |
| Leading 1.2 | Custom line spacing near 1.2, checked against a reference layout |
| 12 pt after each paragraph | **Custom spacing**, After: 12 |

## What we have tested

Letter spacing and kerning come from our own tests: the controls on November 7, 2026, and PDF export on November 14, 2026, across 10 Google Fonts at six sizes. Line spacing, paragraph spacing and autofit come from Google’s announcements and help pages and from Slidesgo’s guide to the spacing dialog. We haven’t tested how line and paragraph spacing export to PDF.

## Rules of thumb

Spacing holds up when each control does only its own job:

- **Convert tracking for each size.** A guide’s −20 is a different number of points at every size.
- **Separate paragraphs with space after.** Empty lines change with the text.
- **Turn off autofit on tuned type.** Shrinking the text undoes the spacing you set.

## Questions

### How do I change letter spacing in Google Slides?

Select the text, then click the letter spacing button on the toolbar, or choose Format › Text › Letter spacing. Pick 6, 3, 0 or −1.5, or choose Custom spacing and type any value in points.

### Can you adjust kerning in Google Slides?

No. Slides has no kerning control; it uses the kerning built into the font. To close one pair, select its first letter and apply a small negative letter spacing.

### How do I make line spacing smaller than 1 in Google Slides?

Open the Line & paragraph spacing menu, choose Custom spacing, and type a value below 1, such as 0.9. Slides has allowed values below 1 since 2019.

### How do I add space after a paragraph in Google Slides?

Open the Line & paragraph spacing menu and choose to add space after the paragraph, or choose Custom spacing and set After, in points, under Paragraph spacing.
We make SVG to Slides, which is named in this post. Google Slides, Google Drawings, Google Drive, Google Workspace and Gemini are trademarks of Google LLC. PowerPoint and Microsoft 365 are trademarks of the Microsoft group of companies.
