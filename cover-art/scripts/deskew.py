#!/usr/bin/env python3
"""Measure and fix scan tilt using one straight vertical edge (a fold or a panel edge).

  python3 deskew.py scan.jpg out.png X0 X1 [--rows Y0 Y1]

X0..X1 is a column range that contains ONE clear vertical color edge (for example the
spine/front fold). For each row the script finds the strongest color change in that range,
fits a straight line (outliers dropped), rotates the scan so the line is vertical, then
re-measures. It prints the angle, the edge x after the fix, and the rotation wedge size,
so you can crop the corners clean (or fill them). Tilt under 0.15 degrees is left alone.

--horizontal: X0 X1 are a ROW range holding one clear horizontal edge (a frame's top rule, the
board's top edge) and --rows becomes a column range. Use it when the vertical edges are weak
(photo with a hinge crease or soft board edge, like the Hazardous Tales front). Measure a top
and a bottom edge (or left and right) once each: if they disagree by more than about 0.3
degrees the photo has keystone (taken at an angle); rotate by their average and expect about
half the difference to remain.

--angle A: no edge to measure (a photo cropped inside the board edges, Ranger's Apprentice
back). Read the tilt from a long text baseline instead: rows at its left and right end,
A = atan(rise / run) in degrees, + when the line rises to the right (same sign this script
prints). X0 X1 are not needed. --crop trims the rotation wedges off all four sides.
  python3 deskew.py back.jpeg back-deskew.png --angle 0.39 --crop
"""
import argparse
import numpy as np
from PIL import Image


def edge_line(a, x0, x1, y0, y1, step=10):
    ys, xs = [], []
    for y in range(y0, y1, step):
        row = a[y:y + 5, x0:x1].mean(0)                       # 5-row average cuts noise
        c = np.cumsum(np.vstack([np.zeros((1, 3)), row]), 0)
        B = 15                                                 # compare 15 px blocks each side
        left = (c[B:-B] - c[:-2 * B]) / B
        right = (c[2 * B:] - c[B:-B]) / B
        g = np.linalg.norm(right - left, axis=1)
        ys.append(y); xs.append(x0 + B + int(np.argmax(g)))
    ys, xs = np.array(ys, float), np.array(xs, float)
    keep = np.ones(len(ys), bool)
    for _ in range(5):                                         # robust line fit
        k, b = np.polyfit(ys[keep], xs[keep], 1)
        r = np.abs(xs - (k * ys + b))
        keep = r < max(3.0, 2.5 * np.median(r[keep]))
    return k, b, keep.mean()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('x0', type=int, nargs='?'); ap.add_argument('x1', type=int, nargs='?')
    ap.add_argument('--angle', type=float, help='rotate by this tilt instead of measuring an edge')
    ap.add_argument('--crop', action='store_true', help='trim the rotation wedges off every side')
    ap.add_argument('--rows', type=int, nargs=2, default=None)
    ap.add_argument('--horizontal', action='store_true', help='X0 X1 is a row range with a horizontal edge')
    a = ap.parse_args()
    im = Image.open(a.src).convert('RGB')
    arr = np.asarray(im, float)
    H, W = arr.shape[:2]
    view = (lambda x: x.transpose(1, 0, 2)) if a.horizontal else (lambda x: x)
    L = W if a.horizontal else H
    y0, y1 = a.rows or (int(L * 0.05), int(L * 0.95))
    if a.angle is not None:
        ang = a.angle
        r = im.rotate(-ang, resample=Image.BICUBIC, expand=False,
                      fillcolor=tuple(int(v) for v in np.median(arr.reshape(-1, 3), 0)))
        t = abs(np.tan(np.radians(ang)))
        cx, cy = int(np.ceil(t * H / 2)) + 2, int(np.ceil(t * W / 2)) + 2
        if a.crop:
            r = r.crop((cx, cy, W - cx, H - cy))
        r.save(a.out)
        print(f'rotated {ang:+.2f} deg' + (f', cropped {cx} px left/right and {cy} px top/bottom'
                                           if a.crop else f'; wedges reach ~{cx} px (sides) and ~{cy} px (top/bottom)'),
              f'-> {r.size[0]}x{r.size[1]}')
        return
    if a.x0 is None or a.x1 is None:
        ap.error('give X0 X1 (an edge to measure) or --angle')
    k, b, inl = edge_line(view(arr), a.x0, a.x1, y0, y1)
    ang = np.degrees(np.arctan(k)) * (-1 if a.horizontal else 1)
    print(f'edge slope {k:+.5f} -> tilt {ang:+.2f} deg ({inl:.0%} rows on the line)')
    if inl < 0.8:
        print('WARNING: weak edge, under 80% of rows agree. Pick a sharper edge (art vs flat color) '
              'and rerun, or check the result by eye.')
    if abs(ang) < 0.15:
        im.save(a.out); print('tilt under 0.15 deg, saved unrotated'); return
    fill = tuple(int(v) for v in np.median(arr.reshape(-1, 3), 0))
    r = im.rotate(-ang, resample=Image.BICUBIC, expand=False, fillcolor=fill)
    r.save(a.out)
    k2, b2, _ = edge_line(view(np.asarray(r, float)), a.x0, a.x1, y0, y1)
    wedge = int(np.ceil(abs(np.tan(np.radians(ang))) * max(W, H))) + 2
    print(f'after: slope {k2:+.5f}, edge at {"y" if a.horizontal else "x"} ~ {k2 * L / 2 + b2:.0f}')
    print(f'rotation wedges reach ~{wedge} px in from each edge at the far corners: '
          f'crop them off, or fill them if the panel needs those pixels')


if __name__ == '__main__':
    main()
