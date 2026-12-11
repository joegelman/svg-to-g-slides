"""Grid and type sizing for slides, after Müller-Brockmann (Grid Systems in Graphic Design, 1981) and
Vignelli (The Vignelli Canon, 2010), adapted to a 16:9 slide read on a screen.

Rules taken from them:
- One grid for type and pictures. Fields are separated by an interval of one line of body text
  (Brockmann: one, two or more lines; Vignelli: gutters about one line of type). Pictures, charts and
  tables take 1, 2, 3 or 4 fields.
- Field heights and all leadings are whole multiples of a baseline unit, so type of every size
  "hangs from the ruler" and lines up across columns.
- Columns: Vignelli divides the type area into 2 to 6 columns and 4, 6, 8 or more horizontal modules;
  Brockmann's systems run from 8 to 32 fields. The default here is 6 × 4 = 24 fields, with each column
  split in two (12 columns) for finer placement; 12, 6, 4, 3 and 2 columns all nest exactly.
- Narrow outside margins (Vignelli: tension between content and edge).
- Restraint in sizes (Vignelli: no more than two sizes per page; headings about twice the body; subheads
  at body size in bold). The "canon" type system has four sizes for a whole deck plus a caption size.
- Line length: about 7 to 10 words for running text. A column's body size follows from that.

Everything is in points. A Grid draws itself as SVG (to paste onto any slide) or as elements for
pptx_out (Slides guides for a deck, or an editable group of shapes on a slide).
"""
import math
from dataclasses import dataclass, field

AVG_EM = 0.5          # average advance of running text, in em (Inter, Overpass, Arimo: 0.47 to 0.53)
CHARS_PER_WORD = 6    # five letters and a space
GUIDE = "#FF2D78"      # guide color, like a layout program's: thin, saturated, obviously not content
GUIDE_LIGHT = "#FFC2D6"


def snap(x, unit):
    return round(x / unit) * unit


def ceil_to(x, unit):
    return math.ceil(x / unit - 1e-9) * unit


def leading(size, unit=6, ratio=1.3, half=False):
    """Leading for a size on the baseline: size × ratio rounded to the nearest whole unit, never tighter
    than 1.12 × size for text up to 30 pt (headlines and display sizes can go to 1.0). With half, text smaller
    than the body steps in half units, so every second line lands on the baseline (Brockmann's captions)."""
    step = unit / 2 if half else unit
    lead = max(step, round(size * ratio / step) * step)
    floor = size * (1.12 if size <= 30 else 1.0)
    while lead < floor - 1e-6:
        lead += step
    return lead


def canon_sizes(body=18, display_max=72, minimum=11):
    """The Vignelli-style type system: body; headline twice the body; display four times (capped);
    subheads at body size (set them bold); small and caption for notes, sources and dense exhibits.
    Same keys as theme.type_scale(), so every layout can use it."""
    b = round(body)
    return {"display": min(4 * b, display_max), "title": 2 * b, "heading": round(1.5 * b), "subheading": b,
            "body": b, "small": max(minimum, round(b * 7 / 9)), "caption": max(minimum, round(b * 2 / 3))}


def body_for_measure(width, words=(5, 10), em=AVG_EM, sizes=(24, 22, 20, 18, 16, 14, 12)):
    """Largest size from `sizes` at which a column `width` pt wide holds at least words[0] words per line.
    Running text reads best at 7 to 10 words a line; slide text is short, and short texts tolerate a
    shorter measure, so the default floor is 5 words."""
    for s in sizes:
        if width / (s * em) >= words[0] * CHARS_PER_WORD:
            return s
    return sizes[-1]


@dataclass
class Grid:
    width: float = 720
    height: float = 405
    body: float = 18
    unit: float = 6                 # baseline unit: every leading and field height is a multiple
    line: float = 24                # one line of body text (leading); intervals are counted in lines
    columns: int = 12
    rows: int = 4
    gutter_lines: float = 1.0       # horizontal space between columns, in lines
    interval_lines: float = 1.0     # vertical space between fields, in lines
    margin: dict = field(default_factory=dict)   # top, right, bottom, left
    col_w: float = 0
    row_h: float = 0
    name: str = ""

    # ------------------------------------------------------------ construction
    @classmethod
    def make(cls, width=720, height=405, body=18, unit=None, columns=12, rows=4, gutter_lines=1.0,
             interval_lines=1.0, margin_lines=1.5, body_ratio=1.3):
        """Solve a grid: the line is the body leading snapped to the unit; margins are margin_lines
        lines; the field height is the largest multiple of the unit that fits `rows` fields and their
        intervals in the type area. Leftover height goes to the bottom margin (top margins stay
        narrow, so titles hang from the same line on every slide)."""
        unit = unit or (6 if width <= 1000 else 8)
        line = leading(body, unit, body_ratio)
        g = cls(width=width, height=height, body=body, unit=unit, line=line, columns=columns, rows=rows,
                gutter_lines=gutter_lines, interval_lines=interval_lines)
        side = ceil_to(margin_lines * line, unit)
        top = side
        gut, itv = g.gutter, g.interval
        g.col_w = (width - 2 * side - (columns - 1) * gut) / columns
        avail = height - top - side
        h = math.floor((avail - (rows - 1) * itv) / rows / unit) * unit
        g.row_h = max(unit, h)
        bottom = height - top - (rows * g.row_h + (rows - 1) * itv)
        g.margin = {"top": top, "right": side, "bottom": bottom, "left": side}
        g.name = f"{columns} × {rows} · {g.line:g} pt line · {unit:g} pt baseline"
        return g

    @classmethod
    def for_theme(cls, theme, rows=4, columns=None):
        g = theme.get("grid") or {}
        body = theme.get("type", {}).get("sizes", {}).get("body", 18)
        ratio = theme.get("type", {}).get("line_height", {}).get("body", 1.3)
        return cls.make(g.get("width", 720), g.get("height", 405), body=body, columns=columns or g.get("columns", 12),
                        rows=g.get("rows", rows), body_ratio=min(1.5, max(1.15, ratio)),
                        gutter_lines=g.get("gutter_lines", 1.0), interval_lines=g.get("interval_lines", 1.0),
                        margin_lines=g.get("margin_lines", 1.5))

    # ------------------------------------------------------------ measures
    @property
    def gutter(self):
        return ceil_to(self.gutter_lines * self.line, self.unit) if self.gutter_lines else 0

    @property
    def interval(self):
        return ceil_to(self.interval_lines * self.line, self.unit) if self.interval_lines else 0

    @property
    def area(self):
        m = self.margin
        return m["left"], m["top"], self.width - m["left"] - m["right"], self.height - m["top"] - m["bottom"]

    @property
    def fields(self):
        return self.columns * self.rows

    def col(self, start, span=1):
        """x and width of `span` columns from column `start` (0-based)."""
        x = self.margin["left"] + start * (self.col_w + self.gutter)
        return x, span * self.col_w + (span - 1) * self.gutter

    def row(self, start, span=1):
        y = self.margin["top"] + start * (self.row_h + self.interval)
        return y, span * self.row_h + (span - 1) * self.interval

    def field(self, col, row, colspan=1, rowspan=1):
        x, w = self.col(col, colspan)
        y, h = self.row(row, rowspan)
        return x, y, w, h

    def snap_y(self, y, up=False):
        """Next baseline at or below y (or above, with up)."""
        return (math.floor if up else math.ceil)((y - 1e-6) / self.unit) * self.unit

    def leading(self, size, ratio=None):
        if ratio is None:
            ratio = 1.3 if size <= self.body * 1.2 else 1.12
        return leading(size, self.unit, ratio, half=size < self.body - 0.01)

    def body_for(self, width, words=(5, 10)):
        return body_for_measure(width, words)

    def nests(self):
        """Column counts that nest exactly in this grid."""
        return [n for n in (1, 2, 3, 4, 6, 12) if self.columns % n == 0]

    def span_for(self, n):
        """Columns per part when the type area is split into n equal parts on this grid (None if it isn't exact)."""
        return self.columns // n if self.columns % n == 0 else None

    def to_dict(self):
        x, y, w, h = self.area
        return {
            "name": self.name, "width": self.width, "height": self.height, "unit": self.unit, "line": self.line,
            "body": self.body, "columns": self.columns, "rows": self.rows, "fields": self.fields,
            "gutter": self.gutter, "interval": self.interval, "margin": self.margin,
            "column_width": round(self.col_w, 3), "row_height": self.row_h, "type_area": [x, y, w, h],
            "columns_x": [round(self.col(i)[0], 3) for i in range(self.columns)],
            "rows_y": [self.row(i)[0] for i in range(self.rows)],
            "nests": self.nests(),
        }

    def check(self):
        """Findings against the two books' rules (not errors: slides aren't books)."""
        out = []
        fields = (self.columns // 2 if self.columns >= 8 else self.columns) * self.rows
        if not 8 <= fields <= 32:
            out.append(f"{fields} fields: Brockmann's systems run from 8 to 32.")
        if self.row_h % self.unit:
            out.append("Field height isn't a whole number of baseline units.")
        if self.interval < self.line - 0.01:
            out.append("Field interval is less than one line of body text.")
        if self.margin["bottom"] - self.margin["top"] > 2 * self.line:
            out.append(f"Bottom margin is {self.margin['bottom'] - self.margin['top']:g} pt deeper than the top: try another row count.")
        return out

    # ------------------------------------------------------------ drawing
    def lines(self, show=("margins", "columns", "rows")):
        """Guide geometry: rectangles (x, y, w, h, weight, color) and lines (x1, y1, x2, y2, weight, color)."""
        rects, lines = [], []
        x0, y0, w0, h0 = self.area
        if "baseline" in show or "units" in show:
            step = self.unit if "units" in show else self.line
            y = self.margin["top"] + step
            while y < y0 + h0 - 0.01:
                lines.append((x0, y, x0 + w0, y, 0.25, GUIDE_LIGHT))
                y += step
        if "columns" in show:
            for i in range(self.columns):
                x, w = self.col(i)
                rects.append((x, y0, w, h0, 0.5, GUIDE))
        if "rows" in show:
            for r in range(self.rows):
                y, h = self.row(r)
                rects.append((x0, y, w0, h, 0.5, GUIDE))
        if "margins" in show:
            rects.append((x0, y0, w0, h0, 1.0, GUIDE))
        return rects, lines

    def guides(self, show=("margins", "columns", "rows")):
        """The same geometry as Slides guides: x positions for vertical guides, y for horizontal ones (pt)."""
        rects, lines = self.lines(show)
        xs, ys = set(), set()
        for x, y, w, h, _, _ in rects:
            xs |= {round(x, 2), round(x + w, 2)}
            ys |= {round(y, 2), round(y + h, 2)}
        for _, y, _, _, _, _ in lines:
            ys.add(round(y, 2))
        return sorted(xs), sorted(ys)

    def svg(self, show=("margins", "columns", "rows")):
        rects, lines = self.lines(show)
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width:g} {self.height:g}" '
                 f'width="{self.width:g}" height="{self.height:g}">']
        for x, y, w, h, sw, c in rects:
            parts.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="none" stroke="{c}" stroke-width="{sw}"/>')
        for x1, y1, x2, y2, sw, c in lines:
            parts.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{sw}"/>')
        parts.append("</svg>")
        return "".join(parts)

    def element(self, show=("margins", "columns", "rows")):
        """A pptx_out element: the grid as one named group of thin guides, editable and deletable."""
        rects, lines = self.lines(show)
        return {"kind": "grid", "rects": rects, "lines": lines, "name": f"Grid · {self.name}"}


def type_table(grid, sizes):
    """Each size with its leading on the grid's baseline: what a style page would list."""
    out = {}
    for k, s in sizes.items():
        ratio = 1.3 if s <= grid.body * 1.2 else 1.12
        out[k] = {"size": s, "leading": grid.leading(s, ratio), "lines": grid.leading(s, ratio) / grid.unit}
    return out
