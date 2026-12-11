"""Write a theme and laid-out slides to a .pptx that Google Slides imports cleanly.

Rules from the fidelity probe (claude/deck-pipeline.md):
- every layout placeholder gets a full position (x, y, width, height);
- no default shape style (it carries a theme shadow) and a theme with no shadow effects;
- tables get explicit fills (none yet: tables are drawn as shapes and text);
- colors are theme slots, written as dk1/lt1/dk2/lt2/accent1-6/hlink, never tx2/bg2 (Slides swaps those);
- text sizes are fitted here: Slides doesn't apply shrink-on-overflow on import;
- weights other than 400/700 are written as "Family SemiBold" etc., which Slides maps to the weight;
- uppercase is written as uppercase text, not as a caps attribute.

Theme ties (import probes, Dec 11; claude/grid-guides-theme-fonts.md). Slides keeps a run tied to the master's
font only when all of these hold, else it stamps the font on the run and a theme change no longer reaches it:
- the text sits in a placeholder that exists on the slide's own layout (plain text boxes are always stamped);
- the run has an <a:rPr> (with no rPr Slides stamps every property) and no <a:latin> in it;
- the font isn't set on the layout placeholder either (that pins it to the layout).
So every text element is a placeholder: each slide gets a layout of its own (shared when the geometry matches)
with a body placeholder per text element, idx from 20 up (10-12 are date, footer and slide number). Runs in the
master's family carry size, colour and bold only. Fonts live once, on the master, as +mj-lt / +mn-lt.
Known limit: bullet glyphs keep their font (Slides stamps it on import, probe 4).
Grid guides are written as Slides' own guides (p15:sldGuideLst in presentation.xml, mirrored in viewProps),
which Slides imports and exports unchanged. They are deck-wide in Slides.
"""
import copy
import hashlib
import io
import re
import tempfile
from functools import lru_cache
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.opc.constants import CONTENT_TYPE as CT
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.parts.slide import SlideLayoutPart
from pptx.util import Emu, Pt

from . import color as C
from . import theme as T
from .fontfiles import face, run_font
from .fit import Style

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
P15 = "http://schemas.microsoft.com/office/powerpoint/2012/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
GUIDE_EXT = "{EFAFB233-063F-42B5-8137-9DF3F51BA10A}"
FIRST_IDX = 20   # body placeholders for text elements; 10-12 are date, footer, slide number
EMU = 12700
SLOT = {"text": "tx1", "background": "bg1", "text2": "dk2", "background2": "lt2", "link": "hlink",
        **{f"accent{i}": f"accent{i}" for i in range(1, 7)}, "white": "lt1"}
LAYOUTS = {  # our name → default-template layout it is made from
    "Cover": "Title Slide", "Title and Body": "Title and Content", "Section": "Section Header",
    "Two Column": "Two Content", "Title Only": "Title Only", "Blank": "Blank",
}


def emu(pt):
    return int(round(pt * EMU))


def _el(tag, **attrs):
    ns, name = tag.split(":")
    e = etree.Element(qn(tag))
    for k, v in attrs.items():
        e.set(k, str(v))
    return e


def _sub(parent, tag, **attrs):
    e = _el(tag, **attrs)
    parent.append(e)
    return e


class Deck:
    def __init__(self, theme):
        self.theme = theme
        self.hex = T.to_scheme(theme)
        self.prs = Presentation()
        g = theme["grid"]
        self.W, self.H = g["width"], g["height"]
        self.prs.slide_width, self.prs.slide_height = Emu(emu(self.W)), Emu(emu(self.H))
        self.fonts = theme["fonts"]
        self.title_size = theme["type"]["sizes"]["title"]
        self.emphasis = ("text2", "background")  # set by build() from layouts.Ctx.emphasis()
        self.guides = None          # (xs, ys) in pt: written as Slides guides by save()
        self._layouts = {}          # geometry signature → slide layout made for it
        self.ties = {"tied": 0, "pinned": 0, "why": set()}
        self._theme_xml()

    # ------------------------------------------------------------ colors and fonts
    def color_xml(self, parent, c):
        """Append <a:schemeClr> for a theme role, <a:srgbClr> for a hex."""
        if c in SLOT:
            _sub(parent, "a:schemeClr", val=SLOT[c])
        else:
            hx = (C.parse(c) or ("#000000", 1))[0]
            _sub(parent, "a:srgbClr", val=hx.lstrip("#").upper())

    def hexof(self, c):
        m = {"text": "dk1", "background": "lt1", "text2": "dk2", "background2": "lt2", "link": "hlink", "white": "lt1"}
        if c in SLOT:
            return self.hex[m.get(c, c)]
        return (C.parse(c) or ("#000000", 1))[0]

    def style(self, role, size=None, weight=None):
        """A fit.Style for a font role (heading/body) from the theme."""
        f = self.fonts["heading" if role == "heading" else "body"]
        t = self.theme["type"]
        key = "heading" if role == "heading" else "body"
        return Style(family=f["family"], weight=weight or f.get("weight", 400),
                     size=size or t["sizes"]["body"], lh=t["line_height"][key],
                     tracking=t["tracking"].get(key, 0.0) if t.get("tracking") else 0.0,
                     case=(t.get("heading_case") if role == "heading" else "none") or "none",
                     bold_weight=max(700, f.get("weight", 400)))

    # ------------------------------------------------------------ theme, master, layouts
    def _theme_xml(self):
        master = self.prs.slide_master
        part = master.part.part_related_by(RT.THEME)
        root = etree.fromstring(part.blob)
        ns = {"a": A}
        root.set("name", self.theme.get("name") or "Theme")
        cs = root.find(".//a:clrScheme", ns)
        cs.set("name", self.theme.get("name") or "Theme")
        for key, val in self.hex.items():
            el = cs.find(f"a:{key}", ns)
            for c in list(el):
                el.remove(c)
            etree.SubElement(el, f"{{{A}}}srgbClr").set("val", val.lstrip("#").upper())
        fs = root.find(".//a:fontScheme", ns)
        fs.set("name", self.theme.get("name") or "Theme")
        fs.find("a:majorFont/a:latin", ns).set("typeface", self.fonts["heading"]["family"])
        fs.find("a:minorFont/a:latin", ns).set("typeface", self.fonts["body"]["family"])
        # No shadows or bevels: Slides renders theme effects that LibreOffice ignores.
        esl = root.find(".//a:effectStyleLst", ns)
        for es in list(esl):
            esl.remove(es)
        for _ in range(3):
            es = etree.SubElement(esl, f"{{{A}}}effectStyle")
            etree.SubElement(es, f"{{{A}}}effectLst")
        part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

    def build_master(self, title_size, geometry):
        """Master styles and our six layouts with explicit placeholder geometry.
        geometry: {"title": (x, y, w, h), "body": (...), "cover_title": ..., "cover_sub": ..., "section_title": ...,
        "section_sub": ..., "col1": ..., "col2": ...}"""
        self.title_size = title_size
        prs, master = self.prs, self.prs.slide_master
        m = self.theme["grid"]["margin"]
        foot = {"dt": (m, self.H - 26, 160, 14), "ftr": (self.W / 2 - 120, self.H - 26, 240, 14),
                "sldNum": (self.W - m - 60, self.H - 26, 60, 14)}
        # master background
        csld = master._element.find(qn("p:cSld"))
        for bg in csld.findall(qn("p:bg")):
            csld.remove(bg)
        csld.insert(0, self._bg_xml("background"))
        self._place_all(master, geometry, foot)
        self._text_styles(master, title_size)
        keep = {v: k for k, v in LAYOUTS.items()}
        for lay in list(prs.slide_layouts):
            if lay.name not in keep:
                prs.slide_layouts.remove(lay)
        for lay in prs.slide_layouts:
            new = keep[lay.name]
            lay._element.find(qn("p:cSld")).set("name", new)
            g = dict(geometry)
            if new == "Cover":
                g.update(title=geometry["cover_title"], subTitle=geometry["cover_sub"])
            elif new == "Section":
                g.update(title=geometry["section_title"], body=geometry["section_sub"])
                lc = lay._element.find(qn("p:cSld"))
                lc.insert(0, self._bg_xml(self.emphasis[0]))
            elif new == "Two Column":
                g.update(body=geometry["col1"], body2=geometry["col2"])
            self._place_all(lay, g, foot, layout=new)
        return {k: next(l for l in prs.slide_layouts if l.name == k) for k in LAYOUTS}

    def _bg_xml(self, role):
        bg = _el("p:bg")
        pr = _sub(bg, "p:bgPr")
        sf = _sub(pr, "a:solidFill")
        self.color_xml(sf, role)
        _sub(pr, "a:effectLst")
        return bg

    def _place_all(self, owner, g, foot, layout=None):
        bodies = 0
        for sp in owner.placeholders:
            t = sp.placeholder_format.type
            name = str(t).split(".")[-1].split(" ")[0]
            key = {"TITLE": "title", "CENTER_TITLE": "title", "SUBTITLE": "subTitle", "BODY": "body", "OBJECT": "body",
                   "DATE": "dt", "FOOTER": "ftr", "SLIDE_NUMBER": "sldNum"}.get(name)
            if key == "body":
                bodies += 1
                key = "body2" if bodies == 2 else "body"
            box = foot.get(key) or g.get(key)
            if not box:
                continue
            x, y, w, h = box
            sp.left, sp.top, sp.width, sp.height = Emu(emu(x)), Emu(emu(y)), Emu(emu(w)), Emu(emu(h))
            bp = sp._element.find(qn("p:txBody")).find(qn("a:bodyPr"))
            for k in ("lIns", "tIns", "rIns", "bIns"):
                bp.set(k, "0")
            bp.set("anchor", "b" if (layout == "Cover" and key == "title") or (layout == "Section" and key == "title") else "t")
            big = self.theme["type"]["sizes"]["display"]
            sub = self.theme["type"]["sizes"]["subheading"]
            if layout == "Section":
                self._ph_style(sp, self.emphasis[1], big if key == "title" else sub)
            elif layout == "Cover" and key in ("title", "subTitle"):
                self._ph_style(sp, "text" if key == "title" else "text2", big if key == "title" else sub)

    def _ph_style(self, sp, role, size=None):
        lst = sp._element.find(qn("p:txBody")).find(qn("a:lstStyle"))
        for c in list(lst):
            lst.remove(c)
        l1 = _sub(lst, "a:lvl1pPr", marL="0", indent="0", algn="l")
        _sub(l1, "a:buNone")
        d = _sub(l1, "a:defRPr")
        if size:
            d.set("sz", str(int(size * 100)))
        sf = _sub(d, "a:solidFill")
        self.color_xml(sf, role)

    def _text_styles(self, master, title_size):
        tx = master._element.find(qn("p:txStyles"))
        hs, bs = self.style("heading"), self.style("body")
        hface = face(hs.family, hs.weight)
        bface = face(bs.family, bs.weight)
        # title
        ts = tx.find(qn("p:titleStyle"))
        for c in list(ts):
            ts.remove(c)
        l1 = _sub(ts, "a:lvl1pPr", algn="l", rtl="0", eaLnBrk="1", latinLnBrk="0", hangingPunct="1")
        ls = _sub(l1, "a:lnSpc")
        _sub(ls, "a:spcPct", val=int(round(hs.lh / hface.line * 100000)))
        _sub(l1, "a:spcBef").append(_el("a:spcPts", val=0))
        _sub(l1, "a:buNone")
        fam, bold = run_font(hs.family, hs.weight)
        self.title_font = (fam, bold)
        d = _sub(l1, "a:defRPr", sz=int(title_size * 100), b="1" if bold else "0", kern="0")
        if hs.tracking:
            d.set("spc", str(int(hs.tracking * title_size * 100)))
        self.color_xml(_sub(d, "a:solidFill"), "text")
        # The theme's heading font by reference; a weight Slides only knows as "Family SemiBold" stays by name.
        _sub(d, "a:latin", typeface="+mj-lt" if fam == hs.family else fam)
        # body: three levels
        b = tx.find(qn("p:bodyStyle"))
        for c in list(b):
            b.remove(c)
        sizes = self.theme["type"]["sizes"]
        for lvl, (sz, ch) in enumerate([(sizes["body"], "•"), (sizes["small"], "–"), (sizes["small"], "–")], start=1):
            l = _sub(b, f"a:lvl{lvl}pPr", marL=emu(0.95 * sz * lvl), indent=-emu(0.95 * sz), algn="l")
            ls = _sub(l, "a:lnSpc")
            _sub(ls, "a:spcPct", val=int(round(bs.lh / bface.line * 100000)))
            _sub(l, "a:spcBef").append(_el("a:spcPts", val=int(0.5 * sz * 100)))
            self.color_xml(_sub(l, "a:buClr"), "accent1")
            _sub(l, "a:buFont", typeface=bs.family)
            _sub(l, "a:buChar", char=ch)
            d = _sub(l, "a:defRPr", sz=int(sz * 100), kern="0")
            self.color_xml(_sub(d, "a:solidFill"), "text")
            _sub(d, "a:latin", typeface="+mn-lt")

    # ------------------------------------------------------------ a layout per slide
    def text_layout(self, base, kind, els):
        """The layout for one slide: `base` (one of ours) plus a body placeholder per text element that isn't
        already a placeholder, at its position. Numbers those elements (el["_idx"]). Same geometry, same layout."""
        loose = [e for e in els if e.get("kind") == "text" and not e.get("placeholder")]
        if not loose:
            return base
        for i, e in enumerate(loose):
            e["_idx"] = FIRST_IDX + i
        sig = (base.name, tuple((round(e["x"]), round(e["y"]), round(e["w"]), round(e["h"])) for e in loose))
        if sig in self._layouts:
            return self._layouts[sig]
        lay = self._clone_layout(base, f"{_label(kind)} {len(self._layouts) + 1}")
        tree = lay.shapes._spTree
        for e in loose:
            x, y, w, h = (emu(e[k]) for k in ("x", "y", "w", "h"))
            name = (e.get("name") or "Text").replace('"', "'")
            tree.append(etree.fromstring(
                f'<p:sp xmlns:p="{P}" xmlns:a="{A}"><p:nvSpPr><p:cNvPr id="{100 + e["_idx"]}" name="{name}"/>'
                f'<p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="body" idx="{e["_idx"]}"/></p:nvPr></p:nvSpPr>'
                f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm></p:spPr>'
                f'<p:txBody><a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0"/><a:lstStyle>'
                f'<a:lvl1pPr marL="0" indent="0"><a:buNone/></a:lvl1pPr></a:lstStyle>'
                f'<a:p><a:endParaRPr lang="en-US"/></a:p></p:txBody></p:sp>'))
        self._layouts[sig] = lay
        return lay

    def _clone_layout(self, base, name):
        pkg = self.prs.part.package
        master = self.prs.slide_master
        partname = pkg.next_partname("/ppt/slideLayouts/slideLayout%d.xml")
        el = copy.deepcopy(base._element)
        part = SlideLayoutPart(partname, CT.PML_SLIDE_LAYOUT, pkg, el)
        part.relate_to(master.part, RT.SLIDE_MASTER)
        rid = master.part.relate_to(part, RT.SLIDE_LAYOUT)
        lst = master._element.find(qn("p:sldLayoutIdLst"))
        used = [int(x.get("id")) for x in lst] + [int(x.get("id")) for x in self.prs.part._element.find(qn("p:sldMasterIdLst"))]
        new = _sub(lst, "p:sldLayoutId", id=max(used) + 1)
        new.set(f"{{{R}}}id", rid)
        el.find(qn("p:cSld")).set("name", name)
        return part.slide_layout

    # ------------------------------------------------------------ guides
    def set_guides(self, xs, ys):
        """Slides guides at these x (vertical) and y (horizontal) positions, in pt."""
        self.guides = (sorted({round(x * 8) for x in xs}), sorted({round(y * 8) for y in ys}))

    def _write_guides(self):
        """Guides in presentation.xml (what Slides reads) and viewProps. Always drops python-pptx's template
        guides (centre lines), which earlier decks carried by accident."""
        xs, ys = self.guides or ([], [])
        pres = self.prs.part._element
        ext_lst = pres.find(qn("p:extLst"))
        if ext_lst is not None:
            for ext in ext_lst.findall(qn("p:ext")):
                if ext.get("uri") == GUIDE_EXT:
                    ext_lst.remove(ext)
        if self.guides:
            if ext_lst is None:
                ext_lst = _sub(pres, "p:extLst")
            ext = _sub(ext_lst, "p:ext", uri=GUIDE_EXT)
            gl = etree.SubElement(ext, f"{{{P15}}}sldGuideLst", nsmap={"p15": P15})
            for i, (orient, pos) in enumerate([("horz", y) for y in ys] + [(None, x) for x in xs], start=1):
                g = etree.SubElement(gl, f"{{{P15}}}guide", id=str(i))
                if orient:
                    g.set("orient", orient)
                g.set("pos", str(pos))
                clr = etree.SubElement(g, f"{{{P15}}}clr")
                etree.SubElement(clr, qn("a:srgbClr"), val="F26B3A")
        for part in self.prs.part.package.iter_parts():
            if str(part.partname) != "/ppt/viewProps.xml":
                continue
            root = etree.fromstring(part.blob)
            csv = root.find(f".//{qn('p:cSldViewPr')}")
            if csv is None:
                continue
            for old in csv.findall(qn("p:guideLst")):
                csv.remove(old)
            if self.guides:
                gl = _sub(csv, "p:guideLst")
                for y in ys:
                    _sub(gl, "p:guide", orient="horz", pos=y)
                for x in xs:
                    _sub(gl, "p:guide", pos=x)
            part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

    # ------------------------------------------------------------ slides
    def new_slide(self, layout, background=None):
        s = self.prs.slides.add_slide(layout)
        if background:
            csld = s._element.find(qn("p:cSld"))
            csld.insert(0, self._bg_xml(background))
        return s

    def render(self, slide, elements, notes=None):
        used = []  # the elements themselves: lxml proxies of held elements keep their identity
        for el in elements:
            k = el["kind"]
            if k == "text":
                sp = None
                if el.get("placeholder"):
                    sp = self._placeholder(slide, el["placeholder"])
                elif el.get("_idx") is not None:
                    sp = next((p for p in slide.placeholders if p.placeholder_format.idx == el["_idx"]), None)
                if sp is not None:
                    used.append(sp._element)
                    # placeholders are cloned to the start of the tree: move each to drawing order
                    tree = sp._element.getparent()
                    tree.remove(sp._element)
                    tree.append(sp._element)
                    self._place(sp, el)
                    if el.get("name"):
                        sp.name = el["name"]
                    tie = "title" if el.get("placeholder") == "title" else "body"
                    self._text(sp.text_frame, el, tie=tie)
                else:
                    tb = slide.shapes.add_textbox(Emu(emu(el["x"])), Emu(emu(el["y"])), Emu(emu(el["w"])), Emu(emu(el["h"])))
                    if el.get("name"):
                        tb.name = el["name"]
                    self._text(tb.text_frame, el)
            elif k == "rect":
                self._rect(slide, el)
            elif k == "line":
                self._line(slide, el)
            elif k == "svg":
                self._svg(slide, el)
            elif k == "image":
                self._image(slide, el)
            elif k == "table":
                self._table(slide, el)
            elif k == "grid":
                self._grid(slide, el)
        # unused placeholders would show "Click to add text" in Slides
        for sp in list(slide.placeholders):
            if not any(sp._element is u for u in used):
                sp._element.getparent().remove(sp._element)
        if notes:
            slide.notes_slide.notes_text_frame.text = notes
        self._renumber(slide)

    def _placeholder(self, slide, kind):
        want = {"title": ("TITLE", "CENTER_TITLE"), "subtitle": ("SUBTITLE", "BODY"), "body": ("BODY", "OBJECT")}[kind]
        for sp in slide.placeholders:
            name = str(sp.placeholder_format.type).split(".")[-1].split(" ")[0]
            if name in want:
                return sp
        raise KeyError(kind)

    def _place(self, sp, el):
        sp.left, sp.top, sp.width, sp.height = (Emu(emu(el[k])) for k in ("x", "y", "w", "h"))

    def _tied(self, tie, fam, bold):
        """Can this run take its font from the master? Returns the b value to write ('' = inherit), or None."""
        if tie == "title" and fam == getattr(self, "title_font", (None,))[0]:
            return "" if bold == self.title_font[1] else ("1" if bold else "0")
        if tie == "body" and fam == self.fonts["body"]["family"]:
            return "1" if bold else "0"
        return None

    def _rpr(self, parent, tag, tie, fam, bold, **attrs):
        """<a:rPr> or <a:endParaRPr>: always present (without one Slides stamps every property on the run);
        the font only when the master can't supply it."""
        b = self._tied(tie, fam, bold)
        rpr = _sub(parent, tag, lang="en-US", **attrs)
        if b is None:
            rpr.set("b", "1" if bold else "0")
        elif b:
            rpr.set("b", b)
        return rpr, b is not None

    def _text(self, tf, el, tie=None):
        st = el["style"]
        f = face(st.family, st.weight)
        tf.word_wrap = True
        bp = tf._txBody.find(qn("a:bodyPr"))
        for k in ("lIns", "tIns", "rIns", "bIns"):
            bp.set(k, "0")
        bp.set("wrap", "square")
        anchor = el.get("anchor", "top")
        bp.set("anchor", {"top": "t", "middle": "ctr", "bottom": "b"}[anchor])
        for c in list(bp):
            bp.remove(c)
        # Resize shape to fit text: the box hugs its text when someone edits it in Slides. Only for
        # top-anchored boxes, where the box grows and shrinks downward without moving the text;
        # a middle or bottom anchor would shift the text when the box resized. Fitting the text
        # (shrink on overflow) stays ours: fit.py sizes it, and Slides doesn't apply normAutofit on import.
        autofit = el.get("autofit") or ("shape" if anchor == "top" else "none")
        _sub(bp, "a:spAutoFit" if autofit == "shape" else "a:noAutofit")
        txb = tf._txBody
        for p in txb.findall(qn("a:p")):
            txb.remove(p)
        algn = {"left": "l", "center": "ctr", "right": "r"}[el.get("align", "left")]
        for i, para in enumerate(el["paras"]):
            p = _sub(txb, "a:p")
            ppr = _sub(p, "a:pPr", algn=algn)
            lvl = para.get("bullet")
            if lvl is not None:
                ind = 0.95 * st.size
                ppr.set("marL", str(emu(ind * (lvl + 1))))
                ppr.set("indent", str(-emu(ind)))
                if lvl:
                    ppr.set("lvl", str(lvl))
            else:
                ppr.set("marL", "0")
                ppr.set("indent", "0")
            ls = _sub(ppr, "a:lnSpc")
            _sub(ls, "a:spcPct", val=int(round(st.lh / f.line * 100000)))
            sb = _sub(ppr, "a:spcBef")
            _sub(sb, "a:spcPts", val=int(round((st.space * st.size if i else 0) * 100)))
            if lvl is not None:
                self.color_xml(_sub(ppr, "a:buClr"), el.get("bullet_color", "accent1"))
                _sub(ppr, "a:buSzPct", val=100000)
                # Slides stamps a bullet glyph's font on import whatever is written (buFontTx, +mn-lt, none;
                # probe 4, Dec 11), so the dot keeps this font after a theme change; its text doesn't.
                _sub(ppr, "a:buFont", typeface=st.family)
                _sub(ppr, "a:buChar", char="•" if not lvl else "–")
            else:
                _sub(ppr, "a:buNone")
            for text, rs in para["runs"]:
                if st.case == "upper":
                    text = text.upper()
                w = st.bold_weight if rs.get("bold") else st.weight
                fam, bold = run_font(st.family, w)
                r = _sub(p, "a:r")
                rpr, tied = self._rpr(r, "a:rPr", tie, fam, bold, sz=int(round(st.size * 100)),
                                      i="1" if rs.get("italic") else "0", dirty="0")
                if st.tracking:
                    rpr.set("spc", str(int(round(st.tracking * st.size * 100))))
                self.color_xml(_sub(rpr, "a:solidFill"), rs.get("color") or el.get("color", "text"))
                if not tied:
                    _sub(rpr, "a:latin", typeface=fam)
                    _sub(rpr, "a:cs", typeface=fam)
                if tie:
                    self.ties["tied" if tied else "pinned"] += 1
                    if not tied:
                        self.ties["why"].add(fam)
                _sub(r, "a:t").text = text
            # The end mark takes the last run's font and weight, so text typed after it matches.
            last = para["runs"][-1][1] if para["runs"] else {}
            fam, bold = run_font(st.family, st.bold_weight if last.get("bold") else st.weight)
            end, tied = self._rpr(p, "a:endParaRPr", tie, fam, bold, sz=int(round(st.size * 100)), dirty="0")
            if not tied:
                _sub(end, "a:latin", typeface=fam)

    def _sp_xml(self, el, geom, name):
        x, y, w, h = (emu(el[k]) for k in ("x", "y", "w", "h"))
        sp = etree.fromstring(
            f'<p:sp xmlns:p="{P}" xmlns:a="{A}"><p:nvSpPr><p:cNvPr id="0" name="{name}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>{geom}</p:spPr>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="en-US"/></a:p></p:txBody></p:sp>')
        spPr = sp.find(qn("p:spPr"))
        if el.get("fill"):
            self.color_xml(_sub(spPr, "a:solidFill"), el["fill"])
        else:
            _sub(spPr, "a:noFill")
        ln = _sub(spPr, "a:ln", w=emu(el.get("line_w", 1)))
        if el.get("line"):
            self.color_xml(_sub(ln, "a:solidFill"), el["line"])
        else:
            _sub(ln, "a:noFill")
        return sp

    def _rect(self, slide, el):
        r = float(el.get("radius") or 0)
        shape = el.get("shape", "rect")
        if shape == "ellipse":
            geom = '<a:prstGeom prst="ellipse"><a:avLst/></a:prstGeom>'
        elif r > 0:
            adj = min(50000, int(round(r / max(1e-6, min(el["w"], el["h"])) * 100000)))
            geom = f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val {adj}"/></a:avLst></a:prstGeom>'
        else:
            geom = '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        slide.shapes._spTree.append(self._sp_xml(el, geom, el.get("name", shape)))

    def _line(self, slide, el):
        x1, y1, x2, y2 = el["x1"], el["y1"], el["x2"], el["y2"]
        flip = ' flipV="1"' if y2 < y1 else ""
        x, y = min(x1, x2), min(y1, y2)
        w, h = abs(x2 - x1), abs(y2 - y1)
        cxn = etree.fromstring(
            f'<p:cxnSp xmlns:p="{P}" xmlns:a="{A}"><p:nvCxnSpPr><p:cNvPr id="0" name="{el.get("name", "Line")}"/>'
            f'<p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr><p:spPr><a:xfrm{flip}><a:off x="{emu(x)}" y="{emu(y)}"/>'
            f'<a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm><a:prstGeom prst="line"><a:avLst/></a:prstGeom></p:spPr></p:cxnSp>')
        spPr = cxn.find(qn("p:spPr"))
        ln = _sub(spPr, "a:ln", w=emu(el.get("w_pt", 1)), cap="rnd")
        self.color_xml(_sub(ln, "a:solidFill"), el.get("color", "text"))
        if el.get("arrow"):
            _sub(ln, "a:tailEnd", type="triangle", w="med", len="med")
        slide.shapes._spTree.append(cxn)

    def _svg(self, slide, el):
        """Converter shapes for an SVG, grouped into the box; fills matching a theme color stay linked."""
        import svg_to_slides as S
        paths, vb = _converted(el["svg"])
        tree = slide.shapes._spTree
        before = len(tree)
        S.add_shapes(slide, paths, *vb)
        added = list(tree)[before:]
        aspect = vb[2] / vb[3]
        if aspect >= S.SLIDE_W / S.SLIDE_H:
            sw = round(S.SLIDE_W * 0.85); sh = round(sw / aspect)
        else:
            sh = round(S.SLIDE_H * 0.85); sw = round(sh * aspect)
        ox, oy = (S.SLIDE_W - sw) // 2, (S.SLIDE_H - sh) // 2
        x, y, w, h = el["x"], el["y"], el["w"], el["h"]
        bw, bh = (w, w / aspect) if aspect >= w / h else (h * aspect, h)
        bx = x + {"left": 0, "center": (w - bw) / 2, "right": w - bw}[el.get("align", "center")]
        by = y + (h - bh) / 2
        grp = etree.fromstring(
            f'<p:grpSp xmlns:p="{P}" xmlns:a="{A}"><p:nvGrpSpPr><p:cNvPr id="0" name="{el.get("name", "Graphic")}"/>'
            f'<p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="{emu(bx)}" y="{emu(by)}"/>'
            f'<a:ext cx="{emu(bw)}" cy="{emu(bh)}"/><a:chOff x="{ox}" y="{oy}"/><a:chExt cx="{sw}" cy="{sh}"/>'
            f'</a:xfrm></p:grpSpPr></p:grpSp>')
        recolor = {k.lstrip("#").upper(): v for k, v in (el.get("recolor") or {}).items()}
        for node in added:
            tree.remove(node)
            for c in node.iter(qn("a:srgbClr")):
                role = recolor.get((c.get("val") or "").upper())
                if role in SLOT:
                    c.tag = qn("a:schemeClr")
                    c.set("val", SLOT[role])
            grp.append(node)
        tree.append(grp)
        el["_box"] = (bx, by, bw, bh)

    def _image(self, slide, el):
        from PIL import Image
        im = Image.open(io.BytesIO(el["data"]))
        iw, ih = im.size
        pic = slide.shapes.add_picture(io.BytesIO(el["data"]), Emu(emu(el["x"])), Emu(emu(el["y"])),
                                       Emu(emu(el["w"])), Emu(emu(el["h"])))
        box = el["w"] / el["h"]
        img = iw / ih
        fx, fy = el.get("focus", (0.5, 0.5))
        if img > box:  # wider: crop the sides
            keep = box / img
            cl = (1 - keep) * fx
            pic.crop_left, pic.crop_right = cl, 1 - keep - cl
        elif img < box:
            keep = img / box
            ct = (1 - keep) * fy
            pic.crop_top, pic.crop_bottom = ct, 1 - keep - ct
        pic.name = el.get("name", "Image")
        if el.get("radius"):
            pg = pic._element.find(qn("p:spPr")).find(qn("a:prstGeom"))
            pg.set("prst", "roundRect")
            av = pg.find(qn("a:avLst"))
            adj = min(50000, int(el["radius"] / min(el["w"], el["h"]) * 100000))
            _sub(av, "a:gd", name="adj", fmla=f"val {adj}")

    def _table(self, slide, el):
        """A native table with explicit fills and rules: no table style, so Slides draws no bands."""
        from .fit import parse
        cells = el["cells"]
        nr, nc = len(cells), len(cells[0])
        gf = slide.shapes.add_table(nr, nc, Emu(emu(el["x"])), Emu(emu(el["y"])), Emu(emu(el["w"])), Emu(emu(sum(el["row_heights"]))))
        gf.name = el.get("name", "Table")
        tbl = gf.table
        tblPr = tbl._tbl.tblPr
        tblPr.set("firstRow", "1")
        tblPr.set("bandRow", "0")
        for sid in tblPr.findall(qn("a:tableStyleId")):
            tblPr.remove(sid)
        for j, wd in enumerate(el["col_widths"]):
            tbl.columns[j].width = Emu(emu(wd))
        for i, hh in enumerate(el["row_heights"]):
            tbl.rows[i].height = Emu(emu(hh))
        px, py = el["pad"]
        for i in range(nr):
            for j in range(nc):
                cell = tbl.cell(i, j)
                cell.margin_left = cell.margin_right = Emu(emu(px))
                cell.margin_top = cell.margin_bottom = Emu(emu(py))
                st = el["header_style"] if i == 0 else el["body_style"]
                self._text(cell.text_frame, {"paras": [{"runs": parse(cells[i][j]), "bullet": None}], "style": st,
                                             "color": "text", "align": el["align"][j], "anchor": "top",
                                             "autofit": "none"})
                tcPr = cell._tc.get_or_add_tcPr()
                for c in list(tcPr):
                    tcPr.remove(c)
                tcPr.set("anchor", "t")
                for side in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
                    ln = _sub(tcPr, side, w=emu(1.25 if (side == "a:lnB" and i == 0) else 0.75))
                    if side == "a:lnB" or (side == "a:lnT" and i == 0):
                        self.color_xml(_sub(ln, "a:solidFill"), "text2" if (i == 0 and side == "a:lnB") else el["rule"])
                    else:
                        _sub(ln, "a:noFill")
                if i == 0:
                    self.color_xml(_sub(tcPr, "a:solidFill"), "background2")
                else:
                    _sub(tcPr, "a:noFill")

    def _grid(self, slide, el):
        """Guides as one named group of thin outlines and lines: select it, hide it or delete it in Slides
        like any other object. Not a picture, so it stays crisp and can be recolored."""
        P_, A_ = P, A
        grp = etree.fromstring(
            f'<p:grpSp xmlns:p="{P_}" xmlns:a="{A_}"><p:nvGrpSpPr><p:cNvPr id="0" name="{el.get("name", "Grid")}"/>'
            f'<p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/>'
            f'<a:ext cx="{emu(self.W)}" cy="{emu(self.H)}"/><a:chOff x="0" y="0"/><a:chExt cx="{emu(self.W)}" cy="{emu(self.H)}"/>'
            f'</a:xfrm></p:grpSpPr></p:grpSp>')
        for i, (x, y, w, h, sw, c) in enumerate(el.get("rects", [])):
            sp = self._sp_xml({"x": x, "y": y, "w": w, "h": h, "fill": None, "line": c, "line_w": sw},
                              '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>', f"Guide {i + 1}")
            grp.append(sp)
        for i, (x1, y1, x2, y2, sw, c) in enumerate(el.get("lines", [])):
            cxn = etree.fromstring(
                f'<p:cxnSp xmlns:p="{P_}" xmlns:a="{A_}"><p:nvCxnSpPr><p:cNvPr id="0" name="Baseline {i + 1}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>'
                f'<p:spPr><a:xfrm><a:off x="{emu(min(x1, x2))}" y="{emu(min(y1, y2))}"/><a:ext cx="{emu(abs(x2 - x1))}" cy="{emu(abs(y2 - y1))}"/></a:xfrm>'
                f'<a:prstGeom prst="line"><a:avLst/></a:prstGeom></p:spPr></p:cxnSp>')
            ln = _sub(cxn.find(qn("p:spPr")), "a:ln", w=emu(sw))
            self.color_xml(_sub(ln, "a:solidFill"), c)
            grp.append(cxn)
        slide.shapes._spTree.append(grp)

    def _renumber(self, slide):
        for i, el in enumerate(slide.shapes._spTree.iter(qn("p:cNvPr")), start=2):
            el.set("id", str(i))

    def save(self):
        self._write_guides()
        buf = io.BytesIO()
        self.prs.save(buf)
        return buf.getvalue()


def _label(kind):
    return str(kind or "slide").replace("_", " ").capitalize()


@lru_cache(maxsize=256)
def _converted_cached(key, svg):
    import svg_to_slides as S
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "in.svg"
        f.write_text(svg)
        norm = S._inkscape_normalize(f)
        root = S.ET.parse(norm).getroot()
    vb = tuple(float(v) for v in re.split(r"[\s,]+", root.get("viewBox", "0 0 100 100").strip()))
    grads = S.extract_gradients(root)
    return list(S.collect(root, gradients=grads, vb=vb)), vb


def _converted(svg):
    return _converted_cached(hashlib.sha1(svg.encode()).hexdigest(), svg)
