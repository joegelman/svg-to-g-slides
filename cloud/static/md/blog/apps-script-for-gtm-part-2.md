# Gemini can write your scripts now. You still have to read them.

*Nov 23, 2026 · svgslid.es blog*

Gemini in the Apps Script editor is now generally available. Describe the script, review it block by block, fix errors from the log. Then the four scripts part 1 promised: CRM data in, Chat updates out, Gemini to a character budget, a small web app.

## TL;DR
- Gemini in the Apps Script editor writes the script. You review it block by block, like code someone else wrote.
- The Gemini side panel in Apps Script is generally available, rolling out from November 12. It opens on new scripts, or from the Ask Gemini icon in the editor.
- You describe the script, then accept or reject Gemini’s code block by block. Fix errors in the execution log explains a failure and offers a fix.
- Write the prompt like a spec: where the data is, what happens per row, what must never happen.
- Four scripts, with the prompt behind each: CRM pull, Chat post, Gemini drafting to a budget, a read-only web app.

Part 1 (https://svgslid.es/blog/apps-script-for-gtm-part-1) gave you five scripts to paste. Part 2 starts from the other end. As of November 16, you can describe a script in plain language and have Gemini write it, inside the editor. That changes who can write scripts. It doesn’t change who is responsible for what a script does.

## Gemini in the editor

Google made the Gemini side panel in Apps Script generally available (https://workspaceupdates.googleblog.com/2026/11/customize-and-extend-workspace-with-apps-script.html) after a public beta. What it does, per the announcement:

- **Writes from a description.** Gemini reads the files across your open Apps Script project. Keep chatting to add things like a time-based trigger.
- **Proposes code in blocks.** You step through them in the editor and click **Accept** or **Reject** on each, or Accept all and Reject all, before saving.
- **Fixes errors.** Click **Fix errors** in the execution log. Gemini explains the problem and offers a fix you can apply.

It opens automatically on new scripts. Otherwise click the **Ask Gemini** icon at the top right of the editor. Open the editor from **Extensions › Apps Script** in Sheets, Docs or Slides, or at script.new.

[Figure: Review each block before you accept it. Mockup.]

Scripts still run with the permissions of whoever runs them, behind the usual OAuth consent screen. Admins control Gemini here with the existing Apps Script and generative AI settings. Availability: Business and Enterprise Standard and Plus, Google AI Pro and Ultra, Google AI Pro for Education and AI Expanded Access.

## Write the prompt like a spec

A vague prompt gets a script that works on Gemini’s imagined sheet. Name the real one. Every prompt below covers five things:

- **Where the data is:** the tab, the columns, what each column holds.
- **What happens per row,** and which rows to skip.
- **What must never happen:** sending email, deleting rows, overwriting approved cells.
- **Where secrets go:** Script properties, never the code.
- **How it runs:** a menu item, a button, a trigger.

## Review it like someone else wrote it

Someone else did. Before you accept a block, check for:

- A token or key typed into the code.
- `send` where you asked for a draft.
- Writes to a whole range when you meant one column.
- A network call inside a loop over every row. One run stops at 6 minutes.

If you don’t understand a block, reject it and ask again with a narrower prompt. Don’t accept it and hope.

## Script 1: CRM data into Sheets

Part 1 lived inside Google. UrlFetchApp (https://developers.google.com/apps-script/reference/url-fetch/url-fetch-app) lets a script call any web API. The prompt:

    Pull open opportunities from our CRM into the Pipeline tab: account, stage, amount, close date, and the time of the pull. The API token is in Script properties as CRM_TOKEN. Clear old rows first. Never write outside columns A to E. Stop with a clear error if the API doesn't answer 200.

What it should give you, more or less:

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

Keep tokens in Script properties (https://developers.google.com/apps-script/guides/properties). Anyone with edit access to the script can read them, so the sheet should be shared with the people who should have the token, and no one else.

## Script 2: launch updates in a Chat space

A Chat space can take messages from an incoming webhook (https://developers.google.com/workspace/chat/quickstart/webhooks). Create one in the space, then:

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

Run it from the menu, or ask Gemini to add a daily trigger. A webhook URL lets anyone who has it post to the space, so treat it like a password.

## Script 3: Gemini drafts to a character budget

This pairs with `FITS()` from part 1 and the budgets in localizing a one-pager (https://svgslid.es/blog/localize-one-pager-google-slides). The script asks the Gemini API (https://ai.google.dev/api/generate-content) for a shorter line and marks any draft that still runs over.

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

Set `MODEL` to a current model from Google’s model list. The draft column is for drafts. A person moves a line to Approved, and checks it against the facts first.

## Script 4: a read-only messaging page

A function named `doGet` turns a script into a web app (https://developers.google.com/apps-script/guides/web). This one shows approved lines to anyone in your organization, without giving them the sheet.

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

Deploy it from **Deploy › New deployment › Web app**. “Execute as me” means visitors read the sheet with your access, so publish only what everyone may see.

## What we have tested

- **Checked:** all four scripts pass a JavaScript syntax check.
- **Not yet run by us in Apps Script:** any of the four, or the Gemini side panel. The scripts are written against Google’s references, linked above. The CRM endpoint and response shape are placeholders. Run everything on copies first.

## Rules of thumb

- **Write the prompt like a spec.** Data, rows, what must never happen, where secrets live, how it runs.
- **Accept only blocks you understand.** Reject and re-prompt the rest.
- **Keep secrets in Script properties.** Never in the code, and never in the prompt.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace and Apps Script are trademarks of Google LLC.
