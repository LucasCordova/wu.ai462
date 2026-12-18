#!/usr/bin/env python3
"""Generate the AI 462 "Telemetry" course assets.

Outputs (in this folder):
  header.png       3000 x 330  page banner for Canvas pages (full width)
  logo.png          960 x 680  transparent slide-corner logo (slides.com, Quarto)
  course-card.png  1280 x 720  Canvas dashboard course-card image
  icon.png          512 x 512  square course icon (Canvas avatar, favicons, Discord)

The course code and title come from ../course.json, so a course-code change is one
edit there plus a re-run. Fonts are macOS system fonts (Avenir Next, Menlo), so no
font files are vendored. Requires Pillow:  python3 -m pip install pillow
"""
import json
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "..", "course.json")) as fh:
    COURSE = json.load(fh)
CODE = COURSE["code"]                     # "AI 462"
TITLE = COURSE["title"]                   # "MLOps & Production AI Systems"

random.seed(462)

# ---------------------------------------------------------------- palette (theme/README.md)
NIGHT = (21, 18, 58)        # #15123a  section/dark background
NIGHT_2 = (13, 11, 38)      # #0d0b26  gradient end
PANEL = (32, 28, 78)        # #201c4e  cards on dark
LINE = (52, 47, 110)        # #342f6e  grid and card borders on dark
VIOLET = (109, 93, 252)     # #6d5dfc  pipeline / brand
VIOLET_L = (167, 157, 255)  # #a79dff  violet text on dark
GREEN = (34, 197, 94)       # #22c55e  healthy
AMBER = (245, 165, 36)      # #f5a524  warning / drift
RED = (239, 68, 68)         # #ef4444  alert / incident
TEXT = (240, 239, 252)      # #f0effc
MUTED = (150, 146, 196)     # #9692c4

AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
MENLO = "/System/Library/Fonts/Menlo.ttc"


def heavy(size):
    return ImageFont.truetype(AVENIR, size, index=8)


def demi(size):
    return ImageFont.truetype(AVENIR, size, index=2)


def mono(size, bold=False):
    return ImageFont.truetype(MENLO, size, index=1 if bold else 0)


def spaced(draw, xy, text, font, fill, tracking):
    """Draw letter-spaced text; returns the end x."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking
    return x


def gradient_bg(w, h, top=NIGHT, bottom=NIGHT_2):
    img = Image.new("RGB", (w, h), top)
    d = ImageDraw.Draw(img)
    for yy in range(h):
        t = yy / max(1, h - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, yy), (w, yy)], fill=c)
    return img


def dot_grid(img, step, color, r=1.6):
    d = ImageDraw.Draw(img)
    w, h = img.size
    for yy in range(step // 2, h, step):
        for xx in range(step // 2, w, step):
            d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=color)


def status_bar(img, height):
    """The four-stop status gradient along the bottom edge: violet, green, amber, red."""
    w, h = img.size
    d = ImageDraw.Draw(img)
    stops = [VIOLET, GREEN, AMBER, RED]
    for xx in range(w):
        t = xx / (w - 1) * (len(stops) - 1)
        i = min(int(t), len(stops) - 2)
        f = t - i
        c = tuple(int(stops[i][k] + (stops[i + 1][k] - stops[i][k]) * f) for k in range(3))
        d.line([(xx, h - height), (xx, h)], fill=c)


def glow(img, draw_fn, radius):
    """Draw something twice: blurred underneath for a soft glow, then crisp on top."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    blurred = layer.filter(ImageFilter.GaussianBlur(radius))
    img.alpha_composite(blurred)
    img.alpha_composite(layer)


def arrow(d, x1, y, x2, color, width):
    d.line([(x1, y), (x2 - 14, y)], fill=color, width=width)
    d.polygon([(x2, y), (x2 - 18, y - 10), (x2 - 18, y + 10)], fill=color)


def pipeline(img, x0, y0, node_w, node_h, gap, scale=1.0):
    """Data -> train -> registry -> serve -> monitor, with the retrain loop back to train."""
    names = ["data", "train", "registry", "serve", "monitor"]
    dots = [VIOLET, VIOLET, VIOLET, GREEN, AMBER]
    centers = []

    def draw_nodes(d):
        for i, name in enumerate(names):
            x = x0 + i * (node_w + gap)
            d.rounded_rectangle([x, y0, x + node_w, y0 + node_h], radius=int(16 * scale),
                                fill=PANEL + (255,), outline=LINE + (255,), width=max(2, int(3 * scale)))
            r = int(8 * scale)
            cx, cy = x + int(26 * scale), y0 + node_h // 2
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=dots[i] + (255,))
            f = mono(int(30 * scale), bold=True)
            d.text((cx + int(22 * scale), cy), name, font=f, fill=TEXT + (255,), anchor="lm")
            centers.append((x, x + node_w, cy))
        for i in range(len(names) - 1):
            arrow(d, x0 + i * (node_w + gap) + node_w + 6, y0 + node_h // 2,
                  x0 + (i + 1) * (node_w + gap) - 6, VIOLET_L + (255,), max(3, int(4 * scale)))

    glow(img, draw_nodes, 10)

    # retrain loop: from under "monitor" back to under "train", dashed amber
    d = ImageDraw.Draw(img)
    mx = x0 + 4 * (node_w + gap) + node_w // 2
    tx = x0 + 1 * (node_w + gap) + node_w // 2
    yb = y0 + node_h
    drop = int(54 * scale)
    pts = [(mx, yb + 6), (mx, yb + drop), (tx, yb + drop), (tx, yb + 10)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        length = math.hypot(bx - ax, by - ay)
        n = int(length // (22 * scale))
        for k in range(n):
            if k % 2 == 0:
                s, e = k / n, min(1, (k + 1) / n)
                d.line([(ax + (bx - ax) * s, ay + (by - ay) * s), (ax + (bx - ax) * e, ay + (by - ay) * e)],
                       fill=AMBER, width=max(3, int(4 * scale)))
    d.polygon([(tx, yb + 8), (tx - 11 * scale, yb + 26 * scale), (tx + 11 * scale, yb + 26 * scale)], fill=AMBER)
    f = mono(int(24 * scale))
    label = "retrain on drift"
    lx = (mx + tx) // 2
    tw = d.textlength(label, font=f)
    d.rectangle([lx - tw / 2 - 12, yb + drop - 16 * scale, lx + tw / 2 + 12, yb + drop + 16 * scale], fill=NIGHT_2)
    d.text((lx, yb + drop), label, font=f, fill=AMBER, anchor="mm")


def monitor_card(img, x, y, w, h):
    """A small production dashboard: status lights, a latency sparkline with a drift spike."""
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x, y, x + w, y + h], radius=18, fill=PANEL, outline=LINE, width=3)
    # title bar
    for i, c in enumerate([RED, AMBER, GREEN]):
        d.ellipse([x + 24 + i * 30, y + 24, x + 42 + i * 30, y + 42], fill=c)
    d.text((x + w - 24, y + 33), "model: prod-v7", font=mono(24), fill=MUTED, anchor="rm")
    # sparkline
    gx0, gx1, gy0, gy1 = x + 30, x + w - 30, y + 70, y + h - 70
    for k in range(4):
        yy = gy0 + (gy1 - gy0) * k / 3
        d.line([(gx0, yy), (gx1, yy)], fill=LINE, width=1)
    n = 60
    pts = []
    for i in range(n):
        t = i / (n - 1)
        base = 0.62 + 0.06 * math.sin(i * 0.7) + random.uniform(-0.04, 0.04)
        if 0.68 < t < 0.86:
            base -= 0.42 * math.sin((t - 0.68) / 0.18 * math.pi)
        pts.append((gx0 + (gx1 - gx0) * t, gy0 + (gy1 - gy0) * base))
    d.line(pts[:42], fill=GREEN, width=4, joint="curve")
    d.line(pts[41:53], fill=AMBER, width=4, joint="curve")
    d.line(pts[52:], fill=GREEN, width=4, joint="curve")
    # threshold line
    ty = gy0 + (gy1 - gy0) * 0.38
    for xx in range(int(gx0), int(gx1), 18):
        d.line([(xx, ty), (xx + 9, ty)], fill=RED, width=2)
    # footer metrics
    f = mono(21)
    d.text((x + 30, y + h - 34), "p95 142ms", font=f, fill=TEXT, anchor="lm")
    d.text((x + w - 30, y + h - 34), "drift 0.31", font=f, fill=AMBER, anchor="rm")


# ---------------------------------------------------------------- header
def make_header():
    W, H = 3000, 330
    img = gradient_bg(W, H).convert("RGBA")
    dot_grid(img, 36, (40, 36, 92))
    d = ImageDraw.Draw(img)

    # code + title
    d.text((110, 70), CODE, font=heavy(150), fill=TEXT)
    sub = "// " + TITLE.upper().replace("&", "+")
    spaced(d, (118, 246), sub, mono(30, bold=True), GREEN, 7)

    pipeline(img, 1010, 90, 230, 84, 56, scale=1.0)
    monitor_card(img, 2470, 36, 440, 250)
    status_bar(img, 10)
    img.convert("RGB").save(os.path.join(HERE, "header.png"), optimize=True)


# ---------------------------------------------------------------- logo (transparent)
def mark(d, cx, cy, s):
    """The course mark: the ML lifecycle as a closed loop. A violet ring carries three
    stage nodes (build in violet, serve in green, monitor in amber), with an arrowhead
    showing the loop runs clockwise, back into retraining."""
    R = 0.36 * s
    w = int(0.075 * s)
    Rc = R - w / 2   # PIL draws the outline inside the box, so the stroke centerline is Rc
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=VIOLET_L, width=w)
    # arrowhead at the top of the ring, pointing clockwise
    a = math.radians(-90)
    ax, ay = cx + Rc * math.cos(a), cy + Rc * math.sin(a)
    tx, ty = -math.sin(a), math.cos(a)            # clockwise tangent (screen coords)
    nx, ny = math.cos(a), math.sin(a)
    L, Wd = 0.17 * s, 0.085 * s
    d.polygon([(ax + tx * L * 0.6, ay + ty * L * 0.6),
               (ax - tx * L * 0.4 + nx * Wd, ay - ty * L * 0.4 + ny * Wd),
               (ax - tx * L * 0.4 - nx * Wd, ay - ty * L * 0.4 - ny * Wd)], fill=VIOLET_L)
    r = 0.13 * s
    for ang, c in [(200, VIOLET), (340, GREEN), (90, AMBER)]:
        t = math.radians(ang)
        x, y = cx + Rc * math.cos(t), cy + Rc * math.sin(t)
        d.ellipse([x - r, y - r, x + r, y + r], fill=c, outline=NIGHT, width=int(0.035 * s))
        d.ellipse([x - r * 0.38, y - r * 0.38, x + r * 0.38, y + r * 0.38], fill=NIGHT)


def make_logo():
    W, H = 960, 680
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([20, 20, W - 20, H - 20], radius=90, fill=NIGHT + (255,), outline=VIOLET + (255,), width=10)
    mark(d, W // 2, 205, 330)
    d.text((W // 2, 455), CODE, font=heavy(170), fill=TEXT, anchor="mm")
    spaced_c(d, W // 2, 580, "MLOPS", mono(52, bold=True), GREEN, 18)
    img.save(os.path.join(HERE, "logo.png"), optimize=True)


def spaced_c(d, cx, cy, text, font, fill, tracking):
    width = sum(d.textlength(ch, font=font) for ch in text) + tracking * (len(text) - 1)
    spaced(d, (cx - width / 2, cy - font.size * 0.6), text, font, fill, tracking)


# ---------------------------------------------------------------- course card (Canvas dashboard)
def make_card():
    W, H = 1280, 720
    img = gradient_bg(W, H).convert("RGBA")
    dot_grid(img, 40, (40, 36, 92))
    d = ImageDraw.Draw(img)
    mark(d, W // 2, 180, 280)
    d.text((W // 2, 440), CODE, font=heavy(180), fill=TEXT, anchor="mm")
    spaced_c(d, W // 2, 585, TITLE.upper().replace("&", "+"), mono(34, bold=True), GREEN, 6)
    status_bar(img, 14)
    img.convert("RGB").save(os.path.join(HERE, "course-card.png"), optimize=True)


# ---------------------------------------------------------------- square icon
def make_icon():
    W = 512
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, W - 1, W - 1], radius=110, fill=NIGHT + (255,))
    mark(d, W // 2, 160, 230)
    d.text((W // 2, 360), CODE.split()[-1], font=heavy(140), fill=TEXT, anchor="mm")
    d.rectangle([110, 462, 402, 472], fill=VIOLET)
    d.rectangle([182, 462, 256, 472], fill=GREEN)
    d.rectangle([256, 462, 330, 472], fill=AMBER)
    d.rectangle([330, 462, 402, 472], fill=RED)
    img.save(os.path.join(HERE, "icon.png"), optimize=True)


if __name__ == "__main__":
    make_header()
    make_logo()
    make_card()
    make_icon()
    print("wrote header.png, logo.png, course-card.png, icon.png")
