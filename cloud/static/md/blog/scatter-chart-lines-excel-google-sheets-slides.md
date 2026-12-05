# Scatter lines now survive the trip from Excel

*Dec 9, 2026 · svgslid.es blog*

Sheets added four scatter chart types with straight and smooth lines, plus styling per series. Excel files keep their lines on import. How to style them, and when to redraw one for a slide.

## TL;DR
- A line on a scatter chart says the points come in order. Use one only when they do.
- December 2: four new scatter types in Sheets, with straight or smooth lines, with or without markers. Marker-only scatter charts were already there.
- Per series you can set dash type, colour, opacity, thickness and point size.
- Excel scatter charts with lines used to arrive as markers only. All five types, and mixed styles per series, now carry over on import and export.
- Draw lines only when the points have an order. Then link the chart into Slides, or redraw it as native shapes for a customer deck.

Lines on a scatter chart look like decoration. They’re a claim: that your points come in order. Sheets can now draw them, and Excel files finally keep them.

## What changed

Google added four scatter chart types to Sheets (https://workspaceupdates.googleblog.com/2026/12/create-and-import-scatter-charts-with-straight-and-smooth-lines-in-Google-Sheets.html): smooth lines and markers, smooth lines only, straight lines and markers, straight lines only. The chart editor gained per-series styling for dash type, colour, opacity, thickness and point size.
The import fix matters as much. Before, an Excel scatter chart with lines lost them on the way into Sheets and kept only the markers. Now all five scatter types, and mixed styles across series, carry over on import and export. Rollout started November 12 for Rapid Release and November 26 for Scheduled Release, for every Workspace customer and personal account.

[Figure: The five scatter types. The four with lines are new.]

## A line says the points are in order

A line between two points tells the reader they’re neighbours: one comes after the other in time, size, price or dose. If the x values have no order, the line invents one. Keep those charts as markers only.
Smooth lines say more: that values exist between the points and follow the curve. If you measured at five file sizes, you know five points. Use straight lines unless the thing you measured really is continuous.

## Style one series to make the point

The same rule as on-brand bar charts (https://svgslid.es/blog/on-brand-charts-google-slides): grey for context, colour for the point.

[Figure: Customize › Series. One series in colour, the rest in grey. Mockup.]

- **The series that matters:** brand colour, solid, thicker, larger points.
- **Comparisons:** grey, thinner, dashed.
- **Background series:** lower opacity, or remove them.

Double-click the chart, open **Customize**, then **Series**, and pick the series to style. Google’s scatter chart help page (https://support.google.com/docs/answer/9143294) covers the rest of the editor.

## Coming from Excel

If an analyst built the chart in Excel, upload the file and open it in Sheets. The lines and per-series styles should now arrive with it. Google’s post covers chart types and line styles. Check fonts and colours yourself.

## Into the deck

For an internal review, paste the chart into Slides as a linked chart and update it from **Tools › Linked objects** when the numbers change.
For a customer deck, redraw it as native shapes so it takes your type and colours. Lines and curves need paths, so export the chart from a tool that writes SVG and bring it in with SVG to Slides. Add the labels as text boxes. The on-brand charts post (https://svgslid.es/blog/on-brand-charts-google-slides) walks through it, and an agent can’t do this step for you: the Slides MCP server has no request for a custom path (https://svgslid.es/blog/google-slides-mcp-server-ai-agents-shapes).

## What we have tested

- **Not yet tried by us:** the new scatter types or an Excel round trip. The details come from Google’s announcement.

## Rules of thumb

- **Draw lines only when x has an order.** Time, size, price, dose.
- **Use straight lines unless the data is continuous.** Smooth lines invent values between your points.
- **Colour one series.** Grey and dash the rest.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
