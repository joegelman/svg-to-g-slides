"""Dec 15-19, 2026: three answer posts built on Google Workspace releases from December 8-17.

- Google Pics on Nano Banana 3 (Dec 8) and Remove background in Slides
- HTML preview in Google Drive and Edit with Google Sites (Dec 10), with our own preview test (Dec 19)
- Google Vids Docs and PDF to video (Dec 17)

Same shape as blog_aeo.py: each post carries a `faq` list that renders as a Questions
section and as FAQPage JSON-LD. Claims stay inside the linked sources and our own test.
"""
from blog_aeo import table
from blog_workspace import post

# Google sources
U_PICS_NB3 = "https://workspaceupdates.googleblog.com/2026/12/google-pics-upgrades-to-nano-banana-3-with-layer-editing-one-click-image-tools-and-visual-inspiration.html"
U_PICS_SLIDES = "https://support.google.com/docs/answer/17499039"
U_PICS_AVAIL = "https://support.google.com/docs/answer/17256710"
U_RMBG = "https://support.google.com/docs/answer/14665097"
U_RMBG_LABS = "https://support.google.com/docs/answer/14205477"
U_DRIVE_HTML = "https://workspaceupdates.googleblog.com/2026/12/preview-html-files-natively-in-google-drive.html"
U_TR_SITES = "https://www.techrepublic.com/article/news-google-drive-html-google-sites/"
U_AA_HTML = "https://www.androidauthority.com/google-drive-html-viewing-and-editing-3745382/"
U_VIDS_DOCS = "https://workspaceupdates.googleblog.com/2026/12/turn-google-docs-and-pdfs-into-higher-quality-customizable-videos-with-Google-Vids.html"
U_VIDS_DOCS_HELP = "https://support.google.com/docs/answer/14953386"
U_VIDS_SEP = "https://workspaceupdates.googleblog.com/2026/09/turn-google-docs-pdfs-and-word-files-into-video-summaries-in-Google-Vids.html"
U_VIDS_SLIDES_SCRIPT = "https://workspaceupdates.googleblog.com/2026/04/edit-your-ai-generated-scripts-when-you-convert-slides-to-vids.html"

# Our pages
B = "/blog/"
G_INSERT = "/guides/insert-svg-into-google-slides"
G_LOGOS = "/guides/svg-logos-icons-google-slides"
ICONS = "/icons"
S_AI_TEXT = B + "ai-image-text-google-slides-editable"
S_METHODS = B + "insert-svg-google-slides-every-method"
S_MOCKUPS = B + "native-ui-mockups-google-slides"
S_BATTLE = B + "battlecard-site-gemini-notebook"
S_CANVAS = B + "share-competitor-matrix-sheets-canvas-link"
S_P1 = B + "google-slides-collateral-messaging-sheet-gemini"
S_QUIZ = B + "sales-enablement-quiz-google-forms"
S_MEET = B + "google-meet-demo-call-deck-link-video-recap"
S_LOC = B + "localize-one-pager-google-slides"

TM = ('<p style="font-size:14px;color:var(--mute)">We make SVG to Slides, which is named in this post. Google Slides, Google Drive, Google Sites, '
      'Google Docs, Google Vids, Google Pics, Google Workspace and Gemini are trademarks of Google LLC.</p>')


def aeo(faq, body, **kw):
    qa = "".join(f"<h3>{q}</h3>\n<p>{a}</p>\n" for q, a in faq)
    kw["body"] = body + f'\n<h2 id="faq">Questions</h2>\n{qa}' + TM
    kw["faq"] = faq
    post(**kw)


# ====================================================================== 1. Remove an image background (Dec 15)
ROUTES = table(
    ["Route", "Where", "What you need", "What you get"],
    [["<b>Remove background</b>", "Select the image, then <b>Edit image › Remove background</b>, or right-click it", "An eligible Gemini plan, on a computer", "The same picture, background gone"],
     ["Google Pics inside Slides", "Select the image, click <b>Edit image</b>, edit in Pics, then <b>Replace image</b>", "A plan that includes Pics", "An edited picture: background, objects, layers"],
     ["An outside remover", "Cut the image out elsewhere, then insert the PNG", "Any Slides account", "A PNG with a transparent background"],
     ["A vector file", "Convert the SVG into shapes", "The logo or icon as an SVG", "Native shapes, with no background at all"]])

aeo(
    slug="remove-image-background-google-slides",
    product="slides",
    date="2026-12-15", date_h="Dec 15, 2026",
    kicker="Images in Slides",
    title="How to Remove an Image Background in Google Slides",
    h1="A cut-out is still a picture",
    dek="Google Slides removes an image&rsquo;s background in one click, and Google Pics, now on Nano Banana 3, can pull objects into layers. Both leave you with a picture on a transparent background. For a product photo that&rsquo;s what you want. For a logo or an icon it isn&rsquo;t.",
    desc="How to remove an image background in Google Slides: Remove background, Google Pics with Nano Banana 3 layers, a free route for any account, and why logos should be vectors instead.",
    hero=("hero-rmbg", "Three routes to a transparent background in Google Slides, and a fourth for logos that converts the file to shapes"),
    og="og-rmbg.png",
    tldr=[
        "In Google Slides, select the image and choose <b>Edit image › Remove background</b>, or right-click it. The command needs an eligible Gemini plan and a computer.",
        "On December 8, Google Pics moved to Nano Banana 3, which adds layer editing, one-click object removal and background removal. Google says most editing features also work inside Slides.",
        "Without a Gemini plan, cut the image out in another tool and insert the PNG. Slides keeps its transparency.",
        "Every route gives you a picture. A logo or an icon should be a vector converted into shapes, which has no background to remove.",
    ],
    body=f"""
<p>The product shot arrives on a white background, and the slide is dark navy. Placed as it is, the photo sits in a white box that looks like a mistake. So you want the background gone, and in Google Slides that now takes one click, if your plan includes it.</p>
<p>On December 8, Google <a href="{U_PICS_NB3}">upgraded Google Pics to Nano Banana 3</a>. Pics is Workspace&rsquo;s image editor, and it opens inside Slides when you edit an image. The upgrade adds <i>editing with layers</i>, which turns objects in a picture into layers you can move, resize, rotate and crop before they&rsquo;re blended back into the scene. It also adds one-click removal or replacement of objects, and one-click background removal that isolates the subject on a transparent background.</p>

<h2 id="routes">Four routes</h2>
<p>There are three ways to cut a picture out in Slides, and a fourth that applies when the picture shouldn&rsquo;t be a picture at all:</p>
{ROUTES}
<p>The first route is the quickest. Google&rsquo;s help page for <a href="{U_RMBG}">removing image backgrounds</a> puts it under <b>Edit image</b> on a selected image, and it works the same way in Google Drawings and Google Vids. It needs an eligible Google Workspace or Google AI subscription. If the command doesn&rsquo;t appear, that&rsquo;s the likely reason, not a fault in the image.</p>
<p>Pics goes further. According to Google&rsquo;s help page on <a href="{U_PICS_SLIDES}">editing Slides images with Google Pics</a>, clicking <b>Edit image</b> opens Pics within Slides. You can minimize it and keep working on the slide while an image is generated, and <b>Replace image</b> puts the result back on the slide.</p>

<h2 id="nb3">What Nano Banana 3 changes, and where</h2>
<p>Google&rsquo;s post says the full set of new features is in the Pics app and its Drive integration, and that most editing features also work in the Slides and Docs integrations. It doesn&rsquo;t say which ones, so expect to find a feature in Pics before you find it in Slides.</p>
<p>Three more limits come from the same post. The new features are in English for now, with more languages promised. Rollout began on December 8 for Rapid Release domains and on December 15 for Scheduled Release domains, with features visible within 1 to 3 days. And the upgrade is limited to Business Standard and Plus, Enterprise Standard and Plus, Google AI Pro and Ultra, Google AI Pro for Education and AI Expanded Access.</p>
<p>Layers matter most for composite images. Say you have a photo of a laptop on a desk and want the laptop moved left to make room for a headline. Before, that meant a new image or a prompt and some luck. With layers, you move the laptop as its own object and Pics blends it back with shadows and lighting that match.</p>

<h2 id="picture">Why a cut-out is still a picture</h2>
<p>Whichever route you take, the result is still a picture. It&rsquo;s made of pixels, so it blurs when you enlarge it past its size, and you can&rsquo;t recolor one part of it. That&rsquo;s fine for photos of people and products, which are pictures anyway.</p>
<p>It&rsquo;s the wrong tool for a logo, an icon or a diagram on a white background. Removing the background leaves the logo as pixels, with whatever edge the model drew around it, and no way to turn it white for a dark slide. The better fix is upstream: get the logo as an SVG and convert it into Slides&rsquo; native shapes, which have no background to remove. Our guide to <a href="{G_LOGOS}">logos and icons in Google Slides</a> covers where to find the file, and <a href="{S_METHODS}">every way to insert an SVG</a> compares the conversion routes.</p>
<p>The same split applies to words. Pics can now render clean text in an image, but a headline in a picture can&rsquo;t be edited, found or translated. See <a href="{S_AI_TEXT}">why AI image text still isn&rsquo;t editable</a>.</p>

<h2 id="undo">Keep the original</h2>
<p>One detail is easy to miss. Google&rsquo;s help for the experimental version of the feature says an image whose background was removed <a href="{U_RMBG_LABS}">can&rsquo;t be restored with Reset image</a>. Undo or version history brings the original back. If you might want the background again, duplicate the image or the slide before you remove it.</p>

<h2 id="tested">What we have tested</h2>
<p>We haven&rsquo;t tried Nano Banana 3 or Remove background for this post. The steps and limits come from Google&rsquo;s announcement and help pages. That an SVG converted into shapes has no background is how SVG to Slides works: each path becomes a shape, and the empty space around it stays empty.</p>

<h2 id="rules">Rules of thumb</h2>
<p>Cut-outs go well when you decide first whether the thing should be a picture at all:</p>
<ul>
<li><b>Cut out photos, not logos.</b> A logo should arrive as a vector.</li>
<li><b>Duplicate before you remove.</b> Reset image won&rsquo;t bring the background back.</li>
<li><b>Check the edge at full size.</b> A cut-out that looks clean in a thumbnail can show a halo on a projector.</li>
</ul>
""",
    faq=[
        ("How do I remove the background from an image in Google Slides?",
         "Select the image, then click Edit image and choose Remove background. You can also right-click the image. The command needs an eligible Gemini plan in Google Workspace or a Google AI subscription, on a computer."),
        ("Why don't I see Remove background in Google Slides?",
         "Usually because your plan doesn't include it, or because you're on a phone or tablet. On a free account, remove the background in another tool, save a PNG with transparency and insert that instead."),
        ("Can Google Pics remove backgrounds inside Google Slides?",
         "Yes. Click an image and choose Edit image to open Pics inside Slides, edit it, then click Replace image. Pics on Nano Banana 3 adds one-click background removal and layer editing, and Google says most of its editing features work inside Slides."),
        ("Should I remove the background from a logo in Google Slides?",
         "Better not. Removing the background leaves the logo as a picture that blurs when enlarged and can't be recolored. Get the logo as an SVG and convert it into native shapes, which have no background at all."),
    ],
    sources=[("Google Pics upgrades to Nano Banana 3 (Google Workspace Updates, Dec 8, 2026)", U_PICS_NB3),
             ("Edit your Slides images with Google Pics (Google Docs Editors Help)", U_PICS_SLIDES),
             ("Google Pics availability (Google Docs Editors Help)", U_PICS_AVAIL),
             ("Remove image backgrounds in Google Drawings, Slides & Vids (Google Docs Editors Help)", U_RMBG),
             ("Remove image backgrounds (Workspace Experiments help)", U_RMBG_LABS)],
    related=["ai-image-text-google-slides-editable", "insert-svg-google-slides-every-method", "native-ui-mockups-google-slides"],
)


# ====================================================================== 2. HTML files in Drive and Sites (Dec 17)
TEST = table(
    ["What the page tried", "In Drive&rsquo;s preview"],
    [["Inline <code>&lt;svg&gt;</code> graphic", "Rendered"],
     ["Image embedded as a data URI", "Rendered"],
     ["Script driving a slider and a live total", "Ran: the total updated as we dragged"],
     ["<code>localStorage</code>", "Available"],
     ["Web font from Google Fonts", "Loaded"],
     ["Image from our own site, by full URL", "Didn&rsquo;t load"],
     ["Image beside the file in the same folder", "Didn&rsquo;t load"],
     ["<code>fetch()</code> to our own site", "Failed with a TypeError"]])

aeo(
    slug="html-files-google-drive-preview-sites",
    product="drive",
    date="2026-12-17", date_h="Dec 17, 2026",
    kicker="HTML in Drive",
    title="HTML Files in Google Drive: Preview, Share and Publish with Sites",
    h1="Drive runs your HTML now. Build it as one file.",
    dek="Google Drive now shows an HTML file as a working page instead of its source, and one click turns it into a Google Sites draft. We uploaded a test page to see what the preview actually loads. Everything inside the file works. Almost nothing outside it does.",
    desc="Google Drive now previews HTML files as working pages and opens them in Google Sites. Our test shows what loads (inline SVG, scripts, data URIs) and what doesn't (linked images).",
    hero=("hero-drive-html", "An HTML one-pager previewed in Google Drive, with checks for what loaded and what didn't"),
    og="og-drive-html.png",
    tldr=[
        "Since December 10, Drive renders HTML files as interactive pages in a secure, isolated preview, which people can view and comment on with the file&rsquo;s Drive permissions.",
        "Google says every asset has to be inside the one file. In our test, inline SVG, data-URI images and scripts worked. Linked images, from the same folder or another site, didn&rsquo;t.",
        "<b>Edit with Google Sites</b> turns the file into a new, private site draft and leaves the original alone. Publish the draft like any other site.",
        "For a one-pager or a calculator, that means inline styles, inline SVG graphics, embedded images and no calls to outside data.",
    ],
    body=f"""
<p>Someone on the team built the launch one-pager as an HTML file, or exported an ROI calculator, or saved a page from an AI tool. Until this month, sharing it from Drive was awkward. Drive opened HTML as source code, so every reviewer had to download the file and open it in a browser, and their comments went to email.</p>
<p>On December 10, Google announced that Drive <a href="{U_DRIVE_HTML}">previews HTML files natively</a>. The file opens as a rendered, interactive page in a secure, isolated preview, and people can view it, share it and comment on it under the same Drive permissions as any other file. The post sets one condition: CSS, scripts and images must all be inside the single file, because relative files and externally hosted resources won&rsquo;t load. The preview is coming to all Workspace customers and personal accounts, in a gradual rollout of up to 15 days.</p>
<p>The same day, Google added a second route. An HTML file in Drive can now be <a href="{U_TR_SITES}">opened in Google Sites</a>: open the file and choose <b>Edit with Google Sites</b>, or right-click it and choose <b>Open with › Google Sites</b>. Sites adds the page to a new, private site draft and leaves the original file as it was. Nobody else sees it until you publish.</p>

<h2 id="tested">What we have tested</h2>
<p>To find where &ldquo;everything inside the file&rdquo; draws its line, we uploaded a test page to Drive on December 19 and opened it in Chrome, on a personal Google account. Each block tried one thing:</p>
{TEST}
<p>Most of that matches Google&rsquo;s rule. The exception is the font. Google&rsquo;s post says externally hosted resources won&rsquo;t load, yet a stylesheet and font from Google Fonts did. Don&rsquo;t build on that. It may be an allowance for Google&rsquo;s own font service, and it may change. The failed <code>fetch()</code> is also ambiguous: the preview may block outside requests, or our server may refuse requests from that origin. Either way, a page that needs live data won&rsquo;t get it.</p>
<p>The toolbar around the preview has a switch between the rendered page and its source, plus <b>Comment</b>, download, full screen, <b>Edit with Google Sites</b> and <b>Share</b>. We opened the Sites route but didn&rsquo;t take a draft through to publishing, so the Sites details here come from Google&rsquo;s announcement as reported.</p>

<h2 id="build">Build the file for the preview</h2>
<p>The rule that follows is simple: if the page needs it, it goes inside the file. Three habits cover most one-pagers.</p>
<p>Put the styles in a <code>&lt;style&gt;</code> block, not a linked stylesheet. Draw graphics as inline <code>&lt;svg&gt;</code>, which stays sharp at any zoom and costs a few hundred bytes for an icon. An <a href="{ICONS}">open-license icon library</a> gives you SVG you can paste straight into the page. And embed photos as data URIs. They make the file larger, but a picture that&rsquo;s a link is a broken image in the preview.</p>
<p>For fonts, list a system fallback even if you load a web font, so the page reads properly if the font is blocked later. And leave out anything that calls an API at view time. A pricing calculator should carry its numbers in the script itself.</p>

<h2 id="which">Drive, Sites or a deck</h2>
<p>The two new routes do different jobs. Drive&rsquo;s preview is for review: the people who already have access open the page and leave comments where they&rsquo;d leave them on a doc. Sites is for publishing, to your organization or beyond, at a site address, with the page editable in the Sites editor.</p>
<p>Neither replaces a deck for a live meeting, and neither replaces a sheet for numbers that change. If the page is a battlecard, compare it with building it as a <a href="{S_BATTLE}">Gemini Notebook site</a>, and if it&rsquo;s a table, a <a href="{S_CANVAS}">published Sheets canvas</a> keeps the source private and the numbers live.</p>

<h2 id="rules">Rules of thumb</h2>
<p>An HTML file behaves in Drive when it depends on nothing outside itself:</p>
<ul>
<li><b>Put everything in the one file.</b> Styles, scripts, graphics and images.</li>
<li><b>Draw graphics as inline SVG.</b> They render, stay sharp and weigh little.</li>
<li><b>Review in Drive, publish from Sites.</b> The preview is for comments, the draft for readers.</li>
</ul>
""",
    faq=[
        ("Can Google Drive open HTML files?",
         "Yes. Since December 2026, Drive on the web renders an HTML file as an interactive page in an isolated preview instead of showing its source. People with access can view it and comment on it. The rollout to all accounts takes up to 15 days."),
        ("Why are images missing from my HTML file in Google Drive?",
         "Drive's preview only loads what is inside the file. Images linked from the same folder or from another site don't load. Embed images as data URIs, or draw graphics as inline SVG."),
        ("Do scripts run in Google Drive's HTML preview?",
         "In our test, yes. A script that drove a slider and a running total worked, and localStorage was available. A fetch() call to an outside site failed, so a page can't load live data."),
        ("Can I publish an HTML file from Google Drive as a website?",
         "Yes, through Google Sites. Open the file in Drive and choose Edit with Google Sites, or Open with › Google Sites. It becomes a new, private site draft, which you publish like any other site. The original file doesn't change."),
    ],
    sources=[("Preview HTML files natively in Google Drive (Google Workspace Updates, Dec 10, 2026)", U_DRIVE_HTML),
             ("Google Drive Update: HTML Files Now Open in Google Sites (TechRepublic)", U_TR_SITES),
             ("Google adds native HTML viewing in Drive and editing in Sites (Android Authority)", U_AA_HTML)],
    related=["battlecard-site-gemini-notebook", "share-competitor-matrix-sheets-canvas-link", "native-ui-mockups-google-slides"],
)


# ====================================================================== 3. One-pager to pitch video in Vids (Dec 19)
CHOICES = table(
    ["Setting", "Options"],
    [["Video type", "Summary, pitch, step-by-step guide, or your document&rsquo;s text as the script"],
     ["Length", "30 seconds, 1 minute, or 2 to 3 minutes"],
     ["Visual style", "3D illustration, graphic pop, mid-century minimalism, or a reference image you upload"],
     ["Images", "Vids adds relevant images from the Doc or PDF"],
     ["Start from", "Google Vids or Google Docs"]])

aeo(
    slug="google-vids-one-pager-pitch-video",
    product="vids",
    date="2026-12-19", date_h="Dec 19, 2026",
    kicker="Video from a doc",
    title="Turn a One-Pager into a Pitch Video with Google Vids",
    h1="A pitch video should say what the one-pager says",
    dek="Google Vids now turns a Doc or PDF into a summary, a pitch or a step-by-step video, from 30 seconds to 3 minutes, in a style you choose. For product marketing, the risk isn&rsquo;t the visuals. It&rsquo;s a script that drifts from approved copy.",
    desc="Google Vids turns a Google Doc or PDF into a pitch, summary or how-to video, 30 seconds to 3 minutes. How to keep the script on approved messaging, and the images current.",
    hero=("hero-vids-doc", "A one-pager in Google Docs becoming a pitch video in Google Vids, with video type, length and style choices"),
    og="og-vids-doc.png",
    tldr=[
        "On December 17, Google upgraded Docs-to-video in Vids. Pick a summary, a pitch or a step-by-step guide, or use the document&rsquo;s own text as the script.",
        "Lengths are 30 seconds, 1 minute or 2 to 3 minutes. Styles are 3D illustration, graphic pop and mid-century minimalism, or a reference image you upload.",
        "Vids pulls images from the Doc or PDF, so the one-pager&rsquo;s screenshots and logos end up in the video.",
        "For anything a customer sees, use the document text as the script, or check a generated script against your messaging line by line.",
    ],
    body=f"""
<p>Launch week, and sales asks for a one-minute video of the one-pager to send after first calls. The one-pager is approved: every claim on it went through product, legal and the messaging review. A video made from it should make the same claims, and no others.</p>
<p>On December 17, Google announced an upgrade to <a href="{U_VIDS_DOCS}">turning Google Docs and PDFs into videos with Google Vids</a>, and its post names this case: sales and marketing teams turning a one-pager into a pitch video in minutes. Docs-to-video first arrived in <a href="{U_VIDS_SEP}">September</a> as video summaries of Docs, PDFs and Word files. This version adds choices:</p>
{CHOICES}
<p>The feature is rolling out to Rapid and Scheduled Release domains, gradually from December 10, with up to 15 days for it to appear. It&rsquo;s available on Business and Enterprise Starter, Standard and Plus, Education Plus, Google AI Plus, Pro and Ultra, Nonprofits, and the Google AI Pro for Education and Teaching and Learning add-ons. There&rsquo;s no admin control and no user setting.</p>

<h2 id="script">The script is the claim</h2>
<p>The choice that matters most is the video type, because it decides who writes the words. A summary or a pitch is a script written by Gemini from your document. It will be fluent, and it may paraphrase a claim into something your one-pager never said: &ldquo;reduces&rdquo; becomes &ldquo;eliminates,&rdquo; and a qualified number loses its qualifier.</p>
<p>The fourth option, using the document&rsquo;s text as the script, keeps the approved wording. That makes it the default for anything a customer will see. Use the pitch type when you want a draft to react to. Then check every line of its script against the source, the way you&rsquo;d check any new copy: if you keep approved lines in a <a href="{S_P1}">messaging sheet</a>, check against that.</p>
<p>A one-pager&rsquo;s text rarely fits a 30-second video, though. Write a short version for the script, in its own doc, built only from approved lines, and make the video from that.</p>

<h2 id="images">The images come with it</h2>
<p>Vids adds relevant images from the document to the video, which is convenient and worth checking. A product screenshot from last quarter is now in a video too. Logos in the doc are pictures, and they&rsquo;ll be scaled and animated as pictures. Before you generate, update the screenshots in the source, or replace them with <a href="{S_MOCKUPS}">UI mockups made of shapes</a>, which you can keep current in the deck.</p>
<p>For the style, the reference-image option is the one that can look like your brand. Export a slide from your brand deck as an image and upload it, rather than accepting a preset style that doesn&rsquo;t match anything else you ship.</p>

<h2 id="deck">If you already have a deck</h2>
<p>Vids also converts Google Slides decks into videos, and since April it has let you <a href="{U_VIDS_SLIDES_SCRIPT}">see and edit the script for each slide</a> before the voiceover is generated. If the pitch already exists as a deck, start there instead: a script per slide is easier to check than one for a whole document. For the call itself, see <a href="{S_MEET}">sharing the deck link and video recap from Google Meet</a>.</p>

<h2 id="tested">What we have tested</h2>
<p>We haven&rsquo;t run Docs-to-video for this post. The options, editions and rollout come from Google&rsquo;s December 17 announcement. Google&rsquo;s post doesn&rsquo;t say how far you can edit a generated script, or in which languages the new options work, so check both in your own account before you plan around them.</p>

<h2 id="rules">Rules of thumb</h2>
<p>A pitch video stays safe when its words come from the same place as the one-pager&rsquo;s:</p>
<ul>
<li><b>Use the document text for customer-facing videos.</b> Generated scripts paraphrase claims.</li>
<li><b>Write the short version first.</b> Build a script-length doc from approved lines.</li>
<li><b>Update the images before you generate.</b> Vids takes them from the source.</li>
</ul>
""",
    faq=[
        ("Can Google Vids turn a Google Doc into a video?",
         "Yes. Start from Google Vids or Google Docs and choose a summary, a pitch, a step-by-step guide, or your document's text as the script. Vids also accepts PDFs, and it adds relevant images from the document."),
        ("How long can a video made from a Doc be in Google Vids?",
         "The December 2026 version offers three lengths: 30 seconds, 1 minute, or 2 to 3 minutes."),
        ("Can Google Vids use my exact text instead of writing a script?",
         "Yes. One of the options uses your document's text as the video script, which keeps approved wording. The summary and pitch options write a new script from the document."),
        ("Which Google plans include Docs-to-video in Vids?",
         "Per Google's December 2026 announcement: Business and Enterprise Starter, Standard and Plus, Education Plus, Google AI Plus, Pro and Ultra, Nonprofits, and the Google AI Pro for Education and Teaching and Learning add-ons."),
    ],
    sources=[("Turn Google Docs and PDFs into higher-quality, customizable videos with Google Vids (Google Workspace Updates, Dec 17, 2026)", U_VIDS_DOCS),
             ("Turn Google Docs, PDFs, and Word files into video summaries in Google Vids (Google Workspace Updates, Sep 2, 2026)", U_VIDS_SEP),
             ("Edit your AI-generated scripts when you convert Slides to Vids (Google Workspace Updates, Apr 9, 2026)", U_VIDS_SLIDES_SCRIPT),
             ("Create videos from documents in Google Vids (Google Docs Editors Help)", U_VIDS_DOCS_HELP)],
    related=["google-slides-collateral-messaging-sheet-gemini", "google-meet-demo-call-deck-link-video-recap", "native-ui-mockups-google-slides"],
)
