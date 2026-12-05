# AI images spell correctly now. They're still pictures.

*Nov 23, 2026 · svgslid.es blog*

Google Pics moved to Nano Banana 2.1, with cleaner text in generated and edited images. Use it for the scene. Keep headlines, numbers and logos out of the picture.

## TL;DR
- If anyone might ask you to change it, it doesn’t belong in the image.
- On November 16, Google Pics moved to Nano Banana 2.1: more detail, edits that stay closer to the original, and cleaner, more accurate text in new and edited images.
- It applies in the Pics app and when you edit images with Pics inside Docs and Slides.
- Readable text in an image is still part of the image. Find and replace, translation, a font change and a rebrand all miss it.
- Generate the scene without words. Put the headline, numbers and logo on top as text boxes and shapes.

For two years the advice was simple: don’t put text in AI images, because the model will misspell it. That advice was right for the wrong reason, and the reason just went away.

## What changed

Google upgraded Google Pics to Nano Banana 2.1 (https://workspaceupdates.googleblog.com/2026/11/google-pics-upgrades-to-nano-banana-21-for-higher-quality-image-generation-and-editing.html) on November 16. Google lists four changes: more detailed images with more natural light, edits that stay closer to the original with fewer unrequested changes to backgrounds or brand elements, cleaner and more accurate typography in new images and when editing text inside existing ones, and speed comparable to the previous model.
The upgrade also applies when you edit images with Pics inside Google Docs or Google Slides. There’s no setting to turn on.

## Spelling was never the real problem

While AI images misspelled words, nobody put a headline inside one. Now the text comes out clean, and it’s tempting to generate the whole slide as a picture: background, headline, stat, logo. It looks finished. It isn’t editable.

[Figure: Left: the headline is pixels. Right: the headline is text. Mockup.]

Text inside an image:

- **Can’t be found.** Edit › Find and replace skips it, so a renamed product survives in every image deck.
- **Can’t be translated** like the rest of the slide. See localizing a one-pager (https://svgslid.es/blog/localize-one-pager-google-slides).
- **Ignores your type system.** A font change across the deck changes text boxes only.
- **Gets soft at size.** An image has a fixed resolution. The SVG vs PNG comparison (https://svgslid.es/guides/svg-vs-png-google-slides) shows what that costs in print.
- **Can’t be read by a screen reader** unless someone writes alt text, and keeps it current.

Pics can now edit text inside an image more accurately. That helps fix one picture. It still means a new picture for every change, made by hand.

## The split

| In the generated image | On the slide, as text boxes and shapes |

| Scenes, settings, textures | Headlines and body copy |

| Illustrations without words | Numbers, stats, prices |

| Backgrounds with room for text | Logos and icons |

| Mood | Charts, UI, calls to action |

The rule: if anyone might ask you to change it, it doesn’t go in the image.
The right-hand column has a home already. Logos and icons go in as vectors with SVG to Slides: see how to add a logo as an editable shape (https://svgslid.es/guides/svg-logos-icons-google-slides). Charts go in as native shapes (https://svgslid.es/blog/on-brand-charts-google-slides). Product screens go in as native UI mockups (https://svgslid.es/blog/native-ui-mockups-google-slides).

## Generate for the layout

- Decide where the text goes before you generate. Top left, say, over two thirds of the width.
- Prompt for the scene and the empty space: “No text, letters, numbers or logos. Keep the top left third plain and dark.”
- Place the image and send it to the back.
- Add the headline as a text box in your type styles. Add the logo with SVG to Slides.
- Check contrast in Present mode, from across the room.

## What we have tested

- **Not yet tried by us:** Nano Banana 2.1 in Pics. The claims about it come from Google’s announcement.
- Find and replace and font changes acting on text, not images, is standard Slides behaviour.

Availability, per Google: Business and Enterprise Standard and Plus, Google AI Plus, Pro and Ultra, Google AI Pro for Education and AI Expanded Access.

## Rules of thumb

- **Generate the scene without words.** Ask for empty space where the text will go.
- **Put words, numbers and logos on top.** As text boxes and shapes.
- **Fix single images with Pics, not systems.** Every edit is a new picture.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
