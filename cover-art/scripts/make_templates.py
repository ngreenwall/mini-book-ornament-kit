#!/usr/bin/env python3
"""Build the design templates in templates/ and the example book in panels/.

  python make_templates.py

Writes:
  templates/guide-front.png, guide-back.png        1592 x 2400 px panel guides
  templates/guide-spine-regular.png (392 x 2400)   3/8 in spine
  templates/guide-spine-thin.png    (261 x 2400)   1/4 in spine
  templates/blank-wraps-regular.pdf, -thin.pdf     6 blank wraps per Letter page, fold
                                                   lines and ribbon slot drawn, to draw on
  panels/example_front.png, _spine.png, _back.png  a plain sample cover for testing the setup

Guide colors: gray = bleed (trimmed off), red = cut line, orange dashed = safe line
(keep text inside it), blue = fold, gray rounded box = ribbon slot (stack books only).
Panel files are the size split_jacket.py writes (2400 px tall, about 1045 dpi on the book).
"""
import os
import sys
import tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_wrap_sheet as mws  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
TEMPLATES = os.path.join(ROOT, 'templates')
PANELS = os.path.join(HERE, '..', 'panels')

H = 2400
W_PANEL, W_SPINE, W_THIN = 1592, 392, 261
PXMM = H / (57.15 + 2 * 0.6)          # 41.13 px per mm
BLEED = 0.6
SAFE_CUT = 1.5                        # text at least this far inside the cut
SAFE_FOLD = 1.0                       # frames and text about this far from a fold
SPINE_MARGIN = 0.8                    # spine text margin each side


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:                 # Pillow older than 10.1
        return ImageFont.load_default()


def px(mm):
    return round(mm * PXMM)


def dashed_rect(d, box, color, width=4, dash=30):
    l, t, r, b = box
    for x in range(l, r, dash * 2):
        d.line([(x, t), (min(x + dash, r), t)], fill=color, width=width)
        d.line([(x, b), (min(x + dash, r), b)], fill=color, width=width)
    for y in range(t, b, dash * 2):
        d.line([(l, y), (l, min(y + dash, b))], fill=color, width=width)
        d.line([(r, y), (r, min(y + dash, b))], fill=color, width=width)


def guide(kind, width, spine_label=''):
    """kind: front (fold on the left), back (fold on the right) or spine (folds both sides)."""
    im = Image.new('RGB', (width, H), 'white')
    d = ImageDraw.Draw(im)
    gray, red, orange, blue = (215, 215, 215), (220, 40, 40), (240, 140, 0), (40, 110, 220)
    b = px(BLEED)
    # visible area (what shows on the book)
    if kind == 'front':
        vis = (0, b, width - b, H - b)
    elif kind == 'back':
        vis = (b, b, width, H - b)
    else:
        vis = (0, b, width, H - b)
    # bleed: everything outside the visible area
    d.rectangle((0, 0, width, b), fill=gray)
    d.rectangle((0, H - b, width, H), fill=gray)
    if kind == 'front':
        d.rectangle((width - b, 0, width, H), fill=gray)
    if kind == 'back':
        d.rectangle((0, 0, b, H), fill=gray)
    # cut line
    d.rectangle(vis, outline=red, width=4)
    # folds
    if kind in ('front', 'spine'):
        d.line([(1, 0), (1, H)], fill=blue, width=6)
    if kind in ('back', 'spine'):
        d.line([(width - 2, 0), (width - 2, H)], fill=blue, width=6)
    # safe line
    s, f = px(SAFE_CUT), px(SAFE_FOLD)
    if kind == 'front':
        safe = (vis[0] + f, vis[1] + s, vis[2] - s, vis[3] - s)
    elif kind == 'back':
        safe = (vis[0] + s, vis[1] + s, vis[2] - f, vis[3] - s)
    else:
        m = px(SPINE_MARGIN)
        safe = (m, vis[1] + s, width - m, vis[3] - s)
    dashed_rect(d, safe, orange)
    # ribbon slot on front and back (stack books): 2.5 x 7.5 mm, centered on the visible panel
    if kind != 'spine':
        cx, cy = (vis[0] + vis[2]) / 2, (vis[1] + vis[3]) / 2
        sw, sh = px(2.5), px(7.5)
        d.rounded_rectangle((cx - sw / 2, cy - sh / 2, cx + sw / 2, cy + sh / 2),
                            radius=sw // 2, outline=(150, 150, 150), width=4)
    # labels
    big, small = font(70 if kind != 'spine' else 40), font(34 if kind != 'spine' else 24)
    title = {'front': 'FRONT', 'back': 'BACK', 'spine': 'SPINE'}[kind]
    tx = safe[0] + 20
    d.text((tx, safe[1] + 30), title, fill=(60, 60, 60), font=big)
    d.text((tx, safe[1] + 120 if kind != 'spine' else safe[1] + 80), 'HEAD (top of book)',
           fill=(60, 60, 60), font=small)
    if kind != 'spine':
        lines = [f'{width} x {H} px', 'gray = bleed (trimmed off)', 'red = cut line',
                 'orange dashed = keep text inside', 'blue = fold',
                 'rounded box = ribbon slot', '(stack books only)',
                 'Hide this layer before export.']
        y = safe[3] - 60 * len(lines) - 20
        for ln in lines:
            d.text((tx, y), ln, fill=(90, 90, 90), font=small)
            y += 60
    else:
        d.text((tx, safe[3] - 80), spine_label, fill=(90, 90, 90), font=small)
    return im


def example_panels():
    """A plain sample book so a new setup can be tested end to end (sheets.py add example)."""
    navy, cream = (32, 48, 86), (238, 226, 196)
    out = {}
    for kind, w in (('front', W_PANEL), ('back', W_PANEL), ('spine', W_SPINE)):
        im = Image.new('RGB', (w, H), navy)
        d = ImageDraw.Draw(im)
        if kind == 'front':
            fr = (px(3), px(4), w - px(4.2), H - px(4))
            d.rectangle(fr, outline=cream, width=10)
            d.text((w / 2 - 20, H * 0.40), 'EXAMPLE', fill=cream, font=font(170), anchor='mm')
            d.text((w / 2 - 20, H * 0.52), 'a mini book', fill=cream, font=font(90), anchor='mm')
        elif kind == 'back':
            fr = (px(4.2), px(4), w - px(3), H - px(4))
            d.rectangle(fr, outline=cream, width=10)
            d.text((w / 2 + 20, H * 0.5), 'back cover', fill=cream, font=font(80), anchor='mm')
        else:
            sp = Image.new('RGB', (H - 2 * px(8), w), navy)
            ImageDraw.Draw(sp).text((sp.width / 2, sp.height / 2), 'EXAMPLE', fill=cream,
                                    font=font(150), anchor='mm')
            im.paste(sp.rotate(-90, expand=True), (0, px(8)))
        out[kind] = im
    return out


def blank_sheet(path, spine_in):
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, 'white.png')
        Image.new('RGB', (W_PANEL, H), 'white').save(f)
        sys.argv = ['make_wrap_sheet.py', path, '--front'] + [f] * 6 + \
                   ['--guides', '--scale-check', '--spine-in', str(spine_in)]
        mws.main()


def main():
    os.makedirs(TEMPLATES, exist_ok=True)
    guide('front', W_PANEL).save(os.path.join(TEMPLATES, 'guide-front.png'))
    guide('back', W_PANEL).save(os.path.join(TEMPLATES, 'guide-back.png'))
    guide('spine', W_SPINE, '3/8 in').save(os.path.join(TEMPLATES, 'guide-spine-regular.png'))
    guide('spine', W_THIN, '1/4 in').save(os.path.join(TEMPLATES, 'guide-spine-thin.png'))
    blank_sheet(os.path.join(TEMPLATES, 'blank-wraps-regular.pdf'), 0.375)
    blank_sheet(os.path.join(TEMPLATES, 'blank-wraps-thin.pdf'), 0.25)
    os.makedirs(PANELS, exist_ok=True)
    for kind, im in example_panels().items():
        im.save(os.path.join(PANELS, f'example_{kind}.png'))
    print('wrote templates/ and panels/example_*.png')


if __name__ == '__main__':
    main()
