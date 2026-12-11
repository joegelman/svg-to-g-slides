"""Font files and text measurement.

Google Fonts come from the Fontsource packages on the npm registry (one tarball per family, cached),
read with fontTools for glyph advances and line height. Fonts that aren't on Google Fonts (Verdana,
Georgia, …) are measured with a stand-in's glyph widths scaled to their average width from the
Capsize metrics in data/fonts.json, with a wider safety margin.

Line height matches Google Slides: 100% line spacing is the hhea ascender − descender + line gap
(Inter at 14 pt: 16.8 pt per line, measured in a Slides PDF export).
"""
import io
import json
import os
import re
import tarfile
import threading
import urllib.request
from functools import lru_cache
from pathlib import Path

from . import fonts as F

REGISTRY = "https://registry.npmjs.org"
CACHE = Path(os.environ.get("DECK_FONT_CACHE") or Path.home() / ".cache" / "svgslides-fonts")
MAX_TARBALL = 40_000_000
WEIGHT_NAMES = {100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium",
                600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}
STAND_IN = {"serif": "Tinos", "monospace": "Cousine", "display": "Arimo", "handwriting": "Arimo", "sans-serif": "Arimo"}
_lock = threading.Lock()


@lru_cache(maxsize=1)
def _catalog():
    return F.catalog()


def font_id(family):
    return re.sub(r"[^a-z0-9]+", "-", family.lower()).strip("-")


def _get(url, limit):
    req = urllib.request.Request(url, headers={"User-Agent": "svgslid.es-deck/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read(limit + 1)
    if len(data) > limit:
        raise OSError(f"{url} is larger than {limit} bytes")
    return data


def _download(family):
    """Fetch the family's Fontsource tarball and keep its latin woff2 files."""
    fid = font_id(family)
    meta = json.loads(_get(f"{REGISTRY}/@fontsource%2f{fid}/latest", 2_000_000))
    tgz = _get(meta["dist"]["tarball"], MAX_TARBALL)
    out = CACHE / fid
    out.mkdir(parents=True, exist_ok=True)
    pat = re.compile(rf"package/files/{re.escape(fid)}-latin-(\d+)-(normal|italic)\.woff2$")
    n = 0
    with tarfile.open(fileobj=io.BytesIO(tgz), mode="r:gz") as tf:
        for m in tf.getmembers():
            g = pat.match(m.name)
            if g and m.isfile():
                (out / f"{g.group(1)}-{g.group(2)}.woff2").write_bytes(tf.extractfile(m).read())
                n += 1
    (out / "ok").write_text(meta.get("version", ""))
    return n


def font_path(family, weight=400, italic=False):
    """Path of a cached latin woff2 for a Google Fonts family, nearest weight; None if unavailable."""
    if family.lower() not in _catalog()[0]:
        return None
    fid = font_id(family)
    d = CACHE / fid
    with _lock:
        if not (d / "ok").exists():
            try:
                _download(family)
            except Exception:  # noqa: BLE001 - offline or not on Fontsource: fall back to estimates
                return None
    style = "italic" if italic else "normal"
    have = sorted(int(p.name.split("-")[0]) for p in d.glob(f"*-{style}.woff2"))
    if not have and italic:
        return font_path(family, weight, False)
    if not have:
        return None
    w = min(have, key=lambda x: (abs(x - weight), -x))
    return d / f"{w}-{style}.woff2"


class Face:
    """Advance widths (em) by character, line height and cap height of one font file."""

    def __init__(self, path=None, scale=1.0, exact=True, name=""):
        from fontTools.ttLib import TTFont
        f = TTFont(str(path), lazy=True)
        upm = f["head"].unitsPerEm
        cmap = f.getBestCmap()
        hmtx = f["hmtx"].metrics
        self.adv = {cp: hmtx[g][0] / upm * scale for cp, g in cmap.items() if g in hmtx}
        self.default = self.adv.get(ord("n"), 0.55) or 0.55
        hh = f["hhea"]
        self.line = (hh.ascent - hh.descent + hh.lineGap) / upm
        self.ascent = hh.ascent / upm
        os2 = f["OS/2"] if "OS/2" in f else None
        self.cap = (getattr(os2, "sCapHeight", 0) or 0.7 * upm) / upm
        self.exact = exact
        self.name = name
        self.kern = _kerning(f, cmap, upm * 1.0 / scale) if exact else {}
        f.close()

    def width(self, text, size, tracking=0.0):
        """Width in points of a single line at size (pt), with letter spacing in points and pair kerning."""
        a, k = self.adv, self.kern
        w = sum(a.get(ord(c), self.default) for c in text)
        if k:
            w += sum(k.get(text[i:i + 2], 0.0) for i in range(len(text) - 1))
        return w * size + tracking * len(text)


KERN_CHARS = "".join(chr(c) for c in range(32, 127)) + "\u2018\u2019\u201c\u201d\u2013\u2014\u2026\u00e9"


def _kerning(f, cmap, upm):
    """Pair kerning (em) between printable characters from GPOS 'kern' (pair adjustment, formats 1 and 2)."""
    if "GPOS" not in f:
        return {}
    gpos = f["GPOS"].table
    if not gpos.FeatureList or not gpos.LookupList:
        return {}
    lookups = set()
    for fr in gpos.FeatureList.FeatureRecord:
        if fr.FeatureTag == "kern":
            lookups.update(fr.Feature.LookupListIndex)
    glyph = {c: cmap.get(ord(c)) for c in KERN_CHARS if cmap.get(ord(c))}
    by_glyph = {}
    for c, g in glyph.items():
        by_glyph.setdefault(g, []).append(c)
    out = {}
    for li in sorted(lookups):
        lk = gpos.LookupList.Lookup[li]
        subs = lk.SubTable
        if lk.LookupType == 9:
            subs = [st.ExtSubTable for st in subs]
        for st in subs:
            if getattr(st, "LookupType", 2) != 2 or not hasattr(st, "Format"):
                continue
            cov = st.Coverage.glyphs
            if st.Format == 1:
                for i, g1 in enumerate(cov):
                    if g1 not in by_glyph:
                        continue
                    for pvr in st.PairSet[i].PairValueRecord:
                        if pvr.SecondGlyph in by_glyph and pvr.Value1 is not None:
                            v = getattr(pvr.Value1, "XAdvance", 0) or 0
                            if v:
                                for a in by_glyph[g1]:
                                    for b in by_glyph[pvr.SecondGlyph]:
                                        out.setdefault(a + b, v / upm)
            elif st.Format == 2:
                c1 = st.ClassDef1.classDefs if st.ClassDef1 else {}
                c2 = st.ClassDef2.classDefs if st.ClassDef2 else {}
                covset = set(cov)
                for g1, cs1 in by_glyph.items():
                    if g1 not in covset:
                        continue
                    row = st.Class1Record[c1.get(g1, 0)].Class2Record
                    for g2, cs2 in by_glyph.items():
                        rec = row[c2.get(g2, 0)]
                        v = getattr(rec.Value1, "XAdvance", 0) or 0 if rec.Value1 is not None else 0
                        if v:
                            for a in cs1:
                                for b in cs2:
                                    out.setdefault(a + b, v / upm)
    return out


@lru_cache(maxsize=64)
def face(family, weight=400, italic=False):
    """A Face for any family: the real file for Google Fonts, a scaled stand-in for the rest."""
    p = font_path(family, weight, italic)
    if p:
        return Face(p, name=f"{family} {weight}")
    google, system = _catalog()
    m = system.get(family.lower()) or google.get(family.lower()) or {}
    stand = STAND_IN.get(m.get("cat"), "Arimo")
    sp = font_path(stand, weight, italic)
    if not sp:
        raise OSError(f"No font file for {family} or its stand-in {stand} (offline?)")
    sm = google.get(stand.lower()) or {}
    scale = (m["w"] / sm["w"]) if m.get("w") and sm.get("w") else 1.0
    fc = Face(sp, scale=scale, exact=False, name=f"{family} {weight} (est. from {stand})")
    if m.get("asc") and m.get("desc") is not None:
        fc.line = m["asc"] + abs(m["desc"])
    return fc


def run_font(family, weight):
    """The font name and bold flag to write on a run so Slides picks this weight.
    Slides reads "Overpass SemiBold" as Overpass at weight 600; 700 is the family with bold on."""
    if weight == 700:
        return family, True
    if weight == 400 or weight not in WEIGHT_NAMES:
        return family, weight > 600
    return f"{family} {WEIGHT_NAMES[weight]}", False


def install_for_render(families, dest=Path.home() / ".local/share/fonts/svgslides"):
    """Copy cached font files where LibreOffice finds them, as TTF (it reads woff2 poorly)."""
    from fontTools.ttLib import TTFont
    dest.mkdir(parents=True, exist_ok=True)
    n = 0
    for fam, weights in families.items():
        for w in weights:
            for it in (False, True):
                p = font_path(fam, w, it)
                if not p:
                    continue
                out = dest / f"{font_id(fam)}-{p.stem}.ttf"
                if not out.exists():
                    f = TTFont(str(p))
                    f.flavor = None
                    f.save(str(out))
                    n += 1
    return n
