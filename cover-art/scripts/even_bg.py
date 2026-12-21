#!/usr/bin/env python3
"""Even out a plain background on a finished panel, keeping its grain, text, bands and boxes.

For photos of covers with a flat printed background (Penguin black, solid colors) where the
panels came out in different tints or with lighting gradients. match_panels.py needs a colored
background; flat_panel.py works on raw scans and treats bands and label boxes as stickers.
This works on finished panels (panels/NAME_*.png) and only moves the smooth background field.

  python even_bg.py IN OUT --target R G B [--rows A B] [--keep-blob ROW] [--keep X0 Y0 X1 Y1]
  python even_bg.py SPINE OUT --between BACK FRONT [--bright-rows A B]

--target R G B: the background's smooth field becomes R G B everywhere (grain kept). Use one
  value on back, spine and front, so the folds match.
--between BACK FRONT: for a spine. Each row's target is the midpoint of the back's and front's
  background at the folds (40 px strips), so a spine sits between two differently lit covers.
--bright-rows A B (with --between): also tint the bright pixels in rows A..B (a cream band)
  so their median meets the midpoint of the back's and front's bright pixels in those rows.
--rows A B: change only rows A..B (the plain part of a front below its art).
--keep-blob ROW: keep the largest bright blob (L > 180) at or below ROW untouched (a price
  and barcode box with a photo inside, whose dark pixels would otherwise be shifted).
--keep X0 Y0 X1 Y1: keep a box untouched (repeatable).

Ink (left alone) is anything brighter than its surroundings by --contrast (35), brighter than
200, or saturated over 55. A plain absolute threshold skipped glare corners and left blotches.
The field skips --halo px (10) around ink and kept areas, or sharpening halos next to boxes
show as dark frames.

Persuasion (Penguin black, Dec 2026), from cover-art/scripts:
  even_bg.py spine_geo.png ../panels/persuasion_spine.png --between ../panels/persuasion_back.png \\
      ../panels/persuasion_front.png --bright-rows 1480 1750
  even_bg.py ../panels/persuasion_back.png ../panels/persuasion_back.png --target 64 63 60 --keep-blob 1850
  even_bg.py ../panels/persuasion_spine.png ../panels/persuasion_spine.png --target 64 63 60
  even_bg.py ../panels/persuasion_front.png ../panels/persuasion_front.png --target 64 63 60 --rows 1725 2400
"""
import argparse
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, binary_dilation, label


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(float)


def ink_mask(s, contrast=35, dilate=3):
    L = s.mean(2)
    sat = s.max(2) - s.min(2)
    ink = ((L - gaussian_filter(L, 40)) > contrast) | (L > 200) | (sat > 55)
    return binary_dilation(ink, iterations=dilate)


def fold_rows(a, x0, x1, bright=False):
    """per-row median of plain (or bright) pixels in a column strip, filled across gaps"""
    H = a.shape[0]
    out = np.full((H, 3), np.nan)
    for y in range(0, H, 20):
        p = a[max(0, y - 30):y + 30, x0:x1].reshape(-1, 3)
        L = p.mean(1)
        p = p[L > 200] if bright else p[L < 130]
        if len(p) > 100:
            out[y] = np.median(p, 0)
    ys = np.arange(H)
    ok = np.isfinite(out[:, 0])
    if not ok.any():
        raise SystemExit('no plain background found in a fold strip')
    return np.stack([np.interp(ys, ys[ok], out[ok, c]) for c in range(3)], 1)


def even(s, target_rows, keep, contrast=35, halo=10, sigma=25):
    """shift the smooth background field of s to target_rows (H x 3), outside ink and keep"""
    ink = ink_mask(s, contrast)
    use = ~ink & ~keep
    fieldmask = (~binary_dilation(ink | keep, iterations=halo)).astype(float)
    num = np.stack([gaussian_filter(s[..., c] * fieldmask, sigma) for c in range(3)], -1)
    field = num / np.maximum(gaussian_filter(fieldmask, sigma)[..., None], 1e-3)
    w = gaussian_filter(use.astype(float), 1.5)[..., None]
    out = np.clip(s + (target_rows[:, None, :] - field) * w, 0, 255)
    m = fieldmask > 0
    return out, np.median(field[m], 0) if m.any() else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('src'); ap.add_argument('out')
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--target', type=float, nargs=3, metavar=('R', 'G', 'B'))
    g.add_argument('--between', nargs=2, metavar=('BACK', 'FRONT'))
    ap.add_argument('--bright-rows', type=int, nargs=2, metavar=('A', 'B'))
    ap.add_argument('--rows', type=int, nargs=2, metavar=('A', 'B'))
    ap.add_argument('--keep-blob', type=int, metavar='ROW')
    ap.add_argument('--keep', type=int, nargs=4, action='append', default=[], metavar=('X0', 'Y0', 'X1', 'Y1'))
    ap.add_argument('--contrast', type=float, default=35)
    ap.add_argument('--halo', type=int, default=10)
    a = ap.parse_args()

    s = load(a.src)
    H, W = s.shape[:2]
    L = s.mean(2)
    keep = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in a.keep:
        keep[y0:y1, x0:x1] = True
    if a.rows:
        keep[:a.rows[0]] = True
        keep[a.rows[1]:] = True
    if a.keep_blob is not None:
        lab = np.zeros((H, W), bool)
        lab[a.keep_blob:] = L[a.keep_blob:] > 180
        lb, n = label(lab)
        if n:
            big = np.argmax(np.bincount(lb.ravel())[1:]) + 1
            ys, xs = np.where(lb == big)
            keep[ys.min() + 2:ys.max() - 1, xs.min() + 2:xs.max() - 1] = True
            print(f'kept blob x {xs.min()}..{xs.max()}, y {ys.min()}..{ys.max()}')

    if a.target:
        tgt = np.tile(np.asarray(a.target, float), (H, 1))
    else:
        b, f = load(a.between[0]), load(a.between[1])
        if b.shape[0] != H or f.shape[0] != H:
            raise SystemExit('back, spine and front must be the same height (finished panels)')
        tgt = gaussian_filter1d((fold_rows(b, b.shape[1] - 40, b.shape[1]) + fold_rows(f, 0, 40)) / 2, 40, axis=0)

    out, before = even(s, tgt, keep, a.contrast, a.halo)
    if before is not None:
        print('background field median', before.astype(int).tolist(), '->', np.median(tgt, 0).astype(int).tolist())

    if a.bright_rows:
        if not a.between:
            raise SystemExit('--bright-rows needs --between')
        r0, r1 = a.bright_rows
        def bright(x, x0, x1):
            p = x[r0:r1, x0:x1].reshape(-1, 3)
            p = p[p.mean(1) > 200]
            if len(p) < 50:
                raise SystemExit('too few bright pixels in --bright-rows')
            return np.median(p, 0)
        want = (bright(b, b.shape[1] - 140, b.shape[1]) + bright(f, 0, 140)) / 2
        gain = want / bright(out, 0, W)
        band = out[r0:r1]
        wt = np.clip((band.mean(2, keepdims=True) - 120) / 80, 0, 1)
        out[r0:r1] = np.clip(band * (1 + (gain - 1) * wt), 0, 255)
        print('bright rows', r0, r1, 'target', want.astype(int).tolist(), 'gain', gain.round(3).tolist())

    Image.fromarray(out.round().astype(np.uint8)).save(a.out)
    print('saved', a.out)


if __name__ == '__main__':
    main()
