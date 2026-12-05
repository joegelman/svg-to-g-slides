# Google Slides finally does letter spacing. Most text shouldn’t use it.

*Nov 7, 2026 · svgslid.es blog*

Slides now has a letter spacing control: a toolbar button, four presets and custom values in points. Use it on capitals and big headlines. Leave everything else at 0.

## TL;DR
- Use letter spacing on all caps and large headlines. Leave body text at 0: fonts are already spaced for reading sizes.
- Letter spacing is tracking: the same extra space after every letter in a selection. Kerning and leading are different controls.
- It’s the |A| button next to line spacing, and Format › Text › Letter spacing. Presets are 6, 3, 0 and −1.5. Custom values are in points.
- Google’s Docs help center documented the same control by Oct 12, 2026. The Docs editor didn’t have it when we checked on Nov 7.

People asked for letter spacing in Slides for years, mostly to fix headlines that looked typed rather than set. Now it’s here, and the most useful thing to know is where not to use it.
Slides now has a letter spacing control in the toolbar and in the Format menu. Meraki Theory (https://merakitheory.com/google-slides-letter-spacing), a presentation design agency, wrote about it first, on Oct 18, 2026. Their guide includes a workaround for accounts that don’t have the control yet.

## Letter spacing is tracking, not kerning or leading

Three spacing ideas get confused, and only one of them is new:

- **Tracking** adds or removes the same space after every letter in a selection. This is the new control. Google calls it *letter spacing*.
- **Kerning** adjusts the gap between one specific pair of letters, like *AV*. The font defines it. Slides doesn’t expose it.
- **Leading** is the space between lines. In Slides, that’s the line spacing button next door.

[Figure: Tracking applies to a whole run. Kerning is per pair. Leading is vertical.]

If a brand guide says “track +50”, this is the control it means. The units differ, though. See the next section.

## Where it lives

Select text, or click the edge of a text box to select all of it. The button sits between line spacing and bullets.

[Figure: Toolbar: the |A| button, tooltip “Letter spacing”.]

The same presets are under **Format › Text › Letter spacing**.

[Figure: Format › Text › Letter spacing.]

## Values are points, so small type moves more

Positive values open text up. Negative values pull it in. The four presets cover most jobs:

[Figure: What we use each preset for.]

**Custom spacing** takes any value, including decimals and negatives. The dialog shows no unit, but the value is in points. A fixed amount of space is a bigger share of a small letter than a large one, so +3 on 10 pt type is far more visible than +3 on 60 pt type. Brand guides usually give tracking in thousandths of an em, which scales with the type size. Convert per size instead of copying the number.

[Figure: Custom spacing: type a value, click Apply.]

**Update, Nov 14:** letter spacing survives PDF export exactly, kerning included. We tested 10 fonts at six sizes (https://svgslid.es/blog/letter-spacing-google-slides-pdf-export).

## Where it helps, and where it hurts

**It helps all caps.** Capitals are designed to sit next to lowercase letters. Set on their own, they look cramped. A little space fixes it. This is the best use of the control.

[Figure: All caps at 0 and at +3. The tracked version reads calmer.]

**It helps big headlines, in the other direction.** Display sizes look loose at the default. A small negative value makes a headline look set rather than typed.

[Figure: A display headline at 0 and at −1.5. Subtle up close, obvious from the back of the room.]

The general rule: the bigger the type, the tighter. The smaller, the looser.
It hurts in three places:

- **Body text.** Fonts are already spaced for reading sizes. Tracked paragraphs read more slowly.
- **Fitted text boxes.** Positive values widen every line. Text that fit at 0 can wrap differently or spill out of its box.
- **Mixed values.** Three slightly different spacings on three slides look like mistakes. Pick one value per role.

Check the result in Present mode. Spacing that looks right at 50% zoom can look different full screen.

## Step by step

- Select the text, or click the edge of a text box to select all of it.
- Click **Letter spacing** (**|A|**) in the toolbar, or go to **Format › Text › Letter spacing**.
- Pick **6**, **3**, **0** or **−1.5**.
- Or choose **Custom spacing**, enter a value and click **Apply**.
- To reset, select the text and choose **0**.

## Docs is probably next

Four pieces of evidence, none of them an announcement:
**1. The Docs help center already explains it.** Google’s Docs article Change how paragraphs & fonts look (https://support.google.com/docs/answer/1663349) has an “Adjust letter spacing” section. It covers text, text boxes and tables, with the same toolbar button and menu path as Slides.

[Figure: The new section in the Docs help article.]

**2. The section is new.** The Wayback Machine shows it missing on Oct 5, 2026 (https://web.archive.org/web/20261005194616/https://support.google.com/docs/answer/1663349?rd=1&visit_id=639268263719815361-3052973569) and present on Oct 12, 2026 (https://web.archive.org/web/20261012192940/https://support.google.com/docs/answer/1663349?hl=enGoogle:). July, August and September captures don’t have it either. (All captures (https://web.archive.org/web/2026*/https://support.google.com/docs/answer/1663349*).)

[Figure: Same article, one week apart.]

**3. The editor doesn’t have it yet.** On Nov 7, 2026, **Format › Text** in Docs still stopped at Size and Capitalization. Help articles often go up before a staged rollout reaches everyone.

[Figure: Google Docs on Nov 7, 2026: no letter spacing in the menu.]

**4. Precedent.** When Google added custom line spacing in 2019, it shipped to Docs and Slides together (https://workspaceupdates.googleblog.com/2019/09/line-spacing-docs-slides.html).
That’s a strong signal, not a promise. We haven’t found a Workspace Updates announcement. We’ll update this post when Docs gets the button.

## What we have tested

- **In Slides, Nov 7, 2026:** the toolbar button, the menu path, the four presets and the custom dialog, as shown in the figures.
- **In Docs, Nov 7, 2026:** the Format › Text menu, without the control.
- **Nov 14, 2026:** PDF export (https://svgslid.es/blog/letter-spacing-google-slides-pdf-export), 10 fonts at six sizes.

## Rules of thumb

- **Open up capitals.** +3 for eyebrows and labels set in all caps.
- **Tighten display headlines.** −1.5 at large sizes, never on body text.
- **Set one value per role.** Then check line breaks in Present mode.
