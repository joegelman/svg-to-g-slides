"""Dec 10, 2026: six answer posts written for the questions people put to search and AI assistants.

Each post carries a `faq` list (question, answer). The answers render as a Questions
section at the end of the body and as FAQPage JSON-LD (build_site.post_html), and they
are listed in llms.txt. Facts come from the linked sources and from /specs and /docs.
"""
from blog_workspace import post

CWS = "https://chromewebstore.google.com/detail/svg-to-slides/bdhhnakellmdnbgbdokiojipaebdeioi"

# Our pages
G_INSERT = "/guides/insert-svg-into-google-slides"
G_POINTS = "/guides/edit-points-google-slides"
G_COMBINE = "/guides/combine-shapes-google-slides"
G_LAYERS = "/guides/layers-panel-google-slides"
G_MASK = "/guides/mask-image-custom-shape-google-slides"
G_OUTLINE = "/guides/outline-text-google-slides"
G_ROUND = "/guides/round-corners-google-slides"
G_PEN = "/guides/pen-tool-google-slides"
G_TEAM = "/guides/install-for-your-team"
G_FIGMA = "/guides/figma-to-google-slides"
D_POINTS = "/docs/edit-points-and-polylines"
D_ROUTE = "/docs/how-shapes-reach-the-slide"
D_PERMS = "/docs/permissions-privacy"
D_LIMITS = "/docs/limits"
D_COMPAT = "/docs/svg-compatibility"
SPECS = "/specs"
CONVERT = "/convert"
ADDON = "/google-slides-addon"
FIGMA = "/figma-plugin"
ICONS = "/icons"
EDITOR = "/vector-editor"
LS = "/blog/letter-spacing-google-slides"
LS_PDF = "/blog/letter-spacing-google-slides-pdf-export"
B_METHODS = "/blog/insert-svg-google-slides-every-method"
B_FEATURES = "/blog/google-slides-shape-features"
B_EXT = "/blog/chrome-extension-vs-add-on-google-slides"
B_PPT = "/blog/powerpoint-shape-tools-google-slides"
B_TROUBLE = "/blog/svg-not-working-google-slides"
B_SPACING = "/blog/google-slides-text-spacing-kerning-line-paragraph"

# Sources
U_API_IMG = "https://developers.google.com/workspace/slides/api/guides/add-image"
U_API_REQ = "https://developers.google.com/workspace/slides/api/reference/rest/v1/presentations/request"
U_MS_SVG = "https://support.microsoft.com/en-gb/office/edit-svg-images-in-microsoft-365-69f29d39-194a-4072-8c35-dbe5e7ea528c"
U_INSERTSVG = "https://svg2gslides.com/"
U_IMGCONV = "https://workspace.google.com/marketplace/app/image_converter_for_google_slides/440406304529"
U_G_SHAPES = "https://support.google.com/docs/answer/1696521"
U_G_CROP = "https://support.google.com/docs/answer/4600160"
U_G_IMAGES = "https://support.google.com/docs/answer/97447"
U_G_PAINT = "https://support.google.com/docs/answer/161768"
U_G_FIT = "https://support.google.com/docs/answer/10364036"
U_G_TEXT = "https://support.google.com/docs/answer/1663349"
U_2014_MASK = "https://workspaceupdates.googleblog.com/2014/03/edit-images-right-in-google-slides-and.html"
U_2023_COLOR = "https://workspaceupdates.googleblog.com/2023/02/release-notes-02-03-2023.html"
U_9TO5_EYE = "https://9to5google.com/2023/02/03/google-docs-color-eyedropper/"
U_2018_PAINT = "https://workspaceupdates.googleblog.com/2018/11/copy-formatting-to-multiple-objects-in-Slides.html"
U_2019_LINE = "https://workspaceupdates.googleblog.com/2019/09/line-spacing-docs-slides.html"
U_SLIDESGO_SPACING = "https://slidesgo.com/slidesgo-school/google-slides-tutorials/how-to-change-indentation-spacing-and-line-spacing-in-google-slides"
U_NOTE_TIPS = "https://note.com/gasshiy/n/n026f3115699f?hl=en"
U_ADDON_TYPES = "https://developers.google.com/workspace/add-ons/concepts/types"
U_ADDON_BUILD = "https://developers.google.com/workspace/add-ons/how-tos/building-editor-addons"
U_ADDON_UI = "https://developers.google.com/workspace/add-ons/concepts/dialogs"
U_CHROME_CS = "https://developer.chrome.com/docs/extensions/develop/concepts/content-scripts"
U_MS_MERGE = "https://support.microsoft.com/en-us/office/draw-a-picture-by-combining-and-merging-shapes-2c9ce121-7b28-46ed-aec9-eae20cdddb15"
U_MS_MERGE_WEB = "https://support.microsoft.com/en-au/office/merge-shapes-228dd1ca-90f8-4b59-ad61-4a03a823f989"
U_MS_POINTS = "https://support.microsoft.com/en-us/office/draw-or-edit-a-freeform-shape-44d7bb9d-c05c-4e1c-a486-e35fc322299b"
U_MS_PANE = "https://support.microsoft.com/en-us/office/manage-objects-with-the-selection-pane-a6b2fd3e-d769-46c1-9b9c-b94e04a72550"
U_MS_CROP = "https://support.microsoft.com/en-us/office/crop-a-picture-to-fit-in-a-shape-1ce8cf89-6a19-4ee4-82ca-4f8e81469590"
U_MS_BLOG_MERGE = "https://www.microsoft.com/en-us/microsoft-365/blog/?p=163291"
U_INDEZINE_MERGE = "https://www.indezine.com/products/powerpoint/learn/powerpoint-2013/merge-shape-commands.html"

TM = ('<p style="font-size:14px;color:var(--mute)">We make SVG to Slides, which is named in this post. Google Slides, Google Drawings, Google Drive, '
      'Google Workspace and Gemini are trademarks of Google LLC. PowerPoint and Microsoft 365 are trademarks of the Microsoft group of companies.</p>')


def table(head, rows):
    h = "".join(f"<th>{x}</th>" for x in head)
    b = "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="t"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def aeo(faq, body, **kw):
    """post() with a Questions section and the trademark line appended."""
    qa = "".join(f"<h3>{q}</h3>\n<p>{a}</p>\n" for q, a in faq)
    kw["body"] = body + f'\n<h2 id="faq">Questions</h2>\n{qa}' + TM
    kw["faq"] = faq
    kw.setdefault("product", "slides")
    kw.setdefault("date", "2026-12-10")
    kw.setdefault("date_h", "Dec 10, 2026")
    post(**kw)


# ====================================================================== 1. Every route for an SVG
METHODS = table(
    ["Route", "What you need", "Lands as", "Cost and limits"],
    [["Export a PNG, then <b>Insert › Image</b>", "Anything that exports PNG", "Picture", "Free. One object that blurs when enlarged."],
     ["Convert to EMF, open it in Google Drawings, copy", "An SVG-to-EMF converter and Google Drive", "Shapes", "Free. Four steps for every file."],
     ["PowerPoint&rsquo;s <b>Convert to Shape</b>, then open the .pptx in Slides", "Microsoft 365 PowerPoint on Windows", "Shapes", "A PowerPoint licence, and a round trip through Drive."],
     ["<a href=\"" + U_INSERTSVG + "\">Insert SVG</a> (svg2gslides.com)", "A Chrome or Edge extension", "Shapes", "Free tier: one editable SVG a day, unlimited PNG inserts. Pro: unlimited."],
     ["SVG to Slides (svgslid.es)", "A Chrome extension, or no install: web uploader, add-on or Figma plugin", "Shapes", "Free, with no daily cap. Up to 25 files per drop in the extension."]])

SURVIVES = table(
    ["SVG feature", "Chrome extension 1.4.0", "Web uploader"],
    [["Paths, basic shapes, arcs, nested transforms, even-odd holes", "Converted", "Converted"],
     ["Linear and radial gradients", "Kept as gradients", "Kept as gradients"],
     ["Transparency (<code>fill-opacity</code>)", "Kept", "Shapes kept, transparency lost"],
     ["Colours set by CSS classes, Illustrator style", "Converted", "Shapes kept, colours black"],
     ["<code>&lt;use&gt;</code> with <code>&lt;symbol&gt;</code> (icon sprites)", "Converted", "Not converted"],
     ["<code>clip-path</code> that crops a shape", "Cropped", "Clip ignored; the full shape shows"],
     ["<code>&lt;text&gt;</code>", "Not converted", "Outlined into shapes, not editable text"],
     ["Masks, pattern fills, drop-shadow filters", "Mask ignored, pattern filled black, shadow dropped", "The same"]])

aeo(
    slug="insert-svg-google-slides-every-method",
    order=6,
    kicker="SVG in Slides",
    title="How to Insert an SVG into Google Slides: Every Method Compared",
    h1="Every way to get an SVG into Google Slides, and what each one keeps",
    dek="Slides doesn&rsquo;t import SVG files, so every route is a workaround. Some flatten the file into a picture. Others turn it into native shapes you can recolour. Here&rsquo;s each one, what it needs, and what survives the trip.",
    desc="How to insert an SVG into Google Slides and keep it editable: PNG, EMF and Google Drawings, PowerPoint's Convert to Shape, the Insert SVG extension and SVG to Slides, compared by what each route keeps.",
    hero=("hero-svg-methods", "Five ways to get an SVG into Google Slides, marked by whether each lands as a picture or as shapes"),
    og="og-svg-methods.png",
    tldr=[
        "Google Slides has no SVG import. It inserts images, such as PNG, JPEG and GIF files, so an SVG either becomes a picture or has to be converted into Slides&rsquo; own shapes.",
        "A picture is one object that blurs when enlarged. Converted shapes can be recoloured part by part and resized without loss.",
        "Three kinds of route give you shapes: EMF through Google Drawings, PowerPoint&rsquo;s Convert to Shape, and a converter that works inside Slides, such as the Insert SVG extension or SVG to Slides.",
        "Every converter drops something. Check the file for text, masks, filters and gradients before you pick one.",
    ],
    body=f"""
<p>Someone sends you the logo as an .svg file. You open the deck, choose <b>Insert › Image › Upload from computer</b>, pick the file, and Slides won&rsquo;t place it. Nothing is wrong with the file. Slides just doesn&rsquo;t read the format.</p>
<p>Google&rsquo;s Slides API documentation spells out the rule for images: each one <a href="{U_API_IMG}">must be PNG, JPEG or GIF</a>, under 50 MB and no more than 25 megapixels. SVG isn&rsquo;t on the list, and Slides has no SVG import of any other kind. So every way of getting an SVG into a deck is a workaround, and the workarounds split into two groups by what they produce.</p>

<h2 id="editable">Picture or shapes</h2>
<p>That split matters more than the choice of tool. A <i>picture</i> is one object made of pixels. You can move it, crop it and resize it, but you can&rsquo;t select the part that&rsquo;s the wrong blue, and it blurs once you enlarge it past its pixel size. <i>Native shapes</i> are the objects Slides draws itself, the same kind you get from the Shape menu. When an SVG is converted, each of its paths becomes one of them, so you can recolour it with <b>Fill color</b>, resize it at any size and animate it on its own.</p>
<p>So the first question isn&rsquo;t which tool to use. It&rsquo;s whether you&rsquo;ll need to change the graphic once it&rsquo;s on the slide. An illustration you&rsquo;ll never touch can be a picture. A logo you&rsquo;ll recolour for a dark slide, or an icon set you&rsquo;ll restyle to the theme, needs to be shapes.</p>

<h2 id="compare">The routes, compared</h2>
<p>Five routes are in common use. Here they are side by side:</p>
{METHODS}
<p>Add-ons that convert SVG to PNG inside Slides, such as <a href="{U_IMGCONV}">Image Converter for Google Slides</a>, belong in the first row. They save the export step, but what lands is still a picture.</p>

<h2 id="png">The picture route</h2>
<p>Exporting a PNG is where most people start, because it needs nothing new. For a one-off graphic at a fixed size, it&rsquo;s fine. The cost shows up later: the graphic can&rsquo;t change colour when the theme does, and it has to be exported again at a larger size before it goes on a big screen.</p>
<p>If you take this route anyway, export at two or three times the size the graphic will appear on the slide. That keeps it sharp on a projector, though it does nothing for editing.</p>

<h2 id="emf">The EMF route</h2>
<p>This is the oldest free route to real shapes. <i>EMF</i> is a Windows vector format that Google Drawings can open as shapes, which makes Drawings a bridge between the SVG and the deck:</p>
<ol class="steps">
<li>Convert the SVG to EMF, or WMF, with a desktop or online converter.</li>
<li>Upload the file to Google Drive.</li>
<li>Open it with Google Drawings.</li>
<li>Copy the shapes and paste them into your slide.</li>
</ol>
<p>It works, and it costs nothing. The catch is four steps per file. For one logo that&rsquo;s a few minutes. For a 40-icon set it&rsquo;s an afternoon, and the result depends on the converter, so compare each icon against the original.</p>

<h2 id="powerpoint">The PowerPoint route</h2>
<p>PowerPoint reads SVG natively, which makes it a better converter than it looks. Insert the file, choose Convert to Shape, and Microsoft 365 breaks the graphic into ordinary PowerPoint shapes. Microsoft&rsquo;s help page notes one limit: to colour parts of an SVG separately you have to convert it first, and <a href="{U_MS_SVG}">for now that takes Office for Microsoft 365 on Windows</a>.</p>
<ol class="steps">
<li>In PowerPoint, choose <b>Insert › Pictures</b> and pick the SVG.</li>
<li>Select it and choose <b>Convert to Shape</b>.</li>
<li>Save the file as .pptx and upload it to Google Drive.</li>
<li>Open it with Google Slides and copy the shapes into your deck.</li>
</ol>
<p>If your company already lives in PowerPoint, this route needs no new tools. If it doesn&rsquo;t, it means a licence, and a round trip through Drive for every graphic.</p>

<h2 id="in-slides">Converters that work inside Slides</h2>
<p>The last two routes skip the bridge. Both are Chrome extensions that convert the SVG in your browser and place it on the slide as shapes, so the file goes from your folder to the deck in one move.</p>
<p><a href="{U_INSERTSVG}">Insert SVG</a> takes a dropped file, the file picker or pasted SVG code, and its site says the conversion runs locally. Its free tier gives one editable SVG a day plus unlimited PNG inserts, and Pro removes the cap.</p>
<p>SVG to Slides is ours, and it has four ways in. The <a href="{CWS}">Chrome extension</a> takes up to 25 files per drop, or pasted SVG code, and converts them inside the browser. The <a href="{CONVERT}">web uploader</a> needs no install: upload a batch and get a Google Drive file with one slide per SVG. The <a href="{ADDON}">Workspace add-on</a> opens a dialog in Slides and finishes with a paste. And the <a href="{FIGMA}">Figma plugin</a> copies up to 48 selected layers to the clipboard as Slides shapes. All four are free, with no daily cap.</p>

<h2 id="survives">What survives the conversion</h2>
<p>No converter keeps everything, because Slides&rsquo; shapes can&rsquo;t hold everything an SVG can describe. Paths, fills and outlines are the easy part. Text, masks and effects are where routes differ, so it pays to know what&rsquo;s in your file before you choose.</p>
<p>We test our own products against 20 sample files, each built to exercise one SVG feature. Here&rsquo;s how the extension and the web uploader handle the features that most often go wrong:</p>
{SURVIVES}
<p>The add-on runs the earlier converter, which fills a gradient with its first colour and drops transparency. The full table, with the test files to download, is on the <a href="{SPECS}">specs page</a>.</p>
<p>We haven&rsquo;t run the same 20 files through the EMF, PowerPoint or Insert SVG routes, so we won&rsquo;t guess at their results. The files are free to download, which means you can run them through any route yourself.</p>

<h2 id="choose">Which route to use</h2>
<p>Most people need one of four answers. For a single logo you&rsquo;ll never recolour, a PNG is fine. For graphics you&rsquo;ll edit in a deck you work in every day, use a converter inside Slides. For a whole icon set, or a computer where you can&rsquo;t install extensions, use a web uploader. And if your team already designs in PowerPoint, Convert to Shape costs nothing new.</p>
<p>Two shortcuts skip the file altogether. The <a href="{ICONS}">svgslid.es icon library</a> copies any of its icons to the clipboard as Slides shapes, with no extension. And in Figma, the plugin does the same for any selection.</p>

<h2 id="tested">What we have tested</h2>
<p>The compatibility results come from our own tests: the web uploader on November 11, 2026, and Chrome extension 1.4.0 on November 24, 2026, each against the same 20 files. The other routes are described from their own documentation, Microsoft&rsquo;s help pages and our <a href="{G_INSERT}">insert guide</a>. We haven&rsquo;t timed or scored them against each other.</p>
<p>We make SVG to Slides. We&rsquo;ve described the alternatives as their makers do, and the table above shows where our own tools fall short.</p>

<h2 id="rules">Rules of thumb</h2>
<p>Choose the route by what you&rsquo;ll do with the graphic after it lands:</p>
<ul>
<li><b>Convert anything you&rsquo;ll recolour.</b> A picture can&rsquo;t change colour with the theme.</li>
<li><b>Check the file before you choose.</b> Text, masks and filters decide more than the tool does.</li>
<li><b>Outline text in your design tool.</b> Outlined letters are paths, and paths convert.</li>
</ul>
""",
    faq=[
        ("How do I insert an SVG into Google Slides and keep it editable?",
         "Convert it into Slides&rsquo; native shapes. The free routes are converting it to EMF and copying it from Google Drawings, PowerPoint&rsquo;s Convert to Shape, or a converter that works inside Slides, such as the SVG to Slides Chrome extension: drag the .svg onto the slide and each path becomes a shape you can recolour."),
        ("Can Google Slides import SVG files?",
         "No. Slides inserts images, such as PNG, JPEG and GIF files, but has no SVG import. An SVG has to be exported as an image, which turns it into a picture, or converted into shapes first."),
        ("Why does my SVG look blurry in Google Slides?",
         "It went in as a picture, so it&rsquo;s made of pixels and blurs when you enlarge it. Converted into shapes, it stays sharp at any size."),
        ("Is there a free SVG to Google Slides converter?",
         "Yes. SVG to Slides is free with no daily cap, as a Chrome extension, a web uploader at svgslid.es/convert, a Workspace add-on and a Figma plugin. The EMF and Google Drawings route is also free but takes four steps per file. The Insert SVG extension&rsquo;s free tier converts one editable SVG a day."),
    ],
    sources=[("Add images to a slide (Google Slides API)", U_API_IMG),
             ("Edit SVG images in Microsoft 365 (Microsoft Support)", U_MS_SVG),
             ("Insert SVG into Google Slides (svg2gslides.com)", U_INSERTSVG),
             ("Image Converter for Google Slides (Google Workspace Marketplace)", U_IMGCONV),
             ("SVG to Slides specs and tested compatibility", "https://svgslid.es/specs")],
    related=["svg-not-working-google-slides", "google-slides-shape-features", "chrome-extension-vs-add-on-google-slides"],
)


# ====================================================================== 2. Shape features, December 2026
FEATURES = table(
    ["Feature", "Built into Slides?", "Where"],
    [["Edit points", "Polylines only", "Double-click a polyline, or right-click › <b>Edit points</b>"],
     ["Draw curves and polygons", "Yes", "Line menu: <b>Curve</b>, <b>Polyline</b>, <b>Scribble</b>"],
     ["Mask an image to a shape", "Preset shapes only", "Select the image, then the arrow next to <b>Crop</b>"],
     ["Gradient fills", "Yes", "<b>Fill color › Gradient</b>"],
     ["Eyedropper, hex and RGBA colours", "Yes, since February 2023", "<b>Custom</b>, in any colour menu"],
     ["Align and distribute", "Yes", "<b>Arrange › Align</b>, <b>Arrange › Distribute</b>"],
     ["Guides and snap to grid", "Yes", "<b>View › Guides</b>, <b>View › Snap to › Grid</b>"],
     ["Order and group", "Yes", "<b>Arrange › Order</b>, <b>Arrange › Group</b>"],
     ["Copy formatting between objects", "Yes", "<b>Paint format</b>"],
     ["Layers panel", "No", "<b>Arrange › Order</b> is the nearest"],
     ["Merge, subtract or intersect shapes", "No", "&mdash;"],
     ["Turn text into shapes", "No", "&mdash;"],
     ["Import an SVG as shapes", "No", "No SVG import; images only"]])

aeo(
    slug="google-slides-shape-features",
    order=5,
    kicker="Slides reference",
    title="What Google Slides Can and Can't Do With Shapes (December 2026)",
    h1="Google Slides does more with shapes than most answers say. Here&rsquo;s the list.",
    dek="Ask how to edit points or mask an image in Slides and you&rsquo;ll often hear that it can&rsquo;t. It can, within limits. This is what Slides does with shapes on its own as of December 2026, where each feature lives, and what still needs something added.",
    desc="A dated list of Google Slides shape features as of December 2026: edit points, curves, masks, gradients, eyedropper, align and order, and what Slides still lacks, like layers, merge shapes and SVG import.",
    hero=("hero-slides-shapes", "A checklist of Google Slides shape features in December 2026, each marked yes, partly or no"),
    og="og-slides-shapes.png",
    tldr=[
        "Slides has <b>Edit points</b>, but only on polylines: shapes made of straight segments.",
        "It masks images to its preset shapes from the arrow next to <b>Crop</b>, picks colours with an eyedropper, and fills shapes with gradients.",
        "It has no layers panel, no command to merge or subtract shapes, no SVG import and no way to turn text into shapes.",
        "Answers that say Slides can&rsquo;t edit points or pick colours are out of date. Answers that promise a layers panel are wrong.",
    ],
    body=f"""
<p>Ask a search engine or an AI assistant whether Google Slides can edit the points of a shape, and there&rsquo;s a good chance you&rsquo;ll be told it can&rsquo;t. When we asked Google&rsquo;s AI Mode on December 7, 2026, that&rsquo;s what it said. It was wrong, but only partly: Slides has an <b>Edit points</b> command, and it works on one kind of shape.</p>
<p>That pattern runs through most answers about Slides. Features arrive quietly, often years apart, so a tutorial from 2021 and an announcement from 2023 can both be right about different versions of the product. This is the list as of December 10, 2026.</p>

<h2 id="table">The short version</h2>
{FEATURES}
<p>The sections below explain the rows that most often get answered wrong.</p>

<h2 id="points">Edit points, on polylines</h2>
<p>Slides&rsquo; <b>Edit points</b> works on <i>polylines</i>, the shapes you draw by clicking corner after corner with the Polyline tool. Double-click one, or right-click it and choose <b>Edit points</b>, and you can drag its corners. The segments between them stay straight.</p>
<p>That&rsquo;s the limit worth knowing. Slides&rsquo; point editor has no model for B&eacute;zier curves, the smooth segments with handles that most icons and logos are drawn with. In <a href="{D_POINTS}">our tests</a>, a curved outline handed to Slides as a polyline drew correctly until the first point was dragged, and then Slides redrew every curve as straight lines. So circles, rounded shapes, and everything from the Shape menu have no Edit points at all.</p>
<p>The Curve tool draws smooth lines, but through the points you click, with no handles to adjust afterwards. For curves you can shape point by point, you need an editor that adds them; ours is <a href="{G_POINTS}">Edit Shape</a>.</p>

<h2 id="masks">Masks, to preset shapes</h2>
<p>Slides has masked images to shapes since <a href="{U_2014_MASK}">March 2014</a>. Select an image, click the arrow next to <b>Crop</b>, and pick a shape. The shapes come from Slides&rsquo; own menus of shapes, arrows, callouts and equation signs, and <a href="{U_G_CROP}">the coloured handles</a> adjust them afterwards.</p>
<p>What you can&rsquo;t do is mask an image with a shape you drew yourself, or with a logo. For that, see <a href="{G_MASK}">cropping an image to any shape</a>.</p>

<h2 id="colour">Colour, with an eyedropper</h2>
<p>The colour menus changed in <a href="{U_2023_COLOR}">February 2023</a>, when Google added an eyedropper and RGBA values to Slides, Docs, Sheets and Drawings. Under <b>Custom</b> in any colour menu, you can pick a colour with the eyedropper, or type it as hex or RGBA. The fourth RGBA value, alpha, is how Slides sets transparency on a fill.</p>
<p>The same menus have a Gradient tab, with presets and a custom builder. One limit applies to every gradient: Slides keeps one opacity for the whole fill, not one per colour stop.</p>

<h2 id="arrange">Arranging, without a panel</h2>
<p>The <b>Arrange</b> menu covers the layout basics. <b>Order</b> moves an object in front of or behind others, <b>Group</b> locks objects together, <b>Align</b> lines up the edges of a selection, and <b>Distribute</b> evens out the space between three or more objects. Guides come from <b>View › Guides</b>, and <b>View › Snap to › Grid</b> turns on grid snapping. <b>Paint format</b> copies formatting from one object to another, and since <a href="{U_2018_PAINT}">November 2018</a> it can paint several objects in a row.</p>
<p>What Slides doesn&rsquo;t have is a <i>layers panel</i>, a list of every object on the slide that you can reorder, rename and hide. On a busy slide, the only way to reach a shape under another is to move the top one or send it backward. That&rsquo;s the gap our <a href="{G_LAYERS}">Layers panel</a> fills.</p>

<h2 id="missing">What Slides still can&rsquo;t do</h2>
<p>Four gaps come up again and again, and none has a built-in workaround:</p>
<ul>
<li>Merging shapes. There&rsquo;s no union, subtract or intersect, so a crescent or a cut-out has to be drawn by hand or built elsewhere. See <a href="{G_COMBINE}">combining shapes</a>.</li>
<li>Importing SVG. There&rsquo;s no SVG import, so vector artwork arrives as a picture. See <a href="{B_METHODS}">every route for an SVG</a>.</li>
<li>Turning text into shapes. Words can&rsquo;t be outlined to use as a mask or reshaped letter by letter. See <a href="{G_OUTLINE}">outlining text</a>.</li>
<li>Rounding any corner. A rounded rectangle has a handle for its radius, but a polyline or a custom shape has none. See <a href="{G_ROUND}">rounding corners</a>.</li>
</ul>
<p>Each of those needs an extension, or another app before the artwork reaches the deck. Our <a href="{EDITOR}">vector editor</a> covers all four, inside Slides.</p>

<h2 id="why">Why answers disagree</h2>
<p>Most wrong answers about Slides aren&rsquo;t careless. They&rsquo;re old. The eyedropper arrived in February 2023 and <a href="{LS}">letter spacing</a> in autumn 2026, so an answer written before those dates is accurate about a Slides that no longer exists. Others generalise from one shape: Edit points really is missing on a circle, so &ldquo;Slides can&rsquo;t edit points&rdquo; is true of the first shape most people try.</p>
<p>So when an answer about Slides matters, check its date, and check it against the product. A dated list like this one will go stale too, which is why its sources are listed at the end.</p>

<h2 id="tested">What we have tested</h2>
<p>The Edit points behaviour comes from our own tests, run while building our editor and written up in our <a href="{D_POINTS}">documentation</a>, last reviewed on November 24, 2026. The other rows come from Google&rsquo;s help pages and announcements, linked below. We checked those sources on December 10, 2026, but we didn&rsquo;t re-test every menu in the Slides editor for this post.</p>

<h2 id="rules">Rules of thumb</h2>
<p>Most confusion about Slides comes from treating one kind of shape as all of them:</p>
<ul>
<li><b>Draw straight-edged shapes as polylines.</b> They&rsquo;re the only ones Slides&rsquo; Edit points can change.</li>
<li><b>Mask from the Crop arrow.</b> Any preset shape works without an add-on.</li>
<li><b>Date-check every answer about Slides.</b> The product changes faster than the tutorials.</li>
</ul>
""",
    faq=[
        ("Does Google Slides have edit points?",
         "Yes, for polylines: shapes drawn corner by corner with the Polyline tool. Double-click one, or right-click it and choose Edit points. Curved shapes and the shapes in Slides&rsquo; Shape menu have no Edit points."),
        ("Does Google Slides have layers?",
         "No. There&rsquo;s no layers panel. Arrange › Order moves the selected object forward or back. A layers panel needs an extension, such as SVG to Slides, where Option+1 (Alt+1 on Windows) opens one."),
        ("Can you merge shapes in Google Slides?",
         "Not with a built-in command. Slides has no union, subtract or intersect. Build the shape in PowerPoint or a design tool and bring it in, or use an extension that adds the commands inside Slides."),
        ("Does Google Slides have an eyedropper?",
         "Yes, since February 2023. Open any colour menu and choose Custom to pick a colour with the eyedropper, or type hex or RGBA values."),
        ("Can I crop an image to a shape in Google Slides?",
         "Yes. Select the image, click the arrow next to Crop, and pick a shape. The shapes come from Slides&rsquo; own menus; a shape you drew can&rsquo;t be used as a mask without an extension."),
    ],
    sources=[("Insert and arrange text, shapes and lines (Google Docs Editors Help)", U_G_SHAPES),
             ("Crop and adjust images (Google Docs Editors Help)", U_G_CROP),
             ("Edit images right in Google Slides and Drawings (Google Workspace Updates, 2014)", U_2014_MASK),
             ("Weekly recap, February 3, 2023: expanding colour options (Google Workspace Updates)", U_2023_COLOR),
             ("Google Docs and Slides adding eyedropper tool to color picker (9to5Google)", U_9TO5_EYE),
             ("Copy formatting to multiple objects in Google Slides (Google Workspace Updates, 2018)", U_2018_PAINT),
             ("Add images to a slide (Google Slides API)", U_API_IMG),
             ("Google Slides tips, as of February 2024 (note.com)", U_NOTE_TIPS),
             ("Slides' Edit points and polylines (SVG to Slides docs)", "https://svgslid.es" + D_POINTS)],
    related=["powerpoint-shape-tools-google-slides", "insert-svg-google-slides-every-method", "google-slides-text-spacing-kerning-line-paragraph"],
)


# ====================================================================== 3. Extension or add-on
KINDS = table(
    ["", "Chrome extension", "Editor add-on"],
    [["Installed from", "Chrome Web Store", "Google Workspace Marketplace"],
     ["Its code runs", "In your browser, in the Slides page", "As Apps Script, on Google&rsquo;s servers"],
     ["Its interface", "Anything it adds to the page", "A dialog, or a sidebar 300 px wide"],
     ["How it changes the deck", "Through the page, as you would", "Through the Slides service"],
     ["What it asks for", "Chrome permissions, such as the sites it runs on", "Google account permissions for your files"],
     ["Where it works", "Chrome on a computer", "The Slides editor on a computer"]])

aeo(
    slug="chrome-extension-vs-add-on-google-slides",
    order=4,
    kicker="How it works",
    title="Can a Chrome Extension Edit Google Slides? Extensions vs Add-ons",
    h1="Can a Chrome extension edit Google Slides? Yes, though not the way an add-on does.",
    dek="There are two ways to add tools to Google Slides, and they reach the deck by different routes. That difference decides what each can draw, what it asks permission for, and why AI answers sometimes get it wrong.",
    desc="Can Chrome extensions edit Google Slides? How extensions and Google Slides add-ons differ: where each runs, how it reaches the presentation, what it can draw and what permissions it asks for.",
    hero=("hero-ext-addon", "A Chrome extension and an Editor add-on compared side by side for Google Slides"),
    og="og-ext-addon.png",
    tldr=[
        "Yes. A Chrome extension runs inside the Slides page in your browser and can act there, including putting shapes on a slide.",
        "An Editor add-on is an Apps Script project that opens a dialog or sidebar and edits the file through the Slides service, with your Google account&rsquo;s permission.",
        "Through that service an add-on can create preset shapes, text, tables and PNG, JPEG or GIF images, but not a custom vector outline.",
        "An extension needs no Google account permission, but it depends on how the Slides page works, which Google can change.",
    ],
    body=f"""
<p>On December 7, 2026, we asked Gemini which Chrome extension is best for editing vector shapes and SVG icons in Google Slides. It answered that Chrome extensions can&rsquo;t edit Slides, and recommended CloudConvert, Icons8, Flaticon and draw.io instead. Several extensions do exactly that job, ours among them, so the answer was wrong. But it&rsquo;s an understandable mistake, because there are two ways to add tools to Slides, and they work very differently.</p>

<h2 id="two">Two ways in</h2>
<p>An <i>Editor add-on</i> is Google&rsquo;s own way to extend <a href="{U_ADDON_TYPES}">Docs, Sheets, Slides and Forms</a>. It&rsquo;s an <a href="{U_ADDON_BUILD}">Apps Script project</a>, published to the Google Workspace Marketplace, and its interface is a dialog or a sidebar that Slides opens for it. A <i>Chrome extension</i> is a small program installed in your browser from the Chrome Web Store. Its code runs in your browser, in the page you have open, rather than on Google&rsquo;s servers.</p>
<p>That difference in where the code runs decides almost everything else:</p>
{KINDS}

<h2 id="addon">How an add-on edits a deck</h2>
<p>An add-on works through the <i>Slides service</i>: Apps Script&rsquo;s set of commands for reading and changing a presentation, which sits on the Slides API. Because those commands touch your file, the add-on has to ask for authorization, and Google&rsquo;s documentation notes that Editor add-ons have special authorization rules for exactly that reason.</p>
<p>The commands also set the limits. A new shape is one of a <a href="{U_API_REQ}">fixed list of preset types</a>, like a rectangle or an arrow, and there&rsquo;s no command for an outline you drew yourself. Images must be <a href="{U_API_IMG}">PNG, JPEG or GIF</a>. So an add-on can build a slide out of Slides&rsquo; own parts, but through that service it can&rsquo;t put an arbitrary vector drawing on the slide.</p>

<h2 id="extension">How an extension edits a deck</h2>
<p>An extension takes the other route. Chrome lets it run <i>content scripts</i>: code that <a href="{U_CHROME_CS}">runs in the context of a web page</a> and can read and change it. On the Slides editor page, that means an extension can add its own buttons and panels, react to what you select, and hand content to Slides the way you would.</p>
<p>In our case, that last part is the whole trick. When you copy a shape in Slides, Slides puts it on the clipboard in a form of its own, and when you paste it back, Slides rebuilds the shape. Our extension writes that same form from an SVG&rsquo;s paths and hands it over the way a paste does. Slides accepts the result as its own shapes, so a curved logo lands as native shapes, not as a picture. <a href="{D_ROUTE}">How shapes reach the slide</a> has the details.</p>
<p>Because nothing goes through Google&rsquo;s API, the extension asks for no Google account permission. Its Chrome permissions are access to Google Slides pages, where its tools run, and storage, to remember your settings.</p>

<h2 id="tradeoffs">What each gives up</h2>
<p>Neither route is better across the board. An add-on works through a documented service, so it keeps working when Google redesigns the page, and its permissions are spelled out on the consent screen. In return it can only do what the service offers, from a dialog or a 300 px sidebar beside your work.</p>
<p>An extension can do what the page lets you do, right on the slide. The cost is that it depends on parts of the page Google doesn&rsquo;t document. The clipboard form our extension writes is internal to Google and could change, which is why, if a direct hand-over fails, the extension falls back to putting the shapes on your clipboard and asking you to press Command+V. And an extension only works where it&rsquo;s installed: in Chrome, on a computer.</p>

<h2 id="ours">Where our add-on fits</h2>
<p>We publish both kinds, and our add-on shows the limit from the other side. It converts the SVG files you pick, writes the shapes to your clipboard, and you press Command+V to place them. It works that way because the Slides service can&rsquo;t create the shapes, and a dialog in a web page can&rsquo;t paste for you. Its access is limited to reading the presentation&rsquo;s page size, showing its dialog and calling our converter.</p>
<p>The extension does more because it runs where you work: on the slide, with a toolbar, point editing, a pen and a layers panel. The <a href="{CONVERT}">web uploader</a> is a third route, for computers where neither can be installed.</p>

<h2 id="check">Before you install either</h2>
<p>The permission screens are the best guide to what a tool can touch. For an add-on, read the Google account access it asks for, such as permission to view and manage the presentations where it&rsquo;s installed. For an extension, read the sites it runs on. A Slides tool needs Slides pages, and an extension that asks to read every site you visit is asking for more than the job needs.</p>
<p>If your organization manages Chrome, an admin can install an extension for everyone from the Google Admin console. Our <a href="{G_TEAM}">team install guide</a> covers the steps.</p>

<h2 id="tested">What we have tested</h2>
<p>The Gemini answer comes from our AI answer check on December 7, 2026, in a fresh chat on a signed-in Workspace account. How add-ons and extensions work comes from Google&rsquo;s and Chrome&rsquo;s developer documentation, linked below. How our own extension and add-on work comes from our documentation, last reviewed on November 24, 2026.</p>

<h2 id="rules">Rules of thumb</h2>
<p>Pick the kind of tool by where the work happens:</p>
<ul>
<li><b>Use an add-on for file-level jobs.</b> Merges, data and templates suit the Slides service.</li>
<li><b>Use an extension for drawing on the slide.</b> Custom shapes need a route the service doesn&rsquo;t offer.</li>
<li><b>Read the permissions, not the listing.</b> They say what the tool can reach.</li>
</ul>
""",
    faq=[
        ("Can Chrome extensions edit Google Slides?",
         "Yes. An extension runs in the Slides page in your browser, so it can add tools to the editor and place content on the slide. SVG to Slides, for example, inserts SVG files as native shapes and adds point editing, a pen and a layers panel."),
        ("What&rsquo;s the difference between a Chrome extension and a Google Slides add-on?",
         "An add-on is an Apps Script project from the Google Workspace Marketplace. It opens a dialog or sidebar and edits the file through the Slides service, with your Google account&rsquo;s permission. An extension comes from the Chrome Web Store and runs in the Slides page in your browser."),
        ("Can a Google Slides add-on insert SVG files as shapes?",
         "Not through the Slides service alone, which creates preset shapes and PNG, JPEG or GIF images. The SVG to Slides add-on converts the file and puts the shapes on your clipboard, and you paste them with Command+V or Ctrl+V."),
        ("Does a Chrome extension for Google Slides need access to my Google account?",
         "Not necessarily. An extension that works through the page doesn&rsquo;t need Google account permissions. SVG to Slides asks for none: its Chrome permissions are access to Google Slides pages and storage for its settings."),
    ],
    sources=[("Add-on types (Google Workspace developers)", U_ADDON_TYPES),
             ("Build Editor add-ons (Google Workspace developers)", U_ADDON_BUILD),
             ("Dialogs and sidebars for Editor add-ons (Google Workspace developers)", U_ADDON_UI),
             ("Content scripts (Chrome for Developers)", U_CHROME_CS),
             ("Requests reference (Google Slides API)", U_API_REQ),
             ("Add images to a slide (Google Slides API)", U_API_IMG),
             ("How shapes reach the slide (SVG to Slides docs)", "https://svgslid.es" + D_ROUTE),
             ("Permissions and data handling (SVG to Slides docs)", "https://svgslid.es" + D_PERMS)],
    related=["insert-svg-google-slides-every-method", "google-slides-mcp-server-ai-agents-shapes", "google-slides-shape-features"],
)


# ====================================================================== 4. PowerPoint shape tools
PPT = table(
    ["PowerPoint", "Where it is in PowerPoint", "Google Slides, built in", "Added by SVG to Slides"],
    [["Merge Shapes: Union, Combine, Fragment, Intersect, Subtract", "<b>Shape Format › Merge Shapes</b>", "None", "Union, Subtract, Intersect, Exclude"],
     ["Edit Points", "<b>Shape Format › Edit Shape › Edit Points</b>, or right-click", "<b>Edit points</b> on polylines only", "Edit Shape, on any shape"],
     ["Selection Pane", "<b>Home › Arrange › Selection Pane</b>, or Alt+F10", "<b>Arrange › Order</b>", "Layers panel, Option+1"],
     ["Convert to Shape, for SVG", "<b>Graphics Format › Convert to Shape</b>", "No SVG import", "Drag the .svg onto the slide"],
     ["Crop to Shape", "<b>Picture Format › Crop › Crop to Shape</b>", "The arrow next to <b>Crop</b>, preset shapes", "Mask with any shape, Option+Shift+K"],
     ["Text cut into shapes, via Merge Shapes", "<b>Shape Format › Merge Shapes</b>, with text selected", "None", "Outline text, Option+Command+T"],
     ["Freeform and Scribble", "<b>Insert › Shapes</b>", "Line menu: <b>Polyline</b>, <b>Curve</b>, <b>Scribble</b>", "Pen with curve handles, Option+Shift+P"],
     ["Format Painter", "<b>Home › Format Painter</b>", "<b>Paint format</b>", "&mdash;"],
     ["Align and distribute", "<b>Arrange › Align</b>", "<b>Arrange › Align</b>, <b>Arrange › Distribute</b>", "&mdash;"]])

aeo(
    slug="powerpoint-shape-tools-google-slides",
    order=3,
    kicker="Switching from PowerPoint",
    title="PowerPoint Shape Tools in Google Slides: Merge Shapes, Edit Points, Selection Pane",
    h1="Moving from PowerPoint to Google Slides? Most of the shape tools didn&rsquo;t make the trip.",
    dek="Merge Shapes, the Selection Pane and Convert to Shape have no equivalent in Google Slides, and Edit Points has only a partial one. Here&rsquo;s each tool, what Slides offers instead, and how to fill the gaps.",
    desc="Google Slides equivalents of PowerPoint's shape tools: Merge Shapes, Edit Points, Selection Pane, Convert to Shape, Crop to Shape, Format Painter and Freeform, with what's missing and how to fill the gaps.",
    hero=("hero-ppt-slides", "PowerPoint shape tools mapped to their Google Slides equivalents"),
    og="og-ppt-slides.png",
    tldr=[
        "Slides has no Merge Shapes, no Selection Pane and no Convert to Shape. Its <b>Edit points</b> works on polylines only.",
        "Crop to Shape becomes masking from the arrow next to <b>Crop</b>. Format Painter becomes <b>Paint format</b>. Freeform becomes Polyline, Curve and Scribble.",
        "PowerPoint for the web can&rsquo;t merge shapes either. Microsoft sends users to the desktop app.",
        "The gaps can be filled by building in desktop PowerPoint first, or with an extension that adds the tools inside Slides.",
    ],
    body=f"""
<p>If you&rsquo;ve built decks in PowerPoint for years, your hands know where the shape tools are. You select two circles, reach for <b>Merge Shapes</b>, and in Google Slides there&rsquo;s nothing there. The same thing happens with the Selection Pane, with Edit Points on a rounded rectangle, and with Convert to Shape on an SVG icon.</p>
<p>It helps to know that this isn&rsquo;t only a Google gap. Microsoft&rsquo;s own help page says combining shapes <a href="{U_MS_MERGE_WEB}">isn&rsquo;t currently possible in PowerPoint for the web</a>, and points you to the desktop app. The browser versions of both products leave out the heavier drawing tools. So the useful question isn&rsquo;t where the menu went. It&rsquo;s which tools have an equivalent in Slides, which have a partial one, and which need something added.</p>

<h2 id="map">The map</h2>
{PPT}
<p>The shortcuts in the last column are for Mac. On Windows, use Alt in place of Option, and Ctrl+Alt+T for Outline text.</p>

<h2 id="merge">Merge Shapes</h2>
<p>This is the tool switchers miss most, because so much custom drawing in PowerPoint starts with it. PowerPoint has <a href="{U_MS_BLOG_MERGE}">five operations</a>: Union, Combine, Fragment, Intersect and Subtract. Slides has none, and <b>Group</b> isn&rsquo;t a substitute. It moves shapes together, but they keep their separate outlines.</p>
<p>There are two ways around the gap. You can merge the shape in desktop PowerPoint and open the .pptx in Slides, as with the SVG route below; we haven&rsquo;t tested how every kind of merged shape imports, so check the result. Or you can add the operations to Slides. Our extension has four: Union, Subtract, Intersect and Exclude, on Option+Shift+U, S, I and E. Exclude does what PowerPoint calls <a href="{U_MS_MERGE}">Combine</a>, keeping everything except the overlap. There&rsquo;s no equivalent of Fragment.</p>

<h2 id="points">Edit Points</h2>
<p>PowerPoint lets you <a href="{U_MS_POINTS}">edit the points of most shapes</a>, from a triangle to a freeform. Slides&rsquo; <b>Edit points</b> is narrower. It works on polylines, the shapes drawn corner by corner with the Polyline tool, and their segments stay straight. Circles, rounded rectangles, arrows and anything with a curve have no Edit points in Slides.</p>
<p>For those, there&rsquo;s no built-in route. Our extension&rsquo;s Edit Shape works on any shape, including Slides&rsquo; own: double-click it, click <b>Edit Shape</b>, and drag points and curve handles on the slide. Slides&rsquo; own shapes are converted to custom shapes first, and that&rsquo;s one-way, so duplicate a shape before you edit it if you might want the original back.</p>

<h2 id="selection">Selection Pane</h2>
<p>PowerPoint&rsquo;s <a href="{U_MS_PANE}">Selection Pane</a> lists every object on the slide, and lets you select, rename, hide and reorder them, which is how you reach a shape buried under three others. Slides has nothing like it. Its <b>Arrange › Order</b> commands move the selected object forward or back, but you have to be able to select it first.</p>
<p>Our <a href="{G_LAYERS}">Layers panel</a> is the closest match. Press Option+1 and every object on the slide is listed, front first. Click a row to select it, drag rows to restack, double-click to rename, and click the eye to hide an object while you work. Two differences are worth knowing: hiding an object affects only your own view and ends when you reload the page, and layer names are kept on your computer, not in the file.</p>

<h2 id="svg">Convert to Shape</h2>
<p>PowerPoint inserts SVG files and, with Convert to Shape, breaks them into ordinary shapes you can recolour part by part. Slides can&rsquo;t insert SVG at all. That leaves three routes: convert in PowerPoint and open the .pptx in Slides, go through EMF and Google Drawings, or use a converter that works in Slides. Our post on <a href="{B_METHODS}">every route for an SVG</a> compares them.</p>

<h2 id="crop">Crop to Shape</h2>
<p>This one has a real equivalent. In Slides, select an image, click the arrow next to <b>Crop</b> and pick a shape, and the image is masked to it. The shapes are Slides&rsquo; own presets, and coloured handles adjust them. To mask with a shape you drew, or with a logo, the preset list isn&rsquo;t enough; our extension&rsquo;s mask, on Option+Shift+K, takes any shape.</p>

<h2 id="smaller">The smaller tools</h2>
<p>Several everyday tools carry straight over. Format Painter is <b>Paint format</b>, and it can paint several objects in a row. <b>Arrange › Align</b> and <b>Arrange › Distribute</b> work much as they do in PowerPoint, with Distribute needing three or more objects. Freeform drawing splits into three tools on Slides&rsquo; Line menu: <b>Polyline</b> for corners, <b>Curve</b> for smooth lines through the points you click, and <b>Scribble</b> for freehand.</p>
<p>One trick doesn&rsquo;t carry over at all. In PowerPoint, <a href="{U_INDEZINE_MERGE}">Merge Shapes works on text too</a>, so you can cut words out of a shape. Slides can&rsquo;t turn text into shapes. Our extension&rsquo;s <a href="{G_OUTLINE}">Outline text</a> does, and on the computer that outlined it, the same command puts the text back.</p>

<h2 id="tested">What we have tested</h2>
<p>The PowerPoint column comes from Microsoft&rsquo;s support pages, linked below; we didn&rsquo;t re-run each command in PowerPoint for this post. The Slides column comes from Google&rsquo;s help pages and our own tests of Edit points. The last column comes from our documentation for Chrome extension 1.4.0. We haven&rsquo;t tested how merged PowerPoint shapes import into Slides.</p>

<h2 id="rules">Rules of thumb</h2>
<p>Most PowerPoint drawing habits survive the move, once you know which tool took over:</p>
<ul>
<li><b>Draw straight-edged shapes as polylines.</b> Slides can edit their points without help.</li>
<li><b>Mask from the Crop arrow.</b> Preset shapes need nothing extra.</li>
<li><b>Don&rsquo;t fake a merge with Group.</b> The outlines stay separate.</li>
</ul>
""",
    faq=[
        ("Does Google Slides have Merge Shapes?",
         "No. Slides has no union, combine, fragment, intersect or subtract. Merge the shape in desktop PowerPoint first, or add the commands with an extension such as SVG to Slides, which has Union, Subtract, Intersect and Exclude."),
        ("Is there a Selection Pane in Google Slides?",
         "No. Arrange › Order moves a selected object forward or back, but there&rsquo;s no list of every object. The SVG to Slides extension adds a Layers panel, on Option+1 (Alt+1 on Windows)."),
        ("Can I edit points in Google Slides like in PowerPoint?",
         "Only on polylines, which have straight segments: double-click one, or right-click and choose Edit points. Curved shapes and Slides&rsquo; preset shapes have no Edit points without an extension."),
        ("How do I crop an image to a shape in Google Slides?",
         "Select the image, click the arrow next to Crop, and pick a shape. It works like PowerPoint&rsquo;s Crop to Shape, with Slides&rsquo; own preset shapes."),
        ("What is the Google Slides equivalent of Format Painter?",
         "Paint format, on the toolbar. It copies formatting from one object or piece of text to another, and can paint several in a row."),
    ],
    sources=[("Draw a picture by combining and merging shapes (Microsoft Support)", U_MS_MERGE),
             ("Merge shapes, including the PowerPoint for the web note (Microsoft Support)", U_MS_MERGE_WEB),
             ("Draw or edit a freeform shape (Microsoft Support)", U_MS_POINTS),
             ("Manage objects with the Selection pane (Microsoft Support)", U_MS_PANE),
             ("Edit SVG images in Microsoft 365 (Microsoft Support)", U_MS_SVG),
             ("Crop a picture to fit in a shape (Microsoft Support)", U_MS_CROP),
             ("Merge Shape commands in PowerPoint 2013 (Indezine)", U_INDEZINE_MERGE),
             ("Insert and arrange text, shapes and lines (Google Docs Editors Help)", U_G_SHAPES),
             ("Crop and adjust images (Google Docs Editors Help)", U_G_CROP),
             ("Copy formatting with paint format (Google Docs Editors Help)", U_G_PAINT),
             ("Limits and known issues (SVG to Slides docs)", "https://svgslid.es" + D_LIMITS)],
    related=["google-slides-shape-features", "insert-svg-google-slides-every-method", "native-ui-mockups-google-slides"],
)


# ====================================================================== 5. Troubleshooting
CHECK = table(
    ["If the file contains", "Expect", "Fix before export"],
    [["<code>&lt;text</code>", "Missing words, or words outlined into shapes", "Convert text to outlines"],
     ["<code>&lt;style</code>", "Black shapes in the web uploader", "Write styles as presentation attributes"],
     ["<code>hsl(</code>", "Black shapes in the web uploader", "Export colours as hex"],
     ["<code>stroke=\"currentColor\"</code> on the root <code>&lt;svg&gt;</code>", "Nothing, in extension versions before 1.3.1", "Outline strokes, or update the extension"],
     ["<code>&lt;mask</code>, <code>&lt;filter</code>, <code>&lt;pattern</code>", "Lost masks and shadows, black pattern fills", "Flatten or expand the effect"]])

aeo(
    slug="svg-not-working-google-slides",
    order=2,
    kicker="Troubleshooting",
    title="SVG Not Working in Google Slides? Every Symptom and Fix",
    h1="Your SVG didn&rsquo;t make it into Google Slides intact. Here&rsquo;s why, symptom by symptom.",
    dek="Most SVG failures in Slides come from something inside the file: text, CSS colours, masks, filters, or a stroke set in the wrong place. Find the symptom, then the cause, then the fix.",
    desc="Why an SVG won't insert into Google Slides, turns blurry, arrives black, or loses its text or gradient, and how to fix each one, with a checklist of what to look for inside the file.",
    hero=("hero-svg-trouble", "SVG code with the parts that cause trouble in Google Slides highlighted"),
    og="og-svg-trouble.png",
    tldr=[
        "Slides won&rsquo;t place an SVG because it has no SVG import. That&rsquo;s a format limit, not a broken file.",
        "A blurry graphic has become a picture. Go back to the .svg and convert it into shapes.",
        "Missing text, black colours, lost masks and dropped shadows come from features inside the file. Open it in a text editor and look for <code>&lt;text&gt;</code>, <code>&lt;style&gt;</code>, <code>&lt;mask&gt;</code>, <code>&lt;filter&gt;</code> and <code>&lt;pattern&gt;</code>.",
        "Most fixes happen in the design tool before export: outline text, flatten effects, and write colours on each element.",
    ],
    body=f"""
<p>You&rsquo;ve tried the obvious things. You dragged the .svg onto the slide, tried <b>Insert › Image</b>, maybe followed an answer that promised a converter. Either nothing happened, or something came through that isn&rsquo;t quite your graphic: blurry, black, or missing its words.</p>
<p>Each of those symptoms has a specific cause, and most of the causes are in the file rather than in Slides. This post goes symptom by symptom. The results for our own tools come from our tests of 20 sample SVGs. Where a fix belongs in your design tool, it works whatever converter you use.</p>

<h2 id="wont-upload">Slides won&rsquo;t accept the file</h2>
<p>This is the one symptom that isn&rsquo;t a problem with your file. Slides has no SVG import, and Google&rsquo;s Slides API documentation lists the image formats it takes as <a href="{U_API_IMG}">PNG, JPEG and GIF</a>. An .svg isn&rsquo;t something it can place.</p>
<p>The fix is a route that converts the file first. You can export a PNG, which makes it a picture, or turn it into Slides shapes through EMF and Google Drawings, PowerPoint, or a converter that works in Slides. Our post on <a href="{B_METHODS}">every route for an SVG</a> compares them.</p>

<h2 id="blurry">It went in, but it&rsquo;s blurry</h2>
<p>A blurry graphic has become a <i>picture</i>: a grid of pixels at a fixed size. Somewhere along the way it was exported or pasted as a PNG, and enlarging it stretches the pixels. You&rsquo;ll also find that you can&rsquo;t select its parts, and that Slides offers it picture options only.</p>
<p>A picture can&rsquo;t be repaired into a vector. Go back to the .svg and convert it into shapes, which stay sharp at any size.</p>

<h2 id="nothing">A line icon inserted nothing</h2>
<p>Line icons in the style of Lucide and Feather often set their stroke once, on the root <code>&lt;svg&gt;</code> element, as <code>stroke="currentColor"</code>, instead of on each path. Versions of our extension before 1.3.1 found nothing to draw in a file like that. Update to the current version, which turns these strokes into filled outline shapes. The web uploader converts them too, though a <code>currentColor</code> stroke comes out black, which you can recolour on the slide.</p>

<h2 id="black">The shapes arrived black</h2>
<p>Black shapes mean the converter couldn&rsquo;t read a colour, and there are three usual reasons. Some design tools, Illustrator among them, can write colours as CSS classes in a <code>&lt;style&gt;</code> block rather than on each element. Some files write colours as <code>hsl()</code>. And a <i>pattern fill</i>, a repeated tile used as a fill, has no Slides equivalent.</p>
<p>Our Chrome extension 1.4.0 reads CSS classes and <code>hsl()</code> colours. The web uploader reads neither, and pattern fills arrive black in both. To fix the file, look in your design tool&rsquo;s SVG export settings for the option that writes each colour on its own element, often called <i>presentation attributes</i>. Or recolour on the slide: every path is its own shape, so <b>Fill color</b> works on each.</p>

<h2 id="text">The words are missing</h2>
<p>Text in an SVG is stored as text, in a <code>&lt;text&gt;</code> element, not as outlines. Our extension and add-on don&rsquo;t convert text elements at all, so the shapes land and the words don&rsquo;t. The web uploader outlines text into shapes, which look right but can&rsquo;t be retyped.</p>
<p>The dependable fix is in your design tool. Convert the text to outlines before export, so the letters are paths. If the words need to stay editable, leave them out of the SVG and set them in a Slides text box.</p>

<h2 id="gradient">A gradient became one colour</h2>
<p>Our extension keeps gradients since version 1.4.0, and the web uploader keeps them too. Our add-on runs the earlier converter, which fills the shape with the gradient&rsquo;s first colour, and so did the extension before 1.4.0. So check your extension version, or use the web uploader for a file with gradients.</p>
<p>Two limits apply everywhere. A <code>gradientTransform</code> isn&rsquo;t applied, and Slides keeps one opacity for a whole gradient, not one per colour stop.</p>

<h2 id="effects">A mask, shadow or crop disappeared</h2>
<p>SVG can describe effects that Slides shapes can&rsquo;t hold. In our tests, a <i>mask</i> was ignored, so the masked shape showed in full, and a drop-shadow <i>filter</i> was dropped while the shape kept its fill, in both the extension and the web uploader. A <code>clip-path</code> that crops a shape is cropped by extension 1.4.0 and ignored by the web uploader.</p>
<p>Apply masks and effects in your design tool before export, so the result is plain paths. Or rebuild the mask on the slide with our extension&rsquo;s <a href="{G_MASK}">mask</a> and <a href="{G_COMBINE}">combine</a> tools.</p>

<h2 id="many">Nothing happened when you dropped many files</h2>
<p>Our extension takes up to 25 SVG files per drop. Drop more, and nothing is inserted, and a message says so. Split the batch, or use the <a href="{CONVERT}">web uploader</a>, which takes a batch and returns one slide per file.</p>

<h2 id="paste">It asked you to press Command+V</h2>
<p>That&rsquo;s the fallback, not a failure. Our extension hands shapes to Slides the way a paste does. If Slides doesn&rsquo;t accept them directly, the extension puts them on your clipboard and asks you to finish with Command+V, or Ctrl+V on Windows. Press it and the shapes land.</p>

<h2 id="link">The web uploader link stopped working</h2>
<p>Files from the web uploader are deleted after 7 days. Open the link before then and choose <b>File › Make a copy</b>; the copy is yours, and it doesn&rsquo;t expire.</p>

<h2 id="check">Check the file first</h2>
<p>Most of these symptoms can be predicted before you convert anything. An .svg is a text file, so open it in any text editor and search for these:</p>
{CHECK}
<p>In our tests, paths, basic shapes, arcs, nested transforms and even-odd cut-outs converted in every product. A file with none of the items above is mostly made of those.</p>

<h2 id="tested">What we have tested</h2>
<p>Every result above comes from 20 sample files, each built to test one SVG feature, run through the web uploader on November 11, 2026 and through Chrome extension 1.4.0 on November 24, 2026. The files and the full table are on our <a href="{SPECS}">specs page</a>, and our <a href="{D_COMPAT}">SVG feature support</a> topic covers the add-on. We haven&rsquo;t run the EMF or PowerPoint routes against the same files.</p>

<h2 id="rules">Rules of thumb</h2>
<p>Most of these problems are cheaper to fix in the file than on the slide:</p>
<ul>
<li><b>Outline text before export.</b> Then words can&rsquo;t go missing.</li>
<li><b>Write colours on each element.</b> Style sheets are where black shapes come from.</li>
<li><b>Flatten effects in the design tool.</b> Slides shapes can&rsquo;t hold masks, filters or patterns.</li>
</ul>
""",
    faq=[
        ("Why can&rsquo;t I insert an SVG into Google Slides?",
         "Slides has no SVG import, so it can&rsquo;t place an .svg file. Export a PNG, which makes a picture, or convert the SVG into Slides shapes with a converter such as SVG to Slides."),
        ("Why is my SVG blurry in Google Slides?",
         "It went in as a picture, made of pixels, so it blurs when enlarged. Convert the original .svg into shapes instead; they stay sharp at any size."),
        ("Why do my SVG colours turn black in Google Slides?",
         "The converter couldn&rsquo;t read the colour. Colours written as CSS classes or hsl() arrive black in some converters, and pattern fills arrive black in all of them. Export with colours written on each element, or recolour the shapes in Slides."),
        ("Why is the text missing from my SVG in Google Slides?",
         "Text in an SVG is stored as text, and many converters don&rsquo;t convert it. Convert the text to outlines in your design tool before export, or set the words in a Slides text box."),
    ],
    sources=[("Add images to a slide (Google Slides API)", U_API_IMG),
             ("Insert or delete images and videos (Google Docs Editors Help)", U_G_IMAGES),
             ("SVG to Slides specs and tested compatibility", "https://svgslid.es/specs"),
             ("SVG feature support (SVG to Slides docs)", "https://svgslid.es" + D_COMPAT),
             ("Limits and known issues (SVG to Slides docs)", "https://svgslid.es" + D_LIMITS)],
    related=["insert-svg-google-slides-every-method", "chrome-extension-vs-add-on-google-slides", "google-slides-shape-features"],
)


# ====================================================================== 6. Text spacing
KINDS_SP = table(
    ["Spacing", "Also called", "In Slides", "Unit"],
    [["Letter spacing", "Tracking", "Toolbar, or <b>Format › Text › Letter spacing</b>", "Points"],
     ["Kerning", "Pair kerning", "No control; the font sets it", "&mdash;"],
     ["Line spacing", "Leading", "<b>Line &amp; paragraph spacing</b> button, or the Format menu", "A multiple of single spacing"],
     ["Paragraph spacing", "Space before, space after", "<b>Custom spacing</b> dialog", "Points"]])

BRAND = table(
    ["The brand guide says", "Set in Slides"],
    [["Tracking &minus;20, in thousandths of an em", "Letter spacing of &minus;20 &times; the font size &divide; 1,000, in points"],
     ["Kerning: metric", "Nothing to set. Slides uses the font&rsquo;s kerning"],
     ["Leading 1.2", "Custom line spacing near 1.2, checked against a reference layout"],
     ["12 pt after each paragraph", "<b>Custom spacing</b>, After: 12"]])

aeo(
    slug="google-slides-text-spacing-kerning-line-paragraph",
    order=1,
    kicker="Type in Slides",
    title="Google Slides Text Spacing: Letter Spacing, Kerning, Line and Paragraph Spacing",
    h1="Google Slides has four kinds of text spacing. You can set three of them.",
    dek="Letter spacing, line spacing and paragraph spacing each have a control in Slides. Kerning doesn&rsquo;t: the font sets it. Here&rsquo;s where each control lives, what unit it takes, and how to translate a brand guide into it.",
    desc="How text spacing works in Google Slides: letter spacing (tracking), kerning, line spacing (leading) and paragraph spacing, where each control lives, its unit, and how to set values from a brand guide.",
    hero=("hero-text-spacing", "Letter spacing, kerning, line spacing and paragraph spacing shown on sample text"),
    og="og-text-spacing.png",
    tldr=[
        "Letter spacing, or tracking, is on the toolbar and under <b>Format › Text › Letter spacing</b>, in points. The presets are 6, 3, 0 and &minus;1.5.",
        "Kerning has no control. The font sets it, and in our tests Slides kept it in PDF exports.",
        "Line spacing is a multiple of single spacing. The presets are Single, 1.15, 1.5 and Double, and custom values can go below 1.",
        "Paragraph spacing is set before and after a paragraph, in points, in the <b>Custom spacing</b> dialog.",
        "Brand guides give tracking in thousandths of an em. Multiply by the font size and divide by 1,000 to get points.",
    ],
    body=f"""
<p>A brand guide&rsquo;s type page usually reads like a spec: headline tracking &minus;20, body leading 1.2, 12 pt after each paragraph. Setting that in Google Slides means finding four separate controls, and finding out that one of them doesn&rsquo;t exist.</p>
<p>The last of the three that do exist arrived in autumn 2026, when Slides gained <a href="{LS}">letter spacing</a>. So, as of December 2026, here&rsquo;s where each kind of spacing lives and what unit it takes.</p>

<h2 id="map">The four kinds</h2>
{KINDS_SP}
<p>The terms are worth keeping straight, because brand guides and tools use them loosely. <i>Tracking</i> adds the same space after every letter in a selection. <i>Kerning</i> adjusts the gap between one particular pair of letters, like <i>AV</i>, and comes from the font. <i>Leading</i> is the distance between lines. And <i>paragraph spacing</i> adds space before or after a whole paragraph, on top of the leading.</p>

<h2 id="letter">Letter spacing</h2>
<p>Select some text, or click the edge of a text box to select all of it. Then use the letter spacing button on the toolbar, or <b>Format › Text › Letter spacing</b>. The presets are 6, 3, 0 and &minus;1.5, and <b>Custom spacing</b> takes any value, decimals and negatives included.</p>
<p>The unit is points, and that has a consequence. A fixed amount of space is a bigger share of a small letter than of a large one, so +3 on 10 pt text is far more visible than +3 on 60 pt. Brand guides usually give tracking in thousandths of an em, which scales with the type. To convert, multiply the value by the font size and divide by 1,000. Tracking of &minus;20 on a 40 pt headline is &minus;0.8 pt, and +50 on 12 pt capitals is +0.6 pt.</p>
<p>Use it on capitals and large headlines. Body text should stay at 0, because fonts are already spaced for reading sizes. Our <a href="{LS}">letter spacing post</a> goes into where it helps.</p>

<h2 id="kerning">Kerning</h2>
<p>There&rsquo;s no kerning control in Slides, and for most work that&rsquo;s fine. Kerning is built into the font, so pairs like <i>To</i> and <i>AV</i> sit closer than the rest without you doing anything.</p>
<p>Two things came out of <a href="{LS_PDF}">our PDF export test</a> of 10 Google Fonts. Slides kept each font&rsquo;s kerning in the exported PDF, even with letter spacing applied: tight pairs moved by the same amount as every other pair. And not every font has kerning to keep. Open Sans, in our test, had none.</p>
<p>If one pair looks wrong in a large headline, the only fix is letter spacing on that pair alone. Because the space is added after each letter, select the first letter of the pair and give it a small negative value.</p>

<h2 id="line">Line spacing</h2>
<p>Line spacing is set with the <b>Line &amp; paragraph spacing</b> button on the toolbar, or from the Format menu. The presets are Single, 1.15, 1.5 and Double, and <b>Custom spacing</b> takes any multiple. Since <a href="{U_2019_LINE}">September 2019</a>, that multiple can be less than 1, a change Google made for teams matching brand guidelines.</p>
<p>The catch is the unit. Slides measures line spacing as a multiple of a font&rsquo;s single spacing, while a brand guide may give leading as a ratio of the font size, or in points. Those aren&rsquo;t the same thing, because each font sets its own single spacing. So treat the guide&rsquo;s number as a starting point: set a custom value close to it, then compare the result with a reference layout.</p>

<h2 id="paragraph">Paragraph spacing</h2>
<p>The same menu has quick options to add space before or after a paragraph, and the <b>Custom spacing</b> dialog takes exact values. Under <b>Paragraph spacing</b>, set <b>Before</b> and <b>After</b> in points.</p>
<p>Use paragraph spacing, not empty lines, to separate paragraphs. An empty line is a full line at the current size, so the gap changes whenever the size does, and it can end up at the top of a column when text is edited. Space after is a fixed amount that stays with its paragraph.</p>

<h2 id="fit">Autofit, the hidden spacing control</h2>
<p>One more setting changes how spacing looks without touching it. <i>Autofit</i> decides what happens when text outgrows its box, and Slides has three settings: <b>Do not autofit</b>; <b>Shrink text on overflow</b>, the default for theme placeholders; and <b>Resize shape to fit text</b>, the default for text boxes. You&rsquo;ll find them under <b>Format › Format options › Text fitting</b>, or by right-clicking the box.</p>
<p>Shrink on overflow is the one to watch. It makes the text smaller to fit, so a headline you tracked at &minus;0.8 pt for 40 pt type may be drawn smaller than 40 pt, where the same tracking is relatively tighter. For type you&rsquo;ve tuned, set the box to <b>Do not autofit</b> and size it yourself.</p>

<h2 id="brand">From brand guide to Slides</h2>
<p>Putting it together, a typical type spec translates like this:</p>
{BRAND}

<h2 id="tested">What we have tested</h2>
<p>Letter spacing and kerning come from our own tests: the controls on November 7, 2026, and PDF export on November 14, 2026, across 10 Google Fonts at six sizes. Line spacing, paragraph spacing and autofit come from Google&rsquo;s announcements and help pages and from Slidesgo&rsquo;s guide to the spacing dialog. We haven&rsquo;t tested how line and paragraph spacing export to PDF.</p>

<h2 id="rules">Rules of thumb</h2>
<p>Spacing holds up when each control does only its own job:</p>
<ul>
<li><b>Convert tracking for each size.</b> A guide&rsquo;s &minus;20 is a different number of points at every size.</li>
<li><b>Separate paragraphs with space after.</b> Empty lines change with the text.</li>
<li><b>Turn off autofit on tuned type.</b> Shrinking the text undoes the spacing you set.</li>
</ul>
""",
    faq=[
        ("How do I change letter spacing in Google Slides?",
         "Select the text, then click the letter spacing button on the toolbar, or choose Format › Text › Letter spacing. Pick 6, 3, 0 or &minus;1.5, or choose Custom spacing and type any value in points."),
        ("Can you adjust kerning in Google Slides?",
         "No. Slides has no kerning control; it uses the kerning built into the font. To close one pair, select its first letter and apply a small negative letter spacing."),
        ("How do I make line spacing smaller than 1 in Google Slides?",
         "Open the Line &amp; paragraph spacing menu, choose Custom spacing, and type a value below 1, such as 0.9. Slides has allowed values below 1 since 2019."),
        ("How do I add space after a paragraph in Google Slides?",
         "Open the Line &amp; paragraph spacing menu and choose to add space after the paragraph, or choose Custom spacing and set After, in points, under Paragraph spacing."),
    ],
    sources=[("Change how paragraphs and fonts look (Google Docs Editors Help)", U_G_TEXT),
             ("Better line spacing support for branding in Google Docs and Slides (Google Workspace Updates, 2019)", U_2019_LINE),
             ("Change indentation, spacing and line spacing in Google Slides (Slidesgo)", U_SLIDESGO_SPACING),
             ("Customize how text fits in text boxes (Google Docs Editors Help)", U_G_FIT),
             ("Google Slides finally does letter spacing (svgslid.es)", "https://svgslid.es" + LS),
             ("Letter spacing survives the PDF (svgslid.es)", "https://svgslid.es" + LS_PDF)],
    related=["letter-spacing-google-slides", "letter-spacing-google-slides-pdf-export", "google-slides-shape-features"],
)
