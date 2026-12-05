# Scatter lines now survive the trip from Excel

*Dec 9, 2026 · svgslid.es blog*

Sheets now draws scatter charts with straight and smooth lines, styles each series on its own, and keeps the lines when an Excel file comes in. Before you use them, it helps to know what a line on a scatter chart claims.

## TL;DR
- A line on a scatter chart says the points come in order. Use one only when they do.
- Since December 2, Sheets has four new scatter types with straight or smooth lines, with or without markers, alongside the marker-only type it already had.
- Each series can now take its own dash type, colour, opacity, thickness and point size.
- Excel scatter charts with lines used to arrive in Sheets as markers only. All five types, and mixed styles per series, now survive import and export.
- For slides, link the chart when the numbers move and redraw it as native shapes when they’re final.

Lines on a scatter chart look like decoration. They’re actually a claim, that your points come in a particular order, and readers take that claim at face value.
Until now the question barely came up for Sheets users, because Sheets couldn’t draw those lines and Excel files lost them on the way in. Both have changed.

## What changed

Google added four scatter chart types to Sheets (https://workspaceupdates.googleblog.com/2026/12/create-and-import-scatter-charts-with-straight-and-smooth-lines-in-Google-Sheets.html): smooth lines and markers, smooth lines only, straight lines and markers, and straight lines only. At the same time, the chart editor gained per-series styling for dash type, colour, opacity, thickness and point size.
The import fix matters just as much if you work with analysts. An Excel scatter chart with lines used to lose them on the way into Sheets and keep only the markers. Now all five scatter types, and mixed styles across series, carry over on import and export. Rollout started on November 12 for Rapid Release domains and on November 26 for Scheduled Release, and it covers every Workspace customer and personal account.

[Figure: The five scatter types. The four with lines are new.]

## What a line claims

Consider what a line between two points tells the reader: that they’re neighbours, one coming after the other in time, size, price or dose. When the x values really are ordered like that, the line helps the eye follow the trend. When they aren’t, the line invents an order that isn’t in the data, and the chart is better as markers only.
Smooth lines claim more again. A curve says that values exist between your points and follow its shape. If you measured at five file sizes, you know five points and nothing in between, so a straight line is the honest choice unless the thing you measured really is continuous.

## One series in colour

Per-series styling makes possible the same move we use for on-brand bar charts (https://svgslid.es/blog/on-brand-charts-google-slides): grey for context, colour for the point.

[Figure: Customize › Series. One series in colour, the rest in grey. Mockup.]

In practice that means three treatments. The series the slide is about gets the brand colour, a solid line, a heavier weight and larger points. Comparison series go grey, thinner and dashed. Anything that’s only there as background gets a lower opacity, and it’s worth asking whether it needs to be there at all.
To set these, double-click the chart, open **Customize**, then **Series**, and pick the series to style. Google’s scatter chart help page (https://support.google.com/docs/answer/9143294) covers the rest of the editor.

## Charts that start in Excel

If an analyst built the chart in Excel, upload the file and open it in Sheets, and the lines and per-series styles should now come with it. Google’s post covers chart types and line styles, though, and says nothing about fonts or colours, so check those yourself after the import.

## Getting it into a deck

Which route you take depends on whether the numbers will move. For an internal review, paste the chart into Slides as a linked chart, and refresh it from **Tools › Linked objects** when the data changes.
A customer deck is different, because there the chart has to look like the rest of the slide. Redraw it as native shapes so it takes your type and colours. Lines and curves need paths, which means exporting the chart from a tool that writes SVG, bringing it in with SVG to Slides, and adding the labels as text boxes. The on-brand charts post (https://svgslid.es/blog/on-brand-charts-google-slides) walks through it. This is also one step an agent can’t do for you, because the Slides MCP server has no request for a custom path (https://svgslid.es/blog/google-slides-mcp-server-ai-agents-shapes).

## What we have tested

We haven’t tried the new scatter types or an Excel round trip yet. The details above come from Google’s announcement.

## Rules of thumb

A scatter chart with lines makes two claims, order and continuity. Make sure the data supports both before you draw it.

- **Draw lines only when x has an order.** Time, size, price, dose.
- **Use straight lines unless the data is continuous.** Smooth lines invent values between your points.
- **Colour one series.** Grey and dash the rest.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
