# Your SVG didn’t make it into Google Slides intact. Here’s why, symptom by symptom.

*Dec 10, 2026 · svgslid.es blog*

Most SVG failures in Slides come from something inside the file: text, CSS colours, masks, filters, or a stroke set in the wrong place. Find the symptom, then the cause, then the fix.

## TL;DR
- Slides won’t place an SVG because it has no SVG import. That’s a format limit, not a broken file.
- A blurry graphic has become a picture. Go back to the .svg and convert it into shapes.
- Missing text, black colours, lost masks and dropped shadows come from features inside the file. Open it in a text editor and look for <text>, <style>, <mask>, <filter> and <pattern>.
- Most fixes happen in the design tool before export: outline text, flatten effects, and write colours on each element.

You’ve tried the obvious things. You dragged the .svg onto the slide, tried **Insert › Image**, maybe followed an answer that promised a converter. Either nothing happened, or something came through that isn’t quite your graphic: blurry, black, or missing its words.
Each of those symptoms has a specific cause, and most of the causes are in the file rather than in Slides. This post goes symptom by symptom. The results for our own tools come from our tests of 20 sample SVGs. Where a fix belongs in your design tool, it works whatever converter you use.

## Slides won’t accept the file

This is the one symptom that isn’t a problem with your file. Slides has no SVG import, and Google’s Slides API documentation lists the image formats it takes as PNG, JPEG and GIF (https://developers.google.com/workspace/slides/api/guides/add-image). An .svg isn’t something it can place.
The fix is a route that converts the file first. You can export a PNG, which makes it a picture, or turn it into Slides shapes through EMF and Google Drawings, PowerPoint, or a converter that works in Slides. Our post on every route for an SVG (https://svgslid.es/blog/insert-svg-google-slides-every-method) compares them.

## It went in, but it’s blurry

A blurry graphic has become a *picture*: a grid of pixels at a fixed size. Somewhere along the way it was exported or pasted as a PNG, and enlarging it stretches the pixels. You’ll also find that you can’t select its parts, and that Slides offers it picture options only.
A picture can’t be repaired into a vector. Go back to the .svg and convert it into shapes, which stay sharp at any size.

## A line icon inserted nothing

Line icons in the style of Lucide and Feather often set their stroke once, on the root `<svg>` element, as `stroke="currentColor"`, instead of on each path. Versions of our extension before 1.3.1 found nothing to draw in a file like that. Update to the current version, which turns these strokes into filled outline shapes. The web uploader converts them too, though a `currentColor` stroke comes out black, which you can recolour on the slide.

## The shapes arrived black

Black shapes mean the converter couldn’t read a colour, and there are three usual reasons. Some design tools, Illustrator among them, can write colours as CSS classes in a `<style>` block rather than on each element. Some files write colours as `hsl()`. And a *pattern fill*, a repeated tile used as a fill, has no Slides equivalent.
Our Chrome extension 1.4.0 reads CSS classes and `hsl()` colours. The web uploader reads neither, and pattern fills arrive black in both. To fix the file, look in your design tool’s SVG export settings for the option that writes each colour on its own element, often called *presentation attributes*. Or recolour on the slide: every path is its own shape, so **Fill color** works on each.

## The words are missing

Text in an SVG is stored as text, in a `<text>` element, not as outlines. Our extension and add-on don’t convert text elements at all, so the shapes land and the words don’t. The web uploader outlines text into shapes, which look right but can’t be retyped.
The dependable fix is in your design tool. Convert the text to outlines before export, so the letters are paths. If the words need to stay editable, leave them out of the SVG and set them in a Slides text box.

## A gradient became one colour

Our extension keeps gradients since version 1.4.0, and the web uploader keeps them too. Our add-on runs the earlier converter, which fills the shape with the gradient’s first colour, and so did the extension before 1.4.0. So check your extension version, or use the web uploader for a file with gradients.
Two limits apply everywhere. A `gradientTransform` isn’t applied, and Slides keeps one opacity for a whole gradient, not one per colour stop.

## A mask, shadow or crop disappeared

SVG can describe effects that Slides shapes can’t hold. In our tests, a *mask* was ignored, so the masked shape showed in full, and a drop-shadow *filter* was dropped while the shape kept its fill, in both the extension and the web uploader. A `clip-path` that crops a shape is cropped by extension 1.4.0 and ignored by the web uploader.
Apply masks and effects in your design tool before export, so the result is plain paths. Or rebuild the mask on the slide with our extension’s mask (https://svgslid.es/guides/mask-image-custom-shape-google-slides) and combine (https://svgslid.es/guides/combine-shapes-google-slides) tools.

## Nothing happened when you dropped many files

Our extension takes up to 25 SVG files per drop. Drop more, and nothing is inserted, and a message says so. Split the batch, or use the web uploader (https://svgslid.es/convert), which takes a batch and returns one slide per file.

## It asked you to press Command+V

That’s the fallback, not a failure. Our extension hands shapes to Slides the way a paste does. If Slides doesn’t accept them directly, the extension puts them on your clipboard and asks you to finish with Command+V, or Ctrl+V on Windows. Press it and the shapes land.

## The web uploader link stopped working

Files from the web uploader are deleted after 7 days. Open the link before then and choose **File › Make a copy**; the copy is yours, and it doesn’t expire.

## Check the file first

Most of these symptoms can be predicted before you convert anything. An .svg is a text file, so open it in any text editor and search for these:

| If the file contains | Expect | Fix before export |
|---|---|---|
| `<text` | Missing words, or words outlined into shapes | Convert text to outlines |
| `<style` | Black shapes in the web uploader | Write styles as presentation attributes |
| `hsl(` | Black shapes in the web uploader | Export colours as hex |
| `stroke="currentColor"` on the root `<svg>` | Nothing, in extension versions before 1.3.1 | Outline strokes, or update the extension |
| `<mask`, `<filter`, `<pattern` | Lost masks and shadows, black pattern fills | Flatten or expand the effect |

In our tests, paths, basic shapes, arcs, nested transforms and even-odd cut-outs converted in every product. A file with none of the items above is mostly made of those.

## What we have tested

Every result above comes from 20 sample files, each built to test one SVG feature, run through the web uploader on November 11, 2026 and through Chrome extension 1.4.0 on November 24, 2026. The files and the full table are on our specs page (https://svgslid.es/specs), and our SVG feature support (https://svgslid.es/docs/svg-compatibility) topic covers the add-on. We haven’t run the EMF or PowerPoint routes against the same files.

## Rules of thumb

Most of these problems are cheaper to fix in the file than on the slide:

- **Outline text before export.** Then words can’t go missing.
- **Write colours on each element.** Style sheets are where black shapes come from.
- **Flatten effects in the design tool.** Slides shapes can’t hold masks, filters or patterns.

## Questions

### Why can’t I insert an SVG into Google Slides?

Slides has no SVG import, so it can’t place an .svg file. Export a PNG, which makes a picture, or convert the SVG into Slides shapes with a converter such as SVG to Slides.

### Why is my SVG blurry in Google Slides?

It went in as a picture, made of pixels, so it blurs when enlarged. Convert the original .svg into shapes instead; they stay sharp at any size.

### Why do my SVG colours turn black in Google Slides?

The converter couldn’t read the colour. Colours written as CSS classes or hsl() arrive black in some converters, and pattern fills arrive black in all of them. Export with colours written on each element, or recolour the shapes in Slides.

### Why is the text missing from my SVG in Google Slides?

Text in an SVG is stored as text, and many converters don’t convert it. Convert the text to outlines in your design tool before export, or set the words in a Slides text box.
We make SVG to Slides, which is named in this post. Google Slides, Google Drawings, Google Drive, Google Workspace and Gemini are trademarks of Google LLC. PowerPoint and Microsoft 365 are trademarks of the Microsoft group of companies.
