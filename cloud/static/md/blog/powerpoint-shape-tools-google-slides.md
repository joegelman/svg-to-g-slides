# Moving from PowerPoint to Google Slides? Most of the shape tools didn’t make the trip.

*Dec 10, 2026 · svgslid.es blog*

Merge Shapes, the Selection Pane and Convert to Shape have no equivalent in Google Slides, and Edit Points has only a partial one. Here’s each tool, what Slides offers instead, and how to fill the gaps.

## TL;DR
- Slides has no Merge Shapes, no Selection Pane and no Convert to Shape. Its Edit points works on polylines only.
- Crop to Shape becomes masking from the arrow next to Crop. Format Painter becomes Paint format. Freeform becomes Polyline, Curve and Scribble.
- PowerPoint for the web can’t merge shapes either. Microsoft sends users to the desktop app.
- The gaps can be filled by building in desktop PowerPoint first, or with an extension that adds the tools inside Slides.

If you’ve built decks in PowerPoint for years, your hands know where the shape tools are. You select two circles, reach for **Merge Shapes**, and in Google Slides there’s nothing there. The same thing happens with the Selection Pane, with Edit Points on a rounded rectangle, and with Convert to Shape on an SVG icon.
It helps to know that this isn’t only a Google gap. Microsoft’s own help page says combining shapes isn’t currently possible in PowerPoint for the web (https://support.microsoft.com/en-au/office/merge-shapes-228dd1ca-90f8-4b59-ad61-4a03a823f989), and points you to the desktop app. The browser versions of both products leave out the heavier drawing tools. So the useful question isn’t where the menu went. It’s which tools have an equivalent in Slides, which have a partial one, and which need something added.

## The map

| PowerPoint | Where it is in PowerPoint | Google Slides, built in | Added by SVG to Slides |
|---|---|---|---|
| Merge Shapes: Union, Combine, Fragment, Intersect, Subtract | **Shape Format › Merge Shapes** | None | Union, Subtract, Intersect, Exclude |
| Edit Points | **Shape Format › Edit Shape › Edit Points**, or right-click | **Edit points** on polylines only | Edit Shape, on any shape |
| Selection Pane | **Home › Arrange › Selection Pane**, or Alt+F10 | **Arrange › Order** | Layers panel, Option+1 |
| Convert to Shape, for SVG | **Graphics Format › Convert to Shape** | No SVG import | Drag the .svg onto the slide |
| Crop to Shape | **Picture Format › Crop › Crop to Shape** | The arrow next to **Crop**, preset shapes | Mask with any shape, Option+Shift+K |
| Text cut into shapes, via Merge Shapes | **Shape Format › Merge Shapes**, with text selected | None | Outline text, Option+Command+T |
| Freeform and Scribble | **Insert › Shapes** | Line menu: **Polyline**, **Curve**, **Scribble** | Pen with curve handles, Option+Shift+P |
| Format Painter | **Home › Format Painter** | **Paint format** | — |
| Align and distribute | **Arrange › Align** | **Arrange › Align**, **Arrange › Distribute** | — |

The shortcuts in the last column are for Mac. On Windows, use Alt in place of Option, and Ctrl+Alt+T for Outline text.

## Merge Shapes

This is the tool switchers miss most, because so much custom drawing in PowerPoint starts with it. PowerPoint has five operations (https://www.microsoft.com/en-us/microsoft-365/blog/?p=163291): Union, Combine, Fragment, Intersect and Subtract. Slides has none, and **Group** isn’t a substitute. It moves shapes together, but they keep their separate outlines.
There are two ways around the gap. You can merge the shape in desktop PowerPoint and open the .pptx in Slides, as with the SVG route below; we haven’t tested how every kind of merged shape imports, so check the result. Or you can add the operations to Slides. Our extension has four: Union, Subtract, Intersect and Exclude, on Option+Shift+U, S, I and E. Exclude does what PowerPoint calls Combine (https://support.microsoft.com/en-us/office/draw-a-picture-by-combining-and-merging-shapes-2c9ce121-7b28-46ed-aec9-eae20cdddb15), keeping everything except the overlap. There’s no equivalent of Fragment.

## Edit Points

PowerPoint lets you edit the points of most shapes (https://support.microsoft.com/en-us/office/draw-or-edit-a-freeform-shape-44d7bb9d-c05c-4e1c-a486-e35fc322299b), from a triangle to a freeform. Slides’ **Edit points** is narrower. It works on polylines, the shapes drawn corner by corner with the Polyline tool, and their segments stay straight. Circles, rounded rectangles, arrows and anything with a curve have no Edit points in Slides.
For those, there’s no built-in route. Our extension’s Edit Shape works on any shape, including Slides’ own: double-click it, click **Edit Shape**, and drag points and curve handles on the slide. Slides’ own shapes are converted to custom shapes first, and that’s one-way, so duplicate a shape before you edit it if you might want the original back.

## Selection Pane

PowerPoint’s Selection Pane (https://support.microsoft.com/en-us/office/manage-objects-with-the-selection-pane-a6b2fd3e-d769-46c1-9b9c-b94e04a72550) lists every object on the slide, and lets you select, rename, hide and reorder them, which is how you reach a shape buried under three others. Slides has nothing like it. Its **Arrange › Order** commands move the selected object forward or back, but you have to be able to select it first.
Our Layers panel (https://svgslid.es/guides/layers-panel-google-slides) is the closest match. Press Option+1 and every object on the slide is listed, front first. Click a row to select it, drag rows to restack, double-click to rename, and click the eye to hide an object while you work. Two differences are worth knowing: hiding an object affects only your own view and ends when you reload the page, and layer names are kept on your computer, not in the file.

## Convert to Shape

PowerPoint inserts SVG files and, with Convert to Shape, breaks them into ordinary shapes you can recolour part by part. Slides can’t insert SVG at all. That leaves three routes: convert in PowerPoint and open the .pptx in Slides, go through EMF and Google Drawings, or use a converter that works in Slides. Our post on every route for an SVG (https://svgslid.es/blog/insert-svg-google-slides-every-method) compares them.

## Crop to Shape

This one has a real equivalent. In Slides, select an image, click the arrow next to **Crop** and pick a shape, and the image is masked to it. The shapes are Slides’ own presets, and coloured handles adjust them. To mask with a shape you drew, or with a logo, the preset list isn’t enough; our extension’s mask, on Option+Shift+K, takes any shape.

## The smaller tools

Several everyday tools carry straight over. Format Painter is **Paint format**, and it can paint several objects in a row. **Arrange › Align** and **Arrange › Distribute** work much as they do in PowerPoint, with Distribute needing three or more objects. Freeform drawing splits into three tools on Slides’ Line menu: **Polyline** for corners, **Curve** for smooth lines through the points you click, and **Scribble** for freehand.
One trick doesn’t carry over at all. In PowerPoint, Merge Shapes works on text too (https://www.indezine.com/products/powerpoint/learn/powerpoint-2013/merge-shape-commands.html), so you can cut words out of a shape. Slides can’t turn text into shapes. Our extension’s Outline text (https://svgslid.es/guides/outline-text-google-slides) does, and on the computer that outlined it, the same command puts the text back.

## What we have tested

The PowerPoint column comes from Microsoft’s support pages, linked below; we didn’t re-run each command in PowerPoint for this post. The Slides column comes from Google’s help pages and our own tests of Edit points. The last column comes from our documentation for Chrome extension 1.4.0. We haven’t tested how merged PowerPoint shapes import into Slides.

## Rules of thumb

Most PowerPoint drawing habits survive the move, once you know which tool took over:

- **Draw straight-edged shapes as polylines.** Slides can edit their points without help.
- **Mask from the Crop arrow.** Preset shapes need nothing extra.
- **Don’t fake a merge with Group.** The outlines stay separate.

## Questions

### Does Google Slides have Merge Shapes?

No. Slides has no union, combine, fragment, intersect or subtract. Merge the shape in desktop PowerPoint first, or add the commands with an extension such as SVG to Slides, which has Union, Subtract, Intersect and Exclude.

### Is there a Selection Pane in Google Slides?

No. Arrange › Order moves a selected object forward or back, but there’s no list of every object. The SVG to Slides extension adds a Layers panel, on Option+1 (Alt+1 on Windows).

### Can I edit points in Google Slides like in PowerPoint?

Only on polylines, which have straight segments: double-click one, or right-click and choose Edit points. Curved shapes and Slides’ preset shapes have no Edit points without an extension.

### How do I crop an image to a shape in Google Slides?

Select the image, click the arrow next to Crop, and pick a shape. It works like PowerPoint’s Crop to Shape, with Slides’ own preset shapes.

### What is the Google Slides equivalent of Format Painter?

Paint format, on the toolbar. It copies formatting from one object or piece of text to another, and can paint several in a row.
We make SVG to Slides, which is named in this post. Google Slides, Google Drawings, Google Drive, Google Workspace and Gemini are trademarks of Google LLC. PowerPoint and Microsoft 365 are trademarks of the Microsoft group of companies.
