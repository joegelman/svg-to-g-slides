"""Blog post, part 2 of the collateral series: workshop form, messaging architecture, brand style sheet.

Figures: tools/collateral2_images.py. The SVG to Slides copy quoted here is the brand's
own published copy. Workshop frameworks are described in our own words.
"""
from blog_collateral import PACK, SKILLS, AI_FN, GEM_EDIT, PRE

S = "https://docs.google.com/spreadsheets/d/%s/copy"
ARCH_SHEET = S % "1_KmNCxv005r3ZD9RZz4kwZZO9f2WJ0cBXehgwvlhv0Y"
STYLE_SHEET = S % "18awgdkUBwAs01BCdg0cLWyVBx-jPJVPfEUZvfaNExDo"
EXAMPLE = "https://drive.google.com/drive/folders/1EOSAfzAkwnhXBWwTkqBSMdMxF-BH9t50"
EX_ARCH = "https://docs.google.com/spreadsheets/d/1pqFKmoUejTFxgOmW-TVWAq3HIIl7B6DhzRY1a3qdTYo/edit"
EX_STYLE = "https://docs.google.com/spreadsheets/d/1cFcoXDtE0lmqUklkeU7Zj9uiDA4k4zQE-loNoooriuQ/edit"
EX_ONE = "https://docs.google.com/presentation/d/1QTHRDkswETR8h4Bg4v1VbhZdk6-UUg8lbwojTUuo8aw/edit"
EX_DECK = "https://docs.google.com/presentation/d/1v-oovKABw9tOm4Kdp7A7uU1Ae9je-rt2rEEpcNK53pY/edit"
LIB_ICON = "https://docs.google.com/presentation/d/1aiPHjI3cdyQO8QnRu5GYpR2mLv0aFSCbSKramv4vOc0/edit"
LIB_UI = "https://docs.google.com/presentation/d/1YiYVc8NgGR9VfWS5ySz5-0LwCbhVUtaRYRRBHdKrTpE/edit"
RECIPES = "https://docs.google.com/spreadsheets/d/1ehY-jZ3Tq1q7070H8WEEniZr_yqYNPwik_4nHf-OCQE/edit"
PAGE_SOL = "https://docs.google.com/presentation/d/11x2sGv4ZbPbD1BBlyp9bVaXt2fYli2Ki6l2XpgXgY08/edit"
PAGE_PROD = "https://docs.google.com/presentation/d/1cG0kRn9CByAw4vw6dv9H9lJBDx8SfAqwn8-bsuzlybA/edit"
PART1 = "/blog/google-slides-collateral-messaging-sheet-gemini"

BODY = """
<p>A messaging sheet that pushes lines into every deck sounds like the whole job. It&rsquo;s the easy half. <a href="%PART1%">Part 1</a> built that sheet and showed how its lines reach Google Slides&trade; assets, and along the way it quietly assumed the briefs were already written.</p>
<p>They usually aren&rsquo;t. Upstream of the deck, three things go wrong:</p>
<ul>
<li>Briefs get invented per asset. Each one-pager restates the product from scratch, because there&rsquo;s no agreed list of messages to take from.</li>
<li>The brand lives in someone&rsquo;s head. Fonts, colours and voice are known to two people, everyone else guesses, and a script can&rsquo;t guess at all.</li>
<li>Graphics are pasted pictures. Icons and product screens go in as images, so they can&rsquo;t be recoloured or updated with the copy.</li>
</ul>

<h2 id="what">What part 2 adds</h2>
<p>This part covers what comes before and beside the messaging sheet. A workshop, run as a Google Form, collects the raw material. A <i>messaging architecture</i>, five levels of message drafted from the workshop answers, supplies the briefs for the Messages tab. A brand style sheet puts colours, type, layout, logo, imagery, voice and personality in one Google Sheets&trade; file that scripts, agents and Gems can read. Icon and UI libraries hold master decks of native shapes for asset decks to pull from. Page recipes give block formulas taken from seven live solution and product pages. And a worked example fills all of it in for SVG to Slides.</p>
{fig:flow-workshop-to-assets|Flow diagram: workshop form, workshop tab, architecture, messages, assets, with the brand style sheet and its export block feeding fonts, sizes and colours by role|The messaging sheet carries the words. The style sheet carries how they look and sound.}

<h2 id="workshop">The workshop, as a form</h2>
<p>A messaging workshop is a set of questions asked in a fixed order, which is exactly what a form is good at. People answer on their own time, the answers land in one row, and nobody has to take notes.</p>
{fig:workshop-form|Mockup of a Google Form titled Messaging workshop, on section 3 of 11, Champion, with two answered text questions and a multiple choice question|One section of the workshop form. Mockup.}
<p>Ours has 38 questions in 11 sections:</p>
<ol class="steps">
<li><b>Company and focus.</b> What it is, in one sentence. Where it should be in two years.</li>
<li><b>Market.</b> The category you are in, what you get mistaken for, and the alternatives a buyer weighs.</li>
<li><b>Champion.</b> The job title, what they are responsible for, the explicit goal and the personal one.</li>
<li><b>Target organizations.</b> Size, verticals, and what must be true for a fit.</li>
<li><b>Buying scenarios.</b> What is happening when they go looking. One primary, the rest secondary.</li>
<li><b>Awareness.</b> A 1 to 5 scale, from &ldquo;not sure I have this problem&rdquo; to &ldquo;why are you better?&rdquo;</li>
<li><b>Needs.</b> Must have, important to have, nice to have.</li>
<li><b>Selling proposition.</b> What is unique, why it is relevant, what makes it believable.</li>
<li><b>Sweet spot.</b> What you do for customers that rivals cannot.</li>
<li><b>Message raw material.</b> Context, problem, promise, how it works, benefits, secondary points.</li>
<li><b>Personality and tone.</b> One of twelve archetypes, a runner-up, and four tone scales.</li>
</ol>
<p>The questions themselves live on the <b>Workshop</b> tab of the messaging sheet, one row each, with a key, a section, the question, its type and any choices. The <b>Workshop &rsaquo; Build the form</b> menu item reads that tab, builds the form, and points its responses back at the same spreadsheet. So to change a question, you change its row and build a new form.</p>
<p>Three more columns on the Workshop tab turn responses into inputs. Latest response reads the newest row of the Responses tab, matched by question text. Override is where you type a correction, or a better answer that came up after the session. And Final is the override if there is one, otherwise the response. Everything downstream reads Final.</p>
<p>The form is optional. You can type straight into Override, and the example below was filled in that way.</p>

<h2 id="architecture">Seventeen lines</h2>
<p>A workshop produces notes, and notes aren&rsquo;t messaging. The architecture turns them into a small set of lines, ordered the way a buyer meets them.</p>
{fig:messaging-architecture-levels|Messaging architecture for SVG to Slides on five levels: lead message, then context, problem and promise, then three how-it-works steps, then benefits and proof, then secondary points|The five levels, filled in for SVG to Slides.}
<ul>
<li><b>Primary:</b> the lead message and a positioning statement.</li>
<li><b>Level 2:</b> context, problem and promise, the short narrative.</li>
<li><b>Level 3:</b> how it works, in three steps or pillars.</li>
<li><b>Level 4:</b> benefits, and the proof behind them.</li>
<li><b>Level 5:</b> secondary points, for further down the page.</li>
</ul>
<p>Each of the 17 rows on the <b>Architecture</b> tab names the workshop answers it draws on, joins them into a Source notes cell, and drafts a line from them with <a href="%AI_FN%">the AI function</a>:</p>
%PRE%=AI("Promise. Write this element of a B2B messaging hierarchy from the workshop notes. One or two sentences. Plain, specific, active voice.", E6)</pre>
{fig:architecture-tab|Mockup of the Architecture tab showing source notes, Gemini drafts and the line a person set for tagline, positioning, context and problem|Drafts next to the lines we kept. The drafts shown are the ones Gemini returned in our test. Mockup of the sheet.}
<p>The drafts are a starting point, and the difference between a draft and a kept line is instructive. For the lead message, Gemini returned &ldquo;Convert SVG files into editable vector shapes directly inside Google Slides.&rdquo; The line we kept is &ldquo;Editable SVGs in Google Slides.&rdquo;: the same claim, in less than half the length.</p>
<p>That&rsquo;s why the architecture is the one place where a person still sets the line. There are only 17 of them, and every brief downstream is taken from them, so they&rsquo;re worth the time.</p>

<h2 id="messages">From architecture to slots</h2>
<p>The <b>Messages</b> tab is the one from <a href="%PART1%">part 1</a>, with Key, Role, Source, Brief, Prompt, Line and Budget. Two of its columns connect it to the rest of the system. Role, one of eyebrow, headline, subhead, title, body, stat, label, cta or legal, is what the Rules tab keys its recipes to and what the style sheet keys its type to. Source names the architecture row a slot draws on, if any. When it&rsquo;s set, the Brief is that row&rsquo;s line, looked up by formula, and slots with no source get a brief typed by hand.</p>
<p>Consider how that plays out. A headline slot takes the lead message as its brief, and the AI function fits it to 40 characters under the headline recipe. A subhead slot takes the positioning statement. And when an architecture line changes, the brief changes with it, and the line is generated again.</p>
<p>There&rsquo;s no approval column. Part 1 explains what replaced it, and what that gives up.</p>
<p>Three adjunct tabs handle what happens after the first version. Refinements is a log of every change to a line, with the date, key, previous line, new line, reason and source. Audiences holds variants of a line for a named reader, drafted by formula from the base line. And Proof records each claim, its evidence, where the evidence lives, and when it was last checked.</p>

<h2 id="style">The brand style sheet</h2>
<p>Web pages keep their look in a style sheet. Collateral in Slides usually keeps it in someone&rsquo;s head. The brand style sheet is a Google Sheets file that writes it down, in a form a script can read.</p>
{fig:style-sheet-colors-type|Mockups of the Colors tab with tokens, hex values, roles and swatches, and the Type tab with roles, fonts, weights and point sizes for print and deck|The Colors and Type tabs for SVG to Slides. Mockup.}
<ul>
<li><b>Colors:</b> a token, a hex value, a role, where to use it, and what colour text goes on it.</li>
<li><b>Type:</b> one row per role, with font, weight, size for print, size for decks, line spacing and colour token.</li>
<li><b>Layout:</b> margins, bleed, safe margin, gaps and corner rules.</li>
<li><b>Logo:</b> the file, clear space, minimum size, allowed backgrounds, and what not to do.</li>
<li><b>Imagery:</b> style, background, palette, what to avoid, and export format.</li>
<li><b>Voice:</b> each rule with a do, a do not, and a before and after.</li>
<li><b>Personality:</b> the archetype and tone scores from the workshop, plus &ldquo;we are&rdquo; and &ldquo;we are not&rdquo;.</li>
</ul>
<p>Roles are what tie the two sheets together. The Messages tab says a slot is a headline. The Type tab says a headline is Overpass SemiBold at 34 points in ink. The <b>Apply style</b> menu item reads both, and sets the font, size and colour on every tagged text box without touching the words.</p>

<h2 id="export">One cell for the whole brand</h2>
<p>The <b>Export</b> tab joins every other tab into a single cell of plain text, by formula, so a change anywhere, such as a new hex value on the Colors tab, changes the block too.</p>
{fig:style-export-block|A dark code block listing colours, type, voice and personality rules for SVG to Slides, with arrows to three users: Gems, agents and a script|One cell holds the whole style sheet as text.}
<p>That cell is what you hand to anything that writes or reviews for the brand. An agent reads it before it drafts. A reviewer pastes it next to a deck. And a Gem carries it permanently.</p>

<h2 id="gems">Gems</h2>
<p>A <i>Gem</i> is a saved set of instructions in Gemini. The <b>Gems</b> tab holds the instructions for five of them: paste the instructions into a new Gem, then paste the export block under them.</p>
{fig:gems-tab|Five cards: message drafter, copy editor, image maker, image prep, asset checker|The five Gems in the pack.}
<ul>
<li><b>Message drafter</b> writes a line from a fact, for a role and a budget. It may not add a claim that is not in the fact.</li>
<li><b>Copy editor</b> lists each line that breaks a voice rule and gives a corrected line.</li>
<li><b>Image maker</b> generates images to the Imagery rules: palette only, no text, no logos.</li>
<li><b>Image prep</b> crops a supplied image to a slot and applies the brand treatment.</li>
<li><b>Asset checker</b> compares a deck with both sheets and reports. It changes nothing.</li>
</ul>
<p>Whether Gems and image generation are available depends on your Google plan.</p>

<h2 id="example">Worked example: SVG to Slides</h2>
<p>A scaffold is easier to judge filled in, so we filled the whole thing in for our own product. The answers come from what SVG to Slides already says about itself, on this site and on its store listing.</p>
{fig:svgs-one-pager|The SVG to Slides one-pager: mark, headline Editable SVGs in Google Slides, a problem paragraph, three steps, four benefits, three stats and an Add to Chrome button, with notes on which sheet each slot comes from|The one-pager, built from the two sheets. Rendered from the template file.}
<ul>
<li><a href="%EX_ARCH%">Messaging architecture</a>: workshop answers, 17 architecture lines, 82 slots, rules and a proof log.</li>
<li><a href="%EX_STYLE%">Brand style sheet</a>: nine colour tokens, nine type roles, seven voice rules and the export block.</li>
<li><a href="%EX_ONE%">One-pager</a>, US Letter, and a <a href="%EX_DECK%">three-slide deck</a>, 16:9. Every text box and icon is tagged.</li>
</ul>
<p>The graphics follow the same rule as the copy: native objects, tagged by name, pulled from one source.</p>

<h3 id="libraries">Icon and UI libraries</h3>
<p>The graphics needed a workaround. The Google Slides API can&rsquo;t create a custom shape, but Apps Script can copy one from another deck. So icons and mockups live in two master decks, and asset decks pull from them, keeping their own file IDs.</p>
<p>The <a href="%LIB_ICON%">icon library</a> holds 85 icons from Phosphor Icons, an MIT-licensed set, one per slide, placed as native shapes by the SVG to Slides converter. The <a href="%LIB_UI%">UI library</a> holds 13 mockups, one per slide, whose shapes are native and whose labels are ordinary text boxes. Three conventions make both usable:</p>
<ul>
<li>Tags. Every element of a library item carries <code>lib:&lt;name&gt;</code> in its alt text. An icon slot in an asset carries <code>icon:step_1</code>, and a mockup slot carries <code>ui:fill-picker</code>.</li>
<li>Search. Each library slide has a 6 point white text box next to the item, with its name and keywords, so Ctrl+F in the deck finds it.</li>
<li>The Icons tab. It has one row per icon slot, with key, icon, colour token and size. The Icon cell is a dropdown of every icon in the library, and typing filters it.</li>
</ul>
<p>Two menu items act on all this. <b>Place icons and UIs</b> replaces each tagged slot with its library item, scaled to the slot and coloured from the style sheet. <b>Add to library</b> takes the link from <a href="/convert">the web converter</a>, appends each converted slide to a library, tags it, and adds it to the dropdown.</p>
{fig:vector-ui-mock|Deck slide titled In your deck showing a simple editor mockup made of native shapes, with notes that the shapes came from Gemini's SVG and the labels are text boxes|The first mockup. Gemini wrote the SVG. The shapes are native and the labels are text boxes. Rendered from the template file.}
<p>The first mockup was drawn by Gemini, as code. We asked the Slides side panel for the SVG code of an editor mockup, limited to the brand palette and to rectangles, circles and text. It returned 16 elements, and the converter turned them into native shapes and two text boxes. The other twelve were drawn the same way, as plain SVG.</p>
<p>Two things went wrong with mockup text, and both are now fixed in the script. Labels wrapped, because Slides always wraps at the edge of a text box and renders Verdana wider than we&rsquo;d estimated, so the boxes are now half again as wide. And text didn&rsquo;t scale: a mockup placed smaller than its library size kept its full-size type. The script now sets mockup type from the height of its box.</p>

<h3 id="recipes">Page recipes</h3>
<p>To get past a one-pager, we read seven live pages block by block: three solution pages (Pitch for sales teams, Ramp for consulting firms, Gong for revenue enablement) and four product pages (Ramp corporate cards, Pitch, Riskified Policy Intelligence, Close communication). Four findings came out of it.</p>
<p>First, twelve blocks cover all seven pages: hero, proof bar, problem, pillar trio, feature row, benefit list, feature grid, how it works, FAQ, closing CTA, fact columns and testimonial. Second, the feature row is the repeating unit, with a title of 3 to 7 words, a body of 17 to 28 words, and one UI crop that shows what the body names. Third, solution pages keep feature names out of headlines until a grid near the end, and their headlines state the reader&rsquo;s result. Fourth, product pages do the reverse: they name the feature in the hero and explain the mechanism before the gain, with flat fact lists carrying terms and limits.</p>
<p>The <a href="%RECIPES%">page recipes sheet</a> turns that into a headline formula, a body formula, lengths and a visual for each block, plus the block order for both page types. We filled them in for SVG to Slides as two decks, one block per slide: a <a href="%PAGE_SOL%">solution page</a> for product marketing teams, and a <a href="%PAGE_PROD%">product page</a> for the Chrome extension. Their 57 lines sit on the same Messages tab as everything else. We left the testimonial block out, because we have no customer quotes on file.</p>

<p>The example sheet also has a <b>Home</b> tab, with one row per tab saying what it holds, who edits it, and a live count. Tabs are coloured by stage: inputs, working copy, output and logs.</p>
<p>Filling it in taught us three things. Most of it already existed: the lead message, the problem statement and the four benefits were on the homepage, and the scaffold gave each of them one address. Proof needs a date, because a store rating is true on the day you check it, which is why the Proof tab records that day. And personality was the gap. The copy rules were written down, but the archetype and tone scores weren&rsquo;t, so the sheet marks them as proposed until a workshop confirms them.</p>

<h2 id="gaps">The three gaps, closed</h2>
<p>Back to the three things that go wrong upstream. Briefs are no longer invented per asset: every brief comes from one of 17 architecture lines, looked up by formula, so changing a line changes every brief that uses it. The brand no longer lives in someone&rsquo;s head, because the style sheet writes it down by role, and Apply style sets fonts, sizes and colours from it on every tagged box. And graphics are no longer pasted pictures. Icons and mockups are native shapes in two library decks, and Place icons and UIs swaps them into tagged slots, coloured from the style sheet.</p>

<h2 id="tests">What happened when we ran it</h2>
<p><i>Updated Nov 10, 2026.</i></p>
<p>The AI function works, with a click. Formulas written by a script, an import or the API show as text until you select them and click <b>Generate and fill</b>, but selecting a range covers every AI cell in it at once. There&rsquo;s also a monthly limit: our first test account generated five cells, and then Sheets reported that the monthly limit for the AI function was reached. Limits depend on your plan.</p>
<p>The Line formulas aren&rsquo;t proven yet. All 82 were waiting for Generate and fill when we wrote this, so we haven&rsquo;t seen how well Gemini holds the character limits.</p>
<p>Gemini in Slides edits one slide for us today. On a Workspace account with Gemini, a prompt with three lines changed the one-pager word for word and kept fonts, sizes and slot tags. The whole-deck prompt from <a href="/blog/google-slides-collateral-messaging-sheet-gemini">part 1</a> was refused, because the rollout hadn&rsquo;t reached the account. Gemini does write usable SVG: with the palette and the allowed elements spelled out in the prompt, the code converted without edits, though it shortened the label we asked for.</p>
<p>The rest of the machinery held up. The sheet formulas (Latest response, Final, Source notes, Brief, Prompt, Length, Fits and the export block) all compute as Google Sheets files. The form builder built the 38-question form for the example on its first run, and added the Responses tab. Dry run opened four decks and reported between zero and three slots to change in each, with no flags. And Place icons and UIs works, after the two text fixes above, with the decks keeping their file IDs.</p>
<p>Two setup problems are worth knowing about. Scripts need the right owner: a personal Google account refused the permission request with &ldquo;This app is blocked&rdquo;, a sheet owned by a different account showed an unverified-app warning, and a copy owned by the Workspace account that runs it worked. And link chips break the Assets tab. Two deck URLs had been turned into chips, and the script couldn&rsquo;t open them, so keep them as plain text.</p>
<p>We haven&rsquo;t yet run Sync all end to end with generated lines, or Add to library.</p>

<h2 id="pack">What is new in the starter pack</h2>
<p><a href="%PACK%"><b>Open the Drive folder</b></a>. Everything in it is view-only, so make your own copies.</p>
<ul>
<li><a href="%EXAMPLE%">Example: SVG to Slides</a>, the filled-in set described above. Start here.</li>
<li><a href="%EX_ARCH%">Messaging sheet</a> with the script attached, <a href="%EX_STYLE%">brand style sheet</a>, <a href="%LIB_ICON%">icon library</a>, <a href="%LIB_UI%">UI library</a>, <a href="%RECIPES%">page recipes</a>, and the two page decks.</li>
<li><a href="%ARCH_SHEET%">Messaging architecture</a> and <a href="%STYLE_SHEET%">brand style sheet</a> for a fictional product. These two are the first version: the architecture sheet still has Draft and Approved line columns and no script.</li>
<li><a href="%SKILLS%">Scripts</a> as separate files. These are also the first versions. The current script is the one attached to the example sheet.</li>
</ul>
<p>To set up, copy the example messaging sheet, and the script comes with it. Reload, and the Collateral and Workshop menus appear. Point <code>STYLE_SHEET_URL</code>, <code>ICON_LIBRARY_URL</code> and <code>UI_LIBRARY_URL</code> in the script at your own copies. Then <b>Workshop &rsaquo; Build the form</b> creates the form and writes its links to the Workshop tab.</p>

<h2 id="rules">Rules of thumb</h2>
<p>The messaging sheet only works as well as what feeds it:</p>
<ul>
<li><b>Set the architecture by hand.</b> Seventeen lines are worth a person&rsquo;s time. Every brief downstream inherits them.</li>
<li><b>Store the brand by role.</b> A headline, a body line and a label each get one font, size and colour.</li>
<li><b>Keep graphics native.</b> A shape can be recoloured and replaced from a library. A pasted image can&rsquo;t.</li>
</ul>
<p style="font-size:14px;color:var(--mute)">The screens in this post are mockups, not captures of Google&rsquo;s products. Google Slides, Google Sheets, Google Forms, Google Drive and Gemini are trademarks of Google LLC.</p>
"""
for k, v in {"PART1": PART1, "AI_FN": AI_FN, "PRE": PRE, "PACK": PACK, "SKILLS": SKILLS, "ARCH_SHEET": ARCH_SHEET, "STYLE_SHEET": STYLE_SHEET,
             "EXAMPLE": EXAMPLE, "EX_ARCH": EX_ARCH, "EX_STYLE": EX_STYLE, "EX_ONE": EX_ONE, "EX_DECK": EX_DECK, "LIB_ICON": LIB_ICON, "LIB_UI": LIB_UI, "RECIPES": RECIPES, "PAGE_SOL": PAGE_SOL, "PAGE_PROD": PAGE_PROD}.items():
    BODY = BODY.replace(f"%{k}%", v)

TITLE = "Run a messaging workshop in Google Forms and build a brand style sheet in Google Sheets"
POST = {
    "slug": "messaging-workshop-brand-style-sheet-google-sheets",
    "date": "2026-11-09",
    "date_h": "Nov 9, 2026, updated Nov 10",
    "read": "15 min read",
    "jump": ("example", "<b>Skip ahead:</b> the worked example, with every sheet and template filled in for SVG to Slides"),
    "kicker": "Product marketing in Slides, part 2",
    "title": TITLE,
    "h1": "The messaging sheet is the easy half. Write down what feeds it.",
    "dek": "A form collects the workshop answers, and one sheet turns them into 17 lines of messaging. A second sheet holds the brand's colours, type and voice in a form that scripts and Gems can read.",
    "desc": "Run a messaging workshop as a Google Form, turn the answers into a five-level messaging architecture, and keep fonts, colours and voice in a brand style sheet in Google Sheets.",
    "hero": ("hero-messaging-architecture", "Messaging architecture for SVG to Slides on five levels, from the lead message down to secondary points"),
    "og": "og-messaging-architecture.png",
    "tldr": [
        "Most messaging problems start <b>upstream of the deck</b>: briefs invented per asset, and a brand that lives in someone&rsquo;s head. Write both down in sheets.",
        "A <b>messaging workshop runs as a Google Form</b>: 38 questions in 11 sections, built by script from one tab.",
        "Answers feed a <b>five-level messaging architecture</b> of 17 lines. Those lines are the briefs Gemini writes every slot from.",
        "<b>Icons and UI mockups</b> live in two library decks of native shapes. Asset decks pull from them by tag.",
        "<b>Page recipes</b> from seven live pages give a formula for each block of a solution or product page.",
        "A <b>brand style sheet</b> holds colours, type, voice and personality, and exports itself as one cell of text.",
        "<b>Roles</b> tie the two sheets together, so a script can set fonts and colours on tagged text boxes.",
        "The <a href=\"#example\">worked example</a> fills all of it in for SVG to Slides.",
    ],
    "body": BODY,
    "sources": [
        ("Use the AI function in Google Sheets (Google Docs Editors Help)", AI_FN),
        ("Edit entire presentations with Gemini in Google Slides (Google Workspace Updates, Oct 30, 2026)", GEM_EDIT),
    ],
}
