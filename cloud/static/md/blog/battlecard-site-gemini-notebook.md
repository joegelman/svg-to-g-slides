# A battlecard site takes one prompt. The sources take the work.

*Nov 25, 2026 · svgslid.es blog*

Gemini Notebook now builds an interactive site from a notebook's sources when you type “make me a site.” That makes the build the easy part. The work is in choosing what the notebook gets to know.

## TL;DR
- A generated site is only as good as its sources, so curate the notebook before you type the prompt.
- Since November 16, Gemini Notebook can turn a notebook’s sources into an interactive site. Type “make me a site” with a description, then open it in a new tab or share it.
- It’s on the web for users 18 and over, Workspace included. Mobile comes later.
- For product marketing, the obvious build is a battlecard made only from checked material: confirmed matrix rows, approved messaging and current proof.
- Google’s posts don’t cover citations, sharing permissions or whether a site updates, so check all three before sales gets the link.

A battlecard used to take a week of design and a day of arguing about wording. Gemini Notebook can now build one from a single prompt.
That sounds like the work disappeared. It didn’t. It moved. When the build takes one prompt, everything that matters happens in the step before it: deciding what the notebook is allowed to know.

## What it does

Google announced interactive sites in Gemini Notebook (https://blog.google/innovation-and-ai/products/gemini-notebook/interactive-sites) on November 16, and listed the feature for Workspace (https://workspaceupdates.googleblog.com/2026/11/transform-your-notes-and-research-into-dynamic-tools-with-Gemini-Notebook.html) on November 18. You type “make me a site” in the notebook chat and describe what you want, and Gemini builds it from the notebook’s sources. Google’s examples are visual explainers such as a timeline, dashboards such as quarterly sales performance, and project trackers. When it’s done, choose **Open in a new tab** to use it, or share it.
A battlecard is the same kind of object: a few sections, a filter, and short answers that sit on top of longer sources. That’s why it’s the obvious first build for a product marketer.

## The sources decide the site

Here’s the catch. The site is built from whatever is in the notebook, and it all comes out looking equally finished. Unchecked material goes in, and unchecked claims come out.

[Figure: Load what you’d let a rep say. Leave out the rest. Mockup.]

So curate first. Load the matrix rows marked OK from the competitor matrix (https://svgslid.es/blog/competitor-matrix-google-sheets-gemini-citations), approved messaging, unexpired items from the proof library (https://svgslid.es/blog/customer-proof-points-expiry-google-sheets), and competitor pages you’ve checked yourself. Leave out raw call notes, rows nobody has checked, drafts, and anything from a forum.
It also helps to export the confirmed rows as their own file rather than adding the whole matrix, so the notebook never sees the unchecked ones. If you followed the canvas post, its Published tab (https://svgslid.es/blog/share-competitor-matrix-sheets-canvas-link) is already that list.

## The prompt

The prompt does two jobs. It describes the structure, and it tells Gemini what to do when the sources run out, which is the part most prompts leave unsaid:

    make me a site: a battlecard for sales reps competing against Acme. One section per objection in the Objections source. For each: what the rep hears, our answer in one sentence, one proof point with the customer name, and the source it came from. Use only the sources in this notebook. Where a source doesn't support an answer, say so instead of writing one.

Ask for changes in the same chat until the structure is right. Only then check the words, line by line.

## Before it reaches sales

Google’s posts leave three questions open, and each one needs an answer before a rep opens the link.
The first is citations. The posts don’t say whether a site cites its sources, so check every claim against the matrix yourself, opening each answer’s source as you go.
The second is access. The posts don’t describe sharing permissions either. Share the site, then open it from an account that isn’t in the notebook, and again from one outside your organization, and see what each of them gets.
The third is freshness. Nothing in the posts says whether a site changes when its sources do, so assume it doesn’t. Rebuild it after the matrix changes, put the build date on the page, and name one person who owns the rebuild and decides when it happens.

## Site, canvas or deck

A Notebook site isn’t the only way to share this material, and it isn’t always the best one. The deciding question is what shape the material is in:
| Use | When |

| A published Sheets canvas | The data is rows in a sheet and should stay live or be republished on purpose |

| A Notebook site | The material is mixed: docs, pages, exports, notes |

| A deck | Someone is going to present it |

## What we have tested

We haven’t tried interactive sites yet. Everything about the feature here comes from Google’s posts, which give no usage limits.

## Rules of thumb

The prompt is the easy part. The rules are about what comes before and after it:

- **Load only what reps may say.** Confirmed rows, approved lines, current proof.
- **Check every claim before you share.** Against the matrix, not against the site.
- **Date the site and name its owner.** Rebuild it when the matrix changes.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
