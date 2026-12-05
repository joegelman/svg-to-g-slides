# The whole company needs the matrix. Almost nobody should have the spreadsheet.

*Nov 18, 2026 · svgslid.es blog*

Sheets can now publish a canvas to its own link with its own audience. Keep the research sheet with three people and give the whole company a read-only view of what you've confirmed.

## TL;DR
- Most of a competitor matrix is working notes. Publish the confirmed view and keep the sheet with the researchers.
- Since November 11, an editor can publish a Sheets canvas to a standalone link, separate from the spreadsheet URL, with its own audience. Scheduled Release domains start December 2.
- Viewers get read-only access to the canvas. They don’t get the source spreadsheet.
- Choose automatic republishing for a live view, or a static view of the data as it is now.
- Build the canvas from confirmed rows only. The published view is for reading. The sheet is still where claims get checked.

## The matrix has two audiences

The competitor matrix (https://svgslid.es/blog/competitor-matrix-google-sheets-gemini-citations) has columns that only the research team should see: rows nobody has checked yet, the evidence phrases, who confirmed what and when. Sales and the rest of the company need the confirmed answers, filtered by competitor, without the working notes.
Sharing the file with all of them goes wrong in three ways. Unchecked rows get quoted on calls. The working columns, evidence and internal notes travel with the file. And anyone given edit access can change a cell.
Sheets canvas could already turn the data into an interactive view. But when Google launched canvas in August (https://workspaceupdates.googleblog.com/2026/08/use-google-sheets-canvas-to-visualize-data.html), it shared with the same settings as the spreadsheet. Anyone who could see the canvas could see the file.

## What changed on November 11

Google announced that you can now publish a Sheets canvas as a standalone link (https://workspaceupdates.googleblog.com/2026/11/publish-sheets-canvas-as-standalone-link.html):

- The link is **separate from the spreadsheet URL** and has its own audience setting. You can publish to your whole organization while the file stays shared with a few people.
- Viewers get **read-only** access to the canvas, not the source spreadsheet.
- Only people with **edit access** can publish.
- You choose **automatic republishing**, which updates when the sheet changes, or a **static view** of the data as it is now.
- Publishing is in Sheets on the web. Rapid Release domains got it from November 11, Scheduled Release domains from December 2.

[Figure: The file stays with the researchers. The published canvas goes to everyone. Mockup.]

## Publish confirmed rows only

Don’t point the canvas at the whole matrix. Add a tab that holds only rows a person has checked, and build the canvas from that:

    =FILTER(Matrix!A2:F, Matrix!G2:G="OK")

Column G is the Status column from the matrix post: OK, Recheck or Not checked. The Published tab updates on its own when someone confirms a row.
Then ask Gemini for the canvas, and name the tab:

    Create a competitor comparison from the Published tab only. One card per competitor. A filter by capability. Show the value, a short evidence phrase and the source URL on every card.

Check the canvas against the tab before you publish. You’re putting company-wide eyes on it.

## Publish live for the team, static for reps

For the internal matrix, **automatic republishing** makes sense. When someone confirms a row, everyone sees it.
For anything reps will repeat to a customer, publish a **static view** and republish on purpose. A rep who read a claim on Monday should find the same claim on Tuesday, unless you changed it and told them. Put the date in the canvas title so readers know what they’re looking at.
That handles the three risks. Unchecked rows never reach the Published tab. The working columns stay in the file. And viewers of a published canvas can’t edit anything.

## Publish it

- Open the spreadsheet on the web and go to the canvas tab.
- Click the publish icon in the canvas toolbar and choose **Publish canvas**.
- Set the audience, for example everyone in your organization.
- Choose automatic republishing or a static view.
- Copy the link. From the same icon you can change the audience or stop publishing later.

There’s no new admin setting. Publishing uses the existing publish-to-the-web capability, so if your organization blocks publishing files on the web, the option won’t work. Ask your admin.
Logos on the cards print and scale better as vectors. Here’s how to add a logo to Google Slides as an editable shape (https://svgslid.es/guides/svg-logos-icons-google-slides) for the battlecard version.

## What we have tested

- **Not yet run by us:** the FILTER formula and the canvas prompt, and publishing itself. Publishing was still rolling out when we wrote this.
- **Availability, per Google:** Business and Enterprise Standard and Plus, Google AI Pro and Ultra, Google AI Pro for Education and AI Expanded Access. Creating and editing canvases has per-user usage limits.

## Rules of thumb

- **Publish the view, not the file.** The spreadsheet stays with the people who check it.
- **Filter to confirmed rows.** A row nobody has checked never reaches the canvas.
- **Publish static for anything reps repeat.** Republish on purpose, with the date in the title.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
