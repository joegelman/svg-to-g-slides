# Launch work is the same five chores on repeat. Script them.

*Nov 10, 2026 · svgslid.es blog*

Five short scripts turn a sheet into a launch control panel: a copy-length formula, one deck per account, follow-up drafts, a Monday digest and a change log. Slides, code and a cheat sheet included.

## TL;DR
- Most repeated launch chores need a short script, not a developer. Apps Script is JavaScript that already runs inside Workspace: open a sheet, then choose Extensions › Apps Script.
- The five scripts are FITS() for copy length, buildDecks(), draftFollowUps(), a Monday trigger and an onEdit change stamp.
- A script can hurt you in three ways: it sends, it overwrites, or it runs with your access. Each script here is built against one of them.
- The slides are embedded below, with a two-page cheat sheet. Part 2 connects scripts to outside APIs.

From the outside, launch work looks like strategy. From the inside, a lot of it is the same few moves on repeat: copy a deck, change the company name, paste a line from a sheet, draft the same email twenty times. None of that needs a developer. It needs a few short scripts.
*Apps Script* is JavaScript that runs inside Google Workspace. It’s already in your account and needs no server. This first part covers five scripts a product marketer can run this week. The deck below walks through them, the post has the code to copy, and the cheat sheet fits all of it on two pages.

Download the cheat sheet (PDF) (https://svgslid.es/static/blog/files/apps-script-for-gtm-part-1-cheat-sheet.pdf)

Make a copy (https://docs.google.com/presentation/d/1MW2JGarOCNQnrnOQB96S4jwry3sLnud6JhM42LrvjK0/copy)
Present full screen (https://docs.google.com/presentation/d/1MW2JGarOCNQnrnOQB96S4jwry3sLnud6JhM42LrvjK0/present)

## Where scripts live

Open any Google Sheet and choose **Extensions › Apps Script**. That opens a script *bound* to the sheet, which means it can add menus to that sheet and react when someone edits it. Standalone scripts live at script.google.com instead, and they suit jobs that span many files. Everything in this post is bound to a sheet.

## Three ways a script can hurt you

A script does exactly what it says, as many times as there are rows. That’s the whole point, and it’s also the risk. In practice it goes wrong in three ways:

- It sends when you meant to draft, and twenty customers get an email with `{{Company}}` still in it.
- It overwrites when you meant to copy, and the template now says “Acme” on every slide.
- It runs with your access. Anything you can open, it can change, for anyone who runs it as you.

Each script below is built to avoid one of these, and the last section (https://svgslid.es#safety) comes back to them.

## A GTM menu first

Start with a menu, so the other scripts have somewhere to live that isn’t the editor:

    function onOpen() {
      SpreadsheetApp.getUi()
        .createMenu('GTM')
        .addItem('Build account decks', 'buildDecks')
        .addItem('Draft follow-ups', 'draftFollowUps')
        .addToUi();
    }

- Paste the code and click **Save**.
- Pick a function in the toolbar dropdown and click **Run**.
- The first run asks for permission. Read what it asks for, then allow.
- Reload the sheet. The **GTM** menu appears next to Help.

## 1. A formula that checks copy length

A function marked `@customfunction` works in a cell like any built-in formula. This one compares a line with its character budget, so an overflow shows up in the sheet before it ever reaches a slide. It’s the check behind localizing a one-pager without breaking the layout (https://svgslid.es/blog/localize-one-pager-google-slides).

    /**
     * Says whether a line fits its character budget.
     * @customfunction
     */
    function FITS(text, budget) {
      const n = String(text).length;
      return n <= budget ? 'OK' : 'Over by ' + (n - budget);
    }

In a cell, that’s `=FITS(D2, E2)`. Google’s custom functions guide (https://developers.google.com/apps-script/guides/sheets/functions) covers what custom functions can and can’t do.

## 2. One deck per account

This is the script that saves the most hours. Put tokens like `{{Company}}`, `{{Pain}}` and `{{Champion}}` on your template slides, and give the Accounts tab column headers that match. One run then copies the template for every row and fills in the tokens.

    const TEMPLATE_ID = 'paste-your-template-deck-id';
    
    function buildDecks() {
      const [head, ...rows] = SpreadsheetApp.getActive()
        .getSheetByName('Accounts').getDataRange().getValues();
      rows.forEach(row => {
        const copy = DriveApp.getFileById(TEMPLATE_ID)
          .makeCopy('Pitch - ' + row[0]);
        const deck = SlidesApp.openById(copy.getId());
        head.forEach((key, i) =>
          deck.replaceAllText('{{' + key + '}}', String(row[i])));
      });
    }

Note that it copies first and edits the copy, which is the guard against the second risk. Logos and icons on the template should be vectors, so every copy stays sharp. Here’s how to add a logo to Google Slides as an editable shape (https://svgslid.es/guides/svg-logos-icons-google-slides).

## 3. Follow-ups as drafts

Rows marked Ready on a Follow-ups tab become Gmail drafts. Nothing is sent: a person reads every draft and clicks Send, which is the guard against the first risk.

    // Columns: Name, Email, Company, Status
    function draftFollowUps() {
      const rows = SpreadsheetApp.getActive()
        .getSheetByName('Follow-ups').getDataRange().getValues();
      rows.slice(1).filter(r => r[3] === 'Ready').forEach(r => {
        const body = 'Hi ' + r[0] + ',\n\nThanks for the time today.';
        GmailApp.createDraft(r[1], 'Next steps for ' + r[2], body);
      });
    }

## 4. A Monday digest

A *time-driven trigger* runs a function on a schedule, even with the sheet closed. Run `installWeekly` once to set it up. From then on, the digest checks the Days left column of a proof library (https://svgslid.es/blog/customer-proof-points-expiry-google-sheets) and emails you whatever expires within 30 days.

    function installWeekly() {
      ScriptApp.newTrigger('weeklyDigest').timeBased()
        .onWeekDay(ScriptApp.WeekDay.MONDAY).atHour(9).create();
    }
    
    // Proof tab: column G holds days left.
    function weeklyDigest() {
      const rows = SpreadsheetApp.getActive()
        .getSheetByName('Proof').getDataRange().getValues();
      const soon = rows.filter(r => r[6] >= 0 && r[6] < 30);
      if (!soon.length) return;
      MailApp.sendEmail(Session.getEffectiveUser().getEmail(),
        soon.length + ' proof points expire within 30 days',
        soon.map(r => r[1] + ': ' + r[0]).join('\n'));
    }

Google’s triggers guide (https://developers.google.com/apps-script/guides/triggers) lists every kind of trigger.

## 5. A stamp on every messaging change

`onEdit` is a *simple trigger*: name a function that, and it runs on every edit, with no setup. This one writes the time into column I whenever a row on the Messages tab changes.

    // Stamps column I when a row on Messages changes.
    function onEdit(e) {
      const sheet = e.range.getSheet();
      if (sheet.getName() !== 'Messages') return;
      if (e.range.getRow() === 1) return;
      sheet.getRange(e.range.getRow(), 9).setValue(new Date());
    }

## Test small

Before any of these touch real files, run them against something small:

    function testFits() {
      console.log(FITS('SSO on every plan', 24));
      // OK
      console.log(FITS('Links that expire when you say so', 24));
      // Over by 9
    }

Run the test function from the editor. `console.log` output shows in the execution log, and **View › Executions** lists every run.

## The three risks, handled

Back to the three ways a script can hurt you. Sending instead of drafting can’t happen with `draftFollowUps()`, because it only creates drafts, and a person reads each one and clicks Send. Overwriting instead of copying can’t happen with `buildDecks()` either: it copies the template first and fills in the copy, so the template is never edited.
The third risk, running with your access, is the one code can’t remove. A script runs as whoever runs it, so read the permission screen, which lists exactly what the script can touch.
Test on copies of real files. Quotas also apply: one run stops at 6 minutes, and email has daily limits. Google’s quotas page (https://developers.google.com/apps-script/guides/services/quotas) has the numbers.

 (https://svgslid.es/static/blog/files/apps-script-for-gtm-part-1-cheat-sheet.pdf)
**The cheat sheet.** Two pages: where scripts live, how to run them, all five superpowers with code, and the safety checklist. Print it, or keep it next to the editor.
Download the PDF (https://svgslid.es/static/blog/files/apps-script-for-gtm-part-1-cheat-sheet.pdf)

## Part 2: talk to everything else

Part 1 stays inside your Google account. Part 2 reaches out of it, in four directions:

- **UrlFetchApp** to pull CRM and product data into Sheets.
- Launch updates posted to a Google Chat space.
- Gemini, called from a script, drafting copy to a character budget.
- A tiny internal web app with `doGet()`.

*Update, Nov 2026:* part 2 is out (https://svgslid.es/blog/apps-script-for-gtm-part-2), with all four.

## What we have tested

We’ve checked that `FITS()` returns OK and Over by 9 for the two test lines above, running it in JavaScript outside Apps Script, and that every snippet passes a JavaScript syntax check.
We haven’t yet run the menu, deck, draft, trigger and onEdit scripts in Apps Script ourselves. They’re written against Google’s Apps Script reference (https://developers.google.com/apps-script/reference), so run them on copies first.
More builds on the same sheet: update collateral from one messaging sheet (https://svgslid.es/blog/google-slides-collateral-messaging-sheet-gemini), Workspace Studio flows on shared files (https://svgslid.es/blog/workspace-studio-shared-files-messaging-flow), and diffing Gemini’s deck edits (https://svgslid.es/blog/audit-gemini-whole-deck-edits-google-slides).

## Rules of thumb

A script repeats whatever you tell it, so make the safe version the only version:

- **Draft, never send.** A person clicks Send on anything that leaves the company.
- **Copy, never overwrite.** Templates and source files stay untouched.
- **Test on copies.** Real files get a script only after it has run cleanly on a copy.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace and Apps Script are trademarks of Google LLC.
