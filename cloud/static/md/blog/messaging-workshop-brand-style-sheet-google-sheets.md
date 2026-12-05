# The messaging sheet is the easy half. Write down what feeds it.

*Nov 9, 2026, updated Nov 10 · svgslid.es blog*

A form collects the workshop answers, and one sheet turns them into 17 lines of messaging. A second sheet holds the brand's colours, type and voice in a form that scripts and Gems can read.

## TL;DR
- Most messaging problems start upstream of the deck: briefs invented per asset, and a brand that lives in someone’s head. Write both down in sheets.
- A messaging workshop runs as a Google Form: 38 questions in 11 sections, built by script from one tab.
- Answers feed a five-level messaging architecture of 17 lines. Those lines are the briefs Gemini writes every slot from.
- Icons and UI mockups live in two library decks of native shapes. Asset decks pull from them by tag.
- Page recipes from seven live pages give a formula for each block of a solution or product page.
- A brand style sheet holds colours, type, voice and personality, and exports itself as one cell of text.
- Roles tie the two sheets together, so a script can set fonts and colours on tagged text boxes.
- The worked example fills all of it in for SVG to Slides.

A messaging sheet that pushes lines into every deck sounds like the whole job. It’s the easy half. Part 1 (https://svgslid.es/blog/google-slides-collateral-messaging-sheet-gemini) built that sheet and showed how its lines reach Google Slides™ assets, and along the way it quietly assumed the briefs were already written.
They usually aren’t. Upstream of the deck, three things go wrong:

- Briefs get invented per asset. Each one-pager restates the product from scratch, because there’s no agreed list of messages to take from.
- The brand lives in someone’s head. Fonts, colours and voice are known to two people, everyone else guesses, and a script can’t guess at all.
- Graphics are pasted pictures. Icons and product screens go in as images, so they can’t be recoloured or updated with the copy.

## What part 2 adds

This part covers what comes before and beside the messaging sheet. A workshop, run as a Google Form, collects the raw material. A *messaging architecture*, five levels of message drafted from the workshop answers, supplies the briefs for the Messages tab. A brand style sheet puts colours, type, layout, logo, imagery, voice and personality in one Google Sheets™ file that scripts, agents and Gems can read. Icon and UI libraries hold master decks of native shapes for asset decks to pull from. Page recipes give block formulas taken from seven live solution and product pages. And a worked example fills all of it in for SVG to Slides.

[Figure: The messaging sheet carries the words. The style sheet carries how they look and sound.]

## The workshop, as a form

A messaging workshop is a set of questions asked in a fixed order, which is exactly what a form is good at. People answer on their own time, the answers land in one row, and nobody has to take notes.

[Figure: One section of the workshop form. Mockup.]

Ours has 38 questions in 11 sections:

- **Company and focus.** What it is, in one sentence. Where it should be in two years.
- **Market.** The category you are in, what you get mistaken for, and the alternatives a buyer weighs.
- **Champion.** The job title, what they are responsible for, the explicit goal and the personal one.
- **Target organizations.** Size, verticals, and what must be true for a fit.
- **Buying scenarios.** What is happening when they go looking. One primary, the rest secondary.
- **Awareness.** A 1 to 5 scale, from “not sure I have this problem” to “why are you better?”
- **Needs.** Must have, important to have, nice to have.
- **Selling proposition.** What is unique, why it is relevant, what makes it believable.
- **Sweet spot.** What you do for customers that rivals cannot.
- **Message raw material.** Context, problem, promise, how it works, benefits, secondary points.
- **Personality and tone.** One of twelve archetypes, a runner-up, and four tone scales.

The questions themselves live on the **Workshop** tab of the messaging sheet, one row each, with a key, a section, the question, its type and any choices. The **Workshop › Build the form** menu item reads that tab, builds the form, and points its responses back at the same spreadsheet. So to change a question, you change its row and build a new form.
Three more columns on the Workshop tab turn responses into inputs. Latest response reads the newest row of the Responses tab, matched by question text. Override is where you type a correction, or a better answer that came up after the session. And Final is the override if there is one, otherwise the response. Everything downstream reads Final.
The form is optional. You can type straight into Override, and the example below was filled in that way.

## Seventeen lines

A workshop produces notes, and notes aren’t messaging. The architecture turns them into a small set of lines, ordered the way a buyer meets them.

[Figure: The five levels, filled in for SVG to Slides.]

- **Primary:** the lead message and a positioning statement.
- **Level 2:** context, problem and promise, the short narrative.
- **Level 3:** how it works, in three steps or pillars.
- **Level 4:** benefits, and the proof behind them.
- **Level 5:** secondary points, for further down the page.

Each of the 17 rows on the **Architecture** tab names the workshop answers it draws on, joins them into a Source notes cell, and drafts a line from them with the AI function (https://support.google.com/docs/answer/15877199):

    =AI("Promise. Write this element of a B2B messaging hierarchy from the workshop notes. One or two sentences. Plain, specific, active voice.", E6)

[Figure: Drafts next to the lines we kept. The drafts shown are the ones Gemini returned in our test. Mockup of the sheet.]

The drafts are a starting point, and the difference between a draft and a kept line is instructive. For the lead message, Gemini returned “Convert SVG files into editable vector shapes directly inside Google Slides.” The line we kept is “Editable SVGs in Google Slides.”: the same claim, in less than half the length.
That’s why the architecture is the one place where a person still sets the line. There are only 17 of them, and every brief downstream is taken from them, so they’re worth the time.

## From architecture to slots

The **Messages** tab is the one from part 1 (https://svgslid.es/blog/google-slides-collateral-messaging-sheet-gemini), with Key, Role, Source, Brief, Prompt, Line and Budget. Two of its columns connect it to the rest of the system. Role, one of eyebrow, headline, subhead, title, body, stat, label, cta or legal, is what the Rules tab keys its recipes to and what the style sheet keys its type to. Source names the architecture row a slot draws on, if any. When it’s set, the Brief is that row’s line, looked up by formula, and slots with no source get a brief typed by hand.
Consider how that plays out. A headline slot takes the lead message as its brief, and the AI function fits it to 40 characters under the headline recipe. A subhead slot takes the positioning statement. And when an architecture line changes, the brief changes with it, and the line is generated again.
There’s no approval column. Part 1 explains what replaced it, and what that gives up.
Three adjunct tabs handle what happens after the first version. Refinements is a log of every change to a line, with the date, key, previous line, new line, reason and source. Audiences holds variants of a line for a named reader, drafted by formula from the base line. And Proof records each claim, its evidence, where the evidence lives, and when it was last checked.

## The brand style sheet

Web pages keep their look in a style sheet. Collateral in Slides usually keeps it in someone’s head. The brand style sheet is a Google Sheets file that writes it down, in a form a script can read.

[Figure: The Colors and Type tabs for SVG to Slides. Mockup.]

- **Colors:** a token, a hex value, a role, where to use it, and what colour text goes on it.
- **Type:** one row per role, with font, weight, size for print, size for decks, line spacing and colour token.
- **Layout:** margins, bleed, safe margin, gaps and corner rules.
- **Logo:** the file, clear space, minimum size, allowed backgrounds, and what not to do.
- **Imagery:** style, background, palette, what to avoid, and export format.
- **Voice:** each rule with a do, a do not, and a before and after.
- **Personality:** the archetype and tone scores from the workshop, plus “we are” and “we are not”.

Roles are what tie the two sheets together. The Messages tab says a slot is a headline. The Type tab says a headline is Overpass SemiBold at 34 points in ink. The **Apply style** menu item reads both, and sets the font, size and colour on every tagged text box without touching the words.

## One cell for the whole brand

The **Export** tab joins every other tab into a single cell of plain text, by formula, so a change anywhere, such as a new hex value on the Colors tab, changes the block too.

[Figure: One cell holds the whole style sheet as text.]

That cell is what you hand to anything that writes or reviews for the brand. An agent reads it before it drafts. A reviewer pastes it next to a deck. And a Gem carries it permanently.

## Gems

A *Gem* is a saved set of instructions in Gemini. The **Gems** tab holds the instructions for five of them: paste the instructions into a new Gem, then paste the export block under them.

[Figure: The five Gems in the pack.]

- **Message drafter** writes a line from a fact, for a role and a budget. It may not add a claim that is not in the fact.
- **Copy editor** lists each line that breaks a voice rule and gives a corrected line.
- **Image maker** generates images to the Imagery rules: palette only, no text, no logos.
- **Image prep** crops a supplied image to a slot and applies the brand treatment.
- **Asset checker** compares a deck with both sheets and reports. It changes nothing.

Whether Gems and image generation are available depends on your Google plan.

## Worked example: SVG to Slides

A scaffold is easier to judge filled in, so we filled the whole thing in for our own product. The answers come from what SVG to Slides already says about itself, on this site and on its store listing.

[Figure: The one-pager, built from the two sheets. Rendered from the template file.]

- Messaging architecture (https://docs.google.com/spreadsheets/d/1pqFKmoUejTFxgOmW-TVWAq3HIIl7B6DhzRY1a3qdTYo/edit): workshop answers, 17 architecture lines, 82 slots, rules and a proof log.
- Brand style sheet (https://docs.google.com/spreadsheets/d/1cFcoXDtE0lmqUklkeU7Zj9uiDA4k4zQE-loNoooriuQ/edit): nine colour tokens, nine type roles, seven voice rules and the export block.
- One-pager (https://docs.google.com/presentation/d/1QTHRDkswETR8h4Bg4v1VbhZdk6-UUg8lbwojTUuo8aw/edit), US Letter, and a three-slide deck (https://docs.google.com/presentation/d/1v-oovKABw9tOm4Kdp7A7uU1Ae9je-rt2rEEpcNK53pY/edit), 16:9. Every text box and icon is tagged.

The graphics follow the same rule as the copy: native objects, tagged by name, pulled from one source.

### Icon and UI libraries

The graphics needed a workaround. The Google Slides API can’t create a custom shape, but Apps Script can copy one from another deck. So icons and mockups live in two master decks, and asset decks pull from them, keeping their own file IDs.
The icon library (https://docs.google.com/presentation/d/1aiPHjI3cdyQO8QnRu5GYpR2mLv0aFSCbSKramv4vOc0/edit) holds 85 icons from Phosphor Icons, an MIT-licensed set, one per slide, placed as native shapes by the SVG to Slides converter. The UI library (https://docs.google.com/presentation/d/1YiYVc8NgGR9VfWS5ySz5-0LwCbhVUtaRYRRBHdKrTpE/edit) holds 13 mockups, one per slide, whose shapes are native and whose labels are ordinary text boxes. Three conventions make both usable:

- Tags. Every element of a library item carries `lib:<name>` in its alt text. An icon slot in an asset carries `icon:step_1`, and a mockup slot carries `ui:fill-picker`.
- Search. Each library slide has a 6 point white text box next to the item, with its name and keywords, so Ctrl+F in the deck finds it.
- The Icons tab. It has one row per icon slot, with key, icon, colour token and size. The Icon cell is a dropdown of every icon in the library, and typing filters it.

Two menu items act on all this. **Place icons and UIs** replaces each tagged slot with its library item, scaled to the slot and coloured from the style sheet. **Add to library** takes the link from the web converter (https://svgslid.es/convert), appends each converted slide to a library, tags it, and adds it to the dropdown.

[Figure: The first mockup. Gemini wrote the SVG. The shapes are native and the labels are text boxes. Rendered from the template file.]

The first mockup was drawn by Gemini, as code. We asked the Slides side panel for the SVG code of an editor mockup, limited to the brand palette and to rectangles, circles and text. It returned 16 elements, and the converter turned them into native shapes and two text boxes. The other twelve were drawn the same way, as plain SVG.
Two things went wrong with mockup text, and both are now fixed in the script. Labels wrapped, because Slides always wraps at the edge of a text box and renders Verdana wider than we’d estimated, so the boxes are now half again as wide. And text didn’t scale: a mockup placed smaller than its library size kept its full-size type. The script now sets mockup type from the height of its box.

### Page recipes

To get past a one-pager, we read seven live pages block by block: three solution pages (Pitch for sales teams, Ramp for consulting firms, Gong for revenue enablement) and four product pages (Ramp corporate cards, Pitch, Riskified Policy Intelligence, Close communication). Four findings came out of it.
First, twelve blocks cover all seven pages: hero, proof bar, problem, pillar trio, feature row, benefit list, feature grid, how it works, FAQ, closing CTA, fact columns and testimonial. Second, the feature row is the repeating unit, with a title of 3 to 7 words, a body of 17 to 28 words, and one UI crop that shows what the body names. Third, solution pages keep feature names out of headlines until a grid near the end, and their headlines state the reader’s result. Fourth, product pages do the reverse: they name the feature in the hero and explain the mechanism before the gain, with flat fact lists carrying terms and limits.
The page recipes sheet (https://docs.google.com/spreadsheets/d/1ehY-jZ3Tq1q7070H8WEEniZr_yqYNPwik_4nHf-OCQE/edit) turns that into a headline formula, a body formula, lengths and a visual for each block, plus the block order for both page types. We filled them in for SVG to Slides as two decks, one block per slide: a solution page (https://docs.google.com/presentation/d/11x2sGv4ZbPbD1BBlyp9bVaXt2fYli2Ki6l2XpgXgY08/edit) for product marketing teams, and a product page (https://docs.google.com/presentation/d/1cG0kRn9CByAw4vw6dv9H9lJBDx8SfAqwn8-bsuzlybA/edit) for the Chrome extension. Their 57 lines sit on the same Messages tab as everything else. We left the testimonial block out, because we have no customer quotes on file.

The example sheet also has a **Home** tab, with one row per tab saying what it holds, who edits it, and a live count. Tabs are coloured by stage: inputs, working copy, output and logs.
Filling it in taught us three things. Most of it already existed: the lead message, the problem statement and the four benefits were on the homepage, and the scaffold gave each of them one address. Proof needs a date, because a store rating is true on the day you check it, which is why the Proof tab records that day. And personality was the gap. The copy rules were written down, but the archetype and tone scores weren’t, so the sheet marks them as proposed until a workshop confirms them.

## The three gaps, closed

Back to the three things that go wrong upstream. Briefs are no longer invented per asset: every brief comes from one of 17 architecture lines, looked up by formula, so changing a line changes every brief that uses it. The brand no longer lives in someone’s head, because the style sheet writes it down by role, and Apply style sets fonts, sizes and colours from it on every tagged box. And graphics are no longer pasted pictures. Icons and mockups are native shapes in two library decks, and Place icons and UIs swaps them into tagged slots, coloured from the style sheet.

## What happened when we ran it

*Updated Nov 10, 2026.*
The AI function works, with a click. Formulas written by a script, an import or the API show as text until you select them and click **Generate and fill**, but selecting a range covers every AI cell in it at once. There’s also a monthly limit: our first test account generated five cells, and then Sheets reported that the monthly limit for the AI function was reached. Limits depend on your plan.
The Line formulas aren’t proven yet. All 82 were waiting for Generate and fill when we wrote this, so we haven’t seen how well Gemini holds the character limits.
Gemini in Slides edits one slide for us today. On a Workspace account with Gemini, a prompt with three lines changed the one-pager word for word and kept fonts, sizes and slot tags. The whole-deck prompt from part 1 (https://svgslid.es/blog/google-slides-collateral-messaging-sheet-gemini) was refused, because the rollout hadn’t reached the account. Gemini does write usable SVG: with the palette and the allowed elements spelled out in the prompt, the code converted without edits, though it shortened the label we asked for.
The rest of the machinery held up. The sheet formulas (Latest response, Final, Source notes, Brief, Prompt, Length, Fits and the export block) all compute as Google Sheets files. The form builder built the 38-question form for the example on its first run, and added the Responses tab. Dry run opened four decks and reported between zero and three slots to change in each, with no flags. And Place icons and UIs works, after the two text fixes above, with the decks keeping their file IDs.
Two setup problems are worth knowing about. Scripts need the right owner: a personal Google account refused the permission request with “This app is blocked”, a sheet owned by a different account showed an unverified-app warning, and a copy owned by the Workspace account that runs it worked. And link chips break the Assets tab. Two deck URLs had been turned into chips, and the script couldn’t open them, so keep them as plain text.
We haven’t yet run Sync all end to end with generated lines, or Add to library.

## What is new in the starter pack

**Open the Drive folder** (https://drive.google.com/drive/folders/12DEX6TnEHQ8goCO29j9ubwYfHP5K72-q). Everything in it is view-only, so make your own copies.

- Example: SVG to Slides (https://drive.google.com/drive/folders/1EOSAfzAkwnhXBWwTkqBSMdMxF-BH9t50), the filled-in set described above. Start here.
- Messaging sheet (https://docs.google.com/spreadsheets/d/1pqFKmoUejTFxgOmW-TVWAq3HIIl7B6DhzRY1a3qdTYo/edit) with the script attached, brand style sheet (https://docs.google.com/spreadsheets/d/1cFcoXDtE0lmqUklkeU7Zj9uiDA4k4zQE-loNoooriuQ/edit), icon library (https://docs.google.com/presentation/d/1aiPHjI3cdyQO8QnRu5GYpR2mLv0aFSCbSKramv4vOc0/edit), UI library (https://docs.google.com/presentation/d/1YiYVc8NgGR9VfWS5ySz5-0LwCbhVUtaRYRRBHdKrTpE/edit), page recipes (https://docs.google.com/spreadsheets/d/1ehY-jZ3Tq1q7070H8WEEniZr_yqYNPwik_4nHf-OCQE/edit), and the two page decks.
- Messaging architecture (https://docs.google.com/spreadsheets/d/1_KmNCxv005r3ZD9RZz4kwZZO9f2WJ0cBXehgwvlhv0Y/copy) and brand style sheet (https://docs.google.com/spreadsheets/d/18awgdkUBwAs01BCdg0cLWyVBx-jPJVPfEUZvfaNExDo/copy) for a fictional product. These two are the first version: the architecture sheet still has Draft and Approved line columns and no script.
- Scripts (https://drive.google.com/drive/folders/1nLE-gRlhLr7hRUhoTTagoFaJzTZ3TT7U) as separate files. These are also the first versions. The current script is the one attached to the example sheet.

To set up, copy the example messaging sheet, and the script comes with it. Reload, and the Collateral and Workshop menus appear. Point `STYLE_SHEET_URL`, `ICON_LIBRARY_URL` and `UI_LIBRARY_URL` in the script at your own copies. Then **Workshop › Build the form** creates the form and writes its links to the Workshop tab.

## Rules of thumb

The messaging sheet only works as well as what feeds it:

- **Set the architecture by hand.** Seventeen lines are worth a person’s time. Every brief downstream inherits them.
- **Store the brand by role.** A headline, a body line and a label each get one font, size and colour.
- **Keep graphics native.** A shape can be recoloured and replaced from a library. A pasted image can’t.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Forms, Google Drive and Gemini are trademarks of Google LLC.
