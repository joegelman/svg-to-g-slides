# The deck changed. What reps say didn't.

*Aug 4, 2026 · svgslid.es blog*

A launch isn't landed until the people selling it can say it. A short quiz built from the messaging, scored in Sheets, tells you who can, and who needs a second pass.

## TL;DR
- A launch isn’t done until reps can say the new message, and ten questions show who can.
- Since July 30, Help me create in Google Forms can generate a quiz, with correct answers, from a prompt and files.
- The best wrong answers are your own retired lines. They’re plausible because you used to say them.
- Score in Sheets, set a pass mark, and follow up one to one.
- Keep it to ten questions. It checks recall of the message, not product knowledge.

Enablement usually measures attendance: who came to the session, who opened the deck. Attendance is easy to count. It just doesn’t tell you who can say the new message.
Here’s how that plays out. Product marketing ships the new positioning, the deck and the one-pager. Two weeks later, a rep describes the product the old way on a call. The assets changed. The words in people’s mouths didn’t.

## Why a quiz

A ten-question quiz after the enablement session tells you who has the new message and who needs a second pass. Google Forms has done quizzes for years. What’s changed is how fast you can build one.
It’s worth knowing how quizzes fail before building one, because there are three common ways. The wrong answers are so obviously wrong that everyone passes. The questions test details nobody needs to say. Or the results go on a leaderboard, and a check turns into a contest. Both routes below are designed around those three.

## Route 1: let Gemini draft it

On July 30, Google announced that Help me create in Google Forms now generates quizzes (https://workspaceupdates.googleblog.com/2026/07/use-gemini-in-google-forms-to-quickly-create-a-new-quiz.html). You describe the quiz in a prompt and point it at files, including PDFs, and Gemini drafts the questions, sets the quiz settings and marks the correct answers. A prompt that keeps it on the message looks like this:

    Create a 10-question multiple choice quiz for account executives on our new SSO messaging.
    Use only the approved lines in the attached messaging doc as correct answers.
    Each question gets three wrong answers that sound plausible. Do not invent product facts.

Read every question before you send it. Gemini decides what to ask, which means it may test a detail that doesn’t matter, so delete those. Then check every correct answer against the messaging doc, word for word.
Per Google’s post, quiz generation is available on Business Standard and Plus, Enterprise Standard and Plus, and Education Plus.

## Route 2: build it from the messaging sheet

If your messages already live in a sheet, a script gives you exact control, and the place that control matters most is the wrong answers. Generic distractors are easy to spot. Your *retired lines*, the ones the team used before the new message, are not. They’re what the team said last quarter, and they’re exactly what a rep will say if the new message didn’t stick.

[Figure: Approved line becomes the correct answer. Retired lines become the wrong ones.]

To set this up, add a Question column and up to three Retired columns to the Messages tab. Then, in the sheet, open **Extensions › Apps Script** and paste:

    function buildMessagingQuiz() {
      const sheet = SpreadsheetApp.getActive().getSheetByName('Messages');
      const rows = sheet.getDataRange().getValues().slice(1);   // Key, Question, Approved line, Retired 1, Retired 2, Retired 3
      const form = FormApp.create('Messaging check: ' + new Date().toDateString());
      form.setIsQuiz(true);
      rows.filter(r => r[1] && r[2]).forEach(r => {
        const item = form.addMultipleChoiceItem();
        const options = [item.createChoice(r[2], true)]
          .concat(r.slice(3, 6).filter(String).map(t => item.createChoice(t, false)));
        item.setTitle(r[1]).setChoices(shuffle(options)).setPoints(1).setRequired(true);
      });
      form.setDestination(FormApp.DestinationType.SPREADSHEET, SpreadsheetApp.getActive().getId());
      Logger.log(form.getPublishedUrl());
    }
    
    function shuffle(a) {
      for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
      return a;
    }

Run `buildMessagingQuiz`. It creates a quiz form with one question per row, marks the approved line as correct, shuffles the options so the right answer isn’t always first, and sends responses to a new tab in the same spreadsheet. The FormApp reference (https://developers.google.com/apps-script/reference/forms) covers every call it uses.

## Scoring and follow-up

[Figure: Responses land in the sheet with a score. Mockup.]

Responses land in the sheet with a score, which leaves two decisions: where to set the bar, and what to do about the people below it. A pass mark of 8 out of 10 is a reasonable start, and one column applies it:

    =IF(C2>=8,"Pass","Follow up")

Look at the misses by question, not only by person. If half the team picks the same retired line, the message is the problem, not the reps. Then follow up one to one, because a short call teaches more than a public leaderboard. And re-run the quiz whenever a line changes: the old line moves to a Retired column and becomes a wrong answer in the next round.
That handles the three failures. Retired lines make wrong answers that people actually pick. Ten questions, all about lines, keep the quiz on the message. And one-to-one follow-up keeps it a check rather than a contest.

## What we have tested

We haven’t run the script above. It’s written against the FormApp reference, so run it on a copy of your sheet first. We also haven’t tried quiz generation with Help me create, which hadn’t reached our account when we wrote this.

## Rules of thumb

A quiz is only as useful as its wrong answers and what you do with the results:

- **Use retired lines as wrong answers.** They’re what reps will say if the new line didn’t stick.
- **Ask about lines, not details.** Ten questions, all on the message.
- **Follow up one to one.** A miss is a conversation, not a ranking.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
