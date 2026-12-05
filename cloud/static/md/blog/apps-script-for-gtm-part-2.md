# Gemini can write your scripts now. You still have to read them.

*Nov 23, 2026 · svgslid.es blog*

Gemini in the Apps Script editor is now generally available: describe a script, review it block by block, fix errors from the log. This post covers how to prompt and review it, then the four scripts part 1 promised: CRM data in, Chat updates out, Gemini drafting to a character budget, and a small web app.

## TL;DR
- Gemini in the Apps Script editor writes the script. You still review it block by block, the way you’d review code someone else wrote.
- The Gemini side panel in Apps Script is generally available, rolling out from November 12. It opens on new scripts, or from the Ask Gemini icon in the editor.
- You describe the script, then accept or reject Gemini’s code block by block, and Fix errors in the execution log explains a failure and offers a fix.
- A good prompt reads like a spec: where the data is, what happens per row, and what must never happen.
- The four scripts each come with the prompt behind them: a CRM pull, a Chat post, Gemini drafting to a budget, and a read-only web app.

Part 1 (https://svgslid.es/blog/apps-script-for-gtm-part-1) gave you five scripts to paste. Part 2 starts from the other end. As of November 16, you can describe a script in plain language and have Gemini write it, inside the editor.
That changes who can write scripts. It doesn’t change who is responsible for what a script does, and most of this post is about the gap between those two things.

## Gemini in the editor

After a public beta, Google made the Gemini side panel in Apps Script generally available (https://workspaceupdates.googleblog.com/2026/11/customize-and-extend-workspace-with-apps-script.html). The panel does three things. It writes from a description, reading the files across your open Apps Script project, and you can keep chatting to add things like a time-based trigger. It proposes code in blocks, which you step through in the editor, clicking **Accept** or **Reject** on each one, or Accept all and Reject all, before you save. And when a run fails, **Fix errors** in the execution log has Gemini explain the problem and offer a fix you can apply.
The panel opens automatically on new scripts. Otherwise, click the **Ask Gemini** icon at the top right of the editor. You reach the editor itself from **Extensions › Apps Script** in Sheets, Docs or Slides, or at script.new.

[Figure: Review each block before you accept it. Mockup.]

Nothing about the security model changes. Scripts still run with the permissions of whoever runs them, behind the usual OAuth consent screen, and admins control Gemini here with the existing Apps Script and generative AI settings. It’s available on Business and Enterprise Standard and Plus, Google AI Pro and Ultra, Google AI Pro for Education and AI Expanded Access.

## A prompt is a spec

Gemini can only write against the sheet you describe. Give it a vague prompt and you get a script that works perfectly on a sheet that exists only in Gemini’s imagination. So name the real one. Every prompt below covers the same five things:

- Where the data is: the tab, the columns, and what each column holds.
- What happens per row, and which rows to skip.
- What must never happen: sending email, deleting rows, overwriting approved cells.
- Where secrets go: Script properties, never the code.
- How it runs: a menu item, a button or a trigger.

## Reviewing what it writes

Review Gemini’s code the way you’d review code someone else wrote, because someone else did. Before you accept a block, look for four things in particular:

- A token or key typed into the code.
- `send` where you asked for a draft.
- Writes to a whole range when you meant one column.
- A network call inside a loop over every row. One run stops at 6 minutes.

If you don’t understand a block, reject it and ask again with a narrower prompt. Accepting it and hoping is how a script ends up doing something nobody asked for.

## Script 1: CRM data into Sheets

Everything in part 1 lived inside Google. UrlFetchApp (https://developers.google.com/apps-script/reference/url-fetch/url-fetch-app) is what lets a script reach outside it and call any web API, which makes your CRM the obvious first target. Here is the prompt:

    Pull open opportunities from our CRM into the Pipeline tab: account, stage, amount, close date, and the time of the pull. The API token is in Script properties as CRM_TOKEN. Clear old rows first. Never write outside columns A to E. Stop with a clear error if the API doesn't answer 200.

And here is roughly what it should give you:

    // Pulls open opportunities from your CRM into the Pipeline tab.
    // Set CRM_TOKEN in Project Settings > Script properties. Never paste a token into code.
    const CRM_URL = 'https://api.your-crm.example/v1/opportunities?status=open';
    
    function pullPipeline() {
      const token = PropertiesService.getScriptProperties().getProperty('CRM_TOKEN');
      const res = UrlFetchApp.fetch(CRM_URL, {
        headers: { Authorization: 'Bearer ' + token },
        muteHttpExceptions: true,
      });
      if (res.getResponseCode() !== 200) {
        throw new Error('CRM answered ' + res.getResponseCode() + ': ' + res.getContentText().slice(0, 200));
      }
      // Map the fields to your CRM's response. This shape is an example.
      const rows = JSON.parse(res.getContentText()).data
        .map(o => [o.account, o.stage, o.amount, o.close_date, new Date()]);
      const sh = SpreadsheetApp.getActive().getSheetByName('Pipeline');
      if (sh.getLastRow() > 1) sh.getRange(2, 1, sh.getLastRow() - 1, 5).clearContent();
      if (rows.length) sh.getRange(2, 1, rows.length, 5).setValues(rows);
    }

Two decisions in that code are worth noticing. `muteHttpExceptions` makes the fetch hand back the response even when the CRM returns an error, so the script can stop with the CRM’s own message instead of a generic one. And the old rows are cleared before the new ones are written, so an opportunity that closed since the last pull doesn’t linger in the tab.
The token lives in Script properties (https://developers.google.com/apps-script/guides/properties), not in the code. Anyone with edit access to the script can read it there, though, which means the sheet should be shared with the people who should have the token, and nobody else.

## Script 2: launch updates in a Chat space

A Chat space can take messages from an incoming webhook (https://developers.google.com/workspace/chat/quickstart/webhooks), a private URL that posts whatever you send it into the space. Create one in the space, then prompt:

    Post every row on the Launch tab whose status (column D) is "Ready to announce" to our Chat space, one bullet per row with item, detail and owner. The webhook URL is in Script properties as CHAT_WEBHOOK. Do nothing if no rows are ready.

    // Posts rows marked "Ready to announce" to a Google Chat space through an incoming webhook.
    // Set CHAT_WEBHOOK in Script properties.
    function postLaunchUpdate() {
      const sh = SpreadsheetApp.getActive().getSheetByName('Launch');
      const rows = sh.getDataRange().getValues().slice(1)
        .filter(r => r[3] === 'Ready to announce');              // A item, B detail, C owner, D status
      if (!rows.length) return;
      const text = '*Launch update*\n' + rows.map(r => '• ' + r[0] + ': ' + r[1] + ' (' + r[2] + ')').join('\n');
      UrlFetchApp.fetch(PropertiesService.getScriptProperties().getProperty('CHAT_WEBHOOK'), {
        method: 'post',
        contentType: 'application/json; charset=UTF-8',
        payload: JSON.stringify({ text: text }),
      });
    }

The script filters on the status column first and returns early when nothing is ready, so running it on a quiet day posts nothing. Run it from the menu, or ask Gemini to add a daily trigger. Treat the webhook URL like a password, because anyone who has it can post to the space.

## Script 3: Gemini drafts to a character budget

This one pairs with `FITS()` from part 1 and the budgets in localizing a one-pager (https://svgslid.es/blog/localize-one-pager-google-slides). Instead of asking Gemini in the editor, the script calls the Gemini API (https://ai.google.dev/api/generate-content) itself, once per line, and asks for a shorter version that fits:

    For each row on the Copy tab with an approved line (B) and no draft (D), ask the Gemini API to rewrite the line under the budget in C, keeping every fact and adding none. Write the result to D. If it's still over budget, prefix it with OVER and the length. Never touch columns A to C. The API key is in Script properties as GEMINI_KEY.

    // Drafts a shorter version of each line, held to its character budget, with the Gemini API.
    // Set GEMINI_KEY in Script properties. Copy tab: A key, B approved line, C budget, D draft.
    const MODEL = 'paste-a-current-gemini-model-id';
    
    function draftToBudget() {
      const sh = SpreadsheetApp.getActive().getSheetByName('Copy');
      if (sh.getLastRow() < 2) return;
      const data = sh.getRange(2, 1, sh.getLastRow() - 1, 4).getValues();
      data.forEach((r, i) => {
        if (!r[1] || r[3]) return;                                   // skip empty lines and existing drafts
        const draft = ask('Rewrite this product marketing line in under ' + r[2] + ' characters. ' +
          'Keep every fact. Add no claims. Plain words. Return only the line.\n\n' + r[1]);
        sh.getRange(i + 2, 4).setValue(draft.length <= r[2] ? draft : 'OVER ' + draft.length + ': ' + draft);
      });
    }
    
    function ask(prompt) {
      const url = 'https://generativelanguage.googleapis.com/v1beta/models/' + MODEL + ':generateContent';
      const res = UrlFetchApp.fetch(url, {
        method: 'post',
        contentType: 'application/json',
        headers: { 'x-goog-api-key': PropertiesService.getScriptProperties().getProperty('GEMINI_KEY') },
        payload: JSON.stringify({ contents: [{ parts: [{ text: prompt }] }] }),
      });
      return JSON.parse(res.getContentText()).candidates[0].content.parts[0].text.trim();
    }

Notice what the script refuses to do. It skips any row that already has a draft, so running it twice never overwrites a draft someone is working on. And when the model’s answer still runs over, it doesn’t trim the line to fit. It marks it OVER with the length, so a person sees the problem instead of a silently cut sentence.
Set `MODEL` to a current model from Google’s model list. The draft column is only ever for drafts. A person moves a line to Approved, and checks it against the facts first.

## Script 4: a read-only messaging page

The last script turns a sheet into a page. A function named `doGet` makes a script into a web app (https://developers.google.com/apps-script/guides/web), and this one shows approved lines to anyone in your organization without giving them the sheet:

    Make a web app that shows every row on the Messages tab whose status (column E) is Approved: key and line, as a simple table. Escape the text. Read-only. Execute as me, visible to anyone in our organization.

    // A read-only page of approved messaging. Deploy > New deployment > Web app.
    // Execute as: Me. Who has access: anyone in your organization.
    const SHEET_ID = 'paste-your-sheet-id';
    
    function doGet() {
      const rows = SpreadsheetApp.openById(SHEET_ID).getSheetByName('Messages')
        .getDataRange().getDisplayValues()
        .filter((r, i) => i > 0 && r[4] === 'Approved');               // A key, B line, E status
      const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
      const html = '<h1>Approved messaging</h1><table>' +
        rows.map(r => '<tr><td>' + esc(r[0]) + '</td><td>' + esc(r[1]) + '</td></tr>').join('') + '</table>';
      return HtmlService.createHtmlOutput(html).setTitle('Approved messaging');
    }

The escaping step matters more than it looks. Without it, a cell that happens to contain a stray angle bracket would be read as HTML and break the page.
Deploy it from **Deploy › New deployment › Web app**. “Execute as me” means visitors read the sheet with your access, so publish only what everyone may see.

## What we have tested

All four scripts pass a JavaScript syntax check. We haven’t run any of them in Apps Script, and we haven’t used the Gemini side panel. The scripts are written against Google’s references, linked above, and the CRM endpoint and response shape are placeholders. Run everything on copies first.

## Rules of thumb

Gemini makes writing a script faster. These keep the faster script safe:

- **Write the prompt like a spec.** Data, rows, what must never happen, where secrets live, how it runs.
- **Accept only blocks you understand.** Reject and re-prompt the rest.
- **Keep secrets in Script properties.** Never in the code, and never in the prompt.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace and Apps Script are trademarks of Google LLC.
