# unslop

This folder catalogs the tells that make a deck read as machine-made. Each tell has its sources, the detectors that find it and a fix. `build_deck` and `check_deck` report the tells, the `unslop` tool checks slides or copy against them, and `get_presentation_skill` lists them so the writer avoids them up front.

## Adding a source

1. Add an entry to `sources.json` with these fields:
   - `id`, `title`, `kind` (video, article, house, review) and `added` (YYYY-MM-DD).
   - `url` if there is one, and `provided_by`.
   - `method`: how the source reached its findings.
   - `findings` and `remedies`, paraphrased. Never paste the transcript or article text here.
2. For each finding:
   - If it confirms an existing tell, add the source's id to that tell's `sources`. Widen its patterns or phrases if the source names new wording.
   - If it is new, add a tell to `tells.json` with `id`, `name`, `category` (text, tone, structure, density or visual), `tell`, `fix`, `detect` and `sources`. Add `severity: "warn"` only for defects. A warn finding also lands in the build warnings.
3. Run `python3 deck/test/test_unslop.py`. Add a made-up positive example and a negative one for any new detector.

## Detectors

| kind | Reads | Parameters |
|---|---|---|
| `pattern` | Titles (`where: titles`) or all copy | `patterns`: name → regex, case-insensitive |
| `phrases` | All copy | `phrases`: whole-word matches |
| `field_share` | Content slides with any of `fields` set | `max_share`, `min_slides` (default 4) |
| `layout_share` | Content slides using any of `layouts` | `max_share`, `min_slides` |
| `count_share` | Slides with parallel items that have exactly `count` items | `max_share`, `min_slides` (default 3) |
| `fields_all` | Slides with all of `fields` | none |
| `restatement` | A lead or subtitle that shares at least `min_overlap` of the title's words | `fields`, `min_overlap` |
| `geometry` | The laid-out slide: `text_overlap`, `off_slide`, `pill_label`, `accent_edge` | none |

The share thresholds are ours to tune as more samples come in. The sources don't set them.

A new detector kind needs a function in `__init__.py`, plus an entry in `KINDS` (or `CHECKS` for geometry).
