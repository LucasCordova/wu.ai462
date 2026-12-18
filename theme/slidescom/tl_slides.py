"""tl_slides: the AI 462 "Telemetry" theme for slides.com decks, as Python helpers.

Every helper emits a semantic class (see custom-css.css) AND the same styling inline,
because the slides.com API strips <style> and its theme selectors outrank plain class
rules. A deck built from these helpers renders correctly with nothing pasted; pasting
custom-css.css into the deck's Custom CSS adds the web fonts and the status progress bar.

Deck canvas is 1280 x 720, margin 0. ONE ELEMENT PER BLOCK: every list, paragraph, box,
table, and code panel is its own sl-block (its own body() call), so each part can be
moved and resized on its own in the editor.

Usage from a deck folder (lectures/wNNx1-slug/build_deck.py):

    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "theme", "slidescom"))
    from tl_slides import *

    slides = [
        title_slide("Production ML", "Lecture W1T1: What Is Production ML?"),
        outline(["Why models fail after launch", "The ML lifecycle", "Course logistics"]),
        section("Why models fail after launch", "Training is the easy part"),
        light(h2("The notebook is not the product"),
              body(lst(["Data changes", "Code changes", "The world changes"]), y=150, h=220),
              body(box("failure", "FAILURE MODE", "Accuracy drops 12 points in a week and nobody notices."), y=400, h=140)),
    ]
    write_deck(slides, os.path.dirname(__file__))   # deck.json (+ preview.html with "preview")

Helpers: title_slide, outline, section, light, h2, body, p, muted, lst, box, code, table,
pill, cap, image, timer, text_block, write_deck.
"""
import html as _html
import json
import os
import sys

COURSE_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "course.json")
try:
    with open(COURSE_JSON) as _fh:
        COURSE = json.load(_fh)
except OSError:  # pragma: no cover
    COURSE = {"code": "AI 462", "title": "MLOps & Production AI Systems", "site_base": "https://courses.lpcordova.phd/ai462"}

# ---------- palette (theme/README.md) ----------
NIGHT, INK, BODY_C, SLATE = "#15123a", "#1b1838", "#23213f", "#5d5b7a"
VIOLET, VIOLET_L, GREEN, GREEN_D = "#6d5dfc", "#a79dff", "#22c55e", "#15803d"
AMBER, AMBER_D, RED, RED_D = "#f5a524", "#b7791f", "#ef4444", "#c53030"
LINE, PANEL = "#dddbee", "#f6f5fe"
SANS = '"IBM Plex Sans","Helvetica Neue",Helvetica,Arial,sans-serif'
HEAD = '"Manrope","Avenir Next","Helvetica Neue",sans-serif'
MONO = '"IBM Plex Mono",Menlo,Consolas,monospace'

DOTS = ("data:image/svg+xml;utf8,<svg xmlns=%22http://www.w3.org/2000/svg%22 width=%2232%22 height=%2232%22>"
        "<circle cx=%2216%22 cy=%2216%22 r=%221.3%22 fill=%22%23dcd9f0%22/></svg>")
LIGHT_OPEN = (f"<section data-background-color='#fbfbfe' data-background-image='{DOTS}' "
              "data-background-repeat='repeat' data-background-size='32px 32px'>")
DARK_OPEN = f"<section data-background-color='{NIGHT}'>"
LOGO = ("<div class='sl-block' data-block-type='image' style='left:1150px;top:26px;width:96px;height:68px;'>"
        f"<div class='sl-block-content'><img src='{COURSE['site_base']}/course-assets/logo.png' alt='{COURSE['code']}'></div></div>")

S = {
    "tl-h2": (f"margin:0;text-align:left;font-family:{HEAD};font-size:42px;font-weight:800;letter-spacing:-0.01em;color:{INK};"
              f"padding-bottom:12px;background-image:linear-gradient(90deg,{VIOLET} 0 25%,{GREEN} 25% 50%,{AMBER} 50% 75%,{RED} 75% 100%);"
              "background-repeat:no-repeat;background-size:160px 4px;background-position:left bottom;"),
    "tl-kicker": f"font-family:{MONO};font-size:16px;font-weight:600;letter-spacing:0.32em;color:{VIOLET};text-align:left;margin:0 0 22px;",
    "tl-kicker-dark": f"font-family:{MONO};font-size:16px;font-weight:600;letter-spacing:0.32em;color:{VIOLET_L};text-align:left;margin:0 0 22px;",
    "tl-h1": f"margin:0;text-align:left;font-family:{HEAD};font-size:66px;font-weight:800;letter-spacing:-0.02em;line-height:1.05;color:#ffffff;",
    "tl-sub": f"margin:18px 0 0;text-align:left;font-family:{SANS};font-size:26px;color:#b9b5e6;",
    "tl-sub mono": f"margin:22px 0 0;text-align:left;font-family:{MONO};font-size:22px;letter-spacing:0.08em;color:{GREEN};",
    "tl-author": f"margin:36px 0 0;text-align:left;font-family:{SANS};font-size:24px;color:#ecebfb;",
    "tl-affil": f"margin:6px 0 0;text-align:left;font-family:{SANS};font-size:20px;color:#b9b5e6;",
    "tl-p": f"margin:0;text-align:left;font-family:{SANS};font-size:26px;line-height:1.5;color:{BODY_C};",
    "tl-muted": f"margin:16px 0 0;text-align:left;font-family:{SANS};font-size:21px;line-height:1.4;color:{SLATE};",
    "tl-cap": f"margin:0;text-align:center;font-family:{MONO};font-size:14px;letter-spacing:0.05em;color:{SLATE};",
    "tl-list": f"display:block;margin:0;padding-left:34px;text-align:left;font-family:{SANS};font-size:26px;line-height:1.5;color:{VIOLET};",
    "tl-code": (f"margin:0;background:#14122e;color:#e8e6ff;border-radius:10px;border-top:4px solid {VIOLET};padding:16px 20px;"
                f"text-align:left;font-family:{MONO};font-size:19px;line-height:1.5;white-space:pre;box-shadow:none;width:auto;"),
    "tl-table": f"width:100%;border-collapse:collapse;font-family:{SANS};font-size:22px;text-align:left;color:{BODY_C};margin:0;",
}
SIZE = {"sm": "24px", "xs": "22px", "lg": "28px"}
INLINE_CODE = f"font-family:{MONO};font-size:0.9em;color:#3b2fb8;background:rgba(109,93,252,0.09);border-radius:4px;padding:1px 6px;"

BOX = {  # border, accent (left rule), background, label color
    "definition": ("rgba(109,93,252,0.30)", VIOLET, "rgba(109,93,252,0.06)", VIOLET),
    "assignment": ("rgba(109,93,252,0.30)", VIOLET, "rgba(109,93,252,0.06)", VIOLET),
    "production": ("rgba(34,197,94,0.35)", GREEN, "rgba(34,197,94,0.07)", GREEN_D),
    "demo": ("rgba(34,197,94,0.35)", GREEN, "rgba(34,197,94,0.07)", GREEN_D),
    "lab": ("rgba(245,165,36,0.45)", AMBER, "rgba(245,165,36,0.10)", AMBER_D),
    "failure": ("rgba(239,68,68,0.35)", RED, "rgba(239,68,68,0.06)", RED_D),
    "takeaway": ("rgba(27,24,56,0.25)", INK, "rgba(27,24,56,0.05)", INK),
}
PILL = {"violet": ("rgba(109,93,252,0.14)", "#3b2fb8"), "green": ("rgba(34,197,94,0.16)", GREEN_D),
        "amber": ("rgba(245,165,36,0.20)", "#8a5a10"), "red": ("rgba(239,68,68,0.14)", "#b42323")}
STATUS_DOTS = "".join(f"<span style='display:inline-block;width:10px;height:10px;border-radius:50%;background:{c};margin-right:6px;'></span>"
                      for c in (RED, AMBER, GREEN))
_stage = [0]


def el(tag, classes, inner, style="", extra=""):
    c = " ".join(x for x in classes.split() if x)
    st = f" style='{style}'" if style else ""
    return f"<{tag} class='{c}'{st}{extra}>{inner}</{tag}>"


def inline_code(text):
    """`x` -> styled <code>, for prose passed to p(), lst(), box()."""
    parts = text.split("`")
    return "".join(f"<code style='{INLINE_CODE}'>{seg}</code>" if i % 2 else seg for i, seg in enumerate(parts))


# ---------- geometry ----------
def text_block(x, y, w, h, inner):
    return (f"<div class='sl-block' data-block-type='text' data-text-layout='fixed' "
            f"style='left:{x}px;top:{y}px;width:{w}px;height:{h}px;'>"
            f"<div class='sl-block-content' data-has-custom-html>{inner}</div></div>")


def body(inner, x=70, y=150, w=1140, h=480):
    if inner.count("<div class='tl-box") + inner.count("<ul") + inner.count("<ol") + inner.count("<p class") > 1:
        print("tl_slides warning: body() given more than one top-level element; use one block each", file=sys.stderr)
    return text_block(x, y, w, h, inner)


def image(src, x, y, w, h, alt=""):
    return (f"<div class='sl-block' data-block-type='image' style='left:{x}px;top:{y}px;width:{w}px;height:{h}px;'>"
            f"<div class='sl-block-content'><img src='{src}' alt='{alt}'></div></div>")


def iframe_block(src, x, y, w, h):
    return (f"<div class='sl-block' data-block-type='iframe' style='left:{x}px;top:{y}px;width:{w}px;height:{h}px;'>"
            f"<div class='sl-block-content'><iframe src='{src}' data-src='{src}'></iframe></div></div>")


def timer(minutes, label="Lab", x=760, y=170, w=440, h=440, appearance="light"):
    """Shared class timer, placed to the RIGHT of the lab box (TIMER RULE)."""
    from urllib.parse import quote
    src = f"https://courses.lpcordova.phd/tools/timer.html?min={minutes}&appearance={appearance}&label={quote(label)}"
    return iframe_block(src, x, y, w, h)


# ---------- text elements ----------
def h2(t):
    return text_block(70, 40, 1060, 92, el("h2", "tl-h2", t, S["tl-h2"]))


def p(text, cls="", frag=False):
    st = S["tl-p"] + "".join(f"font-size:{SIZE[m]};" for m in cls.split() if m in SIZE)
    return el("p", "tl-p " + cls + (" fragment" if frag else ""), inline_code(text), st)


def muted(text):
    return el("p", "tl-muted", inline_code(text), S["tl-muted"])


def cap(text):
    return el("p", "tl-cap", text, S["tl-cap"])


def lst(items, cls="", frag=True, tag="ul"):
    st = S["tl-list"] + "".join(f"font-size:{SIZE[m]};" for m in cls.split() if m in SIZE)
    if tag == "ol":
        st += "padding-left:40px;"
    fr = " class='fragment'" if frag else ""
    li = "".join(f"<li{fr} style='margin:4px 0;'><span style='color:{BODY_C};'>{inline_code(i)}</span></li>" for i in items)
    return el(tag, "tl-list " + cls, li, st)


def box(kind, label, text, frag=True, size="23px"):
    border, accent, bg, lab_c = BOX[kind]
    st = (f"margin:0;padding:12px 20px;border-radius:8px;border:1px solid {border};border-left:5px solid {accent};"
          f"background:{bg};text-align:left;")
    lab = (f"<div class='tl-label' style='font-family:{MONO};font-size:13px;font-weight:600;letter-spacing:0.26em;"
           f"color:{lab_c};margin-bottom:4px;text-align:left;'>{label}</div>")
    pst = f"margin:0;font-family:{SANS};font-size:{size};line-height:1.45;color:{BODY_C};text-align:left;"
    inner = text if text.lstrip().startswith(("<ul", "<ol")) else f"<p style='{pst}'>{inline_code(text)}</p>"
    c = " ".join(x for x in ["tl-box", kind, "fragment" if frag else ""] if x)
    return f"<div class='{c}' style='{st}'>{lab}{inner}</div>"


def code(src, size=19):
    """Code panel (<pre> with no <code> child, so slides.com does not restyle it)."""
    st = S["tl-code"].replace("font-size:19px", f"font-size:{size}px")
    return el("pre", "tl-code", _html.escape(src.strip("\n")), st)


def pill(text, color="violet"):
    bg, fg = PILL[color]
    return (f"<span class='tl-pill {color}' style='display:inline-block;font-family:{MONO};font-size:0.72em;font-weight:600;"
            f"letter-spacing:0.04em;padding:2px 10px;border-radius:999px;vertical-align:middle;background:{bg};color:{fg};'>{text}</span>")


def table(header, rows, hl=()):
    th = "".join(f"<th style='background:{INK};color:#ffffff;font-weight:600;padding:10px 14px;border:1px solid {INK};'>{h}</th>" for h in header)
    body_rows = []
    for r, row in enumerate(rows):
        tds = []
        for c, cell in enumerate(row):
            bg = "rgba(245,165,36,0.16)" if (r, c) in hl else (PANEL if r % 2 else "transparent")
            tds.append(f"<td style='padding:9px 14px;border:1px solid {LINE};background:{bg};'>{inline_code(str(cell))}</td>")
        body_rows.append("<tr>" + "".join(tds) + "</tr>")
    return el("table", "tl-table", f"<thead><tr>{th}</tr></thead><tbody>{''.join(body_rows)}</tbody>", S["tl-table"])


# ---------- slides ----------
def light(*blocks, logo=True):
    return LIGHT_OPEN + "".join(blocks) + (LOGO if logo else "") + "</section>"


def section(title, sub="", number=None):
    """Dark divider, auto-numbered as a pipeline stage: STAGE 01, STAGE 02, ..."""
    _stage[0] = number if number is not None else _stage[0] + 1
    kick = f"<p class='tl-kicker' style='{S['tl-kicker-dark']}'>{STATUS_DOTS}&nbsp; STAGE {_stage[0]:02d}</p>"
    inner = kick + el("h1", "tl-h1", title, S["tl-h1"]) + (el("p", "tl-sub", sub, S["tl-sub"]) if sub else "")
    bar = ("<div class='sl-block' data-block-type='text' style='left:0px;top:712px;width:1280px;height:8px;'>"
           f"<div class='sl-block-content' style='background:linear-gradient(90deg,{VIOLET},{GREEN},{AMBER},{RED});height:8px;'></div></div>")
    return DARK_OPEN + text_block(90, 230, 1100, 300, inner) + bar + "</section>"


def title_slide(title, subtitle, author="Lucas Cordova, Ph.D.", affil="Willamette University", date=""):
    kick = f"<p class='tl-kicker' style='{S['tl-kicker-dark']}'>{STATUS_DOTS}&nbsp; {COURSE['code']} &middot; {COURSE['title'].upper()}</p>"
    inner = (kick + el("h1", "tl-h1", title, S["tl-h1"]) + el("p", "tl-sub mono", subtitle, S["tl-sub mono"])
             + el("p", "tl-author", author, S["tl-author"]) + el("p", "tl-affil", affil + (f" &middot; {date}" if date else ""), S["tl-affil"]))
    bar = ("<div class='sl-block' data-block-type='text' style='left:0px;top:712px;width:1280px;height:8px;'>"
           f"<div class='sl-block-content' style='background:linear-gradient(90deg,{VIOLET},{GREEN},{AMBER},{RED});height:8px;'></div></div>")
    logo = image(f"{COURSE['site_base']}/course-assets/logo.png", 1020, 60, 190, 135, COURSE["code"])
    return DARK_OPEN + text_block(90, 180, 1100, 420, inner) + logo + bar + "</section>"


def outline(items):
    """Agenda slide, titled "Outline"; link items to their section headers in the editor."""
    return light(h2("Outline"), body(lst(items, frag=False, tag="ol"), y=160, h=460))


# ---------- output ----------
def write_deck(slides, here, title="deck"):
    with open(os.path.join(here, "deck.json"), "w") as fh:
        json.dump({"title": title, "width": 1280, "height": 720, "slides": slides}, fh, indent=1)
    if "preview" in sys.argv:
        write_preview(slides, os.path.join(here, "preview.html"), title)


def write_preview(slides, path, title="preview"):
    """Static, offline preview: every slide drawn as a 1280x720 card, stacked down the page,
    with the same absolute block positions slides.com uses. Data-background attributes are
    applied by a tiny script (no reveal.js needed). Fonts fall back to system fonts offline."""
    css_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "custom-css.css")
    css = open(css_path).read() if os.path.exists(css_path) else ""
    doc = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><title>{title}</title>
<style>{css}
body {{ margin:0; background:#2a2840; padding:30px 0; }}
.reveal {{ display:flex; flex-direction:column; align-items:center; gap:30px; }}
.reveal section {{ position:relative; width:1280px; height:720px; overflow:hidden; box-shadow:0 8px 30px rgba(0,0,0,0.4); }}
.sl-block {{ position:absolute; }} .sl-block-content {{ width:100%; height:100%; }}
.sl-block-content img, .sl-block-content iframe {{ width:100%; height:100%; object-fit:contain; border:0; }}
</style></head><body><div class='reveal'><div class='slides' style='display:contents'>{''.join(slides)}</div></div>
<script>document.querySelectorAll('section').forEach(s => {{
  s.style.backgroundColor = s.dataset.backgroundColor || '';
  if (s.dataset.backgroundImage) {{ s.style.backgroundImage = 'url("' + s.dataset.backgroundImage + '")';
    s.style.backgroundSize = s.dataset.backgroundSize || 'auto'; }} }});</script></body></html>"""
    with open(path, "w") as fh:
        fh.write(doc)
