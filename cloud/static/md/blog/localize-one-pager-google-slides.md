# Translations don't break the copy. They break the layout.

*Jul 31, 2026 · svgslid.es blog*

Translated lines run long, and the page gives way before the words do. The fix is to give every slot a budget per language, draft in Sheets, and catch the overflow there, before it reaches the page.

## TL;DR
- Translated copy breaks the layout before it breaks the meaning. German and French lines often run longer than English, and Japanese is shorter in characters but wider per character.
- Keep one row per slot in Sheets and one column per language, each with its own character budget.
- Draft with the Sheets AI function, which Fill with Gemini runs on and which now works in 11 more languages. A native speaker approves every line.
- Flag anything over budget in the sheet, and fix the length there, never by shrinking type on the page.

Localization usually gets planned as a language problem: find a translator, agree the terms, check the tone. All of that matters. But the first thing that actually breaks is the layout.

## Where it breaks

Consider a one-pager built around its English copy. The headline box is sized for eight words, and the three benefit columns are each sized for two short lines. Then the German version arrives, and three things happen:

- The headline wraps into the subhead below it.
- The benefit columns go uneven, one at two lines and the next at four.
- Someone shrinks the German type to make it fit, and the German page no longer matches anything else in the brand.

You can fix this slide by slide and file by file, every launch, forever. Or you can treat length as data and catch it before it reaches a page. The second way takes one sheet.

## One row per slot

Start by giving every text box on the page a name. We call each box a *slot*, and its name a *key*: `headline`, `subhead`, `benefit_1_title`. The sheet then has one row per key, and each language gets two columns, one for the copy and one for its budget.

[Figure: One row per slot. The German headline is 11 characters over. Mockup.]

The key stays the same in every language, which is what lets anyone, or any script, find the same slot across files. Next to it sits the approved English line. A *budget*, in this context, is the most characters a slot can hold in a given language, at its size and in its font. The simplest way to set one is to fill the box until it looks full, then count. The last column checks each line against its budget:

    =IF(LEN(D2)<=E2,"OK","Over by "&(LEN(D2)-E2))

Budgets differ by language for two reasons. Some languages simply need more letters to say the same thing. And a character count is only a stand-in for width: a Japanese character takes far more room than a Latin *i*. That’s why each language gets measured in its own font rather than borrowing the English number.

## Drafting in the sheet

On July 7, Google announced that Fill with Gemini in Sheets works in 11 more languages (https://workspaceupdates.googleblog.com/2026/07/fill-with-gemini-in-sheets-now-available-in-11-additional-languages.html). Fill with Gemini runs on the AI function (https://support.google.com/docs/answer/15877199), which means you can call it directly and write the budget into the prompt itself:

    =AI("Translate this product marketing line into German. Keep it under "&E2&" characters. Plain, specific, no exclamation marks.", B2)

A machine draft is fast, but it’s still a draft, and three habits keep it that way. First, a native speaker who knows the product approves every line, because machine drafts miss product terms and register. Second, keep a glossary tab of product names, feature names and terms you never translate, and paste the relevant ones into the prompt. Third, keep draft and approved lines in separate columns. A formula can recalculate at any time. An approved line must not, so paste approved lines as values.

## Fixing overflow

[Figure: One headline, four languages, one box. Budgets are set per language.]

When a line comes back over budget, shorten the line. Don’t shrink the font for one language. A German headline set smaller than the English one breaks the type system you built for every other asset, and readers notice.
Shortening usually works in one of three ways. If three languages run over, the English line is too long for the layout, so write a shorter source line. If the headline genuinely needs the room, allow a two-line headline in the layout and budget for two lines in every language. And long German compounds can often be split with your translator, or replaced with a shorter term from the glossary.
That covers all three breaks from the start of this post. A wrapping headline and uneven columns show up as Over in the sheet before anything reaches the page, and nobody shrinks the type, because the line is fixed first.

## Fonts and spacing

Length isn’t the only thing that changes between languages. Your brand font may not cover every script: Overpass, our own headline font, has no Japanese glyphs. Pick a fallback per language and record it in the sheet, so everyone uses the same one. Google Fonts has Noto families for most scripts. Then re-measure the budgets in the fallback font, since a new font means new widths.
Check letter spacing too. A tracked-out all-caps eyebrow can look right in English and wrong in a script with no capitals, so set tracking per language.

## From sheet to files

With approved lines in the sheet, the files themselves are straightforward. Make a copy of the finished English file for each language, keeping page size, layout and slot names identical, and name every copy the same way, like `One-pager - Relay - de-DE`.
Then paste the approved lines in slot by slot. If you tag each text box with its key in the alt text title, a script can do this for every language at once. Either way, look at every page after the copy lands. A character count is an estimate, and line breaks still surprise.
Logos and icons shouldn’t change between languages at all. Keep them as vectors so one file serves every version: see how to add a logo to Google Slides as an editable SVG (https://svgslid.es/guides/svg-logos-icons-google-slides).

## What we have tested

We’ve checked the LEN-based fit formula in Sheets. We haven’t checked translation quality from the AI function in each of the 11 new languages. Google’s post lists them, and every draft should be treated as a draft.
*Update, Nov 2026:* the slot-and-sync approach mentioned above is now written up in full in Update Google Slides collateral from one messaging sheet with Gemini (https://svgslid.es/blog/google-slides-collateral-messaging-sheet-gemini).

## Rules of thumb

Length is a layout problem, so solve it where the layout’s limits are written down:

- **Budget per language.** Measure each slot in each language, in that language’s font.
- **Fix length in the sheet.** Shorten the line. Never shrink the type for one language.
- **Treat machine drafts as drafts.** A native speaker who knows the product approves every line.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
