"""Draws an HTML preview of the slides. It approximates the .pptx layout."""
from html import escape

from themes import THEMES


def _list(points):
    items = "".join(f"<li style='margin-bottom:1cqw'>{escape(p)}</li>" for p in points)
    return f"<ul style='margin:0;padding-left:3cqw'>{items}</ul>"


def _card(content, t):
    return (f"<div style='background:#{t['card']};border-left:0.5cqw solid #{t['accent']};"
            f"padding:1.5cqw'>{content}</div>")


def _body(layout, points, t):
    if layout == "two_column":
        half = (len(points) + 1) // 2
        cells, columns = [_card(_list(p), t) for p in (points[:half], points[half:])], 2
    elif layout == "cards":
        cells, columns = [_card(escape(p), t) for p in points], 3
    else:
        return _list(points)
    return (f"<div style='display:grid;grid-template-columns:repeat({columns},1fr);"
            f"gap:1.5cqw'>{''.join(cells)}</div>")


def _slide(title, body, t, takeaway=""):
    bar = ""
    if takeaway:
        bar = (f"<div style='margin-top:auto;background:#{t['accent']};color:#{t['bg']};"
               f"padding:1.5cqw;font-weight:bold'>Takeaway: {escape(takeaway)}</div>")
    return (f"<div style='container-type:inline-size;margin-bottom:16px'>"
            f"<div style='aspect-ratio:16/9;display:flex;flex-direction:column;box-sizing:border-box;"
            f"padding:5cqw;overflow:hidden;border:1px solid #8888;background:#{t['bg']};"
            f"color:#{t['text']};font-family:{t['font']},sans-serif;font-size:2.1cqw'>"
            f"<div style='color:#{t['title']};font-size:3.8cqw;font-weight:bold;"
            f"border-bottom:0.5cqw solid #{t['accent']};margin-bottom:3cqw'>{escape(title)}</div>"
            f"{body}{bar}</div></div>")


def render(deck, sources, theme):
    t = THEMES[theme]
    pages = [_slide(deck.title, escape(deck.subtitle), t)]
    for s in deck.slides:
        pages.append(_slide(s.title, _body(s.layout, s.points[:6], t), t, s.takeaway))
    pages.append(_slide("Key takeaways", _list(deck.key_takeaways[:5]), t))
    for i in range(0, len(sources), 8):
        pages.append(_slide("Sources", _list([s["title"][:85] for s in sources[i:i + 8]]), t))
    return pages
