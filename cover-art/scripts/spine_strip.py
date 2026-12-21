#!/usr/bin/env python3
"""Build a spine panel from a spine photo that is narrower than the printed spine.

  python spine_strip.py scan.png NAME --pxmm 35.2 --x0 10 --x1 152 --cy 1030 [--thin]
      [--lim Y:X,Y:X,...] [--adapt X_LOW] [--bg-rgb R G B TOL]

Use when a real spine is much narrower (relative to height) than the mini book's spine, so the
art has to sit as a strip in the middle with plain background either side (Hazardous Tales:
4 mm of art on a 6.35 mm spine). crop_pad.py's smooth fill picked up nearby art (blue smears)
and went dark where the photo's light changed; this keeps the fill to the background color.

--pxmm: photo px per mm (pick it so the art fits the height with about 1.5 mm to each cut;
  it can be bigger than true scale so the strip fills more of the spine).
--x0 --x1: photo columns kept (drop the dark curved edges).
--cy: photo row that lands on the panel's vertical center.
--lim Y:X,...: right limit by photo row, piecewise linear (when a neighbor's edge or edge
  light shows on the right side in some rows only).
--adapt X_LOW: rows that are only background from X_LOW out to the limit are cut at X_LOW
  (drops the pale edge-light line next to plain background; rows with art keep the --lim
  width, padded 8 rows and eased).
--bg-rgb R G B TOL: background color and tolerance. Default: the median of the strip's
  outer columns, TOL 45.
--edge-fill: each side continues the strip's own edge colors, row by row (blurred along the
  rows), instead of one background color. Use when the spine has several background zones
  (Ranger's Apprentice: grey stone at the head, a dark band, blue art at the tail); one
  color showed as grey bands beside the blue. Grain is matched to the photo, edges are
  feathered 5 px. --edge-skip N ignores N photo rows at the head and tail when sampling
  (the photo's edge light there tinted the tail fill pink; 15 worked).
Fill: per-row median background color (smoothed) plus matched grain; the strip's edges are
feathered where they are background. Writes panels/NAME_spine.png (split_jacket size).

Hazardous Tales (thin):
  spine_strip.py ../cover-art-base/hazardous-tales-spine-2.png ht --thin --pxmm 35.2 \\
      --x0 10 --x1 152 --cy 1030 --lim 0:147,790:147,830:141,1070:141,1110:126 --adapt 134
Ranger's Apprentice (thin, three background zones):
  spine_strip.py ../cover-art-base/ranger-spine-matched.png rangers --thin --pxmm 59.5 \\
      --x0 11 --x1 270 --cy 1710 --edge-fill --edge-skip 15
--flatten R G B: even out a dark, low-color background first (a photo of a black or charcoal
  spine with edge light: grey sides, near-black middle). Each column's background, measured in
  200-row bands on dark low-saturation pixels, is shifted to R G B; bright ink is protected.
  Pick R G B as the midpoint of the back and front background at the folds. Sets --bg-rgb to
  R G B 30 unless given. Without it the outer-column median picked the grey edge light and
  the dark strip showed as a band (Minecraft: The Island).
Minecraft: The Island (thin, charcoal spine with edge light):
  spine_strip.py ../cover-art-base/minecraft-spin.jpeg minecraft --thin --pxmm 60.1 \\
      --x0 6 --x1 192 --cy 1720 --flatten 59 52 39
"""
import argparse
import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d, gaussian_filter, maximum_filter1d, uniform_filter1d

H = 2400
PANEL_H = 58.35


def flatten_bg(src, target, band=200, dark=100, sat=30):
    """Shift each column's dark background (per row band) to target; protect bright ink."""
    nrow, ncol = src.shape[:2]
    L = src.mean(2)
    bg = (L < dark) & (src.max(2) - src.min(2) < sat)
    nb = (nrow + band - 1) // band
    colbg = np.full((nb, ncol, 3), np.nan, np.float32)
    for i in range(nb):
        sl = slice(i * band, min(nrow, (i + 1) * band))
        for x in range(ncol):
            m = bg[sl, x]
            if m.sum() > 20:
                colbg[i, x] = np.median(src[sl, x][m], 0)
    for c in range(3):
        v = colbg[..., c]
        fallback = np.nanmedian(v) if np.isfinite(v).any() else target[c]
        for x in range(ncol):
            ok = np.isfinite(v[:, x])
            v[:, x] = np.interp(np.arange(nb), np.where(ok)[0], v[ok, x]) if ok.any() else fallback
    colbg = gaussian_filter1d(gaussian_filter1d(colbg, 1.0, axis=0), 3, axis=1)
    yc = (np.arange(nb) + 0.5) * band
    ys = np.arange(nrow)
    full = np.stack([np.stack([np.interp(ys, yc, colbg[:, x, c]) for c in range(3)], -1)
                     for x in range(ncol)], 1)
    w = np.clip(1 - (L - 60) / 120, 0, 1)[..., None]
    return np.clip(src + (np.asarray(target, np.float32) - full) * w, 0, 255)



def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scan'); ap.add_argument('name')
    ap.add_argument('--pxmm', type=float, required=True)
    ap.add_argument('--x0', type=int, required=True)
    ap.add_argument('--x1', type=int, required=True)
    ap.add_argument('--cy', type=float, required=True)
    ap.add_argument('--thin', action='store_true')
    ap.add_argument('--lim')
    ap.add_argument('--adapt', type=int)
    ap.add_argument('--adapt-tol', type=float, default=85,
                    help='how far from the background color the pale edge light may be (--adapt)')
    ap.add_argument('--bg-rgb', type=float, nargs=4, metavar=('R', 'G', 'B', 'TOL'))
    ap.add_argument('--edge-fill', action='store_true',
                    help='each side continues its own edge colors row by row (several background zones)')
    ap.add_argument('--edge-skip', type=int, default=0,
                    help='photo rows at head and tail not sampled for the fill (edge light)')
    ap.add_argument('--flatten', type=float, nargs=3, metavar=('R', 'G', 'B'),
                    help='even out a dark low-color background (edge light) to this color first')
    ap.add_argument('--out-dir', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'panels'))
    a = ap.parse_args()
    W = 261 if a.thin else 392
    out_pxmm = H / PANEL_H
    X0, X1 = a.x0, a.x1

    im = Image.open(a.scan).convert('RGB')
    src = np.asarray(im, np.float32)
    if a.flatten:
        src = flatten_bg(src, a.flatten)
        im = Image.fromarray(src.round().astype(np.uint8))
        if not a.bg_rgb:
            a.bg_rgb = list(a.flatten) + [30.0]
        print('flattened background to', [int(v) for v in a.flatten])
    nrow = src.shape[0]
    s = out_pxmm / a.pxmm
    if a.bg_rgb:
        bgc, tol = np.array(a.bg_rgb[:3]), a.bg_rgb[3]
    else:
        edge = np.concatenate([src[:, X0:X0 + 6], src[:, X1 - 12:X1 - 6]], 1).reshape(-1, 3)
        bgc, tol = np.median(edge, 0), 45.0
    dist = np.sqrt(((src - bgc) ** 2).sum(-1))
    bg = dist < tol
    print('background color', bgc.round().astype(int).tolist(), 'tol', tol)

    ys = np.arange(nrow)
    lim = np.full(nrow, float(X1))
    if a.lim:
        pts = [tuple(float(v) for v in t.split(':')) for t in a.lim.split(',')]
        lim = np.interp(ys, [p[0] for p in pts], [p[1] for p in pts])
    if a.adapt:
        near = dist < a.adapt_tol
        art_row = np.array([not near[y, a.adapt:int(lim[y])].all() for y in range(nrow)])
        art_row = maximum_filter1d(art_row.astype(np.uint8), 17).astype(bool)
        lim = uniform_filter1d(np.where(art_row, lim, np.minimum(lim, a.adapt)).astype(np.float32), 7)

    # per-row background color from the kept columns (tighter tolerance than the feather mask,
    # so dark anti-aliased art edges do not tint the fill)
    core = dist < tol * 0.6
    rows = np.full((nrow, 3), np.nan, np.float32)
    for y in range(nrow):
        m = core[y, X0:int(lim[y])]
        if m.sum() > 6:
            rows[y] = np.median(src[y, X0:int(lim[y])][m], axis=0)
    def smooth_rows(r):
        r = r.copy()
        if a.edge_skip:
            r[:a.edge_skip] = np.nan; r[nrow - a.edge_skip:] = np.nan
        for c in range(3):
            ok = ~np.isnan(r[:, c])
            r[:, c] = gaussian_filter1d(np.interp(ys, ys[ok], r[ok, c]), 25)
        return r
    srcy = np.clip(a.cy + (np.arange(H) + 0.5 - H / 2) / s, 0, nrow - 1)
    at = lambda r: np.stack([np.interp(srcy, ys, r[:, c]) for c in range(3)], 1)
    sw0 = int(round((X1 - X0) * s)); x_off0 = (W - sw0) // 2
    if a.edge_fill:
        Lc = smooth_rows(np.median(src[:, X0 + 2:X0 + 10], 1))
        Rc = smooth_rows(np.stack([np.median(src[y, int(lim[y]) - 10:int(lim[y]) - 2], 0) for y in range(nrow)]))
        u = np.clip((np.arange(W) + 0.5 - x_off0) / max(sw0, 1), 0, 1)[None, :, None]
        canvas = at(Lc)[:, None, :] * (1 - u) + at(Rc)[:, None, :] * u
        edge = src[:, X0 + 2:X0 + 14]
        grain = 0.45 * float((edge - gaussian_filter(edge, (3, 3, 0))).std())
    else:
        rows = smooth_rows(rows)
        canvas = np.repeat(at(rows)[:, None, :], W, 1)
        grain = 7.0

    # strip and its alpha (soft right limit, feathered edges over background)
    sw, sh = int(round((X1 - X0) * s)), int(round(nrow * s))
    strip = np.asarray(im.crop((X0, 0, X1, nrow)).resize((sw, sh), Image.LANCZOS), np.float32)
    cut_col = (np.interp((np.arange(sh) + 0.5) / s, ys, lim) - X0) * s
    alpha = np.clip((cut_col[:, None] - (np.arange(sw)[None, :] + 0.5)) / 3 + 0.5, 0, 1)
    is_bg = np.sqrt(((strip - bgc) ** 2).sum(-1)) < tol
    if a.edge_fill:
        is_bg[:] = True          # fill continues the edge colors, so feather every edge
    f = 5 if a.edge_fill else 6
    for k in range(f):
        t = (k + 1) / (f + 1)
        for idx in (k, sh - 1 - k):
            alpha[idx] = np.where(is_bg[idx], np.minimum(alpha[idx], t), alpha[idx])
        alpha[:, k] = np.where(is_bg[:, k], np.minimum(alpha[:, k], t), alpha[:, k])

    top = int(round(H / 2 - a.cy * s))
    x_off = (W - sw) // 2
    y0, y1 = max(0, top), min(H, top + sh)
    sl = slice(y0 - top, y1 - top)
    al = alpha[sl][..., None]
    canvas[y0:y1, x_off:x_off + sw] = al * strip[sl] + (1 - al) * canvas[y0:y1, x_off:x_off + sw]
    noise = gaussian_filter(np.random.default_rng(3).normal(0, 1, (H, W)), 1.1)
    noise *= grain / noise.std() if a.edge_fill else grain
    fillmask = np.ones((H, W), np.float32)
    fillmask[y0:y1, x_off:x_off + sw] = 1 - alpha[sl]
    canvas += (noise * gaussian_filter(fillmask, 1.5))[..., None]

    out = os.path.join(a.out_dir, f'{a.name}_spine.png')
    Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8)).save(out)
    tm = (y0 + (0 if top >= 0 else 0)) / out_pxmm
    print(f'saved {out} {W}x{H}; strip {sw}x{sh} px, art width {sw / out_pxmm:.2f} mm of '
          f'{W / out_pxmm:.2f}; strip covers panel rows {y0}..{y1}')
    if top > H * 0.6 / PANEL_H + 10 or top + sh < H * (1 - 0.6 / PANEL_H) - 10:
        print('WARNING: the photo strip stops inside the cut at the head or tail; lower --pxmm '
              'or move --cy')


if __name__ == '__main__':
    main()
