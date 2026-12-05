# Every deck has a slide that loses the room. Find it.

*Aug 12, 2026 · svgslid.es blog*

Meet notes now capture the slide on screen. Log each objection against that slide, and the weak spots in your deck show up within a week.

## TL;DR
- Objections tend to cluster on a few slides, and call notes rarely say which ones.
- Since August 3, Meet’s Take notes for me can embed screenshots of presented content, such as slides, in the notes doc.
- That ties what was said to the slide on screen, so you can log each objection with the slide it came up on.
- A simple Objections tab plus COUNTIFS shows which slides draw pushback.
- Presenters are notified and can turn capture off. Tell prospects notes are being taken.

Every sales deck has a slide that loses the room. The usual way to find it is to ask the reps, and the reps will tell you about the call: the prospect who pushed back on price, the one who didn’t believe the security story. What they rarely remember is which slide was up at the time.

## Notes without slides

Call notes have the same gap. They say “pricing concern” or “asked about SSO”, and almost never which slide prompted it. So when product marketing asks which part of the deck isn’t working, the honest answer is a guess.
That changed on August 3, when Google started including screenshots of presented content in Meet’s meeting notes (https://workspaceupdates.googleblog.com/2026/08/visual-screenshots-now-included-in-Google-Meet-meeting-notes.html). If you present during a call with **Take notes for me** on, Gemini can capture slides, charts and diagrams into the notes document, next to the summary. For the first time, the notes know which slide was on screen.

[Figure: Meeting notes with a captured slide. Mockup.]

## Before the call

A little preparation makes the screenshots much easier to use. Present from Slides inside Meet, since the screenshots cover presented content. Number your slides and give each a short title, on the slide or in the speaker notes, because a screenshot is far quicker to log when the slide says “7 · Pricing”.
And tell the prospect that notes are being taken. Meet notifies the presenter that Gemini may capture screenshots, and the feature can be turned off from the notes panel. Admins can also require consent before notes start.

## After the call

Once the call is over, open the notes doc and add one row per objection to an Objections tab in your deck-feedback sheet.

[Figure: One row per objection, keyed to the slide. Mockup.]

Each row needs four things. The slide, by the number and title from the screenshot. The objection, in one plain sentence, like “Thinks SSO costs extra”. A category from a short fixed list: price, security, fit, proof, competitor, timing. And, if the notes have them, the prospect’s own words.
Gemini in the Docs side panel can draft these rows for you from the notes. Ask for a table with those columns, then check each row against the notes before you paste it in.

## Finding the pattern

The log is only useful once you count it. On a Summary tab, list the slides and count the objections against each one:

    =COUNTIFS(Objections!C:C, A2)

Add a colour scale to the count column and you have a heat map of the deck. After ten calls the pattern is usually obvious: one or two slides draw most of the pushback.

[Figure: Objections per slide after ten calls. Illustrative numbers.]

Then read the hot slides with the quotes next to them. More often than you’d expect, the fix is a missing proof point or an unclear line rather than a missing feature, which makes it a product marketing fix.

## Automating the log

Logging by hand works, but it’s the kind of job that gets skipped in a busy week. Workspace Studio has a starter that runs when a meeting transcript is ready, and steps that can ask Gemini and add rows to a sheet, so in principle a flow could write the Objections tab for you. There’s a catch. Google’s starter guide (https://support.google.com/workspace-studio/answer/16765661) notes that this starter fires on the transcript, not on Gemini’s notes, so whether a flow can see the slide screenshots is something to test. We haven’t yet.

## What we have tested

We’ve checked the COUNTIFS summary formula in Sheets. We haven’t checked screenshot capture itself, which was rolling out when we wrote this. Its availability depends on your Workspace edition and admin settings.

## Rules of thumb

A screenshot turns an anecdote into a data point, as long as it gets logged:

- **Log the slide with the objection.** A complaint without a slide number can’t be fixed.
- **Count by slide, read by quote.** The count finds the slide. The quotes say what’s wrong with it.
- **Tell prospects notes are on.** Every call, before you present.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
