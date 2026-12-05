"""Blog post: Update Google Slides collateral from one messaging sheet with Gemini.

Figures are mockups rendered by tools/collateral_images.py. Claims are limited to
Google's own announcement and help pages (see SOURCES) and to what the starter pack does.
"""

PACK = "https://drive.google.com/drive/folders/12DEX6TnEHQ8goCO29j9ubwYfHP5K72-q"
SHEET = "https://docs.google.com/spreadsheets/d/1pqFKmoUejTFxgOmW-TVWAq3HIIl7B6DhzRY1a3qdTYo/copy"
DECK = "https://docs.google.com/presentation/d/%s/copy"
T_ONE = DECK % "1feiCP4d4Gi_crzSQFDib4JgMrdq8pxt6BdLs9JHTucU"
T_BLEED = DECK % "11p2Rb2uAxAQ0Kw4kKt4Rs84bWL3ccV8miyxrEyRlj8A"
T_BRIEF = DECK % "1E4RW38YNuj7lZER7ZM88fDFJtJCFT7kdL01XRPXK5vc"
T_WP = DECK % "1-2caooSTgUQduoKtqya8wmM-9mIW8ncb3NlDu6B6NFQ"
T_BATTLE = DECK % "14sTC645cIijFziQDjfOjiobxQWDKRHECai6jj8d8LW4"
SKILLS = "https://drive.google.com/drive/folders/1nLE-gRlhLr7hRUhoTTagoFaJzTZ3TT7U"

GEM_EDIT = "https://workspaceupdates.googleblog.com/2026/10/edit-entire-presentations-with-gemini-in-Google-Slides.html"
LINKED = "https://support.google.com/docs/answer/7009814"
APPROVALS = "https://support.google.com/drive/answer/9387535"
AI_FN = "https://support.google.com/docs/answer/15877199"

PRE = '<pre style="background:var(--tint);border-radius:10px;padding:14px 16px;font-size:13.5px;line-height:1.55;white-space:pre-wrap;overflow-wrap:anywhere;margin:0 0 1.05em">'

BODY = """
<p>Every product marketing team has a folder of one-pagers, briefs and battlecards that are each slightly wrong. Nobody wrote them badly. The message changed after they were written, and every file holds its own copy of it.</p>
<p>The usual fix is a tracker of which asset says what, plus someone who opens each file in turn. It fails in the same three ways every time:</p>
<ul>
<li>A file gets missed. The tracker says eight assets mention SSO, and there are eleven.</li>
<li>The wording drifts, because each person who updates a file rephrases the line a little.</li>
<li>The layout breaks. The new line is longer than the old one, and nobody checks that it still fits its box.</li>
</ul>

<h2 id="what">Write it once</h2>
<p>What works is writing each message once and having every asset take its copy from there. Google Slides&trade; was missing a piece for that. It can link a chart or a table to Google Sheets&trade;, but a headline in a text box is linked to nothing.</p>
<p>On October 30, 2026, Google announced that <a href="%GEM_EDIT%">Gemini in Google Slides can edit an entire presentation from one prompt</a>. You type one instruction, and Gemini decides which slides it applies to and edits them in place, as ordinary text and shapes. That instruction can point at a file in Drive. Google&rsquo;s own example prompt is &ldquo;Update this presentation to include more details based on [reference file].&rdquo;</p>
<p>Make the reference file your messaging sheet, and updating an asset becomes one prompt. The rest of this post covers the setup that makes that prompt worth running, what to use when you need more control than a prompt gives you, and how the whole thing handles each of the three failures.</p>
<p>This is part 1 of a series. <a href="/blog/messaging-workshop-brand-style-sheet-google-sheets">Part 2</a> covers where the messaging comes from, with a workshop form, a messaging architecture and a brand style sheet.</p>

<h2 id="setup">The setup</h2>
{fig:flow-sheet-to-assets|Flow diagram: plain fact, rules, generated line, then update by Gemini prompt or script into one-pager, solution brief, whitepaper, battlecard and sales deck|Copy flows left to right. The Line column is the only thing that reaches an asset.}
<p>The system has four parts. First, templates at real page sizes, with text boxes built to take new copy. Second, a messaging sheet with one row per message, each holding a brief, a role and a character budget, from which Gemini writes the finished line. Third, an update step: a Gemini prompt for one asset, or a script or agent for all of them. And fourth, rules in the sheet, a recipe per role, the voice and a hard length limit, which take the place of line-by-line sign-off.</p>
<p>The sections below take those parts in order, starting with the page.</p>

<h2 id="sizes">Real page sizes</h2>
<p>A one-pager made on a 16:9 slide and stretched at export looks like a slide, so set the page size first. These are the common collateral sizes:</p>
{fig:asset-sizes|Six page outlines to scale: one-pager, solution brief, whitepaper, A4 one-pager, battlecard, sales deck|Common collateral sizes, to scale.}
<ul>
<li>One-pager: 8.5 &times; 11 in (US Letter) or 21 &times; 29.7 cm (A4), on one page.</li>
<li>Solution brief: the same page, two pages, front and back.</li>
<li>Whitepaper: the same page, one page per slide, with a cover, inside pages and a back.</li>
<li>Battlecard: 11 &times; 8.5 in, landscape, read on screen.</li>
<li>Sales deck: Widescreen 16:9, the Slides default.</li>
</ul>
<ol class="steps">
<li>Open <b>File &rsaquo; Page setup</b>.</li>
<li>Choose <b>Custom</b>.</li>
<li>Enter width and height. Pick inches, centimetres, points or pixels.</li>
<li>Click <b>Apply</b>.</li>
</ol>
{fig:page-setup-custom|Mockup of the Google Slides Page setup dialog set to Custom, 8.5 by 11 inches|Page setup, set to US Letter. Mockup.}
<p>Do this before you design anything, because changing the size later can move and rescale what&rsquo;s already on the page. Page size also applies to the whole file, which means each asset size needs its own file.</p>

<h2 id="bleed">Bleed, for print</h2>
<p>If an asset goes to a printer, it needs <i>bleed</i>: artwork that runs past the trim line, so a slightly off cut doesn&rsquo;t leave a white edge. Slides has no bleed setting, so you make the page bigger instead and keep important content away from the edge.</p>
{fig:bleed-trim-safe|Diagram of an 8.75 by 11.25 inch canvas with a red trim line at 8.5 by 11 and a blue safe margin 0.25 inch inside it|Bleed, trim and safe margin for a US Letter one-pager.}
<p>Add the bleed to every side of the canvas. For Letter with 0.125 in bleed, that makes the canvas 8.75 &times; 11.25 in. Colour blocks and images that touch the edge then run all the way to the canvas edge, while text and logos stay 0.25 in inside the trim. It helps to draw the trim and safe lines as dashed rectangles while you work. Just delete them before you download the PDF.</p>
<p>Ask the printer what bleed they want. 0.125 in (3 mm) is common.</p>

<h2 id="patterns">Layouts that survive a copy change</h2>
<p>Most collateral is built from the same few blocks. Reusing them across assets means a message has the same shape wherever it appears, which is half of what makes it recognisable.</p>
{fig:layout-patterns|Six wireframes: hero block, three up, proof strip, problem and answer, two columns with pull line, closing strip|The six blocks used in the starter templates.}
<p>The text boxes inside those blocks need a few rules, because they&rsquo;re what the copy changes will hit. Use fixed boxes with room to spare, each sized for the longest line you&rsquo;ll allow rather than for today&rsquo;s copy. Give every box one job: a headline box holds a headline, and if a bold lead-in and body text share a box, split them. Give each role one style (eyebrow, headline, subhead, body, stat, label, legal), with the same font, size and colour wherever that role appears.</p>
<p>Let colour blocks carry the layout. A dark band, a tinted strip and one accent colour are enough, and they don&rsquo;t move when the copy changes. And bring logos and icons in as vectors, dropped in as SVG with SVG to Slides, so they stay sharp at print size and can be recoloured.</p>

<h2 id="sheet">The messaging sheet</h2>
<p>The sheet is the only place copy is written. A person writes the brief, and Gemini writes the line from it.</p>
{fig:messaging-sheet|Mockup of the Messages tab with columns Key, Role, Source, Brief, Prompt, Line, Budget, Length, Fits and Used in; one row is flagged Over by 9|The Messages tab. The Line column is the only one that reaches an asset. Mockup.}
<p>Each row is one slot. The Key names it, like <code>headline</code> or <code>benefit_1_title</code>, and the Role says what kind of line it is: eyebrow, headline, subhead, title, body, stat, label, cta or legal. Source records the messaging architecture row the brief is taken from, if any. Part 2 covers the architecture.</p>
<p>The Brief is what the slot has to say, as a plain statement, such as &ldquo;SSO is included on every plan.&rdquo; It&rsquo;s the part a person owns. From it, two columns do the writing. Prompt is a formula that joins the role&rsquo;s recipe, the voice rules and the row&rsquo;s budget into one instruction, and Line holds the finished line, written by the AI function from the prompt and the brief. Budget, Length and Fits then check the result: the character limit for the slot, <code>=LEN()</code> of the line, and a flag when it runs over. Finally, Used in lists the assets that carry the line.</p>
<p>The Line column is the same formula on every row. <a href="%AI_FN%">Sheets has an AI function</a> that takes a prompt and a cell:</p>
%PRE%=AI(E2, D2)</pre>
<p>The prompt in column E is assembled from a <b>Rules</b> tab, which holds four kinds of rule. There&rsquo;s one recipe per role. The headline recipe, for example, is &ldquo;5 to 8 words. Lead with the outcome or the capability. Sentence case, no full stop.&rdquo;, and the CTA recipe is &ldquo;2 to 3 words starting with a verb.&rdquo; Then there&rsquo;s the voice, in two or three sentences, and two standing rules: use only facts found in the brief, and return the line only. Last comes the length rule, with the row&rsquo;s budget as a hard limit in characters. If the brief already fits and follows the recipe, Gemini is told to return it unchanged.</p>
<p>Because every prompt is built from that tab, changing a rule there changes every prompt with it.</p>
<p>The first version of this sheet had a Draft column and an Approved line column that a person filled in. We removed both on November 10. A person now owns the brief and the rules, and the line follows from them.</p>
<p>There are limits we know about. The AI function needs a Google plan that includes Gemini. Google&rsquo;s help page says nested AI functions aren&rsquo;t supported, which is why the prompt sits in its own cell. In our tests, AI formulas written by a script, an import or the API didn&rsquo;t run on their own: they show as text until you select them and click <b>Generate and fill</b>, though one click covers every AI cell in the selection. And a model can miscount characters, which is why the Fits column and the sync script both check the length again.</p>

<h2 id="data">Tables and charts</h2>
<p>Data is the part Slides already handles. Copy a range or a chart in Sheets, paste it into Slides, and choose <b>Link to spreadsheet</b>.</p>
{fig:linked-objects-update|Mockup of a linked table on a slide with an Update button, and the Linked objects sidebar listing a table and a chart with Update all|A linked table and the Linked objects sidebar. Mockup.}
<p>When the sheet changes, the linked object shows an <b>Update</b> button, and <b>Tools &rsaquo; Linked objects</b> lists every linked object in the file, with <b>Update all</b>. Updates are manual, though: someone has to open the file and click. <a href="%LINKED%">Google&rsquo;s help page</a> adds that a table with more than 400 cells pastes unlinked. And an update pulls the sheet&rsquo;s version over any edits made to the object in Slides, so style linked tables in the sheet.</p>
<p>Use linked objects for plan comparisons, spec tables, pricing and charts. A one-cell linked table can also carry a short fixed line, such as a price or a date. It&rsquo;s still a table, though, so it has no text styles from your theme and no autofit. For headlines and body copy, use text boxes.</p>

<h2 id="gemini">One asset, with Gemini</h2>
<p>This is the no-code route. Open the asset, open the Gemini side panel, reference the messaging sheet, and ask for the update. The prompt below is deliberately restrictive, because without those limits Gemini is free to improve on your wording:</p>
%PRE%Update this presentation from the Line column of @Messaging sheet.
Each row's Used in column says which asset it belongs to.
Use the wording exactly. Do not rephrase, add or remove sentences.
Keep every layout, font, colour and image as it is.
Do not add or delete pages.</pre>
{fig:gemini-side-panel-update|Mockup of the Gemini side panel in Google Slides with an update prompt referencing the messaging sheet and a summary of four changed text boxes|The prompt and the change summary. Mockup.}
<p>When Gemini finishes, the side panel lists what it changed. The edits are applied as if you&rsquo;d made them yourself, so undo and version history both work.</p>
<p>A few things to plan around. Gemini chooses which slides change, so compare every changed line with the sheet. Each prompt covers one file, which means ten assets take ten prompts. Google began rolling the feature out on October 29 and said it could take longer than 15 days to appear, and on November 9 our Workspace account still didn&rsquo;t have it: Gemini edited the active slide only. Gemini features also depend on your Google plan, so check Google&rsquo;s help pages for current availability.</p>

<h2 id="slots">Many assets, with named slots</h2>
<p>When every word has to land in a specific box, across a folder of assets, a prompt isn&rsquo;t precise enough. Give the boxes names instead.</p>
{fig:slot-alt-text|Mockup of a headline text box selected in Google Slides with the Alt text panel open and the title set to slot:headline|A slot tag in the alt text title. Mockup.}
<ol class="steps">
<li>Right-click a text box and choose <b>Alt text</b>.</li>
<li>Put <code>slot:headline</code> in the Title. The key matches the Key column in the sheet.</li>
<li>Repeat for every box that takes copy. The starter templates are already tagged.</li>
</ol>
<p>With the tags in place, a script can find each box by name and set its text to the row&rsquo;s line. The starter sheet has one attached, written in Apps Script. It adds a Collateral menu to the sheet&rsquo;s menu bar, next to Help, and adds nothing to Slides:</p>
{fig:sync-menu-assets|Mockup of the Assets tab with a Collateral menu offering Dry run and Sync copy to assets, and a Flags column reporting one line skipped for being over budget|The Assets tab after a sync. One line was skipped for being over budget. The menu has since gained Sync all and the library items. Mockup.}
<ul>
<li><b>Sync all</b> runs the next three items on every deck on the Assets tab.</li>
<li><b>Sync copy to assets</b> writes each line into its tagged box.</li>
<li><b>Apply style</b> sets font, size and colour by role, from the brand style sheet in <a href="/blog/messaging-workshop-brand-style-sheet-google-sheets">part 2</a>.</li>
<li><b>Place icons and UIs</b> swaps tagged icons and mockups for shapes from a library deck. Part 2 covers the libraries.</li>
<li><b>Dry run</b> reports which copy would change and writes nothing.</li>
</ul>
<p>The script is as notable for what it won&rsquo;t do. A line over its budget is skipped and flagged, and so is a line Gemini hasn&rsquo;t generated yet. It never shrinks type or resizes a box, and it never touches a box without a tag.</p>
<p>One practical detail: keep deck URLs on the Assets tab as plain text. Sheets offers to turn a link into a chip, and the script can&rsquo;t read a chip.</p>
<p>An agent can do the same job as the script. The pack has a short <a href="%SKILLS%">agent contract</a>, plus thin instruction files for Gemini, Claude and Codex that all point to it. The contract is seven rules: write only the sheet&rsquo;s finished lines, only into tagged boxes, skip anything over budget, keep the styling, leave the pages alone, look at every changed page, and don&rsquo;t touch a locked asset. Those files still say &ldquo;approved line&rdquo;, which you should read as the Line column.</p>
<p>So which route? Use Gemini&rsquo;s side panel when one person updates one asset and reads the result. Use slots when the wording is fixed and the assets are many.</p>

<h2 id="approvals">Rules instead of approvals</h2>
<p>The first version of this setup had a person approve every line before it could reach an asset. We removed that step. The sheet now carries the constraints, and Gemini writes inside them, which moves the review to where it does the most good:</p>
<ol class="steps">
<li>Review the rules and the briefs. They&rsquo;re short, and they decide every line.</li>
<li>Read the Line column after a change. The Fits column flags anything over budget.</li>
<li>Run <b>Dry run</b> to see which boxes would change.</li>
<li>Sync, then look at every changed page.</li>
</ol>
<p>That trade has a cost, and it&rsquo;s worth being plain about it: nobody signs each sentence, and a generated line can be inside its budget and still be wrong.</p>
<p>If your company needs sign-off, Google Drive&rsquo;s file approvals work on the sheet. Open <b>File &rsaquo; Approvals</b>, add approvers and a due date, and lock the file for the review.</p>
{fig:approvals-sidebar|Mockup of the messaging sheet with the Approvals sidebar showing a pending approval, one approver done and one awaiting review|An approval request on the messaging sheet. Mockup.}
<p>Two details from <a href="%APPROVALS%">Google&rsquo;s help page</a> decide the order of work. Unlocking a file during an approval resets the approvals already given. And edits made after approval leave the approval attached to the previous version. So settle the briefs and rules first, approve, then sync. Approvals are available on eligible work or school accounts.</p>

<h2 id="shift">Budgets, because Slides won&rsquo;t shrink text</h2>
<p>Slides doesn&rsquo;t shrink text to fit a fixed box. A longer line spills out or runs into the element below it, which is why every slot in the sheet has a budget.</p>
{fig:layout-shift-before-after|Two versions of the same one-pager: a 41 character headline that fits and an 88 character headline that spills into the subhead|The same headline box with a line inside its budget and a line over it.}
<p>To set a budget, fill the box with the longest line that still looks right, count the characters, and put that number in the sheet. From then on, fix length in the sheet, where the Fits column shows the problem before any asset changes. An over-budget line stays out until the brief or the rules change and the line is generated again. Skip it. Don&rsquo;t squeeze it.</p>
<p>Even with budgets, look at every page after an update. A character count is an estimate, and wide letters and long words still break lines differently. Update linked objects last, then check the pages they sit on too, because a table with a new row is taller.</p>

<h2 id="failures">The three failures, handled</h2>
<p>Back to where this started. A missed file can&rsquo;t happen quietly any more, because every deck is listed on the Assets tab and Sync all runs on all of them, with Dry run reporting what would change in each before anything is written. Drifting wording has nowhere to come from: there&rsquo;s one Line column, the script writes it into tagged boxes as it is, and the Gemini prompt says to use the wording exactly. And a broken layout is caught before it happens, because every slot has a budget, the Fits column shows an over-budget line in the sheet, and the script skips that line instead of shrinking the type.</p>
<p>What the setup doesn&rsquo;t handle is a line that fits and is wrong. That&rsquo;s why the last step is always a person looking at every changed page.</p>

<h2 id="pack">The starter pack</h2>
<p><a href="%PACK%"><b>Open the Drive folder</b></a>. Everything in it is view-only, so make your own copies.</p>
<ul>
<li><a href="%SHEET%">Messaging sheet</a>, filled in for SVG to Slides: Home, Workshop, Architecture, Messages, Rules, Icons, Library and Assets tabs, with the script attached. Copying the sheet copies the script.</li>
<li><a href="%T_ONE%">One-pager</a>, US Letter.</li>
<li><a href="%T_BLEED%">One-pager with print bleed</a>, 8.75 &times; 11.25 in, with trim and safe guides.</li>
<li><a href="%T_BRIEF%">Solution brief</a>, two pages.</li>
<li><a href="%T_WP%">Whitepaper</a>: cover, inside page, back.</li>
<li><a href="%T_BATTLE%">Battlecard</a>, Letter landscape.</li>
<li><a href="%SKILLS%">Skills and script</a>: the agent contract, Gemini prompts, a Claude skill and a Codex AGENTS.md. The script files in that folder are the earlier, separate versions. The current script is the one attached to the sheet.</li>
<li>Covered in <a href="/blog/messaging-workshop-brand-style-sheet-google-sheets">part 2</a>: the workshop form, the brand style sheet, the icon and UI libraries, and page recipes with two filled-in page decks.</li>
</ul>
<p>The five templates carry sample copy for a fictional product called Relay. Each slot key in a template needs a row with the same key on your Messages tab.</p>
<p>To set up, copy the sheet and reload it. The Collateral menu appears in the sheet, not in Slides. Put the URLs of your own deck copies on the Assets tab, and expect the first run to ask for permission. Run the script from a copy that your own Workspace account owns. When we tried otherwise, a personal Google account of ours refused the request with &ldquo;This app is blocked&rdquo;, and a sheet owned by a different account showed an unverified-app warning.</p>

<h2 id="status">What we have and have not tested</h2>
<p><i>Updated Nov 10, 2026.</i></p>
<p>We&rsquo;ve checked that the templates keep their page sizes and slot tags as Google Slides files, and that the sheet&rsquo;s budget formulas work. We&rsquo;ve run Dry run: on the example sheet it opened four decks and reported between zero and three slots to change in each, with no flags. We&rsquo;ve run Place icons and UIs, which swapped tagged icons and a mockup for library shapes while the decks kept their file IDs. Mockup labels first came in too large and wrapped, and the script now sizes that text from its box.</p>
<p>In an earlier round, we confirmed that the AI function returns a line once you click Generate and fill. That test account then hit the monthly limit for the AI function after five cells, and limits depend on your plan.</p>
<p>We haven&rsquo;t yet checked the new Line formulas. All 82 on the example sheet were still waiting for Generate and fill when we wrote this, so we haven&rsquo;t seen how well Gemini holds the character limits. We also haven&rsquo;t run Sync all end to end with generated lines.</p>
<p>We have tested the Gemini route one slide at a time. On a Workspace account with Gemini, we gave the side panel three lines for the one-pager and told it to use the words exactly. It showed a preview, we clicked Replace, and all three lines landed word for word, with fonts, sizes, page size and slot tags unchanged.</p>
<p>The whole-deck edit wasn&rsquo;t available to us yet. The same account refused the prompt that pointed at the messaging sheet, and Gemini answered that it could only edit the currently active slide. Google said the rollout could take longer than 15 days. Until it reaches you, paste the lines into the prompt, one slide at a time.</p>
<p>We will keep updating this post as we test each part.</p>

<h2 id="rules">Rules of thumb</h2>
<p>Collateral stays current when the copy has one home, every slot has a limit, and a person still looks:</p>
<ul>
<li><b>Write each message once.</b> The sheet is the only place copy changes.</li>
<li><b>Budget every slot.</b> Skip a line that runs over. Never shrink the type to make it fit.</li>
<li><b>Look at every changed page.</b> A character count and a model are both estimates.</li>
</ul>
<p style="font-size:14px;color:var(--mute)">The screens in this post are mockups, not captures of Google&rsquo;s products. Google Slides, Google Sheets, Google Drive and Gemini are trademarks of Google LLC.</p>
"""

for k, v in {"GEM_EDIT": GEM_EDIT, "LINKED": LINKED, "APPROVALS": APPROVALS, "AI_FN": AI_FN, "PRE": PRE, "PACK": PACK,
             "SHEET": SHEET, "T_ONE": T_ONE, "T_BLEED": T_BLEED, "T_BRIEF": T_BRIEF, "T_WP": T_WP, "T_BATTLE": T_BATTLE, "SKILLS": SKILLS}.items():
    BODY = BODY.replace(f"%{k}%", v)

POST = {
    "slug": "google-slides-collateral-messaging-sheet-gemini",
    "date": "2026-11-09",
    "date_h": "Nov 9, 2026, updated Nov 10",
    "read": "14 min read",
    "jump": ("pack", "<b>Skip ahead:</b> the Drive starter pack with templates, the messaging sheet, prompts and the sync script"),
    "kicker": "Product marketing in Slides",
    "title": "Update Google Slides collateral from one messaging sheet with Gemini",
    "h1": "Collateral goes stale one file at a time. Update it from one sheet.",
    "dek": "Write each message once, in a sheet. Gemini writes each line to a recipe and a character limit, and a script puts it into every one-pager, brief, whitepaper and battlecard that uses it.",
    "desc": "Gemini in Google Slides can now edit a whole deck from one prompt. How to pair it with a messaging sheet, real page sizes, slot tags, copy rules and a free starter pack.",
    "hero": ("hero-collateral-gemini", "Mockup of a one-pager in Google Slides with the Gemini side panel showing an update prompt and a summary of changed text boxes"),
    "og": "og-collateral-gemini.png",
    "tldr": [
        "Collateral goes out of date because <b>every file holds its own copy of the message</b>. Keep the copy in one sheet and push it out.",
        "Since Oct 30, 2026, <b>Gemini in Google Slides can edit a whole presentation from one prompt</b> that points at a Drive file. Point it at the <b>messaging sheet</b> to update one asset.",
        "For exact wording across many assets, <b>tag text boxes with a slot name</b> and use a script or an agent.",
        "<b>Gemini writes each line</b> to a recipe, voice rules and a hard character limit. Nobody approves each line, so a person looks at every changed page.",
        "The <a href=\"#pack\">starter pack</a> has five templates, the sheet, prompts and the script.",
    ],
    "body": BODY,
    "sources": [
        ("Edit entire presentations with Gemini in Google Slides (Google Workspace Updates, Oct 30, 2026)", GEM_EDIT),
        ("Link a chart, table, or slides to Google Docs or Slides (Google Docs Editors Help)", LINKED),
        ("Get approvals on files in Google Drive (Google Drive Help)", APPROVALS),
        ("Use the AI function in Google Sheets (Google Docs Editors Help)", AI_FN),
    ],
}
