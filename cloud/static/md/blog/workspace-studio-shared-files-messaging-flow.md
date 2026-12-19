# Workspace Studio won't run on shared files. Design around it.

*Oct 13, 2026 · svgslid.es blog*

Studio flows fail on shared drives, shared folders and IMPORTRANGE, and messaging sheets are shared by definition. The way around it is two sheets: a shared one for people, and a private one for the flow.

## TL;DR
- Messaging sheets are shared by definition, and Studio flows fail on shared files, so point the flow at a private mirror instead.
- Google’s Studio guide says flows fail on Shared Drives, shared folders and sheets with IMPORTRANGE, and files must be private to you.
- Keep the team’s messaging sheet shared, and mirror it to a private sheet the flow owner owns, with a short script.
- The flow watches the private sheet, asks Gemini what changed and which assets it touches, and posts to Chat.
- October’s nested conditionals let one flow route headline changes and proof changes to different people.

Here’s the flow every product marketing team wants. When the messaging sheet changes, tell the team what changed and which assets need updating. Workspace Studio has a starter for “when a sheet changes”, and steps to ask Gemini and notify a Chat space. On paper it’s a five-minute build.

## Why it fails

In practice it fails on the first file. Google’s getting-started guide (https://support.google.com/workspace-studio/answer/16444479) lists the restrictions: flows fail if you use Shared Drives, shared folders or spreadsheets with the IMPORTRANGE function, and files must be private to you.
That rules out the one file the flow was meant to watch. A messaging sheet exists so a team can work on it together, and a messaging sheet that only one person can see isn’t really a messaging sheet.

## Two sheets

The way around it is to give people and the flow different files. The team keeps the shared sheet, and the flow watches a private copy that a short script keeps up to date.

[Figure: People edit the shared sheet. The flow only ever touches the private copy.]

The shared sheet is where the team writes and approves lines, and it stays in your shared drive or folder. The private sheet is owned by the flow owner, shared with nobody, and kept in My Drive, and it holds a copy of the Messages tab. Between them sits the *mirror script*, which runs from the shared sheet and writes values into the private one. It writes values only, with no IMPORTRANGE, because IMPORTRANGE is one of the things the flow can’t handle.
In the shared sheet, open **Extensions › Apps Script** and paste:

    // In the SHARED messaging sheet. Copies the Messages tab into a private sheet that the Studio flow watches.
    const PRIVATE_ID = 'paste-the-private-sheet-id';
    
    function mirrorMessages() {
      const src = SpreadsheetApp.getActive().getSheetByName('Messages').getDataRange().getValues();
      const dst = SpreadsheetApp.openById(PRIVATE_ID).getSheetByName('Messages');
      const old = dst.getDataRange().getValues();
      if (JSON.stringify(old) === JSON.stringify(src)) return;   // write only when something changed
      dst.clearContents();
      dst.getRange(1, 1, src.length, src[0].length).setValues(src);
    }
    
    // Run once to mirror every 15 minutes.
    function installMirror() {
      ScriptApp.newTrigger('mirrorMessages').timeBased().everyMinutes(15).create();
    }

Run `installMirror` once, as the flow owner. The script runs with that person’s access, which is what allows it to write to their private sheet.

## The flow

With the private sheet in place, the flow itself is the five-minute build it was supposed to be:

- Starter: when a sheet changes. Pick the private sheet and, if you like, only the Approved line column.
- Step: ask Gemini. “List the messaging rows that changed. For each, give the key, the old and new line, and the assets in its Used in column.”
- Step: notify the launch space in Chat with Gemini’s answer.

[Figure: What the launch space sees. Mockup.]

On October 9, Google added nested conditionals and new search steps (https://workspaceupdates.googleblog.com/2026/10/new-logic-and-search-steps-in-workspace-Studio-help-expand-automation-capabilities.html) to Studio, which lets one flow route changes to the right person. Use a condition on row type: headline and positioning changes go to the PMM lead, and proof changes go to whoever owns the proof library (https://svgslid.es/blog/customer-proof-points-expiry-google-sheets).

## Limits to plan for

The workaround has costs, and it’s better to know them up front. The first is delay. A 15-minute mirror plus the flow’s own timing is fine for messaging and wrong for anything urgent. The script does only write when the Messages tab has actually changed, though, so the flow doesn’t fire every 15 minutes regardless.
The second is ownership. The private sheet and the flow both belong to one person, so write down who that is, and what happens when they leave. Studio also has per-user usage limits that depend on your plan. And if an older flow uses an Ask a Gem step, it will stop working as Gems are phased out. See turning your messaging recipes into Gemini skills (https://svgslid.es/blog/gemini-skills-messaging-recipes) for what replaces it.
For the meeting side of the same idea, see logging objections per slide from Meet notes (https://svgslid.es/blog/google-meet-notes-screenshots-slide-objections).
*Update, Dec 2026:* since December 14, any action step in a Studio flow can require your approval (https://workspaceupdates.googleblog.com/2026/12/more-control-over-workspace-studio-flows-with-per-step-approvals-custom-Gmail-label-triggers-and-webhook-headers.html). Turn on **My approval required** in the step’s settings and the flow pauses there each time until you respond, on the Studio Approvals page or in Chat if notifications are on. On this flow it belongs on the Chat step, so nobody announces a changed line before you’ve read Gemini’s summary.

## What we have tested

We haven’t run the mirror script and the flow together. The script is written against the Apps Script reference. Test on copies.

## Rules of thumb

The restriction is about files, so the fix is about files:

- **Share the sheet people edit.** Keep the one the flow watches private.
- **Copy values, not formulas.** IMPORTRANGE breaks the flow. A script that writes values doesn’t.
- **Name the flow’s owner.** And write down what happens when they leave.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
