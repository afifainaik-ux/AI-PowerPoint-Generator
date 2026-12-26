"""Turns a Deck object into a .pptx file. All layouts are drawn here."""
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from themes import THEMES


def rgb(hex_code):
    return RGBColor.from_string(hex_code)


def new_slide(prs, t):
    slide = prs.slides.add_slide(prs.slide_layouts[5])  # "Title Only" layout
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(t["bg"])
    return slide


def box(slide, x, y, w, h, fill):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(fill)
    s.line.fill.background()
    s.shadow.inherit = False
    return s


def write(frame, lines, t, size, color=None, bold=False, align=PP_ALIGN.LEFT, bullet=False):
    frame.word_wrap = True
    for i, line in enumerate(lines):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.text = ("•  " if bullet else "") + line
        p.alignment = align
        p.space_after = Pt(10)
        f = p.font
        f.size, f.bold, f.name = Pt(size), bold, t["font"]
        f.color.rgb = rgb(color or t["text"])


def text(slide, x, y, w, h, lines, t, size, **kw):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    write(tb.text_frame, lines, t, size, **kw)
    return tb


def heading(slide, title, t):
    """Use the real title placeholder, so outline view and screen readers work."""
    ph = slide.shapes.title
    ph.left, ph.top, ph.width, ph.height = Inches(0.8), Inches(0.4), Inches(11.7), Inches(1.0)
    ph.text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM
    write(ph.text_frame, [title], t, 30 if len(title) < 50 else 24, color=t["title"], bold=True)
    box(slide, 0.9, 1.5, 1.4, 0.07, t["accent"])


def bullets(slide, points, t):
    size = 22 if sum(map(len, points)) < 350 else 18
    text(slide, 0.8, 1.9, 11.7, 4.0, points, t, size, bullet=True)


def two_column(slide, points, t):
    half = (len(points) + 1) // 2
    for x, chunk in ((0.8, points[:half]), (6.85, points[half:])):
        box(slide, x, 1.95, 5.65, 3.9, t["card"])
        text(slide, x + 0.2, 2.15, 5.25, 3.5, chunk, t, 21, bullet=True)


def cards(slide, points, t):
    for i, point in enumerate(points):
        row, col = divmod(i, 3)
        x, y = 0.8 + col * 3.95, 1.95 + row * 2.0
        box(slide, x, y, 3.8, 1.85, t["card"])
        box(slide, x, y, 0.08, 1.85, t["accent"])
        text(slide, x + 0.2, y + 0.15, 3.45, 1.6, [point], t, 20)


def takeaway_bar(slide, message, t):
    bar = box(slide, 0.8, 6.15, 11.7, 0.85, t["accent"])
    write(bar.text_frame, ["Takeaway: " + message], t, 16, color=t["bg"], bold=True)


def build(deck, sources, theme="midnight", path="deck.pptx"):
    t = THEMES[theme]
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

    s = new_slide(prs, t)
    box(s, 0, 0, 0.3, 7.5, t["accent"])
    ph = s.shapes.title
    ph.left, ph.top, ph.width, ph.height = Inches(1.2), Inches(1.6), Inches(11), Inches(2.6)
    ph.text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM
    write(ph.text_frame, [deck.title], t, 42, color=t["title"], bold=True)
    text(s, 1.2, 4.5, 11, 1.2, [deck.subtitle], t, 22)

    for item in deck.slides:
        s = new_slide(prs, t)
        heading(s, item.title, t)
        points = item.points[:6]
        draw = {"two_column": two_column, "cards": cards}.get(item.layout, bullets)
        draw(s, points, t)
        takeaway_bar(s, item.takeaway, t)
        s.notes_slide.notes_text_frame.text = item.notes

    s = new_slide(prs, t)
    heading(s, "Key takeaways", t)
    bullets(s, deck.key_takeaways[:5], t)

    for start in range(0, len(sources), 8):
        s = new_slide(prs, t)
        heading(s, "Sources" if start == 0 else "Sources (continued)", t)
        tb = text(s, 0.8, 1.9, 11.7, 5.0,
                  [f"{i}. {src['title'][:85]}" for i, src in
                   enumerate(sources[start:start + 8], start + 1)], t, 16)
        for p, src in zip(tb.text_frame.paragraphs, sources[start:start + 8]):
            p.runs[0].hyperlink.address = src["url"]

    prs.save(path)
    return path
