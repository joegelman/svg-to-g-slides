# Collateral goes stale one file at a time. Update it from one sheet.

*Nov 9, 2026, updated Nov 10 · svgslid.es blog*

Write each message once, in a sheet. Gemini writes each line to a recipe and a character limit, and a script puts it into every one-pager, brief, whitepaper and battlecard that uses it.

## TL;DR
- Collateral goes out of date because every file holds its own copy of the message. Keep the copy in one sheet and push it out.
- Since Oct 30, 2026, Gemini in Google Slides can edit a whole presentation from one prompt that points at a Drive file. Point it at the messaging sheet to update one asset.
- For exact wording across many assets, tag text boxes with a slot name and use a script or an agent.
- Gemini writes each line to a recipe, voice rules and a hard character limit. Nobody approves each line, so a person looks at every changed page.
- The starter pack has five templates, the sheet, prompts and the script.

Every product marketing team has a folder of one-pagers, briefs and battlecards that are each slightly wrong. Nobody wrote them badly. The message changed after they were written, and every file holds its own copy of it.
The usual fix is a tracker of which asset says what, plus someone who opens each file in turn. It fails in the same three ways every time:

- A file gets missed. The tracker says eight assets mention SSO, and there are eleven.
- The wording drifts, because each person who updates a file rephrases the line a little.
- The layout breaks. The new line is longer than the old one, and nobody checks that it still fits its box.

## Write it once

What works is writing each message once and having every asset take its copy from there. Google Slides™ was missing a piece for that. It can link a chart or a table to Google Sheets™, but a headline in a text box is linked to nothing.
On October 30, 2026, Google announced that Gemini in Google Slides can edit an entire presentation from one prompt (https://workspaceupdates.googleblog.com/2026/10/edit-entire-presentations-with-gemini-in-Google-Slides.html). You type one instruction, and Gemini decides which slides it applies to and edits them in place, as ordinary text and shapes. That instruction can point at a file in Drive. Google’s own example prompt is “Update this presentation to include more details based on [reference file].”
Make the reference file your messaging sheet, and updating an asset becomes one prompt. The rest of this post covers the setup that makes that prompt worth running, what to use when you need more control than a prompt gives you, and how the whole thing handles each of the three failures.
This is part 1 of a series. Part 2 (https://svgslid.es/blog/messaging-workshop-brand-style-sheet-google-sheets) covers where the messaging comes from, with a workshop form, a messaging architecture and a brand style sheet.

## The setup

[Figure: Copy flows left to right. The Line column is the only thing that reaches an asset.]

The system has four parts. First, templates at real page sizes, with text boxes built to take new copy. Second, a messaging sheet with one row per message, each holding a brief, a role and a character budget, from which Gemini writes the finished line. Third, an update step: a Gemini prompt for one asset, or a script or agent for all of them. And fourth, rules in the sheet, a recipe per role, the voice and a hard length limit, which take the place of line-by-line sign-off.
The sections below take those parts in order, starting with the page.

## Real page sizes

A one-pager made on a 16:9 slide and stretched at export looks like a slide, so set the page size first. These are the common collateral sizes:

[Figure: Common collateral sizes, to scale.]

- One-pager: 8.5 × 11 in (US Letter) or 21 × 29.7 cm (A4), on one page.
- Solution brief: the same page, two pages, front and back.
- Whitepaper: the same page, one page per slide, with a cover, inside pages and a back.
- Battlecard: 11 × 8.5 in, landscape, read on screen.
- Sales deck: Widescreen 16:9, the Slides default.

- Open **File › Page setup**.
- Choose **Custom**.
- Enter width and height. Pick inches, centimetres, points or pixels.
- Click **Apply**.

[Figure: Page setup, set to US Letter. Mockup.]

Do this before you design anything, because changing the size later can move and rescale what’s already on the page. Page size also applies to the whole file, which means each asset size needs its own file.

## Bleed, for print

If an asset goes to a printer, it needs *bleed*: artwork that runs past the trim line, so a slightly off cut doesn’t leave a white edge. Slides has no bleed setting, so you make the page bigger instead and keep important content away from the edge.

[Figure: Bleed, trim and safe margin for a US Letter one-pager.]

Add the bleed to every side of the canvas. For Letter with 0.125 in bleed, that makes the canvas 8.75 × 11.25 in. Colour blocks and images that touch the edge then run all the way to the canvas edge, while text and logos stay 0.25 in inside the trim. It helps to draw the trim and safe lines as dashed rectangles while you work. Just delete them before you download the PDF.
Ask the printer what bleed they want. 0.125 in (3 mm) is common.

## Layouts that survive a copy change

Most collateral is built from the same few blocks. Reusing them across assets means a message has the same shape wherever it appears, which is half of what makes it recognisable.

[Figure: The six blocks used in the starter templates.]

The text boxes inside those blocks need a few rules, because they’re what the copy changes will hit. Use fixed boxes with room to spare, each sized for the longest line you’ll allow rather than for today’s copy. Give every box one job: a headline box holds a headline, and if a bold lead-in and body text share a box, split them. Give each role one style (eyebrow, headline, subhead, body, stat, label, legal), with the same font, size and colour wherever that role appears.
Let colour blocks carry the layout. A dark band, a tinted strip and one accent colour are enough, and they don’t move when the copy changes. And bring logos and icons in as vectors, dropped in as SVG with SVG to Slides, so they stay sharp at print size and can be recoloured.

## The messaging sheet

The sheet is the only place copy is written. A person writes the brief, and Gemini writes the line from it.

[Figure: The Messages tab. The Line column is the only one that reaches an asset. Mockup.]

Each row is one slot. The Key names it, like `headline` or `benefit_1_title`, and the Role says what kind of line it is: eyebrow, headline, subhead, title, body, stat, label, cta or legal. Source records the messaging architecture row the brief is taken from, if any. Part 2 covers the architecture.
The Brief is what the slot has to say, as a plain statement, such as “SSO is included on every plan.” It’s the part a person owns. From it, two columns do the writing. Prompt is a formula that joins the role’s recipe, the voice rules and the row’s budget into one instruction, and Line holds the finished line, written by the AI function from the prompt and the brief. Budget, Length and Fits then check the result: the character limit for the slot, `=LEN()` of the line, and a flag when it runs over. Finally, Used in lists the assets that carry the line.
The Line column is the same formula on every row. Sheets has an AI function (https://support.google.com/docs/answer/15877199) that takes a prompt and a cell:

    =AI(E2, D2)

The prompt in column E is assembled from a **Rules** tab, which holds four kinds of rule. There’s one recipe per role. The headline recipe, for example, is “5 to 8 words. Lead with the outcome or the capability. Sentence case, no full stop.”, and the CTA recipe is “2 to 3 words starting with a verb.” Then there’s the voice, in two or three sentences, and two standing rules: use only facts found in the brief, and return the line only. Last comes the length rule, with the row’s budget as a hard limit in characters. If the brief already fits and follows the recipe, Gemini is told to return it unchanged.
Because every prompt is built from that tab, changing a rule there changes every prompt with it.
The first version of this sheet had a Draft column and an Approved line column that a person filled in. We removed both on November 10. A person now owns the brief and the rules, and the line follows from them.
There are limits we know about. The AI function needs a Google plan that includes Gemini. Google’s help page says nested AI functions aren’t supported, which is why the prompt sits in its own cell. In our tests, AI formulas written by a script, an import or the API didn’t run on their own: they show as text until you select them and click **Generate and fill**, though one click covers every AI cell in the selection. And a model can miscount characters, which is why the Fits column and the sync script both check the length again.

## Tables and charts

Data is the part Slides already handles. Copy a range or a chart in Sheets, paste it into Slides, and choose **Link to spreadsheet**.

[Figure: A linked table and the Linked objects sidebar. Mockup.]

When the sheet changes, the linked object shows an **Update** button, and **Tools › Linked objects** lists every linked object in the file, with **Update all**. Updates are manual, though: someone has to open the file and click. Google’s help page (https://support.google.com/docs/answer/7009814) adds that a table with more than 400 cells pastes unlinked. And an update pulls the sheet’s version over any edits made to the object in Slides, so style linked tables in the sheet.
Use linked objects for plan comparisons, spec tables, pricing and charts. A one-cell linked table can also carry a short fixed line, such as a price or a date. It’s still a table, though, so it has no text styles from your theme and no autofit. For headlines and body copy, use text boxes.

## One asset, with Gemini

This is the no-code route. Open the asset, open the Gemini side panel, reference the messaging sheet, and ask for the update. The prompt below is deliberately restrictive, because without those limits Gemini is free to improve on your wording:

    Update this presentation from the Line column of @Messaging sheet.
    Each row's Used in column says which asset it belongs to.
    Use the wording exactly. Do not rephrase, add or remove sentences.
    Keep every layout, font, colour and image as it is.
    Do not add or delete pages.

[Figure: The prompt and the change summary. Mockup.]

When Gemini finishes, the side panel lists what it changed. The edits are applied as if you’d made them yourself, so undo and version history both work.
A few things to plan around. Gemini chooses which slides change, so compare every changed line with the sheet. Each prompt covers one file, which means ten assets take ten prompts. Google began rolling the feature out on October 29 and said it could take longer than 15 days to appear, and on November 9 our Workspace account still didn’t have it: Gemini edited the active slide only. Gemini features also depend on your Google plan, so check Google’s help pages for current availability.

## Many assets, with named slots

When every word has to land in a specific box, across a folder of assets, a prompt isn’t precise enough. Give the boxes names instead.

[Figure: A slot tag in the alt text title. Mockup.]

- Right-click a text box and choose **Alt text**.
- Put `slot:headline` in the Title. The key matches the Key column in the sheet.
- Repeat for every box that takes copy. The starter templates are already tagged.

With the tags in place, a script can find each box by name and set its text to the row’s line. The starter sheet has one attached, written in Apps Script. It adds a Collateral menu to the sheet’s menu bar, next to Help, and adds nothing to Slides:

[Figure: The Assets tab after a sync. One line was skipped for being over budget. The menu has since gained Sync all and the library items. Mockup.]

- **Sync all** runs the next three items on every deck on the Assets tab.
- **Sync copy to assets** writes each line into its tagged box.
- **Apply style** sets font, size and colour by role, from the brand style sheet in part 2 (https://svgslid.es/blog/messaging-workshop-brand-style-sheet-google-sheets).
- **Place icons and UIs** swaps tagged icons and mockups for shapes from a library deck. Part 2 covers the libraries.
- **Dry run** reports which copy would change and writes nothing.

The script is as notable for what it won’t do. A line over its budget is skipped and flagged, and so is a line Gemini hasn’t generated yet. It never shrinks type or resizes a box, and it never touches a box without a tag.
One practical detail: keep deck URLs on the Assets tab as plain text. Sheets offers to turn a link into a chip, and the script can’t read a chip.
An agent can do the same job as the script. The pack has a short agent contract (https://drive.google.com/drive/folders/1nLE-gRlhLr7hRUhoTTagoFaJzTZ3TT7U), plus thin instruction files for Gemini, Claude and Codex that all point to it. The contract is seven rules: write only the sheet’s finished lines, only into tagged boxes, skip anything over budget, keep the styling, leave the pages alone, look at every changed page, and don’t touch a locked asset. Those files still say “approved line”, which you should read as the Line column.
So which route? Use Gemini’s side panel when one person updates one asset and reads the result. Use slots when the wording is fixed and the assets are many.

## Rules instead of approvals

The first version of this setup had a person approve every line before it could reach an asset. We removed that step. The sheet now carries the constraints, and Gemini writes inside them, which moves the review to where it does the most good:

- Review the rules and the briefs. They’re short, and they decide every line.
- Read the Line column after a change. The Fits column flags anything over budget.
- Run **Dry run** to see which boxes would change.
- Sync, then look at every changed page.

That trade has a cost, and it’s worth being plain about it: nobody signs each sentence, and a generated line can be inside its budget and still be wrong.
If your company needs sign-off, Google Drive’s file approvals work on the sheet. Open **File › Approvals**, add approvers and a due date, and lock the file for the review.

[Figure: An approval request on the messaging sheet. Mockup.]

Two details from Google’s help page (https://support.google.com/drive/answer/9387535) decide the order of work. Unlocking a file during an approval resets the approvals already given. And edits made after approval leave the approval attached to the previous version. So settle the briefs and rules first, approve, then sync. Approvals are available on eligible work or school accounts.

## Budgets, because Slides won’t shrink text

Slides doesn’t shrink text to fit a fixed box. A longer line spills out or runs into the element below it, which is why every slot in the sheet has a budget.

[Figure: The same headline box with a line inside its budget and a line over it.]

To set a budget, fill the box with the longest line that still looks right, count the characters, and put that number in the sheet. From then on, fix length in the sheet, where the Fits column shows the problem before any asset changes. An over-budget line stays out until the brief or the rules change and the line is generated again. Skip it. Don’t squeeze it.
Even with budgets, look at every page after an update. A character count is an estimate, and wide letters and long words still break lines differently. Update linked objects last, then check the pages they sit on too, because a table with a new row is taller.

## The three failures, handled

Back to where this started. A missed file can’t happen quietly any more, because every deck is listed on the Assets tab and Sync all runs on all of them, with Dry run reporting what would change in each before anything is written. Drifting wording has nowhere to come from: there’s one Line column, the script writes it into tagged boxes as it is, and the Gemini prompt says to use the wording exactly. And a broken layout is caught before it happens, because every slot has a budget, the Fits column shows an over-budget line in the sheet, and the script skips that line instead of shrinking the type.
What the setup doesn’t handle is a line that fits and is wrong. That’s why the last step is always a person looking at every changed page.

## The starter pack

**Open the Drive folder** (https://drive.google.com/drive/folders/12DEX6TnEHQ8goCO29j9ubwYfHP5K72-q). Everything in it is view-only, so make your own copies.

- Messaging sheet (https://docs.google.com/spreadsheets/d/1pqFKmoUejTFxgOmW-TVWAq3HIIl7B6DhzRY1a3qdTYo/copy), filled in for SVG to Slides: Home, Workshop, Architecture, Messages, Rules, Icons, Library and Assets tabs, with the script attached. Copying the sheet copies the script.
- One-pager (https://docs.google.com/presentation/d/1feiCP4d4Gi_crzSQFDib4JgMrdq8pxt6BdLs9JHTucU/copy), US Letter.
- One-pager with print bleed (https://docs.google.com/presentation/d/11p2Rb2uAxAQ0Kw4kKt4Rs84bWL3ccV8miyxrEyRlj8A/copy), 8.75 × 11.25 in, with trim and safe guides.
- Solution brief (https://docs.google.com/presentation/d/1E4RW38YNuj7lZER7ZM88fDFJtJCFT7kdL01XRPXK5vc/copy), two pages.
- Whitepaper (https://docs.google.com/presentation/d/1-2caooSTgUQduoKtqya8wmM-9mIW8ncb3NlDu6B6NFQ/copy): cover, inside page, back.
- Battlecard (https://docs.google.com/presentation/d/14sTC645cIijFziQDjfOjiobxQWDKRHECai6jj8d8LW4/copy), Letter landscape.
- Skills and script (https://drive.google.com/drive/folders/1nLE-gRlhLr7hRUhoTTagoFaJzTZ3TT7U): the agent contract, Gemini prompts, a Claude skill and a Codex AGENTS.md. The script files in that folder are the earlier, separate versions. The current script is the one attached to the sheet.
- Covered in part 2 (https://svgslid.es/blog/messaging-workshop-brand-style-sheet-google-sheets): the workshop form, the brand style sheet, the icon and UI libraries, and page recipes with two filled-in page decks.

The five templates carry sample copy for a fictional product called Relay. Each slot key in a template needs a row with the same key on your Messages tab.
To set up, copy the sheet and reload it. The Collateral menu appears in the sheet, not in Slides. Put the URLs of your own deck copies on the Assets tab, and expect the first run to ask for permission. Run the script from a copy that your own Workspace account owns. When we tried otherwise, a personal Google account of ours refused the request with “This app is blocked”, and a sheet owned by a different account showed an unverified-app warning.

## What we have and have not tested

*Updated Nov 10, 2026.*
We’ve checked that the templates keep their page sizes and slot tags as Google Slides files, and that the sheet’s budget formulas work. We’ve run Dry run: on the example sheet it opened four decks and reported between zero and three slots to change in each, with no flags. We’ve run Place icons and UIs, which swapped tagged icons and a mockup for library shapes while the decks kept their file IDs. Mockup labels first came in too large and wrapped, and the script now sizes that text from its box.
In an earlier round, we confirmed that the AI function returns a line once you click Generate and fill. That test account then hit the monthly limit for the AI function after five cells, and limits depend on your plan.
We haven’t yet checked the new Line formulas. All 82 on the example sheet were still waiting for Generate and fill when we wrote this, so we haven’t seen how well Gemini holds the character limits. We also haven’t run Sync all end to end with generated lines.
We have tested the Gemini route one slide at a time. On a Workspace account with Gemini, we gave the side panel three lines for the one-pager and told it to use the words exactly. It showed a preview, we clicked Replace, and all three lines landed word for word, with fonts, sizes, page size and slot tags unchanged.
The whole-deck edit wasn’t available to us yet. The same account refused the prompt that pointed at the messaging sheet, and Gemini answered that it could only edit the currently active slide. Google said the rollout could take longer than 15 days. Until it reaches you, paste the lines into the prompt, one slide at a time.
We will keep updating this post as we test each part.

## Rules of thumb

Collateral stays current when the copy has one home, every slot has a limit, and a person still looks:

- **Write each message once.** The sheet is the only place copy changes.
- **Budget every slot.** Skip a line that runs over. Never shrink the type to make it fit.
- **Look at every changed page.** A character count and a model are both estimates.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Drive and Gemini are trademarks of Google LLC.
