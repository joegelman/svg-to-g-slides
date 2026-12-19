# Your AI agent can edit Slides now. Here's what it can draw.

*Dec 1, 2026 · svgslid.es blog*

Workspace MCP servers are now generally available, Slides included. An agent connected to one gets the Slides API's building blocks: preset shapes, lines, text, tables and images from a URL. It gets no way to draw a custom vector path.

## TL;DR
- Since November 24, Workspace MCP servers and the Workspace CLI are generally available for Gmail, Drive, Docs, Sheets, Slides, Calendar, Chat and Tasks.
- The Slides server has four tools. The one that draws, update_presentation, takes Slides API batchUpdate requests: preset shapes, lines, tables, text, images from a public URL and linked Sheets charts.
- No request draws an arbitrary vector path, so icons, logos and custom diagrams arrive as images or not at all. That’s the job SVG to Slides does.
- From February 1, 2027, Google requires AI agents to use the MCP servers or the CLI instead of calling Workspace REST APIs directly.

The pitch for AI agents in Slides is a finished deck from one prompt. In practice, what an agent can put on a slide is decided by something much more mundane: a list of request types. The list is shorter than the pitch.
This post walks through that list, what it means for the visuals in a typical deck, and how to split the work between an agent and a tool that can draw what it can’t.

## What became generally available

On November 24, Google made Workspace MCP servers and the Workspace CLI generally available (https://workspaceupdates.googleblog.com/2026/11/mcp-servers-cli-standardized-usage-tiers-now-available.html). An *MCP server*, in this context, is a Google-hosted service that lets cloud and web-based AI agents call ready-made tools in Gmail, Drive, Docs, Sheets, Slides, Calendar, Chat and Tasks. The CLI does the same job for agents that run in a terminal.
Admins get controls for all of this under Security › API Controls. They decide which agents can connect and which actions need a person to confirm, and they get audit logs of what agents did.

## The Slides toolset

The Slides MCP server (https://developers.google.com/workspace/slides/api/guides/configure-mcp-server) exposes four tools: `read_presentation`, `read_slide_page`, `read_slide_page_thumbnail` and `update_presentation`. Three of them read. The fourth does all the drawing, and the schema an agent receives describes it as updating a presentation with a set of batchUpdate requests.
A *batchUpdate request* is one instruction in the format the Slides API (https://developers.google.com/workspace/slides/api/reference/rest/v1/presentations/request) already uses: create this shape, insert this text, move that object. Because the tool takes the API’s own requests, the request list is the agent’s whole drawing vocabulary. Here is one request, a rounded rectangle on slide 4:

    { "createShape": {
        "shapeType": "ROUND_RECTANGLE",
        "elementProperties": {
          "pageObjectId": "slide_4",
          "size": { "width": { "magnitude": 180, "unit": "PT" }, "height": { "magnitude": 70, "unit": "PT" } },
          "transform": { "scaleX": 1, "scaleY": 1, "translateX": 40, "translateY": 140, "unit": "PT" } } } }

The list includes `createShape`, `createLine`, `createTable`, `insertText`, `createImage`, `createSheetsChart`, `updateShapeProperties`, `replaceAllText` and `duplicateObject`, among others. Notice what `createShape` asks for: a shape type from a fixed list of presets. There’s no field for the outline of a shape you drew yourself.

## What an agent can and can’t draw

[Figure: Preset shapes on the left. Paths on the right. Mockup.]

| An agent can | No request for |

| Preset shapes: rectangles, rounded rectangles, ellipses and the rest of the shape list | A custom path: an icon, a logo, a hand-drawn curve |

| Lines: straight, bent or curved, with arrowheads | Gradient fills: shape fills take a solid color |

| Text, bullets, tables, solid fills and outlines | Combining or cutting shapes |

| Images, fetched from a public URL | Converting an image into shapes |

| Linked Sheets charts |  |

Put another way, an agent can lay out a flow, fill a table, write the copy and even build a bar chart from rectangles (https://svgslid.es/blog/on-brand-charts-google-slides). What it can’t do is put your logo on the slide as a shape, or redraw a product icon. It can place either one as a picture, fetched from a public URL, and that’s where its part ends.

## Splitting the work

The practical answer is to give the agent structure and words, and give vectors to a tool that converts them. A prompt like this one keeps the agent inside what it does well, and leaves room for the part it can’t do:

    On slide 4, build a three-step flow: three rounded rectangles left to right, joined by straight lines with arrowheads. Labels from the Messages tab, keys step_1 to step_3. Leave the top-right 120 x 120 pt empty.

Then drop the logo or icon into that empty corner with SVG to Slides. It lands as native shapes you can recolor, like the UI mockups (https://svgslid.es/blog/native-ui-mockups-google-slides) built the same way. If you haven’t done that before, see how to insert an SVG into Google Slides (https://svgslid.es/guides/insert-svg-into-google-slides).

## Before an agent touches real decks

Google’s Slides MCP guide is direct about the main risk, which is *prompt injection*: a presentation from an untrusted source can hide instructions that make an agent change, leak or delete data. The defense starts with not connecting an agent to decks you didn’t write.
Two habits cover most of the rest. Review every action the agent proposes, and know that admins can require confirmation for the sensitive ones. And work on a copy, then compare it with the original. The snapshot script from auditing Gemini’s whole-deck edits (https://svgslid.es/blog/audit-gemini-whole-deck-edits-google-slides) works the same way on an agent’s changes as it does on Gemini’s.

## The February 1 deadline

One more change in the same announcement matters to anyone building on Workspace. Google’s post says AI agents “or similar access tools” must use the MCP servers or the CLI instead of calling Workspace REST APIs directly, with technical enforcement from February 1, 2027. It describes REST APIs as built for deterministic app calls.
The post doesn’t mention Apps Script, and scripts like the ones in Apps Script for GTM, part 2 (https://svgslid.es/blog/apps-script-for-gtm-part-2) aren’t agents. If a model is making the calls, though, read the new Workspace AI Tools Addendum before that date.

## What we have tested

We checked the `update_presentation` schema as an MCP client receives it, from an agent session connected to Google Slides. We haven’t yet run a drawing session through the MCP server.
*Update, Dec 2026:* on December 18, Google added Google Tasks and Google Chat tools (https://workspaceupdates.googleblog.com/2026/12/new-workspace-mcp-and-cli-updates-and-workspace-studio-approval-controls.html) to the Workspace MCP servers and CLI. Workspace Studio now also shows a read-only log of past approvals for third-party MCP tools, and **Permissions** in Studio settings revokes a saved **Always allow** at any time. If you clicked Always allow for an agent while testing it on a deck, that’s where to take it back.

## Rules of thumb

An agent’s reach on a slide is the Slides API’s request list, and no more. Plan around it:

- **Give agents structure and words.** Layout, text, tables and preset shapes.
- **Bring vectors in as shapes.** Icons and logos through SVG to Slides, not as pictures.
- **Work on a copy, then diff.** Before an agent touches a deck someone will present.

The screens in this post are mockups, not captures of Google’s products. Google Slides, Google Sheets, Google Docs, Google Forms, Google Meet, Google Chat, Google Drive, Gemini and Google Workspace are trademarks of Google LLC.
