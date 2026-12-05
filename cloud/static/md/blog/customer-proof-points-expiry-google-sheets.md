# Customer proof points expire. Track them.

*Sep 9, 2026 · svgslid.es blog*

Logos, quotes and case studies come with permission, and permission has an end date. A proof library in Sheets records the terms of each one and warns you before a quote goes stale.

## TL;DR
- Every customer logo and quote you use was approved by someone, for some use, until some date. Write all three down.
- Keep one row per proof point: the claim, the customer, the scope, the source of approval, the expiry, the days left and where it’s used.
- A Workspace Studio flow can check the sheet weekly and post whatever is about to expire to Chat.
- September’s new Studio steps (Move Drive file, Copy Drive file) can also move retired assets out of the way.

A customer agreed to a logo on the website two years ago. Since then their champion has left, and the logo is still on the homepage, in four decks and on a printed one-pager. Nobody knows whether the permission ever covered print.
None of that is unusual. Proof points are borrowed, and most teams treat them as if they were owned.

## Borrowed proof

The fix is to treat a logo or a quote like anything else with a licence: record the terms, and track the end date. It helps to know exactly what you’re guarding against, because borrowed proof goes wrong in three ways:

- The permission ends, and nobody notices.
- The scope was narrower than the use. It was approved for the website and printed on a one-pager.
- Nobody can list the files that carry it, so a withdrawn quote stays in some of them.

## The proof library

A *proof library*, as we use the term, is one sheet with one row per proof point, and each column answers a question you’ll eventually be asked.

[Figure: One row per proof point. Mockup.]

The row starts with the claim, in the exact words you use, like “Cut file transfer tickets by 60%.”, followed by the customer and the contact who approved it. The Scope column says what the approval covers: logo, name only, quote, case study, website, print, events. A dropdown keeps those values consistent. The Source column links to the approval itself, whether that’s an email, a signed form or a comment in a doc.
Then come the dates. Expires holds the date the permission ends, or a review date if it has none, and one year is a sensible default. Days left counts down to it:

    =IF(G2="","No date",G2-TODAY())

Colour it red under 30 days and amber under 90. The last column, Used in, lists every asset that carries the proof point, and it’s the one that makes expiry cheap to handle. When a quote ends, you already know which files to open.

## A warning before it expires

A sheet only helps if someone looks at it, so the next step is having it look at you. Workspace Studio builds flows from starters and steps, without code, and a weekly flow with two steps is enough here:

[Figure: A weekly check, built from a starter and three steps. Mockup.]

- Starter: on a schedule, every Monday morning.
- Step: ask Gemini, with the Proof sheet as its source, to list rows with fewer than 30 days left, with the claim, customer and Used in.
- Step: notify the proof owner in Chat.

On September 2, Google added four new Studio steps (https://workspaceupdates.googleblog.com/2026/09/automate-drive-gmail-and-google-chat-actions-with-new-steps-in-Workspace-Studio.html): Move Drive file, Copy Drive file, Send a Chat reply and Reply to email. Move Drive file is the useful one here. It lets the same flow move an expired logo file from your shared assets folder to a Retired folder, so nobody drops it into a new deck.
There’s one constraint to plan around. Google’s getting-started guide (https://support.google.com/workspace-studio/answer/16444479) says flows fail on files in shared drives or shared folders, and on spreadsheets that use IMPORTRANGE, so keep the sheet the flow reads private to the flow owner.

## Making every use findable

[Figure: An expired logo, caught before the next print run.]

The library tells you which files carry a proof point. The files themselves should make it easy to find. Start with logos as vectors: a customer logo pasted as a PNG goes soft in print and can’t be recoloured for a one-colour strip, so add the logo to Google Slides as an SVG (https://svgslid.es/guides/svg-logos-icons-google-slides) and recolour it (https://svgslid.es/guides/recolor-svg-in-google-slides) to match the strip.
Then tag each logo in its alt text title with the key of its row in the library, such as `proof:acme-logo`. A search, by hand or by script, will then find every use. Quotes need less: they keep their attribution exactly as approved, with name, title and company.
That closes all three gaps from the start. Days left and the weekly flow catch an ending permission. The Scope column stops a web-only quote reaching print. And Used in, together with the alt text tag, lists every file that carries it.

## What we have tested

We’ve checked the Days left formula in Sheets. We haven’t built the Studio flow above. Its starter and step names follow Google’s help pages, and your Studio may label them slightly differently.

## Rules of thumb

A proof point is only as safe as the terms you wrote down for it:

- **Record the scope.** Web, print and events are different permissions.
- **Date every proof point.** No end date means a one-year review date.
- **List every use.** When a quote ends, the Used in column says which files to open.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
