# Sheets keeps adding chart types. None of them look like your brand.

*Oct 26, 2026 · svgslid.es blog*

Sheets keeps adding chart types, and none of them look like your brand once they're in a deck. Drawing the chart as shapes instead means every bar takes your colours and type.

## TL;DR
- A linked Sheets chart is the one thing on a branded slide that isn’t yours, so for final numbers, draw the chart as native shapes.
- Sheets added box and whisker, combo and multi-series scatter charts this year, and linked into Slides they still carry Sheets’ look.
- Linked charts are right when numbers change weekly. For launch decks and printed collateral, draw the chart as native shapes.
- A bar chart needs only rectangles and text boxes, so a short Apps Script can draw one on the current slide.
- Curves (lines, areas, donuts) come in as SVG with SVG to Slides, while the labels stay as live text boxes.

A chart on a slide should make one point. A linked Sheets chart makes two: the point, and that it came from somewhere else.

## More chart types, same look

Sheets has had a busy year for charts: combo charts (https://workspaceupdates.googleblog.com/2026/07/import-and-create-combo-charts-in-Google-Sheets.html) and scatter charts with multiple x-series (https://workspaceupdates.googleblog.com/2026/07/create-and-import-scatter-charts-with-multiple-x-series-in-Google-Sheets.html) in July, and native box and whisker charts (https://androidauthority.com/google-sheets-adds-box-plot-support-3726846) rolling out in October. All of them are useful for analysis.
Paste one into Slides, though, and it still looks like Sheets, which causes three problems on a customer slide. The fonts aren’t yours. The colours ignore your palette. And nothing about it can be changed from Slides: you restyle it in Sheets, within what the chart editor offers, or not at all. In a sales deck built on your own type and palette, a default chart is the one thing on the slide that isn’t yours. (For why default type reads as default, Linus Boman’s video essays on typography (https://www.youtube.com/channel/UCSb-xYOELhIqVr2n9s-b_4w) are a good watch.)

[Figure: Same data. Left: linked chart. Right: native shapes.]

## Link or draw

That doesn’t make linked charts wrong. It makes them right for a different job, and the choice comes down to whether the numbers will change and who will see them:
| Use a linked chart when | Draw native shapes when |

| The numbers change weekly and someone clicks Update | The numbers are final for this launch or print run |

| It’s an internal review deck | It’s a customer-facing deck or one-pager |

| Accuracy matters more than look | It must match your type, colours and spacing |

Linked charts update from **Tools › Linked objects**, and Google’s help page (https://support.google.com/docs/answer/7009814) covers how. Everything below is about the right-hand column.

## Bars, by script

A bar chart is only rectangles and labels, and Slides draws both natively. That means a script can build one on the current slide from a range in Sheets, and the result is ordinary Slides objects: every bar a shape you can recolour, and every label text in your font.

    // Draws a bar chart on the current slide as native rectangles and text boxes.
    // Data: a two-column range (label, value) in the sheet named below.
    const SHEET_ID = 'paste-your-sheet-id', RANGE = 'Chart!A2:B6';
    const BAR = '#0066FF', INK = '#1C1E22', FONT = 'Verdana';
    
    function drawBars() {
      const rows = SpreadsheetApp.openById(SHEET_ID).getRange(RANGE).getValues().filter(r => r[0] !== '');
      const slide = SlidesApp.getActivePresentation().getSelection().getCurrentPage().asSlide();
      const max = Math.max(...rows.map(r => r[1]));
      const left = 60, top = 80, rowH = 44, labelW = 150, maxW = 420;     // points
      rows.forEach((r, i) => {
        const y = top + i * rowH, w = Math.max(2, (r[1] / max) * maxW);
        const bar = slide.insertShape(SlidesApp.ShapeType.RECTANGLE, left + labelW, y, w, rowH - 14);
        bar.getFill().setSolidFill(BAR); bar.getBorder().setTransparent();
        text(slide, String(r[0]), left, y, labelW - 10, rowH - 14, 'END');
        text(slide, String(r[1]), left + labelW + w + 8, y, 80, rowH - 14, 'START');
      });
    }
    
    function text(slide, s, x, y, w, h, align) {
      const box = slide.insertTextBox(s, x, y, w, h);
      box.getText().getTextStyle().setFontFamily(FONT).setFontSize(12).setForegroundColor(INK);
      box.getText().getParagraphStyle().setParagraphAlignment(SlidesApp.ParagraphAlignment[align]);
      box.setContentAlignment(SlidesApp.ContentAlignment.MIDDLE);
    }

The script reads a two-column range of labels and values, scales every bar against the largest value, and draws one rectangle and two text boxes per row: the label to the left of the bar, aligned to it, and the value just after its end. To use it, open your deck, go to **Extensions › Apps Script**, paste the code, set the sheet ID and range, select a slide and run `drawBars`. Change `BAR`, `INK` and `FONT` to your brand values. The SlidesApp reference (https://developers.google.com/apps-script/reference/slides) covers each call.

## Curves, as SVG

Bars are the easy case. Lines, areas and donuts need curves, and curves need custom geometry, which a script can’t add to an existing deck. So draw them as SVG instead, in any tool that exports SVG, and bring them in with SVG to Slides.

[Figure: Data to SVG to native shapes.]

- Style the chart in brand colours before export. Flat fills, no gradients or shadows.
- Export as SVG.
- Drag the file onto your Slides tab with SVG to Slides and press Cmd/Ctrl+V. Every path lands as a native shape. See how to insert an SVG into Google Slides (https://svgslid.es/guides/insert-svg-into-google-slides).
- Add labels as Slides text boxes, in your type styles. SVG text is not converted, and live labels are easier to edit and translate anyway.

Native shapes also stay sharp at any size, which matters when the same chart goes on a printed one-pager. The SVG vs PNG comparison (https://svgslid.es/guides/svg-vs-png-google-slides) shows the difference.

## One bar in colour

[Figure: Click a bar, pick a colour. It’s a shape.]

The best reason to draw charts as shapes is that you can make the point of the chart obvious. Grey every bar, then recolour the one that matters. Recolouring a shape in Google Slides (https://svgslid.es/guides/recolor-svg-in-google-slides) is one click in the fill picker. And if the brand colour changes later, the SVG to Slides extension can replace one colour across every slide (https://svgslid.es/guides/replace-color-google-slides) in one step.
That handles all three problems from the start. The labels are your text boxes, the colours are fills you set, and every mark is a shape you can edit on the slide.

## What we have tested

SVG to Slides converts rects, circles and paths, which is all a flat chart SVG contains. Text and gradients are the parts to check after import. We haven’t run the `drawBars` script. It’s written against the SlidesApp reference, so run it on a copy.
If localized decks carry these charts, give the labels budgets too: see localizing a one-pager without breaking the layout (https://svgslid.es/blog/localize-one-pager-google-slides).

## Rules of thumb

Whether a chart is linked or drawn, it should look like it belongs on the slide:

- **Link charts whose numbers change.** Draw the ones that are final.
- **Grey the context, colour the point.** One highlighted mark per chart.
- **Keep labels as live text.** They take your type, and they translate.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
