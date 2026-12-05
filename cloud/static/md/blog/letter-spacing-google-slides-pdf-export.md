# Letter spacing survives the PDF. Kerning does too.

*Nov 14, 2026 · svgslid.es blog*

PDF export is where type usually goes wrong, so we checked. We set tracking on 10 Google Fonts at six sizes, exported to PDF and measured every letter.

## TL;DR
- You can send tracked text as a PDF. Letter spacing carries over exactly: +3 is +3.00 pt per letter and −1.5 is −1.50, in every font and size we tried.
- Kerning is kept. Tight pairs like AV and To move by the same amount as every other pair.
- The editor and the PDF line up within a pixel, line breaks included.
- Watch three things: the unit is points (not relative to size), any spacing turns ligatures off, and Open Sans has no kerning at all.

The safe assumption about any new type control is that it breaks on export. Most decks leave as PDFs, and a PDF is a second renderer with its own rules. So the first question after our letter spacing post (https://svgslid.es/blog/letter-spacing-google-slides) was the right one: does it hold up?
Three things could go wrong, and each would show up differently:

- **The spacing is rescaled.** +3 in the editor becomes something else in the PDF.
- **Kerning is dropped.** Some renderers stop kerning once letters get extra space, so pairs like AV and To open up more than the rest.
- **Lines rewrap.** A small difference in width moves a line break, and the PDF no longer matches the slide you checked.

We tested all three. None of them happened.

## The PDF matches the editor

Left is the Slides editor. Right is the PDF from the same deck. Same spacing, same line breaks, same letters in the same places.

[Figure: Roboto, letter spacing +3. Editor left, PDF right.]

## How we tested

- **10 fonts** that Slides offers from Google Fonts. Sans: Roboto, Inter, Open Sans, Montserrat, Lato. Serif: Playfair Display, Merriweather, Lora, EB Garamond, Libre Baskerville.
- **6 sizes** on every slide: 64, 36, 24, 14, 11 and 8 pt, from headline to footnote.
- **The hard pairs:** AV, WA, LT, LY, Te, To, Tw, Yo, P., F, and friends, plus ff and fi.
- **Three versions** of each slide: letter spacing 0, +3 and −1.5.

Then we exported the deck to PDF and read the position of every letter out of the file. The 0 slide is the baseline. Anything that moved, we can see.

[Figure: All ten fonts at +3, cropped from the PDF.]

The test PDF is here (https://svgslid.es/static/blog/files/letter-spacing-pdf-test.pdf) if you want to check our numbers.

## Tracking carries over exactly

Every letter in the +3 slides sits 3 pt further along than the one before it, compared with the 0 slide. Every letter at −1.5 sits 1.5 pt closer. That held for all ten fonts and all six sizes.

[Figure: Measured in the PDF. The spread is ±0.06 pt, which is rounding.]

## Kerning is kept under the tracking

This was the real worry. Some renderers drop kerning once letters get extra space. Slides doesn’t. Roboto pulls A and V 2.69 pt closer at 64 pt. With +3 applied, that pair moves by the same 3 pt as every other pair, so the kern is still there underneath.

[Figure: The A-to-V distance grows by the tracking amount and nothing else.]

If kerning had been lost, AV would have jumped by more than 3 pt. It didn’t, in any font.

## Line breaks don’t move

We laid a screenshot of the editor over a render of the PDF. Grey means both put ink in the same place.

[Figure: Editor in red, PDF in cyan. Almost all grey.]

Line breaks match too. At +3, the 11 pt line got too long for its box and wrapped. It wrapped after the same word in both.

## Three things that do change

**1. The unit is points, not a share of the font size.** The dialog shows no unit. It’s points. So +3 is barely visible on a 64 pt headline and very loose on 8 pt type. Pick the value per text style, not once for the whole deck.

[Figure: Same setting, very different results.]

**2. Any spacing turns ligatures off.** At 0, fonts like Libre Baskerville join ff and fi into single glyphs. At +3 or −1.5 they come apart. Opened up, that reads fine. Pulled in, the f’s can crowd each other.

[Figure: 0 keeps the ligatures. +3 and −1.5 drop them.]

**3. If a font looks badly kerned, it might be Open Sans.** Open Sans showed zero kerning everywhere, at every setting, in the editor and the PDF. That’s the font, not Slides: Open Sans (https://fonts.google.com/specimen/Open+Sans) as served by Google Fonts has no kerning data. AV and To look loose in it no matter what you set.

[Figure: Roboto kerns AV. Open Sans doesn’t.]

## What we have tested

- **Tested, Nov 2026:** PDF export from Slides, 10 Google Fonts, six sizes, letter spacing 0, +3 and −1.5, regular weight. Every letter position read from the PDF file. The test PDF (https://svgslid.es/static/blog/files/letter-spacing-pdf-test.pdf) is public.
- **Not tested:** PowerPoint export, bold and italic weights, and Docs, which doesn’t have the control yet.

## Rules of thumb

- **Send tracked decks as PDFs without worry.** The spacing, the kerning and the line breaks all hold.
- **Set spacing per text style.** The unit is points, so one value doesn’t suit both a headline and a footnote.
- **Pick a font that kerns for A, V, W and T headlines.** Swap Open Sans for Inter or Roboto.
