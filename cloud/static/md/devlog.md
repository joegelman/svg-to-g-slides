# SVG to Slides dev log

Notes from building SVG to Slides, as it happened. Newest first.

## 93% in two days (1.4.3)

Mon, Dec 21, 2026

Last time, 1.4.3 was packaged and the site was ready. The store was still on 1.4.2.

Not anymore. 1.4.3 rolled out on Dec 21.

158 of 260 daily users had it on day one. By Dec 23, 228 of 245.

93%. In two days.

So the icon finder and text boxes that fit are out there now.

## 1.4.3, for real (1.4.3)

Sat, Dec 19, 2026 13:33

Last time, 1.4.3 lasted eleven minutes. This one sticks.

Some news first. 1.4.2 went live in the store on Dec 11. The site had it a day early, so that's fixed.

1.4.3 carries everything since: the icon finder, text boxes that fit, the six-round review and the new toolbar head.

So the store summary needed a rewrite. Icons go first now.

extension/manifest.json · 62bb8e9:

```
-  "version": "1.4.2",
-  "description": "Import, edit, combine and draw vector graphics natively in Google Slides™.",
+  "version": "1.4.3",
+  "description": "Search icons, bring in SVGs, and draw, edit and combine vector shapes natively in Google Slides™.",
```

The What's new card is back on, with `ANNOUNCE = '1.4.3'`. Three bullets: icons, text boxes that fit, one color everywhere. Plus a heads-up that Commands is now Find a tool.

Zipped: 498 KB, up from 436. 21 files.

Permissions: `storage`, and the content script on Slides pages. No `host_permissions`. No `eval` or `new Function` anywhere.

One wrinkle. The store counts that content script's URL pattern as host access. So the Privacy practices tab still wants a host permission justification. Now it mentions the icon search, too.

Then, the order of things. The site goes first, so the live privacy policy describes 1.4.3 when I submit.

Merged. The policy lists what 1.4.3 stores, effective Dec 19. There's a [changelog](https://svgslid.es/docs/release-notes/1-4-3), plus new guide pages for the [icon finder](https://svgslid.es/docs/icon-finder) and [text boxes](https://svgslid.es/docs/text-boxes).

The docs call 1.4.3 the newest version. Not in the store yet, though.

The changelog owns up to its limits:

- Icon search needs svgslid.es. A word the server hasn't seen lately can take a few seconds.
- Swapping and restyling icons works on the current slide.
- Which icons the finder placed is remembered on this computer. Another computer, or a reinstall, starts without them.
- Line spacing, letter spacing, anchor and case go through Slides' Format menu. The extension reads that menu in English only.

The checks (run, text, icons, drag, join, bridge exports, fakebold, caret undo): zero failures.

One draft PR waits for the listing to show 1.4.3. Then the docs drop “not in the store yet.”

Commits: [62bb8e9](https://github.com/joegelman/svg-to-g-slides/commit/62bb8e94007812eb71b14d8f61ee5d7020821797), [25a2355](https://github.com/joegelman/svg-to-g-slides/commit/25a235594b3ae1b33f41d2349d408d3a433e7fdd), [54db7b3](https://github.com/joegelman/svg-to-g-slides/commit/54db7b3b95bac0c982731e556671565d75cd737a)

## Data, not code

Sun, Dec 13, 2026 02:28

A loose end from the icon finder. It's a new network call, so the privacy policy needed a line before it ships.

Until now, the docs said the extension makes one kind of request. Turn text into shapes downloads its font from Google Fonts.

Now there's a second. The icon finder sends the words you type, and the set and style you pick, to svgslid.es. No cookies. Nothing from your presentation.

The policy says what the server sees, too. Cloud Run's standard request log keeps the address, which includes those words, plus your IP and the time. The searches aren't kept anywhere else.

Then the store review.

New permissions? None. Still just `storage`.

The search runs in the service worker, and the API already answers any origin with `Access-Control-Allow-Origin: *`. So no host permission. And the worker only fetches `/api/icons/` paths.

extension/background.js · bb56001:

```
// The icon finder's searches (icon-finder.js): public svgslid.es API, no
// cookies; only its /api/icons/ paths.
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (!msg || typeof msg.icons !== 'string' || !/^\/api\/icons\/[\w\-/?=&%.,+:]*$/.test(msg.icons)) return undefined;
  fetch('https://svgslid.es' + msg.icons, { credentials: 'omit' })
```

Remote code? Also no. What comes back is SVG data. Previews draw as plain images, and placing converts it to shapes in your browser.

Data, not code.

Commits: [0f2aa09](https://github.com/joegelman/svg-to-g-slides/commit/0f2aa09db43c6dc1c7f7f94cc8b0ebafa0e9039d)

## The front door

Sun, Dec 13, 2026 02:05

The review came with a list of bigger changes. I said make them all. Except the shortcuts.

First, the head of the toolbar. It's the same in every context now: the logo, Insert, New text box, Pen, Edit Shape, Layers, Find a tool.

Insert is the front door. What people arrive with (an icon, a logo, their own SVG) sits right next to the logo. Then the two ways to make something new. Then editing.

extension/shape-tools.js · 6d4dfaa:

```
// Insert is the front door: what people arrive with (an icon, a logo,
// their own SVG) sits beside the logo, then the two ways to make
// something new, then editing, Layers and the tool search.
rk = RK.mountRail(root, [
  [{ act: 'toggleRail', tip: 'Hide the toolbar', key: SB.SHORTCUT_LABEL.toggleRail, cls: 'keep logo', node: logoNode() },
    { act: 'icons', tip: 'Insert: icons, logos or your own SVG', key: SB.SHORTCUT_LABEL.icons },
    { act: 'textNew', tip: 'New text box (click for auto width, drag for a fixed size)', key: SB.SHORTCUT_LABEL.textNew },
    { act: 'pen', tip: 'Pen: draw a shape anywhere', key: SB.SHORTCUT_LABEL.pen },
    { act: 'edit', tip: 'Edit Shape (double-click a shape)' }, { act: 'layers', tip: 'Layers panel', key: SB.SHORTCUT_LABEL.layers },
    { act: 'palette', tip: 'Find a tool', key: SB.SHORTCUT_LABEL.palette }],
```

Text boxes carried the three resizing modes and padding twice. Once on the rail, once in the pill.

Now it's one button. It wears the box's resizing mode as its icon and opens the pill, which holds all of it.

Color gets one door too. Select shapes that share a solid color, open Fill or Stroke, and pick where it changes: Selection, This slide or All slides.

Past the selection it's solid only, and the button reads Replace. Same engine as Replace a color, started from what you've got selected.

Stroke position, corners and ends share one flyout. Rarely needed, so one button.

And some renames:

- Commands is now Find a tool, with a magnifier.
- Outline stroke is Turn stroke into shape.
- Outline text is Turn text into shapes.
- Restore outlined text is Turn shapes back into text.

The old words still find them. The docs for the renames wait for the release.

Commits: [6d4dfaa](https://github.com/joegelman/svg-to-g-slides/commit/6d4dfaac68b7c276634e1d5d286d4a8902a7682d)

## Light blue, no fill

Sun, Dec 13, 2026 00:20

Just before midnight, the whole product got the same treatment. Six rounds this time.

Round one gave graphics one door. Paste SVG code into the icon palette's search box, or drop .svg files on it. It lands clear of everything else, 2 inches on the long side.

A logo, not a wallpaper.

And the Commands palette learned Slides' words. “Border” finds the stroke tools. “Crop” finds Mask. It matches word starts, so “line” finds Line height, not every Outline command.

Round two: ⌘Z pressed while a change was still running got lost. Or it undid the step before.

Two reasons. While a change runs, Slides' menus hold the keyboard in the page. So ⌘Z skipped my handler in the text iframe, and Slides undid whatever came before.

And Slides writes the last step into its history a beat after the change ends. An undo 0.3 s after Thicker stroke just vanished.

Now it's queued, and sent 350 ms after the change ends.

Paragraph alignment goes through Slides' own keys now, ⌘⇧L, E, R and J. Those work in any interface language. The menus I walk only know English, and now they say so.

Round three is the good one.

My one-step undo works by fingerprint. Hash the slide: every path, text and image. To undo, press Slides' undo until the slide matches again.

After the pen, an undo found no match. It fell through to a single Slides step. Do that after a combine and the originals are gone.

So, what gives?

The selection. Slides draws a selected or hovered object's highlight as a path of its own. Light blue, no fill. Right in among the real shapes.

Select something and the same slide hashes as two.

extension/slides-bridge.js · c509829:

```
   g.querySelectorAll('path, text, image').forEach((n) => {
+    // Slides draws a selected (or hovered) object's highlight as a path
+    // of its own, light blue with no fill: not part of the slide, or the
+    // same slide reads as two (seen live: an undo after the pen found
+    // no match and fell through to a single Slides step).
+    if (n.tagName === 'path' && !n.getAttribute('fill') && /^#8ab4f8$/i.test(n.getAttribute('stroke') || '')) return;
```

Rounds four to six were mostly undo, too.

A new text box, its typing and its fit are one step now. ⌘Z takes the whole box away. ⌘⇧Z brings it back, fitted.

The size field and the spacing dialogs each make a Slides step. Uncounted, one ⌘Z undid only the fit, and 4 pt spacing wrapped in the old width.

And one more fingerprint gotcha. Click into an empty placeholder and Slides hides its prompt. Nothing else changed, but the slide stopped matching. So the walk pressed every counted step, and undid earlier work along with it.

Now the box with the caret sits out of every comparison.

Also from the six rounds:

- The pen draws over pictures and text. That's how you draw a mask over a photo, so it can't say no there.
- The text tool edits only when you click the words. The empty part of a box gets a new box, like Figma.
- The rail's top stays put. Its first buttons don't move when the selection changes.
- With a picture selected, Union, Subtract, Intersect and Exclude step back. Mask is the one that applies.
- Layers says “Masked image,” and “Empty” for an empty placeholder. A closed pen shape is a Shape, not a Line.

Commits: [d1eb7f1](https://github.com/joegelman/svg-to-g-slides/commit/d1eb7f1528918ee93694712aa814d87898d063f4), [027fd66](https://github.com/joegelman/svg-to-g-slides/commit/027fd66fef1feeaad5700b596a1ac6334e267261), [e85d55f](https://github.com/joegelman/svg-to-g-slides/commit/e85d55f11e3d41c6c8881b0070ab9225c65d0e50), [c509829](https://github.com/joegelman/svg-to-g-slides/commit/c5098298f7c827b632d184d165f9aad29880409f), [cb0c5cf](https://github.com/joegelman/svg-to-g-slides/commit/cb0c5cf1c1d7809931ea7c39845b01e153b6c627), [844168a](https://github.com/joegelman/svg-to-g-slides/commit/844168a0f50c92ee614181cdcdcc0a1509b9a3cc), [451684f](https://github.com/joegelman/svg-to-g-slides/commit/451684f78df82a680e2c644b8af4d1347fdefeef)

## Swords, plural

Sat, Dec 12, 2026 22:28

Same loop as this afternoon, now on the icon finder. Three rounds of usability tests on my installed build.

One difference. Last time, Claude couldn't load a new build. This time each fix went straight into the build's folder and reloaded through a dev hook. So every fix got checked live.

Round one opened with a bad one.

Place an icon and it stays selected. Fine. But any click in the palette, even in the search box, turned on Replace. So the next pick swapped out the icon you just placed.

A rune sword became “swords.”

Now the finder remembers what it just placed. Replace starts only when you select a placed icon yourself, on the slide.

The other bad one: results for the last word stayed up while a slow search ran. Type “star” and the sword tiles sat there. Enter picked from them.

That took two rounds. First, the deck's own set draws the moment its query returns. Spot illustrations, the slow query, fill in after. Then old results dim and stop taking clicks as soon as you type, until the new ones land.

Faster, too. A word's own hits had been waiting on its related-word searches. Now they draw first. About half a second for most words.

“Calendar” still took 3.5. A cold query on the server.

Then a Slides quirk.

An icon placed in a title's frame, beside the text, couldn't be selected by clicking its middle. The click went to the title.

Turns out Slides hits line art on its strokes only. Click between the strokes and you're clicking whatever's underneath.

So text now claims its frame's whole width, across the rows it fills. No more icons in a title's band.

extension/icon-finder.js · 46ba7c8:

```
-    return hasText && !framed ? textExtent(id) : box;
+    if (!hasText || framed) return box;
+    // Text blocks its frame's whole width across the rows it fills: an
+    // icon sitting in a title's frame is hard to click (Slides hits line
+    // art on its strokes only), and the text may grow sideways.
+    const ext = textExtent(id);
+    return ext ? { left: box.left, right: box.right, top: ext.top, bottom: ext.bottom } : null;
```

Typing in a bullet? The icon goes level with that line, just right of the box's longest line. One per bullet, and they line up.

The small stuff:

- ⌥2 in the search box typed “star2.” Or ™, on a Mac. Now it closes the palette.
- Layers called icons “Shape” and “Group of 2.” Now they go by name.
- “Phone” showed six skin tones of the same hand. One of each now.
- Picking a color moved it to the front of the swatch row, so the row shifted under the pointer. The order's fixed now.

Round three was about saying so. Search “zebra” and it tells you Lucide has none. Other sets below.

Still open: over empty canvas, an outline icon only selects on its strokes. An invisible hit area would fix that. But recoloring would paint it.

Commits: [31151e6](https://github.com/joegelman/svg-to-g-slides/commit/31151e696cbee76f14dda69535c1ef063e5dcea5), [46ba7c8](https://github.com/joegelman/svg-to-g-slides/commit/46ba7c8eab67b7473d02946ef8d29f625aba73ce), [d593ab3](https://github.com/joegelman/svg-to-g-slides/commit/d593ab31869f679537935d38ea6d9a9d46573bc1)

## Clip art, with finesse

Sat, Dec 12, 2026 18:05

Now for the big one. An icon finder, right inside Slides.

Think clip art in early PowerPoint. Just with a lot more elegance and style.

It's a floating palette. ⌥2 opens it, the same key as Figma's Assets. It stays open while you place one icon after another.

Eight house sets up front: Lucide, Phosphor, Tabler, Material Symbols, Heroicons, Iconoir, Remix and Fluent. Spot illustrations in full color, from Fluent Emoji Flat. Below that, matches from every set. All 257.

Remember “scale” returning weighing scales? Here, concept words like “growth” and “team” go through a synonym table, searched in parallel.

Searches go to the live svgslid.es API through the extension's service worker. Query text only. No cookies.

It reads the deck, too. Every icon it places gets tagged. The deck's style is whatever most of those icons still in the deck use: set, weight, color. New icons match it.

And it picks the spot. Above the selected text box, like an icon over a heading. No room? To its left. Just placed one? The next spot to its right. Otherwise, the open space nearest the middle. Text boxes count by their text, not their frame.

Select a placed icon and pick another to swap it. This one, or all of them on the slide.

Then the bug. After every letter I typed, the search box lost focus.

Each render rebuilt the whole palette. For a moment, the focused box wasn't on the page. Slides took the keyboard right back.

Now the box is built once and never moves. Only what's above and below it gets replaced.

extension/icon-finder.js · f982699:

```
// The search box is built once and never leaves the page: a focused box
// that's detached, even for a moment, hands the keyboard back to Slides.
ui.clear = el('button', { class: 'ib', 'aria-label': 'Clear search', hidden: true }, sv(GL.x, 15));
ui.clear.addEventListener('click', () => { input.value = ''; S.q = ''; schedule(0); input.focus(); });
ui.sb = el('label', { class: 'sb' }, sv(GL.search, 18), input, ui.clear);
ui.top = el('div', { class: 'slot' });
ui.rest = el('div', { class: 'slot' });
node.append(ui.top, ui.sb, ui.rest);
```

Still to do: first results on a cold word take about 3 to 4 seconds. And it's a new network call, so the store's privacy disclosure needs a line before this ships.

Commits: [bb56001](https://github.com/joegelman/svg-to-g-slides/commit/bb5600139c2b6d6263838721d757664a2e9f20db), [84145a5](https://github.com/joegelman/svg-to-g-slides/commit/84145a5e348a32ebe2a1b65ae82c242e3d7642bd), [f982699](https://github.com/joegelman/svg-to-g-slides/commit/f9826991c2a4c4ff5e3456853e91dd536a9dd725)

## Repeat 3x

Sat, Dec 12, 2026 15:28

Afternoon: the rail, from the design canvas.

It changes with the selection now. A fixed core stays put: the toggle, Layers, Edit Shape, Pen, Commands. The rest follows what you've got selected. Nothing, text, one shape, several.

The rule: show what applies. Hide only what can't.

Select a text box and a pill sits above it. Size, line height, letter spacing, padding, alignment, anchor, case, fit.

Every value goes through Slides' own controls, with the menus hidden. So each change is one undo step.

Two gotchas. Setting the anchor turns Slides' resize-to-fit off, so the pill puts it back. And Capitalization doesn't style the text. It rewrites the letters. ⌘Z is the only way back.

Test 7 had a gotcha of its own. Every pill change except size said “Something went wrong.”

The pill called `SB.pressNode`. The real bridge doesn't export it. The injected test copy did, and the mock never runs that path.

Now a test checks that every `SB.*` call is a name the bridge actually exports.

Then the style tab.

Slides' named styles are placeholders. Title, body, subtitle. The only place a box says it's one is the `unresolved` list in the copy payload: prop `54` is the kind, `55` the index.

extension/slides-bridge.js · 65f93ee:

```
// Placeholders in the last read: id → { kind, index }. Kind follows the
// Slides API's PlaceholderType order (1 body, 4 centered title, 12 slide
// number, 13 subtitle, 15 title…; checked live for 1, 12 and 15).
function placeholdersInLastRead() {
  const out = new Map();
  lastUnresolved.forEach((e) => {
    if (e[0] !== 3 || !Array.isArray(e[4])) return;
    const kind = getProp(e[4], 54);
    if (kind !== undefined) out.set(e[1], { kind, index: getProp(e[4], 55) || 0 });
  });
  return out;
}
```

Add the layout name, read from Slides' layout menu out of sight, and you get a role. Title on Title and body is “Slide title.” Title on Big number is “Big number.”

A small blue tab on the box shows it. Its menu resets the box to its style, or opens the style in the theme builder.

Then I set up a loop for Claude: run a battery of usability tests on the installed build, write up findings, build the fixes. Repeat 3x.

Round one's fixes landed at 17:04. Round three's at 17:29.

20 findings in three rounds. One was a regression from round one's own fixes. Naturally.

The best: line height and letter spacing failed on first use after a page load, then worked. Likely culprit? Slides builds the Format submenu the first time it opens, and that ran past the 800 ms wait. Now the walk retries at 900 ms, then 1,600.

- The anchor fix only covered grow. A title's shrink-on-overflow still got switched off. Now each box gets back whatever fit it had.
- The weight field said 0 for a text box border (`18` = 1, `22` = 762). It's read from the data now.
- Escape that closed the Commands palette also cleared Slides' selection. Now the selection comes back.
- Scrubbing the size showed nothing until you let go. Now the text scales live, and the preview comes off before Slides redraws.

One catch. Claude can't load a new build: `chrome://extensions` is off limits to it. So all three rounds ran live on test 12. Later fixes were checked in the mock, plus live probes of the Slides behavior each one leans on.

Test 15 is waiting for me to load it.

Commits: [0487aec](https://github.com/joegelman/svg-to-g-slides/commit/0487aec75b992a8c1d62559553fad7cbe12cde29), [82b29da](https://github.com/joegelman/svg-to-g-slides/commit/82b29da916dcf66cf1d90a156eeda310e7519920), [5fcd44a](https://github.com/joegelman/svg-to-g-slides/commit/5fcd44aac3892b739a11c1a7ed3158d29e47a9d7), [65f93ee](https://github.com/joegelman/svg-to-g-slides/commit/65f93eeaedc7725f0632490d9760ab1ba6ada3bd), [d85dd0b](https://github.com/joegelman/svg-to-g-slides/commit/d85dd0b57da5347c1d6f73b598ffdca04115403e), [c8c481b](https://github.com/joegelman/svg-to-g-slides/commit/c8c481bbfa0d04f0369cc819b612e63d4cd0594e), [803fb29](https://github.com/joegelman/svg-to-g-slides/commit/803fb29b355e8c229d01711cc9fa1c9cc4b904dd), [8344738](https://github.com/joegelman/svg-to-g-slides/commit/8344738c253ba9a6da89478a0473c75487df559d), [71c6246](https://github.com/joegelman/svg-to-g-slides/commit/71c62463af7d4376c5a044345e75c2a3b820fd83)

## Pasting nothing

Sat, Dec 12, 2026 11:00

The text boxes were fast now. Something about them still felt a bit unintuitive.

So, back to Figma. I think they nail this.

In Figma, a click makes a box that grows as you type. A drag makes a box of exactly that size. A click on existing text edits it. The text tool does all three now.

First snag: a new box should start empty. Slides won't take an empty paste. Nothing gets selected. And a line break pastes as two lines.

So the new box gets one zero-width space. Enter selects it. Backspace deletes it. Empty box, caret in place, still in Slides' 18 pt text style.

Leave it empty and it's deleted. Like Figma.

Next, clicking off. While you type, the box is 10 inches wide underneath. Click anywhere inside that hidden frame and Slides keeps the click in the box.

So four invisible divs surround the text while you type. Click one and editing ends, the box gets fitted, and the click is replayed at the same spot. It lands on whatever's under it.

The handles got jobs too. Drag a side handle on an auto-width box and it becomes auto height. Double-click a side handle to fit the width. Top or bottom, auto height.

Slides does nothing on a handle double-click. So now it does something.

Two smaller finds.

Slides scrolls the view to show a wide frame. I'd been scrolling back on the next animation frame. One frame still went out scrolled, and the slide jumped. Undo it in the `scroll` event instead. That runs before paint.

extension/shape-tools.js · 7984424:

```
// Slides' own scrolls are undone in the scroll event, which runs before the
// frame is painted; undone in the next rAF instead, one frame went out at
// the scrolled position and the slide jumped. Your own scrolling is left be.
document.addEventListener('scroll', (e) => {
  if (live.pin && e.target && e.target.id === 'workspace-container' && performance.now() - wheelAt > 200) holdView();
}, true);
```

And Slides ignores a drag under about 3 px. Snap to guides pulls an edge onto nearby objects, too. So a box fitted 1.4 px short of its text wrapped “Click off / test” onto two lines, and every 1 or 2 px nudge did nothing.

Now drags under 8 px go 12 px out and come back. If a nudge leaves the width alone, the next step is 4 px, then 8. Past the guide.

Typing, then clicking off: fitted in 59 to 91 ms. No scroll.

Commits: [7984424](https://github.com/joegelman/svg-to-g-slides/commit/798442419c3a3374748747edada02d758614e490)

## Grab the handle

Fri, Dec 11, 2026 12:31

I wanted Figma's text boxes in Slides. No padding. Auto width, auto height or fixed, one click apart.

Slides already does auto height. That's Resize shape to fit text: prop `165` set to 2.

Auto width? Not a thing. The prop right after it, `166`, is always 1. Paste a 0 and Slides puts the 1 back. There's no “don't wrap.”

So auto width gets measured.

Version one went through Slides' own Format options sheet, driven unseen, so the box stays the same object. Same id, animation and link. Widen it to 30 inches, measure the longest line, set that width.

Then I tried it in my Work account. Every box collapsed to one character.

Format options shows sizes in the account's unit. That account shows pixels. So the 30 inches went in as 30 px, and the result as 0.3 px.

Now the unit comes from the box itself: its frame width over whatever the Width field says.

Same afternoon: one ⌘Z after Auto width undid my own work too. The tool counted 6 undo steps where Slides made 3. A field set to the value it already has isn't a step.

And every fit took seconds.

22:17. New plan: grab Slides' own resize handle.

A synthetic drag on a side handle resizes just like a real one. One undo step, and the height refits. The trick is sending every event to the handle path itself.

extension/slides-bridge.js · 4b1c03c:

```
  // Drags the selected object's left or right handle by dx screen pixels.
  function dragHandle(side, dx, opts = {}) {
    const h = frameHandle(side);
    if (!h || !isFinite(dx)) return false;
    const alt = !!opts.alt;
    // Every event goes to the handle itself: Slides follows the drag from
    // there, and a move sent to whatever is under an off-screen point is
    // ignored (a box made wider than the window).
    const fire = (type, x, buttons) => {
      const el = h.el;
      const o = { bubbles: true, cancelable: true, composed: true, clientX: x, clientY: h.y, button: 0, buttons, view: window, detail: 1, altKey: alt };
      el.dispatchEvent(new (type.startsWith('pointer') ? PointerEvent : MouseEvent)(type, o));
    };
    // Mouse events carry whole pixels, so the press and the release are put
    // on whole pixels and the move is what they say (a step only if it moves).
    const x0 = Math.round(h.x), x1 = x0 + Math.round(dx);
    if (x1 === x0) return true;
    fire('pointerdown', x0, 1); fire('mousedown', x0, 1);
    fire('pointermove', x1, 1); fire('mousemove', x1, 1);
    fire('pointerup', x1, 0); fire('mouseup', x1, 0);
    tick();
    return true;
  }
```

A fit takes 10 to 100 ms now.

Left-aligned text drags the right handle. Right-aligned, the left. Centered holds Alt, which resizes from the center.

Alignment comes from Slides' data, prop `12` on each paragraph's end mark. A box that hugs its text has no slack left to show it.

While you type, the box sits 10 inches wide underneath, hidden, so nothing wraps. An outline hugs the text every frame. One fit when you stop.

22:44. No more flashes to full width.

Slides' selection frame kept showing up around the wide box for a moment. When editing ended, while re-editing, and as a new box was pasted. I'd been hiding it with an inline style every frame. One redraw undid that.

Now a single stylesheet rule goes up before the box goes wide and comes down after the fit.

Not in a store build yet. ⌥⇧T drops in a new box. ⌥⇧R cycles auto width, auto height and fixed.

Commits: [3379334](https://github.com/joegelman/svg-to-g-slides/commit/3379334baec4cd89e7ea72224736d5a266c9c5d4), [2fa01a8](https://github.com/joegelman/svg-to-g-slides/commit/2fa01a80b1e9cd6ee541f0dbd9a9f650cdb324c0), [466a91d](https://github.com/joegelman/svg-to-g-slides/commit/466a91d65a0fe9d85ec67233ac261ab57d8ffa42), [4b1c03c](https://github.com/joegelman/svg-to-g-slides/commit/4b1c03c07652b0f847018d8c3b4ed1ac224b7d6a), [c456126](https://github.com/joegelman/svg-to-g-slides/commit/c45612623a0fab98ff9678887d6d591b687aee19)

## 86 for 86

Fri, Dec 11, 2026 04:52

New on the MCP server: `build_deck`. Slide content and a theme go in. A Google Slides deck comes out.

The theme can come from a website. `infer_theme` reads its stylesheets and matches its fonts to Google Fonts.

The deck itself is a PowerPoint file that Slides converts on import. So first, a probe. One deck with everything a builder might put in a file. Import it. See what survives.

Most of it does. Theme colors. Theme fonts. Google Fonts by name. Even `Family SemiBold`, which comes back as weight 600.

Some doesn't. Native charts turn into pictures. Shrink-on-overflow is ignored. And TEXT2 and BACKGROUND2 come back swapped.

So the builder fits the text itself, with the real font files. Its line breaks were checked against Slides' own PDF export of the probe.

06:49. Fixes from the first live deck: “Release notes people actually read,” themed from linear.app.

A 35 pt title filled 98% of its box. The fit predicted a wrap. Slides kept it on one line. So everything under it sat 40 pt low, and the bullets dropped to 14 pt.

Fix: GPOS pair kerning in the measurement, and a 1% safety margin instead of 1.5%. Inter now lands within 0.1% of Google's own PDF.

07:26. My presentation-reasoning skill joins the flow. Material becomes an argument before it becomes slides. Gates a machine can check get checked. Anything it can't judge reads `not_verified`. Never pass.

10:44. A grid module, after Brockmann and Vignelli. 14 library layouts, structure only. And unslop: a catalog of the tells that make a deck read as machine-made.

Then I went through the test decks. Three notes. The grid should be Slides' own guides, not a group of shapes. Changing the theme font should change every slide. And unslop wasn't being respected.

The fonts first. 855 text runs had a font name written right into them. Only the titles were placeholders.

So, what gives? Four more import probes, read back through the Slides API. Turns out Slides stamps the font onto a run on import. Unless all of this holds:

deck/pptx_out.py · 6a0a045:

```
Theme ties (import probes, Dec 11; claude/grid-guides-theme-fonts.md). Slides keeps a run tied to the master's
font only when all of these hold, else it stamps the font on the run and a theme change no longer reaches it:
- the text sits in a placeholder that exists on the slide's own layout (plain text boxes are always stamped);
- the run has an <a:rPr> (with no rPr Slides stamps every property) and no <a:latin> in it;
- the font isn't set on the layout placeholder either (that pins it to the layout).
```

12:03. Every text element is a placeholder now, on a layout made for its slide. Runs carry size, color and bold. The font lives once, on the master.

Read back: 86 of 86 runs inherit. Swap the master's fonts and every character moves.

Except 11 bullet dots. Slides stamps those whatever you write.

The grid became real guides. `p15:sldGuideLst`, in eighths of a point. Slides imports it and exports it unchanged.

Bonus find: python-pptx's default template carries two center guides. Every deck so far had them. By accident.

And unslop? It only read the input text. So it missed an ALL CAPS section label on every slide, and a 41 pt key question under a 27 pt title. Now it reads what's drawn.

Commits: [02e1629](https://github.com/joegelman/svg-to-g-slides/commit/02e16291d8dcd5d5179b6cbc228c14350a1b4d0c), [ae86066](https://github.com/joegelman/svg-to-g-slides/commit/ae860668d9baf97ebb12719cc17cf2ddfc30d137), [a8872ba](https://github.com/joegelman/svg-to-g-slides/commit/a8872ba0de00b8b8befa11ee4f117484c179a6a2), [68501af](https://github.com/joegelman/svg-to-g-slides/commit/68501af3a9a2fb2a2551b87ef33ed170eada225b), [773e92a](https://github.com/joegelman/svg-to-g-slides/commit/773e92a5af159b8213da26211a65bb190996ad70), [50d41f2](https://github.com/joegelman/svg-to-g-slides/commit/50d41f2122c28aebe99832fce95e450bfb67eda1), [6a0a045](https://github.com/joegelman/svg-to-g-slides/commit/6a0a045949297aeadb0c944288f24495dd47899f)

## One rocket. One license.

Fri, Dec 11, 2026 02:13

Until tonight, every MCP paste had been checked in Chrome on Linux. Matching bytes, pasting into a test page. Never a real deck.

Then, on my Mac: `node bin/svgslides-mcp.js copy lucide:rocket`. Click a slide in a real Google Slides deck. ⌘V.

A rocket. As a shape.

First paste into real Slides from any MCP path.

Next, the package needed a license.

The repo is on PolyForm Strict. Noncommercial only. And most deck work is commercial.

So `svgslides-mcp` gets its own: [PolyForm Shield 1.0.0](https://polyformproject.org/licenses/shield/1.0.0/). Any use, including at work. Just not to compete with SVG to Slides.

The repo stays Strict.

The package also ships the MIT notices for Paper.js and paperjs-offset. Both ride along inside `geo-ops.js`.

Commits: [ec2e82c](https://github.com/joegelman/svg-to-g-slides/commit/ec2e82c9737600f339932912829e9e715eeaf13f)

## A pickle on the clipboard

Thu, Dec 10, 2026 19:22

Next up: an MCP server. So an AI assistant can find icons and hand them to Slides.

One snag. Slides can't import SVG, and its API only draws preset shapes. Everything here goes through the clipboard.

And a server doesn't have your clipboard.

So there are two servers.

The remote one lives at [/mcp](https://svgslid.es/mcp). It searches the [icon library](https://svgslid.es/icons) and hands back a Copy for Slides link. One click on that page converts and writes Slides' format. Any SVG markup rides in the link's `#fragment`, which never reaches the server.

The local one runs on your own computer. That one has your clipboard.

Here's the trick. When a page copies a type of its own, Chrome packs every custom type into one system clipboard item, a `base::Pickle`. On paste, Chrome unpacks it back into the page.

So writing that item yourself is the same as the page having copied it.

mcp/src/clipboard.js · e5927d5:

```
// base::Pickle: uint32 payload size, then the payload in 4-byte-aligned fields.
export function webCustomData(entries) {
  const parts = [];
  const u32 = (n) => { const b = Buffer.alloc(4); b.writeUInt32LE(n >>> 0); parts.push(b); };
  const str16 = (s) => {
    const units = Buffer.from(String(s), 'utf16le');
    u32(units.length / 2);
    parts.push(units);
    const pad = (4 - (units.length % 4)) % 4;
    if (pad) parts.push(Buffer.alloc(pad));
  };
  const list = Object.entries(entries);
  u32(list.length);
  for (const [k, v] of list) { str16(k); str16(v); }
  const payload = Buffer.concat(parts);
  const head = Buffer.alloc(4);
  head.writeUInt32LE(payload.length);
  return Buffer.concat([head, payload]);
}
```

Byte for byte the same as Chrome 158's own copy. All 180 bytes.

On a Mac it goes through `NSPasteboard`. On Windows, PowerShell. On Linux, `wl-copy` or `xclip`.

The converter came along too. The site's own `svg-convert.js`, running in Node, with linkedom standing in for the DOM.

652 SVGs, Node against Chrome: identical on Node 24 and 25. Node 22 is off by a hair on 55 of them. Older V8 math in Paper.js boolean ops.

21:00. Inline previews.

Hosts that support MCP Apps now draw an icon grid right under the tool call. Swatches, S/M/L, a Copy for Slides button.

The icon bodies ride in the result's `_meta`, so they stay out of the model's context.

First live test, from my phone, in Claude:

“Find 6 outline icons for speed, security, support, savings, scale, sync.”

Scale came back as weighing scales. Speed: trains, boats, a speed camera.

Literal search. Classic.

Searching for objects, all in one set, did it. Lucide's gauge, shield-check, headset, piggy-bank, trending-up and refresh-cw.

Commits: [e5927d5](https://github.com/joegelman/svg-to-g-slides/commit/e5927d583311b163b44d426514f16b9a9b53dc8e), [066e39f](https://github.com/joegelman/svg-to-g-slides/commit/066e39f339ed99771b2e0385986dcc635c848616)

## Eleven minutes of 1.4.3 (1.4.2)

Thu, Dec 10, 2026 18:34

18:23. The release build becomes 1.4.3.

18:34. Back to 1.4.2.

The drag test had been running as 1.4.2. But that build never went up to the store. So the number was still free, and the store goes straight from 1.4.1 to 1.4.2.

In it: windows you can drag out of the way, sharp stroke corners, and square corners on outlined fake-bold text. All from earlier this evening.

Two minutes later, one more change.

The toolbar's Stroke on / off goes through Slides' own stroke menu. In the dev build, it then re-pasted the shape to sharpen its corners.

But a re-paste replaces the object. Its animation and link get lost.

So now Stroke on / off leaves the object alone. Corners stay as Slides draws them. Want them sharp? That's the Stroke corners and ends flyout.

extension/shape-tools.js · 697e6f5:

```
-    if (!ok) { toast('Select a shape or line to change its stroke'); return; }
-    await SB.sleep(150);
-    await sharpenSelection();
+    // Slides' menu keeps the object (its animation and link), so its corners
+    // stay as Slides draws them; Sharp corners in the toolbar changes them.
+    if (!ok) toast('Select a shape or line to change its stroke');
```

The What's new card got a bump too. `ANNOUNCE = '1.4.2'`, so anyone updating from an earlier version sees it once.

Zipped: 436 KB. Still just the `storage` permission.

Commits: [e8de5ac](https://github.com/joegelman/svg-to-g-slides/commit/e8de5ac115e1d1e88476d9337297b48c5c91bf82), [8b12757](https://github.com/joegelman/svg-to-g-slides/commit/8b127579851d81aa7d8f1783c1839a1e381c7005), [697e6f5](https://github.com/joegelman/svg-to-g-slides/commit/697e6f59959e3d966c4fb3b81286e96c5f9bf695)

## The secret life of prop 23

Thu, Dec 10, 2026 17:55

Ever notice the corners on a Slides outline are a little bit round?

Zoom way in on any bordered rectangle. Even one of Slides' own. Soft corners.

There's no menu for it, so I figured that's just how Slides is. Turns out the shape data has a slot for it. Slides just never gives you a button.

So I went poking. Prop `23` is the join: 0 miter, 1 round, 2 bevel. `21` is the miter limit. `24` is the cap: 0 flat, 1 round, 2 square. Leave them unset and you get round joins, a miter limit of 8, and flat ends.

Best part: the canvas writes all three right onto the path. So DevTools tells you exactly what a payload did.

DevTools: a stroked star drawn with stroke-linejoin=round and stroke-miterlimit=8 because prop 23 is unset.

Now here's the kicker.

Every unstroked shape this extension has pasted since July 16 carries `18,0,23,0`. I'd been reading that pair as “no stroke.” So whenever a stroke went on, 23 got tossed.

23 was the join. The whole time. 🤦

extension/slides-bridge.js · b12b2ef:

```
-    if (paint.hasStroke) props.push(18, 1, 19, paint.stroke, 22, Math.max(1, Math.round(paint.sw * scale)));
+    if (paint.hasStroke) props.push(18, 1, 19, paint.stroke, 22, Math.max(1, Math.round(paint.sw * scale)), JOIN_KEY, JOINS.miter);
     else props.push(18, 0, 23, 0);
 ...
+  const JOIN_KEY = 23, MITER_KEY = 21, CAP_KEY = 24;
+  const JOINS = { miter: 0, round: 1, bevel: 2 }, CAPS = { butt: 0, round: 1, square: 2 };
```

Now anything the extension strokes gets a sharp miter join, unless the shape already has one. And a new Stroke corners and ends flyout sets joins and caps on any shape. Slides' own included.

Lesson learned the hard way: don't guess prop keys on a deck you care about. One batch of guesses (26, 29, 50 and up) threw my scratch deck into “Can't sync your changes.” The only way out was Revert changes.

Throwaway copy. A few keys at a time. Watch the sync banner.

Same evening, same bug, different outfit. Outlined bold Anton had soft corners too. Anton has no bold face, so Chrome fakes one by fattening each letter with miter joins, limit 4. Outline text was fattening them with round joins. Now it lands on the exact same pixels Chrome does.

Oh, and every extension window can be dragged out of the way now. Alt-drag from anywhere. Double-click to send it home.

Commits: [b12b2ef](https://github.com/joegelman/svg-to-g-slides/commit/b12b2ef4fc3ff26e3f79d29e38c638285dbeef51), [635e098](https://github.com/joegelman/svg-to-g-slides/commit/635e098d554256b8a44bf4efd7b37fedf12e1e73), [5ab3d2c](https://github.com/joegelman/svg-to-g-slides/commit/5ab3d2cfe0cea5e22fcf25a28eca35dcfe58c5cc)

## Same trick, new house

Tue, Dec 8, 2026 19:23

Started the day counting icons. Open-license sets only.

About 556,000 of them, and 95% convert cleanly. 549,000 are now on [/icons](https://svgslid.es/icons), searchable, and every one copies straight into Slides.

Then, a Figma plugin.

Here's the funny part. Figma's plugin panels don't get `navigator.clipboard`. Which puts me right back where the extension was in July: convert ahead of time, then write the clipboard inside the click, with a copy event and `execCommand`.

figma-plugin/src/ui.html · 3a3e8fd:

```
// Must run inside the click: browsers only allow a clipboard write during a user gesture.
function writeClipboard(data) {
  const onCopy = (e) => { e.preventDefault(); for (const [k, v] of Object.entries(data)) e.clipboardData.setData(k, v); };
  document.addEventListener('copy', onCopy);
  const t = document.createElement('textarea');
  t.value = 'x'; t.style.cssText = 'position:fixed;left:-9999px;top:0;opacity:0';
  document.body.append(t); t.select();
  let ok = false;
  try { ok = document.execCommand('copy'); } catch (_) {}
  document.removeEventListener('copy', onCopy); t.remove();
  return ok;
}
```

Five months later, same trick. Still works.

Actual size maps 1 px to 0.75 pt and shrinks to fit. Zero network access.

Commits: [9736a7e](https://github.com/joegelman/svg-to-g-slides/commit/9736a7e6cd1e55785c92ddf235b645d1e6f96a85), [ee423a9](https://github.com/joegelman/svg-to-g-slides/commit/ee423a9d5043370794148613a1353550c7a355a4), [3a3e8fd](https://github.com/joegelman/svg-to-g-slides/commit/3a3e8fd3df63edc982f8b5a0a48a016ceebfeb43)

## Asking nicely (twice, max) (1.4.1)

Mon, Dec 7, 2026 21:26

Ratings matter. Nagging doesn't.

So 1.4.1 only asks for a Chrome Web Store rating after 5 confirmed inserts and 3 days. Twice at most. Never on top of the What's new card.

The counts live in `chrome.storage.local`. Nothing gets sent unless you click a link.

Uninstall, and you land on a short feedback page with your version in the URL. No new permissions.

Commits: [e8daa46](https://github.com/joegelman/svg-to-g-slides/commit/e8daa462df920e152cbddbe13c027442d7bdc6b7)

## Six builds before lunch (1.4)

Sun, Nov 22, 2026 12:14

1.4.0 dev at 09:49. 1.4.5 at 12:14.

In between: a color picker, a gradient builder, Replace a color across the whole deck, live previews, and masks that keep their shape.

Gradients came first, decoded live in a real deck. One gotcha: stops have to start at 0 and end at 1. Otherwise Slides quietly drops prop 61. No error. Nothing.

decoded, Nov 22:

```
// shape props, decoded in a live deck
14 fill on        15 fill color      16 fill opacity
18 stroke on      19 stroke color    20 stroke opacity    22 weight
60 gradient kind (1 linear, 2 radial)
61 stops [[hex, 0..1], …]   62 angle (radians)   73 radial start
```

Live preview only works because of how Slides draws a shape.

Every object gets two paths. The one you see. And right behind it, a hit area with both opacities at 0.

Repaint the visible one and the slide changes instantly. Until Slides redraws it, anyway.

DevTools: a shape draws as a visible path plus a transparent hit-area path.

1.4.3 felt slow. Here's why.

The frozen copy of the slide (the thing that hides every in-between step) was also eating the extension's own clicks. Every selection fell back to tabbing through the slide. Anything inside a group? Unreachable.

1.4.4 made it click-through.

Also built myself a shortcut. Chrome doesn't re-read an unpacked content script when you reload the tab. So the page asks the background worker to reload the whole extension. Store installs have an `update_url`, so they ignore it.

extension/background.js · 50e8d4f:

```
// Unpacked (developer) copies only: let the page ask for a reload of the
// extension, so a new build on disk can be picked up without opening
// chrome://extensions. A store install has an update_url and ignores this.
chrome.runtime.onMessage.addListener((msg) => {
  if (msg && msg.dev === 'reload' && !chrome.runtime.getManifest().update_url) chrome.runtime.reload();
});
```

DevTools: dispatching svg2slides-dev-reload reloads the unpacked build.

No more trips to chrome://extensions.

Commits: [096f52f](https://github.com/joegelman/svg-to-g-slides/commit/096f52fa58bc9230bf63c04607005f6954b0e83d), [2803139](https://github.com/joegelman/svg-to-g-slides/commit/2803139706b0bb65aab4a80b0e0cb132cfde1dde), [6789b0d](https://github.com/joegelman/svg-to-g-slides/commit/6789b0d66ca8e969a2851ec5d3588605b6c28ce5), [3086f3e](https://github.com/joegelman/svg-to-g-slides/commit/3086f3eadf13cff77fc3084d957036d08d5c2126), [50e8d4f](https://github.com/joegelman/svg-to-g-slides/commit/50e8d4ff71fb9ae7283aa9194247715338db6c85), [c35db9f](https://github.com/joegelman/svg-to-g-slides/commit/c35db9f9e44f369fdc8e0de5c18fd03f3a2620f3)

## Zero for 600 (1.3.1)

Sat, Nov 21, 2026 22:03

Lucide. Feather. Heroicons outline. Tabler outline.

Some of the most popular icon sets out there. And 1.3.0 couldn't paste a single one.

Sampled 200 from each. Zero converted.

So, what gives? They all set `stroke` once, on the root ``, and let every path inherit it. 1.3.0 didn't inherit.

1.3.1 does. Plus `stroke-width`, `` class rules from Illustrator exports, `hsl()`, `currentColor` through `color`, and ``. Strokes now become ribbons merged into one outline, with real round caps and joins.

Bonus weirdness: minified sets write arc flags with no separators. `a2 2 0 012 2`. That parses now too.

Final score, 150 icons from each set: 599 of 600 match their source. About 25 ms an icon.

Not bad for a Saturday night.

Commits: [c25e064](https://github.com/joegelman/svg-to-g-slides/commit/c25e06465adbc0371b09bb33d5c0f359cdfaaa0f), [036b112](https://github.com/joegelman/svg-to-g-slides/commit/036b112de4ca9adabf171aeb007ae15346683c9b)

## 1.3.0, submitted (1.3.0)

Fri, Nov 20, 2026 06:58

Sent 1.3.0 to the Chrome Web Store this morning.

Toolbar. Pen. Masks. Combine. Align. Layers. Outline stroke and text. Command palette. All of it running on Slides pages plus `storage`. That's it.

Shipped [/docs](https://svgslid.es/docs) the same morning. 57 pages, laid out like a 1990s Microsoft manual. Because why not.

Commits: [cd54d3e](https://github.com/joegelman/svg-to-g-slides/commit/cd54d3ee8e7ed594d890ddd5dcc84a2ad5f7b125), [779550d](https://github.com/joegelman/svg-to-g-slides/commit/779550d2473005d24e00fdcb9a6ee06d2f6229b7)

## Losing 13.8 MB

Thu, Nov 19, 2026 22:13

The extension weighed 14.9 MB.

13.8 MB of that was Pyodide. A whole Python runtime, compiled to WebAssembly, booting on every single Slides tab... to run two files of Python.

Time for that to go.

Ported both to JavaScript, line for line. Python's quirks and all: `round()` ties to even, `float()` parsing, the exact same errors on a `10px` width or a zero-size viewBox, even CPython 3.12's `math.hypot`.

extension/svg-convert.js · 779550d:

```
// round(x): nearest integer, ties to even. Errors on inf/nan like Python.
function pyRound(x) {
  if (!Number.isFinite(x)) fail('cannot convert float to integer');
  const f = Math.floor(x), d = x - f;
  if (d < 0.5) return f + 0;
  if (d > 0.5) return f + 1;
  return f % 2 === 0 ? f + 0 : f + 1;
}
```

Then checked it against the old Pyodide build in headless Chrome. All 138 SVGs in the repo: byte-identical.

3,000 random SVGs: 3 differ. All three are perfect half-ellipse arcs where the last bit of `pow()` picks a different number of curve pieces. I'll take it.

Figure: unpacked size 14.9 MB (13.8 MB Pyodide) in 1.2.0 vs 1.06 MB in 1.3.0.

The server fallback and its host permission went too. Your SVGs never leave the browser.

One build refused to load. Chrome said the file “isn't UTF-8 encoded.” It was.

The culprit? A regex with a literal U+FFFF in it. Chrome won't load content scripts with Unicode noncharacters. Who knew.

22:40. Small drops keep their detail now.

Slides stores pasted points exactly as given, and resizes by changing the transform. Which meant points baked at drop size were all the detail a shape would ever get. Now the points go in a frame of about 100,000 units and the transform scales them down.

One catch: Slides keeps 4 decimals of scale (0.047625 came back 0.0476). So the scale gets rounded first.

Commits: [779550d](https://github.com/joegelman/svg-to-g-slides/commit/779550d2473005d24e00fdcb9a6ee06d2f6229b7)

## Same id, twice

Thu, Nov 19, 2026 20:33

Layers needs to find each object's drawing on the canvas.

Easy enough. Slides draws the current page as `g#editor-`, with every object as a `g#editor-` inside it. Pages you visited earlier stick around in the DOM at zero size.

But the ids aren't unique.

A theme object gets drawn on every page that uses it, under the same id every time. With the theme builder open, one object showed up twice: once in a hidden slide page, once on the layout, 54 px wide.

`getElementById` grabbed the hidden one. Naturally.

DevTools: theme object editor-h2ecb9452e01d6573_45_0 appears twice; widths 0 and 54; getElementById returns the hidden one.

New rule: look inside the current page. Never the whole document.

Also at 20:33: “Couldn't find Theme builder in the View menu.”

The menu opened from a `pointerup` handler. Then the rest of that same click showed up and closed it.

Fix: wait about 150 ms. Try again.

Commits: [779550d](https://github.com/joegelman/svg-to-g-slides/commit/779550d2473005d24e00fdcb9a6ee06d2f6229b7)

## MIT, out. PolyForm Strict, in.

Mon, Nov 16, 2026 06:51

Relicensed the repo from MIT to [PolyForm Strict 1.0.0](https://polyformproject.org/licenses/strict/1.0.0/).

The code stays public. Anyone can read it. Use is noncommercial only.

And the extension? Still free.

Commits: [2fa04ae](https://github.com/joegelman/svg-to-g-slides/commit/2fa04ae4b228dbda71a78cff51d18bacd33fcb70)

## Edit points can't do curves (1.2.0)

Sat, Nov 14, 2026 13:42

Here's a fun one.

The third slot of a shape entry is its type. Everything I'd pasted so far was `1`, a plain custom shape. `138` is Slides' polyline tool.

Paste as 138, and Slides' own Edit points lights up. Amazing.

Then you drag a point.

Turns out Slides' point editor has no idea what a Bézier curve is:

- Curves: the first drag rewrites the whole path as one long Line run. `[0,2,1,222,5,0]` for an S. Every control point becomes a corner.
- Holes: the subpaths merge into one, stitched together with stray diagonals.
- Type `154`, the curve tool, ignores Cubic opcodes and draws its own spline through every coordinate. A circle made of four cubics comes out a lumpy squircle.

So 138 only goes to straight-line, single-outline shapes under 150 points.

cloud/slides_clip.py · 224d953:

```
def _shape_type(path_metadata):
    if not EDITABLE_POINTS:
        return _TYPE_CUSTOM
    ops = path_metadata[::2]
    if ops.count(_OP_MOVE) > 1:
        return _TYPE_CUSTOM
    if any(op not in (_OP_MOVE, _OP_LINE, _OP_CLOSE) for op in ops):
        return _TYPE_CUSTOM
    if EDITABLE_MAX_ANCHORS is not None and _anchor_count(path_metadata) > EDITABLE_MAX_ANCHORS:
        return _TYPE_CUSTOM
    return _TYPE_POLYLINE
```

Everything else? I built my own editor.

Double-click any shape and an overlay opens right on the slide. Anchors, handles, pen, undo, zoom. Hit Done and the shape swaps in place.

The button said Edit as SVG at 13:32. By 13:59 it said Edit Shape. Much better.

Figure: The Vacay palm tree in Edit Shape at 225%, recorded for the 1.2 release.

13:42. Zoom past Fit and the editor vanished.

At higher zoom, `#workspace` is the whole zoomed page and runs way off-screen. The editor measured that, clipped itself down to a sliver, and took the shape with it. Now it measures `#workspace-container`, clamped to the window.

Oh, and 1.2.0 drops the ⌘V step. Dropped SVGs land on click.

Commits: [224d953](https://github.com/joegelman/svg-to-g-slides/commit/224d95387e7dcabb6bef8d53f391e5ec47801a3e), [b4e9e97](https://github.com/joegelman/svg-to-g-slides/commit/b4e9e978a40141a67b509000ff9245862c8aa850), [5a383cc](https://github.com/joegelman/svg-to-g-slides/commit/5a383cccb749741ca6716c40528ee2ca2a63c897), [07af23d](https://github.com/joegelman/svg-to-g-slides/commit/07af23d992283a537184e55ee8a524857ff58cc7)

## Light mode only. Three instances, max.

Sat, Nov 7, 2026 08:23

Ads are coming. So Cloud Run is capped at three instances. A traffic spike shouldn't turn into a surprise bill.

This whole thing runs on about $10 a month. I'd like to keep it that way.

Also: Reddit's in-app browser forced dark mode on the site and broke it. So now it's light only. `color-scheme: light only`. Done.

Commits: [3670c66](https://github.com/joegelman/svg-to-g-slides/commit/3670c6643ca0e38a9c42852d1df28580f0c85bd8), [7063cab](https://github.com/joegelman/svg-to-g-slides/commit/7063cab16f74a6f3aba4c7978c08d320ac138ce9), [6460522](https://github.com/joegelman/svg-to-g-slides/commit/64605220111429df8b2d8c36b62b5b3949b985f6)

## Roll the film

Sun, Oct 25, 2026 18:07

Final render of the launch film: 18:07. 1080p60 and 2160p60.

The full cut made it all the way to v9 this afternoon.

Six minutes earlier, the extension's splash page became the homepage. Six Lottie loops from the film's scenes: install, drop, recolor, scale, reuse, sign-off.

The old converter moved to [/convert](https://svgslid.es/convert).

Commits: [0317b59](https://github.com/joegelman/svg-to-g-slides/commit/0317b59e251b2f3fe75ad62d8e5a6890fd2c47d0)

## Seven animatics, one night

Tue, Oct 20, 2026 23:04

Voiceover mix locked at 23:04.

Animatic v1 at 23:26. v7 at 01:44.

Somewhere in between, at 23:41: `svgslides_mark_final.svg`. The amber SVG + square.

That's the mark.

## Not everything starts as an SVG

Sun, Aug 2, 2026 18:10

Sometimes all you've got is a PNG.

Back in May I wrote `png_to_svg.sh` to trace them with ImageMagick and potrace. Today it got an AppleScript droplet. Drag PNGs (or a whole folder of them) onto the icon. Get SVGs back.

png_to_svg_droplet.applescript:

```
-- PNG to SVG droplet
-- Drag PNG files (or folders of PNGs) onto the app icon to trace them to SVG.
-- Wraps ~/.local/bin/png_to_svg.sh

property scriptPath : "/Users/joe/.local/bin/png_to_svg.sh"
property toolPath : "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
```

## Live.

Wed, Jul 29, 2026 05:35

SVG ➔ Slides is live on the Google Workspace Marketplace.

The extension's Chrome Web Store listing is up too. [svgslid.es/chrome](https://svgslid.es/chrome) points right at it.

Swapped the site type at 05:35. Overpass for headlines, Verdana for body. Early web 2.0 vibes. The Basecamp lineage.

Barlow Semi Condensed and Inter had a good week.

Commits: [04a49a1](https://github.com/joegelman/svg-to-g-slides/commit/04a49a185abfc1e1dea4012e8035e13a37269540), [7a5e069](https://github.com/joegelman/svg-to-g-slides/commit/7a5e069a6a1fe53a319ccc3fe64e078ad6809ff0)

## Notes from review

Tue, Jul 28, 2026 22:12

Marketplace review came back with two asks. A support page. And the backend listed in `urlFetchWhitelist`.

Easy.

Also set up `svgslid.es/chrome` to redirect to the Web Store listing. Problem: a bare redirect previews as nothing in chat apps. So it's a real page now, with OpenGraph tags and a JavaScript redirect.

The meta refresh lasted seven minutes.

Commits: [c7326db](https://github.com/joegelman/svg-to-g-slides/commit/c7326db6c102a3e4566a4a56b18c66723880a6fc), [2879af7](https://github.com/joegelman/svg-to-g-slides/commit/2879af79d77ae3fc026b0d0a1e4ce65cd6dc2481), [c8fa21f](https://github.com/joegelman/svg-to-g-slides/commit/c8fa21f56d0b7f3e502ae2736035d5aa7fe67ca0), [80e93c4](https://github.com/joegelman/svg-to-g-slides/commit/80e93c4335a5c4683c72037cc12298f005c2b20a)

## Shot list

Sun, Jul 26, 2026 10:24

Planning the launch animations. Three of them: Import. Edit. Reuse.

30 fps. 16:9. One simplified Slides set shared across all three. The demo is the Vacay.com pitch deck, and the file chip reads `vacay_com.svg`.

Every interaction state gets its own layer: cursor, copy cursor, copy badge, selection, drop plus, fill popup, active swatch, snap guide.

## Rejected for... activeTab? (1.0.1)

Fri, Jul 24, 2026 22:53

The Chrome Web Store rejected 1.0.0.

The reason? Requesting `activeTab` without using it.

Fair. It was left over from the popup I cut two days earlier. The extension doesn't call a single `chrome.*` API.

extension/manifest.json · 2be6a46:

```
-  "version": "1.0.0",
+  "version": "1.0.1",
-  "permissions": ["activeTab"],
   "host_permissions": ["https://svg-to-slides-jwxfsrfexq-uc.a.run.app/*"],
```

1.0.1. Back in the queue.

Commits: [2be6a46](https://github.com/joegelman/svg-to-g-slides/commit/2be6a4610a9dd3bcb5ffa8971fd6eec2bb77283c)

## Do one thing. (1.0.0)

Wed, Jul 22, 2026 22:35

Cut the popup. Cut the bulk uploader.

The extension does one thing now: take an SVG you drop on a Slides tab. No toolbar icon. Nothing else.

One purpose is easier for reviewers to approve. And it needs fewer permissions.

Pyodide is bundled right into the extension (about 13 MB), so conversion happens in the page. The server's just the backup.

New icon set for the extension. A yellow SVG mark for the site. Site type in Barlow Semi Condensed and Inter.

Commits: [dd7fcce](https://github.com/joegelman/svg-to-g-slides/commit/dd7fcceb522d32632934d871411386ea237bb252), [fd77279](https://github.com/joegelman/svg-to-g-slides/commit/fd77279d9acbf2f6dd5928b6025ea8482beb4d6b)

## It's the tooltip!

Sat, Jul 18, 2026 10:22

Started a Chrome extension at 09:52.

By 10:22 I'd ditched the plan to find Slides' canvas in the DOM. Placement gets estimated from the window size and Slides' default layout, fitted to 20% of the slide.

True native size was a terrible default anyway. A 16 px icon pastes as a speck. A 2,000 px logo runs right off the slide.

Drag and drop is the whole UI. A capture-phase `drop` listener on `document` grabs .svg files before Slides ever sees them. Every other drop sails through untouched.

A ghost follows your cursor. Click to place. Click again to copy. ⌘V.

Then paste stopped working. For most of the day.

Slides' real paste target is a hidden iframe, `docs-texteventtarget-iframe`. Inside it sits a contenteditable div labeled “Document content.” Focus the iframe from the parent page, and the inner document just sits there on `body`.

You have to reach in and focus the div yourself.

DevTools: Slides' paste target is div[role=textbox][aria-label='Document content'] inside iframe.docs-texteventtarget-iframe (src about:blank).

extension/content.js · dd7fcce:

```
function focusSlidesTextbox(iframeEl) {
  if (!iframeEl || iframeEl.tagName !== 'IFRAME') return false;
  try {
    const innerDoc = iframeEl.contentDocument;
    if (!innerDoc) return false;
    const textbox = innerDoc.querySelector('[contenteditable="true"][role="textbox"]');
    if (!textbox) return false;
    textbox.focus();
    return true;
  } catch (err) {
    console.warn('[svg2slides] focusSlidesTextbox threw:', err);
    return false;
  }
}
```

And then the other shoe dropped. Any visible element the extension added that could take focus broke paste. Including the hint tooltip.

It's the tooltip!

So the UI is cursor states and a tiny HUD now. No buttons.

Two more rules, learned the hard way.

One: the async Clipboard API sticks `web ` in front of custom types. I read one back to make sure. So it can't write the type Slides is listening for.

Two: `execCommand('copy')` only works inside a synchronous user gesture. So the file converts in the page the moment it's dropped. A round trip to the server at click time would close the window.

Diagram: Why conversion runs in the page.

Commits: [753ac3c](https://github.com/joegelman/svg-to-g-slides/commit/753ac3cf6777a3d096f673cf014973adc35fbdf3), [e5f2c0b](https://github.com/joegelman/svg-to-g-slides/commit/e5f2c0bb9dd6dba37dde53cde5890e95dca2d237), [dd7fcce](https://github.com/joegelman/svg-to-g-slides/commit/dd7fcceb522d32632934d871411386ea237bb252)

## ⌘V is the feature

Thu, Jul 16, 2026 07:14

05:09. Drafted the reply to Google's reviewer.

`presentations` is gone from the project entirely. Three scopes left: `presentations.currentonly`, `script.external_request`, `script.container.ui`.

Here's the thing about the add-on: it can't paste for you. Browsers block programmatic paste.

So the dialog has exactly one job. Get you to press ⌘V.

It converts on drop. Focuses Copy. Then shows a green Paste to slide card that stays put until your next keypress.

A card on a timer could vanish before anyone reads it. And that's the one step you can't miss.

Commits: [a9da6a0](https://github.com/joegelman/svg-to-g-slides/commit/a9da6a04815fe7d61e9d80aa8be59763bcf0e9b7), [639357d](https://github.com/joegelman/svg-to-g-slides/commit/639357d9c5d806fe7a42792cb1758f3796114dba), [9444d88](https://github.com/joegelman/svg-to-g-slides/commit/9444d88357784788be3ff85ac905502d098aba81)

## Copies fine, pastes nothing

Thu, Jul 16, 2026 00:42

The payload goes on the clipboard. Slides takes the paste.

And... nothing.

No shape. No error. Not a peep in the console.

Here's how midnight went, by commit:

- 23:58 · matched a native copy harder: dct, ds, cses, sm, autotext_content. a0ad56a
- 00:05 · 4-decimal scale, integer positions. eeeb3b0
- 00:20 · threw all that out for the minimal structure SketchyShapes uses. 1ca72c9
- 00:27 · dropped text/plain, text/html and the clip id. e4c31d6
- 00:42 · flat pathMetadata, plus a missing [1, 1] prefix. 17a0c25

Copying a native capture more faithfully? Wrong direction entirely.

What got me out was [Tikolu/SketchyShapes](https://github.com/Tikolu/SketchyShapes), an open-source converter with a much smaller payload that pastes just fine. Compared the two byte for byte. Path metadata has to be one flat array. And the path record starts with `[1, 1, …]`.

That's it. That was the whole bug.

cloud/slides_clip.py · 17a0c25:

```
     def emit(opcode, pts):
+        # path_metadata is a FLAT array of alternating (opcode, coordCount)
+        # numbers — NOT nested [opcode,count] pairs. Confirmed against a
+        # real working payload: [0,2,1,6,3,12,5,0], not [[0,2],[1,6],...].
         n = 2 * len(pts)
-        if path_metadata and path_metadata[-1][0] == opcode:
-            path_metadata[-1][1] += n
+        if path_metadata and path_metadata[-2] == opcode:
+            path_metadata[-1] += n
         else:
-            path_metadata.append([opcode, n])
+            path_metadata.append(opcode)
+            path_metadata.append(n)
```

Figure: clipboard inspector showing the 261-character payload for calibration-test.svg, path metadata [0,2,1,6,3,12,5,0].

Pasted. A real shape on the slide. Editable.

Huzzah!

Kept going anyway. Thumbnails in the dialog to match Slides' own import picker, one group per SVG, a toolbar icon. Last commit 01:30.

Commits: [1ca72c9](https://github.com/joegelman/svg-to-g-slides/commit/1ca72c9a0995413c69e8477c9526d080bf95b8a0), [e4c31d6](https://github.com/joegelman/svg-to-g-slides/commit/e4c31d6629acbda0fe3969f78c3698608ec49cee), [17a0c25](https://github.com/joegelman/svg-to-g-slides/commit/17a0c25406956224f844ed10720b874ead9bed25), [cf59cce](https://github.com/joegelman/svg-to-g-slides/commit/cf59ccea5291423f4e3d09765ad6752a372d65ea), [eb68113](https://github.com/joegelman/svg-to-g-slides/commit/eb681138b6420c600d48b9dea676b305c77ac4cd)

## Scope denied.

Wed, Jul 15, 2026 22:25

Google refused the full `presentations` scope: “not a supported use case for Full Slides Access APIs.”

The add-on opens a second file, so it needs that scope. Appeal, or find another way in.

There's always another way in.

Copy a shape in Slides and it lands on your clipboard under Slides' own MIME type. As JSON. Paste it back, and Slides rebuilds the shape.

So if the add-on writes that JSON and you paste it, the insert never touches the Slides API at all.

what a native copy carries, as the first encoder mirrored it:

```
'text/plain': ' ',
'text/html': ... '<b style="font-weight:normal;" id="docs-internal-guid-…">' ...,
'application/x-vnd.google-docs-internal-clip-id': str(uuid.uuid4()),
'application/x-vnd.google-docs-drawings-object+wrapped': '{"data": …}'
```

Built `clipboard-inspector.html` to see what's actually in there. A box you paste into, and it dumps every type.

Then calibrated against a native rectangle, 75 × 75 px at the slide's top-left:

cloud/slides_clip.py · 5d15ee8:

```
- EMU_PER_UNIT=30: the Slides-internal position unit, confirmed via a
  controlled experiment — a native 75x75px rectangle placed at the slide's
  true top-left produced widthScale=0.2381 (=23812.5/100000) and x=y=0;
  75px * 9525 EMU/px = 714375 EMU; 714375 / 23812.5 = exactly 30.
```

Diagram: Same file, two routes into the open slide.

23:42. Container crashed on boot. The Dockerfile never copied `slides_clip.py`. Classic.

Commits: [5d15ee8](https://github.com/joegelman/svg-to-g-slides/commit/5d15ee82ca04a295ed0c7d9a731cb396478f5de2), [242d6b6](https://github.com/joegelman/svg-to-g-slides/commit/242d6b64301d29fe8389a838a9ee2f20ddaa8274)

## Seven days

Mon, Jul 6, 2026

Converted files now expire after seven days. A daily job cleans them up.

Files in a Shared Drive can't change owner. So the share message tells people to make a copy.

Per-user OAuth would fix ownership. It would also reopen the whole scope fight.

Not now.

## Shelved.

Wed, Jul 1, 2026

Wrote up `LIBRARY_SPEC.md`. Brand kits in a Slides sidebar. Free, Team and Org tiers. Postgres and GCS behind it.

Shelved it the same day.

None of it matters until the basic insert clears review.

## Skip the line

Mon, Jun 29, 2026

Restricted-scope review takes four to six weeks.

Nope. Withdrew the request and shared test deployments with friends instead.

They can use it now. The review can wait.

## The whole idea is vectors in Slides

Sun, Jun 28, 2026

The web version still ends with a file you have to import. Meh.

Next up: a Slides add-on that drops shapes straight into whatever deck you have open.

There was a simpler option on the table. An image.

Definitely not. The whole idea is vectors in Slides.

For now it goes like this: the add-on sends SVGs to Cloud Run, gets a .pptx back, uploads it to Drive, opens it with `SlidesApp.openById()`, clones the shapes into the current slide, groups them, and sizes them to 25% of the slide height.

It works. But opening a second file means asking for the full `presentations` scope.

Diagram: The June route.

(None of this gets committed until July 15.)

## currentColor, and the letter t

Thu, Jun 4, 2026 14:10

Three bugs and a cleanup.

`fill="currentColor"` went to the color parser and came back `None`. Shape gone. Now it resolves to the inherited fill.

Material Symbols draws its circles with `t`, the smooth quadratic. There was no handler for it, so the pen never moved. Every segment after that landed in the wrong spot.

And the bounding box was counting Bézier control points, which sit outside the curve. The cancel icon's aspect ratio went from 0.78 to a clean 1.0.

Inkscape only runs now when a file has text or a real stroke. On clean fill-only icons it was rearranging stuff that was fine to begin with.

Figure: Six of the /specs samples rerun through the May 17 converter (db87da0), rendered from its .pptx. Top: the source. Bottom: May 17. Strokes fill solid black, arcs flatten to a hairline, the gradient disappears.

Also wrote down why I'm doing any of this, for the site: where there should be crisp icons and logos, there are crunchy PNGs.

Commits: [913041a](https://github.com/joegelman/svg-to-g-slides/commit/913041a2d34c5fd569b3ba066ab9400c3692cd5e), [73b2df5](https://github.com/joegelman/svg-to-g-slides/commit/73b2df585fff89d41e48a8b858243ac4e1e516f1)

## Real SVGs are messy

Wed, Jun 3, 2026 22:04

The first real-world SVGs broke it. Of course they did.

Sixteen commits today. Three of them just say “trigger build.”

Strokes become filled outlines now, so they recolor like everything else. `stroke_to_outline()` samples each segment 20 times, offsets left and right with miter joins (bevel past 4×), and closes the ring. A closed path becomes two rings, and nonzero fill turns that into a donut.

Arcs get converted to cubics first. One per 90° slice.

from the commit messages, 22308eb and 7697851:

```
# stroke_to_outline(): half-width miter offset at each vertex
offset = (n1 + n2) * hw / dot(n1, n1 + n2)

# _arc_to_cubics(): split at 90°, one cubic per slice
α = sin(dθ) · (√(4 + 3·tan²(dθ/2)) − 1) / 3
```

`defs`, `clipPath` and `mask` don't render anymore. Canvas-sized background rectangles get skipped. Gradients make it into the .pptx.

Text and strokes with width go through Inkscape on the server. Nobody has to install a thing.

Commits: [22308eb](https://github.com/joegelman/svg-to-g-slides/commit/22308eb1717c428623a5527dd29df4e210df9e4d), [7697851](https://github.com/joegelman/svg-to-g-slides/commit/7697851cd25a6b524f1b6def182ed8c990c43f39), [09c580f](https://github.com/joegelman/svg-to-g-slides/commit/09c580f655c35e77bfe16ff4f84cab2b2b7a0864), [7b633c9](https://github.com/joegelman/svg-to-g-slides/commit/7b633c91a7bc9c2d41dcfa399a147db6da003027), [2dbc561](https://github.com/joegelman/svg-to-g-slides/commit/2dbc56112d2e939a3c8ca153af8866375e9db4e4)

## Three walls in 80 minutes

Tue, Jun 2, 2026 23:47

Not everyone wants to set up launchd. Fair enough.

So: a web version. FastAPI on Cloud Run. Upload your SVGs, get a Drive link to the .pptx.

First commit at 22:27. Then three walls, one after another:

- The org policy forbids service-account keys. Workload Identity instead. No key file anywhere. 858f0a4
- gcr.io had no repository. The image moved to Artifact Registry. 934fc15
- Uploads failed on quota. Service accounts get no Drive storage, so files go to a Shared Drive. 3baeaad

cloud/drive.py · 3baeaad:

```
-        .create(body=meta, media_body=media, fields="id,webViewLink")
+        .create(body=meta, media_body=media, fields="id,webViewLink",
+                supportsAllDrives=True)
```

Working by 23:47.

Commits: [5097372](https://github.com/joegelman/svg-to-g-slides/commit/50973720af1ce69d41d776dac105ff5cd0a8d39f), [858f0a4](https://github.com/joegelman/svg-to-g-slides/commit/858f0a4af32d126d1e72b21f5aaa389540de56ce), [934fc15](https://github.com/joegelman/svg-to-g-slides/commit/934fc15e2278f3952905c183281de61667b7ba0e), [3baeaad](https://github.com/joegelman/svg-to-g-slides/commit/3baeaad95f787c16bbd733ea9d6d3d9565c70c4a)

## Mac OS 9, briefly

Sun, May 31, 2026

Gave the converter page a Mac OS 9 makeover. ChicagoFLF and all.

Reverted it the next day. Plain CSS. Browser defaults. No logo.

`ChicagoFLF.ttf` is still sitting in `/static`, though. Nothing loads it.

## svgslid.es

Sat, May 30, 2026

svgsuite? Taken. svgenie? Taken.

svgslid.es says exactly what it does. And it was available.

Bought it the same day.

## A folder that makes slides

Sun, May 17, 2026 12:34

Google Slides can't import an SVG.

Paste one in and it lands as a flat picture. Every way around that is a detour: EMF, Google Drawings, Keynote's break-apart. Every. Single. File.

But here's what Slides does keep: custom geometry. Write a .pptx shape as DrawingML ``, and it survives the import as a real, editable shape.

So that's the plan. One `` per SVG path. Let Slides' own importer do the rest.

svg_to_slides.py · db87da0:

```
sp = etree.fromstring(
    f'<p:sp xmlns:p="{_P}" xmlns:a="{_A}">'
    ...
    f'<a:custGeom>'
    f'<a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/>'
    f'<a:rect l="0" t="0" r="r" b="b"/>'
    f'<a:pathLst/>'
    f'</a:custGeom>'
    f'<a:solidFill><a:srgbClr val="{hx}"/></a:solidFill>'
```

OAuth to the Drive API? No thanks. Wrangling cloud and OAuth is a royal pain.

So the trigger is a folder. Drop SVGs in, a launchd job converts them, and the .pptx moves into Drive Desktop's sync folder.

Diagram: Version one, end to end.

Small snag: macOS Sequoia ignored both Folder Actions and launchd's `WatchPaths`. No error. Nothing in the log.

TCC also keeps launchd out of Documents, Desktop and CloudStorage. So the drop folder lives in `~/Library/Application Support`, and the job just checks every five seconds.

watch/com.user.svg-to-slides.plist · db87da0:

```
<key>StartInterval</key>
<integer>5</integer>
<key>ThrottleInterval</key>
<integer>1</integer>
```

First session with Claude Code.

The README is a man page. And seven of today's twelve commits are about the README's icon. Priorities.

Commits: [db87da0](https://github.com/joegelman/svg-to-g-slides/commit/db87da0344d0e3797d6d86d402216121e3750552), [1906099](https://github.com/joegelman/svg-to-g-slides/commit/1906099854130486af7ca4140741ef5e10cace08), [340f3a5](https://github.com/joegelman/svg-to-g-slides/commit/340f3a534c785ce6dc4ab5e11cf79a7b6c65fa5b)
