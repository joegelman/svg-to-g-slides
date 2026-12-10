# Can a Chrome extension edit Google Slides? Yes, though not the way an add-on does.

*Dec 10, 2026 · svgslid.es blog*

There are two ways to add tools to Google Slides, and they reach the deck by different routes. That difference decides what each can draw, what it asks permission for, and why AI answers sometimes get it wrong.

## TL;DR
- Yes. A Chrome extension runs inside the Slides page in your browser and can act there, including putting shapes on a slide.
- An Editor add-on is an Apps Script project that opens a dialog or sidebar and edits the file through the Slides service, with your Google account’s permission.
- Through that service an add-on can create preset shapes, text, tables and PNG, JPEG or GIF images, but not a custom vector outline.
- An extension needs no Google account permission, but it depends on how the Slides page works, which Google can change.

On December 7, 2026, we asked Gemini which Chrome extension is best for editing vector shapes and SVG icons in Google Slides. It answered that Chrome extensions can’t edit Slides, and recommended CloudConvert, Icons8, Flaticon and draw.io instead. Several extensions do exactly that job, ours among them, so the answer was wrong. But it’s an understandable mistake, because there are two ways to add tools to Slides, and they work very differently.

## Two ways in

An *Editor add-on* is Google’s own way to extend Docs, Sheets, Slides and Forms (https://developers.google.com/workspace/add-ons/concepts/types). It’s an Apps Script project (https://developers.google.com/workspace/add-ons/how-tos/building-editor-addons), published to the Google Workspace Marketplace, and its interface is a dialog or a sidebar that Slides opens for it. A *Chrome extension* is a small program installed in your browser from the Chrome Web Store. Its code runs in your browser, in the page you have open, rather than on Google’s servers.
That difference in where the code runs decides almost everything else:

|  | Chrome extension | Editor add-on |
|---|---|---|
| Installed from | Chrome Web Store | Google Workspace Marketplace |
| Its code runs | In your browser, in the Slides page | As Apps Script, on Google’s servers |
| Its interface | Anything it adds to the page | A dialog, or a sidebar 300 px wide |
| How it changes the deck | Through the page, as you would | Through the Slides service |
| What it asks for | Chrome permissions, such as the sites it runs on | Google account permissions for your files |
| Where it works | Chrome on a computer | The Slides editor on a computer |

## How an add-on edits a deck

An add-on works through the *Slides service*: Apps Script’s set of commands for reading and changing a presentation, which sits on the Slides API. Because those commands touch your file, the add-on has to ask for authorization, and Google’s documentation notes that Editor add-ons have special authorization rules for exactly that reason.
The commands also set the limits. A new shape is one of a fixed list of preset types (https://developers.google.com/workspace/slides/api/reference/rest/v1/presentations/request), like a rectangle or an arrow, and there’s no command for an outline you drew yourself. Images must be PNG, JPEG or GIF (https://developers.google.com/workspace/slides/api/guides/add-image). So an add-on can build a slide out of Slides’ own parts, but through that service it can’t put an arbitrary vector drawing on the slide.

## How an extension edits a deck

An extension takes the other route. Chrome lets it run *content scripts*: code that runs in the context of a web page (https://developer.chrome.com/docs/extensions/develop/concepts/content-scripts) and can read and change it. On the Slides editor page, that means an extension can add its own buttons and panels, react to what you select, and hand content to Slides the way you would.
In our case, that last part is the whole trick. When you copy a shape in Slides, Slides puts it on the clipboard in a form of its own, and when you paste it back, Slides rebuilds the shape. Our extension writes that same form from an SVG’s paths and hands it over the way a paste does. Slides accepts the result as its own shapes, so a curved logo lands as native shapes, not as a picture. How shapes reach the slide (https://svgslid.es/docs/how-shapes-reach-the-slide) has the details.
Because nothing goes through Google’s API, the extension asks for no Google account permission. Its Chrome permissions are access to Google Slides pages, where its tools run, and storage, to remember your settings.

## What each gives up

Neither route is better across the board. An add-on works through a documented service, so it keeps working when Google redesigns the page, and its permissions are spelled out on the consent screen. In return it can only do what the service offers, from a dialog or a 300 px sidebar beside your work.
An extension can do what the page lets you do, right on the slide. The cost is that it depends on parts of the page Google doesn’t document. The clipboard form our extension writes is internal to Google and could change, which is why, if a direct hand-over fails, the extension falls back to putting the shapes on your clipboard and asking you to press Command+V. And an extension only works where it’s installed: in Chrome, on a computer.

## Where our add-on fits

We publish both kinds, and our add-on shows the limit from the other side. It converts the SVG files you pick, writes the shapes to your clipboard, and you press Command+V to place them. It works that way because the Slides service can’t create the shapes, and a dialog in a web page can’t paste for you. Its access is limited to reading the presentation’s page size, showing its dialog and calling our converter.
The extension does more because it runs where you work: on the slide, with a toolbar, point editing, a pen and a layers panel. The web uploader (https://svgslid.es/convert) is a third route, for computers where neither can be installed.

## Before you install either

The permission screens are the best guide to what a tool can touch. For an add-on, read the Google account access it asks for, such as permission to view and manage the presentations where it’s installed. For an extension, read the sites it runs on. A Slides tool needs Slides pages, and an extension that asks to read every site you visit is asking for more than the job needs.
If your organization manages Chrome, an admin can install an extension for everyone from the Google Admin console. Our team install guide (https://svgslid.es/guides/install-for-your-team) covers the steps.

## What we have tested

The Gemini answer comes from our AI answer check on December 7, 2026, in a fresh chat on a signed-in Workspace account. How add-ons and extensions work comes from Google’s and Chrome’s developer documentation, linked below. How our own extension and add-on work comes from our documentation, last reviewed on November 24, 2026.

## Rules of thumb

Pick the kind of tool by where the work happens:

- **Use an add-on for file-level jobs.** Merges, data and templates suit the Slides service.
- **Use an extension for drawing on the slide.** Custom shapes need a route the service doesn’t offer.
- **Read the permissions, not the listing.** They say what the tool can reach.

## Questions

### Can Chrome extensions edit Google Slides?

Yes. An extension runs in the Slides page in your browser, so it can add tools to the editor and place content on the slide. SVG to Slides, for example, inserts SVG files as native shapes and adds point editing, a pen and a layers panel.

### What’s the difference between a Chrome extension and a Google Slides add-on?

An add-on is an Apps Script project from the Google Workspace Marketplace. It opens a dialog or sidebar and edits the file through the Slides service, with your Google account’s permission. An extension comes from the Chrome Web Store and runs in the Slides page in your browser.

### Can a Google Slides add-on insert SVG files as shapes?

Not through the Slides service alone, which creates preset shapes and PNG, JPEG or GIF images. The SVG to Slides add-on converts the file and puts the shapes on your clipboard, and you paste them with Command+V or Ctrl+V.

### Does a Chrome extension for Google Slides need access to my Google account?

Not necessarily. An extension that works through the page doesn’t need Google account permissions. SVG to Slides asks for none: its Chrome permissions are access to Google Slides pages and storage for its settings.
We make SVG to Slides, which is named in this post. Google Slides, Google Drawings, Google Drive, Google Workspace and Gemini are trademarks of Google LLC. PowerPoint and Microsoft 365 are trademarks of the Microsoft group of companies.
