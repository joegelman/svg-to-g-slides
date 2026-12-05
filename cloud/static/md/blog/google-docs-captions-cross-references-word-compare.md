# By draft three, “see Figure 2” points at the wrong figure.

*Nov 25, 2026 · svgslid.es blog*

Two Docs updates from mid-November take over the parts of brief writing that used to be done by hand: figure numbers that drift between drafts, and client edits that come back as .docx files.

## TL;DR
- Hand-typed figure numbers drift, and Word redlines used to need converting before you could compare them. Docs now handles both.
- Docs has inline captions that renumber themselves, cross-references whose text follows the caption, and a table of captions, all under Insert › Page elements and available to every user.
- Compare documents now takes Microsoft Word (.docx) files without converting them, from Tools › Compare documents.
- In a brief, caption every figure and table, and refer to them only by cross-reference.
- When a client returns a .docx, compare it against your Doc and work through the differences as suggestions.

A solution brief goes through five drafts. Somewhere around draft three, a new diagram goes in at the top, every figure after it moves down one, and “see Figure 2” now points at the wrong thing. Nobody notices until the customer does.
Then the brief comes back from the customer’s legal team as a Word file, and somebody has to work out what they changed. Both problems were manual in Docs until mid-November.

## Captions that renumber

On November 18, Google added three features to Docs (https://workspaceupdates.googleblog.com/2026/11/add-inline-captions-cross-references-and-tables-of-captions-in-Google-Docs.html) that fix the first problem. They work together, so it’s worth knowing what each one does:

- An *inline caption* is a numbered label such as “Figure 1” or “Table 1”, or a label of your own. Captions renumber themselves as others are added, moved or removed.
- A *cross-reference* is a link to a caption whose display text updates to match it. A normal hyperlink keeps whatever text you typed.
- A *table of captions* is a clickable list of every caption, the way a table of contents lists headings.

You insert a caption from **Insert › Page elements › Inline caption**. Once the document has at least one, the same menu offers **Cross reference** and **Table of captions**. Google says all three carry over when you import from Word or export to it.

[Figure: Insert › Page elements. Mockup.]

## Captions that argue

Numbering is the mechanical half. The more useful half is what the captions say. Most captions name the object, like “Figure 2: Architecture diagram”, and a reader skimming the table of captions learns nothing from them. Name the claim instead:

- “Figure 1: Each transfer waits on IT”
- “Figure 2: Transfers finish without an IT ticket”
- “Table 1: Before and after Relay”

Read in order, a table of captions written this way is a summary of the brief. Write each caption from an approved line in the messaging sheet, so the brief says what the deck says. Then, in the body, refer to figures only with cross-references, so the numbers can never drift again.

## Word redlines without converting

The second problem was stranger. Docs could already open and edit Word files without converting them, but Compare documents couldn’t read them. You had to convert the .docx first, and Drive slowly filled up with duplicates. On November 16, Google added .docx support to Compare documents (https://workspaceupdates.googleblog.com/2026/11/review-edits-across-microsoft-word-docx-and-Google-Docs-files.html), so the client’s file can be compared as it arrives.

[Figure: Compare your Doc against the client’s .docx. Mockup.]

- Upload the client’s .docx to Drive.
- Open your Doc, the version you sent, and go to **Tools › Compare documents**.
- Pick the .docx and name who the differences come from.
- Open the comparison and work through the differences as suggestions.

## Reviewing client edits

The comparison shows you what changed. Deciding what to accept is still your job, and a few rules make it quick. Accept wording freely, but check facts: a changed number or a new capability goes back to the messaging sheet before it goes into the brief. Reject added claims nobody has approved, however reasonable they sound.
And watch the cross-references. A client who types “Figure 3” by hand has put back exactly the problem captions solved, and the next renumber will break it. Replace it with a cross-reference before you accept the change.

## What we have tested

We haven’t tried captions, cross-references or .docx compare yet. The menu paths and behaviour above come from Google’s announcements. Per Google, captions are available to all Workspace customers and personal accounts, and Word compare is on by default, with no admin setting.

## Rules of thumb

Both features remove a manual step, which only helps if nobody puts the manual step back:

- **Caption with the claim.** “Transfers finish without an IT ticket”, not “Diagram”.
- **Refer only by cross-reference.** Never type “Figure 3” by hand.
- **Compare before you accept.** Every changed number goes back to the messaging sheet first.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
