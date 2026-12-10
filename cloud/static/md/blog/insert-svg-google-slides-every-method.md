# Every way to get an SVG into Google Slides, and what each one keeps

*Dec 10, 2026 · svgslid.es blog*

Slides doesn’t import SVG files, so every route is a workaround. Some flatten the file into a picture. Others turn it into native shapes you can recolour. Here’s each one, what it needs, and what survives the trip.

## TL;DR
- Google Slides has no SVG import. It inserts images, such as PNG, JPEG and GIF files, so an SVG either becomes a picture or has to be converted into Slides’ own shapes.
- A picture is one object that blurs when enlarged. Converted shapes can be recoloured part by part and resized without loss.
- Three kinds of route give you shapes: EMF through Google Drawings, PowerPoint’s Convert to Shape, and a converter that works inside Slides, such as the Insert SVG extension or SVG to Slides.
- Every converter drops something. Check the file for text, masks, filters and gradients before you pick one.

Someone sends you the logo as an .svg file. You open the deck, choose **Insert › Image › Upload from computer**, pick the file, and Slides won’t place it. Nothing is wrong with the file. Slides just doesn’t read the format.
Google’s Slides API documentation spells out the rule for images: each one must be PNG, JPEG or GIF (https://developers.google.com/workspace/slides/api/guides/add-image), under 50 MB and no more than 25 megapixels. SVG isn’t on the list, and Slides has no SVG import of any other kind. So every way of getting an SVG into a deck is a workaround, and the workarounds split into two groups by what they produce.

## Picture or shapes

That split matters more than the choice of tool. A *picture* is one object made of pixels. You can move it, crop it and resize it, but you can’t select the part that’s the wrong blue, and it blurs once you enlarge it past its pixel size. *Native shapes* are the objects Slides draws itself, the same kind you get from the Shape menu. When an SVG is converted, each of its paths becomes one of them, so you can recolour it with **Fill color**, resize it at any size and animate it on its own.
So the first question isn’t which tool to use. It’s whether you’ll need to change the graphic once it’s on the slide. An illustration you’ll never touch can be a picture. A logo you’ll recolour for a dark slide, or an icon set you’ll restyle to the theme, needs to be shapes.

## The routes, compared

Five routes are in common use. Here they are side by side:

| Route | What you need | Lands as | Cost and limits |
|---|---|---|---|
| Export a PNG, then **Insert › Image** | Anything that exports PNG | Picture | Free. One object that blurs when enlarged. |
| Convert to EMF, open it in Google Drawings, copy | An SVG-to-EMF converter and Google Drive | Shapes | Free. Four steps for every file. |
| PowerPoint’s **Convert to Shape**, then open the .pptx in Slides | Microsoft 365 PowerPoint on Windows | Shapes | A PowerPoint licence, and a round trip through Drive. |
| Insert SVG (https://svg2gslides.com/) (svg2gslides.com) | A Chrome or Edge extension | Shapes | Free tier: one editable SVG a day, unlimited PNG inserts. Pro: unlimited. |
| SVG to Slides (svgslid.es) | A Chrome extension, or no install: web uploader, add-on or Figma plugin | Shapes | Free, with no daily cap. Up to 25 files per drop in the extension. |

Add-ons that convert SVG to PNG inside Slides, such as Image Converter for Google Slides (https://workspace.google.com/marketplace/app/image_converter_for_google_slides/440406304529), belong in the first row. They save the export step, but what lands is still a picture.

## The picture route

Exporting a PNG is where most people start, because it needs nothing new. For a one-off graphic at a fixed size, it’s fine. The cost shows up later: the graphic can’t change colour when the theme does, and it has to be exported again at a larger size before it goes on a big screen.
If you take this route anyway, export at two or three times the size the graphic will appear on the slide. That keeps it sharp on a projector, though it does nothing for editing.

## The EMF route

This is the oldest free route to real shapes. *EMF* is a Windows vector format that Google Drawings can open as shapes, which makes Drawings a bridge between the SVG and the deck:

- Convert the SVG to EMF, or WMF, with a desktop or online converter.
- Upload the file to Google Drive.
- Open it with Google Drawings.
- Copy the shapes and paste them into your slide.

It works, and it costs nothing. The catch is four steps per file. For one logo that’s a few minutes. For a 40-icon set it’s an afternoon, and the result depends on the converter, so compare each icon against the original.

## The PowerPoint route

PowerPoint reads SVG natively, which makes it a better converter than it looks. Insert the file, choose Convert to Shape, and Microsoft 365 breaks the graphic into ordinary PowerPoint shapes. Microsoft’s help page notes one limit: to colour parts of an SVG separately you have to convert it first, and for now that takes Office for Microsoft 365 on Windows (https://support.microsoft.com/en-gb/office/edit-svg-images-in-microsoft-365-69f29d39-194a-4072-8c35-dbe5e7ea528c).

- In PowerPoint, choose **Insert › Pictures** and pick the SVG.
- Select it and choose **Convert to Shape**.
- Save the file as .pptx and upload it to Google Drive.
- Open it with Google Slides and copy the shapes into your deck.

If your company already lives in PowerPoint, this route needs no new tools. If it doesn’t, it means a licence, and a round trip through Drive for every graphic.

## Converters that work inside Slides

The last two routes skip the bridge. Both are Chrome extensions that convert the SVG in your browser and place it on the slide as shapes, so the file goes from your folder to the deck in one move.
Insert SVG (https://svg2gslides.com/) takes a dropped file, the file picker or pasted SVG code, and its site says the conversion runs locally. Its free tier gives one editable SVG a day plus unlimited PNG inserts, and Pro removes the cap.
SVG to Slides is ours, and it has four ways in. The Chrome extension (https://chromewebstore.google.com/detail/svg-to-slides/bdhhnakellmdnbgbdokiojipaebdeioi) takes up to 25 files per drop, or pasted SVG code, and converts them inside the browser. The web uploader (https://svgslid.es/convert) needs no install: upload a batch and get a Google Drive file with one slide per SVG. The Workspace add-on (https://svgslid.es/google-slides-addon) opens a dialog in Slides and finishes with a paste. And the Figma plugin (https://svgslid.es/figma-plugin) copies up to 48 selected layers to the clipboard as Slides shapes. All four are free, with no daily cap.

## What survives the conversion

No converter keeps everything, because Slides’ shapes can’t hold everything an SVG can describe. Paths, fills and outlines are the easy part. Text, masks and effects are where routes differ, so it pays to know what’s in your file before you choose.
We test our own products against 20 sample files, each built to exercise one SVG feature. Here’s how the extension and the web uploader handle the features that most often go wrong:

| SVG feature | Chrome extension 1.4.0 | Web uploader |
|---|---|---|
| Paths, basic shapes, arcs, nested transforms, even-odd holes | Converted | Converted |
| Linear and radial gradients | Kept as gradients | Kept as gradients |
| Transparency (`fill-opacity`) | Kept | Shapes kept, transparency lost |
| Colours set by CSS classes, Illustrator style | Converted | Shapes kept, colours black |
| `<use>` with `<symbol>` (icon sprites) | Converted | Not converted |
| `clip-path` that crops a shape | Cropped | Clip ignored; the full shape shows |
| `<text>` | Not converted | Outlined into shapes, not editable text |
| Masks, pattern fills, drop-shadow filters | Mask ignored, pattern filled black, shadow dropped | The same |

The add-on runs the earlier converter, which fills a gradient with its first colour and drops transparency. The full table, with the test files to download, is on the specs page (https://svgslid.es/specs).
We haven’t run the same 20 files through the EMF, PowerPoint or Insert SVG routes, so we won’t guess at their results. The files are free to download, which means you can run them through any route yourself.

## Which route to use

Most people need one of four answers. For a single logo you’ll never recolour, a PNG is fine. For graphics you’ll edit in a deck you work in every day, use a converter inside Slides. For a whole icon set, or a computer where you can’t install extensions, use a web uploader. And if your team already designs in PowerPoint, Convert to Shape costs nothing new.
Two shortcuts skip the file altogether. The svgslid.es icon library (https://svgslid.es/icons) copies any of its icons to the clipboard as Slides shapes, with no extension. And in Figma, the plugin does the same for any selection.

## What we have tested

The compatibility results come from our own tests: the web uploader on November 11, 2026, and Chrome extension 1.4.0 on November 24, 2026, each against the same 20 files. The other routes are described from their own documentation, Microsoft’s help pages and our insert guide (https://svgslid.es/guides/insert-svg-into-google-slides). We haven’t timed or scored them against each other.
We make SVG to Slides. We’ve described the alternatives as their makers do, and the table above shows where our own tools fall short.

## Rules of thumb

Choose the route by what you’ll do with the graphic after it lands:

- **Convert anything you’ll recolour.** A picture can’t change colour with the theme.
- **Check the file before you choose.** Text, masks and filters decide more than the tool does.
- **Outline text in your design tool.** Outlined letters are paths, and paths convert.

## Questions

### How do I insert an SVG into Google Slides and keep it editable?

Convert it into Slides’ native shapes. The free routes are converting it to EMF and copying it from Google Drawings, PowerPoint’s Convert to Shape, or a converter that works inside Slides, such as the SVG to Slides Chrome extension: drag the .svg onto the slide and each path becomes a shape you can recolour.

### Can Google Slides import SVG files?

No. Slides inserts images, such as PNG, JPEG and GIF files, but has no SVG import. An SVG has to be exported as an image, which turns it into a picture, or converted into shapes first.

### Why does my SVG look blurry in Google Slides?

It went in as a picture, so it’s made of pixels and blurs when you enlarge it. Converted into shapes, it stays sharp at any size.

### Is there a free SVG to Google Slides converter?

Yes. SVG to Slides is free with no daily cap, as a Chrome extension, a web uploader at svgslid.es/convert, a Workspace add-on and a Figma plugin. The EMF and Google Drawings route is also free but takes four steps per file. The Insert SVG extension’s free tier converts one editable SVG a day.
We make SVG to Slides, which is named in this post. Google Slides, Google Drawings, Google Drive, Google Workspace and Gemini are trademarks of Google LLC. PowerPoint and Microsoft 365 are trademarks of the Microsoft group of companies.
