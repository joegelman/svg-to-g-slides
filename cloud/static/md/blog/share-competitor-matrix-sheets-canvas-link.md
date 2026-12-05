# The whole company needs the matrix. Almost nobody should have the spreadsheet.

*Nov 18, 2026 · svgslid.es blog*

Sheets can now publish a canvas to its own link, with its own audience. That lets the research sheet stay with the three people who maintain it, while the whole company gets a read-only view of what they've confirmed.

## TL;DR
- Most of a competitor matrix is working notes. Publish the confirmed view and keep the sheet with the researchers.
- Since November 11, an editor can publish a Sheets canvas to a standalone link, separate from the spreadsheet URL, with its own audience. Scheduled Release domains start December 2.
- Viewers get read-only access to the canvas and never see the source spreadsheet.
- You choose automatic republishing for a live view, or a static view of the data as it is now.
- Build the canvas from confirmed rows only. The published view is for reading, and the sheet is still where claims get checked.

A competitor matrix has two audiences, and they want different things from it. The research team needs everything: rows nobody has checked yet, the evidence phrases, who confirmed what and when. Sales and the rest of the company need only the confirmed answers, filtered by competitor, without the working notes.
Until now there was one file, so you had to pick one audience.

## One file, two audiences

Sharing the competitor matrix (https://svgslid.es/blog/competitor-matrix-google-sheets-gemini-citations) with everyone goes wrong in three ways. Unchecked rows get quoted on calls. The working columns, evidence and internal notes travel with the file. And anyone given edit access can change a cell.
A *Sheets canvas*, an interactive view built on top of a spreadsheet’s data, looked like the answer. But when Google launched canvas in August (https://workspaceupdates.googleblog.com/2026/08/use-google-sheets-canvas-to-visualize-data.html), it shared with the same settings as the spreadsheet, which means anyone who could see the canvas could see the file.

## What changed on November 11

Google has now made it possible to publish a Sheets canvas as a standalone link (https://workspaceupdates.googleblog.com/2026/11/publish-sheets-canvas-as-standalone-link.html), and that separates the two audiences. The link is separate from the spreadsheet URL and has its own audience setting, so you can publish to your whole organization while the file stays shared with a few people. Viewers get read-only access to the canvas, not to the source spreadsheet, and only people with edit access can publish.
When you publish, you also choose how the view updates. *Automatic republishing* updates the canvas whenever the sheet changes. A *static view* shows the data as it is at the moment you publish. Publishing happens in Sheets on the web. Rapid Release domains got it from November 11, and Scheduled Release domains from December 2.

[Figure: The file stays with the researchers. The published canvas goes to everyone. Mockup.]

## Confirmed rows only

A separate link solves the access problem but not the quality one, because a canvas pointed at the whole matrix will happily publish rows nobody has checked. So don’t point it there. Add a tab that holds only the rows a person has confirmed, and build the canvas from that:

    =FILTER(Matrix!A2:F, Matrix!G2:G="OK")

Column G is the Status column from the matrix post, which reads OK, Recheck or Not checked. Because the tab is a formula, it updates on its own when someone confirms a row. Then ask Gemini for the canvas, and name the tab in the prompt:

    Create a competitor comparison from the Published tab only. One card per competitor. A filter by capability. Show the value, a short evidence phrase and the source URL on every card.

Check the canvas against the tab before you publish it. You’re about to put company-wide eyes on it.

## Live or static

For the internal matrix, automatic republishing makes sense: when someone confirms a row, everyone sees it.
Anything reps will repeat to a customer is different. There, publish a static view and republish on purpose. A rep who read a claim on Monday should find the same claim on Tuesday, unless you changed it and told them. Put the date in the canvas title, so readers know which version they’re looking at.
Back to the three ways sharing went wrong. Unchecked rows never reach the Published tab, so they never reach the canvas. The working columns stay in the file. And viewers of a published canvas can’t edit anything.

## Publishing it

- Open the spreadsheet on the web and go to the canvas tab.
- Click the publish icon in the canvas toolbar and choose **Publish canvas**.
- Set the audience, for example everyone in your organization.
- Choose automatic republishing or a static view.
- Copy the link. From the same icon you can change the audience or stop publishing later.

There’s no new admin setting. Publishing uses the existing publish-to-the-web capability, so if your organization blocks publishing files on the web, the option won’t work and you’ll need to ask your admin.
One last detail for the battlecard version: logos on the cards print and scale better as vectors. Here’s how to add a logo to Google Slides as an editable shape (https://svgslid.es/guides/svg-logos-icons-google-slides).

## What we have tested

We haven’t yet run the FILTER formula or the canvas prompt, and we haven’t published a canvas ourselves. Publishing was still rolling out when we wrote this. Per Google, it’s available on Business and Enterprise Standard and Plus, Google AI Pro and Ultra, Google AI Pro for Education and AI Expanded Access, and creating and editing canvases has per-user usage limits.

## Rules of thumb

The published link is a view for readers. Keep it that way:

- **Publish the view, not the file.** The spreadsheet stays with the people who check it.
- **Filter to confirmed rows.** A row nobody has checked never reaches the canvas.
- **Publish static for anything reps repeat.** Republish on purpose, with the date in the title.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
