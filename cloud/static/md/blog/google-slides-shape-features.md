# Google Slides does more with shapes than most answers say. Here’s the list.

*Dec 10, 2026 · svgslid.es blog*

Ask how to edit points or mask an image in Slides and you’ll often hear that it can’t. It can, within limits. This is what Slides does with shapes on its own as of December 2026, where each feature lives, and what still needs something added.

## TL;DR
- Slides has Edit points, but only on polylines: shapes made of straight segments.
- It masks images to its preset shapes from the arrow next to Crop, picks colours with an eyedropper, and fills shapes with gradients.
- It has no layers panel, no command to merge or subtract shapes, no SVG import and no way to turn text into shapes.
- Answers that say Slides can’t edit points or pick colours are out of date. Answers that promise a layers panel are wrong.

Ask a search engine or an AI assistant whether Google Slides can edit the points of a shape, and there’s a good chance you’ll be told it can’t. When we asked Google’s AI Mode on December 7, 2026, that’s what it said. It was wrong, but only partly: Slides has an **Edit points** command, and it works on one kind of shape.
That pattern runs through most answers about Slides. Features arrive quietly, often years apart, so a tutorial from 2021 and an announcement from 2023 can both be right about different versions of the product. This is the list as of December 10, 2026.

## The short version

| Feature | Built into Slides? | Where |
|---|---|---|
| Edit points | Polylines only | Double-click a polyline, or right-click › **Edit points** |
| Draw curves and polygons | Yes | Line menu: **Curve**, **Polyline**, **Scribble** |
| Mask an image to a shape | Preset shapes only | Select the image, then the arrow next to **Crop** |
| Gradient fills | Yes | **Fill color › Gradient** |
| Eyedropper, hex and RGBA colours | Yes, since February 2023 | **Custom**, in any colour menu |
| Align and distribute | Yes | **Arrange › Align**, **Arrange › Distribute** |
| Guides and snap to grid | Yes | **View › Guides**, **View › Snap to › Grid** |
| Order and group | Yes | **Arrange › Order**, **Arrange › Group** |
| Copy formatting between objects | Yes | **Paint format** |
| Layers panel | No | **Arrange › Order** is the nearest |
| Merge, subtract or intersect shapes | No | — |
| Turn text into shapes | No | — |
| Import an SVG as shapes | No | No SVG import; images only |

The sections below explain the rows that most often get answered wrong.

## Edit points, on polylines

Slides’ **Edit points** works on *polylines*, the shapes you draw by clicking corner after corner with the Polyline tool. Double-click one, or right-click it and choose **Edit points**, and you can drag its corners. The segments between them stay straight.
That’s the limit worth knowing. Slides’ point editor has no model for Bézier curves, the smooth segments with handles that most icons and logos are drawn with. In our tests (https://svgslid.es/docs/edit-points-and-polylines), a curved outline handed to Slides as a polyline drew correctly until the first point was dragged, and then Slides redrew every curve as straight lines. So circles, rounded shapes, and everything from the Shape menu have no Edit points at all.
The Curve tool draws smooth lines, but through the points you click, with no handles to adjust afterwards. For curves you can shape point by point, you need an editor that adds them; ours is Edit Shape (https://svgslid.es/guides/edit-points-google-slides).

## Masks, to preset shapes

Slides has masked images to shapes since March 2014 (https://workspaceupdates.googleblog.com/2014/03/edit-images-right-in-google-slides-and.html). Select an image, click the arrow next to **Crop**, and pick a shape. The shapes come from Slides’ own menus of shapes, arrows, callouts and equation signs, and the coloured handles (https://support.google.com/docs/answer/4600160) adjust them afterwards.
What you can’t do is mask an image with a shape you drew yourself, or with a logo. For that, see cropping an image to any shape (https://svgslid.es/guides/mask-image-custom-shape-google-slides).

## Colour, with an eyedropper

The colour menus changed in February 2023 (https://workspaceupdates.googleblog.com/2023/02/release-notes-02-03-2023.html), when Google added an eyedropper and RGBA values to Slides, Docs, Sheets and Drawings. Under **Custom** in any colour menu, you can pick a colour with the eyedropper, or type it as hex or RGBA. The fourth RGBA value, alpha, is how Slides sets transparency on a fill.
The same menus have a Gradient tab, with presets and a custom builder. One limit applies to every gradient: Slides keeps one opacity for the whole fill, not one per colour stop.

## Arranging, without a panel

The **Arrange** menu covers the layout basics. **Order** moves an object in front of or behind others, **Group** locks objects together, **Align** lines up the edges of a selection, and **Distribute** evens out the space between three or more objects. Guides come from **View › Guides**, and **View › Snap to › Grid** turns on grid snapping. **Paint format** copies formatting from one object to another, and since November 2018 (https://workspaceupdates.googleblog.com/2018/11/copy-formatting-to-multiple-objects-in-Slides.html) it can paint several objects in a row.
What Slides doesn’t have is a *layers panel*, a list of every object on the slide that you can reorder, rename and hide. On a busy slide, the only way to reach a shape under another is to move the top one or send it backward. That’s the gap our Layers panel (https://svgslid.es/guides/layers-panel-google-slides) fills.

## What Slides still can’t do

Four gaps come up again and again, and none has a built-in workaround:

- Merging shapes. There’s no union, subtract or intersect, so a crescent or a cut-out has to be drawn by hand or built elsewhere. See combining shapes (https://svgslid.es/guides/combine-shapes-google-slides).
- Importing SVG. There’s no SVG import, so vector artwork arrives as a picture. See every route for an SVG (https://svgslid.es/blog/insert-svg-google-slides-every-method).
- Turning text into shapes. Words can’t be outlined to use as a mask or reshaped letter by letter. See outlining text (https://svgslid.es/guides/outline-text-google-slides).
- Rounding any corner. A rounded rectangle has a handle for its radius, but a polyline or a custom shape has none. See rounding corners (https://svgslid.es/guides/round-corners-google-slides).

Each of those needs an extension, or another app before the artwork reaches the deck. Our vector editor (https://svgslid.es/vector-editor) covers all four, inside Slides.

## Why answers disagree

Most wrong answers about Slides aren’t careless. They’re old. The eyedropper arrived in February 2023 and letter spacing (https://svgslid.es/blog/letter-spacing-google-slides) in autumn 2026, so an answer written before those dates is accurate about a Slides that no longer exists. Others generalise from one shape: Edit points really is missing on a circle, so “Slides can’t edit points” is true of the first shape most people try.
So when an answer about Slides matters, check its date, and check it against the product. A dated list like this one will go stale too, which is why its sources are listed at the end.

## What we have tested

The Edit points behaviour comes from our own tests, run while building our editor and written up in our documentation (https://svgslid.es/docs/edit-points-and-polylines), last reviewed on November 24, 2026. The other rows come from Google’s help pages and announcements, linked below. We checked those sources on December 10, 2026, but we didn’t re-test every menu in the Slides editor for this post.

## Rules of thumb

Most confusion about Slides comes from treating one kind of shape as all of them:

- **Draw straight-edged shapes as polylines.** They’re the only ones Slides’ Edit points can change.
- **Mask from the Crop arrow.** Any preset shape works without an add-on.
- **Date-check every answer about Slides.** The product changes faster than the tutorials.

## Questions

### Does Google Slides have edit points?

Yes, for polylines: shapes drawn corner by corner with the Polyline tool. Double-click one, or right-click it and choose Edit points. Curved shapes and the shapes in Slides’ Shape menu have no Edit points.

### Does Google Slides have layers?

No. There’s no layers panel. Arrange › Order moves the selected object forward or back. A layers panel needs an extension, such as SVG to Slides, where Option+1 (Alt+1 on Windows) opens one.

### Can you merge shapes in Google Slides?

Not with a built-in command. Slides has no union, subtract or intersect. Build the shape in PowerPoint or a design tool and bring it in, or use an extension that adds the commands inside Slides.

### Does Google Slides have an eyedropper?

Yes, since February 2023. Open any colour menu and choose Custom to pick a colour with the eyedropper, or type hex or RGBA values.

### Can I crop an image to a shape in Google Slides?

Yes. Select the image, click the arrow next to Crop, and pick a shape. The shapes come from Slides’ own menus; a shape you drew can’t be used as a mask without an extension.
We make SVG to Slides, which is named in this post. Google Slides, Google Drawings, Google Drive, Google Workspace and Gemini are trademarks of Google LLC. PowerPoint and Microsoft 365 are trademarks of the Microsoft group of companies.
