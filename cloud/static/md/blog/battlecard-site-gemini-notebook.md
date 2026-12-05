# A battlecard site takes one prompt. The sources take the work.

*Nov 25, 2026 · svgslid.es blog*

Gemini Notebook builds an interactive site from a notebook's sources when you type “make me a site.” The site is only as good as what you put in, so curate the sources first.

## TL;DR
- A generated site is only as good as its sources. Curate the notebook before you type the prompt.
- Since November 16, Gemini Notebook can turn a notebook’s sources into an interactive site. Type “make me a site” with a description, then open it in a new tab or share it.
- It’s on the web for users 18 and over, Workspace included. Mobile comes later.
- For product marketing, the obvious build is a battlecard. Load only checked material: confirmed matrix rows, approved messaging, current proof.
- Google’s posts don’t cover citations, sharing permissions or whether a site updates. Check all three before sales gets the link.

A battlecard used to take a week of design and a day of arguing about wording. Now the build takes one prompt, which moves all the real work to the step before it: deciding what the notebook is allowed to know.

## What it does

Google announced interactive sites in Gemini Notebook (https://blog.google/innovation-and-ai/products/gemini-notebook/interactive-sites) on November 16, and listed it for Workspace (https://workspaceupdates.googleblog.com/2026/11/transform-your-notes-and-research-into-dynamic-tools-with-Gemini-Notebook.html) on November 18. In the notebook chat, type “make me a site” and describe what you want. Google’s examples: visual explainers such as a timeline, dashboards such as quarterly sales performance, and project trackers. Then choose **Open in a new tab** to use it, or share it.
A battlecard is the same kind of thing: a few sections, a filter, short answers that sit on top of longer sources.

## The sources decide the site

The site is built from what’s in the notebook. Unchecked material goes in, unchecked claims come out, looking finished.

[Figure: Load what you’d let a rep say. Leave out the rest. Mockup.]

- **Load:** matrix rows marked OK from the competitor matrix (https://svgslid.es/blog/competitor-matrix-google-sheets-gemini-citations), approved messaging, unexpired items from the proof library (https://svgslid.es/blog/customer-proof-points-expiry-google-sheets), competitor pages you’ve checked.
- **Leave out:** raw call notes, rows nobody has checked, drafts, anything from a forum.

Export the confirmed rows as their own file rather than adding the whole matrix. The Published tab from the canvas post (https://svgslid.es/blog/share-competitor-matrix-sheets-canvas-link) is already that list.

## The prompt

    make me a site: a battlecard for sales reps competing against Acme. One section per objection in the Objections source. For each: what the rep hears, our answer in one sentence, one proof point with the customer name, and the source it came from. Use only the sources in this notebook. Where a source doesn't support an answer, say so instead of writing one.

Ask for changes in the same chat until the structure is right. Then check the words.

## Before it reaches sales

- **Every claim against the matrix.** Google’s posts don’t say whether a site cites its sources. Open each answer’s source yourself.
- **Who can open the link.** The posts don’t describe sharing permissions. Share it, then open it from an account that isn’t in the notebook, and from one outside your organization.
- **A build date on the page.** The posts don’t say whether a site changes when its sources do. Assume it doesn’t: rebuild after the matrix changes, and say when it was built.
- **One owner.** Name who rebuilds it and when.

## Site, canvas or deck

| Use | When |

| A published Sheets canvas | The data is rows in a sheet and should stay live or be republished on purpose |

| A Notebook site | The material is mixed: docs, pages, exports, notes |

| A deck | Someone is going to present it |

## What we have tested

- **Not yet tried by us:** interactive sites. Everything about the feature comes from Google’s posts, which give no usage limits.

## Rules of thumb

- **Load only what reps may say.** Confirmed rows, approved lines, current proof.
- **Check every claim before you share.** Against the matrix, not against the site.
- **Date the site and name its owner.** Rebuild it when the matrix changes.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
