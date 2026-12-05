# Your AI agent can edit Slides now. Here's what it can draw.

*Dec 1, 2026 · svgslid.es blog*

Workspace MCP servers are generally available, Slides included. An agent gets the Slides API's building blocks: preset shapes, lines, text, tables, images from a URL. No request draws a custom vector path.

## TL;DR
- November 24: Workspace MCP servers and the Workspace CLI are generally available, for Gmail, Drive, Docs, Sheets, Slides, Calendar, Chat and Tasks.
- The Slides server has four tools. update_presentation takes Slides API batchUpdate requests: preset shapes, lines, tables, text, images from a public URL, linked Sheets charts.
- No request draws an arbitrary vector path. Icons, logos and custom diagrams come in as images, or not at all. That’s the job SVG to Slides does.
- From February 1, 2027, Google requires AI agents to use the MCP servers or the CLI instead of calling Workspace REST APIs directly.

The pitch for AI agents in Slides is a finished deck from one prompt. What an agent can actually put on a slide is decided by a list of request types, and the list is shorter than the pitch.

## What became generally available

On November 24, Google made Workspace MCP servers and the Workspace CLI generally available (https://workspaceupdates.googleblog.com/2026/11/mcp-servers-cli-standardized-usage-tiers-now-available.html). The MCP servers are Google-hosted and let cloud and web-based AI agents call ready-made tools in Gmail, Drive, Docs, Sheets, Slides, Calendar, Chat and Tasks. The CLI does the same for agents that run in a terminal.
Admins get controls under Security › API Controls: which agents can connect, which actions need a person to confirm, and audit logs of what agents did.

## The Slides toolset

The Slides MCP server (https://developers.google.com/workspace/slides/api/guides/configure-mcp-server) has four tools: `read_presentation`, `read_slide_page`, `read_slide_page_thumbnail` and `update_presentation`. The last one does the drawing. The schema an agent receives describes it as updating a presentation with a set of batchUpdate requests, the same requests the Slides API (https://developers.google.com/workspace/slides/api/reference/rest/v1/presentations/request) takes. Here is one:

    { "createShape": {
        "shapeType": "ROUND_RECTANGLE",
        "elementProperties": {
          "pageObjectId": "slide_4",
          "size": { "width": { "magnitude": 180, "unit": "PT" }, "height": { "magnitude": 70, "unit": "PT" } },
          "transform": { "scaleX": 1, "scaleY": 1, "translateX": 40, "translateY": 140, "unit": "PT" } } } }

The request list includes `createShape`, `createLine`, `createTable`, `insertText`, `createImage`, `createSheetsChart`, `updateShapeProperties`, `replaceAllText` and `duplicateObject`, among others.

## What an agent can draw, and what it can't

[Figure: Preset shapes on the left. Paths on the right. Mockup.]

| An agent can | No request for |

| Preset shapes: rectangles, rounded rectangles, ellipses and the rest of the shape list | A custom path: an icon, a logo, a hand-drawn curve |

| Lines: straight, bent or curved, with arrowheads | Gradient fills: shape fills take a solid colour |

| Text, bullets, tables, solid fills and outlines | Combining or cutting shapes |

| Images, fetched from a public URL | Converting an image into shapes |

| Linked Sheets charts |  |

So an agent can lay out a flow, fill a table, write the copy and build a bar chart from rectangles (https://svgslid.es/blog/on-brand-charts-google-slides). It can’t put your logo on the slide as a shape, or redraw a product icon. It can place either as a picture, from a public URL.

## Split the work

Give the agent structure and words. Give vectors to a tool that converts them.

    On slide 4, build a three-step flow: three rounded rectangles left to right, joined by straight lines with arrowheads. Labels from the Messages tab, keys step_1 to step_3. Leave the top-right 120 x 120 pt empty.

Then drop the logo or icon into the empty space with SVG to Slides. It lands as native shapes you can recolour, like the UI mockups (https://svgslid.es/blog/native-ui-mockups-google-slides) built the same way. See how to insert an SVG into Google Slides (https://svgslid.es/guides/insert-svg-into-google-slides).

## Before you point an agent at real decks

- **Prompt injection.** Google’s Slides MCP guide warns that a presentation from an untrusted source can hide instructions that make an agent change, leak or delete data. Don’t connect an agent to decks you didn’t write.
- **Review every action.** Admins can require confirmation for sensitive ones.
- **Work on a copy, then diff.** The snapshot script from auditing Gemini’s whole-deck edits (https://svgslid.es/blog/audit-gemini-whole-deck-edits-google-slides) works the same on an agent’s changes.

## The February 1 deadline

Google’s post says AI agents “or similar access tools” must use the MCP servers or the CLI instead of calling Workspace REST APIs directly, with technical enforcement from February 1, 2027. It describes REST APIs as built for deterministic app calls. It doesn’t mention Apps Script. Scripts like the ones in Apps Script for GTM, part 2 (https://svgslid.es/blog/apps-script-for-gtm-part-2) aren’t agents, but read the new Workspace AI Tools Addendum if a model is making the calls.

## What we have tested

- **Checked:** the `update_presentation` schema as an MCP client receives it, from an agent session connected to Google Slides.
- **Not yet run by us:** a drawing session through the MCP server.

## Rules of thumb

- **Give agents structure and words.** Layout, text, tables and preset shapes.
- **Bring vectors in as shapes.** Icons and logos through SVG to Slides, not as pictures.
- **Work on a copy, then diff.** Before an agent touches a deck someone will present.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
