# An uncited “Yes” is worse than a blank. Make every cell cite its source.

*Oct 29, 2026 · svgslid.es blog*

AI-filled competitive research was unusable because nobody could check it. As of this week, Fill with Gemini attaches a web source to each cell, which makes it possible to build a matrix you can audit.

## TL;DR
- An AI-filled matrix is only usable if every cell can be checked. Since October 28, values generated with Fill with Gemini carry web citations per cell in Sheets on the web.
- Lay the matrix out long, with one row per competitor and claim, so it sorts, filters and cites cleanly.
- Add a Checked on date and a staleness flag, because a citation tells you where to look, not that the claim is true.
- Only cited cells that a person has opened and confirmed reach the battlecard.

A blank cell in a competitor matrix is honest: nobody knows yet. An AI-filled “Yes” with no source is worse, because it looks like knowledge, and sooner or later someone repeats it on a call.

## An uncited answer

Competitive matrices go stale fast and are tedious to fill, which is exactly why AI filling them was so tempting. The trouble is how they mislead. A value can be wrong with nobody able to check it. It can come from a reseller or a forum instead of the vendor. Or it can have been right a year ago, before the pricing page changed.
On October 28, Google announced that Fill with Gemini now provides cell-level citations for web sources (https://workspaceupdates.googleblog.com/2026/10/fill-with-gemini-now-provides-cell-level-citations-for-web-sources-and-supports-larger-requests.html). Each generated value gets its sources attached, and you can open them per cell in Sheets on the web. The same update lets one request cover far more cells, up to 3,000 according to coverage of the announcement.
Citations don’t make the values right. What they do is turn the AI-filled matrix from a liability into a first draft you can audit, and the rest of this post is about building the matrix so the audit actually happens.

## Long, not wide

The classic matrix has competitors across the top and features down the side. It reads well and maintains badly, because there’s nowhere to put the source, the date or the status of each answer. So lay it out long instead, with one row per competitor and claim.

[Figure: One row per competitor and claim. Mockup.]

Each row names a competitor and a capability, like “Acme” and “SSO on all plans”, and gives a value of Yes, No, Partial or Unclear. Next to the value sit the evidence, a short phrase from the source, and the source itself, as the URL you confirmed, pasted in by hand during review. The last two columns, Checked on and Status, record who confirmed the row and when.
Long format sorts by competitor and filters by capability, and whenever a slide needs the classic grid, it pivots back into the wide view.

## Filling it

To fill the matrix, select the empty Value cells and use Fill with Gemini, or write the AI function (https://support.google.com/docs/answer/15877199) directly:

    =AI("Using the vendor's public pricing or documentation pages, does "&A2&" offer "&B2&"? Answer Yes, No, Partial or Unclear, then a short phrase of evidence.")

Before you trust the rest, open the citations on a few cells. You’re checking two things: that the source is the vendor’s own page rather than a reseller or a forum, and that it actually says what the cell says.

## Staleness, made visible

A checked value doesn’t stay checked. Pricing pages change, so the Status column works it out from the Checked on date:

    =IF(F2="","Not checked",IF(TODAY()-F2>90,"Recheck","OK"))

Not checked means an AI value whose source nobody has opened, and those rows never leave the sheet. Recheck means a row confirmed more than 90 days ago. Unclear values aren’t failures. They’re research tasks, so assign them to someone.
That handles all three ways a matrix misleads. Not checked holds back a value nobody has verified, the citation review catches a weak source, and Recheck catches an old one.

## From matrix to battlecard

[Figure: Only confirmed rows reach the card, each with its footnote.]

The battlecard is the matrix, filtered. Filter to Status = OK for one competitor, and those rows, and only those, go on the card, each with a numbered footnote to its source. That way a rep can open the source in front of a prospect, which is the whole point. Put the competitor’s logo on the card as a vector so it prints cleanly: here is how to add a logo to Google Slides (https://svgslid.es/guides/svg-logos-icons-google-slides).
*Update, Dec 2026:* Sheets’ **Filter by values** menu now has an Only button (https://workspaceupdates.googleblog.com/2026/12/filter-data-to-single-value-in-one-click-in-Google-Sheets.html). Hover over a competitor and click **Only** to show just that one, without unchecking the rest. Stepping through competitors for their battlecards is now one click each. It’s on Sheets on the web, rolling out from December 14.
Customer proof on the same card has its own expiry dates, which belong in a proof library (https://svgslid.es/blog/customer-proof-points-expiry-google-sheets). And charts that compare you with the competitor should match your brand, so draw them as native shapes (https://svgslid.es/blog/on-brand-charts-google-slides).

## What we have tested

We’ve checked the staleness formula in Sheets. We haven’t checked cell-level citations, which were rolling out when we wrote this. We also don’t know yet whether a script can read the citations, which is why the Source column is filled by hand.

## Rules of thumb

A citation is where checking starts, not where it ends:

- **Cite every cell.** A value without a source never leaves the sheet.
- **Date every check.** Pricing pages change. After 90 days, check again.
- **Send only confirmed rows to the battlecard.** Each with a footnote to its source.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
