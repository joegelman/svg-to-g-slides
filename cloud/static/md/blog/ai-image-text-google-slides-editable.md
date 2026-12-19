# AI images spell correctly now. They're still pictures.

*Nov 23, 2026 · svgslid.es blog*

Google Pics moved to Nano Banana 2.1, with cleaner text in generated and edited images. That's good news for the scene behind your slide, and a trap for the words on it. Keep headlines, numbers and logos out of the picture.

## TL;DR
- If anyone might ask you to change it, it doesn’t belong in the image.
- On November 16, Google Pics moved to Nano Banana 2.1: more detail, edits that stay closer to the original, and cleaner, more accurate text in new and edited images. That applies in the Pics app and when you edit images with Pics inside Docs and Slides.
- Readable text in an image is still part of the image, so find and replace, translation, a font change and a rebrand all miss it.
- Generate the scene without words, then put the headline, numbers and logo on top as text boxes and shapes.

For two years the advice was simple: don’t put text in AI images, because the model will misspell it. That advice was right for the wrong reason, and the reason just went away.

## What changed

On November 16, Google upgraded Google Pics to Nano Banana 2.1 (https://workspaceupdates.googleblog.com/2026/11/google-pics-upgrades-to-nano-banana-21-for-higher-quality-image-generation-and-editing.html). Its post lists four changes: more detailed images with more natural light, edits that stay closer to the original with fewer unrequested changes to backgrounds or brand elements, cleaner and more accurate typography in new images and when editing text inside existing ones, and speed comparable to the previous model.
The upgrade also applies when you edit images with Pics inside Google Docs or Google Slides, and there’s no setting to turn on. In other words, the image tool already inside your deck now writes legible words.
*Update, Dec 2026:* on December 8, Pics moved again, to Nano Banana 3, which adds layer editing, one-click object removal and one-click background removal. What that means on a slide, and why a logo still shouldn’t be cut out of a picture, is in how to remove an image background in Google Slides (https://svgslid.es/blog/remove-image-background-google-slides).

## The real problem

While AI images misspelled words, nobody was tempted to put a headline inside one. Now the text comes out clean, and it’s tempting to generate the whole slide as a single picture: background, headline, stat and logo together. It looks finished. It isn’t editable, and that matters more than the spelling ever did.

[Figure: Left: the headline is pixels. Right: the headline is text. Mockup.]

Consider what happens to text once it’s part of an image. **Edit › Find and replace** can’t see it, so a renamed product survives in every deck that used the picture. It can’t be translated with the rest of the slide, which breaks localizing a one-pager (https://svgslid.es/blog/localize-one-pager-google-slides). It ignores your type system, because a font change across the deck only reaches text boxes. It gets soft at size, because an image has a fixed resolution, and the SVG vs PNG comparison (https://svgslid.es/guides/svg-vs-png-google-slides) shows what that costs in print. And a screen reader can’t read it unless someone writes alt text, and keeps that alt text current.
Pics can now edit text inside an image more accurately, which helps when one picture needs one fix. But each fix is still a new picture, made by hand, and that doesn’t scale to a deck, let alone a library of them.

## What goes where

None of this means AI images don’t belong in decks. It means the image should carry the things nobody will ask you to change, and the slide should carry the rest:
| In the generated image | On the slide, as text boxes and shapes |

| Scenes, settings, textures | Headlines and body copy |

| Illustrations without words | Numbers, stats, prices |

| Backgrounds with room for text | Logos and icons |

| Mood | Charts, UI, calls to action |

The right-hand column already has a home. Logos and icons go in as vectors with SVG to Slides, as in how to add a logo as an editable shape (https://svgslid.es/guides/svg-logos-icons-google-slides). Charts go in as native shapes (https://svgslid.es/blog/on-brand-charts-google-slides), and product screens as native UI mockups (https://svgslid.es/blog/native-ui-mockups-google-slides).

## Generating for the layout

The trick is to generate the image for the slide it will sit on, with the space for text decided in advance:

- Decide where the text goes before you generate. Top left, say, over two thirds of the width.
- Prompt for the scene and the empty space: “No text, letters, numbers or logos. Keep the top left third plain and dark.”
- Place the image and send it to the back.
- Add the headline as a text box in your type styles. Add the logo with SVG to Slides.
- Check contrast in Present mode, from across the room.

## What we have tested

We haven’t tried Nano Banana 2.1 in Pics yet. The claims about it come from Google’s announcement. That find and replace and font changes act on text and not on images is standard Slides behavior. Per Google, the upgrade is available on Business and Enterprise Standard and Plus, Google AI Plus, Pro and Ultra, Google AI Pro for Education and AI Expanded Access.

## Rules of thumb

Better text in AI images is a reason to use them more, for the right layer of the slide:

- **Generate the scene without words.** Ask for empty space where the text will go.
- **Put words, numbers and logos on top.** As text boxes and shapes.
- **Fix single images with Pics, not systems.** Every edit is a new picture.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
