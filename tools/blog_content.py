"""Blog posts for svgslid.es/blog. Body is hand-written HTML; md is the agent twin.

Figures use {fig:name|alt|caption} placeholders, expanded by build_site.py into
<figure><picture>webp+png</picture><figcaption> with intrinsic width/height.
"""

HELP = "https://support.google.com/docs/answer/1663349"
WB_BEFORE = "https://web.archive.org/web/20261005194616/https://support.google.com/docs/answer/1663349?rd=1&visit_id=639268263719815361-3052973569"
WB_AFTER = "https://web.archive.org/web/20261012192940/https://support.google.com/docs/answer/1663349?hl=enGoogle:"
WB_INDEX = "https://web.archive.org/web/2026*/https://support.google.com/docs/answer/1663349*"
LINE_2019 = "https://workspaceupdates.googleblog.com/2019/09/line-spacing-docs-slides.html"
MERAKI = "https://merakitheory.com/google-slides-letter-spacing"

POSTS = [
    {
        "slug": "letter-spacing-google-slides",
        "date": "2026-11-07",
        "date_h": "Nov 7, 2026",
        "updated_h": "Dec 5, 2026",
        "read": "4 min read",
        "jump": ("docs", "<b>Skip ahead:</b> the Google help-center change that points to letter spacing in Docs"),
        "kicker": "New in Slides",
        "title": "Letter Spacing in Google Slides: How to Use the New Tracking Control",
        "h1": "Google Slides finally does letter spacing. Most text shouldn&rsquo;t use it.",
        "dek": "Slides now has a letter spacing control, with a toolbar button, four presets and custom values in points. It helps capitals and big headlines. Almost everything else should stay at 0.",
        "desc": "Google Slides now has letter spacing (tracking): a toolbar button and Format › Text › Letter spacing, with presets and custom values. Where to use it, where not to, and why Docs looks next.",
        "hero": ("hero-letter-spacing", "Close-up of the new Letter spacing button in the Google Slides toolbar, with cursor and tooltip"),
        "og": "og-letter-spacing.png",
        "tldr": [
            "Use letter spacing on <b>all caps</b> and <b>large headlines</b>, and leave body text at 0, because fonts are already spaced for reading sizes.",
            "Letter spacing is <b>tracking</b>: the same extra space after every letter in a selection. Kerning and leading are different controls.",
            "It&rsquo;s the <b>|A|</b> button next to line spacing, and <b>Format › Text › Letter spacing</b>. The presets are 6, 3, 0 and &minus;1.5, and custom values are in points.",
            "Google&rsquo;s Docs help center documented the same control by Oct 12, 2026, but the Docs editor didn&rsquo;t have it when we checked on Nov 7.",
        ],
        "body": f"""
<p>People asked for letter spacing in Slides for years, mostly to fix headlines that looked typed rather than set. Now that it&rsquo;s here, the most useful thing to know is where not to use it.</p>
<p>Slides has a letter spacing control in the toolbar and in the Format menu. <a href="{MERAKI}">Meraki Theory</a>, a presentation design agency, wrote about it first, on Oct 18, 2026, and their guide includes a workaround for accounts that don&rsquo;t have the control yet.</p>

<h2 id="tracking">Tracking, kerning and leading</h2>
<p>Three spacing ideas get confused, and only one of them is new. <i>Tracking</i> adds or removes the same space after every letter in a selection. That&rsquo;s the new control, which Google calls <i>letter spacing</i>. <i>Kerning</i> adjusts the gap between one specific pair of letters, like <i>AV</i>. The font defines it, and Slides doesn&rsquo;t expose it. <i>Leading</i> is the space between lines, which in Slides is the line spacing button next door.</p>
{{fig:tracking-kerning-leading|Diagram comparing tracking, kerning and leading|Tracking applies to a whole run. Kerning is per pair. Leading is vertical.}}
<p>So if a brand guide says &ldquo;track +50&rdquo;, this is the control it means. The units differ, though, which the section after next explains.</p>

<h2 id="where">Where it lives</h2>
<p>Select some text, or click the edge of a text box to select all of it. The button sits between line spacing and bullets.</p>
{{fig:toolbar-letter-spacing|The Letter spacing button in the Google Slides toolbar with its tooltip|Toolbar: the |A| button, tooltip &ldquo;Letter spacing&rdquo;.}}
<p>The same presets are also under <b>Format › Text › Letter spacing</b>.</p>
{{fig:format-text-letter-spacing|Format menu, Text submenu, Letter spacing submenu showing 6, 3, 0, -1.5 and Custom spacing|Format › Text › Letter spacing.}}

<h2 id="presets">Points, not percentages</h2>
<p>Positive values open text up, and negative values pull it in. Four presets cover most jobs:</p>
{{fig:letter-spacing-presets|Letter spacing menu with presets 6, 3, 0 and -1.5, each annotated with a use case|What we use each preset for.}}
<p><b>Custom spacing</b> takes any value, including decimals and negatives. The dialog shows no unit, but the value is in points, and that has a consequence. A fixed amount of space is a bigger share of a small letter than of a large one, so +3 on 10 pt type is far more visible than +3 on 60 pt type. Brand guides usually give tracking in thousandths of an em, which scales with the type size. So convert per size, rather than copying the number across.</p>
{{fig:custom-letter-spacing|Custom letter spacing dialog with a value of 4 entered|Custom spacing: type a value, click Apply.}}
<p><b>Update, Nov 14:</b> letter spacing survives PDF export exactly, kerning included. <a href="/blog/letter-spacing-google-slides-pdf-export">We tested 10 fonts at six sizes</a>.</p>

<h2 id="tips">Where it helps</h2>
<p>The best use of the control is all caps. Capitals are designed to sit next to lowercase letters, so when they&rsquo;re set on their own they look cramped, and a little space fixes it.</p>
{{fig:caps-0-vs-3|QUARTERLY REVIEW at 0 letter spacing versus +3|All caps at 0 and at +3. The tracked version reads calmer.}}
<p>Big headlines need the opposite. Display sizes look loose at the default spacing, and a small negative value makes a headline look set rather than typed.</p>
{{fig:headline-0-vs-neg|Revenue is up 42% at 0 letter spacing versus -1.5|A display headline at 0 and at &minus;1.5. Subtle up close, obvious from the back of the room.}}
<p>Both cases follow one general rule: the bigger the type, the tighter, and the smaller, the looser.</p>

<h2 id="hurts">Where it hurts</h2>
<p>The control also hurts in three places. Body text is the first. Fonts are already spaced for reading sizes, and tracked paragraphs read more slowly. Fitted text boxes are the second, because a positive value widens every line, so text that fit at 0 can wrap differently or spill out of its box. The third is mixed values: three slightly different spacings on three slides look like mistakes, so pick one value per role.</p>
<p>Whatever you set, check it in Present mode. Spacing that looks right at 50% zoom can look different full screen.</p>

<h2 id="how">Step by step</h2>
<ol class="steps">
<li>Select the text, or click the edge of a text box to select all of it.</li>
<li>Click <b>Letter spacing</b> (<b>|A|</b>) in the toolbar, or go to <b>Format › Text › Letter spacing</b>.</li>
<li>Pick <b>6</b>, <b>3</b>, <b>0</b> or <b>&minus;1.5</b>.</li>
<li>Or choose <b>Custom spacing</b>, enter a value and click <b>Apply</b>.</li>
<li>To reset, select the text and choose <b>0</b>.</li>
</ol>

<h2 id="docs">Docs is probably next</h2>
<p>Google hasn&rsquo;t announced letter spacing for Docs. But four pieces of evidence point that way.</p>
<p>The first is that the Docs help center already explains it. Google&rsquo;s Docs article <a href="{HELP}">Change how paragraphs &amp; fonts look</a> has an &ldquo;Adjust letter spacing&rdquo; section covering text, text boxes and tables, with the same toolbar button and menu path as Slides.</p>
{{fig:docs-help-letter-spacing|Docs Editors Help article section titled Adjust letter spacing with steps|The new section in the Docs help article.}}
<p>The second is that the section is new. The Wayback Machine shows it missing on <a href="{WB_BEFORE}">Oct 5, 2026</a> and present on <a href="{WB_AFTER}">Oct 12, 2026</a>, and the July, August and September captures don&rsquo;t have it either. (<a href="{WB_INDEX}">All captures</a>.)</p>
{{fig:wayback-oct5-vs-oct12|Two Wayback Machine snapshots of the help article: Oct 5 without letter spacing, Oct 12 with it|Same article, one week apart.}}
<p>The third is that the editor doesn&rsquo;t have it yet. On Nov 7, 2026, <b>Format › Text</b> in Docs still stopped at Size and Capitalization. That fits a common pattern, in which help articles go up before a staged rollout reaches everyone.</p>
{{fig:docs-format-text-today|Google Docs Format, Text submenu without a Letter spacing option|Google Docs on Nov 7, 2026: no letter spacing in the menu.}}
<p>The fourth is precedent. When Google added custom line spacing in 2019, it <a href="{LINE_2019}">shipped to Docs and Slides together</a>.</p>
<p>Taken together, that&rsquo;s a strong signal, not a promise. We haven&rsquo;t found a Workspace Updates announcement, and we&rsquo;ll update this post when Docs gets the button.</p>

<h2 id="status">What we have tested</h2>
<p>On Nov 7, 2026, we checked the toolbar button, the menu path, the four presets and the custom dialog in Slides, as shown in the figures, and the Format › Text menu in Docs, without the control. On Nov 14, 2026, we tested <a href="/blog/letter-spacing-google-slides-pdf-export">PDF export</a> with 10 fonts at six sizes.</p>

<h2 id="rules">Rules of thumb</h2>
<p>Letter spacing is a finishing tool for a few kinds of text, not a setting for all of it:</p>
<ul>
<li><b>Open up capitals.</b> +3 for eyebrows and labels set in all caps.</li>
<li><b>Tighten display headlines.</b> &minus;1.5 at large sizes, never on body text.</li>
<li><b>Set one value per role.</b> Then check line breaks in Present mode.</li>
</ul>
""",
        "sources": [
            ("How to Change Letter Spacing in Google Slides (Meraki Theory, Oct 18, 2026)", MERAKI),
            ("Change how paragraphs & fonts look (Google Docs Editors Help)", HELP),
            ("Wayback Machine capture, Oct 5, 2026 (no letter spacing)", WB_BEFORE),
            ("Wayback Machine capture, Oct 12, 2026 (letter spacing present)", WB_AFTER),
            ("Better line spacing support for branding in Google Docs and Slides (Sept 2019)", LINE_2019),
        ],
    },
]

from blog_collateral import POST as _COLLATERAL
from blog_collateral2 import POST as _COLLATERAL2
POSTS.insert(0, _COLLATERAL)
POSTS.insert(0, _COLLATERAL2)
from blog_pdf_spacing import POST as _PDF_SPACING
POSTS.insert(0, _PDF_SPACING)

import blog_appscript  # noqa: F401  (appends to blog_workspace.POSTS)
import blog_aeo  # noqa: F401  (Dec 10 answer posts; appends to blog_workspace.POSTS)
import blog_dec19  # noqa: F401  (Dec 15-19 posts on December Workspace releases)
from blog_workspace import POSTS as _WORKSPACE
POSTS.extend(_WORKSPACE)
_PRODUCT = {"letter-spacing-google-slides": "slides", "letter-spacing-google-slides-pdf-export": "slides", "google-slides-collateral-messaging-sheet-gemini": "slides",
            "messaging-workshop-brand-style-sheet-google-sheets": "forms"}
_REL = {"letter-spacing-google-slides": ["letter-spacing-google-slides-pdf-export", "on-brand-charts-google-slides", "native-ui-mockups-google-slides"],
        "google-slides-collateral-messaging-sheet-gemini": ["audit-gemini-whole-deck-edits-google-slides", "competitor-matrix-google-sheets-gemini-citations", "workspace-studio-shared-files-messaging-flow"],
        "messaging-workshop-brand-style-sheet-google-sheets": ["gemini-skills-messaging-recipes", "sales-enablement-quiz-google-forms", "native-ui-mockups-google-slides"]}
for _p in POSTS:
    _p.setdefault("product", _PRODUCT.get(_p["slug"]))
    _p.setdefault("related", _REL.get(_p["slug"], []))
    if _p["slug"] == "messaging-workshop-brand-style-sheet-google-sheets":
        _p.setdefault("order", 1)
POSTS.sort(key=lambda p: (p["date"], p.get("order", 0)), reverse=True)

# The four hand-built posts get the same generated markdown twin as the rest, so it can't drift from the HTML.
from blog_workspace import _md as _auto_md
for _p in POSTS:
    if _p["slug"] in ("letter-spacing-google-slides", "letter-spacing-google-slides-pdf-export",
                      "google-slides-collateral-messaging-sheet-gemini", "messaging-workshop-brand-style-sheet-google-sheets"):
        _p["md"] = _auto_md(_p)


# Search-result title and description, where the on-page ones run past what
# Google shows (~60 chars / ~155 chars). The headline and dek on the page are unchanged.
_META = {
    "insert-svg-google-slides-every-method": ("Insert an SVG into Google Slides: Every Method Compared", "Google Slides has no SVG import. Every route compared, from PNG and EMF to PowerPoint and Chrome extensions, by what stays editable and what it costs."),
    "google-slides-shape-features": ("Google Slides Shape Features: What It Can and Can't Do (2026)", "Does Google Slides have edit points, layers, merge shapes or an eyedropper? A dated list of what Slides does with shapes in December 2026."),
    "chrome-extension-vs-add-on-google-slides": ("Can a Chrome Extension Edit Google Slides? Extensions vs Add-ons", "Chrome extensions and Google Slides add-ons both add tools to Slides, by different routes. Where each runs, what it can draw, what it asks permission for."),
    "powerpoint-shape-tools-google-slides": ("PowerPoint Shape Tools in Google Slides: Equivalents and Gaps", "Merge Shapes, Edit Points, Selection Pane and Convert to Shape in Google Slides: what has an equivalent, what doesn't, and how to fill each gap."),
    "svg-not-working-google-slides": ("SVG Not Working in Google Slides? Causes and Fixes", "Why an SVG won't go into Google Slides, turns blurry, arrives black or loses its text, masks or gradients, and how to fix each symptom."),
    "google-slides-text-spacing-kerning-line-paragraph": ("Google Slides Text Spacing: Letter, Line, Paragraph, Kerning", "Where letter spacing, line spacing and paragraph spacing live in Google Slides, their units, why kerning has no control, and how to match a brand guide."),
    "native-ui-mockups-google-slides": (None, "Replace product screenshots in Google Slides with UI mockups made of native shapes and live text: built in Figma, brought in as SVG, kept in a library deck."),
    "messaging-workshop-brand-style-sheet-google-sheets": ("Messaging Workshop in Google Forms, Brand Style Sheet in Sheets", "Run a messaging workshop as a Google Form, turn the answers into a five-level messaging architecture, and keep fonts, colors and voice in Google Sheets."),
    "google-slides-collateral-messaging-sheet-gemini": (None, "Gemini in Google Slides can now edit a whole deck from one prompt. Pair it with a messaging sheet, real page sizes, slot tags, copy rules and a starter pack."),
    "letter-spacing-google-slides-pdf-export": ("Google Slides Letter Spacing in PDF Export: Tested on 10 Fonts", "We tested Google Slides letter spacing in PDF export across 10 Google Fonts and six sizes. Tracking and kerning carry over exactly. Three things do change."),
    "letter-spacing-google-slides": (None, "Google Slides now has letter spacing (tracking): a toolbar button and Format › Text › Letter spacing, with presets and custom values. How to use it well."),
    "audit-gemini-whole-deck-edits-google-slides": (None, "Gemini can now edit a whole Google Slides deck from one prompt. An Apps Script snapshots every object before and after, and diffs the two in Google Sheets."),
    "competitor-matrix-google-sheets-gemini-citations": ("Competitor Matrix in Google Sheets Where Every Cell Cites a Source", "Build a competitor matrix in Google Sheets with Fill with Gemini's cell-level web citations: one row per claim, a checked-on date and a staleness flag."),
    "on-brand-charts-google-slides": (None, "Make Google Slides charts match your brand: when to link a Sheets chart, and when to draw it as native shapes, by script or with SVG to Slides."),
    "workspace-studio-shared-files-messaging-flow": ("Workspace Studio Won't Run on Shared Files: Design Around It", "Workspace Studio flows fail on shared drives, shared folders and IMPORTRANGE. A two-sheet pattern mirrors a shared messaging sheet to a private one."),
    "gemini-skills-messaging-recipes": (None, "Package product marketing copy rules as reusable Gemini skills in Google Workspace, invoked with @ in Docs and Slides. What changes for Gems and Studio."),
    "customer-proof-points-expiry-google-sheets": (None, "A Google Sheets proof library for customer logos, quotes and case studies, with permission scope, expiry dates and a flow that warns before one expires."),
    "google-meet-notes-screenshots-slide-objections": (None, "Google Meet's Take notes for me now embeds slide screenshots. Log sales call objections per slide in Google Sheets and find the slides that need work."),
    "sales-enablement-quiz-google-forms": (None, "Turn approved messaging into a Google Forms quiz for sales enablement, with Gemini quiz generation or an Apps Script that uses retired lines as wrong answers."),
    "share-competitor-matrix-sheets-canvas-link": ("Share a Competitor Matrix With a Published Sheets Canvas", "Publish a Google Sheets canvas to its own read-only link and audience: the whole company sees confirmed competitor data, the source sheet stays private."),
    "apps-script-for-gtm-part-2": ("Apps Script for GTM, Part 2: Gemini, APIs, Chat, Web Apps", "Write Apps Script with Gemini in the editor, review it block by block, then pull CRM data, post to Google Chat, draft copy to a budget and publish a web app."),
    "ai-image-text-google-slides-editable": ("AI Image Text in Google Slides: Why It Still Isn't Editable", "Google Pics now renders clean text in AI images. Why headlines, numbers and logos still belong in Google Slides text boxes and shapes, not in the picture."),
    "battlecard-site-gemini-notebook": ("Build a Battlecard Site with Gemini Notebook", "Use Gemini Notebook's interactive sites to turn checked competitive research into a battlecard for sales: which sources to load, the prompt, what to check."),
    "google-docs-captions-cross-references-word-compare": ("Google Docs Captions, Cross-References and Word Compare", "Google Docs now numbers figures, keeps cross-references current and compares Word files without converting. How to use both on a solution brief."),
    "google-slides-mcp-server-ai-agents-shapes": ("Google Slides MCP Server: What AI Agents Can Draw", "The Google Slides MCP server lets AI agents add preset shapes, lines, tables, text and images, not custom vector paths. Split the work with SVG to Slides."),
    "scatter-chart-lines-excel-google-sheets-slides": ("Google Sheets Scatter Charts with Lines, From Excel to Slides", "Google Sheets adds scatter charts with straight and smooth lines and per-series styling; Excel import keeps the lines. When to use them, how to style them."),
    "google-meet-demo-call-deck-link-video-recap": ("Google Meet Deck Links and Video Recaps After a Demo Call", "Google Meet now shares the link to the presented deck and makes AI video recaps. How to use both on sales calls without sending the wrong file."),
    "remove-image-background-google-slides": ("How to Remove an Image Background in Google Slides (2026)", "Remove an image background in Google Slides with Remove background or Google Pics on Nano Banana 3, a free route, and why logos should be vectors."),
    "html-files-google-drive-preview-sites": ("HTML Files in Google Drive: Preview, Share, Publish", "Google Drive now previews HTML files as working pages and opens them in Google Sites. We tested what loads (inline SVG, scripts) and what doesn't."),
    "google-vids-one-pager-pitch-video": ("Turn a One-Pager into a Pitch Video with Google Vids", "Google Vids turns a Doc or PDF into a pitch, summary or how-to video of 30 seconds to 3 minutes. Keep the script on approved messaging."),
    "localize-one-pager-google-slides": (None, "A Sheets-first way to localize Google Slides one-pagers and decks: a budget per slot per language, AI translations held to it, and a fit check."),
}
# Search titles kept to about 60 characters, so Google shows them whole.
_SHORT = {
    "google-slides-shape-features": "Google Slides Shape Features: What It Can and Can't Do",
    "chrome-extension-vs-add-on-google-slides": "Can a Chrome Extension Edit Google Slides?",
    "powerpoint-shape-tools-google-slides": "PowerPoint Shape Tools in Google Slides: What's Missing",
    "scatter-chart-lines-excel-google-sheets-slides": "Google Sheets Scatter Charts with Lines, Excel to Slides",
    "letter-spacing-google-slides-pdf-export": "Google Slides Letter Spacing in PDF: Tested on 10 Fonts",
    "apps-script-for-gtm-part-1": "Apps Script for GTM: 5 Scripts for Product Marketers",
    "messaging-workshop-brand-style-sheet-google-sheets": "Messaging Workshop in Forms, Brand Style Sheet in Sheets",
    "google-slides-collateral-messaging-sheet-gemini": "Update Slides Collateral From One Messaging Sheet",
    "letter-spacing-google-slides": "Letter Spacing in Google Slides: The New Tracking Control",
    "audit-gemini-whole-deck-edits-google-slides": "Audit Gemini's Whole-Deck Edits in Google Slides",
    "competitor-matrix-google-sheets-gemini-citations": "Competitor Matrix in Google Sheets With Cited Sources",
    "on-brand-charts-google-slides": "On-Brand Charts in Google Slides, From Sheets Data",
    "gemini-skills-messaging-recipes": "Turn Messaging Recipes into Gemini Skills",
    "google-meet-notes-screenshots-slide-objections": "Find the Slides That Draw Objections With Meet Notes",
    "localize-one-pager-google-slides": "Localize a Google Slides One-Pager Without Breaking It",
}
_META["apps-script-for-gtm-part-1"] = (None, "Five Google Apps Script recipes for product marketing: a copy-length formula, a deck per account, Gmail drafts, a Monday digest and an edit log.")
META = {p["slug"]: (_SHORT.get(p["slug"]) or (_META.get(p["slug"], (None, ""))[0]) or p["title"], _META.get(p["slug"], (None, p["desc"]))[1])
        for p in POSTS if p["slug"] in _META or p["slug"] in _SHORT}


# Two lanes on the blog index. "design" is the search-acquisition lane (Slides
# graphics, type and layout, where SVG to Slides is part of the workflow);
# everything else is the wider Workspace-for-product-marketing lane.
LANES = [
    ("design", "Google Slides design and vector graphics",
     "Graphics, type and layout inside Google Slides, and getting vector artwork in.",
     ["insert-svg-google-slides-every-method", "google-slides-shape-features", "chrome-extension-vs-add-on-google-slides",
      "powerpoint-shape-tools-google-slides", "svg-not-working-google-slides", "google-slides-text-spacing-kerning-line-paragraph",
      "letter-spacing-google-slides-pdf-export", "native-ui-mockups-google-slides", "on-brand-charts-google-slides", "letter-spacing-google-slides",
      "ai-image-text-google-slides-editable", "remove-image-background-google-slides", "google-slides-mcp-server-ai-agents-shapes", "scatter-chart-lines-excel-google-sheets-slides"]),
    ("pmm", "Product marketing in Google Workspace",
     "Sheets, Slides, Forms and Gemini setups that keep messaging and collateral current.", None),
]

def lane_of(slug):
    for key, _t, _d, slugs in LANES:
        if slugs and slug in slugs:
            return key
    return LANES[-1][0]

def uses_product(p):
    """Show the SVG to Slides call to action only where the post's workflow uses it."""
    text = p.get("md", "") + p.get("body", "")
    return "SVG to Slides" in text
