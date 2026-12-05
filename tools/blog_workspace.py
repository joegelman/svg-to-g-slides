"""Workspace-for-PMM posts on svgslid.es/blog (Jul to Dec 2026).

Each post is dated shortly after the Google feature it builds on. Body links only
point back to posts dated earlier; links to later posts live in "related" (rendered
as a Related posts block) or in a clearly labelled update note.

Figures are mockups rendered by tools/workspace_images.py, coloured by the post's
product (see PRODUCTS in build_site.py). Claims stay within the linked sources.
Scripts are written against Google's Apps Script reference; each post says what
we have and have not run.
"""
import re
import html as _html

# ---------------------------------------------------------------- links
SITE_HOME = "/"
G_INSERT = "/guides/insert-svg-into-google-slides"
G_SUPPORT = "/guides/does-google-slides-support-svg"
G_RECOLOR = "/guides/recolor-svg-in-google-slides"
G_LOGOS = "/guides/svg-logos-icons-google-slides"
G_VS = "/guides/svg-vs-png-google-slides"
G_CONVERT = "/guides/svg-to-google-slides-converter"
P1 = "/blog/google-slides-collateral-messaging-sheet-gemini"
P2 = "/blog/messaging-workshop-brand-style-sheet-google-sheets"
LS = "/blog/letter-spacing-google-slides"

S_UI = "/blog/native-ui-mockups-google-slides"
S_AUDIT = "/blog/audit-gemini-whole-deck-edits-google-slides"
S_MATRIX = "/blog/competitor-matrix-google-sheets-gemini-citations"
S_CHARTS = "/blog/on-brand-charts-google-slides"
S_STUDIO = "/blog/workspace-studio-shared-files-messaging-flow"
S_SKILLS = "/blog/gemini-skills-messaging-recipes"
S_PROOF = "/blog/customer-proof-points-expiry-google-sheets"
S_MEET = "/blog/google-meet-notes-screenshots-slide-objections"
S_QUIZ = "/blog/sales-enablement-quiz-google-forms"
S_LOC = "/blog/localize-one-pager-google-slides"

LINUS = "https://www.youtube.com/channel/UCSb-xYOELhIqVr2n9s-b_4w"
WILL = "https://www.youtube.com/@WillPaterson"
FUTUR = "https://thefutur.com/"

U_WHOLE = "https://workspaceupdates.googleblog.com/2026/10/edit-entire-presentations-with-gemini-in-Google-Slides.html"
U_CITE = "https://workspaceupdates.googleblog.com/2026/10/fill-with-gemini-now-provides-cell-level-citations-for-web-sources-and-supports-larger-requests.html"
U_AI_FN = "https://support.google.com/docs/answer/15877199"
U_SKILLS = "https://workspaceupdates.googleblog.com/2026/09/skills-gemini-app-workspace.html"
U_SKILLS_SHARE = "https://workspaceupdates.googleblog.com/2026/11/share-skills-add-files-from-Drive-Notebook-Photos-to-skills-Gemini-app.html"
U_SKILLS_T = "https://knowledge.workspace.google.com/admin/generative-ai/gemini-app/about-the-transition-to-skills"
U_STUDIO = "https://support.google.com/workspace-studio/answer/16444479"
U_STUDIO_STEPS = "https://support.google.com/workspace-studio/answer/16765661"
U_STUDIO_OCT = "https://workspaceupdates.googleblog.com/2026/10/new-logic-and-search-steps-in-workspace-Studio-help-expand-automation-capabilities.html"
U_STUDIO_SEP = "https://workspaceupdates.googleblog.com/2026/09/automate-drive-gmail-and-google-chat-actions-with-new-steps-in-Workspace-Studio.html"
U_MEET = "https://workspaceupdates.googleblog.com/2026/08/visual-screenshots-now-included-in-Google-Meet-meeting-notes.html"
U_MEET_HELP = "https://support.google.com/meet/answer/14754724"
U_QUIZ = "https://workspaceupdates.googleblog.com/2026/07/use-gemini-in-google-forms-to-quickly-create-a-new-quiz.html"
U_FORMAPP = "https://developers.google.com/apps-script/reference/forms"
U_FILL_LANG = "https://workspaceupdates.googleblog.com/2026/07/fill-with-gemini-in-sheets-now-available-in-11-additional-languages.html"
U_BOX = "https://androidauthority.com/google-sheets-adds-box-plot-support-3726846"
U_COMBO = "https://workspaceupdates.googleblog.com/2026/07/import-and-create-combo-charts-in-Google-Sheets.html"
U_SCATTER = "https://workspaceupdates.googleblog.com/2026/07/create-and-import-scatter-charts-with-multiple-x-series-in-Google-Sheets.html"
U_LINKED = "https://support.google.com/docs/answer/7009814"
U_SLIDESAPP = "https://developers.google.com/apps-script/reference/slides"
U_FIGMA_SVG = "https://help.figma.com/hc/en-us/articles/13402894554519"

TM = '<p style="font-size:14px;color:var(--mute)">The screens in this post are mockups, not captures of Google&rsquo;s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.</p>'


def _sub(body, extra=None):
    keys = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, str)}
    for k in list(keys):
        for suf in ("_GS", "_TXT"):
            if k.endswith(suf):
                keys[k[: -len(suf)]] = _html.escape(keys[k], quote=False)
    keys.update(extra or {})
    return re.sub(r"%([A-Z0-9_]+)%", lambda m: keys.get(m.group(1), m.group(0)), body)


def _md(p):
    """Plain markdown twin built from the HTML body."""
    b = re.sub(r"<script.*?</script>", "", p["body"], flags=re.S)
    b = re.sub(r"\{fig:[^|}]+\|[^|}]+\|([^}]*)\}", lambda m: f"\n[Figure: {m.group(1)}]\n", b)
    b = re.sub(r"<pre[^>]*>(.*?)</pre>", lambda m: "\n" + "\n".join("    " + l for l in re.sub(r"</?code>", "", m.group(1)).strip("\n").split("\n")) + "\n", b, flags=re.S)
    b = re.sub(r"<button[^>]*>.*?</button>", "", b, flags=re.S)
    b = re.sub(r'<a [^>]*?href="([^"]+)"[^>]*>(.*?)</a>', lambda m: f"{m.group(2)} ({m.group(1) if m.group(1).startswith('http') else 'https://svgslid.es' + m.group(1)})", b)
    b = re.sub(r"<h2[^>]*>(.*?)</h2>", r"\n## \1\n", b)
    b = re.sub(r"<h3[^>]*>(.*?)</h3>", r"\n### \1\n", b)
    b = re.sub(r"<li>", "- ", b)
    b = re.sub(r"<tr>(.*?)</tr>", lambda m: "| " + " | ".join(re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", m.group(1))) + " |\n", b, flags=re.S)
    b = re.sub(r"</?(b|strong)>", "**", b)
    b = re.sub(r"</?(i|em)>", "*", b)
    b = re.sub(r"</?code>", "`", b)
    b = re.sub(r"<[^>]+>", "", b)
    b = _html.unescape(b)
    b = re.sub(r"\n{3,}", "\n\n", b).strip()
    tl = "\n".join("- " + _html.unescape(re.sub(r"<[^>]+>", "", x)) for x in p["tldr"])
    return f"# {_html.unescape(p['h1'])}\n\n*{p['date_h']} · svgslid.es blog*\n\n{_html.unescape(p['dek'])}\n\n## TL;DR\n{tl}\n\n{b}\n"


def _read(body):
    words = len(re.sub(r"<[^>]+>", " ", body).split())
    return f"{max(3, round(words / 230))} min read"


POSTS = []


def post(**kw):
    kw["body"] = _sub(kw["body"])
    kw["tldr"] = [_sub(x) for x in kw["tldr"]]
    kw.setdefault("read", _read(kw["body"]))
    kw["md"] = _md(kw)
    POSTS.append(kw)


# ====================================================================== 1. Localization (Sheets, Jul 31)
post(
    slug="localize-one-pager-google-slides",
    product="sheets",
    date="2026-07-31", date_h="Jul 31, 2026",
    kicker="Localization",
    title="Localize a One-Pager in Google Slides Without Breaking the Layout",
    h1="Translations don't break the copy. They break the layout.",
    dek="Translated lines run long, and the page gives way before the words do. Give every slot a budget per language, draft in Sheets, and catch the overflow before it reaches the page.",
    desc="A Sheets-first way to localize Google Slides one-pagers and decks: a budget per slot per language, AI-drafted translations held to that budget, and a fit check before anything lands on the page.",
    hero=("hero-loc", "Three versions of the same one-pager in English, German and Japanese, with the German headline flagged as over budget"),
    og="og-loc.png",
    tldr=[
        "Translated copy breaks the layout before it breaks the meaning. German and French lines often run longer than English. Japanese is shorter in characters but wider per character.",
        "Keep one row per slot in Sheets and one column per language, each with its own <b>character budget</b>.",
        "Draft with the Sheets AI function. Fill with Gemini now works in 11 more languages. A native speaker approves.",
        "Flag anything over budget in the sheet. Fix length there, never by shrinking type on the page.",
    ],
    body="""
<h2 id="problem">The page breaks before the translation does</h2>
<p>Localization gets planned as a language problem: find a translator, agree the terms. The first thing that actually breaks is the layout.</p>
<p>A one-pager is built around its English copy. The headline box is sized for eight words. The three benefit columns are sized for two short lines each. Then the German version arrives, and three things happen:</p>
<ul>
<li><b>The headline wraps</b> into the subhead below it.</li>
<li><b>The benefit columns go uneven:</b> one at two lines, the next at four.</li>
<li><b>Someone shrinks the German type</b> to make it fit, and the German page no longer matches anything else in the brand.</li>
</ul>
<p>You can fix it slide by slide, file by file, every launch. Or you can treat length as data and catch it before it reaches a page. The second way takes one sheet.</p>

<h2 id="sheet">One row per slot, one column per language</h2>
<p>Every text box on the page is a slot with a key: <code>headline</code>, <code>subhead</code>, <code>benefit_1_title</code>. The sheet has one row per key. Each language gets a copy column and a budget column.</p>
{fig:loc-sheet|Mockup of a localization sheet with Key, English, Budget, German, German budget, Fits columns and one German headline flagged over budget|One row per slot. The German headline is 11 characters over. Mockup.}
<ul>
<li><b>Key:</b> the slot name. It never changes between languages.</li>
<li><b>Source line:</b> the approved English line.</li>
<li><b>Budget per language:</b> the most characters that slot can hold in that language, at that size, in that font. Set it by filling the box until it looks full, then counting.</li>
<li><b>Fits:</b> <code>=IF(LEN(D2)&lt;=E2,"OK","Over by "&amp;(LEN(D2)-E2))</code></li>
</ul>
<p>Budgets differ by language for two reasons. Some languages need more letters to say the same thing. And a character count is a stand-in for width: a Japanese character takes far more room than a Latin <i>i</i>. Measure each language in its own font.</p>

<h2 id="draft">Draft the translation in the sheet</h2>
<p>Google announced on July 7 that <a href="%U_FILL_LANG%">Fill with Gemini in Sheets works in 11 more languages</a>. Fill with Gemini runs on the <a href="%U_AI_FN%">AI function</a>, so you can write the budget into the prompt:</p>
<pre>=AI("Translate this product marketing line into German. Keep it under "&amp;E2&amp;" characters. Plain, specific, no exclamation marks.", B2)</pre>
<p>Three rules keep this safe:</p>
<ul>
<li><b>A draft is a draft.</b> A native speaker who knows the product approves every line. Machine drafts miss product terms and register.</li>
<li><b>Keep a glossary tab.</b> Product names, feature names and terms you never translate. Paste the relevant terms into the prompt.</li>
<li><b>Keep draft and approved separate.</b> A formula can recalculate. An approved line must not. Paste approved lines as values.</li>
</ul>

<h2 id="fit">Catch overflow in the sheet, not on the page</h2>
{fig:loc-expansion|The same headline box filled with English, French, German and Japanese versions of one line, with bars comparing each line to its budget|One headline, four languages, one box. Budgets are set per language.}
<p>When a line is over budget, shorten the line. Do not shrink the font for one language. A German headline set smaller than the English one breaks the type system you built for every other asset, and readers notice.</p>
<p>Some fixes that work:</p>
<ul>
<li><b>Write a shorter source line.</b> If three languages run over, the English line is too long for the layout.</li>
<li><b>Allow a two-line headline</b> in the layout, and budget for two lines in every language.</li>
<li><b>Split long compounds</b> with your translator, or choose a shorter term from the glossary.</li>
</ul>
<p>That covers all three breaks. A wrapping headline and uneven columns show up as Over in the sheet before anything reaches the page, and nobody shrinks type because the line is fixed first.</p>

<h2 id="fonts">Your brand font may not cover every script</h2>
<p>Your brand font may not cover every script. Overpass, our headline font, has no Japanese glyphs. Pick a fallback per language and record it in the sheet, so everyone uses the same one. Google Fonts has Noto families for most scripts. Re-measure budgets in the fallback font.</p>
<p>Check letter spacing too. A tracked-out all-caps eyebrow in English can look wrong in a script with no capitals. Set tracking per language.</p>

<h2 id="pages">One file per language</h2>
<ul>
<li>Make a copy of the finished English file for each language. Keep page size, layout and slot names identical.</li>
<li>Name files the same way: <code>One-pager - Relay - de-DE</code>.</li>
<li>Paste approved lines slot by slot. If you tag text boxes with their key in the alt text title, a script can do this for every language at once.</li>
<li>Look at every page after the copy lands. A count is an estimate; line breaks still surprise.</li>
</ul>
<p>Logos and icons should not change between languages. Keep them as vectors so one file serves every version: see <a href="%G_LOGOS%">how to add a logo to Google Slides as an editable SVG</a>.</p>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Checked in Sheets:</b> the LEN-based fit formula.</li>
<li><b>Not checked by us:</b> translation quality from the AI function in each of the 11 new languages. Google&rsquo;s post lists them; treat every draft as a draft.</li>
</ul>
<p><i>Update, Nov 2026:</i> the slot-and-sync approach mentioned above is now written up in full in <a href="%P1%">Update Google Slides collateral from one messaging sheet with Gemini</a>.</p>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Budget per language.</b> Measure each slot in each language, in that language&rsquo;s font.</li>
<li><b>Fix length in the sheet.</b> Shorten the line. Never shrink the type for one language.</li>
<li><b>Treat machine drafts as drafts.</b> A native speaker who knows the product approves every line.</li>
</ul>
""" + TM,
    sources=[("Fill with Gemini in Sheets now available in 11 additional languages (Google Workspace Updates, Jul 7, 2026)", U_FILL_LANG),
             ("Use the AI function in Google Sheets (Google Docs Editors Help)", U_AI_FN)],
    related=["google-slides-collateral-messaging-sheet-gemini", "letter-spacing-google-slides", "on-brand-charts-google-slides"],
)

# ====================================================================== 2. Forms quiz (Forms, Aug 4)
QUIZ_GS = """function buildMessagingQuiz() {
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
}"""

post(
    slug="sales-enablement-quiz-google-forms",
    product="forms",
    date="2026-08-04", date_h="Aug 4, 2026",
    kicker="Sales enablement",
    title="Certify Reps on New Messaging with a Google Forms Quiz",
    h1="The deck changed. What reps say didn't.",
    dek="A launch isn't landed until the people selling it can say it. Build a short quiz from the messaging, score it in Sheets, and follow up with whoever missed.",
    desc="Turn approved product messaging into a Google Forms quiz for sales enablement, with Gemini's new quiz generation or a short Apps Script that uses retired lines as wrong answers.",
    hero=("hero-quiz", "Google Forms quiz question asking which line leads the SSO story, with the approved line selected"),
    og="og-quiz.png",
    tldr=[
        "A launch isn&rsquo;t done until reps can say the new message. Ten questions show who can.",
        "Since July 30, <b>Help me create</b> in Google Forms can generate a quiz, with correct answers, from a prompt and files.",
        "The best wrong answers are your own retired lines. They are plausible because you used to say them.",
        "Score in Sheets, set a pass mark, and follow up one to one.",
        "Keep it to ten questions. It checks recall of the message, not product knowledge.",
    ],
    body="""
<h2 id="why">A message nobody can repeat isn't launched</h2>
<p>Enablement usually measures attendance: who came to the session, who opened the deck. Attendance doesn&rsquo;t tell you who can say the new message.</p>
<p>Product marketing ships the new positioning, the deck, the one-pager. Two weeks later a rep describes the product the old way on a call. The assets changed. The words in people&rsquo;s mouths didn&rsquo;t.</p>
<p>A ten-question quiz after the enablement session tells you who has the new message and who needs a second pass. Google Forms has done quizzes for years. What changed is how fast you can build one.</p>
<p>A quiz fails in three ways. The wrong answers are so obviously wrong that everyone passes. The questions test details nobody needs to say. Or the results go on a leaderboard, and a check becomes a contest.</p>

<h2 id="gemini">Route 1: let Gemini draft the quiz</h2>
<p>On July 30, Google announced that <a href="%U_QUIZ%">Help me create in Google Forms now generates quizzes</a>. You describe the quiz in a prompt and point it at files, including PDFs. Gemini drafts the questions, sets quiz settings and marks the correct answers.</p>
<pre>Create a 10-question multiple choice quiz for account executives on our new SSO messaging.
Use only the approved lines in the attached messaging doc as correct answers.
Each question gets three wrong answers that sound plausible. Do not invent product facts.</pre>
<p>Read every question before you send it. Gemini decides what to ask, and it may test a detail that doesn&rsquo;t matter. Delete those. Check every correct answer against the messaging doc word for word.</p>
<p>Availability per Google&rsquo;s post: Business Standard and Plus, Enterprise Standard and Plus, Education Plus.</p>

<h2 id="script">Route 2: build it from the messaging sheet</h2>
<p>If your messages already live in a sheet, a script gives you exact control. The trick is the wrong answers. Generic distractors are easy to spot. Your <b>retired lines</b> are not: they are what the team said last quarter, and they are what a rep will say if the new message didn&rsquo;t stick.</p>
{fig:quiz-from-sheet|Diagram: sheet rows with Question, Approved line and three Retired lines become a multiple choice question with one correct answer|Approved line becomes the correct answer. Retired lines become the wrong ones.}
<p>Add a Question column and up to three Retired columns to the Messages tab. Then, in the sheet, open <b>Extensions &rsaquo; Apps Script</b> and paste:</p>
<pre>%QUIZ%</pre>
<p>Run <code>buildMessagingQuiz</code>. It creates a quiz form, one question per row, with the approved line marked correct and the options shuffled, and sends responses to a new tab in the same spreadsheet. The <a href="%U_FORMAPP%">FormApp reference</a> covers every call it uses.</p>

<h2 id="score">Score it and follow up</h2>
{fig:quiz-results|Mockup of a Form responses tab with name, score and pass columns; two reps below the pass mark are highlighted|Responses land in the sheet with a score. Mockup.}
<ul>
<li><b>Pass mark:</b> 8 of 10 is a reasonable start. Add a column: <code>=IF(C2&gt;=8,"Pass","Follow up")</code>.</li>
<li><b>Look at the misses by question,</b> not only by person. If half the team picks the same retired line, the message is the problem, not the reps.</li>
<li><b>Follow up one to one.</b> A short call beats a public leaderboard.</li>
<li><b>Re-run after a change.</b> When a line changes, it moves to a Retired column and becomes a wrong answer in the next quiz.</li>
</ul>
<p>Back to the three failures. Retired lines make wrong answers people actually pick. Ten questions, all about lines, keep the quiz on the message. One-to-one follow-up keeps it a check.</p>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Not yet run by us:</b> the script above. It is written against the FormApp reference. Run it on a copy of your sheet first.</li>
<li><b>Not yet tried by us:</b> quiz generation with Help me create. Our account did not have it when we wrote this.</li>
</ul>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Use retired lines as wrong answers.</b> They&rsquo;re what reps will say if the new line didn&rsquo;t stick.</li>
<li><b>Ask about lines, not details.</b> Ten questions, all on the message.</li>
<li><b>Follow up one to one.</b> A miss is a conversation, not a ranking.</li>
</ul>
""" + TM,
    sources=[("Use Gemini in Google Forms to quickly create a new quiz (Google Workspace Updates, Jul 30, 2026)", U_QUIZ),
             ("Forms Service reference (Google Apps Script)", U_FORMAPP)],
    related=["messaging-workshop-brand-style-sheet-google-sheets", "gemini-skills-messaging-recipes", "workspace-studio-shared-files-messaging-flow"],
)

# ====================================================================== 3. Meet objections (Meet, Aug 12)
post(
    slug="google-meet-notes-screenshots-slide-objections",
    product="meet",
    date="2026-08-12", date_h="Aug 12, 2026",
    kicker="Deck feedback",
    title="Find Which Slide Draws Objections with Google Meet Notes Screenshots",
    h1="Every deck has a slide that loses the room. Find it.",
    dek="Meet notes now capture the slide on screen. Log each objection against that slide and the weak spots in your deck show up in a week.",
    desc="Google Meet's Take notes for me now embeds screenshots of presented slides. Use them to log sales call objections per slide in Google Sheets and find which slides of a sales deck need work.",
    hero=("hero-meet", "Meet notes document with an embedded slide screenshot and two objections logged next to it"),
    og="og-meet.png",
    tldr=[
        "Objections tend to cluster on a few slides. Call notes rarely say which ones.",
        "Since August 3, Meet&rsquo;s <b>Take notes for me</b> can embed screenshots of presented content, such as slides, in the notes doc.",
        "That ties what was said to the slide on screen. Log each objection with the slide it came up on.",
        "A simple Objections tab plus COUNTIFS shows which slides draw pushback.",
        "Presenters are notified and can turn capture off. Tell prospects notes are being taken.",
    ],
    body="""
<h2 id="gap">Call notes lose the slide</h2>
<p>The usual way to find a weak slide is to ask the reps. Reps remember the call, not the slide.</p>
<p>Call notes say &ldquo;pricing concern&rdquo; or &ldquo;asked about SSO.&rdquo; They rarely say which slide was up. So when product marketing asks which part of the deck isn&rsquo;t working, the answer is a guess.</p>
<p>On August 3, Google <a href="%U_MEET%">started including screenshots of presented content in Meet&rsquo;s meeting notes</a>. When you present during a call with <b>Take notes for me</b> on, Gemini can capture slides, charts and diagrams into the notes document, next to the summary. Now the notes know which slide was on screen.</p>
{fig:meet-notes-doc|Mockup of a Google Docs meeting notes document with a captured slide image, summary bullets and an objection highlighted|Meeting notes with a captured slide. Mockup.}

<h2 id="setup">Before the call</h2>
<ul>
<li><b>Present from Slides inside Meet.</b> Screenshots cover presented content.</li>
<li><b>Number your slides</b> and give each a short title in the speaker notes or on the slide. A screenshot is easier to log when the slide says &ldquo;7 &middot; Pricing.&rdquo;</li>
<li><b>Tell the prospect notes are being taken.</b> Meet notifies the presenter that Gemini may capture screenshots, and the feature can be turned off from the notes panel. Admins can also require consent before notes start.</li>
</ul>

<h2 id="log">After the call: one row per objection</h2>
<p>Open the notes doc. For each objection, add a row to an Objections tab in your deck-feedback sheet.</p>
{fig:objection-tab|Mockup of an Objections tab with Date, Deal, Slide, Objection, Category and Quote columns|One row per objection, keyed to the slide. Mockup.}
<ul>
<li><b>Slide:</b> the number and title from the screenshot.</li>
<li><b>Objection:</b> one plain sentence. &ldquo;Thinks SSO costs extra.&rdquo;</li>
<li><b>Category:</b> a short fixed list: price, security, fit, proof, competitor, timing.</li>
<li><b>Quote:</b> the prospect&rsquo;s words, if the notes have them.</li>
</ul>
<p>Gemini in the Docs side panel can draft this for you from the notes. Ask for a table with those columns, then check each row against the notes before you paste it.</p>

<h2 id="heat">Ten calls are enough to see the pattern</h2>
<p>On a Summary tab, list the slides and count:</p>
<pre>=COUNTIFS(Objections!C:C, A2)</pre>
<p>Add a colour scale to the count column and you have a heat map of the deck. After ten calls the pattern is usually obvious: one or two slides draw most of the pushback.</p>
{fig:objection-heatmap|Grid of twelve slide thumbnails with objection counts; slide 7 Pricing has the most and is shaded darkest|Objections per slide after ten calls. Illustrative numbers.}
<p>Read the hot slides with the quotes next to them. Often the fix is a missing proof point or an unclear line, not a missing feature. Those are product marketing fixes.</p>

<h2 id="later">Automating the log</h2>
<p>Workspace Studio has a starter that runs when a meeting transcript is ready, and steps that can ask Gemini and add rows to a sheet. That could write the Objections tab for you. Google&rsquo;s <a href="%U_STUDIO_STEPS%">starter guide</a> notes that this starter fires on the transcript, not on Gemini&rsquo;s notes, so whether a flow sees the slide screenshots is something to test. We haven&rsquo;t yet.</p>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Checked in Sheets:</b> the COUNTIFS summary formula.</li>
<li><b>Not yet checked by us:</b> screenshot capture itself. It was rolling out when we wrote this; availability depends on your Workspace edition and admin settings.</li>
</ul>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Log the slide with the objection.</b> A complaint without a slide number can&rsquo;t be fixed.</li>
<li><b>Count by slide, read by quote.</b> The count finds the slide. The quotes say what&rsquo;s wrong with it.</li>
<li><b>Tell prospects notes are on.</b> Every call, before you present.</li>
</ul>
""" + TM,
    sources=[("Visual screenshots now included in Google Meet meeting notes (Google Workspace Updates, Aug 3, 2026)", U_MEET),
             ("Take notes for me in Google Meet (Google Meet Help)", U_MEET_HELP),
             ("Guide to Starters & Steps in Workspace Studio", U_STUDIO_STEPS)],
    related=["workspace-studio-shared-files-messaging-flow", "customer-proof-points-expiry-google-sheets", "sales-enablement-quiz-google-forms"],
)

# ====================================================================== 4. Proof expiry (Studio, Sep 9)
post(
    slug="customer-proof-points-expiry-google-sheets",
    product="studio",
    date="2026-09-09", date_h="Sep 9, 2026",
    kicker="Proof library",
    title="Customer Proof Points Expire. Track Them in Google Sheets.",
    h1="Customer proof points expire. Track them.",
    dek="Logos, quotes and case studies come with permission, and permission has an end date. Keep a proof library in Sheets and get warned before a quote goes stale.",
    desc="A Google Sheets proof library for customer logos, quotes and case studies, with permission scope and expiry dates, plus a Workspace Studio flow that warns you before a proof point expires.",
    hero=("hero-proof", "Proof library sheet with permission scope and days-left columns; one customer quote flagged as expiring in 12 days"),
    og="og-proof.png",
    tldr=[
        "Every customer logo and quote you use was approved by someone, for some use, until some date. Write all three down.",
        "One row per proof point: claim, customer, scope, source of approval, expiry, days left, used in.",
        "A Workspace Studio flow can check the sheet weekly and post what is about to expire to Chat.",
        "September&rsquo;s new Studio steps (Move Drive file, Copy Drive file) can also move retired assets out of the way.",
    ],
    body="""
<h2 id="risk">The logo strip nobody re-checked</h2>
<p>A customer agreed to a logo on the website two years ago. Their champion left. The logo is still on the homepage, in four decks and on a printed one-pager. Nobody knows whether the permission covered print.</p>
<p>Proof points are borrowed. Treat them like anything else with a licence: record the terms, and track the end date. Borrowed proof goes wrong in three ways:</p>
<ul>
<li><b>The permission ends</b> and nobody notices.</li>
<li><b>The scope was narrower than the use.</b> Approved for the website, printed on a one-pager.</li>
<li><b>Nobody can list the files</b> that carry it, so a withdrawn quote stays in some of them.</li>
</ul>

<h2 id="sheet">Write down the terms, not just the logo</h2>
{fig:proof-columns|Mockup of a Proof tab with Claim, Customer, Scope, Approved by, Source, Expires, Days left and Used in columns|One row per proof point. Mockup.}
<ul>
<li><b>Claim:</b> the exact words you use. &ldquo;Cut file transfer tickets by 60%.&rdquo;</li>
<li><b>Customer</b> and <b>contact</b> who approved it.</li>
<li><b>Scope:</b> logo, name only, quote, case study, website, print, events. A dropdown keeps it consistent.</li>
<li><b>Source:</b> a link to the approval: an email, a signed form, a comment in a doc.</li>
<li><b>Expires:</b> the date the permission ends, or a review date if it has none. One year is a sensible default.</li>
<li><b>Days left:</b> <code>=IF(G2="","No date",G2-TODAY())</code>, with red under 30 and amber under 90.</li>
<li><b>Used in:</b> every asset that carries it.</li>
</ul>
<p>The <b>Used in</b> column is what makes expiry cheap to handle. When a quote ends, you already know which files to open.</p>

<h2 id="flow">Get warned before it expires</h2>
<p>Workspace Studio builds flows from starters and steps, without code. A weekly flow with two steps is enough here:</p>
{fig:proof-flow|Workspace Studio flow: on a schedule every Monday, read rows from the Proof sheet, ask Gemini to list rows with fewer than 30 days left, notify the proof owner in Chat|A weekly check, built from a starter and three steps. Mockup.}
<ol class="steps">
<li><b>Starter:</b> on a schedule, every Monday morning.</li>
<li><b>Step:</b> ask Gemini, with the Proof sheet as its source, to list rows with fewer than 30 days left, with the claim, customer and Used in.</li>
<li><b>Step:</b> notify the proof owner in Chat.</li>
</ol>
<p>On September 2, Google added <a href="%U_STUDIO_SEP%">four new Studio steps</a>: Move Drive file, Copy Drive file, Send a Chat reply and Reply to email. Move Drive file lets the same flow move an expired logo file from your shared assets folder to a Retired folder, so nobody drops it into a new deck.</p>
<p>One constraint to plan around: <a href="%U_STUDIO%">Google&rsquo;s getting-started guide</a> says flows fail on files in shared drives or shared folders, and on spreadsheets that use IMPORTRANGE. Keep the sheet the flow reads private to the flow owner.</p>

<h2 id="assets">Make every use findable</h2>
{fig:proof-on-asset|One-pager logo strip with five customer logos; one logo outlined in red with a note that permission expired|An expired logo, caught before the next print run.}
<ul>
<li><b>Logos as vectors.</b> A customer logo pasted as a PNG goes soft in print and can&rsquo;t be recoloured for a one-colour strip. <a href="%G_LOGOS%">Add the logo to Google Slides as an SVG</a> and <a href="%G_RECOLOR%">recolour it</a> to match the strip.</li>
<li><b>Tag each logo</b> in its alt text title with the proof row key, such as <code>proof:acme-logo</code>. Then a search, by hand or by script, finds every use.</li>
<li><b>Quotes keep their attribution</b> exactly as approved: name, title, company.</li>
</ul>
<p>Back to the three failures. Days left and the weekly flow catch an ending permission. The Scope column stops a web-only quote reaching print. Used in and the alt-text tag list every file that carries it.</p>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Checked in Sheets:</b> the Days left formula.</li>
<li><b>Not yet built by us:</b> the Studio flow above. Starter and step names follow Google&rsquo;s help pages; your Studio may label them slightly differently.</li>
</ul>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Record the scope.</b> Web, print and events are different permissions.</li>
<li><b>Date every proof point.</b> No end date means a one-year review date.</li>
<li><b>List every use.</b> When a quote ends, the Used in column says which files to open.</li>
</ul>
""" + TM,
    sources=[("Automate Drive, Gmail, and Google Chat actions with new steps in Workspace Studio (Google Workspace Updates, Sep 2, 2026)", U_STUDIO_SEP),
             ("Get started with Google Workspace Studio (Workspace Studio Help)", U_STUDIO),
             ("Guide to Starters & Steps in Workspace Studio", U_STUDIO_STEPS)],
    related=["workspace-studio-shared-files-messaging-flow", "competitor-matrix-google-sheets-gemini-citations", "google-slides-collateral-messaging-sheet-gemini"],
)

# ====================================================================== 5. Skills (Gemini, Oct 8)
SKILL_TXT = """Name: Headline recipe
When to use: writing or rewriting a headline for a one-pager, solution brief, deck title slide or landing page.

Instructions:
1. Start from the approved fact the user gives you. Do not add claims.
2. Lead with what the customer can do, in their words. Active voice.
3. 6 to 9 words. Never over the character budget if one is given.
4. No superlatives, no exclamation marks, no em dashes.
5. Banned: "seamless", "revolutionary", "unlock", "empower", "next-generation".
6. Return three options, each with its character count.

Reference: @Brand style sheet (Voice and Type tabs)"""

post(
    slug="gemini-skills-messaging-recipes",
    product="gemini",
    date="2026-10-08", date_h="Oct 8, 2026",
    kicker="Brand voice",
    title="Turn Your Messaging Recipes into Gemini Skills for Docs and Slides",
    h1="Your copy rules live in a doc nobody opens. Make them skills.",
    dek="Skills are replacing Gems as the way to give Gemini standing instructions. Write your copy rules once and call them with @ in Docs, Slides and Gmail.",
    desc="Package product marketing copy rules (headline recipes, proof lines, battlecard rewrites) as reusable Gemini skills in Google Workspace, invoked with @ in Docs and Slides. What changes for Gems and Workspace Studio.",
    hero=("hero-skills", "Google Docs with the Gemini side panel open and the Headline recipe skill invoked with @, returning three headline options with character counts"),
    og="og-skills.png",
    tldr=[
        "Copy rules work when they sit where the writing happens. <b>Skills</b> put them one @ away in Docs, Slides and Gmail.",
        "Skills are reusable instructions for Gemini across the Gemini app and Workspace apps. Google first said Workspace rollout would begin October 5. It began November 9.",
        "A copy recipe is an ideal skill: fixed structure, length limits, banned words, a reference file.",
        "Call a skill with @ in the Gemini side panel. Gemini can also pick one when it fits the prompt.",
        "Gems are being phased out. Studio flows with an Ask a Gem step will stop working; rebuild them with skills.",
    ],
    body="""
<h2 id="what">Skills put the rules where you write</h2>
<p>Every brand has copy rules. Most of them live in a document that writers open once. A rule that isn&rsquo;t in front of you when you write is a suggestion.</p>
<p>On September 30, Google <a href="%U_SKILLS%">introduced skills in the Gemini app and Workspace</a>, with Workspace rollout from October 5. A skill is a named set of instructions, optionally with reference files, that Gemini applies when you call it. Google&rsquo;s <a href="%U_SKILLS_T%">transition guide</a> says skills work in the Gemini app and in Workspace apps, while Gems can&rsquo;t be used in Workspace apps, and that skills will replace Gems.</p>
<p>For product marketing, that is the missing piece. Your copy rules stop living in a doc people forget to open and start living where the writing happens.</p>

<h2 id="recipe">A recipe is already a skill</h2>
<p>A messaging recipe says how a kind of line is built: what it starts with, how long it is, what it never says. That is exactly the shape of a skill.</p>
{fig:skills-recipe-anatomy|Card showing the anatomy of a skill: name, when to use, numbered instructions, banned words and a reference file|Anatomy of a copy skill.}
<p>Here is one for headlines:</p>
<pre>%SKILL%</pre>
<p>Keep each skill to one job. A headline skill, a proof line skill and a battlecard rewrite skill beat one &ldquo;brand voice&rdquo; skill that tries to do all three.</p>
{fig:skills-three|Three skill cards: Headline recipe, Proof line, Battlecard rewrite, each with its job and the apps it is used in|Three skills, one job each.}

<h2 id="use">Using a skill</h2>
<ol class="steps">
<li>Open the Gemini side panel in Docs, Slides, Gmail, Chat or Drive.</li>
<li>Type <b>@</b> and the skill&rsquo;s name, then the fact or draft you want worked on.</li>
<li>Gemini applies the skill&rsquo;s instructions and any reference files.</li>
<li>Check the output against the fact. A skill sets the rules; it doesn&rsquo;t check the claim.</li>
</ol>
<p>Gemini can also recognise when a skill applies and use it without the @. That is convenient for writers and a reason to make each skill&rsquo;s &ldquo;when to use&rdquo; line precise.</p>
<p>Admins switch skills on in the Admin console under Workspace Studio. If you don&rsquo;t see them, ask your admin.</p>

<h2 id="wrong">Three ways a skill goes wrong</h2>
<ul>
<li><b>It does too much.</b> One &ldquo;brand voice&rdquo; skill for headlines, proof lines and battlecards follows none of them well. Give each skill one job.</li>
<li><b>Its &ldquo;when to use&rdquo; is vague.</b> Gemini picks skills on its own, so a loose description gets applied where it shouldn&rsquo;t. Name the exact kind of line.</li>
<li><b>Its output is trusted.</b> A skill sets the rules. It doesn&rsquo;t check that the claim is true. Compare every line with the fact it came from.</li>
</ul>

<h2 id="gems">What happens to Gems</h2>
{fig:skills-migration|Timeline: Sept 30 skills announced, Oct 5 Workspace rollout begins, Oct 13 Gemini app rollout, Gems phased out over the following months, Ask a Gem steps stop working|The transition, from Google&rsquo;s timeline.}
<ul>
<li><b>Gems in the Gemini app</b> will be migrated to draft skills automatically, per Google&rsquo;s transition guide.</li>
<li><b>Workspace Studio flows</b> with an <b>Ask a Gem</b> step will stop working. Rebuild those steps with skills or other actions.</li>
<li><b>Skills don&rsquo;t sync</b> between the Gemini app and Workspace apps. To use one in both, create it in both.</li>
</ul>

<h2 id="strategy">The recipe comes after the strategy</h2>
<p>A skill makes rules repeatable. It doesn&rsquo;t decide what you stand for. If the rules aren&rsquo;t settled, settle them first: positioning, audience, the one thing you lead with. If you want an outside primer on brand strategy before you write recipes, <a href="%FUTUR%">The Futur</a> has a deep library on it.</p>
<p>Then write the recipes from your real best lines. Take three headlines you would ship today and describe what they have in common. That description is the skill.</p>
<p>Related: if your proof points feed these skills, keep their permissions current with a <a href="%S_PROOF%">proof library in Sheets</a>. If you train reps on the result, <a href="%S_QUIZ%">a Forms quiz</a> checks the message stuck.</p>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Not yet tried by us:</b> skills in Workspace. They had not reached our account when we wrote this.</li>
</ul>
<p><i>Update, Oct 2026:</i> Google later said the skills rollout in Workspace was running slightly behind its original schedule. Check the <a href="%U_SKILLS%">announcement</a> for current dates.</p>
<p><i>Update, Nov 2026:</i> skills in Workspace began rolling out on November 9. On November 16, Google added <a href="%U_SKILLS_SHARE%">sharing for skills in the Gemini app</a>, with View or Edit permissions, and files from Drive, Gemini Notebook and Google Photos inside a skill. A recipe skill can now carry the brand style sheet itself. If a skill includes Drive files, share those files too.</p>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Give each skill one job.</b> Headlines, proof lines and battlecards are three skills.</li>
<li><b>Write a precise &ldquo;when to use&rdquo;.</b> Gemini picks skills by it.</li>
<li><b>Check the claim yourself.</b> A skill sets the rules. It doesn&rsquo;t verify the fact.</li>
</ul>
""" + TM,
    sources=[("Introducing skills in the Gemini app and Workspace, plus what's next for Gems (Google Workspace Updates, Sep 30, 2026)", U_SKILLS),
             ("Share skills and add files from Google Drive, Gemini Notebook and Google Photos to your skills in the Gemini app (Google Workspace Updates, Nov 16, 2026)", U_SKILLS_SHARE),
             ("About the transition from Gems to skills (Google Workspace Admin Help)", U_SKILLS_T)],
    related=["google-slides-collateral-messaging-sheet-gemini", "messaging-workshop-brand-style-sheet-google-sheets", "workspace-studio-shared-files-messaging-flow"],
)

# ====================================================================== 6. Studio shared files (Studio, Oct 13)
MIRROR_GS = """// In the SHARED messaging sheet. Copies the Messages tab into a private sheet that the Studio flow watches.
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
}"""

post(
    slug="workspace-studio-shared-files-messaging-flow",
    product="studio",
    date="2026-10-13", date_h="Oct 13, 2026",
    kicker="Automation",
    title="Workspace Studio Won't Run on Shared Files. Design Your Messaging Flow Around It.",
    h1="Workspace Studio won't run on shared files. Design around it.",
    dek="Studio flows fail on shared drives, shared folders and IMPORTRANGE. Messaging sheets are shared by definition. Here is the two-sheet pattern that works.",
    desc="Google Workspace Studio flows fail on shared drives, shared folders and IMPORTRANGE. A two-sheet pattern for product marketing: a shared messaging sheet mirrored to a private sheet that a Studio flow watches, summarising changes into Google Chat.",
    hero=("hero-studio", "Workspace Studio flow: when a sheet changes, ask Gemini to summarise the changed messaging lines, notify the launch space in Chat"),
    og="og-studio.png",
    tldr=[
        "Messaging sheets are shared by definition, and Studio flows fail on shared files. Point the flow at a private mirror instead.",
        "Google&rsquo;s Studio guide: flows fail on Shared Drives, shared folders and sheets with IMPORTRANGE. Files must be private to you.",
        "Keep the team&rsquo;s messaging sheet shared. Mirror it to a <b>private sheet</b> the flow owner owns, with a short script.",
        "The flow watches the private sheet, asks Gemini what changed and which assets it touches, and posts to Chat.",
        "October&rsquo;s nested conditionals let one flow route headline changes and proof changes to different people.",
    ],
    body="""
<h2 id="wall">The obvious flow fails on the first file</h2>
<p>The obvious product marketing flow: when the messaging sheet changes, tell the team what changed and which assets need updating. Workspace Studio has a starter for &ldquo;when a sheet changes&rdquo; and steps to ask Gemini and notify a Chat space. It should take five minutes.</p>
<p>Then it fails. <a href="%U_STUDIO%">Google&rsquo;s getting-started guide</a> lists the file restrictions: flows fail if you use Shared Drives, shared folders or spreadsheets with the IMPORTRANGE function, and files must be private to you. A messaging sheet that only one person can see isn&rsquo;t a messaging sheet.</p>

<h2 id="pattern">Two sheets: shared for people, private for the flow</h2>
{fig:studio-two-zones|Diagram: a shared messaging sheet edited by the team, a script copying it every 15 minutes into a private sheet owned by the flow owner, and a Studio flow watching the private sheet|People edit the shared sheet. The flow only ever touches the private copy.}
<ul>
<li><b>Shared sheet:</b> where the team writes and approves lines. Stays in your shared drive or folder.</li>
<li><b>Private sheet:</b> owned by the flow owner, shared with nobody, in My Drive. Holds a copy of the Messages tab.</li>
<li><b>Mirror script:</b> runs from the shared sheet and writes values into the private one. Values only, no IMPORTRANGE.</li>
</ul>
<p>In the shared sheet, open <b>Extensions &rsaquo; Apps Script</b> and paste:</p>
<pre>%MIRROR%</pre>
<p>Run <code>installMirror</code> once, as the flow owner. The script runs with that person&rsquo;s access, so it can write to their private sheet.</p>

<h2 id="flow">The flow</h2>
<ol class="steps">
<li><b>Starter:</b> when a sheet changes. Pick the private sheet and, if you like, only the Approved line column.</li>
<li><b>Step:</b> ask Gemini. &ldquo;List the messaging rows that changed. For each, give the key, the old and new line, and the assets in its Used in column.&rdquo;</li>
<li><b>Step:</b> notify the launch space in Chat with Gemini&rsquo;s answer.</li>
</ol>
{fig:studio-chat-message|Google Chat message from a flow: three approved lines changed, with keys, new wording and the assets each one appears in|What the launch space sees. Mockup.}
<p>On October 9, Google added <a href="%U_STUDIO_OCT%">nested conditionals and new search steps</a> to Studio. Use a condition to route by row type: headline and positioning changes to the PMM lead, proof changes to whoever owns the <a href="%S_PROOF%">proof library</a>.</p>

<h2 id="limits">Limits to plan for</h2>
<ul>
<li><b>Delay:</b> a 15-minute mirror plus the flow&rsquo;s own timing. Fine for messaging; wrong for anything urgent. The script only writes when the Messages tab actually changed, so the flow doesn&rsquo;t fire every 15 minutes.</li>
<li><b>One owner:</b> the private sheet and the flow belong to one person. Document who, and what happens when they leave.</li>
<li><b>Usage limits:</b> Studio has per-user limits that depend on your plan.</li>
<li><b>Gems:</b> if an older flow uses an Ask a Gem step, it will stop working as Gems are phased out. See <a href="%S_SKILLS%">turning your messaging recipes into Gemini skills</a>.</li>
</ul>
<p>For the meeting side of the same idea, see <a href="%S_MEET%">logging objections per slide from Meet notes</a>.</p>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Not yet run by us:</b> the mirror script and the flow together. The script is written against the Apps Script reference. Test on copies.</li>
</ul>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Share the sheet people edit.</b> Keep the one the flow watches private.</li>
<li><b>Copy values, not formulas.</b> IMPORTRANGE breaks the flow. A script that writes values doesn&rsquo;t.</li>
<li><b>Name the flow&rsquo;s owner.</b> And write down what happens when they leave.</li>
</ul>
""" + TM,
    sources=[("Get started with Google Workspace Studio (Workspace Studio Help)", U_STUDIO),
             ("Guide to Starters & Steps in Workspace Studio", U_STUDIO_STEPS),
             ("New logic and search steps in Workspace Studio (Google Workspace Updates, Oct 9, 2026)", U_STUDIO_OCT)],
    related=["google-slides-collateral-messaging-sheet-gemini", "customer-proof-points-expiry-google-sheets", "gemini-skills-messaging-recipes"],
)

# ====================================================================== 7. Charts (Sheets, Oct 26)
BARS_GS = """// Draws a bar chart on the current slide as native rectangles and text boxes.
// Data: a two-column range (label, value) in the sheet named below.
const SHEET_ID = 'paste-your-sheet-id', RANGE = 'Chart!A2:B6';
const BAR = '#0066FF', INK = '#1C1E22', FONT = 'Verdana';

function drawBars() {
  const rows = SpreadsheetApp.openById(SHEET_ID).getRange(RANGE).getValues().filter(r => r[0] !== '');
  const slide = SlidesApp.getActivePresentation().getSelection().getCurrentPage().asSlide();
  const max = Math.max(...rows.map(r => r[1]));
  const left = 60, top = 80, rowH = 44, labelW = 150, maxW = 420;     // points
  rows.forEach((r, i) => {
    const y = top + i * rowH, w = Math.max(2, (r[1] / max) * maxW);
    const bar = slide.insertShape(SlidesApp.ShapeType.RECTANGLE, left + labelW, y, w, rowH - 14);
    bar.getFill().setSolidFill(BAR); bar.getBorder().setTransparent();
    text(slide, String(r[0]), left, y, labelW - 10, rowH - 14, 'END');
    text(slide, String(r[1]), left + labelW + w + 8, y, 80, rowH - 14, 'START');
  });
}

function text(slide, s, x, y, w, h, align) {
  const box = slide.insertTextBox(s, x, y, w, h);
  box.getText().getTextStyle().setFontFamily(FONT).setFontSize(12).setForegroundColor(INK);
  box.getText().getParagraphStyle().setParagraphAlignment(SlidesApp.ParagraphAlignment[align]);
  box.setContentAlignment(SlidesApp.ContentAlignment.MIDDLE);
}"""

post(
    slug="on-brand-charts-google-slides",
    product="sheets",
    date="2026-10-26", date_h="Oct 26, 2026",
    kicker="Data design",
    title="On-Brand Charts in Google Slides: From Sheets Data to Native Shapes",
    h1="Sheets keeps adding chart types. None of them look like your brand.",
    dek="Sheets keeps adding chart types. None of them look like your brand once they're in a deck. Draw the chart as shapes instead, and every bar takes your colours and type.",
    desc="Make charts in Google Slides match your brand: when to link a Sheets chart, and when to draw it as native shapes and text boxes, by script for bars or with SVG to Slides for lines, areas and donuts.",
    hero=("hero-charts", "Slide with a bar chart built from native shapes in brand colours, one bar selected with the fill colour picker open"),
    og="og-charts.png",
    tldr=[
        "A linked Sheets chart is the one thing on a branded slide that isn&rsquo;t yours. For final numbers, draw the chart as native shapes.",
        "Sheets added box and whisker, combo and multi-series scatter charts this year. Linked into Slides, they still carry Sheets&rsquo; look.",
        "Linked charts are right when numbers change weekly. For launch decks and printed collateral, draw the chart as <b>native shapes</b>.",
        "Bar charts need only rectangles and text boxes: a short Apps Script draws them on the current slide.",
        "Curves (lines, areas, donuts) come in as SVG with SVG to Slides. Labels stay as live text boxes.",
    ],
    body="""
<h2 id="look">More chart types, same look</h2>
<p>A chart on a slide should make one point. A linked Sheets chart makes two: the point, and that it came from somewhere else.</p>
<p>Sheets has had a busy year for charts: <a href="%U_COMBO%">combo charts</a> and <a href="%U_SCATTER%">scatter charts with multiple x-series</a> in July, and <a href="%U_BOX%">native box and whisker charts</a> rolling out in October. All useful for analysis.</p>
<p>Paste one into Slides and it still looks like Sheets. On a customer slide that causes three problems: the fonts aren&rsquo;t yours, the colours ignore your palette, and nothing can be changed from Slides. You restyle it in Sheets, within what the chart editor offers, or not at all. In a sales deck built on your type and palette, a default chart is the one thing on the slide that isn&rsquo;t yours. (For why default type reads as default, <a href="%LINUS%">Linus Boman&rsquo;s video essays on typography</a> are a good watch.)</p>
{fig:chart-default-vs-brand|Two versions of the same chart on a slide: a default linked Sheets chart, and the same data drawn as native shapes in brand colours and type|Same data. Left: linked chart. Right: native shapes.}

<h2 id="when">When to link, when to draw</h2>
<table class="t"><tr><th>Use a linked chart when</th><th>Draw native shapes when</th></tr>
<tr><td>The numbers change weekly and someone clicks Update</td><td>The numbers are final for this launch or print run</td></tr>
<tr><td>It&rsquo;s an internal review deck</td><td>It&rsquo;s a customer-facing deck or one-pager</td></tr>
<tr><td>Accuracy matters more than look</td><td>It must match your type, colours and spacing</td></tr></table>
<p>Linked charts update from <b>Tools &rsaquo; Linked objects</b>. <a href="%U_LINKED%">Google&rsquo;s help page</a> covers how. Everything below is for the right-hand column.</p>

<h2 id="bars">A bar chart is rectangles and text, so a script can draw it</h2>
<p>A bar chart is rectangles and labels. Slides draws both natively, so a script can build one on the current slide from a range in Sheets. Every bar is then a shape you can recolour, and every label is text in your font.</p>
<pre>%BARS%</pre>
<p>Open your deck, go to <b>Extensions &rsaquo; Apps Script</b>, paste the code, set the sheet ID and range, select a slide and run <code>drawBars</code>. Change <code>BAR</code>, <code>INK</code> and <code>FONT</code> to your brand values. The <a href="%U_SLIDESAPP%">SlidesApp reference</a> covers each call.</p>

<h2 id="curves">Curves need paths, so bring them in as SVG</h2>
<p>Curves need custom geometry, which a script can&rsquo;t add to an existing deck. Draw them as SVG instead, in any tool that exports SVG, and bring them in with SVG to Slides.</p>
{fig:chart-pipeline|Pipeline: Sheets data, a chart tool that exports SVG in brand colours, SVG to Slides, native shapes plus text box labels on the slide|Data to SVG to native shapes.}
<ol class="steps">
<li>Style the chart in brand colours before export. Flat fills, no gradients or shadows.</li>
<li>Export as SVG.</li>
<li>Drag the file onto your Slides tab with SVG to Slides and press Cmd/Ctrl+V. Every path lands as a native shape. See <a href="%G_INSERT%">how to insert an SVG into Google Slides</a>.</li>
<li>Add labels as Slides text boxes, in your type styles. SVG text is not converted, and live labels are easier to edit and translate anyway.</li>
</ol>
<p>Native shapes stay sharp at any size, which matters when the same chart goes on a printed one-pager. The <a href="%G_VS%">SVG vs PNG comparison</a> shows the difference.</p>

<h2 id="highlight">Grey every bar except the one that matters</h2>
{fig:chart-recolor|A native-shape bar chart with one bar selected and recoloured with the fill colour picker to highlight it|Click a bar, pick a colour. It&rsquo;s a shape.}
<p>The best reason to draw charts as shapes: you can make the point of the chart obvious. Grey every bar, then recolour the one that matters. <a href="%G_RECOLOR%">Recolouring a shape in Google Slides</a> is one click in the fill picker. If the brand colour changes later, the SVG to Slides extension can <a href="/guides/replace-color-google-slides">replace one colour across every slide</a> in one step.</p>
<p>That handles all three problems: the labels are your text boxes, the colours are fills you set, and every mark is a shape you can edit on the slide.</p>

<h2 id="status">What we have tested</h2>
<ul>
<li>SVG to Slides converts rects, circles and paths, which is all a flat chart SVG contains. Text and gradients are the parts to check after import.</li>
<li><b>Not yet run by us:</b> the <code>drawBars</code> script. It&rsquo;s written against the SlidesApp reference. Run it on a copy.</li>
</ul>
<p>If localized decks carry these charts, give the labels budgets too: see <a href="%S_LOC%">localizing a one-pager without breaking the layout</a>.</p>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Link charts whose numbers change.</b> Draw the ones that are final.</li>
<li><b>Grey the context, colour the point.</b> One highlighted mark per chart.</li>
<li><b>Keep labels as live text.</b> They take your type, and they translate.</li>
</ul>
""" + TM,
    sources=[("Google Sheets adds box and whisker charts (Android Authority, Oct 22, 2026)", U_BOX),
             ("Import and create combo charts in Google Sheets (Google Workspace Updates, Jul 20, 2026)", U_COMBO),
             ("Create and import scatter charts with multiple x-series in Google Sheets (Google Workspace Updates, Jul 29, 2026)", U_SCATTER),
             ("Linked objects in Google Docs, Sheets and Slides (Google Docs Editors Help)", U_LINKED),
             ("Slides Service reference (Google Apps Script)", U_SLIDESAPP)],
    related=["native-ui-mockups-google-slides", "competitor-matrix-google-sheets-gemini-citations", "localize-one-pager-google-slides"],
)

# ====================================================================== 8. Competitor matrix (Sheets, Oct 29)
post(
    slug="competitor-matrix-google-sheets-gemini-citations",
    product="sheets",
    date="2026-10-29", date_h="Oct 29, 2026",
    kicker="Competitive intel",
    title="Build a Competitor Matrix in Google Sheets Where Every Cell Cites Its Source",
    h1="An uncited &ldquo;Yes&rdquo; is worse than a blank. Make every cell cite its source.",
    dek="AI-filled competitive research was unusable because nobody could check it. As of this week, Fill with Gemini attaches a web source to each cell. Build the matrix around that.",
    desc="Build a competitive analysis matrix in Google Sheets with Fill with Gemini's new cell-level web citations: one row per claim, a checked-on date, a staleness flag, and only cited, verified cells on the battlecard.",
    hero=("hero-matrix", "Google Sheets competitor matrix with a cell selected and a popover listing the web sources Gemini used for that value"),
    og="og-matrix.png",
    tldr=[
        "An AI-filled matrix is only usable if every cell can be checked. Since October 28, values generated with Fill with Gemini carry <b>web citations per cell</b> in Sheets on the web.",
        "Lay the matrix out long: one row per competitor and claim. It sorts, filters and cites cleanly.",
        "Add a Checked on date and a staleness flag. A citation tells you where to look, not that the claim is true.",
        "Only cited cells that a person has opened and confirmed reach the battlecard.",
    ],
    body="""
<h2 id="what">An uncited answer is worse than no answer</h2>
<p>A blank cell in a competitor matrix is honest: nobody knows yet. An AI-filled &ldquo;Yes&rdquo; with no source looks like knowledge, and someone repeats it on a call.</p>
<p>A matrix misleads in three ways. The value is wrong and nobody can check it. The value came from a reseller or a forum instead of the vendor. Or the value was right a year ago, and the pricing page has changed since.</p>
<p>On October 28, Google announced that <a href="%U_CITE%">Fill with Gemini now provides cell-level citations for web sources</a>. Each generated value gets its sources attached, and you can open them per cell in Sheets on the web. The same update lets one request cover far more cells: up to 3,000, according to coverage of the announcement.</p>
<p>That turns the AI-filled matrix from a liability into a first draft you can audit.</p>

<h2 id="layout">Lay it out long, not wide</h2>
<p>The classic matrix has competitors across the top and features down the side. It reads well and maintains badly. Use one row per competitor and claim instead.</p>
{fig:matrix-layout|Mockup of a long-format competitor matrix: Competitor, Capability, Value, Evidence, Source, Checked on, Status columns, with one stale row flagged|One row per competitor and claim. Mockup.}
<ul>
<li><b>Competitor</b> and <b>Capability:</b> &ldquo;Acme&rdquo;, &ldquo;SSO on all plans&rdquo;.</li>
<li><b>Value:</b> Yes, No, Partial, Unclear.</li>
<li><b>Evidence:</b> one short phrase from the source.</li>
<li><b>Source:</b> the URL you confirmed, pasted by hand during review.</li>
<li><b>Checked on</b> and <b>Status:</b> who confirmed it, and when.</li>
</ul>
<p>Long format sorts by competitor, filters by capability, and pivots back into the wide view for a slide whenever you need it.</p>

<h2 id="fill">Fill it with Gemini, then open the sources</h2>
<p>Select the empty Value cells and use Fill with Gemini, or write the <a href="%U_AI_FN%">AI function</a> directly:</p>
<pre>=AI("Using the vendor's public pricing or documentation pages, does "&amp;A2&amp;" offer "&amp;B2&amp;"? Answer Yes, No, Partial or Unclear, then a short phrase of evidence.")</pre>
<p>Open the citations on a few cells before you trust the rest. You are checking two things: that the source is the vendor&rsquo;s own page, not a reseller or a forum, and that it says what the cell says.</p>

<h2 id="stale">Make staleness visible</h2>
<pre>=IF(F2="","Not checked",IF(TODAY()-F2&gt;90,"Recheck","OK"))</pre>
<ul>
<li><b>Not checked:</b> AI value, nobody opened the source. Never leaves the sheet.</li>
<li><b>Recheck:</b> confirmed more than 90 days ago. Pricing pages change.</li>
<li><b>Unclear</b> values are research tasks. Assign them.</li>
</ul>
<p>That handles all three: Not checked holds back a value nobody has verified, the citation review catches a weak source, and Recheck catches an old one.</p>

<h2 id="card">From matrix to battlecard</h2>
{fig:matrix-to-battlecard|Matrix rows marked OK feeding a battlecard; each claim on the card has a numbered footnote that matches a source URL|Only confirmed rows reach the card, each with its footnote.}
<p>Filter the matrix to Status = OK for one competitor. Those rows, and only those, go on the battlecard, each with a numbered footnote to its source. Reps can open the source in front of a prospect, which is the point. Put the competitor&rsquo;s logo on the card as a vector so it prints cleanly: here is <a href="%G_LOGOS%">how to add a logo to Google Slides</a>.</p>
<p>Customer proof on the same card has its own expiry dates. Track those in a <a href="%S_PROOF%">proof library</a>. Charts that compare you with the competitor should match your brand: <a href="%S_CHARTS%">draw them as native shapes</a>.</p>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Checked in Sheets:</b> the staleness formula.</li>
<li><b>Not yet checked by us:</b> cell-level citations. They were rolling out when we wrote this. We also don&rsquo;t know yet whether a script can read the citations, so the Source column is filled by hand.</li>
</ul>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Cite every cell.</b> A value without a source never leaves the sheet.</li>
<li><b>Date every check.</b> Pricing pages change. After 90 days, check again.</li>
<li><b>Send only confirmed rows to the battlecard.</b> Each with a footnote to its source.</li>
</ul>
""" + TM,
    sources=[("Fill with Gemini now provides cell-level citations for web sources and supports larger requests (Google Workspace Updates, Oct 28, 2026)", U_CITE),
             ("Use the AI function in Google Sheets (Google Docs Editors Help)", U_AI_FN)],
    related=["google-slides-collateral-messaging-sheet-gemini", "customer-proof-points-expiry-google-sheets", "on-brand-charts-google-slides"],
)

# ====================================================================== 9. Audit (Slides, Nov 3)
AUDIT_GS = """// Bound to a sheet. Put the deck URL in Audit!B1. Menu: Audit > Snapshot / Diff last two.
function onOpen() {
  SpreadsheetApp.getUi().createMenu('Audit')
    .addItem('Snapshot deck', 'snapshot').addItem('Diff last two snapshots', 'diff').addToUi();
}

function snapshot() {
  const ss = SpreadsheetApp.getActive();
  const deck = SlidesApp.openByUrl(ss.getSheetByName('Audit').getRange('B1').getValue());
  const rows = [['Slide', 'Object ID', 'Type', 'Tag', 'Left', 'Top', 'Width', 'Height', 'Font', 'Size', 'Text']];
  deck.getSlides().forEach((slide, i) => slide.getPageElements().forEach(el => {
    let font = '', size = '', text = '';
    if (el.getPageElementType() === SlidesApp.PageElementType.SHAPE) {
      const t = el.asShape().getText();
      text = t.asString().trim();
      if (text) { font = t.getTextStyle().getFontFamily() || 'mixed'; size = t.getTextStyle().getFontSize() || 'mixed'; }
    }
    rows.push([i + 1, el.getObjectId(), String(el.getPageElementType()), el.getTitle() || '',
               Math.round(el.getLeft()), Math.round(el.getTop()), Math.round(el.getWidth()), Math.round(el.getHeight()), font, size, text]);
  }));
  const sh = ss.insertSheet('Snap ' + Utilities.formatDate(new Date(), ss.getSpreadsheetTimeZone(), 'MM-dd HHmmss'));
  sh.getRange(1, 1, rows.length, rows[0].length).setValues(rows);
}

function diff() {
  const ss = SpreadsheetApp.getActive();
  const snaps = ss.getSheets().filter(s => s.getName().startsWith('Snap ')).sort((x, y) => x.getName() < y.getName() ? -1 : 1).slice(-2);
  if (snaps.length < 2) throw new Error('Take two snapshots first.');
  const [a, b] = snaps.map(s => new Map(s.getDataRange().getValues().slice(1).map(r => [r[1], r])));
  const head = ['Slide', 'Object ID', 'Type', 'Tag', 'Left', 'Top', 'Width', 'Height', 'Font', 'Size', 'Text'];
  const out = [['Slide', 'Object ID', 'Tag', 'Change', 'Before', 'After']];
  a.forEach((r, id) => {
    const n = b.get(id);
    if (!n) { out.push([r[0], id, r[3], 'Deleted', r[10], '']); return; }
    for (let k = 4; k < head.length; k++) if (String(r[k]) !== String(n[k])) out.push([n[0], id, n[3], head[k], r[k], n[k]]);
  });
  b.forEach((n, id) => { if (!a.has(id)) out.push([n[0], id, n[3], 'New object', '', n[10]]); });
  const sh = ss.getSheetByName('Diff') || ss.insertSheet('Diff');
  sh.clearContents().getRange(1, 1, out.length, out[0].length).setValues(out);
}"""

post(
    slug="audit-gemini-whole-deck-edits-google-slides",
    product="slides",
    date="2026-11-03", date_h="Nov 3, 2026",
    kicker="Quality control",
    title="Audit Gemini's Whole-Deck Edits in Google Slides: Snapshot, Edit, Diff",
    h1="Gemini tells you what it changed. Check anyway.",
    dek="Gemini can now edit an entire presentation from one prompt. It tells you what it changed. Here is how to check, object by object, with a snapshot before and a diff after.",
    desc="Gemini in Google Slides can now edit a whole deck from one prompt. An Apps Script that snapshots every object (text, font, size, position, alt text tag) before and after, and diffs the two in Google Sheets.",
    hero=("hero-audit", "Two snapshots of the same deck side by side with a diff sheet listing changed text, a changed font and a moved text box"),
    og="og-audit.png",
    tldr=[
        "A change list written by the thing that made the changes is a summary, not an audit. For approved copy, diff the deck object by object.",
        "Since October 30, Gemini in Slides can <b>edit multiple slides or a whole deck</b> from one prompt, and it lists what it changed.",
        "For collateral with approved copy, check the list against the deck: text, fonts, sizes, positions, new and deleted objects, alt text tags.",
        "A short Apps Script snapshots every object to a sheet. Snapshot, run the prompt, snapshot again, diff.",
        "Anything in the diff you didn&rsquo;t ask for gets undone.",
    ],
    body="""
<h2 id="what">One prompt, many slides</h2>
<p>When a tool edits forty slides and tells you what it did, the list is a summary written by the tool. Usually it&rsquo;s right. On a deck with approved wording and a print layout, &ldquo;usually&rdquo; isn&rsquo;t the standard.</p>
<p>On October 30, Google announced that <a href="%U_WHOLE%">Gemini in Google Slides can edit multiple slides or an entire presentation at once</a>. You can refresh fonts, backgrounds and colour schemes across a deck, restyle it to match another file, or condense and expand slides. Gemini decides which slides need to change and lists the changes in the side panel.</p>
<p>For a pitch draft, the list is enough. For a solution brief with approved wording, slot tags and a print layout, you want to know exactly which objects moved and which words changed. That takes a before and an after.</p>

<h2 id="loop">Snapshot, edit, snapshot, diff</h2>
{fig:audit-flow|Four steps: snapshot the deck to a sheet, run the Gemini prompt, snapshot again, diff the two snapshots|Snapshot, edit, snapshot, diff.}
<ol class="steps">
<li><b>Snapshot.</b> Record every object on every slide.</li>
<li><b>Edit.</b> Run your prompt in the Gemini side panel.</li>
<li><b>Snapshot again.</b></li>
<li><b>Diff.</b> List every object whose text, font, size or position changed, and every object added or deleted.</li>
</ol>

<h2 id="script">The script</h2>
<p>Make a sheet with a tab called <b>Audit</b> and paste the deck URL into B1. Then <b>Extensions &rsaquo; Apps Script</b>, paste this, save and reload:</p>
<pre>%AUDIT%</pre>
<p>The <b>Audit</b> menu appears in the sheet. Each snapshot gets its own tab. <b>Diff last two snapshots</b> writes a Diff tab.</p>
{fig:audit-diff-sheet|Mockup of a Diff tab listing a changed text line, a font change, a moved text box and a new object, with slide numbers and alt text tags|A Diff tab after a restyle prompt. Mockup.}

<h2 id="read">What to look for in the diff</h2>
<ul>
<li><b>Text:</b> compare each changed line with your approved copy. Paraphrase is the most common drift.</li>
<li><b>Font and size:</b> a restyle prompt should change these. A copy prompt shouldn&rsquo;t.</li>
<li><b>Left, top, width, height:</b> moved boxes cause layout shift. Check the page.</li>
<li><b>New object / Deleted:</b> a deleted object loses its object ID and its alt text tag. If scripts find boxes by tag, re-tag the replacement.</li>
<li><b>Tag:</b> the alt text title. If you tag boxes like <code>slot:headline</code>, the diff shows which slot changed.</li>
</ul>
<p>Two limits: the snapshot reads top-level objects, so shapes inside a group appear as one group; and it records the style of the text as a whole, shown as &ldquo;mixed&rdquo; when a box has more than one font or size.</p>

<h2 id="fix">When something changed that shouldn&rsquo;t have</h2>
<p>Gemini&rsquo;s edits work like your own: undo and version history both apply. Undo straight away, or restore the version from before the prompt and rerun with a tighter instruction. &ldquo;Do not change any text&rdquo; and &ldquo;do not move or resize any object&rdquo; are worth stating outright.</p>
<p>If your decks are localized, run the diff on every language version: a font change that fits English may break German. See <a href="%S_LOC%">localizing a one-pager without breaking the layout</a>. If a skill drives the prompt, the diff is how you test it: see <a href="%S_SKILLS%">Gemini skills for messaging recipes</a>.</p>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Not yet run by us against a Gemini edit:</b> whole-deck editing hadn&rsquo;t reached our account when we wrote this. Google said rollout could take longer than 15 days.</li>
<li>The script is written against the <a href="%U_SLIDESAPP%">SlidesApp reference</a>. Run it on copies.</li>
</ul>
<p><i>Update, Nov 2026:</i> part 1 of our collateral series puts this to work: <a href="%P1%">update Google Slides collateral from one messaging sheet with Gemini</a>.</p>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Snapshot before every prompt.</b> You can&rsquo;t diff against a deck you didn&rsquo;t record.</li>
<li><b>State what must not change.</b> &ldquo;Do not change any text.&rdquo; &ldquo;Do not move or resize any object.&rdquo;</li>
<li><b>Undo what you didn&rsquo;t ask for.</b> Then rerun with a tighter prompt.</li>
</ul>
""" + TM,
    sources=[("Edit entire presentations with Gemini in Google Slides (Google Workspace Updates, Oct 30, 2026)", U_WHOLE),
             ("Slides Service reference (Google Apps Script)", U_SLIDESAPP)],
    related=["google-slides-collateral-messaging-sheet-gemini", "native-ui-mockups-google-slides", "gemini-skills-messaging-recipes"],
)

# ====================================================================== 10. UI mockups (Slides, Nov 10)
post(
    slug="native-ui-mockups-google-slides",
    product="slides",
    date="2026-11-10", date_h="Nov 10, 2026", order=2,
    kicker="Product visuals",
    title="Product UI Mockups in Google Slides That Don't Go Stale",
    h1="Product screenshots go stale. Native UI mockups don't.",
    dek="Every release breaks the screenshots in your decks. Build simplified product UI as native shapes and live text instead, kept in one library deck, and a renamed button is a find and replace.",
    desc="Replace product screenshots in Google Slides decks and one-pagers with simplified UI mockups made of native shapes and live text: built in Figma, brought in as SVG with SVG to Slides, kept in a searchable library deck.",
    hero=("hero-ui", "Google Slides with a simplified product UI mockup built from native shapes; one button is selected and its label is a live text box"),
    og="og-ui.png",
    tldr=[
        "Screenshots go stale every release, blur in print, and can&rsquo;t be searched, recoloured or translated.",
        "A <b>simplified UI mockup</b> shows the one thing the slide is about, in your brand colours, at any size.",
        "Build components in Figma, export SVG, drop them into Slides with SVG to Slides. Shapes land native; labels go in as Slides text boxes.",
        "Keep every component in one <b>library deck</b> with a searchable label, so anyone can copy the current version.",
    ],
    body="""
<h2 id="stale">Why screenshots rot</h2>
<p>A screenshot is a picture of one build of your product, on one screen, at one size. The next release renames a button and it&rsquo;s wrong. Printed on a one-pager, it&rsquo;s soft. Put in a German deck, the UI is still in English. And nobody can find which twelve decks use it.</p>
{fig:ui-screenshot-vs-native|Side by side: a product screenshot pasted as an image, blurry and showing an old Export label, and the same screen as a native mockup with crisp shapes and a live Share label|Left: a screenshot. Right: the same screen as native shapes and text.}
<p>A simplified mockup fixes all four. It shows only what the slide is about, built from shapes and live text. It scales cleanly, takes your colours, translates like any text box, and a find and replace updates every label.</p>

<h2 id="simplify">Simplify first</h2>
<p>A mockup is a diagram of the product, not a copy of it. For each slide, decide the one thing the viewer should see, and draw that.</p>
<ul>
<li><b>Keep:</b> the layout, the element being talked about, the labels that explain it.</li>
<li><b>Drop:</b> real data, menus nobody looks at, avatars, timestamps, scroll bars.</li>
<li><b>Grey everything</b> except the element the slide is about. Colour that one.</li>
<li><b>Eight to twenty elements</b> per mockup. More, and it&rsquo;s a screenshot again.</li>
</ul>

<h2 id="build">Build in Figma, bring in as SVG</h2>
<ol class="steps">
<li><b>Draw components in Figma:</b> button, input, toggle, card, nav bar, table row. Flat fills and strokes. No shadows, blurs or gradients.</li>
<li><b>Keep text out of the SVG,</b> or delete it after export. Labels go in as Slides text boxes so they stay editable.</li>
<li><b>Export each component as SVG.</b> Figma&rsquo;s <a href="%U_FIGMA_SVG%">export settings</a> cover the options.</li>
<li><b>Drop it into Slides with SVG to Slides.</b> Drag the file onto your Slides tab, click where it goes, press Cmd/Ctrl+V. Every path becomes a native shape. Step by step: <a href="%G_INSERT%">how to insert an SVG into Google Slides</a>.</li>
<li><b>Add the labels</b> as text boxes in your type styles, on top of the shapes. Group them.</li>
</ol>
<p>Why flat: SVG to Slides converts paths, shapes, fills and strokes. Filters, clip paths, patterns and gradient transforms don&rsquo;t convert. <a href="%G_SUPPORT%">What Google Slides supports from SVG</a> has the details.</p>

<h2 id="library">One library deck</h2>
<p>Put every component on its own slide in a single deck: the UI library. Under each one, add a small text label in white or light grey with its name, like <code>ui:button-primary</code>. Nobody sees it in use, but <b>Ctrl+F</b> finds it.</p>
{fig:ui-library-deck|A library deck in Google Slides: filmstrip of UI components, one slide showing a primary button with its search label ui:button-primary highlighted|The UI library. Each slide holds one component and a searchable label. Mockup.}
<ul>
<li>When the product changes, update the component in the library. Note the date on the slide.</li>
<li>To use one, copy it from the library. Don&rsquo;t copy from an old deck.</li>
<li>The same deck holds your icons. Convert an open-licence set once, one icon per slide, each with its label. That answers &ldquo;where do I get <a href="%G_LOGOS%">icons for Google Slides</a>?&rdquo; for the whole team.</li>
</ul>

<h2 id="rename">A renamed button is a find and replace</h2>
{fig:ui-rename-flow|Find and replace dialog in Google Slides replacing Export with Share across all slides, and three mockups updated|One rename, every mockup in the deck. Mockup.}
<p>Labels are live text, so <b>Edit &rsaquo; Find and replace</b> updates every mockup in a deck at once. Colours are fills, so a rebrand is a recolour: <a href="%G_RECOLOR%">change the colour of any shape or icon in Google Slides</a> with the fill picker. To swap one brand colour for another in every mockup at once, <a href="/guides/replace-color-google-slides">replace a colour throughout the deck</a>. And the same mockup works in Docs and Drawings, since it&rsquo;s native shapes.</p>
<p>That covers three of the four problems: a rename is a find and replace, the shapes stay sharp in print, and the labels translate like any text box. Finding every deck that uses a component is still manual. Tag mockups in their alt text, as in <a href="%P1%">part 1</a>, and a script can find and replace them.</p>
<p>Logo designers build marks as vectors so one file works at every size. If you want to see that discipline up close, <a href="%WILL%">Will Paterson&rsquo;s logo design channel</a> walks through it. Your product visuals deserve the same treatment: one source, every size, no blur. That&rsquo;s the <a href="%G_VS%">SVG vs PNG</a> argument in practice.</p>

<h2 id="series">Where this fits</h2>
<p>This is the visual side of the collateral system in <a href="%P1%">part 1</a> and <a href="%P2%">part 2</a>: copy comes from the messaging sheet, visuals come from the library. Charts follow the same rule: <a href="%S_CHARTS%">draw them as native shapes</a>. And after any Gemini restyle, <a href="%S_AUDIT%">diff the deck</a> to check the mockups weren&rsquo;t touched.</p>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Checked:</b> a 16-element UI mockup SVG converted to 12 native shapes and 2 text boxes with the SVG to Slides converter and our placement script, and the shapes recolour with the fill picker.</li>
<li><b>Note:</b> the Chrome extension doesn&rsquo;t convert SVG text. Add labels as text boxes, as above.</li>
</ul>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Draw the one thing the slide is about.</b> Grey the rest.</li>
<li><b>Keep labels as text boxes.</b> They rename, recolour and translate.</li>
<li><b>Copy from the library, never from an old deck.</b></li>
</ul>
""" + TM,
    sources=[("Export formats and settings (Figma Help Center)", U_FIGMA_SVG)],
    related=["on-brand-charts-google-slides", "audit-gemini-whole-deck-edits-google-slides", "google-slides-collateral-messaging-sheet-gemini"],
)


# ====================================================================== Dec 2026 batch: eight posts, each dated about a week after its feature
S_GTM1 = "/blog/apps-script-for-gtm-part-1"
S_CANVAS = "/blog/share-competitor-matrix-sheets-canvas-link"
S_GTM2 = "/blog/apps-script-for-gtm-part-2"
S_PICS = "/blog/ai-image-text-google-slides-editable"

U_CANVAS = "https://workspaceupdates.googleblog.com/2026/11/publish-sheets-canvas-as-standalone-link.html"
U_CANVAS_AUG = "https://workspaceupdates.googleblog.com/2026/08/use-google-sheets-canvas-to-visualize-data.html"
U_AS_GEMINI = "https://workspaceupdates.googleblog.com/2026/11/customize-and-extend-workspace-with-apps-script.html"
U_URLFETCH = "https://developers.google.com/apps-script/reference/url-fetch/url-fetch-app"
U_PROPS = "https://developers.google.com/apps-script/guides/properties"
U_CHAT_HOOK = "https://developers.google.com/workspace/chat/quickstart/webhooks"
U_GEMINI_API = "https://ai.google.dev/api/generate-content"
U_WEBAPP = "https://developers.google.com/apps-script/guides/web"
U_PICS = "https://workspaceupdates.googleblog.com/2026/11/google-pics-upgrades-to-nano-banana-21-for-higher-quality-image-generation-and-editing.html"
U_NB_SITES = "https://workspaceupdates.googleblog.com/2026/11/transform-your-notes-and-research-into-dynamic-tools-with-Gemini-Notebook.html"
U_NB_BLOG = "https://blog.google/innovation-and-ai/products/gemini-notebook/interactive-sites"
U_CAPTIONS = "https://workspaceupdates.googleblog.com/2026/11/add-inline-captions-cross-references-and-tables-of-captions-in-Google-Docs.html"
U_COMPARE = "https://workspaceupdates.googleblog.com/2026/11/review-edits-across-microsoft-word-docx-and-Google-Docs-files.html"
U_MCP = "https://workspaceupdates.googleblog.com/2026/11/mcp-servers-cli-standardized-usage-tiers-now-available.html"
U_SLIDES_MCP = "https://developers.google.com/workspace/slides/api/guides/configure-mcp-server"
U_BATCH = "https://developers.google.com/workspace/slides/api/reference/rest/v1/presentations/request"
U_SCATTER_LINES = "https://workspaceupdates.googleblog.com/2026/12/create-and-import-scatter-charts-with-straight-and-smooth-lines-in-Google-Sheets.html"
U_SCATTER_HELP = "https://support.google.com/docs/answer/9143294"
U_MEET_LINKS = "https://workspaceupdates.googleblog.com/2026/11/seamlessly-share-presented-file-links-with-viewers-in-Google-Meet.html"
U_MEET_RECAP = "https://workspaceupdates.googleblog.com/2026/12/catch-up-on-missed-meetings-with-video-recaps-in-Google-Meet.html"


# ====================================================================== 12. Sheets canvas link (Sheets, Nov 18)
post(
    slug="share-competitor-matrix-sheets-canvas-link",
    product="sheets",
    date="2026-11-18", date_h="Nov 18, 2026",
    kicker="Competitive intel",
    title="Share a Competitor Matrix Without Sharing the Spreadsheet: Publish a Sheets Canvas",
    h1="The whole company needs the matrix. Almost nobody should have the spreadsheet.",
    dek="Sheets can now publish a canvas to its own link with its own audience. Keep the research sheet with three people and give the whole company a read-only view of what you've confirmed.",
    desc="Publish a Google Sheets canvas to a standalone, read-only link with its own audience: share a competitor matrix with the whole company while the source spreadsheet stays with the research team.",
    hero=("hero-canvas", "A published Sheets canvas showing a competitor matrix as cards, marked view only for anyone at the company"),
    og="og-canvas.png",
    tldr=[
        "Most of a competitor matrix is working notes. Publish the confirmed view and keep the sheet with the researchers.",
        "Since November 11, an editor can publish a Sheets canvas to a <b>standalone link</b>, separate from the spreadsheet URL, with <b>its own audience</b>. Scheduled Release domains start December 2.",
        "Viewers get read-only access to the canvas. They don&rsquo;t get the source spreadsheet.",
        "Choose <b>automatic republishing</b> for a live view, or a <b>static view</b> of the data as it is now.",
        "Build the canvas from confirmed rows only. The published view is for reading. The sheet is still where claims get checked.",
    ],
    body="""
<h2 id="problem">The matrix has two audiences</h2>
<p>The <a href="%S_MATRIX%">competitor matrix</a> has columns that only the research team should see: rows nobody has checked yet, the evidence phrases, who confirmed what and when. Sales and the rest of the company need the confirmed answers, filtered by competitor, without the working notes.</p>
<p>Sharing the file with all of them goes wrong in three ways. Unchecked rows get quoted on calls. The working columns, evidence and internal notes travel with the file. And anyone given edit access can change a cell.</p>
<p>Sheets canvas could already turn the data into an interactive view. But when Google <a href="%U_CANVAS_AUG%">launched canvas in August</a>, it shared with the same settings as the spreadsheet. Anyone who could see the canvas could see the file.</p>

<h2 id="what">What changed on November 11</h2>
<p>Google announced that you can now <a href="%U_CANVAS%">publish a Sheets canvas as a standalone link</a>:</p>
<ul>
<li>The link is <b>separate from the spreadsheet URL</b> and has its own audience setting. You can publish to your whole organization while the file stays shared with a few people.</li>
<li>Viewers get <b>read-only</b> access to the canvas, not the source spreadsheet.</li>
<li>Only people with <b>edit access</b> can publish.</li>
<li>You choose <b>automatic republishing</b>, which updates when the sheet changes, or a <b>static view</b> of the data as it is now.</li>
<li>Publishing is in Sheets on the web. Rapid Release domains got it from November 11, Scheduled Release domains from December 2.</li>
</ul>
{fig:canvas-two-audiences|Diagram: a spreadsheet shared with three researchers showing every row and status, and a published canvas link open to the whole company showing confirmed competitor cards, with Static view and Automatic republishing options|The file stays with the researchers. The published canvas goes to everyone. Mockup.}

<h2 id="confirmed">Publish confirmed rows only</h2>
<p>Don&rsquo;t point the canvas at the whole matrix. Add a tab that holds only rows a person has checked, and build the canvas from that:</p>
<pre>=FILTER(Matrix!A2:F, Matrix!G2:G="OK")</pre>
<p>Column G is the Status column from the matrix post: OK, Recheck or Not checked. The Published tab updates on its own when someone confirms a row.</p>
<p>Then ask Gemini for the canvas, and name the tab:</p>
<pre>Create a competitor comparison from the Published tab only. One card per competitor. A filter by capability. Show the value, a short evidence phrase and the source URL on every card.</pre>
<p>Check the canvas against the tab before you publish. You&rsquo;re putting company-wide eyes on it.</p>

<h2 id="live">Publish live for the team, static for reps</h2>
<p>For the internal matrix, <b>automatic republishing</b> makes sense. When someone confirms a row, everyone sees it.</p>
<p>For anything reps will repeat to a customer, publish a <b>static view</b> and republish on purpose. A rep who read a claim on Monday should find the same claim on Tuesday, unless you changed it and told them. Put the date in the canvas title so readers know what they&rsquo;re looking at.</p>
<p>That handles the three risks. Unchecked rows never reach the Published tab. The working columns stay in the file. And viewers of a published canvas can&rsquo;t edit anything.</p>

<h2 id="how">Publish it</h2>
<ol class="steps">
<li>Open the spreadsheet on the web and go to the canvas tab.</li>
<li>Click the publish icon in the canvas toolbar and choose <b>Publish canvas</b>.</li>
<li>Set the audience, for example everyone in your organization.</li>
<li>Choose automatic republishing or a static view.</li>
<li>Copy the link. From the same icon you can change the audience or stop publishing later.</li>
</ol>
<p>There&rsquo;s no new admin setting. Publishing uses the existing publish-to-the-web capability, so if your organization blocks publishing files on the web, the option won&rsquo;t work. Ask your admin.</p>
<p>Logos on the cards print and scale better as vectors. Here&rsquo;s <a href="%G_LOGOS%">how to add a logo to Google Slides as an editable shape</a> for the battlecard version.</p>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Not yet run by us:</b> the FILTER formula and the canvas prompt, and publishing itself. Publishing was still rolling out when we wrote this.</li>
<li><b>Availability, per Google:</b> Business and Enterprise Standard and Plus, Google AI Pro and Ultra, Google AI Pro for Education and AI Expanded Access. Creating and editing canvases has per-user usage limits.</li>
</ul>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Publish the view, not the file.</b> The spreadsheet stays with the people who check it.</li>
<li><b>Filter to confirmed rows.</b> A row nobody has checked never reaches the canvas.</li>
<li><b>Publish static for anything reps repeat.</b> Republish on purpose, with the date in the title.</li>
</ul>
""" + TM,
    sources=[("Publish a Sheets canvas as a standalone link (Google Workspace Updates, Nov 11, 2026)", U_CANVAS),
             ("Use Sheets canvas to visualize data in custom, interactive mini-apps (Google Workspace Updates, Aug 2026)", U_CANVAS_AUG)],
    related=["competitor-matrix-google-sheets-gemini-citations", "battlecard-site-gemini-notebook", "customer-proof-points-expiry-google-sheets"],
)

# ====================================================================== 13. Apps Script part 2 (Apps Script, Nov 23)
CRM_GS = """// Pulls open opportunities from your CRM into the Pipeline tab.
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
}"""

CHAT_GS = """// Posts rows marked "Ready to announce" to a Google Chat space through an incoming webhook.
// Set CHAT_WEBHOOK in Script properties.
function postLaunchUpdate() {
  const sh = SpreadsheetApp.getActive().getSheetByName('Launch');
  const rows = sh.getDataRange().getValues().slice(1)
    .filter(r => r[3] === 'Ready to announce');              // A item, B detail, C owner, D status
  if (!rows.length) return;
  const text = '*Launch update*\\n' + rows.map(r => '• ' + r[0] + ': ' + r[1] + ' (' + r[2] + ')').join('\\n');
  UrlFetchApp.fetch(PropertiesService.getScriptProperties().getProperty('CHAT_WEBHOOK'), {
    method: 'post',
    contentType: 'application/json; charset=UTF-8',
    payload: JSON.stringify({ text: text }),
  });
}"""

BUDGET_GS = """// Drafts a shorter version of each line, held to its character budget, with the Gemini API.
// Set GEMINI_KEY in Script properties. Copy tab: A key, B approved line, C budget, D draft.
const MODEL = 'paste-a-current-gemini-model-id';

function draftToBudget() {
  const sh = SpreadsheetApp.getActive().getSheetByName('Copy');
  if (sh.getLastRow() < 2) return;
  const data = sh.getRange(2, 1, sh.getLastRow() - 1, 4).getValues();
  data.forEach((r, i) => {
    if (!r[1] || r[3]) return;                                   // skip empty lines and existing drafts
    const draft = ask('Rewrite this product marketing line in under ' + r[2] + ' characters. ' +
      'Keep every fact. Add no claims. Plain words. Return only the line.\\n\\n' + r[1]);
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
}"""

WEBAPP_GS = """// A read-only page of approved messaging. Deploy > New deployment > Web app.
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
}"""

post(
    slug="apps-script-for-gtm-part-2",
    product="appsscript",
    date="2026-11-23", date_h="Nov 23, 2026", order=2,
    kicker="Apps Script for GTM, part 2",
    title="Google Apps Script for GTM, Part 2: Prompt Scripts with Gemini, Then Reach Outside Workspace",
    h1="Gemini can write your scripts now. You still have to read them.",
    dek="Gemini in the Apps Script editor is now generally available. Describe the script, review it block by block, fix errors from the log. Then the four scripts part 1 promised: CRM data in, Chat updates out, Gemini to a character budget, a small web app.",
    desc="Part 2 of Apps Script for GTM: use the Gemini side panel in Apps Script to write scripts from a plain-language spec, review them block by block, then pull CRM data with UrlFetchApp, post to Google Chat, draft copy to a character budget with the Gemini API, and publish a doGet web app.",
    hero=("hero-appscript-2", "Apps Script editor with a Gemini-proposed block of code highlighted and Accept and Reject buttons"),
    og="og-appscript-2.png",
    tldr=[
        "Gemini in the Apps Script editor writes the script. You review it block by block, like code someone else wrote.",
        "The Gemini side panel in Apps Script is <b>generally available</b>, rolling out from November 12. It opens on new scripts, or from the Ask Gemini icon in the editor.",
        "You describe the script, then accept or reject Gemini&rsquo;s code <b>block by block</b>. <b>Fix errors</b> in the execution log explains a failure and offers a fix.",
        "Write the prompt like a spec: where the data is, what happens per row, what must never happen.",
        "Four scripts, with the prompt behind each: CRM pull, Chat post, Gemini drafting to a budget, a read-only web app.",
    ],
    body="""
<p><a href="%S_GTM1%">Part 1</a> gave you five scripts to paste. Part 2 starts from the other end. As of November 16, you can describe a script in plain language and have Gemini write it, inside the editor. That changes who can write scripts. It doesn&rsquo;t change who is responsible for what a script does.</p>

<h2 id="panel">Gemini in the editor</h2>
<p>Google <a href="%U_AS_GEMINI%">made the Gemini side panel in Apps Script generally available</a> after a public beta. What it does, per the announcement:</p>
<ul>
<li><b>Writes from a description.</b> Gemini reads the files across your open Apps Script project. Keep chatting to add things like a time-based trigger.</li>
<li><b>Proposes code in blocks.</b> You step through them in the editor and click <b>Accept</b> or <b>Reject</b> on each, or Accept all and Reject all, before saving.</li>
<li><b>Fixes errors.</b> Click <b>Fix errors</b> in the execution log. Gemini explains the problem and offers a fix you can apply.</li>
</ul>
<p>It opens automatically on new scripts. Otherwise click the <b>Ask Gemini</b> icon at the top right of the editor. Open the editor from <b>Extensions &rsaquo; Apps Script</b> in Sheets, Docs or Slides, or at script.new.</p>
{fig:as-side-panel|Apps Script editor with the Gemini side panel open; a proposed block that calls UrlFetchApp is highlighted green with Accept and Reject buttons, block 2 of 3|Review each block before you accept it. Mockup.}
<p>Scripts still run with the permissions of whoever runs them, behind the usual OAuth consent screen. Admins control Gemini here with the existing Apps Script and generative AI settings. Availability: Business and Enterprise Standard and Plus, Google AI Pro and Ultra, Google AI Pro for Education and AI Expanded Access.</p>

<h2 id="spec">Write the prompt like a spec</h2>
<p>A vague prompt gets a script that works on Gemini&rsquo;s imagined sheet. Name the real one. Every prompt below covers five things:</p>
<ol class="steps">
<li><b>Where the data is:</b> the tab, the columns, what each column holds.</li>
<li><b>What happens per row,</b> and which rows to skip.</li>
<li><b>What must never happen:</b> sending email, deleting rows, overwriting approved cells.</li>
<li><b>Where secrets go:</b> Script properties, never the code.</li>
<li><b>How it runs:</b> a menu item, a button, a trigger.</li>
</ol>

<h2 id="review">Review it like someone else wrote it</h2>
<p>Someone else did. Before you accept a block, check for:</p>
<ul>
<li>A token or key typed into the code.</li>
<li><code>send</code> where you asked for a draft.</li>
<li>Writes to a whole range when you meant one column.</li>
<li>A network call inside a loop over every row. One run stops at 6 minutes.</li>
</ul>
<p>If you don&rsquo;t understand a block, reject it and ask again with a narrower prompt. Don&rsquo;t accept it and hope.</p>

<h2 id="crm">Script 1: CRM data into Sheets</h2>
<p>Part 1 lived inside Google. <a href="%U_URLFETCH%">UrlFetchApp</a> lets a script call any web API. The prompt:</p>
<pre>Pull open opportunities from our CRM into the Pipeline tab: account, stage, amount, close date, and the time of the pull. The API token is in Script properties as CRM_TOKEN. Clear old rows first. Never write outside columns A to E. Stop with a clear error if the API doesn't answer 200.</pre>
<p>What it should give you, more or less:</p>
<pre>%CRM%</pre>
<p>Keep tokens in <a href="%U_PROPS%">Script properties</a>. Anyone with edit access to the script can read them, so the sheet should be shared with the people who should have the token, and no one else.</p>

<h2 id="chat">Script 2: launch updates in a Chat space</h2>
<p>A Chat space can take messages from an <a href="%U_CHAT_HOOK%">incoming webhook</a>. Create one in the space, then:</p>
<pre>Post every row on the Launch tab whose status (column D) is "Ready to announce" to our Chat space, one bullet per row with item, detail and owner. The webhook URL is in Script properties as CHAT_WEBHOOK. Do nothing if no rows are ready.</pre>
<pre>%CHAT%</pre>
<p>Run it from the menu, or ask Gemini to add a daily trigger. A webhook URL lets anyone who has it post to the space, so treat it like a password.</p>

<h2 id="budget">Script 3: Gemini drafts to a character budget</h2>
<p>This pairs with <code>FITS()</code> from part 1 and the budgets in <a href="%S_LOC%">localizing a one-pager</a>. The script asks the <a href="%U_GEMINI_API%">Gemini API</a> for a shorter line and marks any draft that still runs over.</p>
<pre>For each row on the Copy tab with an approved line (B) and no draft (D), ask the Gemini API to rewrite the line under the budget in C, keeping every fact and adding none. Write the result to D. If it's still over budget, prefix it with OVER and the length. Never touch columns A to C. The API key is in Script properties as GEMINI_KEY.</pre>
<pre>%BUDGET%</pre>
<p>Set <code>MODEL</code> to a current model from Google&rsquo;s model list. The draft column is for drafts. A person moves a line to Approved, and checks it against the facts first.</p>

<h2 id="webapp">Script 4: a read-only messaging page</h2>
<p>A function named <code>doGet</code> turns a script into a <a href="%U_WEBAPP%">web app</a>. This one shows approved lines to anyone in your organization, without giving them the sheet.</p>
<pre>Make a web app that shows every row on the Messages tab whose status (column E) is Approved: key and line, as a simple table. Escape the text. Read-only. Execute as me, visible to anyone in our organization.</pre>
<pre>%WEBAPP%</pre>
<p>Deploy it from <b>Deploy &rsaquo; New deployment &rsaquo; Web app</b>. &ldquo;Execute as me&rdquo; means visitors read the sheet with your access, so publish only what everyone may see.</p>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Checked:</b> all four scripts pass a JavaScript syntax check.</li>
<li><b>Not yet run by us in Apps Script:</b> any of the four, or the Gemini side panel. The scripts are written against Google&rsquo;s references, linked above. The CRM endpoint and response shape are placeholders. Run everything on copies first.</li>
</ul>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Write the prompt like a spec.</b> Data, rows, what must never happen, where secrets live, how it runs.</li>
<li><b>Accept only blocks you understand.</b> Reject and re-prompt the rest.</li>
<li><b>Keep secrets in Script properties.</b> Never in the code, and never in the prompt.</li>
</ul>
""" + TM.replace("Google Workspace are", "Google Workspace and Apps Script are"),
    sources=[("Easily customize and extend Google Workspace with Gemini in Apps Script (Google Workspace Updates, Nov 16, 2026)", U_AS_GEMINI),
             ("UrlFetchApp reference (Apps Script)", U_URLFETCH),
             ("Properties service guide (Apps Script)", U_PROPS),
             ("Send messages to Google Chat with incoming webhooks (Google for Developers)", U_CHAT_HOOK),
             ("Generating content, Gemini API reference (Google AI for Developers)", U_GEMINI_API),
             ("Web apps guide (Apps Script)", U_WEBAPP)],
    related=["apps-script-for-gtm-part-1", "localize-one-pager-google-slides", "google-slides-mcp-server-ai-agents-shapes"],
)

# ====================================================================== 14. Text in AI images (Slides, Nov 23)
post(
    slug="ai-image-text-google-slides-editable",
    product="slides",
    date="2026-11-23", date_h="Nov 23, 2026", order=1,
    kicker="Slide design",
    title="AI Images Spell Correctly Now. In Google Slides, They're Still Pictures",
    h1="AI images spell correctly now. They're still pictures.",
    dek="Google Pics moved to Nano Banana 2.1, with cleaner text in generated and edited images. Use it for the scene. Keep headlines, numbers and logos out of the picture.",
    desc="Google Pics now renders cleaner text in AI images, including when you edit images in Google Slides. Why headlines, numbers and logos still belong in text boxes and native shapes, and how to generate text-free images for slides.",
    hero=("hero-pics", "Slide with an AI-generated landscape and a headline in a selected text box on top of it"),
    og="og-pics.png",
    tldr=[
        "If anyone might ask you to change it, it doesn&rsquo;t belong in the image.",
        "On November 16, Google Pics moved to <b>Nano Banana 2.1</b>: more detail, edits that stay closer to the original, and <b>cleaner, more accurate text</b> in new and edited images.",
        "It applies in the Pics app and when you edit images with Pics inside Docs and Slides.",
        "Readable text in an image is still part of the image. Find and replace, translation, a font change and a rebrand all miss it.",
        "Generate the scene without words. Put the headline, numbers and logo on top as text boxes and shapes.",
    ],
    body="""
<p>For two years the advice was simple: don&rsquo;t put text in AI images, because the model will misspell it. That advice was right for the wrong reason, and the reason just went away.</p>

<h2 id="what">What changed</h2>
<p>Google <a href="%U_PICS%">upgraded Google Pics to Nano Banana 2.1</a> on November 16. Google lists four changes: more detailed images with more natural light, edits that stay closer to the original with fewer unrequested changes to backgrounds or brand elements, cleaner and more accurate typography in new images and when editing text inside existing ones, and speed comparable to the previous model.</p>
<p>The upgrade also applies when you edit images with Pics inside Google Docs or Google Slides. There&rsquo;s no setting to turn on.</p>

<h2 id="trap">Spelling was never the real problem</h2>
<p>While AI images misspelled words, nobody put a headline inside one. Now the text comes out clean, and it&rsquo;s tempting to generate the whole slide as a picture: background, headline, stat, logo. It looks finished. It isn&rsquo;t editable.</p>
{fig:pics-raster-vs-native|Two versions of the same slide: in one the headline is part of the generated image and Find returns 0 of 0; in the other the headline is a text box over a text-free image and Find returns 1 of 1|Left: the headline is pixels. Right: the headline is text. Mockup.}
<p>Text inside an image:</p>
<ul>
<li><b>Can&rsquo;t be found.</b> Edit &rsaquo; Find and replace skips it, so a renamed product survives in every image deck.</li>
<li><b>Can&rsquo;t be translated</b> like the rest of the slide. See <a href="%S_LOC%">localizing a one-pager</a>.</li>
<li><b>Ignores your type system.</b> A font change across the deck changes text boxes only.</li>
<li><b>Gets soft at size.</b> An image has a fixed resolution. The <a href="%G_VS%">SVG vs PNG comparison</a> shows what that costs in print.</li>
<li><b>Can&rsquo;t be read by a screen reader</b> unless someone writes alt text, and keeps it current.</li>
</ul>
<p>Pics can now edit text inside an image more accurately. That helps fix one picture. It still means a new picture for every change, made by hand.</p>

<h2 id="split">The split</h2>
<table class="t"><tr><th>In the generated image</th><th>On the slide, as text boxes and shapes</th></tr>
<tr><td>Scenes, settings, textures</td><td>Headlines and body copy</td></tr>
<tr><td>Illustrations without words</td><td>Numbers, stats, prices</td></tr>
<tr><td>Backgrounds with room for text</td><td>Logos and icons</td></tr>
<tr><td>Mood</td><td>Charts, UI, calls to action</td></tr></table>
<p>The rule: if anyone might ask you to change it, it doesn&rsquo;t go in the image.</p>
<p>The right-hand column has a home already. Logos and icons go in as vectors with SVG to Slides: see <a href="%G_LOGOS%">how to add a logo as an editable shape</a>. Charts go in <a href="%S_CHARTS%">as native shapes</a>. Product screens go in <a href="%S_UI%">as native UI mockups</a>.</p>

<h2 id="how">Generate for the layout</h2>
<ol class="steps">
<li>Decide where the text goes before you generate. Top left, say, over two thirds of the width.</li>
<li>Prompt for the scene and the empty space: &ldquo;No text, letters, numbers or logos. Keep the top left third plain and dark.&rdquo;</li>
<li>Place the image and send it to the back.</li>
<li>Add the headline as a text box in your type styles. Add the logo with SVG to Slides.</li>
<li>Check contrast in Present mode, from across the room.</li>
</ol>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Not yet tried by us:</b> Nano Banana 2.1 in Pics. The claims about it come from Google&rsquo;s announcement.</li>
<li>Find and replace and font changes acting on text, not images, is standard Slides behaviour.</li>
</ul>
<p>Availability, per Google: Business and Enterprise Standard and Plus, Google AI Plus, Pro and Ultra, Google AI Pro for Education and AI Expanded Access.</p>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Generate the scene without words.</b> Ask for empty space where the text will go.</li>
<li><b>Put words, numbers and logos on top.</b> As text boxes and shapes.</li>
<li><b>Fix single images with Pics, not systems.</b> Every edit is a new picture.</li>
</ul>
""" + TM,
    sources=[("Google Pics upgrades to Nano Banana 2.1 for higher-quality image generation and editing (Google Workspace Updates, Nov 16, 2026)", U_PICS)],
    related=["native-ui-mockups-google-slides", "on-brand-charts-google-slides", "localize-one-pager-google-slides"],
)

# ====================================================================== 15. Notebook battlecard site (Gemini, Nov 25)
post(
    slug="battlecard-site-gemini-notebook",
    product="gemini",
    date="2026-11-25", date_h="Nov 25, 2026", order=2,
    kicker="Competitive intel",
    title="Turn Competitive Research into a Battlecard Site with Gemini Notebook",
    h1="A battlecard site takes one prompt. The sources take the work.",
    dek="Gemini Notebook builds an interactive site from a notebook's sources when you type “make me a site.” The site is only as good as what you put in, so curate the sources first.",
    desc="Use Gemini Notebook's new interactive sites to turn checked competitive research into a battlecard site for sales: which sources to load, the prompt, and what to check before reps see it.",
    hero=("hero-notebook-site", "Interactive battlecard site for competing with Acme, with tabs per objection and a source line under each answer"),
    og="og-notebook-site.png",
    tldr=[
        "A generated site is only as good as its sources. Curate the notebook before you type the prompt.",
        "Since November 16, Gemini Notebook can turn a notebook&rsquo;s sources into an <b>interactive site</b>. Type &ldquo;make me a site&rdquo; with a description, then open it in a new tab or share it.",
        "It&rsquo;s on the web for users 18 and over, Workspace included. Mobile comes later.",
        "For product marketing, the obvious build is a battlecard. Load only checked material: confirmed matrix rows, approved messaging, current proof.",
        "Google&rsquo;s posts don&rsquo;t cover citations, sharing permissions or whether a site updates. Check all three before sales gets the link.",
    ],
    body="""
<p>A battlecard used to take a week of design and a day of arguing about wording. Now the build takes one prompt, which moves all the real work to the step before it: deciding what the notebook is allowed to know.</p>

<h2 id="what">What it does</h2>
<p>Google <a href="%U_NB_BLOG%">announced interactive sites in Gemini Notebook</a> on November 16, and <a href="%U_NB_SITES%">listed it for Workspace</a> on November 18. In the notebook chat, type &ldquo;make me a site&rdquo; and describe what you want. Google&rsquo;s examples: visual explainers such as a timeline, dashboards such as quarterly sales performance, and project trackers. Then choose <b>Open in a new tab</b> to use it, or share it.</p>
<p>A battlecard is the same kind of thing: a few sections, a filter, short answers that sit on top of longer sources.</p>

<h2 id="sources">The sources decide the site</h2>
<p>The site is built from what&rsquo;s in the notebook. Unchecked material goes in, unchecked claims come out, looking finished.</p>
{fig:notebook-sources-to-site|Source list with checked items (confirmed matrix rows, approved messaging, current proof, a checked pricing page) and excluded items (raw call notes, unchecked matrix rows), feeding a battlecard site|Load what you&rsquo;d let a rep say. Leave out the rest. Mockup.}
<ul>
<li><b>Load:</b> matrix rows marked OK from the <a href="%S_MATRIX%">competitor matrix</a>, approved messaging, unexpired items from the <a href="%S_PROOF%">proof library</a>, competitor pages you&rsquo;ve checked.</li>
<li><b>Leave out:</b> raw call notes, rows nobody has checked, drafts, anything from a forum.</li>
</ul>
<p>Export the confirmed rows as their own file rather than adding the whole matrix. The <a href="%S_CANVAS%">Published tab from the canvas post</a> is already that list.</p>

<h2 id="prompt">The prompt</h2>
<pre>make me a site: a battlecard for sales reps competing against Acme. One section per objection in the Objections source. For each: what the rep hears, our answer in one sentence, one proof point with the customer name, and the source it came from. Use only the sources in this notebook. Where a source doesn't support an answer, say so instead of writing one.</pre>
<p>Ask for changes in the same chat until the structure is right. Then check the words.</p>

<h2 id="check">Before it reaches sales</h2>
<ul>
<li><b>Every claim against the matrix.</b> Google&rsquo;s posts don&rsquo;t say whether a site cites its sources. Open each answer&rsquo;s source yourself.</li>
<li><b>Who can open the link.</b> The posts don&rsquo;t describe sharing permissions. Share it, then open it from an account that isn&rsquo;t in the notebook, and from one outside your organization.</li>
<li><b>A build date on the page.</b> The posts don&rsquo;t say whether a site changes when its sources do. Assume it doesn&rsquo;t: rebuild after the matrix changes, and say when it was built.</li>
<li><b>One owner.</b> Name who rebuilds it and when.</li>
</ul>

<h2 id="which">Site, canvas or deck</h2>
<table class="t"><tr><th>Use</th><th>When</th></tr>
<tr><td>A published Sheets canvas</td><td>The data is rows in a sheet and should stay live or be republished on purpose</td></tr>
<tr><td>A Notebook site</td><td>The material is mixed: docs, pages, exports, notes</td></tr>
<tr><td>A deck</td><td>Someone is going to present it</td></tr></table>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Not yet tried by us:</b> interactive sites. Everything about the feature comes from Google&rsquo;s posts, which give no usage limits.</li>
</ul>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Load only what reps may say.</b> Confirmed rows, approved lines, current proof.</li>
<li><b>Check every claim before you share.</b> Against the matrix, not against the site.</li>
<li><b>Date the site and name its owner.</b> Rebuild it when the matrix changes.</li>
</ul>
""" + TM,
    sources=[("Transform notes, research, and sources into interactive sites with Gemini Notebook (Google, Nov 16, 2026)", U_NB_BLOG),
             ("Transform your notes and research into dynamic tools with Gemini Notebook (Google Workspace Updates, Nov 18, 2026)", U_NB_SITES)],
    related=["share-competitor-matrix-sheets-canvas-link", "competitor-matrix-google-sheets-gemini-citations", "customer-proof-points-expiry-google-sheets"],
)

# ====================================================================== 16. Docs captions + Word compare (Docs, Nov 25)
post(
    slug="google-docs-captions-cross-references-word-compare",
    product="docs",
    date="2026-11-25", date_h="Nov 25, 2026", order=1,
    kicker="Briefs and reviews",
    title="Google Docs Captions, Cross-References and Word Compare for Solution Briefs",
    h1="By draft three, &ldquo;see Figure 2&rdquo; points at the wrong figure.",
    dek="Two Docs updates from mid-November fix the parts of brief writing that used to be manual: figure numbers that drift, and client edits that come back as .docx.",
    desc="Google Docs now has inline captions, cross-references and tables of captions, and Compare documents accepts Word files. How to use both on a solution brief and a client's .docx redline.",
    hero=("hero-docs-brief", "Google Docs solution brief with numbered figure captions, cross-references in the text and a table of captions"),
    og="og-docs-brief.png",
    tldr=[
        "Hand-typed figure numbers drift, and Word redlines used to need converting. Docs now handles both.",
        "Docs now has <b>inline captions</b> that renumber themselves, <b>cross-references</b> whose text follows the caption, and a <b>table of captions</b>. All under Insert &rsaquo; Page elements, for every user.",
        "<b>Compare documents</b> now takes Microsoft Word (.docx) files without converting them. Tools &rsaquo; Compare documents.",
        "In a brief: caption every figure and table, and refer to them only by cross-reference.",
        "When a client returns a .docx, compare it against your Doc and work through the differences as suggestions.",
    ],
    body="""
<h2 id="captions">Captions that renumber themselves</h2>
<p>A solution brief goes through five drafts. Somewhere around draft three, a new diagram goes in at the top and &ldquo;see Figure 2&rdquo; now points at the wrong thing.</p>
<p>On November 18, Google <a href="%U_CAPTIONS%">added three features to Docs</a>:</p>
<ul>
<li><b>Inline captions:</b> numbered labels such as &ldquo;Figure 1&rdquo; or &ldquo;Table 1&rdquo;, or your own label. They renumber as captions are added, moved or removed.</li>
<li><b>Cross-references:</b> links to a caption whose display text updates to match it, unlike a normal hyperlink.</li>
<li><b>Table of captions:</b> a clickable list of every caption, like a table of contents.</li>
</ul>
<p>Insert a caption from <b>Insert &rsaquo; Page elements &rsaquo; Inline caption</b>. Once there&rsquo;s at least one, the same menu has <b>Cross reference</b> and <b>Table of captions</b>. Google says the features carry over when you import from and export to Word.</p>
{fig:docs-captions|Google Docs with the Insert menu open at Page elements, showing Inline caption, Cross reference and Table of captions, over a brief with captioned figures|Insert &rsaquo; Page elements. Mockup.}

<h2 id="brief">Captions that make the argument</h2>
<p>Most captions name the object: &ldquo;Figure 2: Architecture diagram.&rdquo; A reader skimming the table of captions learns nothing. Name the claim instead:</p>
<ul>
<li>&ldquo;Figure 1: Each transfer waits on IT&rdquo;</li>
<li>&ldquo;Figure 2: Transfers finish without an IT ticket&rdquo;</li>
<li>&ldquo;Table 1: Before and after Relay&rdquo;</li>
</ul>
<p>Read in order, the table of captions is now a summary of the brief. Write each caption from an approved line in the messaging sheet, so the brief says what the deck says. In the body, refer to figures only with cross-references.</p>

<h2 id="compare">The Word redline, without converting</h2>
<p>Docs could already open and edit Word files without converting them. Compare documents couldn&rsquo;t: you had to convert the .docx first, and Drive filled up with duplicates. On November 16, Google <a href="%U_COMPARE%">added .docx support to Compare documents</a>.</p>
{fig:docs-compare|Compare documents dialog with a .docx from a client's legal team selected and differences attributed to them, producing a comparison with a suggested edit|Compare your Doc against the client&rsquo;s .docx. Mockup.}
<ol class="steps">
<li>Upload the client&rsquo;s .docx to Drive.</li>
<li>Open your Doc, the version you sent, and go to <b>Tools &rsaquo; Compare documents</b>.</li>
<li>Pick the .docx and name who the differences come from.</li>
<li>Open the comparison and work through the differences as suggestions.</li>
</ol>

<h2 id="review">Review rules for client edits</h2>
<ul>
<li><b>Accept wording, check facts.</b> A changed number or a new capability goes back to the messaging sheet before it goes in the brief.</li>
<li><b>Reject added claims</b> nobody has approved, however reasonable they sound.</li>
<li><b>Keep the cross-references.</b> A client edit that types &ldquo;Figure 3&rdquo; by hand breaks the next renumber. Replace it with a cross-reference.</li>
</ul>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Not yet tried by us:</b> captions, cross-references or .docx compare. Menu paths and behaviour come from Google&rsquo;s announcements.</li>
<li><b>Availability, per Google:</b> captions are available to all Workspace customers and personal accounts. Word compare is on by default, with no admin setting.</li>
</ul>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Caption with the claim.</b> &ldquo;Transfers finish without an IT ticket&rdquo;, not &ldquo;Diagram&rdquo;.</li>
<li><b>Refer only by cross-reference.</b> Never type &ldquo;Figure 3&rdquo; by hand.</li>
<li><b>Compare before you accept.</b> Every changed number goes back to the messaging sheet first.</li>
</ul>
""" + TM,
    sources=[("Add inline captions, cross-references, and tables of captions in Google Docs (Google Workspace Updates, Nov 18, 2026)", U_CAPTIONS),
             ("Review edits across Microsoft Word and Google Docs without converting files (Google Workspace Updates, Nov 16, 2026)", U_COMPARE)],
    related=["google-slides-collateral-messaging-sheet-gemini", "localize-one-pager-google-slides", "battlecard-site-gemini-notebook"],
)

# ====================================================================== 17. Slides MCP server (Slides, Dec 1)
MCP_JSON_TXT = """{ "createShape": {
    "shapeType": "ROUND_RECTANGLE",
    "elementProperties": {
      "pageObjectId": "slide_4",
      "size": { "width": { "magnitude": 180, "unit": "PT" }, "height": { "magnitude": 70, "unit": "PT" } },
      "transform": { "scaleX": 1, "scaleY": 1, "translateX": 40, "translateY": 140, "unit": "PT" } } } }"""

post(
    slug="google-slides-mcp-server-ai-agents-shapes",
    product="slides",
    date="2026-12-01", date_h="Dec 1, 2026",
    kicker="AI agents",
    title="Google Slides MCP Server: What an AI Agent Can and Can't Draw on a Slide",
    h1="Your AI agent can edit Slides now. Here's what it can draw.",
    dek="Workspace MCP servers are generally available, Slides included. An agent gets the Slides API's building blocks: preset shapes, lines, text, tables, images from a URL. No request draws a custom vector path.",
    desc="Google's Workspace MCP servers are generally available. What the Google Slides MCP server lets an AI agent build (preset shapes, lines, tables, text, images), what it can't (custom vector paths), and how to split the work with SVG to Slides.",
    hero=("hero-mcp", "A createShape batchUpdate request, the kind an AI agent sends to the Google Slides MCP server"),
    og="og-mcp.png",
    tldr=[
        "November 24: <b>Workspace MCP servers</b> and the <b>Workspace CLI</b> are generally available, for Gmail, Drive, Docs, Sheets, Slides, Calendar, Chat and Tasks.",
        "The Slides server has four tools. <code>update_presentation</code> takes Slides API <b>batchUpdate</b> requests: preset shapes, lines, tables, text, images from a public URL, linked Sheets charts.",
        "No request draws an arbitrary vector path. Icons, logos and custom diagrams come in as images, or not at all. That&rsquo;s the job SVG to Slides does.",
        "From <b>February 1, 2027</b>, Google requires AI agents to use the MCP servers or the CLI instead of calling Workspace REST APIs directly.",
    ],
    body="""
<p>The pitch for AI agents in Slides is a finished deck from one prompt. What an agent can actually put on a slide is decided by a list of request types, and the list is shorter than the pitch.</p>

<h2 id="what">What became generally available</h2>
<p>On November 24, Google <a href="%U_MCP%">made Workspace MCP servers and the Workspace CLI generally available</a>. The MCP servers are Google-hosted and let cloud and web-based AI agents call ready-made tools in Gmail, Drive, Docs, Sheets, Slides, Calendar, Chat and Tasks. The CLI does the same for agents that run in a terminal.</p>
<p>Admins get controls under Security &rsaquo; API Controls: which agents can connect, which actions need a person to confirm, and audit logs of what agents did.</p>

<h2 id="tools">The Slides toolset</h2>
<p>The <a href="%U_SLIDES_MCP%">Slides MCP server</a> has four tools: <code>read_presentation</code>, <code>read_slide_page</code>, <code>read_slide_page_thumbnail</code> and <code>update_presentation</code>. The last one does the drawing. The schema an agent receives describes it as updating a presentation with a set of batchUpdate requests, the same <a href="%U_BATCH%">requests the Slides API</a> takes. Here is one:</p>
<pre>%MCP_JSON%</pre>
<p>The request list includes <code>createShape</code>, <code>createLine</code>, <code>createTable</code>, <code>insertText</code>, <code>createImage</code>, <code>createSheetsChart</code>, <code>updateShapeProperties</code>, <code>replaceAllText</code> and <code>duplicateObject</code>, among others.</p>

<h2 id="draw">What an agent can draw, and what it can't</h2>
{fig:mcp-can-cant|Left: a slide an agent can build from preset shapes, connector lines, a bar chart of rectangles and a table. Right: an icon and a logo curve, which need arbitrary vector paths no request provides|Preset shapes on the left. Paths on the right. Mockup.}
<table class="t"><tr><th>An agent can</th><th>No request for</th></tr>
<tr><td>Preset shapes: rectangles, rounded rectangles, ellipses and the rest of the shape list</td><td>A custom path: an icon, a logo, a hand-drawn curve</td></tr>
<tr><td>Lines: straight, bent or curved, with arrowheads</td><td>Gradient fills: shape fills take a solid colour</td></tr>
<tr><td>Text, bullets, tables, solid fills and outlines</td><td>Combining or cutting shapes</td></tr>
<tr><td>Images, fetched from a public URL</td><td>Converting an image into shapes</td></tr>
<tr><td>Linked Sheets charts</td><td></td></tr></table>
<p>So an agent can lay out a flow, fill a table, write the copy and build <a href="%S_CHARTS%">a bar chart from rectangles</a>. It can&rsquo;t put your logo on the slide as a shape, or redraw a product icon. It can place either as a picture, from a public URL.</p>

<h2 id="split">Split the work</h2>
<p>Give the agent structure and words. Give vectors to a tool that converts them.</p>
<pre>On slide 4, build a three-step flow: three rounded rectangles left to right, joined by straight lines with arrowheads. Labels from the Messages tab, keys step_1 to step_3. Leave the top-right 120 x 120 pt empty.</pre>
<p>Then drop the logo or icon into the empty space with SVG to Slides. It lands as native shapes you can recolour, like the <a href="%S_UI%">UI mockups</a> built the same way. See <a href="%G_INSERT%">how to insert an SVG into Google Slides</a>.</p>

<h2 id="safety">Before you point an agent at real decks</h2>
<ul>
<li><b>Prompt injection.</b> Google&rsquo;s Slides MCP guide warns that a presentation from an untrusted source can hide instructions that make an agent change, leak or delete data. Don&rsquo;t connect an agent to decks you didn&rsquo;t write.</li>
<li><b>Review every action.</b> Admins can require confirmation for sensitive ones.</li>
<li><b>Work on a copy, then diff.</b> The snapshot script from <a href="%S_AUDIT%">auditing Gemini&rsquo;s whole-deck edits</a> works the same on an agent&rsquo;s changes.</li>
</ul>

<h2 id="feb">The February 1 deadline</h2>
<p>Google&rsquo;s post says AI agents &ldquo;or similar access tools&rdquo; must use the MCP servers or the CLI instead of calling Workspace REST APIs directly, with technical enforcement from February 1, 2027. It describes REST APIs as built for deterministic app calls. It doesn&rsquo;t mention Apps Script. Scripts like the ones in <a href="%S_GTM2%">Apps Script for GTM, part 2</a> aren&rsquo;t agents, but read the new Workspace AI Tools Addendum if a model is making the calls.</p>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Checked:</b> the <code>update_presentation</code> schema as an MCP client receives it, from an agent session connected to Google Slides.</li>
<li><b>Not yet run by us:</b> a drawing session through the MCP server.</li>
</ul>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Give agents structure and words.</b> Layout, text, tables and preset shapes.</li>
<li><b>Bring vectors in as shapes.</b> Icons and logos through SVG to Slides, not as pictures.</li>
<li><b>Work on a copy, then diff.</b> Before an agent touches a deck someone will present.</li>
</ul>
""" + TM,
    sources=[("Simplifying agent access while keeping organizations in control: MCP servers, CLI, standardized usage tiers, and admin policies (Google Workspace Updates, Nov 24, 2026)", U_MCP),
             ("Configure the Google Slides MCP server (Google for Developers)", U_SLIDES_MCP),
             ("Slides API batchUpdate requests (Google for Developers)", U_BATCH)],
    related=["native-ui-mockups-google-slides", "audit-gemini-whole-deck-edits-google-slides", "apps-script-for-gtm-part-2"],
)

# ====================================================================== 18. Scatter lines (Sheets, Dec 9)
post(
    slug="scatter-chart-lines-excel-google-sheets-slides",
    product="sheets",
    date="2026-12-09", date_h="Dec 9, 2026",
    kicker="Data design",
    title="Scatter Charts with Lines in Google Sheets: From Excel Import to an On-Brand Slide",
    h1="Scatter lines now survive the trip from Excel",
    dek="Sheets added four scatter chart types with straight and smooth lines, plus styling per series. Excel files keep their lines on import. How to style them, and when to redraw one for a slide.",
    desc="Google Sheets now has scatter charts with straight and smooth lines, per-series line and point styling, and Excel import that keeps the lines. When lines belong on a scatter, how to style a series to brand, and getting it into Google Slides.",
    hero=("hero-scatter", "Scatter chart with straight lines and markers: one series in a solid brand colour, a comparison series dashed in grey"),
    og="og-scatter.png",
    tldr=[
        "A line on a scatter chart says the points come in order. Use one only when they do.",
        "December 2: four new scatter types in Sheets, with <b>straight or smooth lines</b>, with or without markers. Marker-only scatter charts were already there.",
        "Per series you can set dash type, colour, opacity, thickness and point size.",
        "Excel scatter charts with lines used to arrive as markers only. All five types, and mixed styles per series, now carry over on import and export.",
        "Draw lines only when the points have an order. Then link the chart into Slides, or redraw it as native shapes for a customer deck.",
    ],
    body="""
<p>Lines on a scatter chart look like decoration. They&rsquo;re a claim: that your points come in order. Sheets can now draw them, and Excel files finally keep them.</p>

<h2 id="what">What changed</h2>
<p>Google <a href="%U_SCATTER_LINES%">added four scatter chart types to Sheets</a>: smooth lines and markers, smooth lines only, straight lines and markers, straight lines only. The chart editor gained per-series styling for dash type, colour, opacity, thickness and point size.</p>
<p>The import fix matters as much. Before, an Excel scatter chart with lines lost them on the way into Sheets and kept only the markers. Now all five scatter types, and mixed styles across series, carry over on import and export. Rollout started November 12 for Rapid Release and November 26 for Scheduled Release, for every Workspace customer and personal account.</p>
{fig:scatter-subtypes|Five small scatter charts: markers only, straight lines and markers, straight lines, smooth lines and markers, smooth lines|The five scatter types. The four with lines are new.}

<h2 id="when">A line says the points are in order</h2>
<p>A line between two points tells the reader they&rsquo;re neighbours: one comes after the other in time, size, price or dose. If the x values have no order, the line invents one. Keep those charts as markers only.</p>
<p>Smooth lines say more: that values exist between the points and follow the curve. If you measured at five file sizes, you know five points. Use straight lines unless the thing you measured really is continuous.</p>

<h2 id="style">Style one series to make the point</h2>
<p>The same rule as <a href="%S_CHARTS%">on-brand bar charts</a>: grey for context, colour for the point.</p>
{fig:scatter-series-style|Sheets chart editor, Customize tab, series settings for line color, thickness, dash type, opacity and point size; the chart shows a thick solid brand-coloured series and a thin dashed grey series|Customize &rsaquo; Series. One series in colour, the rest in grey. Mockup.}
<ul>
<li><b>The series that matters:</b> brand colour, solid, thicker, larger points.</li>
<li><b>Comparisons:</b> grey, thinner, dashed.</li>
<li><b>Background series:</b> lower opacity, or remove them.</li>
</ul>
<p>Double-click the chart, open <b>Customize</b>, then <b>Series</b>, and pick the series to style. Google&rsquo;s <a href="%U_SCATTER_HELP%">scatter chart help page</a> covers the rest of the editor.</p>

<h2 id="excel">Coming from Excel</h2>
<p>If an analyst built the chart in Excel, upload the file and open it in Sheets. The lines and per-series styles should now arrive with it. Google&rsquo;s post covers chart types and line styles. Check fonts and colours yourself.</p>

<h2 id="slides">Into the deck</h2>
<p>For an internal review, paste the chart into Slides as a linked chart and update it from <b>Tools &rsaquo; Linked objects</b> when the numbers change.</p>
<p>For a customer deck, redraw it as native shapes so it takes your type and colours. Lines and curves need paths, so export the chart from a tool that writes SVG and bring it in with SVG to Slides. Add the labels as text boxes. The <a href="%S_CHARTS%">on-brand charts post</a> walks through it, and an agent can&rsquo;t do this step for you: <a href="/blog/google-slides-mcp-server-ai-agents-shapes">the Slides MCP server has no request for a custom path</a>.</p>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Not yet tried by us:</b> the new scatter types or an Excel round trip. The details come from Google&rsquo;s announcement.</li>
</ul>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Draw lines only when x has an order.</b> Time, size, price, dose.</li>
<li><b>Use straight lines unless the data is continuous.</b> Smooth lines invent values between your points.</li>
<li><b>Colour one series.</b> Grey and dash the rest.</li>
</ul>
""" + TM,
    sources=[("Create and import scatter charts with straight and smooth lines in Google Sheets (Google Workspace Updates, Dec 2, 2026)", U_SCATTER_LINES),
             ("Scatter charts (Google Docs Editors Help)", U_SCATTER_HELP),
             ("Create and import scatter charts with multiple x-series in Google Sheets (Google Workspace Updates, Jul 29, 2026)", U_SCATTER)],
    related=["on-brand-charts-google-slides", "google-slides-mcp-server-ai-agents-shapes", "competitor-matrix-google-sheets-gemini-citations"],
)

# ====================================================================== 19. Meet after the call (Meet, Dec 10)
post(
    slug="google-meet-demo-call-deck-link-video-recap",
    product="meet",
    date="2026-12-10", date_h="Dec 10, 2026",
    kicker="Sales calls",
    title="After the Demo Call: Deck Links and Video Recaps in Google Meet",
    h1="What the prospect gets after the demo call",
    dek="Meet can now hand viewers the file you're presenting, fix their access mid-call, and make a short AI video recap afterwards. Decide what goes out before the call, not after.",
    desc="Google Meet now lets presenters share the link to the Docs, Sheets or Slides file on screen and update its access, and makes AI video recaps of recorded meetings. How to use both on sales calls without sending the wrong deck.",
    hero=("hero-meet-after", "Google Meet presentation with a file chip offering viewers the link to the deck on screen"),
    og="og-meet-after.png",
    tldr=[
        "The file you present is now the file they can get. Present a customer copy.",
        "November 19: while presenting a Doc, Sheet or Slides file in Meet, you can <b>share its link once</b>, <b>always share file links</b>, or <b>update file access</b>, from the presentation toolbar. Off by default.",
        "Sharing the link doesn&rsquo;t change Drive permissions. Update file access does.",
        "December 3: with recording and Take notes for me on, Meet makes a short <b>AI-narrated video recap</b>, built with Vids. English meetings only at launch.",
        "Present a customer copy, not the working deck. Check who can see the recording before an external call, because the recap follows its sharing.",
    ],
    body="""
<p>The riskiest file on a sales call isn&rsquo;t the follow-up you send afterwards. It&rsquo;s the one on screen, and Meet can now hand it to everyone watching.</p>

<h2 id="links">The deck link, from the presentation toolbar</h2>
<p>Google <a href="%U_MEET_LINKS%">added three controls</a> for presenting a Docs, Sheets or Slides file in Meet:</p>
<ul>
<li><b>Share file link:</b> posts the link to the meeting chat once and shows viewers a file chip in their presentation controls.</li>
<li><b>Always share file links:</b> shows the chip for every file you present, in every meeting, until you turn it off.</li>
<li><b>Update file access:</b> changes the file&rsquo;s Drive permissions from inside Meet.</li>
</ul>
<p>It&rsquo;s off by default. Open the presentation toolbar to choose. Google is explicit that sharing a link doesn&rsquo;t change permissions. Someone without access sees a link they can&rsquo;t open until you use Update file access.</p>
{fig:meet-share-menu|Google Meet presentation toolbar menu showing Share file link, Always share file links and Update file access, over a deck titled customer copy|The three options while presenting. Mockup.}

<h2 id="copy">Present the customer copy</h2>
<p>The file you present is now the file they get. A working deck has speaker notes, hidden slides, open comments and the pricing slide you skipped. One click and the prospect has all of it.</p>
<ul>
<li>Before the call, make a copy for the customer. Delete speaker notes, hidden slides and comments.</li>
<li>Present that copy. Name it so it&rsquo;s obvious: &ldquo;Relay for Northwind (customer copy)&rdquo;.</li>
<li>When you update access, give view access. Not comment, not edit.</li>
<li>Leave <b>Always share file links</b> off if you ever present internal files in external meetings.</li>
</ul>

<h2 id="recap">The video recap</h2>
<p>Google <a href="%U_MEET_RECAP%">now makes short video recaps of meetings</a> when recording and Take notes for me are both on. Built with Google Vids, a recap has an AI-narrated summary from the notes and recording. The details that matter for sales:</p>
<ul>
<li><b>Where it goes:</b> a link in the post-meeting email, the Calendar event, the Chat recap and the notes document. The file is saved in Drive.</li>
<li><b>Who can see it:</b> it follows the recording&rsquo;s retention and default sharing.</li>
<li><b>Editing:</b> the meeting owner can trim clips and adjust scenes in Vids.</li>
<li><b>Turning it off:</b> recaps are on by default when both features are on, and you can turn them off for one meeting.</li>
<li><b>Limits:</b> English meetings only at launch. Vids has to be on for the organizer. Admin settings come in early 2027.</li>
</ul>
<p>For an external call, decide before you start. If the recording will be shared with the prospect, so will the recap. Watch it before it travels, and trim anything you wouldn&rsquo;t say in a follow-up email.</p>

<h2 id="pack">The post-call pack</h2>
{fig:meet-after-pack|Diagram: deck link, video recap and Gemini notes feed a follow-up email and an objection log|What goes out, and what stays in. Decided before the call.}
<p>The notes stay internal. They feed the objection log from <a href="%S_MEET%">finding the slides that draw objections</a>, which now gets the slide screenshot and, where it helps, a recap to watch.</p>

<h2 id="status">What we have tested</h2>
<ul>
<li><b>Not yet tried by us:</b> file links or video recaps. Both come from Google&rsquo;s announcements.</li>
<li><b>Video recaps, availability per Google:</b> Business and Enterprise Standard and Plus, Google AI Pro and Ultra, Frontline Plus, Google AI Pro for Education, AI Expanded Access and AI Ultra Access.</li>
</ul>

<h2 id="rules">Rules of thumb</h2>
<ul>
<li><b>Present the customer copy.</b> Never the working deck.</li>
<li><b>Give view access only.</b> Not comment, not edit.</li>
<li><b>Watch the recap before it travels.</b> Trim it in Vids first.</li>
</ul>
""" + TM,
    sources=[("Seamlessly share presented file links with viewers in Google Meet (Google Workspace Updates, Nov 19, 2026)", U_MEET_LINKS),
             ("Catch up on missed meetings with video recaps in Google Meet (Google Workspace Updates, Dec 3, 2026)", U_MEET_RECAP),
             ("Visual screenshots now included in Google Meet meeting notes (Google Workspace Updates, Aug 2026)", U_MEET)],
    related=["google-meet-notes-screenshots-slide-objections", "battlecard-site-gemini-notebook", "share-competitor-matrix-sheets-canvas-link"],
)
