#!/usr/bin/env python3
"""
Wrap-around covers for the mini book ornament.

Each wrap is one strip, left to right: BACK | SPINE | FRONT
  back  : 1.5 in x 2.25 in  (38.1 x 57.15 mm)
  spine : 0.375 in x 2.25 in (9.525 x 57.15 mm)
  front : 1.5 in x 2.25 in  (38.1 x 57.15 mm)
  total : 3.375 in x 2.25 in (85.725 x 57.15 mm), plus 0.6 mm bleed

Usage, by book name (reads panels/NAME_front.png, NAME_spine.png, NAME_back.png):
  python3 make_wrap_sheet.py ../extras_wraps.pdf --books sun evelyn prydain
Or with explicit files (lists line up by book, first item = book 1):
  python3 make_wrap_sheet.py out.pdf --front f1.png f2.png ... \
      [--spine s1.png s2.png ...] [--back b1.png b2.png ...]

Missing spine or back art is filled with the average color of that book's front.
A spine image that is wider than tall (text running left to right) is rotated
so the text reads top to bottom on the strip, like a real book.

Print at 100% / Actual size. Up to 8 wraps per Letter page.
"""
import argparse
import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from PIL import Image, ImageStat

IN = 25.4
MM = 72 / IN
PANEL_W, PANEL_H = 1.5 * IN, 2.25 * IN   # front/back: 38.1 x 57.15
SPINE_W = 0.375 * IN                      # 9.525
WRAP_W = 2 * PANEL_W + SPINE_W            # 85.725
BLEED = 0.6
GAP = 7.0
DPI = 300

# ribbon slot, as it sits on a panel: model slot is 7.5 long (along the spine) x 2.5 wide.
# On the panel the spine direction is vertical, so the slot is 2.5 wide x 7.5 tall.
SLOT_W, SLOT_H = 2.5, 7.5


def fill(img, w_mm, h_mm):
    """Scale to cover w x h mm, center-crop. Never stretches."""
    tw, th = round(w_mm / IN * DPI), round(h_mm / IN * DPI)
    img = img.convert("RGB")
    s = max(tw / img.width, th / img.height)
    r = img.resize((max(tw, round(img.width * s)), max(th, round(img.height * s))), Image.LANCZOS)
    l, t = (r.width - tw) // 2, (r.height - th) // 2
    return r.crop((l, t, l + tw, t + th))


def avg_color(img):
    return tuple(int(v) for v in ImageStat.Stat(img.convert("RGB")).mean)


def build_wrap(front, spine, back):
    """Return one RGB image of the full wrap including bleed. Panels are butted at the folds;
    the outer panels extend by BLEED, the spine panel extends only vertically."""
    fr = Image.open(front).convert("RGB")
    base = avg_color(fr)
    bk = Image.open(back).convert("RGB") if back else Image.new("RGB", (100, 100), base)
    if spine:
        sp = Image.open(spine).convert("RGB")
        if sp.width > sp.height:
            sp = sp.rotate(-90, expand=True)   # text reads top to bottom
    else:
        sp = Image.new("RGB", (100, 100), base)

    H = PANEL_H + 2 * BLEED
    wb, ws, wf = PANEL_W + BLEED, SPINE_W, PANEL_W + BLEED
    # Panel edges are rounded once and shared, so neighboring panels touch with no gap.
    # (A 1 px gap would show as a hairline along the fold.)
    total_px = round((wb + ws + wf) / IN * DPI)
    edges = [0, round(wb / IN * DPI), round((wb + ws) / IN * DPI), total_px]
    out = Image.new("RGB", (total_px, round(H / IN * DPI)))
    for im, a, b in ((bk, edges[0], edges[1]), (sp, edges[1], edges[2]), (fr, edges[2], edges[3])):
        piece = fill(im, (b - a) / DPI * IN, H)
        piece = piece.resize((b - a, out.height), Image.LANCZOS) if piece.size != (b - a, out.height) else piece
        out.paste(piece, (a, 0))
    return out


def draw_marks(c, x0, y0, guides=False):
    """x0,y0 = lower-left of the FINISHED wrap (not the bleed). All in points."""
    W, H = WRAP_W * MM, PANEL_H * MM
    folds = [PANEL_W * MM, (PANEL_W + SPINE_W) * MM]

    # The cut outline is the only mark touching the art. Every tick sits outside the bleed and is trimmed off.
    OFF = (BLEED + 0.6) * MM      # start 0.6 mm beyond the bleed
    LEN = 2.5 * MM
    c.setStrokeColorRGB(0.1, 0.1, 0.1)
    c.setLineWidth(0.25)
    # thin cut outline at the finished size (cut on or just outside it)
    c.rect(x0, y0, W, H)
    # fold ticks (top and bottom) line the spine panel up with the book's spine
    for fx in folds:
        c.line(x0 + fx, y0 + H + OFF, x0 + fx, y0 + H + OFF + LEN)
        c.line(x0 + fx, y0 - OFF, x0 + fx, y0 - OFF - LEN)
    # center ticks for the ribbon slot on the back and front panels
    c.setStrokeColorRGB(0.5, 0.5, 0.5)
    for cx in (PANEL_W / 2, PANEL_W + SPINE_W + PANEL_W / 2):
        c.line(x0 + cx * MM, y0 + H + OFF, x0 + cx * MM, y0 + H + OFF + LEN)
        c.line(x0 + cx * MM, y0 - OFF, x0 + cx * MM, y0 - OFF - LEN)
    for sx in (-1, 1):
        px = x0 + (0 if sx < 0 else W) + sx * OFF
        c.line(px, y0 + H / 2, px + sx * LEN, y0 + H / 2)
    # corner crop marks: lines that extend each cut edge past the art, so the cut is easy
    # to see on dark covers (all outside the bleed, trimmed off)
    c.setStrokeColorRGB(0.1, 0.1, 0.1)
    CL = 2.0 * MM
    for ex in (0, W):
        for ey, sy in ((0, -1), (H, 1)):                     # vertical ticks above and below
            c.line(x0 + ex, y0 + ey + sy * OFF, x0 + ex, y0 + ey + sy * (OFF + CL))
    for ey in (0, H):
        for ex, sx in ((0, -1), (W, 1)):                     # horizontal ticks left and right
            c.line(x0 + ex + sx * OFF, y0 + ey, x0 + ex + sx * (OFF + CL), y0 + ey)

    if guides:   # optional in-art guides: dashed fold lines and ribbon slot outlines
        c.setStrokeColorRGB(0.1, 0.1, 0.1)
        c.setDash(1.5, 1.5)
        for fx in folds:
            c.line(x0 + fx, y0, x0 + fx, y0 + H)
        c.setDash()
        c.setStrokeColorRGB(0.65, 0.65, 0.65)
        for cx in (PANEL_W / 2, PANEL_W + SPINE_W + PANEL_W / 2):
            px, py = x0 + cx * MM, y0 + (PANEL_H / 2) * MM
            c.roundRect(px - SLOT_W / 2 * MM, py - SLOT_H / 2 * MM,
                        SLOT_W * MM, SLOT_H * MM, SLOT_W / 2 * MM)
            c.line(px - 2 * MM, py, px + 2 * MM, py)
            c.line(px, py - 2 * MM, px, py + 2 * MM)


def set_spine(spine_in):
    """Switch spine width (inches) for regular 0.375 or thin 0.25 books."""
    global SPINE_W, WRAP_W
    SPINE_W = spine_in * IN
    WRAP_W = 2 * PANEL_W + SPINE_W


PANELS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "panels")


def panel_paths(names, panels=PANELS):
    """Book names -> (fronts, spines, backs). A missing spine or back becomes None."""
    def p(n, part):
        f = os.path.join(panels, f"{n}_{part}.png")
        return f if os.path.exists(f) else None
    fr = [p(n, "front") for n in names]
    missing = [n for n, f in zip(names, fr) if f is None]
    if missing:
        raise SystemExit(f"no front panel for: {', '.join(missing)} (looked in {panels})")
    return fr, [p(n, "spine") for n in names], [p(n, "back") for n in names]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--books", nargs="+", help="book names, panels read from --panels")
    ap.add_argument("--panels", default=PANELS)
    ap.add_argument("--front", nargs="+")
    ap.add_argument("--spine", nargs="*", default=[])
    ap.add_argument("--back", nargs="*", default=[])
    ap.add_argument("--guides", action="store_true",
                    help="draw dashed fold lines and slot outlines on the art (off by default)")
    ap.add_argument("--scale-check", action="store_true",
                    help="add a 50 mm ruler line at the bottom of the page (off by default)")
    ap.add_argument("--spine-in", type=float, default=0.375,
                    help="spine width in inches: 0.375 regular (default), 0.25 thin. One size per sheet.")
    a = ap.parse_args()
    if a.books:
        a.front, a.spine, a.back = panel_paths(a.books, a.panels)
    if not a.front:
        ap.error("give --books or --front")
    set_spine(a.spine_in)

    pw, ph = letter
    cell_w = (WRAP_W + 2 * BLEED) * MM
    cell_h = (PANEL_H + 2 * BLEED) * MM
    margin = 14 * MM
    gap = GAP * MM
    cols = max(1, int((pw - 2 * margin + gap) // (cell_w + gap)))
    c = canvas.Canvas(a.out, pagesize=letter)

    n = len(a.front)
    col = row = 0
    top = ph - margin - 3 * MM

    for i in range(n):
        img = build_wrap(a.front[i],
                         a.spine[i] if i < len(a.spine) else None,
                         a.back[i] if i < len(a.back) else None)
        x = margin + col * (cell_w + gap)
        y = top - cell_h - row * (cell_h + gap + 3 * MM)
        if y < margin + 8 * MM:
            c.showPage()
            row = 0
            y = top - cell_h
        c.drawImage(ImageReader(img), x, y, cell_w, cell_h)
        draw_marks(c, x + BLEED * MM, y + BLEED * MM, a.guides)
        c.setFont("Helvetica", 6)
        c.setFillColorRGB(0, 0, 0)
        label = a.books[i] if a.books else f"book {i+1}"
        c.drawString(x, y - 4.5 * MM, f"{label}   back | spine | front   ({a.spine_in:g} in spine, head of book = top of strip)")
        col += 1
        if col >= cols:
            col = 0
            row += 1

    if a.scale_check:   # optional 50 mm ruler for checking print scale (off by default)
        c.setLineWidth(0.5)
        c.setStrokeColorRGB(0, 0, 0)
        sx, sy = margin, margin * 0.55
        c.line(sx, sy, sx + 50 * MM, sy)
        c.line(sx, sy - 2, sx, sy + 2)
        c.line(sx + 50 * MM, sy - 2, sx + 50 * MM, sy + 2)
        c.setFont("Helvetica", 7)
        c.drawString(sx + 52 * MM, sy - 2, "this line must measure 50 mm. If not, print at 100% / Actual size.")
    c.save()
    print("wrote", a.out)


if __name__ == "__main__":
    main()
