# Drive runs your HTML now. Build it as one file.

*Dec 17, 2026 · svgslid.es blog*

Google Drive now shows an HTML file as a working page instead of its source, and one click turns it into a Google Sites draft. We uploaded a test page to see what the preview actually loads. Everything inside the file works. Almost nothing outside it does.

## TL;DR
- Since December 10, Drive renders HTML files as interactive pages in a secure, isolated preview, which people can view and comment on with the file’s Drive permissions.
- Google says every asset has to be inside the one file. In our test, inline SVG, data-URI images and scripts worked. Linked images, from the same folder or another site, didn’t.
- Edit with Google Sites turns the file into a new, private site draft and leaves the original alone. Publish the draft like any other site.
- For a one-pager or a calculator, that means inline styles, inline SVG graphics, embedded images and no calls to outside data.

Someone on the team built the launch one-pager as an HTML file, or exported an ROI calculator, or saved a page from an AI tool. Until this month, sharing it from Drive was awkward. Drive opened HTML as source code, so every reviewer had to download the file and open it in a browser, and their comments went to email.
On December 10, Google announced that Drive previews HTML files natively (https://workspaceupdates.googleblog.com/2026/12/preview-html-files-natively-in-google-drive.html). The file opens as a rendered, interactive page in a secure, isolated preview, and people can view it, share it and comment on it under the same Drive permissions as any other file. The post sets one condition: CSS, scripts and images must all be inside the single file, because relative files and externally hosted resources won’t load. The preview is coming to all Workspace customers and personal accounts, in a gradual rollout of up to 15 days.
The same day, Google added a second route. An HTML file in Drive can now be opened in Google Sites (https://www.techrepublic.com/article/news-google-drive-html-google-sites/): open the file and choose **Edit with Google Sites**, or right-click it and choose **Open with › Google Sites**. Sites adds the page to a new, private site draft and leaves the original file as it was. Nobody else sees it until you publish.

## What we have tested

To find where “everything inside the file” draws its line, we uploaded a test page to Drive on December 19 and opened it in Chrome, on a personal Google account. Each block tried one thing:

| What the page tried | In Drive’s preview |
|---|---|
| Inline `<svg>` graphic | Rendered |
| Image embedded as a data URI | Rendered |
| Script driving a slider and a live total | Ran: the total updated as we dragged |
| `localStorage` | Available |
| Web font from Google Fonts | Loaded |
| Image from our own site, by full URL | Didn’t load |
| Image beside the file in the same folder | Didn’t load |
| `fetch()` to our own site | Failed with a TypeError |

Most of that matches Google’s rule. The exception is the font. Google’s post says externally hosted resources won’t load, yet a stylesheet and font from Google Fonts did. Don’t build on that. It may be an allowance for Google’s own font service, and it may change. The failed `fetch()` is also ambiguous: the preview may block outside requests, or our server may refuse requests from that origin. Either way, a page that needs live data won’t get it.
The toolbar around the preview has a switch between the rendered page and its source, plus **Comment**, download, full screen, **Edit with Google Sites** and **Share**. We opened the Sites route but didn’t take a draft through to publishing, so the Sites details here come from Google’s announcement as reported.

## Build the file for the preview

The rule that follows is simple: if the page needs it, it goes inside the file. Three habits cover most one-pagers.
Put the styles in a `<style>` block, not a linked stylesheet. Draw graphics as inline `<svg>`, which stays sharp at any zoom and costs a few hundred bytes for an icon. An open-license icon library (https://svgslid.es/icons) gives you SVG you can paste straight into the page. And embed photos as data URIs. They make the file larger, but a picture that’s a link is a broken image in the preview.
For fonts, list a system fallback even if you load a web font, so the page reads properly if the font is blocked later. And leave out anything that calls an API at view time. A pricing calculator should carry its numbers in the script itself.

## Drive, Sites or a deck

The two new routes do different jobs. Drive’s preview is for review: the people who already have access open the page and leave comments where they’d leave them on a doc. Sites is for publishing, to your organization or beyond, at a site address, with the page editable in the Sites editor.
Neither replaces a deck for a live meeting, and neither replaces a sheet for numbers that change. If the page is a battlecard, compare it with building it as a Gemini Notebook site (https://svgslid.es/blog/battlecard-site-gemini-notebook), and if it’s a table, a published Sheets canvas (https://svgslid.es/blog/share-competitor-matrix-sheets-canvas-link) keeps the source private and the numbers live.

## Rules of thumb

An HTML file behaves in Drive when it depends on nothing outside itself:

- **Put everything in the one file.** Styles, scripts, graphics and images.
- **Draw graphics as inline SVG.** They render, stay sharp and weigh little.
- **Review in Drive, publish from Sites.** The preview is for comments, the draft for readers.

## Questions

### Can Google Drive open HTML files?

Yes. Since December 2026, Drive on the web renders an HTML file as an interactive page in an isolated preview instead of showing its source. People with access can view it and comment on it. The rollout to all accounts takes up to 15 days.

### Why are images missing from my HTML file in Google Drive?

Drive's preview only loads what is inside the file. Images linked from the same folder or from another site don't load. Embed images as data URIs, or draw graphics as inline SVG.

### Do scripts run in Google Drive's HTML preview?

In our test, yes. A script that drove a slider and a running total worked, and localStorage was available. A fetch() call to an outside site failed, so a page can't load live data.

### Can I publish an HTML file from Google Drive as a website?

Yes, through Google Sites. Open the file in Drive and choose Edit with Google Sites, or Open with › Google Sites. It becomes a new, private site draft, which you publish like any other site. The original file doesn't change.
We make SVG to Slides, which is named in this post. Google Slides, Google Drive, Google Sites, Google Docs, Google Vids, Google Pics, Google Workspace and Gemini are trademarks of Google LLC.
