# Product screenshots go stale. Native UI mockups don't.

*Nov 10, 2026 · svgslid.es blog*

Every release breaks the screenshots in your decks. Simplified product UI built from native shapes and live text, and kept in one library deck, turns a renamed button into a find and replace.

## TL;DR
- Screenshots go stale every release, blur in print, and can’t be searched, recoloured or translated.
- A simplified UI mockup shows the one thing the slide is about, in your brand colours, at any size.
- Build components in Figma, export SVG, and drop them into Slides with SVG to Slides. Shapes land native, and labels go in as Slides text boxes.
- Keep every component in one library deck with a searchable label, so anyone can copy the current version.

A product screenshot is a picture of one build of your product, on one screen, at one size. It starts going stale the day it’s taken.

## Why screenshots rot

Consider what happens to a screenshot over a few months. The next release renames a button, and now it’s wrong. Printed on a one-pager, it’s soft. Dropped into a German deck, the UI is still in English. And when it finally needs replacing, nobody can find the twelve decks that use it.

[Figure: Left: a screenshot. Right: the same screen as native shapes and text.]

A simplified mockup fixes most of that. It shows only what the slide is about, built from shapes and live text, so it scales cleanly, takes your colours and translates like any text box, and a find and replace updates every label.

## Simplify first

The word that matters there is “simplified”. A mockup is a diagram of the product, not a copy of it, so for each slide, decide the one thing the viewer should see, and draw only that.
Keep the layout, the element being talked about, and the labels that explain it. Drop the real data, the menus nobody looks at, avatars, timestamps and scroll bars. Grey everything except the element the slide is about, and colour that one. As a rough guide, aim for eight to twenty elements per mockup. Beyond that, it’s turning back into a screenshot.

## Build in Figma, bring in as SVG

The components themselves are built once, in a design tool, and converted:

- Draw the components in Figma: button, input, toggle, card, nav bar, table row. Use flat fills and strokes, with no shadows, blurs or gradients.
- Keep text out of the SVG, or delete it after export. Labels go in as Slides text boxes so they stay editable.
- Export each component as SVG. Figma’s export settings (https://help.figma.com/hc/en-us/articles/13402894554519) cover the options.
- Drop it into Slides with SVG to Slides: drag the file onto your Slides tab, click where it goes, and press Cmd/Ctrl+V. Every path becomes a native shape. Step by step: how to insert an SVG into Google Slides (https://svgslid.es/guides/insert-svg-into-google-slides).
- Add the labels as text boxes in your type styles, on top of the shapes, and group them.

The reason for keeping everything flat is what converts. SVG to Slides converts paths, shapes, fills and strokes. Filters, clip paths, patterns and gradient transforms don’t, as what Google Slides supports from SVG (https://svgslid.es/guides/does-google-slides-support-svg) explains in detail.

## One library deck

Mockups only stay current if there’s one place to copy them from. Put every component on its own slide in a single deck, the UI library, and under each one add a small text label in white or light grey with its name, like `ui:button-primary`. Nobody sees the label in use, but **Ctrl+F** finds it.

[Figure: The UI library. Each slide holds one component and a searchable label. Mockup.]

The library works because of two habits. When the product changes, update the component in the library and note the date on its slide. And when you need a component, copy it from the library, never from an old deck. The same deck can hold your icons too. Convert an open-licence set once, one icon per slide, each with its label, and you’ve answered “where do I get icons for Google Slides (https://svgslid.es/guides/svg-logos-icons-google-slides)?” for the whole team.

## A renamed button

[Figure: One rename, every mockup in the deck. Mockup.]

This is where native mockups pay for themselves. Labels are live text, so **Edit › Find and replace** updates every mockup in a deck at once. Colours are fills, so a rebrand is a recolour: change the colour of any shape or icon in Google Slides (https://svgslid.es/guides/recolor-svg-in-google-slides) with the fill picker, or, to swap one brand colour for another in every mockup at once, replace a colour throughout the deck (https://svgslid.es/guides/replace-color-google-slides). And because a mockup is native shapes, the same one works in Docs and Drawings.
That covers three of the four problems: a rename is a find and replace, the shapes stay sharp in print, and the labels translate like any text box. Finding every deck that uses a component is still manual. Tag mockups in their alt text, as in part 1 (https://svgslid.es/blog/google-slides-collateral-messaging-sheet-gemini), and a script can find and replace them.
None of this is a new idea. Logo designers build marks as vectors so one file works at every size, and if you want to see that discipline up close, Will Paterson’s logo design channel (https://www.youtube.com/@WillPaterson) walks through it. Product visuals deserve the same treatment: one source, every size, no blur. That’s the SVG vs PNG (https://svgslid.es/guides/svg-vs-png-google-slides) argument in practice.

## Where this fits

This is the visual side of the collateral system in part 1 (https://svgslid.es/blog/google-slides-collateral-messaging-sheet-gemini) and part 2 (https://svgslid.es/blog/messaging-workshop-brand-style-sheet-google-sheets): copy comes from the messaging sheet, and visuals come from the library. Charts follow the same rule, so draw them as native shapes (https://svgslid.es/blog/on-brand-charts-google-slides). And after any Gemini restyle, diff the deck (https://svgslid.es/blog/audit-gemini-whole-deck-edits-google-slides) to check the mockups weren’t touched.

## What we have tested

We converted a 16-element UI mockup SVG to 12 native shapes and 2 text boxes with the SVG to Slides converter and our placement script, and the shapes recolour with the fill picker. One note: the Chrome extension doesn’t convert SVG text, so add labels as text boxes, as above.

## Rules of thumb

A mockup stays current when it’s simple, native and copied from one place:

- **Draw the one thing the slide is about.** Grey the rest.
- **Keep labels as text boxes.** They rename, recolour and translate.
- **Copy from the library, never from an old deck.**

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
