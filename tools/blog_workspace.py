"""Workspace-for-PMM posts on svgslid.es/blog (Jul to Dec 2026).

Each post is dated shortly after the Google feature it builds on. Body links only
point back to posts dated earlier; links to later posts live in "related" (rendered
as a Related posts block) or in a clearly labeled update note.

Figures are mockups rendered by tools/workspace_images.py, colored by the post's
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
    b = re.sub(r"<thead>\s*<tr>(.*?)</tr>\s*</thead>", lambda m: "\n| " + " | ".join(re.findall(r"<th[^>]*>(.*?)</th>", m.group(1))) + " |\n|" + "---|" * len(re.findall(r"<th[^>]*>", m.group(1))) + "\n", b, flags=re.S)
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
    dek="Translated lines run long, and the page gives way before the words do. The fix is to give every slot a budget per language, draft in Sheets, and catch the overflow there, before it reaches the page.",
    desc="A Sheets-first way to localize Google Slides one-pagers and decks: a budget per slot per language, AI-drafted translations held to that budget, and a fit check before anything lands on the page.",
    hero=("hero-loc", "Three versions of the same one-pager in English, German and Japanese, with the German headline flagged as over budget"),
    og="og-loc.png",
    tldr=[
        "Translated copy breaks the layout before it breaks the meaning. German and French lines often run longer than English, and Japanese is shorter in characters but wider per character.",
        "Keep one row per slot in Sheets and one column per language, each with its own <b>character budget</b>.",
        "Draft with the Sheets AI function, which Fill with Gemini runs on and which now works in 11 more languages. A native speaker approves every line.",
        "Flag anything over budget in the sheet, and fix the length there, never by shrinking type on the page.",
    ],
    body="""
<p>Localization usually gets planned as a language problem: find a translator, agree the terms, check the tone. All of that matters. But the first thing that actually breaks is the layout.</p>

<h2 id="problem">Where it breaks</h2>
<p>Consider a one-pager built around its English copy. The headline box is sized for eight words, and the three benefit columns are each sized for two short lines. Then the German version arrives, and three things happen:</p>
<ul>
<li>The headline wraps into the subhead below it.</li>
<li>The benefit columns go uneven, one at two lines and the next at four.</li>
<li>Someone shrinks the German type to make it fit, and the German page no longer matches anything else in the brand.</li>
</ul>
<p>You can fix this slide by slide and file by file, every launch, forever. Or you can treat length as data and catch it before it reaches a page. The second way takes one sheet.</p>

<h2 id="sheet">One row per slot</h2>
<p>Start by giving every text box on the page a name. We call each box a <i>slot</i>, and its name a <i>key</i>: <code>headline</code>, <code>subhead</code>, <code>benefit_1_title</code>. The sheet then has one row per key, and each language gets two columns, one for the copy and one for its budget.</p>
{fig:loc-sheet|Mockup of a localization sheet with Key, English, Budget, German, German budget, Fits columns and one German headline flagged over budget|One row per slot. The German headline is 11 characters over. Mockup.}
<p>The key stays the same in every language, which is what lets anyone, or any script, find the same slot across files. Next to it sits the approved English line. A <i>budget</i>, in this context, is the most characters a slot can hold in a given language, at its size and in its font. The simplest way to set one is to fill the box until it looks full, then count. The last column checks each line against its budget:</p>
<pre>=IF(LEN(D2)&lt;=E2,"OK","Over by "&amp;(LEN(D2)-E2))</pre>
<p>Budgets differ by language for two reasons. Some languages simply need more letters to say the same thing. And a character count is only a stand-in for width: a Japanese character takes far more room than a Latin <i>i</i>. That&rsquo;s why each language gets measured in its own font rather than borrowing the English number.</p>

<h2 id="draft">Drafting in the sheet</h2>
<p>On July 7, Google announced that <a href="%U_FILL_LANG%">Fill with Gemini in Sheets works in 11 more languages</a>. Fill with Gemini runs on the <a href="%U_AI_FN%">AI function</a>, which means you can call it directly and write the budget into the prompt itself:</p>
<pre>=AI("Translate this product marketing line into German. Keep it under "&amp;E2&amp;" characters. Plain, specific, no exclamation marks.", B2)</pre>
<p>A machine draft is fast, but it&rsquo;s still a draft, and three habits keep it that way. First, a native speaker who knows the product approves every line, because machine drafts miss product terms and register. Second, keep a glossary tab of product names, feature names and terms you never translate, and paste the relevant ones into the prompt. Third, keep draft and approved lines in separate columns. A formula can recalculate at any time. An approved line must not, so paste approved lines as values.</p>

<h2 id="fit">Fixing overflow</h2>
{fig:loc-expansion|The same headline box filled with English, French, German and Japanese versions of one line, with bars comparing each line to its budget|One headline, four languages, one box. Budgets are set per language.}
<p>When a line comes back over budget, shorten the line. Don&rsquo;t shrink the font for one language. A German headline set smaller than the English one breaks the type system you built for every other asset, and readers notice.</p>
<p>Shortening usually works in one of three ways. If three languages run over, the English line is too long for the layout, so write a shorter source line. If the headline genuinely needs the room, allow a two-line headline in the layout and budget for two lines in every language. And long German compounds can often be split with your translator, or replaced with a shorter term from the glossary.</p>
<p>That covers all three breaks from the start of this post. A wrapping headline and uneven columns show up as Over in the sheet before anything reaches the page, and nobody shrinks the type, because the line is fixed first.</p>

<h2 id="fonts">Fonts and spacing</h2>
<p>Length isn&rsquo;t the only thing that changes between languages. Your brand font may not cover every script: Overpass, our own headline font, has no Japanese glyphs. Pick a fallback per language and record it in the sheet, so everyone uses the same one. Google Fonts has Noto families for most scripts. Then re-measure the budgets in the fallback font, since a new font means new widths.</p>
<p>Check letter spacing too. A tracked-out all-caps eyebrow can look right in English and wrong in a script with no capitals, so set tracking per language.</p>

<h2 id="pages">From sheet to files</h2>
<p>With approved lines in the sheet, the files themselves are straightforward. Make a copy of the finished English file for each language, keeping page size, layout and slot names identical, and name every copy the same way, like <code>One-pager - Relay - de-DE</code>.</p>
<p>Then paste the approved lines in slot by slot. If you tag each text box with its key in the alt text title, a script can do this for every language at once. Either way, look at every page after the copy lands. A character count is an estimate, and line breaks still surprise.</p>
<p>Logos and icons shouldn&rsquo;t change between languages at all. Keep them as vectors so one file serves every version: see <a href="%G_LOGOS%">how to add a logo to Google Slides as an editable SVG</a>.</p>

<h2 id="status">What we have tested</h2>
<p>We&rsquo;ve checked the LEN-based fit formula in Sheets. We haven&rsquo;t checked translation quality from the AI function in each of the 11 new languages. Google&rsquo;s post lists them, and every draft should be treated as a draft.</p>
<p><i>Update, Nov 2026:</i> the slot-and-sync approach mentioned above is now written up in full in <a href="%P1%">Update Google Slides collateral from one messaging sheet with Gemini</a>.</p>

<h2 id="rules">Rules of thumb</h2>
<p>Length is a layout problem, so solve it where the layout&rsquo;s limits are written down:</p>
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
    dek="A launch isn't landed until the people selling it can say it. A short quiz built from the messaging, scored in Sheets, tells you who can, and who needs a second pass.",
    desc="Turn approved product messaging into a Google Forms quiz for sales enablement, with Gemini's new quiz generation or a short Apps Script that uses retired lines as wrong answers.",
    hero=("hero-quiz", "Google Forms quiz question asking which line leads the SSO story, with the approved line selected"),
    og="og-quiz.png",
    tldr=[
        "A launch isn&rsquo;t done until reps can say the new message, and ten questions show who can.",
        "Since July 30, <b>Help me create</b> in Google Forms can generate a quiz, with correct answers, from a prompt and files.",
        "The best wrong answers are your own retired lines. They&rsquo;re plausible because you used to say them.",
        "Score in Sheets, set a pass mark, and follow up one to one.",
        "Keep it to ten questions. It checks recall of the message, not product knowledge.",
    ],
    body="""
<p>Enablement usually measures attendance: who came to the session, who opened the deck. Attendance is easy to count. It just doesn&rsquo;t tell you who can say the new message.</p>
<p>Here&rsquo;s how that plays out. Product marketing ships the new positioning, the deck and the one-pager. Two weeks later, a rep describes the product the old way on a call. The assets changed. The words in people&rsquo;s mouths didn&rsquo;t.</p>

<h2 id="why">Why a quiz</h2>
<p>A ten-question quiz after the enablement session tells you who has the new message and who needs a second pass. Google Forms has done quizzes for years. What&rsquo;s changed is how fast you can build one.</p>
<p>It&rsquo;s worth knowing how quizzes fail before building one, because there are three common ways. The wrong answers are so obviously wrong that everyone passes. The questions test details nobody needs to say. Or the results go on a leaderboard, and a check turns into a contest. Both routes below are designed around those three.</p>

<h2 id="gemini">Route 1: let Gemini draft it</h2>
<p>On July 30, Google announced that <a href="%U_QUIZ%">Help me create in Google Forms now generates quizzes</a>. You describe the quiz in a prompt and point it at files, including PDFs, and Gemini drafts the questions, sets the quiz settings and marks the correct answers. A prompt that keeps it on the message looks like this:</p>
<pre>Create a 10-question multiple choice quiz for account executives on our new SSO messaging.
Use only the approved lines in the attached messaging doc as correct answers.
Each question gets three wrong answers that sound plausible. Do not invent product facts.</pre>
<p>Read every question before you send it. Gemini decides what to ask, which means it may test a detail that doesn&rsquo;t matter, so delete those. Then check every correct answer against the messaging doc, word for word.</p>
<p>Per Google&rsquo;s post, quiz generation is available on Business Standard and Plus, Enterprise Standard and Plus, and Education Plus.</p>

<h2 id="script">Route 2: build it from the messaging sheet</h2>
<p>If your messages already live in a sheet, a script gives you exact control, and the place that control matters most is the wrong answers. Generic distractors are easy to spot. Your <i>retired lines</i>, the ones the team used before the new message, are not. They&rsquo;re what the team said last quarter, and they&rsquo;re exactly what a rep will say if the new message didn&rsquo;t stick.</p>
{fig:quiz-from-sheet|Diagram: sheet rows with Question, Approved line and three Retired lines become a multiple choice question with one correct answer|Approved line becomes the correct answer. Retired lines become the wrong ones.}
<p>To set this up, add a Question column and up to three Retired columns to the Messages tab. Then, in the sheet, open <b>Extensions &rsaquo; Apps Script</b> and paste:</p>
<pre>%QUIZ%</pre>
<p>Run <code>buildMessagingQuiz</code>. It creates a quiz form with one question per row, marks the approved line as correct, shuffles the options so the right answer isn&rsquo;t always first, and sends responses to a new tab in the same spreadsheet. The <a href="%U_FORMAPP%">FormApp reference</a> covers every call it uses.</p>

<h2 id="score">Scoring and follow-up</h2>
{fig:quiz-results|Mockup of a Form responses tab with name, score and pass columns; two reps below the pass mark are highlighted|Responses land in the sheet with a score. Mockup.}
<p>Responses land in the sheet with a score, which leaves two decisions: where to set the bar, and what to do about the people below it. A pass mark of 8 out of 10 is a reasonable start, and one column applies it:</p>
<pre>=IF(C2&gt;=8,"Pass","Follow up")</pre>
<p>Look at the misses by question, not only by person. If half the team picks the same retired line, the message is the problem, not the reps. Then follow up one to one, because a short call teaches more than a public leaderboard. And re-run the quiz whenever a line changes: the old line moves to a Retired column and becomes a wrong answer in the next round.</p>
<p>That handles the three failures. Retired lines make wrong answers that people actually pick. Ten questions, all about lines, keep the quiz on the message. And one-to-one follow-up keeps it a check rather than a contest.</p>

<h2 id="status">What we have tested</h2>
<p>We haven&rsquo;t run the script above. It&rsquo;s written against the FormApp reference, so run it on a copy of your sheet first. We also haven&rsquo;t tried quiz generation with Help me create, which hadn&rsquo;t reached our account when we wrote this.</p>

<h2 id="rules">Rules of thumb</h2>
<p>A quiz is only as useful as its wrong answers and what you do with the results:</p>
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
    dek="Meet notes now capture the slide on screen. Log each objection against that slide, and the weak spots in your deck show up within a week.",
    desc="Google Meet's Take notes for me now embeds screenshots of presented slides. Use them to log sales call objections per slide in Google Sheets and find which slides of a sales deck need work.",
    hero=("hero-meet", "Meet notes document with an embedded slide screenshot and two objections logged next to it"),
    og="og-meet.png",
    tldr=[
        "Objections tend to cluster on a few slides, and call notes rarely say which ones.",
        "Since August 3, Meet&rsquo;s <b>Take notes for me</b> can embed screenshots of presented content, such as slides, in the notes doc.",
        "That ties what was said to the slide on screen, so you can log each objection with the slide it came up on.",
        "A simple Objections tab plus COUNTIFS shows which slides draw pushback.",
        "Presenters are notified and can turn capture off. Tell prospects notes are being taken.",
    ],
    body="""
<p>Every sales deck has a slide that loses the room. The usual way to find it is to ask the reps, and the reps will tell you about the call: the prospect who pushed back on price, the one who didn&rsquo;t believe the security story. What they rarely remember is which slide was up at the time.</p>

<h2 id="gap">Notes without slides</h2>
<p>Call notes have the same gap. They say &ldquo;pricing concern&rdquo; or &ldquo;asked about SSO&rdquo;, and almost never which slide prompted it. So when product marketing asks which part of the deck isn&rsquo;t working, the honest answer is a guess.</p>
<p>That changed on August 3, when Google <a href="%U_MEET%">started including screenshots of presented content in Meet&rsquo;s meeting notes</a>. If you present during a call with <b>Take notes for me</b> on, Gemini can capture slides, charts and diagrams into the notes document, next to the summary. For the first time, the notes know which slide was on screen.</p>
{fig:meet-notes-doc|Mockup of a Google Docs meeting notes document with a captured slide image, summary bullets and an objection highlighted|Meeting notes with a captured slide. Mockup.}

<h2 id="setup">Before the call</h2>
<p>A little preparation makes the screenshots much easier to use. Present from Slides inside Meet, since the screenshots cover presented content. Number your slides and give each a short title, on the slide or in the speaker notes, because a screenshot is far quicker to log when the slide says &ldquo;7 &middot; Pricing&rdquo;.</p>
<p>And tell the prospect that notes are being taken. Meet notifies the presenter that Gemini may capture screenshots, and the feature can be turned off from the notes panel. Admins can also require consent before notes start.</p>

<h2 id="log">After the call</h2>
<p>Once the call is over, open the notes doc and add one row per objection to an Objections tab in your deck-feedback sheet.</p>
{fig:objection-tab|Mockup of an Objections tab with Date, Deal, Slide, Objection, Category and Quote columns|One row per objection, keyed to the slide. Mockup.}
<p>Each row needs four things. The slide, by the number and title from the screenshot. The objection, in one plain sentence, like &ldquo;Thinks SSO costs extra&rdquo;. A category from a short fixed list: price, security, fit, proof, competitor, timing. And, if the notes have them, the prospect&rsquo;s own words.</p>
<p>Gemini in the Docs side panel can draft these rows for you from the notes. Ask for a table with those columns, then check each row against the notes before you paste it in.</p>

<h2 id="heat">Finding the pattern</h2>
<p>The log is only useful once you count it. On a Summary tab, list the slides and count the objections against each one:</p>
<pre>=COUNTIFS(Objections!C:C, A2)</pre>
<p>Add a color scale to the count column and you have a heat map of the deck. After ten calls the pattern is usually obvious: one or two slides draw most of the pushback.</p>
{fig:objection-heatmap|Grid of twelve slide thumbnails with objection counts; slide 7 Pricing has the most and is shaded darkest|Objections per slide after ten calls. Illustrative numbers.}
<p>Then read the hot slides with the quotes next to them. More often than you&rsquo;d expect, the fix is a missing proof point or an unclear line rather than a missing feature, which makes it a product marketing fix.</p>

<h2 id="later">Automating the log</h2>
<p>Logging by hand works, but it&rsquo;s the kind of job that gets skipped in a busy week. Workspace Studio has a starter that runs when a meeting transcript is ready, and steps that can ask Gemini and add rows to a sheet, so in principle a flow could write the Objections tab for you. There&rsquo;s a catch. Google&rsquo;s <a href="%U_STUDIO_STEPS%">starter guide</a> notes that this starter fires on the transcript, not on Gemini&rsquo;s notes, so whether a flow can see the slide screenshots is something to test. We haven&rsquo;t yet.</p>

<h2 id="status">What we have tested</h2>
<p>We&rsquo;ve checked the COUNTIFS summary formula in Sheets. We haven&rsquo;t checked screenshot capture itself, which was rolling out when we wrote this. Its availability depends on your Workspace edition and admin settings.</p>

<h2 id="rules">Rules of thumb</h2>
<p>A screenshot turns an anecdote into a data point, as long as it gets logged:</p>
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
    dek="Logos, quotes and case studies come with permission, and permission has an end date. A proof library in Sheets records the terms of each one and warns you before a quote goes stale.",
    desc="A Google Sheets proof library for customer logos, quotes and case studies, with permission scope and expiry dates, plus a Workspace Studio flow that warns you before a proof point expires.",
    hero=("hero-proof", "Proof library sheet with permission scope and days-left columns; one customer quote flagged as expiring in 12 days"),
    og="og-proof.png",
    tldr=[
        "Every customer logo and quote you use was approved by someone, for some use, until some date. Write all three down.",
        "Keep one row per proof point: the claim, the customer, the scope, the source of approval, the expiry, the days left and where it&rsquo;s used.",
        "A Workspace Studio flow can check the sheet weekly and post whatever is about to expire to Chat.",
        "September&rsquo;s new Studio steps (Move Drive file, Copy Drive file) can also move retired assets out of the way.",
    ],
    body="""
<p>A customer agreed to a logo on the website two years ago. Since then their champion has left, and the logo is still on the homepage, in four decks and on a printed one-pager. Nobody knows whether the permission ever covered print.</p>
<p>None of that is unusual. Proof points are borrowed, and most teams treat them as if they were owned.</p>

<h2 id="risk">Borrowed proof</h2>
<p>The fix is to treat a logo or a quote like anything else with a license: record the terms, and track the end date. It helps to know exactly what you&rsquo;re guarding against, because borrowed proof goes wrong in three ways:</p>
<ul>
<li>The permission ends, and nobody notices.</li>
<li>The scope was narrower than the use. It was approved for the website and printed on a one-pager.</li>
<li>Nobody can list the files that carry it, so a withdrawn quote stays in some of them.</li>
</ul>

<h2 id="sheet">The proof library</h2>
<p>A <i>proof library</i>, as we use the term, is one sheet with one row per proof point, and each column answers a question you&rsquo;ll eventually be asked.</p>
{fig:proof-columns|Mockup of a Proof tab with Claim, Customer, Scope, Approved by, Source, Expires, Days left and Used in columns|One row per proof point. Mockup.}
<p>The row starts with the claim, in the exact words you use, like &ldquo;Cut file transfer tickets by 60%.&rdquo;, followed by the customer and the contact who approved it. The Scope column says what the approval covers: logo, name only, quote, case study, website, print, events. A dropdown keeps those values consistent. The Source column links to the approval itself, whether that&rsquo;s an email, a signed form or a comment in a doc.</p>
<p>Then come the dates. Expires holds the date the permission ends, or a review date if it has none, and one year is a sensible default. Days left counts down to it:</p>
<pre>=IF(G2="","No date",G2-TODAY())</pre>
<p>Color it red under 30 days and amber under 90. The last column, Used in, lists every asset that carries the proof point, and it&rsquo;s the one that makes expiry cheap to handle. When a quote ends, you already know which files to open.</p>

<h2 id="flow">A warning before it expires</h2>
<p>A sheet only helps if someone looks at it, so the next step is having it look at you. Workspace Studio builds flows from starters and steps, without code, and a weekly flow with two steps is enough here:</p>
{fig:proof-flow|Workspace Studio flow: on a schedule every Monday, read rows from the Proof sheet, ask Gemini to list rows with fewer than 30 days left, notify the proof owner in Chat|A weekly check, built from a starter and three steps. Mockup.}
<ol class="steps">
<li>Starter: on a schedule, every Monday morning.</li>
<li>Step: ask Gemini, with the Proof sheet as its source, to list rows with fewer than 30 days left, with the claim, customer and Used in.</li>
<li>Step: notify the proof owner in Chat.</li>
</ol>
<p>On September 2, Google added <a href="%U_STUDIO_SEP%">four new Studio steps</a>: Move Drive file, Copy Drive file, Send a Chat reply and Reply to email. Move Drive file is the useful one here. It lets the same flow move an expired logo file from your shared assets folder to a Retired folder, so nobody drops it into a new deck.</p>
<p>There&rsquo;s one constraint to plan around. <a href="%U_STUDIO%">Google&rsquo;s getting-started guide</a> says flows fail on files in shared drives or shared folders, and on spreadsheets that use IMPORTRANGE, so keep the sheet the flow reads private to the flow owner.</p>

<h2 id="assets">Making every use findable</h2>
{fig:proof-on-asset|One-pager logo strip with five customer logos; one logo outlined in red with a note that permission expired|An expired logo, caught before the next print run.}
<p>The library tells you which files carry a proof point. The files themselves should make it easy to find. Start with logos as vectors: a customer logo pasted as a PNG goes soft in print and can&rsquo;t be recolored for a one-color strip, so <a href="%G_LOGOS%">add the logo to Google Slides as an SVG</a> and <a href="%G_RECOLOR%">recolor it</a> to match the strip.</p>
<p>Then tag each logo in its alt text title with the key of its row in the library, such as <code>proof:acme-logo</code>. A search, by hand or by script, will then find every use. Quotes need less: they keep their attribution exactly as approved, with name, title and company.</p>
<p>That closes all three gaps from the start. Days left and the weekly flow catch an ending permission. The Scope column stops a web-only quote reaching print. And Used in, together with the alt text tag, lists every file that carries it.</p>

<h2 id="status">What we have tested</h2>
<p>We&rsquo;ve checked the Days left formula in Sheets. We haven&rsquo;t built the Studio flow above. Its starter and step names follow Google&rsquo;s help pages, and your Studio may label them slightly differently.</p>

<h2 id="rules">Rules of thumb</h2>
<p>A proof point is only as safe as the terms you wrote down for it:</p>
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
    dek="Skills are replacing Gems as the way to give Gemini standing instructions. That makes them the natural home for your copy rules: written once, and called with @ in Docs, Slides and Gmail.",
    desc="Package product marketing copy rules (headline recipes, proof lines, battlecard rewrites) as reusable Gemini skills in Google Workspace, invoked with @ in Docs and Slides. What changes for Gems and Workspace Studio.",
    hero=("hero-skills", "Google Docs with the Gemini side panel open and the Headline recipe skill invoked with @, returning three headline options with character counts"),
    og="og-skills.png",
    tldr=[
        "Copy rules work when they sit where the writing happens, and <b>skills</b> put them one @ away in Docs, Slides and Gmail.",
        "Skills are reusable instructions for Gemini across the Gemini app and Workspace apps. Google first said Workspace rollout would begin October 5. It began November 9.",
        "A copy recipe makes an ideal skill, because it already has a fixed structure, length limits, banned words and a reference file.",
        "You call a skill with @ in the Gemini side panel, and Gemini can also pick one when it fits the prompt.",
        "Gems are being phased out, so Studio flows with an Ask a Gem step will stop working and need rebuilding with skills.",
    ],
    body="""
<p>Every brand has copy rules. Most of them live in a document that writers open once, during onboarding, and then work from memory. A rule that isn&rsquo;t in front of you when you write is really a suggestion.</p>
<p>Skills change where the rules live.</p>

<h2 id="what">What a skill is</h2>
<p>On September 30, Google <a href="%U_SKILLS%">introduced skills in the Gemini app and Workspace</a>, with Workspace rollout from October 5. A <i>skill</i> is a named set of instructions, optionally with reference files, that Gemini applies when you call it. Google&rsquo;s <a href="%U_SKILLS_T%">transition guide</a> adds the detail that matters for Workspace: skills work in the Gemini app and in Workspace apps, Gems can&rsquo;t be used in Workspace apps, and skills will replace Gems.</p>
<p>For product marketing, that&rsquo;s the missing piece. Copy rules stop living in a doc people forget to open, and start living where the writing happens.</p>

<h2 id="recipe">A recipe is already a skill</h2>
<p>A messaging recipe says how a particular kind of line is built: what it starts with, how long it is, and what it never says. That&rsquo;s exactly the shape of a skill, so the translation is almost mechanical.</p>
{fig:skills-recipe-anatomy|Card showing the anatomy of a skill: name, when to use, numbered instructions, banned words and a reference file|Anatomy of a copy skill.}
<p>Here is one for headlines:</p>
<pre>%SKILL%</pre>
<p>Notice that it does one job. A headline skill, a proof line skill and a battlecard rewrite skill will each beat a single &ldquo;brand voice&rdquo; skill that tries to do all three, for the same reason a short brief beats a long one: there&rsquo;s less to get wrong.</p>
{fig:skills-three|Three skill cards: Headline recipe, Proof line, Battlecard rewrite, each with its job and the apps it is used in|Three skills, one job each.}

<h2 id="use">Using a skill</h2>
<ol class="steps">
<li>Open the Gemini side panel in Docs, Slides, Gmail, Chat or Drive.</li>
<li>Type <b>@</b> and the skill&rsquo;s name, then the fact or draft you want worked on.</li>
<li>Gemini applies the skill&rsquo;s instructions and any reference files.</li>
<li>Check the output against the fact. A skill sets the rules; it doesn&rsquo;t check the claim.</li>
</ol>
<p>Gemini can also recognize when a skill applies and use it without the @. That&rsquo;s convenient for writers, and it&rsquo;s also the reason to make each skill&rsquo;s &ldquo;when to use&rdquo; line precise. If skills don&rsquo;t appear at all, they may not be switched on yet. Admins do that in the Admin console, under Workspace Studio.</p>

<h2 id="wrong">How skills go wrong</h2>
<p>Skills fail in three predictable ways, and each has a simple fix. The first is a skill that does too much: one &ldquo;brand voice&rdquo; skill for headlines, proof lines and battlecards ends up following none of them well, so give each skill one job. The second is a vague &ldquo;when to use&rdquo;. Because Gemini picks skills on its own, a loose description gets applied where it shouldn&rsquo;t, so name the exact kind of line. The third is trusting the output. A skill sets the rules but doesn&rsquo;t check that the claim is true, so compare every line with the fact it came from.</p>

<h2 id="gems">What happens to Gems</h2>
{fig:skills-migration|Timeline: Sept 30 skills announced, Oct 5 Workspace rollout begins, Oct 13 Gemini app rollout, Gems phased out over the following months, Ask a Gem steps stop working|The transition, from Google&rsquo;s timeline.}
<p>If you already use Gems, three things in the transition guide matter. Gems in the Gemini app will be migrated to draft skills automatically. Workspace Studio flows with an <b>Ask a Gem</b> step will stop working, so those steps need rebuilding with skills or other actions. And skills don&rsquo;t sync between the Gemini app and Workspace apps, which means a skill you want in both has to be created in both.</p>

<h2 id="strategy">Strategy first</h2>
<p>A skill makes rules repeatable. It doesn&rsquo;t decide what you stand for. If the rules aren&rsquo;t settled, settle them first: positioning, audience, and the one thing you lead with. If you want an outside primer on brand strategy before you write recipes, <a href="%FUTUR%">The Futur</a> has a deep library on it.</p>
<p>Then write the recipes from your real best lines rather than from first principles. Take three headlines you would ship today and describe what they have in common. That description is the skill.</p>
<p>Two related builds: if your proof points feed these skills, keep their permissions current with a <a href="%S_PROOF%">proof library in Sheets</a>, and if you train reps on the result, <a href="%S_QUIZ%">a Forms quiz</a> checks that the message stuck.</p>

<h2 id="status">What we have tested</h2>
<p>We haven&rsquo;t tried skills in Workspace yet. They hadn&rsquo;t reached our account when we wrote this.</p>
<p><i>Update, Oct 2026:</i> Google later said the skills rollout in Workspace was running slightly behind its original schedule. Check the <a href="%U_SKILLS%">announcement</a> for current dates.</p>
<p><i>Update, Nov 2026:</i> skills in Workspace began rolling out on November 9. On November 16, Google added <a href="%U_SKILLS_SHARE%">sharing for skills in the Gemini app</a>, with View or Edit permissions, and files from Drive, Gemini Notebook and Google Photos inside a skill. A recipe skill can now carry the brand style sheet itself. If a skill includes Drive files, share those files too.</p>

<h2 id="rules">Rules of thumb</h2>
<p>A skill is a recipe Gemini can follow. Write it the way you&rsquo;d brief a careful new writer:</p>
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
    dek="Studio flows fail on shared drives, shared folders and IMPORTRANGE, and messaging sheets are shared by definition. The way around it is two sheets: a shared one for people, and a private one for the flow.",
    desc="Google Workspace Studio flows fail on shared drives, shared folders and IMPORTRANGE. A two-sheet pattern for product marketing: a shared messaging sheet mirrored to a private sheet that a Studio flow watches, summarizing changes into Google Chat.",
    hero=("hero-studio", "Workspace Studio flow: when a sheet changes, ask Gemini to summarize the changed messaging lines, notify the launch space in Chat"),
    og="og-studio.png",
    tldr=[
        "Messaging sheets are shared by definition, and Studio flows fail on shared files, so point the flow at a private mirror instead.",
        "Google&rsquo;s Studio guide says flows fail on Shared Drives, shared folders and sheets with IMPORTRANGE, and files must be private to you.",
        "Keep the team&rsquo;s messaging sheet shared, and mirror it to a <b>private sheet</b> the flow owner owns, with a short script.",
        "The flow watches the private sheet, asks Gemini what changed and which assets it touches, and posts to Chat.",
        "October&rsquo;s nested conditionals let one flow route headline changes and proof changes to different people.",
    ],
    body="""
<p>Here&rsquo;s the flow every product marketing team wants. When the messaging sheet changes, tell the team what changed and which assets need updating. Workspace Studio has a starter for &ldquo;when a sheet changes&rdquo;, and steps to ask Gemini and notify a Chat space. On paper it&rsquo;s a five-minute build.</p>

<h2 id="wall">Why it fails</h2>
<p>In practice it fails on the first file. <a href="%U_STUDIO%">Google&rsquo;s getting-started guide</a> lists the restrictions: flows fail if you use Shared Drives, shared folders or spreadsheets with the IMPORTRANGE function, and files must be private to you.</p>
<p>That rules out the one file the flow was meant to watch. A messaging sheet exists so a team can work on it together, and a messaging sheet that only one person can see isn&rsquo;t really a messaging sheet.</p>

<h2 id="pattern">Two sheets</h2>
<p>The way around it is to give people and the flow different files. The team keeps the shared sheet, and the flow watches a private copy that a short script keeps up to date.</p>
{fig:studio-two-zones|Diagram: a shared messaging sheet edited by the team, a script copying it every 15 minutes into a private sheet owned by the flow owner, and a Studio flow watching the private sheet|People edit the shared sheet. The flow only ever touches the private copy.}
<p>The shared sheet is where the team writes and approves lines, and it stays in your shared drive or folder. The private sheet is owned by the flow owner, shared with nobody, and kept in My Drive, and it holds a copy of the Messages tab. Between them sits the <i>mirror script</i>, which runs from the shared sheet and writes values into the private one. It writes values only, with no IMPORTRANGE, because IMPORTRANGE is one of the things the flow can&rsquo;t handle.</p>
<p>In the shared sheet, open <b>Extensions &rsaquo; Apps Script</b> and paste:</p>
<pre>%MIRROR%</pre>
<p>Run <code>installMirror</code> once, as the flow owner. The script runs with that person&rsquo;s access, which is what allows it to write to their private sheet.</p>

<h2 id="flow">The flow</h2>
<p>With the private sheet in place, the flow itself is the five-minute build it was supposed to be:</p>
<ol class="steps">
<li>Starter: when a sheet changes. Pick the private sheet and, if you like, only the Approved line column.</li>
<li>Step: ask Gemini. &ldquo;List the messaging rows that changed. For each, give the key, the old and new line, and the assets in its Used in column.&rdquo;</li>
<li>Step: notify the launch space in Chat with Gemini&rsquo;s answer.</li>
</ol>
{fig:studio-chat-message|Google Chat message from a flow: three approved lines changed, with keys, new wording and the assets each one appears in|What the launch space sees. Mockup.}
<p>On October 9, Google added <a href="%U_STUDIO_OCT%">nested conditionals and new search steps</a> to Studio, which lets one flow route changes to the right person. Use a condition on row type: headline and positioning changes go to the PMM lead, and proof changes go to whoever owns the <a href="%S_PROOF%">proof library</a>.</p>

<h2 id="limits">Limits to plan for</h2>
<p>The workaround has costs, and it&rsquo;s better to know them up front. The first is delay. A 15-minute mirror plus the flow&rsquo;s own timing is fine for messaging and wrong for anything urgent. The script does only write when the Messages tab has actually changed, though, so the flow doesn&rsquo;t fire every 15 minutes regardless.</p>
<p>The second is ownership. The private sheet and the flow both belong to one person, so write down who that is, and what happens when they leave. Studio also has per-user usage limits that depend on your plan. And if an older flow uses an Ask a Gem step, it will stop working as Gems are phased out. See <a href="%S_SKILLS%">turning your messaging recipes into Gemini skills</a> for what replaces it.</p>
<p>For the meeting side of the same idea, see <a href="%S_MEET%">logging objections per slide from Meet notes</a>.</p>
<p><i>Update, Dec 2026:</i> since December 14, any action step in a Studio flow can <a href="https://workspaceupdates.googleblog.com/2026/12/more-control-over-workspace-studio-flows-with-per-step-approvals-custom-Gmail-label-triggers-and-webhook-headers.html">require your approval</a>. Turn on <b>My approval required</b> in the step&rsquo;s settings and the flow pauses there each time until you respond, on the Studio Approvals page or in Chat if notifications are on. On this flow it belongs on the Chat step, so nobody announces a changed line before you&rsquo;ve read Gemini&rsquo;s summary.</p>

<h2 id="status">What we have tested</h2>
<p>We haven&rsquo;t run the mirror script and the flow together. The script is written against the Apps Script reference. Test on copies.</p>

<h2 id="rules">Rules of thumb</h2>
<p>The restriction is about files, so the fix is about files:</p>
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
    dek="Sheets keeps adding chart types, and none of them look like your brand once they're in a deck. Drawing the chart as shapes instead means every bar takes your colors and type.",
    desc="Make charts in Google Slides match your brand: when to link a Sheets chart, and when to draw it as native shapes and text boxes, by script for bars or with SVG to Slides for lines, areas and donuts.",
    hero=("hero-charts", "Slide with a bar chart built from native shapes in brand colors, one bar selected with the fill color picker open"),
    og="og-charts.png",
    tldr=[
        "A linked Sheets chart is the one thing on a branded slide that isn&rsquo;t yours, so for final numbers, draw the chart as native shapes.",
        "Sheets added box and whisker, combo and multi-series scatter charts this year, and linked into Slides they still carry Sheets&rsquo; look.",
        "Linked charts are right when numbers change weekly. For launch decks and printed collateral, draw the chart as <b>native shapes</b>.",
        "A bar chart needs only rectangles and text boxes, so a short Apps Script can draw one on the current slide.",
        "Curves (lines, areas, donuts) come in as SVG with SVG to Slides, while the labels stay as live text boxes.",
    ],
    body="""
<p>A chart on a slide should make one point. A linked Sheets chart makes two: the point, and that it came from somewhere else.</p>

<h2 id="look">More chart types, same look</h2>
<p>Sheets has had a busy year for charts: <a href="%U_COMBO%">combo charts</a> and <a href="%U_SCATTER%">scatter charts with multiple x-series</a> in July, and <a href="%U_BOX%">native box and whisker charts</a> rolling out in October. All of them are useful for analysis.</p>
<p>Paste one into Slides, though, and it still looks like Sheets, which causes three problems on a customer slide. The fonts aren&rsquo;t yours. The colors ignore your palette. And nothing about it can be changed from Slides: you restyle it in Sheets, within what the chart editor offers, or not at all. In a sales deck built on your own type and palette, a default chart is the one thing on the slide that isn&rsquo;t yours. (For why default type reads as default, <a href="%LINUS%">Linus Boman&rsquo;s video essays on typography</a> are a good watch.)</p>
{fig:chart-default-vs-brand|Two versions of the same chart on a slide: a default linked Sheets chart, and the same data drawn as native shapes in brand colors and type|Same data. Left: linked chart. Right: native shapes.}

<h2 id="when">Link or draw</h2>
<p>That doesn&rsquo;t make linked charts wrong. It makes them right for a different job, and the choice comes down to whether the numbers will change and who will see them:</p>
<table class="t"><tr><th>Use a linked chart when</th><th>Draw native shapes when</th></tr>
<tr><td>The numbers change weekly and someone clicks Update</td><td>The numbers are final for this launch or print run</td></tr>
<tr><td>It&rsquo;s an internal review deck</td><td>It&rsquo;s a customer-facing deck or one-pager</td></tr>
<tr><td>Accuracy matters more than look</td><td>It must match your type, colors and spacing</td></tr></table>
<p>Linked charts update from <b>Tools &rsaquo; Linked objects</b>, and <a href="%U_LINKED%">Google&rsquo;s help page</a> covers how. Everything below is about the right-hand column.</p>

<h2 id="bars">Bars, by script</h2>
<p>A bar chart is only rectangles and labels, and Slides draws both natively. That means a script can build one on the current slide from a range in Sheets, and the result is ordinary Slides objects: every bar a shape you can recolor, and every label text in your font.</p>
<pre>%BARS%</pre>
<p>The script reads a two-column range of labels and values, scales every bar against the largest value, and draws one rectangle and two text boxes per row: the label to the left of the bar, aligned to it, and the value just after its end. To use it, open your deck, go to <b>Extensions &rsaquo; Apps Script</b>, paste the code, set the sheet ID and range, select a slide and run <code>drawBars</code>. Change <code>BAR</code>, <code>INK</code> and <code>FONT</code> to your brand values. The <a href="%U_SLIDESAPP%">SlidesApp reference</a> covers each call.</p>

<h2 id="curves">Curves, as SVG</h2>
<p>Bars are the easy case. Lines, areas and donuts need curves, and curves need custom geometry, which a script can&rsquo;t add to an existing deck. So draw them as SVG instead, in any tool that exports SVG, and bring them in with SVG to Slides.</p>
{fig:chart-pipeline|Pipeline: Sheets data, a chart tool that exports SVG in brand colors, SVG to Slides, native shapes plus text box labels on the slide|Data to SVG to native shapes.}
<ol class="steps">
<li>Style the chart in brand colors before export. Flat fills, no gradients or shadows.</li>
<li>Export as SVG.</li>
<li>Drag the file onto your Slides tab with SVG to Slides and press Cmd/Ctrl+V. Every path lands as a native shape. See <a href="%G_INSERT%">how to insert an SVG into Google Slides</a>.</li>
<li>Add labels as Slides text boxes, in your type styles. SVG text is not converted, and live labels are easier to edit and translate anyway.</li>
</ol>
<p>Native shapes also stay sharp at any size, which matters when the same chart goes on a printed one-pager. The <a href="%G_VS%">SVG vs PNG comparison</a> shows the difference.</p>

<h2 id="highlight">One bar in color</h2>
{fig:chart-recolor|A native-shape bar chart with one bar selected and recolored with the fill color picker to highlight it|Click a bar, pick a color. It&rsquo;s a shape.}
<p>The best reason to draw charts as shapes is that you can make the point of the chart obvious. Gray every bar, then recolor the one that matters. <a href="%G_RECOLOR%">Recoloring a shape in Google Slides</a> is one click in the fill picker. And if the brand color changes later, the SVG to Slides extension can <a href="/guides/replace-color-google-slides">replace one color across every slide</a> in one step.</p>
<p>That handles all three problems from the start. The labels are your text boxes, the colors are fills you set, and every mark is a shape you can edit on the slide.</p>

<h2 id="status">What we have tested</h2>
<p>SVG to Slides converts rects, circles and paths, which is all a flat chart SVG contains. Text and gradients are the parts to check after import. We haven&rsquo;t run the <code>drawBars</code> script. It&rsquo;s written against the SlidesApp reference, so run it on a copy.</p>
<p>If localized decks carry these charts, give the labels budgets too: see <a href="%S_LOC%">localizing a one-pager without breaking the layout</a>.</p>

<h2 id="rules">Rules of thumb</h2>
<p>Whether a chart is linked or drawn, it should look like it belongs on the slide:</p>
<ul>
<li><b>Link charts whose numbers change.</b> Draw the ones that are final.</li>
<li><b>Gray the context, color the point.</b> One highlighted mark per chart.</li>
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
    dek="AI-filled competitive research was unusable because nobody could check it. As of this week, Fill with Gemini attaches a web source to each cell, which makes it possible to build a matrix you can audit.",
    desc="Build a competitive analysis matrix in Google Sheets with Fill with Gemini's new cell-level web citations: one row per claim, a checked-on date, a staleness flag, and only cited, verified cells on the battlecard.",
    hero=("hero-matrix", "Google Sheets competitor matrix with a cell selected and a popover listing the web sources Gemini used for that value"),
    og="og-matrix.png",
    tldr=[
        "An AI-filled matrix is only usable if every cell can be checked. Since October 28, values generated with Fill with Gemini carry <b>web citations per cell</b> in Sheets on the web.",
        "Lay the matrix out long, with one row per competitor and claim, so it sorts, filters and cites cleanly.",
        "Add a Checked on date and a staleness flag, because a citation tells you where to look, not that the claim is true.",
        "Only cited cells that a person has opened and confirmed reach the battlecard.",
    ],
    body="""
<p>A blank cell in a competitor matrix is honest: nobody knows yet. An AI-filled &ldquo;Yes&rdquo; with no source is worse, because it looks like knowledge, and sooner or later someone repeats it on a call.</p>

<h2 id="what">An uncited answer</h2>
<p>Competitive matrices go stale fast and are tedious to fill, which is exactly why AI filling them was so tempting. The trouble is how they mislead. A value can be wrong with nobody able to check it. It can come from a reseller or a forum instead of the vendor. Or it can have been right a year ago, before the pricing page changed.</p>
<p>On October 28, Google announced that <a href="%U_CITE%">Fill with Gemini now provides cell-level citations for web sources</a>. Each generated value gets its sources attached, and you can open them per cell in Sheets on the web. The same update lets one request cover far more cells, up to 3,000 according to coverage of the announcement.</p>
<p>Citations don&rsquo;t make the values right. What they do is turn the AI-filled matrix from a liability into a first draft you can audit, and the rest of this post is about building the matrix so the audit actually happens.</p>

<h2 id="layout">Long, not wide</h2>
<p>The classic matrix has competitors across the top and features down the side. It reads well and maintains badly, because there&rsquo;s nowhere to put the source, the date or the status of each answer. So lay it out long instead, with one row per competitor and claim.</p>
{fig:matrix-layout|Mockup of a long-format competitor matrix: Competitor, Capability, Value, Evidence, Source, Checked on, Status columns, with one stale row flagged|One row per competitor and claim. Mockup.}
<p>Each row names a competitor and a capability, like &ldquo;Acme&rdquo; and &ldquo;SSO on all plans&rdquo;, and gives a value of Yes, No, Partial or Unclear. Next to the value sit the evidence, a short phrase from the source, and the source itself, as the URL you confirmed, pasted in by hand during review. The last two columns, Checked on and Status, record who confirmed the row and when.</p>
<p>Long format sorts by competitor and filters by capability, and whenever a slide needs the classic grid, it pivots back into the wide view.</p>

<h2 id="fill">Filling it</h2>
<p>To fill the matrix, select the empty Value cells and use Fill with Gemini, or write the <a href="%U_AI_FN%">AI function</a> directly:</p>
<pre>=AI("Using the vendor's public pricing or documentation pages, does "&amp;A2&amp;" offer "&amp;B2&amp;"? Answer Yes, No, Partial or Unclear, then a short phrase of evidence.")</pre>
<p>Before you trust the rest, open the citations on a few cells. You&rsquo;re checking two things: that the source is the vendor&rsquo;s own page rather than a reseller or a forum, and that it actually says what the cell says.</p>

<h2 id="stale">Staleness, made visible</h2>
<p>A checked value doesn&rsquo;t stay checked. Pricing pages change, so the Status column works it out from the Checked on date:</p>
<pre>=IF(F2="","Not checked",IF(TODAY()-F2&gt;90,"Recheck","OK"))</pre>
<p>Not checked means an AI value whose source nobody has opened, and those rows never leave the sheet. Recheck means a row confirmed more than 90 days ago. Unclear values aren&rsquo;t failures. They&rsquo;re research tasks, so assign them to someone.</p>
<p>That handles all three ways a matrix misleads. Not checked holds back a value nobody has verified, the citation review catches a weak source, and Recheck catches an old one.</p>

<h2 id="card">From matrix to battlecard</h2>
{fig:matrix-to-battlecard|Matrix rows marked OK feeding a battlecard; each claim on the card has a numbered footnote that matches a source URL|Only confirmed rows reach the card, each with its footnote.}
<p>The battlecard is the matrix, filtered. Filter to Status = OK for one competitor, and those rows, and only those, go on the card, each with a numbered footnote to its source. That way a rep can open the source in front of a prospect, which is the whole point. Put the competitor&rsquo;s logo on the card as a vector so it prints cleanly: here is <a href="%G_LOGOS%">how to add a logo to Google Slides</a>.</p>
<p><i>Update, Dec 2026:</i> Sheets&rsquo; <b>Filter by values</b> menu now has an <a href="https://workspaceupdates.googleblog.com/2026/12/filter-data-to-single-value-in-one-click-in-Google-Sheets.html">Only button</a>. Hover over a competitor and click <b>Only</b> to show just that one, without unchecking the rest. Stepping through competitors for their battlecards is now one click each. It&rsquo;s on Sheets on the web, rolling out from December 14.</p>
<p>Customer proof on the same card has its own expiry dates, which belong in a <a href="%S_PROOF%">proof library</a>. And charts that compare you with the competitor should match your brand, so <a href="%S_CHARTS%">draw them as native shapes</a>.</p>

<h2 id="status">What we have tested</h2>
<p>We&rsquo;ve checked the staleness formula in Sheets. We haven&rsquo;t checked cell-level citations, which were rolling out when we wrote this. We also don&rsquo;t know yet whether a script can read the citations, which is why the Source column is filled by hand.</p>

<h2 id="rules">Rules of thumb</h2>
<p>A citation is where checking starts, not where it ends:</p>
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
    dek="Gemini can now edit an entire presentation from one prompt, and it tells you what it changed. To check that list object by object, take a snapshot before the edit and diff it against one taken after.",
    desc="Gemini in Google Slides can now edit a whole deck from one prompt. An Apps Script that snapshots every object (text, font, size, position, alt text tag) before and after, and diffs the two in Google Sheets.",
    hero=("hero-audit", "Two snapshots of the same deck side by side with a diff sheet listing changed text, a changed font and a moved text box"),
    og="og-audit.png",
    tldr=[
        "A change list written by the thing that made the changes is a summary, not an audit. For approved copy, diff the deck object by object.",
        "Since October 30, Gemini in Slides can <b>edit multiple slides or a whole deck</b> from one prompt, and it lists what it changed.",
        "For collateral with approved copy, check that list against the deck: text, fonts, sizes, positions, new and deleted objects, and alt text tags.",
        "A short Apps Script snapshots every object to a sheet. Snapshot, run the prompt, snapshot again, then diff.",
        "Anything in the diff you didn&rsquo;t ask for gets undone.",
    ],
    body="""
<p>When a tool edits forty slides and then tells you what it did, the list you get is a summary written by the tool. Usually it&rsquo;s right. On a deck with approved wording and a print layout, &ldquo;usually&rdquo; isn&rsquo;t the standard.</p>

<h2 id="what">One prompt, many slides</h2>
<p>On October 30, Google announced that <a href="%U_WHOLE%">Gemini in Google Slides can edit multiple slides or an entire presentation at once</a>. You can refresh fonts, backgrounds and color schemes across a deck, restyle it to match another file, or condense and expand slides. Gemini decides which slides need to change, and lists the changes in the side panel.</p>
<p>For a pitch draft, that list is plenty. A solution brief is different. Its wording was approved line by line, its boxes carry slot tags that scripts depend on, and it goes to print. There you need to know exactly which objects moved and which words changed, and the only way to know is to record the deck before the edit and compare it with the deck after.</p>

<h2 id="loop">Snapshot, edit, snapshot, diff</h2>
{fig:audit-flow|Four steps: snapshot the deck to a sheet, run the Gemini prompt, snapshot again, diff the two snapshots|Snapshot, edit, snapshot, diff.}
<p>The method is four steps, and only one of them involves Gemini:</p>
<ol class="steps">
<li>Snapshot: record every object on every slide.</li>
<li>Edit: run your prompt in the Gemini side panel.</li>
<li>Snapshot again.</li>
<li>Diff: list every object whose text, font, size or position changed, and every object added or deleted.</li>
</ol>

<h2 id="script">The script</h2>
<p>A <i>snapshot</i>, here, is one row per object in a sheet: its slide, object ID, type, alt text tag, position and size, and, for shapes with text, the font, size and text. A <i>diff</i> compares the last two snapshots, matching objects by their ID. To set it up, make a sheet with a tab called <b>Audit</b> and paste the deck URL into B1. Then open <b>Extensions &rsaquo; Apps Script</b>, paste this, save and reload:</p>
<pre>%AUDIT%</pre>
<p>An <b>Audit</b> menu appears in the sheet. Each snapshot gets its own tab, and <b>Diff last two snapshots</b> writes the comparison to a Diff tab: one row per changed field, plus a row for every object that was deleted or is new.</p>
{fig:audit-diff-sheet|Mockup of a Diff tab listing a changed text line, a font change, a moved text box and a new object, with slide numbers and alt text tags|A Diff tab after a restyle prompt. Mockup.}

<h2 id="read">Reading the diff</h2>
<p>Each kind of change in the diff tells you something different. Changed text is where to start, because paraphrase is the most common drift, so compare every changed line with your approved copy. Font and size changes depend on the prompt: a restyle prompt should change them, and a copy prompt shouldn&rsquo;t. Changes to left, top, width or height mean a box moved, which causes layout shift, so look at the page.</p>
<p>New and deleted objects need the most care. A deleted object loses its object ID and its alt text tag, so if your scripts find boxes by tag, the replacement has to be re-tagged. And the Tag column is the alt text title itself. If you tag boxes like <code>slot:headline</code>, the diff tells you which slot changed.</p>
<p>The snapshot has two limits worth knowing. It reads top-level objects only, so the shapes inside a group appear as one group. And it records the style of the text as a whole, shown as &ldquo;mixed&rdquo; when a box has more than one font or size.</p>

<h2 id="fix">Undoing what you didn&rsquo;t ask for</h2>
<p>When the diff shows a change you didn&rsquo;t want, the fix is ordinary. Gemini&rsquo;s edits behave like your own, so undo and version history both apply. Undo straight away, or restore the version from before the prompt and rerun it with a tighter instruction. &ldquo;Do not change any text&rdquo; and &ldquo;do not move or resize any object&rdquo; are both worth stating outright.</p>
<p>If your decks are localized, run the diff on every language version, because a font change that fits English may break German. See <a href="%S_LOC%">localizing a one-pager without breaking the layout</a>. And if a skill drives the prompt, the diff is how you test the skill: see <a href="%S_SKILLS%">Gemini skills for messaging recipes</a>.</p>

<h2 id="status">What we have tested</h2>
<p>We haven&rsquo;t run the script against a Gemini edit, because whole-deck editing hadn&rsquo;t reached our account when we wrote this. Google said rollout could take longer than 15 days. The script is written against the <a href="%U_SLIDESAPP%">SlidesApp reference</a>, so run it on copies.</p>
<p><i>Update, Nov 2026:</i> part 1 of our collateral series puts this to work: <a href="%P1%">update Google Slides collateral from one messaging sheet with Gemini</a>.</p>
<p><i>Update, Dec 2026:</i> on December 18, Google began moving Gemini in Slides, including generating and editing whole presentations, to a new model, <a href="https://workspaceupdates.googleblog.com/2026/12/introducing-gemini-helium-in-google-workspace.html">Gemini Helium</a>. It&rsquo;s an extended rollout that may take longer than 15 days. A new model is a good reason to rerun this diff on a copy before you trust prompts that behaved under the old one.</p>

<h2 id="rules">Rules of thumb</h2>
<p>Gemini&rsquo;s change list tells you what to look at. The diff tells you what happened:</p>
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
    dek="Every release breaks the screenshots in your decks. Simplified product UI built from native shapes and live text, and kept in one library deck, turns a renamed button into a find and replace.",
    desc="Replace product screenshots in Google Slides decks and one-pagers with simplified UI mockups made of native shapes and live text: built in Figma, brought in as SVG with SVG to Slides, kept in a searchable library deck.",
    hero=("hero-ui", "Google Slides with a simplified product UI mockup built from native shapes; one button is selected and its label is a live text box"),
    og="og-ui.png",
    tldr=[
        "Screenshots go stale every release, blur in print, and can&rsquo;t be searched, recolored or translated.",
        "A <b>simplified UI mockup</b> shows the one thing the slide is about, in your brand colors, at any size.",
        "Build components in Figma, export SVG, and drop them into Slides with SVG to Slides. Shapes land native, and labels go in as Slides text boxes.",
        "Keep every component in one <b>library deck</b> with a searchable label, so anyone can copy the current version.",
    ],
    body="""
<p>A product screenshot is a picture of one build of your product, on one screen, at one size. It starts going stale the day it&rsquo;s taken.</p>

<h2 id="stale">Why screenshots rot</h2>
<p>Consider what happens to a screenshot over a few months. The next release renames a button, and now it&rsquo;s wrong. Printed on a one-pager, it&rsquo;s soft. Dropped into a German deck, the UI is still in English. And when it finally needs replacing, nobody can find the twelve decks that use it.</p>
{fig:ui-screenshot-vs-native|Side by side: a product screenshot pasted as an image, blurry and showing an old Export label, and the same screen as a native mockup with crisp shapes and a live Share label|Left: a screenshot. Right: the same screen as native shapes and text.}
<p>A simplified mockup fixes most of that. It shows only what the slide is about, built from shapes and live text, so it scales cleanly, takes your colors and translates like any text box, and a find and replace updates every label.</p>

<h2 id="simplify">Simplify first</h2>
<p>The word that matters there is &ldquo;simplified&rdquo;. A mockup is a diagram of the product, not a copy of it, so for each slide, decide the one thing the viewer should see, and draw only that.</p>
<p>Keep the layout, the element being talked about, and the labels that explain it. Drop the real data, the menus nobody looks at, avatars, timestamps and scroll bars. Gray everything except the element the slide is about, and color that one. As a rough guide, aim for eight to twenty elements per mockup. Beyond that, it&rsquo;s turning back into a screenshot.</p>

<h2 id="build">Build in Figma, bring in as SVG</h2>
<p>The components themselves are built once, in a design tool, and converted:</p>
<ol class="steps">
<li>Draw the components in Figma: button, input, toggle, card, nav bar, table row. Use flat fills and strokes, with no shadows, blurs or gradients.</li>
<li>Keep text out of the SVG, or delete it after export. Labels go in as Slides text boxes so they stay editable.</li>
<li>Export each component as SVG. Figma&rsquo;s <a href="%U_FIGMA_SVG%">export settings</a> cover the options.</li>
<li>Drop it into Slides with SVG to Slides: drag the file onto your Slides tab, click where it goes, and press Cmd/Ctrl+V. Every path becomes a native shape. Step by step: <a href="%G_INSERT%">how to insert an SVG into Google Slides</a>.</li>
<li>Add the labels as text boxes in your type styles, on top of the shapes, and group them.</li>
</ol>
<p>The reason for keeping everything flat is what converts. SVG to Slides converts paths, shapes, fills and strokes. Filters, clip paths, patterns and gradient transforms don&rsquo;t, as <a href="%G_SUPPORT%">what Google Slides supports from SVG</a> explains in detail.</p>

<h2 id="library">One library deck</h2>
<p>Mockups only stay current if there&rsquo;s one place to copy them from. Put every component on its own slide in a single deck, the UI library, and under each one add a small text label in white or light gray with its name, like <code>ui:button-primary</code>. Nobody sees the label in use, but <b>Ctrl+F</b> finds it.</p>
{fig:ui-library-deck|A library deck in Google Slides: filmstrip of UI components, one slide showing a primary button with its search label ui:button-primary highlighted|The UI library. Each slide holds one component and a searchable label. Mockup.}
<p>The library works because of two habits. When the product changes, update the component in the library and note the date on its slide. And when you need a component, copy it from the library, never from an old deck. The same deck can hold your icons too. Convert an open-license set once, one icon per slide, each with its label, and you&rsquo;ve answered &ldquo;where do I get <a href="%G_LOGOS%">icons for Google Slides</a>?&rdquo; for the whole team.</p>

<h2 id="rename">A renamed button</h2>
{fig:ui-rename-flow|Find and replace dialog in Google Slides replacing Export with Share across all slides, and three mockups updated|One rename, every mockup in the deck. Mockup.}
<p>This is where native mockups pay for themselves. Labels are live text, so <b>Edit &rsaquo; Find and replace</b> updates every mockup in a deck at once. Colors are fills, so a rebrand is a recolor: <a href="%G_RECOLOR%">change the color of any shape or icon in Google Slides</a> with the fill picker, or, to swap one brand color for another in every mockup at once, <a href="/guides/replace-color-google-slides">replace a color throughout the deck</a>. And because a mockup is native shapes, the same one works in Docs and Drawings.</p>
<p>That covers three of the four problems: a rename is a find and replace, the shapes stay sharp in print, and the labels translate like any text box. Finding every deck that uses a component is still manual. Tag mockups in their alt text, as in <a href="%P1%">part 1</a>, and a script can find and replace them.</p>
<p>None of this is a new idea. Logo designers build marks as vectors so one file works at every size, and if you want to see that discipline up close, <a href="%WILL%">Will Paterson&rsquo;s logo design channel</a> walks through it. Product visuals deserve the same treatment: one source, every size, no blur. That&rsquo;s the <a href="%G_VS%">SVG vs PNG</a> argument in practice.</p>

<h2 id="series">Where this fits</h2>
<p>This is the visual side of the collateral system in <a href="%P1%">part 1</a> and <a href="%P2%">part 2</a>: copy comes from the messaging sheet, and visuals come from the library. Charts follow the same rule, so <a href="%S_CHARTS%">draw them as native shapes</a>. And after any Gemini restyle, <a href="%S_AUDIT%">diff the deck</a> to check the mockups weren&rsquo;t touched.</p>

<h2 id="status">What we have tested</h2>
<p>We converted a 16-element UI mockup SVG to 12 native shapes and 2 text boxes with the SVG to Slides converter and our placement script, and the shapes recolor with the fill picker. One note: the Chrome extension doesn&rsquo;t convert SVG text, so add labels as text boxes, as above.</p>

<h2 id="rules">Rules of thumb</h2>
<p>A mockup stays current when it&rsquo;s simple, native and copied from one place:</p>
<ul>
<li><b>Draw the one thing the slide is about.</b> Gray the rest.</li>
<li><b>Keep labels as text boxes.</b> They rename, recolor and translate.</li>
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
    dek="Sheets can now publish a canvas to its own link, with its own audience. That lets the research sheet stay with the three people who maintain it, while the whole company gets a read-only view of what they've confirmed.",
    desc="Publish a Google Sheets canvas to a standalone, read-only link with its own audience: share a competitor matrix with the whole company while the source spreadsheet stays with the research team.",
    hero=("hero-canvas", "A published Sheets canvas showing a competitor matrix as cards, marked view only for anyone at the company"),
    og="og-canvas.png",
    tldr=[
        "Most of a competitor matrix is working notes. Publish the confirmed view and keep the sheet with the researchers.",
        "Since November 11, an editor can publish a Sheets canvas to a <b>standalone link</b>, separate from the spreadsheet URL, with <b>its own audience</b>. Scheduled Release domains start December 2.",
        "Viewers get read-only access to the canvas and never see the source spreadsheet.",
        "You choose <b>automatic republishing</b> for a live view, or a <b>static view</b> of the data as it is now.",
        "Build the canvas from confirmed rows only. The published view is for reading, and the sheet is still where claims get checked.",
    ],
    body="""
<p>A competitor matrix has two audiences, and they want different things from it. The research team needs everything: rows nobody has checked yet, the evidence phrases, who confirmed what and when. Sales and the rest of the company need only the confirmed answers, filtered by competitor, without the working notes.</p>
<p>Until now there was one file, so you had to pick one audience.</p>

<h2 id="problem">One file, two audiences</h2>
<p>Sharing the <a href="%S_MATRIX%">competitor matrix</a> with everyone goes wrong in three ways. Unchecked rows get quoted on calls. The working columns, evidence and internal notes travel with the file. And anyone given edit access can change a cell.</p>
<p>A <i>Sheets canvas</i>, an interactive view built on top of a spreadsheet&rsquo;s data, looked like the answer. But when Google <a href="%U_CANVAS_AUG%">launched canvas in August</a>, it shared with the same settings as the spreadsheet, which means anyone who could see the canvas could see the file.</p>

<h2 id="what">What changed on November 11</h2>
<p>Google has now made it possible to <a href="%U_CANVAS%">publish a Sheets canvas as a standalone link</a>, and that separates the two audiences. The link is separate from the spreadsheet URL and has its own audience setting, so you can publish to your whole organization while the file stays shared with a few people. Viewers get read-only access to the canvas, not to the source spreadsheet, and only people with edit access can publish.</p>
<p>When you publish, you also choose how the view updates. <i>Automatic republishing</i> updates the canvas whenever the sheet changes. A <i>static view</i> shows the data as it is at the moment you publish. Publishing happens in Sheets on the web. Rapid Release domains got it from November 11, and Scheduled Release domains from December 2.</p>
{fig:canvas-two-audiences|Diagram: a spreadsheet shared with three researchers showing every row and status, and a published canvas link open to the whole company showing confirmed competitor cards, with Static view and Automatic republishing options|The file stays with the researchers. The published canvas goes to everyone. Mockup.}

<h2 id="confirmed">Confirmed rows only</h2>
<p>A separate link solves the access problem but not the quality one, because a canvas pointed at the whole matrix will happily publish rows nobody has checked. So don&rsquo;t point it there. Add a tab that holds only the rows a person has confirmed, and build the canvas from that:</p>
<pre>=FILTER(Matrix!A2:F, Matrix!G2:G="OK")</pre>
<p>Column G is the Status column from the matrix post, which reads OK, Recheck or Not checked. Because the tab is a formula, it updates on its own when someone confirms a row. Then ask Gemini for the canvas, and name the tab in the prompt:</p>
<pre>Create a competitor comparison from the Published tab only. One card per competitor. A filter by capability. Show the value, a short evidence phrase and the source URL on every card.</pre>
<p>Check the canvas against the tab before you publish it. You&rsquo;re about to put company-wide eyes on it.</p>

<h2 id="live">Live or static</h2>
<p>For the internal matrix, automatic republishing makes sense: when someone confirms a row, everyone sees it.</p>
<p>Anything reps will repeat to a customer is different. There, publish a static view and republish on purpose. A rep who read a claim on Monday should find the same claim on Tuesday, unless you changed it and told them. Put the date in the canvas title, so readers know which version they&rsquo;re looking at.</p>
<p>Back to the three ways sharing went wrong. Unchecked rows never reach the Published tab, so they never reach the canvas. The working columns stay in the file. And viewers of a published canvas can&rsquo;t edit anything.</p>

<h2 id="how">Publishing it</h2>
<ol class="steps">
<li>Open the spreadsheet on the web and go to the canvas tab.</li>
<li>Click the publish icon in the canvas toolbar and choose <b>Publish canvas</b>.</li>
<li>Set the audience, for example everyone in your organization.</li>
<li>Choose automatic republishing or a static view.</li>
<li>Copy the link. From the same icon you can change the audience or stop publishing later.</li>
</ol>
<p>There&rsquo;s no new admin setting. Publishing uses the existing publish-to-the-web capability, so if your organization blocks publishing files on the web, the option won&rsquo;t work and you&rsquo;ll need to ask your admin.</p>
<p>One last detail for the battlecard version: logos on the cards print and scale better as vectors. Here&rsquo;s <a href="%G_LOGOS%">how to add a logo to Google Slides as an editable shape</a>.</p>

<h2 id="status">What we have tested</h2>
<p>We haven&rsquo;t yet run the FILTER formula or the canvas prompt, and we haven&rsquo;t published a canvas ourselves. Publishing was still rolling out when we wrote this. Per Google, it&rsquo;s available on Business and Enterprise Standard and Plus, Google AI Pro and Ultra, Google AI Pro for Education and AI Expanded Access, and creating and editing canvases has per-user usage limits.</p>

<h2 id="rules">Rules of thumb</h2>
<p>The published link is a view for readers. Keep it that way:</p>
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
    dek="Gemini in the Apps Script editor is now generally available: describe a script, review it block by block, fix errors from the log. This post covers how to prompt and review it, then the four scripts part 1 promised: CRM data in, Chat updates out, Gemini drafting to a character budget, and a small web app.",
    desc="Part 2 of Apps Script for GTM: use the Gemini side panel in Apps Script to write scripts from a plain-language spec, review them block by block, then pull CRM data with UrlFetchApp, post to Google Chat, draft copy to a character budget with the Gemini API, and publish a doGet web app.",
    hero=("hero-appscript-2", "Apps Script editor with a Gemini-proposed block of code highlighted and Accept and Reject buttons"),
    og="og-appscript-2.png",
    tldr=[
        "Gemini in the Apps Script editor writes the script. You still review it block by block, the way you&rsquo;d review code someone else wrote.",
        "The Gemini side panel in Apps Script is <b>generally available</b>, rolling out from November 12. It opens on new scripts, or from the Ask Gemini icon in the editor.",
        "You describe the script, then accept or reject Gemini&rsquo;s code <b>block by block</b>, and <b>Fix errors</b> in the execution log explains a failure and offers a fix.",
        "A good prompt reads like a spec: where the data is, what happens per row, and what must never happen.",
        "The four scripts each come with the prompt behind them: a CRM pull, a Chat post, Gemini drafting to a budget, and a read-only web app.",
    ],
    body="""
<p><a href="%S_GTM1%">Part 1</a> gave you five scripts to paste. Part 2 starts from the other end. As of November 16, you can describe a script in plain language and have Gemini write it, inside the editor.</p>
<p>That changes who can write scripts. It doesn&rsquo;t change who is responsible for what a script does, and most of this post is about the gap between those two things.</p>

<h2 id="panel">Gemini in the editor</h2>
<p>After a public beta, Google <a href="%U_AS_GEMINI%">made the Gemini side panel in Apps Script generally available</a>. The panel does three things. It writes from a description, reading the files across your open Apps Script project, and you can keep chatting to add things like a time-based trigger. It proposes code in blocks, which you step through in the editor, clicking <b>Accept</b> or <b>Reject</b> on each one, or Accept all and Reject all, before you save. And when a run fails, <b>Fix errors</b> in the execution log has Gemini explain the problem and offer a fix you can apply.</p>
<p>The panel opens automatically on new scripts. Otherwise, click the <b>Ask Gemini</b> icon at the top right of the editor. You reach the editor itself from <b>Extensions &rsaquo; Apps Script</b> in Sheets, Docs or Slides, or at script.new.</p>
{fig:as-side-panel|Apps Script editor with the Gemini side panel open; a proposed block that calls UrlFetchApp is highlighted green with Accept and Reject buttons, block 2 of 3|Review each block before you accept it. Mockup.}
<p>Nothing about the security model changes. Scripts still run with the permissions of whoever runs them, behind the usual OAuth consent screen, and admins control Gemini here with the existing Apps Script and generative AI settings. It&rsquo;s available on Business and Enterprise Standard and Plus, Google AI Pro and Ultra, Google AI Pro for Education and AI Expanded Access.</p>

<h2 id="spec">A prompt is a spec</h2>
<p>Gemini can only write against the sheet you describe. Give it a vague prompt and you get a script that works perfectly on a sheet that exists only in Gemini&rsquo;s imagination. So name the real one. Every prompt below covers the same five things:</p>
<ol class="steps">
<li>Where the data is: the tab, the columns, and what each column holds.</li>
<li>What happens per row, and which rows to skip.</li>
<li>What must never happen: sending email, deleting rows, overwriting approved cells.</li>
<li>Where secrets go: Script properties, never the code.</li>
<li>How it runs: a menu item, a button or a trigger.</li>
</ol>

<h2 id="review">Reviewing what it writes</h2>
<p>Review Gemini&rsquo;s code the way you&rsquo;d review code someone else wrote, because someone else did. Before you accept a block, look for four things in particular:</p>
<ul>
<li>A token or key typed into the code.</li>
<li><code>send</code> where you asked for a draft.</li>
<li>Writes to a whole range when you meant one column.</li>
<li>A network call inside a loop over every row. One run stops at 6 minutes.</li>
</ul>
<p>If you don&rsquo;t understand a block, reject it and ask again with a narrower prompt. Accepting it and hoping is how a script ends up doing something nobody asked for.</p>

<h2 id="crm">Script 1: CRM data into Sheets</h2>
<p>Everything in part 1 lived inside Google. <a href="%U_URLFETCH%">UrlFetchApp</a> is what lets a script reach outside it and call any web API, which makes your CRM the obvious first target. Here is the prompt:</p>
<pre>Pull open opportunities from our CRM into the Pipeline tab: account, stage, amount, close date, and the time of the pull. The API token is in Script properties as CRM_TOKEN. Clear old rows first. Never write outside columns A to E. Stop with a clear error if the API doesn't answer 200.</pre>
<p>And here is roughly what it should give you:</p>
<pre>%CRM%</pre>
<p>Two decisions in that code are worth noticing. <code>muteHttpExceptions</code> makes the fetch hand back the response even when the CRM returns an error, so the script can stop with the CRM&rsquo;s own message instead of a generic one. And the old rows are cleared before the new ones are written, so an opportunity that closed since the last pull doesn&rsquo;t linger in the tab.</p>
<p>The token lives in <a href="%U_PROPS%">Script properties</a>, not in the code. Anyone with edit access to the script can read it there, though, which means the sheet should be shared with the people who should have the token, and nobody else.</p>

<h2 id="chat">Script 2: launch updates in a Chat space</h2>
<p>A Chat space can take messages from an <a href="%U_CHAT_HOOK%">incoming webhook</a>, a private URL that posts whatever you send it into the space. Create one in the space, then prompt:</p>
<pre>Post every row on the Launch tab whose status (column D) is "Ready to announce" to our Chat space, one bullet per row with item, detail and owner. The webhook URL is in Script properties as CHAT_WEBHOOK. Do nothing if no rows are ready.</pre>
<pre>%CHAT%</pre>
<p>The script filters on the status column first and returns early when nothing is ready, so running it on a quiet day posts nothing. Run it from the menu, or ask Gemini to add a daily trigger. Treat the webhook URL like a password, because anyone who has it can post to the space.</p>

<h2 id="budget">Script 3: Gemini drafts to a character budget</h2>
<p>This one pairs with <code>FITS()</code> from part 1 and the budgets in <a href="%S_LOC%">localizing a one-pager</a>. Instead of asking Gemini in the editor, the script calls the <a href="%U_GEMINI_API%">Gemini API</a> itself, once per line, and asks for a shorter version that fits:</p>
<pre>For each row on the Copy tab with an approved line (B) and no draft (D), ask the Gemini API to rewrite the line under the budget in C, keeping every fact and adding none. Write the result to D. If it's still over budget, prefix it with OVER and the length. Never touch columns A to C. The API key is in Script properties as GEMINI_KEY.</pre>
<pre>%BUDGET%</pre>
<p>Notice what the script refuses to do. It skips any row that already has a draft, so running it twice never overwrites a draft someone is working on. And when the model&rsquo;s answer still runs over, it doesn&rsquo;t trim the line to fit. It marks it OVER with the length, so a person sees the problem instead of a silently cut sentence.</p>
<p>Set <code>MODEL</code> to a current model from Google&rsquo;s model list. The draft column is only ever for drafts. A person moves a line to Approved, and checks it against the facts first.</p>

<h2 id="webapp">Script 4: a read-only messaging page</h2>
<p>The last script turns a sheet into a page. A function named <code>doGet</code> makes a script into a <a href="%U_WEBAPP%">web app</a>, and this one shows approved lines to anyone in your organization without giving them the sheet:</p>
<pre>Make a web app that shows every row on the Messages tab whose status (column E) is Approved: key and line, as a simple table. Escape the text. Read-only. Execute as me, visible to anyone in our organization.</pre>
<pre>%WEBAPP%</pre>
<p>The escaping step matters more than it looks. Without it, a cell that happens to contain a stray angle bracket would be read as HTML and break the page.</p>
<p>Deploy it from <b>Deploy &rsaquo; New deployment &rsaquo; Web app</b>. &ldquo;Execute as me&rdquo; means visitors read the sheet with your access, so publish only what everyone may see.</p>

<h2 id="status">What we have tested</h2>
<p>All four scripts pass a JavaScript syntax check. We haven&rsquo;t run any of them in Apps Script, and we haven&rsquo;t used the Gemini side panel. The scripts are written against Google&rsquo;s references, linked above, and the CRM endpoint and response shape are placeholders. Run everything on copies first.</p>

<h2 id="rules">Rules of thumb</h2>
<p>Gemini makes writing a script faster. These keep the faster script safe:</p>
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
    dek="Google Pics moved to Nano Banana 2.1, with cleaner text in generated and edited images. That's good news for the scene behind your slide, and a trap for the words on it. Keep headlines, numbers and logos out of the picture.",
    desc="Google Pics now renders cleaner text in AI images, including when you edit images in Google Slides. Why headlines, numbers and logos still belong in text boxes and native shapes, and how to generate text-free images for slides.",
    hero=("hero-pics", "Slide with an AI-generated landscape and a headline in a selected text box on top of it"),
    og="og-pics.png",
    tldr=[
        "If anyone might ask you to change it, it doesn&rsquo;t belong in the image.",
        "On November 16, Google Pics moved to <b>Nano Banana 2.1</b>: more detail, edits that stay closer to the original, and <b>cleaner, more accurate text</b> in new and edited images. That applies in the Pics app and when you edit images with Pics inside Docs and Slides.",
        "Readable text in an image is still part of the image, so find and replace, translation, a font change and a rebrand all miss it.",
        "Generate the scene without words, then put the headline, numbers and logo on top as text boxes and shapes.",
    ],
    body="""
<p>For two years the advice was simple: don&rsquo;t put text in AI images, because the model will misspell it. That advice was right for the wrong reason, and the reason just went away.</p>

<h2 id="what">What changed</h2>
<p>On November 16, Google <a href="%U_PICS%">upgraded Google Pics to Nano Banana 2.1</a>. Its post lists four changes: more detailed images with more natural light, edits that stay closer to the original with fewer unrequested changes to backgrounds or brand elements, cleaner and more accurate typography in new images and when editing text inside existing ones, and speed comparable to the previous model.</p>
<p>The upgrade also applies when you edit images with Pics inside Google Docs or Google Slides, and there&rsquo;s no setting to turn on. In other words, the image tool already inside your deck now writes legible words.</p>
<p><i>Update, Dec 2026:</i> on December 8, Pics moved again, to Nano Banana 3, which adds layer editing, one-click object removal and one-click background removal. What that means on a slide, and why a logo still shouldn&rsquo;t be cut out of a picture, is in <a href="/blog/remove-image-background-google-slides">how to remove an image background in Google Slides</a>.</p>

<h2 id="trap">The real problem</h2>
<p>While AI images misspelled words, nobody was tempted to put a headline inside one. Now the text comes out clean, and it&rsquo;s tempting to generate the whole slide as a single picture: background, headline, stat and logo together. It looks finished. It isn&rsquo;t editable, and that matters more than the spelling ever did.</p>
{fig:pics-raster-vs-native|Two versions of the same slide: in one the headline is part of the generated image and Find returns 0 of 0; in the other the headline is a text box over a text-free image and Find returns 1 of 1|Left: the headline is pixels. Right: the headline is text. Mockup.}
<p>Consider what happens to text once it&rsquo;s part of an image. <b>Edit &rsaquo; Find and replace</b> can&rsquo;t see it, so a renamed product survives in every deck that used the picture. It can&rsquo;t be translated with the rest of the slide, which breaks <a href="%S_LOC%">localizing a one-pager</a>. It ignores your type system, because a font change across the deck only reaches text boxes. It gets soft at size, because an image has a fixed resolution, and the <a href="%G_VS%">SVG vs PNG comparison</a> shows what that costs in print. And a screen reader can&rsquo;t read it unless someone writes alt text, and keeps that alt text current.</p>
<p>Pics can now edit text inside an image more accurately, which helps when one picture needs one fix. But each fix is still a new picture, made by hand, and that doesn&rsquo;t scale to a deck, let alone a library of them.</p>

<h2 id="split">What goes where</h2>
<p>None of this means AI images don&rsquo;t belong in decks. It means the image should carry the things nobody will ask you to change, and the slide should carry the rest:</p>
<table class="t"><tr><th>In the generated image</th><th>On the slide, as text boxes and shapes</th></tr>
<tr><td>Scenes, settings, textures</td><td>Headlines and body copy</td></tr>
<tr><td>Illustrations without words</td><td>Numbers, stats, prices</td></tr>
<tr><td>Backgrounds with room for text</td><td>Logos and icons</td></tr>
<tr><td>Mood</td><td>Charts, UI, calls to action</td></tr></table>
<p>The right-hand column already has a home. Logos and icons go in as vectors with SVG to Slides, as in <a href="%G_LOGOS%">how to add a logo as an editable shape</a>. Charts go in <a href="%S_CHARTS%">as native shapes</a>, and product screens <a href="%S_UI%">as native UI mockups</a>.</p>

<h2 id="how">Generating for the layout</h2>
<p>The trick is to generate the image for the slide it will sit on, with the space for text decided in advance:</p>
<ol class="steps">
<li>Decide where the text goes before you generate. Top left, say, over two thirds of the width.</li>
<li>Prompt for the scene and the empty space: &ldquo;No text, letters, numbers or logos. Keep the top left third plain and dark.&rdquo;</li>
<li>Place the image and send it to the back.</li>
<li>Add the headline as a text box in your type styles. Add the logo with SVG to Slides.</li>
<li>Check contrast in Present mode, from across the room.</li>
</ol>

<h2 id="status">What we have tested</h2>
<p>We haven&rsquo;t tried Nano Banana 2.1 in Pics yet. The claims about it come from Google&rsquo;s announcement. That find and replace and font changes act on text and not on images is standard Slides behavior. Per Google, the upgrade is available on Business and Enterprise Standard and Plus, Google AI Plus, Pro and Ultra, Google AI Pro for Education and AI Expanded Access.</p>

<h2 id="rules">Rules of thumb</h2>
<p>Better text in AI images is a reason to use them more, for the right layer of the slide:</p>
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
    dek="Gemini Notebook now builds an interactive site from a notebook's sources when you type “make me a site.” That makes the build the easy part. The work is in choosing what the notebook gets to know.",
    desc="Use Gemini Notebook's new interactive sites to turn checked competitive research into a battlecard site for sales: which sources to load, the prompt, and what to check before reps see it.",
    hero=("hero-notebook-site", "Interactive battlecard site for competing with Acme, with tabs per objection and a source line under each answer"),
    og="og-notebook-site.png",
    tldr=[
        "A generated site is only as good as its sources, so curate the notebook before you type the prompt.",
        "Since November 16, Gemini Notebook can turn a notebook&rsquo;s sources into an <b>interactive site</b>. Type &ldquo;make me a site&rdquo; with a description, then open it in a new tab or share it.",
        "It&rsquo;s on the web for users 18 and over, Workspace included. Mobile comes later.",
        "For product marketing, the obvious build is a battlecard made only from checked material: confirmed matrix rows, approved messaging and current proof.",
        "Google&rsquo;s posts don&rsquo;t cover citations, sharing permissions or whether a site updates, so check all three before sales gets the link.",
    ],
    body="""
<p>A battlecard used to take a week of design and a day of arguing about wording. Gemini Notebook can now build one from a single prompt.</p>
<p>That sounds like the work disappeared. It didn&rsquo;t. It moved. When the build takes one prompt, everything that matters happens in the step before it: deciding what the notebook is allowed to know.</p>

<h2 id="what">What it does</h2>
<p>Google <a href="%U_NB_BLOG%">announced interactive sites in Gemini Notebook</a> on November 16, and <a href="%U_NB_SITES%">listed the feature for Workspace</a> on November 18. You type &ldquo;make me a site&rdquo; in the notebook chat and describe what you want, and Gemini builds it from the notebook&rsquo;s sources. Google&rsquo;s examples are visual explainers such as a timeline, dashboards such as quarterly sales performance, and project trackers. When it&rsquo;s done, choose <b>Open in a new tab</b> to use it, or share it.</p>
<p>A battlecard is the same kind of object: a few sections, a filter, and short answers that sit on top of longer sources. That&rsquo;s why it&rsquo;s the obvious first build for a product marketer.</p>

<h2 id="sources">The sources decide the site</h2>
<p>Here&rsquo;s the catch. The site is built from whatever is in the notebook, and it all comes out looking equally finished. Unchecked material goes in, and unchecked claims come out.</p>
{fig:notebook-sources-to-site|Source list with checked items (confirmed matrix rows, approved messaging, current proof, a checked pricing page) and excluded items (raw call notes, unchecked matrix rows), feeding a battlecard site|Load what you&rsquo;d let a rep say. Leave out the rest. Mockup.}
<p>So curate first. Load the matrix rows marked OK from the <a href="%S_MATRIX%">competitor matrix</a>, approved messaging, unexpired items from the <a href="%S_PROOF%">proof library</a>, and competitor pages you&rsquo;ve checked yourself. Leave out raw call notes, rows nobody has checked, drafts, and anything from a forum.</p>
<p>It also helps to export the confirmed rows as their own file rather than adding the whole matrix, so the notebook never sees the unchecked ones. If you followed the canvas post, its <a href="%S_CANVAS%">Published tab</a> is already that list.</p>

<h2 id="prompt">The prompt</h2>
<p>The prompt does two jobs. It describes the structure, and it tells Gemini what to do when the sources run out, which is the part most prompts leave unsaid:</p>
<pre>make me a site: a battlecard for sales reps competing against Acme. One section per objection in the Objections source. For each: what the rep hears, our answer in one sentence, one proof point with the customer name, and the source it came from. Use only the sources in this notebook. Where a source doesn't support an answer, say so instead of writing one.</pre>
<p>Ask for changes in the same chat until the structure is right. Only then check the words, line by line.</p>

<h2 id="check">Before it reaches sales</h2>
<p>Google&rsquo;s posts leave three questions open, and each one needs an answer before a rep opens the link.</p>
<p>The first is citations. The posts don&rsquo;t say whether a site cites its sources, so check every claim against the matrix yourself, opening each answer&rsquo;s source as you go.</p>
<p>The second is access. The posts don&rsquo;t describe sharing permissions either. Share the site, then open it from an account that isn&rsquo;t in the notebook, and again from one outside your organization, and see what each of them gets.</p>
<p>The third is freshness. Nothing in the posts says whether a site changes when its sources do, so assume it doesn&rsquo;t. Rebuild it after the matrix changes, put the build date on the page, and name one person who owns the rebuild and decides when it happens.</p>

<h2 id="which">Site, canvas or deck</h2>
<p>A Notebook site isn&rsquo;t the only way to share this material, and it isn&rsquo;t always the best one. The deciding question is what shape the material is in:</p>
<table class="t"><tr><th>Use</th><th>When</th></tr>
<tr><td>A published Sheets canvas</td><td>The data is rows in a sheet and should stay live or be republished on purpose</td></tr>
<tr><td>A Notebook site</td><td>The material is mixed: docs, pages, exports, notes</td></tr>
<tr><td>A deck</td><td>Someone is going to present it</td></tr></table>

<h2 id="status">What we have tested</h2>
<p>We haven&rsquo;t tried interactive sites yet. Everything about the feature here comes from Google&rsquo;s posts, which give no usage limits.</p>

<h2 id="rules">Rules of thumb</h2>
<p>The prompt is the easy part. The rules are about what comes before and after it:</p>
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
    dek="Two Docs updates from mid-November take over the parts of brief writing that used to be done by hand: figure numbers that drift between drafts, and client edits that come back as .docx files.",
    desc="Google Docs now has inline captions, cross-references and tables of captions, and Compare documents accepts Word files. How to use both on a solution brief and a client's .docx redline.",
    hero=("hero-docs-brief", "Google Docs solution brief with numbered figure captions, cross-references in the text and a table of captions"),
    og="og-docs-brief.png",
    tldr=[
        "Hand-typed figure numbers drift, and Word redlines used to need converting before you could compare them. Docs now handles both.",
        "Docs has <b>inline captions</b> that renumber themselves, <b>cross-references</b> whose text follows the caption, and a <b>table of captions</b>, all under Insert &rsaquo; Page elements and available to every user.",
        "<b>Compare documents</b> now takes Microsoft Word (.docx) files without converting them, from Tools &rsaquo; Compare documents.",
        "In a brief, caption every figure and table, and refer to them only by cross-reference.",
        "When a client returns a .docx, compare it against your Doc and work through the differences as suggestions.",
    ],
    body="""
<p>A solution brief goes through five drafts. Somewhere around draft three, a new diagram goes in at the top, every figure after it moves down one, and &ldquo;see Figure 2&rdquo; now points at the wrong thing. Nobody notices until the customer does.</p>
<p>Then the brief comes back from the customer&rsquo;s legal team as a Word file, and somebody has to work out what they changed. Both problems were manual in Docs until mid-November.</p>

<h2 id="captions">Captions that renumber</h2>
<p>On November 18, Google <a href="%U_CAPTIONS%">added three features to Docs</a> that fix the first problem. They work together, so it&rsquo;s worth knowing what each one does:</p>
<ul>
<li>An <i>inline caption</i> is a numbered label such as &ldquo;Figure 1&rdquo; or &ldquo;Table 1&rdquo;, or a label of your own. Captions renumber themselves as others are added, moved or removed.</li>
<li>A <i>cross-reference</i> is a link to a caption whose display text updates to match it. A normal hyperlink keeps whatever text you typed.</li>
<li>A <i>table of captions</i> is a clickable list of every caption, the way a table of contents lists headings.</li>
</ul>
<p>You insert a caption from <b>Insert &rsaquo; Page elements &rsaquo; Inline caption</b>. Once the document has at least one, the same menu offers <b>Cross reference</b> and <b>Table of captions</b>. Google says all three carry over when you import from Word or export to it.</p>
{fig:docs-captions|Google Docs with the Insert menu open at Page elements, showing Inline caption, Cross reference and Table of captions, over a brief with captioned figures|Insert &rsaquo; Page elements. Mockup.}

<h2 id="brief">Captions that argue</h2>
<p>Numbering is the mechanical half. The more useful half is what the captions say. Most captions name the object, like &ldquo;Figure 2: Architecture diagram&rdquo;, and a reader skimming the table of captions learns nothing from them. Name the claim instead:</p>
<ul>
<li>&ldquo;Figure 1: Each transfer waits on IT&rdquo;</li>
<li>&ldquo;Figure 2: Transfers finish without an IT ticket&rdquo;</li>
<li>&ldquo;Table 1: Before and after Relay&rdquo;</li>
</ul>
<p>Read in order, a table of captions written this way is a summary of the brief. Write each caption from an approved line in the messaging sheet, so the brief says what the deck says. Then, in the body, refer to figures only with cross-references, so the numbers can never drift again.</p>

<h2 id="compare">Word redlines without converting</h2>
<p>The second problem was stranger. Docs could already open and edit Word files without converting them, but Compare documents couldn&rsquo;t read them. You had to convert the .docx first, and Drive slowly filled up with duplicates. On November 16, Google <a href="%U_COMPARE%">added .docx support to Compare documents</a>, so the client&rsquo;s file can be compared as it arrives.</p>
{fig:docs-compare|Compare documents dialog with a .docx from a client's legal team selected and differences attributed to them, producing a comparison with a suggested edit|Compare your Doc against the client&rsquo;s .docx. Mockup.}
<ol class="steps">
<li>Upload the client&rsquo;s .docx to Drive.</li>
<li>Open your Doc, the version you sent, and go to <b>Tools &rsaquo; Compare documents</b>.</li>
<li>Pick the .docx and name who the differences come from.</li>
<li>Open the comparison and work through the differences as suggestions.</li>
</ol>

<h2 id="review">Reviewing client edits</h2>
<p>The comparison shows you what changed. Deciding what to accept is still your job, and a few rules make it quick. Accept wording freely, but check facts: a changed number or a new capability goes back to the messaging sheet before it goes into the brief. Reject added claims nobody has approved, however reasonable they sound.</p>
<p>And watch the cross-references. A client who types &ldquo;Figure 3&rdquo; by hand has put back exactly the problem captions solved, and the next renumber will break it. Replace it with a cross-reference before you accept the change.</p>

<h2 id="status">What we have tested</h2>
<p>We haven&rsquo;t tried captions, cross-references or .docx compare yet. The menu paths and behavior above come from Google&rsquo;s announcements. Per Google, captions are available to all Workspace customers and personal accounts, and Word compare is on by default, with no admin setting.</p>

<h2 id="rules">Rules of thumb</h2>
<p>Both features remove a manual step, which only helps if nobody puts the manual step back:</p>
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
    dek="Workspace MCP servers are now generally available, Slides included. An agent connected to one gets the Slides API's building blocks: preset shapes, lines, text, tables and images from a URL. It gets no way to draw a custom vector path.",
    desc="Google's Workspace MCP servers are generally available. What the Google Slides MCP server lets an AI agent build (preset shapes, lines, tables, text, images), what it can't (custom vector paths), and how to split the work with SVG to Slides.",
    hero=("hero-mcp", "A createShape batchUpdate request, the kind an AI agent sends to the Google Slides MCP server"),
    og="og-mcp.png",
    tldr=[
        "Since November 24, <b>Workspace MCP servers</b> and the <b>Workspace CLI</b> are generally available for Gmail, Drive, Docs, Sheets, Slides, Calendar, Chat and Tasks.",
        "The Slides server has four tools. The one that draws, <code>update_presentation</code>, takes Slides API <b>batchUpdate</b> requests: preset shapes, lines, tables, text, images from a public URL and linked Sheets charts.",
        "No request draws an arbitrary vector path, so icons, logos and custom diagrams arrive as images or not at all. That&rsquo;s the job SVG to Slides does.",
        "From <b>February 1, 2027</b>, Google requires AI agents to use the MCP servers or the CLI instead of calling Workspace REST APIs directly.",
    ],
    body="""
<p>The pitch for AI agents in Slides is a finished deck from one prompt. In practice, what an agent can put on a slide is decided by something much more mundane: a list of request types. The list is shorter than the pitch.</p>
<p>This post walks through that list, what it means for the visuals in a typical deck, and how to split the work between an agent and a tool that can draw what it can&rsquo;t.</p>

<h2 id="what">What became generally available</h2>
<p>On November 24, Google <a href="%U_MCP%">made Workspace MCP servers and the Workspace CLI generally available</a>. An <i>MCP server</i>, in this context, is a Google-hosted service that lets cloud and web-based AI agents call ready-made tools in Gmail, Drive, Docs, Sheets, Slides, Calendar, Chat and Tasks. The CLI does the same job for agents that run in a terminal.</p>
<p>Admins get controls for all of this under Security &rsaquo; API Controls. They decide which agents can connect and which actions need a person to confirm, and they get audit logs of what agents did.</p>

<h2 id="tools">The Slides toolset</h2>
<p>The <a href="%U_SLIDES_MCP%">Slides MCP server</a> exposes four tools: <code>read_presentation</code>, <code>read_slide_page</code>, <code>read_slide_page_thumbnail</code> and <code>update_presentation</code>. Three of them read. The fourth does all the drawing, and the schema an agent receives describes it as updating a presentation with a set of batchUpdate requests.</p>
<p>A <i>batchUpdate request</i> is one instruction in the format the <a href="%U_BATCH%">Slides API</a> already uses: create this shape, insert this text, move that object. Because the tool takes the API&rsquo;s own requests, the request list is the agent&rsquo;s whole drawing vocabulary. Here is one request, a rounded rectangle on slide 4:</p>
<pre>%MCP_JSON%</pre>
<p>The list includes <code>createShape</code>, <code>createLine</code>, <code>createTable</code>, <code>insertText</code>, <code>createImage</code>, <code>createSheetsChart</code>, <code>updateShapeProperties</code>, <code>replaceAllText</code> and <code>duplicateObject</code>, among others. Notice what <code>createShape</code> asks for: a shape type from a fixed list of presets. There&rsquo;s no field for the outline of a shape you drew yourself.</p>

<h2 id="draw">What an agent can and can&rsquo;t draw</h2>
{fig:mcp-can-cant|Left: a slide an agent can build from preset shapes, connector lines, a bar chart of rectangles and a table. Right: an icon and a logo curve, which need arbitrary vector paths no request provides|Preset shapes on the left. Paths on the right. Mockup.}
<table class="t"><tr><th>An agent can</th><th>No request for</th></tr>
<tr><td>Preset shapes: rectangles, rounded rectangles, ellipses and the rest of the shape list</td><td>A custom path: an icon, a logo, a hand-drawn curve</td></tr>
<tr><td>Lines: straight, bent or curved, with arrowheads</td><td>Gradient fills: shape fills take a solid color</td></tr>
<tr><td>Text, bullets, tables, solid fills and outlines</td><td>Combining or cutting shapes</td></tr>
<tr><td>Images, fetched from a public URL</td><td>Converting an image into shapes</td></tr>
<tr><td>Linked Sheets charts</td><td></td></tr></table>
<p>Put another way, an agent can lay out a flow, fill a table, write the copy and even build <a href="%S_CHARTS%">a bar chart from rectangles</a>. What it can&rsquo;t do is put your logo on the slide as a shape, or redraw a product icon. It can place either one as a picture, fetched from a public URL, and that&rsquo;s where its part ends.</p>

<h2 id="split">Splitting the work</h2>
<p>The practical answer is to give the agent structure and words, and give vectors to a tool that converts them. A prompt like this one keeps the agent inside what it does well, and leaves room for the part it can&rsquo;t do:</p>
<pre>On slide 4, build a three-step flow: three rounded rectangles left to right, joined by straight lines with arrowheads. Labels from the Messages tab, keys step_1 to step_3. Leave the top-right 120 x 120 pt empty.</pre>
<p>Then drop the logo or icon into that empty corner with SVG to Slides. It lands as native shapes you can recolor, like the <a href="%S_UI%">UI mockups</a> built the same way. If you haven&rsquo;t done that before, see <a href="%G_INSERT%">how to insert an SVG into Google Slides</a>.</p>

<h2 id="safety">Before an agent touches real decks</h2>
<p>Google&rsquo;s Slides MCP guide is direct about the main risk, which is <i>prompt injection</i>: a presentation from an untrusted source can hide instructions that make an agent change, leak or delete data. The defense starts with not connecting an agent to decks you didn&rsquo;t write.</p>
<p>Two habits cover most of the rest. Review every action the agent proposes, and know that admins can require confirmation for the sensitive ones. And work on a copy, then compare it with the original. The snapshot script from <a href="%S_AUDIT%">auditing Gemini&rsquo;s whole-deck edits</a> works the same way on an agent&rsquo;s changes as it does on Gemini&rsquo;s.</p>

<h2 id="feb">The February 1 deadline</h2>
<p>One more change in the same announcement matters to anyone building on Workspace. Google&rsquo;s post says AI agents &ldquo;or similar access tools&rdquo; must use the MCP servers or the CLI instead of calling Workspace REST APIs directly, with technical enforcement from February 1, 2027. It describes REST APIs as built for deterministic app calls.</p>
<p>The post doesn&rsquo;t mention Apps Script, and scripts like the ones in <a href="%S_GTM2%">Apps Script for GTM, part 2</a> aren&rsquo;t agents. If a model is making the calls, though, read the new Workspace AI Tools Addendum before that date.</p>

<h2 id="status">What we have tested</h2>
<p>We checked the <code>update_presentation</code> schema as an MCP client receives it, from an agent session connected to Google Slides. We haven&rsquo;t yet run a drawing session through the MCP server.</p>
<p><i>Update, Dec 2026:</i> on December 18, Google <a href="https://workspaceupdates.googleblog.com/2026/12/new-workspace-mcp-and-cli-updates-and-workspace-studio-approval-controls.html">added Google Tasks and Google Chat tools</a> to the Workspace MCP servers and CLI. Workspace Studio now also shows a read-only log of past approvals for third-party MCP tools, and <b>Permissions</b> in Studio settings revokes a saved <b>Always allow</b> at any time. If you clicked Always allow for an agent while testing it on a deck, that&rsquo;s where to take it back.</p>

<h2 id="rules">Rules of thumb</h2>
<p>An agent&rsquo;s reach on a slide is the Slides API&rsquo;s request list, and no more. Plan around it:</p>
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
    dek="Sheets now draws scatter charts with straight and smooth lines, styles each series on its own, and keeps the lines when an Excel file comes in. Before you use them, it helps to know what a line on a scatter chart claims.",
    desc="Google Sheets now has scatter charts with straight and smooth lines, per-series line and point styling, and Excel import that keeps the lines. When lines belong on a scatter, how to style a series to brand, and getting it into Google Slides.",
    hero=("hero-scatter", "Scatter chart with straight lines and markers: one series in a solid brand color, a comparison series dashed in gray"),
    og="og-scatter.png",
    tldr=[
        "A line on a scatter chart says the points come in order. Use one only when they do.",
        "Since December 2, Sheets has four new scatter types with <b>straight or smooth lines</b>, with or without markers, alongside the marker-only type it already had.",
        "Each series can now take its own dash type, color, opacity, thickness and point size.",
        "Excel scatter charts with lines used to arrive in Sheets as markers only. All five types, and mixed styles per series, now survive import and export.",
        "For slides, link the chart when the numbers move and redraw it as native shapes when they&rsquo;re final.",
    ],
    body="""
<p>Lines on a scatter chart look like decoration. They&rsquo;re actually a claim, that your points come in a particular order, and readers take that claim at face value.</p>
<p>Until now the question barely came up for Sheets users, because Sheets couldn&rsquo;t draw those lines and Excel files lost them on the way in. Both have changed.</p>

<h2 id="what">What changed</h2>
<p>Google <a href="%U_SCATTER_LINES%">added four scatter chart types to Sheets</a>: smooth lines and markers, smooth lines only, straight lines and markers, and straight lines only. At the same time, the chart editor gained per-series styling for dash type, color, opacity, thickness and point size.</p>
<p>The import fix matters just as much if you work with analysts. An Excel scatter chart with lines used to lose them on the way into Sheets and keep only the markers. Now all five scatter types, and mixed styles across series, carry over on import and export. Rollout started on November 12 for Rapid Release domains and on November 26 for Scheduled Release, and it covers every Workspace customer and personal account.</p>
{fig:scatter-subtypes|Five small scatter charts: markers only, straight lines and markers, straight lines, smooth lines and markers, smooth lines|The five scatter types. The four with lines are new.}

<h2 id="when">What a line claims</h2>
<p>Consider what a line between two points tells the reader: that they&rsquo;re neighbors, one coming after the other in time, size, price or dose. When the x values really are ordered like that, the line helps the eye follow the trend. When they aren&rsquo;t, the line invents an order that isn&rsquo;t in the data, and the chart is better as markers only.</p>
<p>Smooth lines claim more again. A curve says that values exist between your points and follow its shape. If you measured at five file sizes, you know five points and nothing in between, so a straight line is the honest choice unless the thing you measured really is continuous.</p>

<h2 id="style">One series in color</h2>
<p>Per-series styling makes possible the same move we use for <a href="%S_CHARTS%">on-brand bar charts</a>: gray for context, color for the point.</p>
{fig:scatter-series-style|Sheets chart editor, Customize tab, series settings for line color, thickness, dash type, opacity and point size; the chart shows a thick solid brand-colored series and a thin dashed gray series|Customize &rsaquo; Series. One series in color, the rest in gray. Mockup.}
<p>In practice that means three treatments. The series the slide is about gets the brand color, a solid line, a heavier weight and larger points. Comparison series go gray, thinner and dashed. Anything that&rsquo;s only there as background gets a lower opacity, and it&rsquo;s worth asking whether it needs to be there at all.</p>
<p>To set these, double-click the chart, open <b>Customize</b>, then <b>Series</b>, and pick the series to style. Google&rsquo;s <a href="%U_SCATTER_HELP%">scatter chart help page</a> covers the rest of the editor.</p>

<h2 id="excel">Charts that start in Excel</h2>
<p>If an analyst built the chart in Excel, upload the file and open it in Sheets, and the lines and per-series styles should now come with it. Google&rsquo;s post covers chart types and line styles, though, and says nothing about fonts or colors, so check those yourself after the import.</p>

<h2 id="slides">Getting it into a deck</h2>
<p>Which route you take depends on whether the numbers will move. For an internal review, paste the chart into Slides as a linked chart, and refresh it from <b>Tools &rsaquo; Linked objects</b> when the data changes.</p>
<p>A customer deck is different, because there the chart has to look like the rest of the slide. Redraw it as native shapes so it takes your type and colors. Lines and curves need paths, which means exporting the chart from a tool that writes SVG, bringing it in with SVG to Slides, and adding the labels as text boxes. The <a href="%S_CHARTS%">on-brand charts post</a> walks through it. This is also one step an agent can&rsquo;t do for you, because <a href="/blog/google-slides-mcp-server-ai-agents-shapes">the Slides MCP server has no request for a custom path</a>.</p>

<h2 id="status">What we have tested</h2>
<p>We haven&rsquo;t tried the new scatter types or an Excel round trip yet. The details above come from Google&rsquo;s announcement.</p>

<h2 id="rules">Rules of thumb</h2>
<p>A scatter chart with lines makes two claims, order and continuity. Make sure the data supports both before you draw it.</p>
<ul>
<li><b>Draw lines only when x has an order.</b> Time, size, price, dose.</li>
<li><b>Use straight lines unless the data is continuous.</b> Smooth lines invent values between your points.</li>
<li><b>Color one series.</b> Gray and dash the rest.</li>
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
    dek="Meet can now hand the file you're presenting to everyone watching, fix their access mid-call, and make a short AI video recap afterward. What you present, and where the recording goes, are now decisions you make before the call.",
    desc="Google Meet now lets presenters share the link to the Docs, Sheets or Slides file on screen and update its access, and makes AI video recaps of recorded meetings. How to use both on sales calls without sending the wrong deck.",
    hero=("hero-meet-after", "Google Meet presentation with a file chip offering viewers the link to the deck on screen"),
    og="og-meet-after.png",
    tldr=[
        "The file you present in Meet is now a file the room can open. Present a customer copy, never the working deck.",
        "Since November 19, the presentation toolbar can <b>share the file&rsquo;s link once</b>, <b>always share file links</b>, or <b>update file access</b>. It&rsquo;s off by default, and sharing a link doesn&rsquo;t change Drive permissions. Only Update file access does.",
        "Since December 3, a meeting recorded with Take notes for me on gets a short <b>AI-narrated video recap</b>, built with Vids. It covers English meetings only at launch.",
        "The recap follows the recording&rsquo;s sharing, so check who can see the recording before an external call.",
    ],
    body="""
<p>Think about the deck you presented on your last demo call. It was probably the working copy, with speaker notes, a hidden slide or two, open comment threads and the pricing slide you skipped. That was fine while the file only existed on your screen.</p>
<p>It isn&rsquo;t fine any more. The riskiest file on a sales call used to be the follow-up you sent afterward. Now it&rsquo;s the one you present, because Meet can hand it to everyone watching.</p>

<h2 id="links">Deck links from the toolbar</h2>
<p>Google <a href="%U_MEET_LINKS%">added three controls</a> to the presentation toolbar for when you present a Docs, Sheets or Slides file in Meet:</p>
<ul>
<li><b>Share file link</b> posts the link to the meeting chat once and shows viewers a file chip in their presentation controls.</li>
<li><b>Always share file links</b> does the same for every file you present, in every meeting, until you turn it off.</li>
<li><b>Update file access</b> changes the file&rsquo;s Drive permissions without leaving Meet.</li>
</ul>
<p>All of this is off by default, and the difference between the first two controls and the third is the one to remember. Sharing a link doesn&rsquo;t change who can open the file. Google is explicit about that, so a viewer without access sees a link they can&rsquo;t open until you use Update file access. The link is the address. Update file access is what lets them in.</p>
{fig:meet-share-menu|Google Meet presentation toolbar menu showing Share file link, Always share file links and Update file access, over a deck titled customer copy|The three options while presenting. Mockup.}

<h2 id="copy">Present the customer copy</h2>
<p>This changes what you should put on screen. A working deck carries speaker notes, hidden slides, open comments and the pricing slide you skipped, and one click now puts all of it in the prospect&rsquo;s hands. So before the call, make a copy for the customer and delete the speaker notes, hidden slides and comments from it. Present that copy, and name it so nobody can mistake it for the original: &ldquo;Relay for Northwind (customer copy)&rdquo;.</p>
<p>When you do update access, give view access, not comment or edit. And if you ever present internal files in external meetings, leave <b>Always share file links</b> off. It applies to every meeting, and it can&rsquo;t tell an internal meeting from an external one.</p>

<h2 id="recap">Video recaps</h2>
<p>The second change is newer. When a meeting is recorded and Take notes for me is on, Google <a href="%U_MEET_RECAP%">now makes a short video recap</a>: an AI-narrated summary, built with Google Vids from the notes and the recording. A link to it appears in the post-meeting email, the Calendar event, the Chat recap and the notes document, and the file itself is saved in Drive.</p>
<p>For sales, the detail that matters is sharing. A recap follows the recording&rsquo;s retention and default sharing, which means anyone who can see the recording can see the recap. The meeting owner can trim clips and adjust scenes in Vids before anyone else opens it. Recaps are on by default whenever both features are on, and you can turn them off for a single meeting.</p>
<p>There are limits at launch. Recaps only cover meetings in English, Vids has to be on for the organizer, and admin settings for the feature don&rsquo;t arrive until early 2027.</p>
<p>So for an external call, decide before you start. If the recording will be shared with the prospect, the recap will be too. Watch it before it travels, and trim anything you wouldn&rsquo;t put in a follow-up email.</p>

<h2 id="pack">The post-call pack</h2>
{fig:meet-after-pack|Diagram: deck link, video recap and Gemini notes feed a follow-up email and an objection log|What goes out, and what stays in. Decided before the call.}
<p>Put together, a call now produces three things, and only two of them should leave the company. The deck link goes out with the follow-up, and so does the trimmed recap if it helps. The notes stay internal, where they feed the objection log from <a href="%S_MEET%">finding the slides that draw objections</a>. That log now gets the slide screenshot and, where it helps, a recap to watch.</p>

<h2 id="status">What we have tested</h2>
<p>We haven&rsquo;t tried file links or video recaps yet. Everything above about both features comes from Google&rsquo;s announcements. Per Google, video recaps are available on Business and Enterprise Standard and Plus, Google AI Pro and Ultra, Frontline Plus, Google AI Pro for Education, AI Expanded Access and AI Ultra Access.</p>

<h2 id="rules">Rules of thumb</h2>
<p>The short version: present a file you&rsquo;d be happy to send, and know where the recording goes before the call starts.</p>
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
