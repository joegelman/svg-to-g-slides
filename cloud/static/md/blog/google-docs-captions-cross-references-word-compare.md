# By draft three, “see Figure 2” points at the wrong figure.

*Nov 25, 2026 · svgslid.es blog*

Two Docs updates from mid-November fix the parts of brief writing that used to be manual: figure numbers that drift, and client edits that come back as .docx.

## TL;DR
- Hand-typed figure numbers drift, and Word redlines used to need converting. Docs now handles both.
- Docs now has inline captions that renumber themselves, cross-references whose text follows the caption, and a table of captions. All under Insert › Page elements, for every user.
- Compare documents now takes Microsoft Word (.docx) files without converting them. Tools › Compare documents.
- In a brief: caption every figure and table, and refer to them only by cross-reference.
- When a client returns a .docx, compare it against your Doc and work through the differences as suggestions.

## Captions that renumber themselves

A solution brief goes through five drafts. Somewhere around draft three, a new diagram goes in at the top and “see Figure 2” now points at the wrong thing.
On November 18, Google added three features to Docs (https://workspaceupdates.googleblog.com/2026/11/add-inline-captions-cross-references-and-tables-of-captions-in-Google-Docs.html):

- **Inline captions:** numbered labels such as “Figure 1” or “Table 1”, or your own label. They renumber as captions are added, moved or removed.
- **Cross-references:** links to a caption whose display text updates to match it, unlike a normal hyperlink.
- **Table of captions:** a clickable list of every caption, like a table of contents.

Insert a caption from **Insert › Page elements › Inline caption**. Once there’s at least one, the same menu has **Cross reference** and **Table of captions**. Google says the features carry over when you import from and export to Word.

[Figure: Insert › Page elements. Mockup.]

## Captions that make the argument

Most captions name the object: “Figure 2: Architecture diagram.” A reader skimming the table of captions learns nothing. Name the claim instead:

- “Figure 1: Each transfer waits on IT”
- “Figure 2: Transfers finish without an IT ticket”
- “Table 1: Before and after Relay”

Read in order, the table of captions is now a summary of the brief. Write each caption from an approved line in the messaging sheet, so the brief says what the deck says. In the body, refer to figures only with cross-references.

## The Word redline, without converting

Docs could already open and edit Word files without converting them. Compare documents couldn’t: you had to convert the .docx first, and Drive filled up with duplicates. On November 16, Google added .docx support to Compare documents (https://workspaceupdates.googleblog.com/2026/11/review-edits-across-microsoft-word-docx-and-Google-Docs-files.html).

[Figure: Compare your Doc against the client’s .docx. Mockup.]

- Upload the client’s .docx to Drive.
- Open your Doc, the version you sent, and go to **Tools › Compare documents**.
- Pick the .docx and name who the differences come from.
- Open the comparison and work through the differences as suggestions.

## Review rules for client edits

- **Accept wording, check facts.** A changed number or a new capability goes back to the messaging sheet before it goes in the brief.
- **Reject added claims** nobody has approved, however reasonable they sound.
- **Keep the cross-references.** A client edit that types “Figure 3” by hand breaks the next renumber. Replace it with a cross-reference.

## What we have tested

- **Not yet tried by us:** captions, cross-references or .docx compare. Menu paths and behaviour come from Google’s announcements.
- **Availability, per Google:** captions are available to all Workspace customers and personal accounts. Word compare is on by default, with no admin setting.

## Rules of thumb

- **Caption with the claim.** “Transfers finish without an IT ticket”, not “Diagram”.
- **Refer only by cross-reference.** Never type “Figure 3” by hand.
- **Compare before you accept.** Every changed number goes back to the messaging sheet first.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
