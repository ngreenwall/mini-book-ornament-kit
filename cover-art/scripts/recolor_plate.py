#!/usr/bin/env python3
"""Recolor line art on a light background (a publisher's deboss or foil plate, a
one-color cover) into a cloth cover color, with an optional pressed-in look.

  python3 recolor_plate.py plate.jpg out.png --bg 160 153 93 --line 22 20 8
  python3 recolor_plate.py plate.jpg out.png --bg ... --line ... --blank-rows 165 801

Each pixel's lightness decides how far it sits between --line (full ink) and --bg
(plain paper), so mid tones such as stipple shading come out as in-between greens.

--style deboss  (default) lines look pressed in: a light lip below and right of each
                line and a soft shadow on its top-left wall (light from the top left)
--style raised  lines look raised: the lip and shadow swap sides
--style flat    plain two-color recolor
--lip, --shadow strength of the two effects (0 turns one off)
--levels D L    source lightness that maps to full ink (D) and plain paper (L);
                default: the 1st percentile and the median of the image
--blank-rows T B  paint rows above T and from B down with --bg (plate captions,
                  titles outside the cover frame)

Then cut panels from the output with crop_pad.py as for any digital flat.
Inkjets on vinyl often print darker than the screen: make a 1-wrap test print.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage as nd


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--bg', type=float, nargs=3, required=True, metavar=('R', 'G', 'B'))
    ap.add_argument('--line', type=float, nargs=3, required=True, metavar=('R', 'G', 'B'))
    ap.add_argument('--style', choices=['deboss', 'raised', 'flat'], default='deboss')
    ap.add_argument('--lip', type=float, default=0.55)
    ap.add_argument('--shadow', type=float, default=0.25)
    ap.add_argument('--levels', type=float, nargs=2, metavar=('DARK', 'LIGHT'))
    ap.add_argument('--blank-rows', type=int, nargs=2, metavar=('TOP', 'BOTTOM'))
    a = ap.parse_args()

    L = np.asarray(Image.open(a.src).convert('L')).astype(float)
    dark, light = a.levels or (np.percentile(L, 1), np.median(L))
    print(f'levels: ink {dark:.0f}, paper {light:.0f}')
    bg, line = np.array(a.bg), np.array(a.line)
    t = np.clip((L - dark) / (light - dark), 0, 1)       # 1 = paper, 0 = full ink
    img = line + t[..., None] * (bg - line)

    if a.style != 'flat':
        m = nd.gaussian_filter(1 - t, 0.6)                # ink amount
        sign = 1 if a.style == 'deboss' else -1
        sh = lambda arr, dx, dy: nd.shift(arr, (sign * dy, sign * dx), order=1, mode='nearest')
        lip = np.clip(sh(m, 0.7, 1.2) - m, 0, 1)          # surface beside the line, facing the light
        shade = np.clip(m - sh(m, 0.8, 0.8), 0, 1)        # line wall away from the light
        hi = bg + 0.45 * (255 - bg)
        img = img + a.lip * lip[..., None] * (hi - img)
        img = img * (1 - a.shadow * shade[..., None])

    out = np.clip(img, 0, 255).round().astype(np.uint8)
    if a.blank_rows:
        out[:a.blank_rows[0]] = np.round(bg).astype(np.uint8)
        out[a.blank_rows[1]:] = np.round(bg).astype(np.uint8)
    Image.fromarray(out).save(a.out)
    print(f'saved {a.out}  bg {tuple(int(v) for v in bg)}  line {tuple(int(v) for v in line)}  style {a.style}')


if __name__ == '__main__':
    main()
