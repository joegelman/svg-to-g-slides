# A cut-out is still a picture

*Dec 15, 2026 · svgslid.es blog*

Google Slides removes an image’s background in one click, and Google Pics, now on Nano Banana 3, can pull objects into layers. Both leave you with a picture on a transparent background. For a product photo that’s what you want. For a logo or an icon it isn’t.

## TL;DR
- In Google Slides, select the image and choose Edit image › Remove background, or right-click it. The command needs an eligible Gemini plan and a computer.
- On December 8, Google Pics moved to Nano Banana 3, which adds layer editing, one-click object removal and background removal. Google says most editing features also work inside Slides.
- Without a Gemini plan, cut the image out in another tool and insert the PNG. Slides keeps its transparency.
- Every route gives you a picture. A logo or an icon should be a vector converted into shapes, which has no background to remove.

The product shot arrives on a white background, and the slide is dark navy. Placed as it is, the photo sits in a white box that looks like a mistake. So you want the background gone, and in Google Slides that now takes one click, if your plan includes it.
On December 8, Google upgraded Google Pics to Nano Banana 3 (https://workspaceupdates.googleblog.com/2026/12/google-pics-upgrades-to-nano-banana-3-with-layer-editing-one-click-image-tools-and-visual-inspiration.html). Pics is Workspace’s image editor, and it opens inside Slides when you edit an image. The upgrade adds *editing with layers*, which turns objects in a picture into layers you can move, resize, rotate and crop before they’re blended back into the scene. It also adds one-click removal or replacement of objects, and one-click background removal that isolates the subject on a transparent background.

## Four routes

There are three ways to cut a picture out in Slides, and a fourth that applies when the picture shouldn’t be a picture at all:

| Route | Where | What you need | What you get |
|---|---|---|---|
| **Remove background** | Select the image, then **Edit image › Remove background**, or right-click it | An eligible Gemini plan, on a computer | The same picture, background gone |
| Google Pics inside Slides | Select the image, click **Edit image**, edit in Pics, then **Replace image** | A plan that includes Pics | An edited picture: background, objects, layers |
| An outside remover | Cut the image out elsewhere, then insert the PNG | Any Slides account | A PNG with a transparent background |
| A vector file | Convert the SVG into shapes | The logo or icon as an SVG | Native shapes, with no background at all |

The first route is the quickest. Google’s help page for removing image backgrounds (https://support.google.com/docs/answer/14665097) puts it under **Edit image** on a selected image, and it works the same way in Google Drawings and Google Vids. It needs an eligible Google Workspace or Google AI subscription. If the command doesn’t appear, that’s the likely reason, not a fault in the image.
Pics goes further. According to Google’s help page on editing Slides images with Google Pics (https://support.google.com/docs/answer/17499039), clicking **Edit image** opens Pics within Slides. You can minimize it and keep working on the slide while an image is generated, and **Replace image** puts the result back on the slide.

## What Nano Banana 3 changes, and where

Google’s post says the full set of new features is in the Pics app and its Drive integration, and that most editing features also work in the Slides and Docs integrations. It doesn’t say which ones, so expect to find a feature in Pics before you find it in Slides.
Three more limits come from the same post. The new features are in English for now, with more languages promised. Rollout began on December 8 for Rapid Release domains and on December 15 for Scheduled Release domains, with features visible within 1 to 3 days. And the upgrade is limited to Business Standard and Plus, Enterprise Standard and Plus, Google AI Pro and Ultra, Google AI Pro for Education and AI Expanded Access.
Layers matter most for composite images. Say you have a photo of a laptop on a desk and want the laptop moved left to make room for a headline. Before, that meant a new image or a prompt and some luck. With layers, you move the laptop as its own object and Pics blends it back with shadows and lighting that match.

## Why a cut-out is still a picture

Whichever route you take, the result is still a picture. It’s made of pixels, so it blurs when you enlarge it past its size, and you can’t recolor one part of it. That’s fine for photos of people and products, which are pictures anyway.
It’s the wrong tool for a logo, an icon or a diagram on a white background. Removing the background leaves the logo as pixels, with whatever edge the model drew around it, and no way to turn it white for a dark slide. The better fix is upstream: get the logo as an SVG and convert it into Slides’ native shapes, which have no background to remove. Our guide to logos and icons in Google Slides (https://svgslid.es/guides/svg-logos-icons-google-slides) covers where to find the file, and every way to insert an SVG (https://svgslid.es/blog/insert-svg-google-slides-every-method) compares the conversion routes.
The same split applies to words. Pics can now render clean text in an image, but a headline in a picture can’t be edited, found or translated. See why AI image text still isn’t editable (https://svgslid.es/blog/ai-image-text-google-slides-editable).

## Keep the original

One detail is easy to miss. Google’s help for the experimental version of the feature says an image whose background was removed can’t be restored with Reset image (https://support.google.com/docs/answer/14205477). Undo or version history brings the original back. If you might want the background again, duplicate the image or the slide before you remove it.

## What we have tested

We haven’t tried Nano Banana 3 or Remove background for this post. The steps and limits come from Google’s announcement and help pages. That an SVG converted into shapes has no background is how SVG to Slides works: each path becomes a shape, and the empty space around it stays empty.

## Rules of thumb

Cut-outs go well when you decide first whether the thing should be a picture at all:

- **Cut out photos, not logos.** A logo should arrive as a vector.
- **Duplicate before you remove.** Reset image won’t bring the background back.
- **Check the edge at full size.** A cut-out that looks clean in a thumbnail can show a halo on a projector.

## Questions

### How do I remove the background from an image in Google Slides?

Select the image, then click Edit image and choose Remove background. You can also right-click the image. The command needs an eligible Gemini plan in Google Workspace or a Google AI subscription, on a computer.

### Why don't I see Remove background in Google Slides?

Usually because your plan doesn't include it, or because you're on a phone or tablet. On a free account, remove the background in another tool, save a PNG with transparency and insert that instead.

### Can Google Pics remove backgrounds inside Google Slides?

Yes. Click an image and choose Edit image to open Pics inside Slides, edit it, then click Replace image. Pics on Nano Banana 3 adds one-click background removal and layer editing, and Google says most of its editing features work inside Slides.

### Should I remove the background from a logo in Google Slides?

Better not. Removing the background leaves the logo as a picture that blurs when enlarged and can't be recolored. Get the logo as an SVG and convert it into native shapes, which have no background at all.
We make SVG to Slides, which is named in this post. Google Slides, Google Drive, Google Sites, Google Docs, Google Vids, Google Pics, Google Workspace and Gemini are trademarks of Google LLC.
