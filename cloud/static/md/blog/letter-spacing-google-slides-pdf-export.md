# Letter spacing survives the PDF. Kerning does too.

*Nov 14, 2026 · svgslid.es blog*

PDF export is where type usually goes wrong, so we checked. We set tracking on 10 Google Fonts at six sizes, exported the deck to PDF and measured the position of every letter.

## TL;DR
- You can send tracked text as a PDF. Letter spacing carries over exactly: +3 is +3.00 pt per letter and −1.5 is −1.50, in every font and size we tried.
- Kerning is kept: tight pairs like AV and To move by the same amount as every other pair.
- The editor and the PDF line up within a pixel, line breaks included.
- Three things are worth knowing: the unit is points, not a share of the size; any spacing turns ligatures off; and Open Sans has no kerning at all.

The safe assumption about any new type control is that it breaks on export. Most decks leave as PDFs, and a PDF is a second renderer with its own rules. So the first question after our letter spacing post (https://svgslid.es/blog/letter-spacing-google-slides) was the right one: does it hold up?
It helps to be specific about what “breaks” would mean, because each kind of failure shows up differently:

- The spacing is rescaled, so +3 in the editor becomes something else in the PDF.
- Kerning is dropped. Some renderers stop kerning once letters get extra space, so pairs like AV and To open up more than the rest.
- Lines rewrap. A small difference in width moves a line break, and the PDF no longer matches the slide you checked.

We tested for all three. None of them happened.

## The short answer

On the left is the Slides editor, and on the right the PDF exported from the same deck. The spacing is the same, the line breaks are the same, and the letters sit in the same places.

[Figure: Roboto, letter spacing +3. Editor left, PDF right.]

## How we tested

A side-by-side only shows that nothing obvious changed, so we built a test that would catch small changes too. It used 10 fonts that Slides offers from Google Fonts: five sans, Roboto, Inter, Open Sans, Montserrat and Lato, and five serif, Playfair Display, Merriweather, Lora, EB Garamond and Libre Baskerville. Every slide set the text at 6 sizes, 64, 36, 24, 14, 11 and 8 pt, from headline down to footnote.
The text itself was chosen to be difficult. It included the pairs that kerning works hardest on, AV, WA, LT, LY, Te, To, Tw, Yo, P., F, and friends, plus ff and fi. Each slide then existed in three versions, at letter spacing 0, +3 and −1.5.
We exported the deck to PDF and read the position of every letter out of the file. The 0 slide is the baseline, which means anything that moved shows up as a difference against it.

[Figure: All ten fonts at +3, cropped from the PDF.]

The test PDF is here (https://svgslid.es/static/blog/files/letter-spacing-pdf-test.pdf) if you want to check our numbers.

## Tracking carries over exactly

Compared with the 0 slide, every letter on the +3 slides sits 3 pt further along than the one before it, and every letter at −1.5 sits 1.5 pt closer. That held for all ten fonts and all six sizes.

[Figure: Measured in the PDF. The spread is ±0.06 pt, which is rounding.]

## Kerning survives the tracking

Kerning was the real worry, since some renderers drop it once letters get extra space. Slides doesn’t. Consider AV in Roboto: at 64 pt, the font pulls the two letters 2.69 pt closer than their default spacing. With +3 applied, that pair moves by the same 3 pt as every other pair, which means the kern is still there underneath.

[Figure: The A-to-V distance grows by the tracking amount and nothing else.]

If kerning had been lost, AV would have jumped by more than 3 pt. It didn’t, in any font.

## Line breaks stay put

The third failure was the subtlest, so we checked it visually as well. We laid a screenshot of the editor over a render of the PDF, with the editor in red and the PDF in cyan. Wherever both put ink in the same place, the overlay is grey.

[Figure: Editor in red, PDF in cyan. Almost all grey.]

Line breaks match too. At +3, the 11 pt line got too long for its box and wrapped, and it wrapped after the same word in both.

## What does change

None of the three failures happened, but the test did turn up three behaviours worth knowing about.
The first is the unit. The dialog shows none, but the value is in points, not a share of the font size. So +3 is barely visible on a 64 pt headline and very loose on 8 pt type, which means the value should be chosen per text style rather than once for the whole deck.

[Figure: Same setting, very different results.]

The second is ligatures. At 0, fonts like Libre Baskerville join ff and fi into single glyphs, and at +3 or −1.5 they come apart. Opened up, that reads fine. Pulled in, the f’s can crowd each other.

[Figure: 0 keeps the ligatures. +3 and −1.5 drop them.]

The third is a font, not a feature. Open Sans showed zero kerning everywhere, at every setting, in both the editor and the PDF. That isn’t Slides: Open Sans (https://fonts.google.com/specimen/Open+Sans) as served by Google Fonts has no kerning data, so AV and To look loose in it no matter what you set. If a font looks badly kerned, check whether it’s Open Sans before blaming the export.

[Figure: Roboto kerns AV. Open Sans doesn’t.]

## What we have tested

In November 2026 we tested PDF export from Slides with 10 Google Fonts at six sizes and letter spacing 0, +3 and −1.5, in regular weight, reading every letter position from the PDF file. The test PDF (https://svgslid.es/static/blog/files/letter-spacing-pdf-test.pdf) is public. We haven’t tested PowerPoint export, bold and italic weights, or Docs, which doesn’t have the control yet.

## Rules of thumb

The export is faithful, so the decisions that matter are the ones you make in the editor:

- **Send tracked decks as PDFs without worry.** The spacing, the kerning and the line breaks all hold.
- **Set spacing per text style.** The unit is points, so one value doesn’t suit both a headline and a footnote.
- **Pick a font that kerns for A, V, W and T headlines.** Swap Open Sans for Inter or Roboto.
