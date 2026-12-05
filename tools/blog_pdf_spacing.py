"""Post: does Google Slides letter spacing survive a PDF export? Figures: tools/blog_pdf_images.py."""

OPEN_SANS = "https://fonts.google.com/specimen/Open+Sans"
HELP = "https://support.google.com/docs/answer/1663349"
PDF = "/static/blog/files/letter-spacing-pdf-test.pdf"

POST = {
    "slug": "letter-spacing-google-slides-pdf-export",
    "date": "2026-11-14",
    "date_h": "Nov 14, 2026",
    "read": "3 min read",
    "kicker": "Tested",
    "title": "Does Google Slides Letter Spacing Survive PDF Export? We Tested 10 Fonts",
    "h1": "Letter spacing survives the PDF. Kerning does too.",
    "dek": "PDF export is where type usually goes wrong, so we checked. We set tracking on 10 Google Fonts at six sizes, exported the deck to PDF and measured the position of every letter.",
    "desc": "We tested Google Slides letter spacing in PDF export across 10 Google Fonts and six sizes. Tracking and kerning both carry over exactly. Three things do change.",
    "hero": ("hero-pdf-spacing", "The same Roboto slide with letter spacing +3, shown in the Slides editor and in the exported PDF"),
    "og": "og-pdf-spacing.png",
    "related": ["letter-spacing-google-slides", "on-brand-charts-google-slides", "native-ui-mockups-google-slides"],
    "tldr": [
        "You can send tracked text as a PDF. Letter spacing carries over exactly: +3 is +3.00 pt per letter and &minus;1.5 is &minus;1.50, in every font and size we tried.",
        "Kerning is kept: tight pairs like <b>AV</b> and <b>To</b> move by the same amount as every other pair.",
        "The editor and the PDF line up within a pixel, line breaks included.",
        "Three things are worth knowing: the unit is points, not a share of the size; any spacing turns ligatures off; and Open Sans has no kerning at all.",
    ],
    "body": """
<p>The safe assumption about any new type control is that it breaks on export. Most decks leave as PDFs, and a PDF is a second renderer with its own rules. So the first question after <a href="/blog/letter-spacing-google-slides">our letter spacing post</a> was the right one: does it hold up?</p>
<p>It helps to be specific about what &ldquo;breaks&rdquo; would mean, because each kind of failure shows up differently:</p>
<ul>
<li>The spacing is rescaled, so +3 in the editor becomes something else in the PDF.</li>
<li>Kerning is dropped. Some renderers stop kerning once letters get extra space, so pairs like AV and To open up more than the rest.</li>
<li>Lines rewrap. A small difference in width moves a line break, and the PDF no longer matches the slide you checked.</li>
</ul>
<p>We tested for all three. None of them happened.</p>

<h2 id="answer">The short answer</h2>
<p>On the left is the Slides editor, and on the right the PDF exported from the same deck. The spacing is the same, the line breaks are the same, and the letters sit in the same places.</p>
{fig:pdf-editor-side-by-side|The Roboto +3 test slide in the Slides editor and in the exported PDF, side by side|Roboto, letter spacing +3. Editor left, PDF right.}

<h2 id="test">How we tested</h2>
<p>A side-by-side only shows that nothing obvious changed, so we built a test that would catch small changes too. It used 10 fonts that Slides offers from Google Fonts: five sans, Roboto, Inter, Open Sans, Montserrat and Lato, and five serif, Playfair Display, Merriweather, Lora, EB Garamond and Libre Baskerville. Every slide set the text at 6 sizes, 64, 36, 24, 14, 11 and 8 pt, from headline down to footnote.</p>
<p>The text itself was chosen to be difficult. It included the pairs that kerning works hardest on, AV, WA, LT, LY, Te, To, Tw, Yo, P., F, and friends, plus ff and fi. Each slide then existed in three versions, at letter spacing 0, +3 and &minus;1.5.</p>
<p>We exported the deck to PDF and read the position of every letter out of the file. The 0 slide is the baseline, which means anything that moved shows up as a difference against it.</p>
{fig:pdf-ten-fonts|WAVY AVATAR set in ten Google Fonts at letter spacing +3, as rendered in the PDF|All ten fonts at +3, cropped from the PDF.}
<p>The test PDF is <a href="/static/blog/files/letter-spacing-pdf-test.pdf">here</a> if you want to check our numbers.</p>

<h2 id="tracking">Tracking carries over exactly</h2>
<p>Compared with the 0 slide, every letter on the +3 slides sits 3 pt further along than the one before it, and every letter at &minus;1.5 sits 1.5 pt closer. That held for all ten fonts and all six sizes.</p>
{fig:pdf-tracking-measured|Dot chart of the measured extra space per letter: all +3 dots on the 3 pt line and all -1.5 dots on the -1.5 pt line, across ten fonts and six sizes|Measured in the PDF. The spread is &plusmn;0.06 pt, which is rounding.}

<h2 id="kerning">Kerning survives the tracking</h2>
<p>Kerning was the real worry, since some renderers drop it once letters get extra space. Slides doesn&rsquo;t. Consider AV in Roboto: at 64 pt, the font pulls the two letters 2.69 pt closer than their default spacing. With +3 applied, that pair moves by the same 3 pt as every other pair, which means the kern is still there underneath.</p>
{fig:pdf-kerning-kept|AV in Roboto at letter spacing 0 and +3, with the distance from A to V marked|The A-to-V distance grows by the tracking amount and nothing else.}
<p>If kerning had been lost, AV would have jumped by more than 3 pt. It didn&rsquo;t, in any font.</p>

<h2 id="match">Line breaks stay put</h2>
<p>The third failure was the subtlest, so we checked it visually as well. We laid a screenshot of the editor over a render of the PDF, with the editor in red and the PDF in cyan. Wherever both put ink in the same place, the overlay is grey.</p>
{fig:pdf-editor-overlay|Screenshot of the Slides editor in red overlaid on the PDF render in cyan; nearly all text is grey where they coincide|Editor in red, PDF in cyan. Almost all grey.}
<p>Line breaks match too. At +3, the 11 pt line got too long for its box and wrapped, and it wrapped after the same word in both.</p>

<h2 id="watch">What does change</h2>
<p>None of the three failures happened, but the test did turn up three behaviours worth knowing about.</p>
<p>The first is the unit. The dialog shows none, but the value is in points, not a share of the font size. So +3 is barely visible on a 64 pt headline and very loose on 8 pt type, which means the value should be chosen per text style rather than once for the whole deck.</p>
{fig:pdf-points-not-em|+3 letter spacing shown on 64 pt WAVY and on 8 pt text scaled to the same height, with a bar chart of 3 pt as a share of each font size|Same setting, very different results.}
<p>The second is ligatures. At 0, fonts like Libre Baskerville join ff and fi into single glyphs, and at +3 or &minus;1.5 they come apart. Opened up, that reads fine. Pulled in, the f&rsquo;s can crowd each other.</p>
{fig:pdf-ligatures|ff fi in Libre Baskerville at 0, +3 and -1.5, enlarged from the PDF|0 keeps the ligatures. +3 and &minus;1.5 drop them.}
<p>The third is a font, not a feature. Open Sans showed zero kerning everywhere, at every setting, in both the editor and the PDF. That isn&rsquo;t Slides: <a href="{OPEN_SANS}">Open Sans</a> as served by Google Fonts has no kerning data, so AV and To look loose in it no matter what you set. If a font looks badly kerned, check whether it&rsquo;s Open Sans before blaming the export.</p>
{fig:pdf-open-sans-kerning|AVATAR at 64 pt in Roboto with a negative AV kern, and in Open Sans with no kern|Roboto kerns AV. Open Sans doesn&rsquo;t.}

<h2 id="status">What we have tested</h2>
<p>In November 2026 we tested PDF export from Slides with 10 Google Fonts at six sizes and letter spacing 0, +3 and &minus;1.5, in regular weight, reading every letter position from the PDF file. The <a href="/static/blog/files/letter-spacing-pdf-test.pdf">test PDF</a> is public. We haven&rsquo;t tested PowerPoint export, bold and italic weights, or Docs, which doesn&rsquo;t have the control yet.</p>

<h2 id="rules">Rules of thumb</h2>
<p>The export is faithful, so the decisions that matter are the ones you make in the editor:</p>
<ul>
<li><b>Send tracked decks as PDFs without worry.</b> The spacing, the kerning and the line breaks all hold.</li>
<li><b>Set spacing per text style.</b> The unit is points, so one value doesn&rsquo;t suit both a headline and a footnote.</li>
<li><b>Pick a font that kerns for A, V, W and T headlines.</b> Swap Open Sans for Inter or Roboto.</li>
</ul>
""".replace("{OPEN_SANS}", OPEN_SANS),
    "sources": [
        ("Test deck exported to PDF (30 slides, 10 fonts × 0 / +3 / −1.5)", "https://svgslid.es" + PDF),
        ("Open Sans on Google Fonts", OPEN_SANS),
        ("Change how paragraphs & fonts look (Google Docs Editors Help)", HELP),
    ],
}
