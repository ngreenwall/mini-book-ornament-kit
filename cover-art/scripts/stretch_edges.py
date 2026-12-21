#!/usr/bin/env python3
"""Grow a panel by stretching its plain edge strips outward, along the grain.

For covers whose texture runs one way (wood grain, brushed metal, cloth with a strong weave
direction). crop_pad.py's --texture-fill needs plain columns to learn from and falls back to
flat color on busy grain, and mirroring shows kaleidoscope shapes. Stretching a plain strip
in the direction its streaks run keeps them looking like the same streaks, just longer.

  python stretch_edges.py src out [--trim L T R B] [--left SRC ADD] [--right SRC ADD]
      [--top SRC ADD] [--bottom SRC ADD]

--trim L T R B: drop columns and rows from each side first (photo edge light, scan slivers).
--left SRC ADD: the outer SRC columns (after trim) are stretched to SRC + ADD. Keep SRC inside
  the plain margin, short of any text. Same for --right; --top and --bottom work on rows.
Sides are done left, right, top, bottom; the output is wider by left ADD + right ADD and
taller by top ADD + bottom ADD. Image coordinates shift by trim L/T and left/top ADD.

Stretch only along the grain: vertical streaks take --top/--bottom, horizontal streaks take
--left/--right. Keep the stretch under about 3x (Ingrained's front tail took 2.9x cleanly);
more can smear knots and pores.
Then cut the panel with crop_pad.py (it reports 'no fill needed') or crop and resize.

Ingrained (wood, Dec 2026), from cover-art/scripts:
  front (vertical grain):  stretch_edges.py front_wide.png front_st.png --trim 0 3 0 3 \\
      --top 70 40 --bottom 48 90
  back (cream paper):      stretch_edges.py back_dsk.png back_st.png --left 65 72 \\
      --right 66 40 --top 88 32 --bottom 65 50
  spine (grain across it): stretch_edges.py ../cover-art-base/ingrained-spin.jpeg sp.png \\
      --trim 5 0 1 15 --left 61 55 --right 51 59 --top 110 40 --bottom 50 70
"""
import argparse
from PIL import Image


def _grow(im, side, src, add):
    """stretch the outer src columns on side ('left' or 'right') to src + add."""
    if not add:
        return im
    W, H = im.size
    if not 0 < src < W:
        raise SystemExit(f'--{side} SRC must be between 1 and {W - 1}')
    o = Image.new('RGB', (W + add, H))
    if side == 'left':
        o.paste(im.crop((0, 0, src, H)).resize((src + add, H), Image.BICUBIC), (0, 0))
        o.paste(im.crop((src, 0, W, H)), (src + add, 0))
    else:
        o.paste(im.crop((0, 0, W - src, H)), (0, 0))
        o.paste(im.crop((W - src, 0, W, H)).resize((src + add, H), Image.BICUBIC), (W - src, 0))
    return o


def stretch_edges(im, trim=(0, 0, 0, 0), left=(0, 0), right=(0, 0), top=(0, 0), bottom=(0, 0)):
    L, T, R, B = trim
    im = im.convert('RGB').crop((L, T, im.width - R, im.height - B))
    im = _grow(im, 'left', *left)
    im = _grow(im, 'right', *right)
    tr = Image.Transpose.TRANSPOSE
    im = _grow(im.transpose(tr), 'left', *top).transpose(tr)
    im = _grow(im.transpose(tr), 'right', *bottom).transpose(tr)
    return im


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--trim', type=int, nargs=4, default=[0, 0, 0, 0], metavar=('L', 'T', 'R', 'B'))
    for s in ('left', 'right', 'top', 'bottom'):
        ap.add_argument('--' + s, type=int, nargs=2, default=[0, 0], metavar=('SRC', 'ADD'))
    a = ap.parse_args()
    im = Image.open(a.src)
    out = stretch_edges(im, a.trim, a.left, a.right, a.top, a.bottom)
    for s in ('left', 'right', 'top', 'bottom'):
        src, add = getattr(a, s)
        if add and (src + add) / src > 3:
            print(f'note: {s} strip stretched x{(src + add) / src:.2f} (over 3 can smear knots and pores)')
    out.save(a.out)
    L, T = a.trim[0], a.trim[1]
    print(f'saved {a.out} {out.size[0]}x{out.size[1]}; src x -> x - {L} + {a.left[1]}, '
          f'y -> y - {T} + {a.top[1]} (outside the stretched strips)')


if __name__ == '__main__':
    main()
