# Gemini tells you what it changed. Check anyway.

*Nov 3, 2026 · svgslid.es blog*

Gemini can now edit an entire presentation from one prompt, and it tells you what it changed. To check that list object by object, take a snapshot before the edit and diff it against one taken after.

## TL;DR
- A change list written by the thing that made the changes is a summary, not an audit. For approved copy, diff the deck object by object.
- Since October 30, Gemini in Slides can edit multiple slides or a whole deck from one prompt, and it lists what it changed.
- For collateral with approved copy, check that list against the deck: text, fonts, sizes, positions, new and deleted objects, and alt text tags.
- A short Apps Script snapshots every object to a sheet. Snapshot, run the prompt, snapshot again, then diff.
- Anything in the diff you didn’t ask for gets undone.

When a tool edits forty slides and then tells you what it did, the list you get is a summary written by the tool. Usually it’s right. On a deck with approved wording and a print layout, “usually” isn’t the standard.

## One prompt, many slides

On October 30, Google announced that Gemini in Google Slides can edit multiple slides or an entire presentation at once (https://workspaceupdates.googleblog.com/2026/10/edit-entire-presentations-with-gemini-in-Google-Slides.html). You can refresh fonts, backgrounds and color schemes across a deck, restyle it to match another file, or condense and expand slides. Gemini decides which slides need to change, and lists the changes in the side panel.
For a pitch draft, that list is plenty. A solution brief is different. Its wording was approved line by line, its boxes carry slot tags that scripts depend on, and it goes to print. There you need to know exactly which objects moved and which words changed, and the only way to know is to record the deck before the edit and compare it with the deck after.

## Snapshot, edit, snapshot, diff

[Figure: Snapshot, edit, snapshot, diff.]

The method is four steps, and only one of them involves Gemini:

- Snapshot: record every object on every slide.
- Edit: run your prompt in the Gemini side panel.
- Snapshot again.
- Diff: list every object whose text, font, size or position changed, and every object added or deleted.

## The script

A *snapshot*, here, is one row per object in a sheet: its slide, object ID, type, alt text tag, position and size, and, for shapes with text, the font, size and text. A *diff* compares the last two snapshots, matching objects by their ID. To set it up, make a sheet with a tab called **Audit** and paste the deck URL into B1. Then open **Extensions › Apps Script**, paste this, save and reload:

    // Bound to a sheet. Put the deck URL in Audit!B1. Menu: Audit > Snapshot / Diff last two.
    function onOpen() {
      SpreadsheetApp.getUi().createMenu('Audit')
        .addItem('Snapshot deck', 'snapshot').addItem('Diff last two snapshots', 'diff').addToUi();
    }
    
    function snapshot() {
      const ss = SpreadsheetApp.getActive();
      const deck = SlidesApp.openByUrl(ss.getSheetByName('Audit').getRange('B1').getValue());
      const rows = [['Slide', 'Object ID', 'Type', 'Tag', 'Left', 'Top', 'Width', 'Height', 'Font', 'Size', 'Text']];
      deck.getSlides().forEach((slide, i) => slide.getPageElements().forEach(el => {
        let font = '', size = '', text = '';
        if (el.getPageElementType() === SlidesApp.PageElementType.SHAPE) {
          const t = el.asShape().getText();
          text = t.asString().trim();
          if (text) { font = t.getTextStyle().getFontFamily() || 'mixed'; size = t.getTextStyle().getFontSize() || 'mixed'; }
        }
        rows.push([i + 1, el.getObjectId(), String(el.getPageElementType()), el.getTitle() || '',
                   Math.round(el.getLeft()), Math.round(el.getTop()), Math.round(el.getWidth()), Math.round(el.getHeight()), font, size, text]);
      }));
      const sh = ss.insertSheet('Snap ' + Utilities.formatDate(new Date(), ss.getSpreadsheetTimeZone(), 'MM-dd HHmmss'));
      sh.getRange(1, 1, rows.length, rows[0].length).setValues(rows);
    }
    
    function diff() {
      const ss = SpreadsheetApp.getActive();
      const snaps = ss.getSheets().filter(s => s.getName().startsWith('Snap ')).sort((x, y) => x.getName() < y.getName() ? -1 : 1).slice(-2);
      if (snaps.length < 2) throw new Error('Take two snapshots first.');
      const [a, b] = snaps.map(s => new Map(s.getDataRange().getValues().slice(1).map(r => [r[1], r])));
      const head = ['Slide', 'Object ID', 'Type', 'Tag', 'Left', 'Top', 'Width', 'Height', 'Font', 'Size', 'Text'];
      const out = [['Slide', 'Object ID', 'Tag', 'Change', 'Before', 'After']];
      a.forEach((r, id) => {
        const n = b.get(id);
        if (!n) { out.push([r[0], id, r[3], 'Deleted', r[10], '']); return; }
        for (let k = 4; k < head.length; k++) if (String(r[k]) !== String(n[k])) out.push([n[0], id, n[3], head[k], r[k], n[k]]);
      });
      b.forEach((n, id) => { if (!a.has(id)) out.push([n[0], id, n[3], 'New object', '', n[10]]); });
      const sh = ss.getSheetByName('Diff') || ss.insertSheet('Diff');
      sh.clearContents().getRange(1, 1, out.length, out[0].length).setValues(out);
    }

An **Audit** menu appears in the sheet. Each snapshot gets its own tab, and **Diff last two snapshots** writes the comparison to a Diff tab: one row per changed field, plus a row for every object that was deleted or is new.

[Figure: A Diff tab after a restyle prompt. Mockup.]

## Reading the diff

Each kind of change in the diff tells you something different. Changed text is where to start, because paraphrase is the most common drift, so compare every changed line with your approved copy. Font and size changes depend on the prompt: a restyle prompt should change them, and a copy prompt shouldn’t. Changes to left, top, width or height mean a box moved, which causes layout shift, so look at the page.
New and deleted objects need the most care. A deleted object loses its object ID and its alt text tag, so if your scripts find boxes by tag, the replacement has to be re-tagged. And the Tag column is the alt text title itself. If you tag boxes like `slot:headline`, the diff tells you which slot changed.
The snapshot has two limits worth knowing. It reads top-level objects only, so the shapes inside a group appear as one group. And it records the style of the text as a whole, shown as “mixed” when a box has more than one font or size.

## Undoing what you didn’t ask for

When the diff shows a change you didn’t want, the fix is ordinary. Gemini’s edits behave like your own, so undo and version history both apply. Undo straight away, or restore the version from before the prompt and rerun it with a tighter instruction. “Do not change any text” and “do not move or resize any object” are both worth stating outright.
If your decks are localized, run the diff on every language version, because a font change that fits English may break German. See localizing a one-pager without breaking the layout (https://svgslid.es/blog/localize-one-pager-google-slides). And if a skill drives the prompt, the diff is how you test the skill: see Gemini skills for messaging recipes (https://svgslid.es/blog/gemini-skills-messaging-recipes).

## What we have tested

We haven’t run the script against a Gemini edit, because whole-deck editing hadn’t reached our account when we wrote this. Google said rollout could take longer than 15 days. The script is written against the SlidesApp reference (https://developers.google.com/apps-script/reference/slides), so run it on copies.
*Update, Nov 2026:* part 1 of our collateral series puts this to work: update Google Slides collateral from one messaging sheet with Gemini (https://svgslid.es/blog/google-slides-collateral-messaging-sheet-gemini).
*Update, Dec 2026:* on December 18, Google began moving Gemini in Slides, including generating and editing whole presentations, to a new model, Gemini Helium (https://workspaceupdates.googleblog.com/2026/12/introducing-gemini-helium-in-google-workspace.html). It’s an extended rollout that may take longer than 15 days. A new model is a good reason to rerun this diff on a copy before you trust prompts that behaved under the old one.

## Rules of thumb

Gemini’s change list tells you what to look at. The diff tells you what happened:

- **Snapshot before every prompt.** You can’t diff against a deck you didn’t record.
- **State what must not change.** “Do not change any text.” “Do not move or resize any object.”
- **Undo what you didn’t ask for.** Then rerun with a tighter prompt.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
