#!/usr/bin/env python3
"""Cut one panel from a single-panel scan (separate front, spine and back scans) at a fixed
scale, when the panel needs a little more than the scan holds (bleed past the board edge,
a curved spine's edge shading).

  python crop_pad.py scan.png out.png --kind front|back|spine [--thin] --pxmm 43.6 \
      --cx X --cy Y [--keep-x L R]

The panel (38.7 x 58.35 mm with bleed; spine 9.525 or 6.35 x 58.35) is centered on scan
point (--cx, --cy) at --pxmm scan px per mm, the same value for all three panels of a book so
art sizes match across the folds. Anything outside the scan, or outside --keep-x L R (scan
columns to keep, e.g. to drop a curved spine's dark edges), is filled with the smooth
background color (art masked out) plus fine grain matched to the scan. Use only where that
strip is plain background. Output is split_jacket.py size (2400 px tall).

--fit works out --pxmm, --cx and --cy for you from the box that must stay clear (text,
logos, barcode): --content L T R B in scan px, or --content-rgb R G B TOL --region L T R B
to find it by color (e.g. white text: 255 255 255 40). Margins: --cut-mm from the cut
(default 1.8, text needs 1.5+) and --fold-mm from the fold (default 1.0; spines 0.8 each
side). --pxmm becomes a minimum (pass the other panels' value to match sizes; the art is
shrunk only if the content would not fit). The box is centered when it can be, otherwise
held at the margins. --v-align scan-top or scan-bottom pins the panel's top or bottom edge
to the scan's (no fill over busy art there; all vertical fill goes to the other end).
It prints the clearances it got, in mm, before cutting.

Photos of real books (cloth or textured boards): --trim T B drops glary or shadowed edge rows
first, and --texture-fill builds the head and tail from the photo's own texture (texture_fill.py)
so there is no flat band. Hazardous Tales front:
  python crop_pad.py hazardous-tales-front-deskew.png ht_front.png --kind front --fit \
      --content 46 35 965 1312 --cut-mm 1.2 --fold-mm 1.0 --trim 9 9 --texture-fill

  python crop_pad.py phb-full.png phb_back.png --kind back --fit \
      --content-rgb 255 255 255 40 --region 0 940 1238 1520 --cut-mm 1.85 --v-align scan-top
"""
import argparse
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, median_filter

H = 2400
W = dict(front=1592, back=1592, spine=392, spine_thin=261)
MM = dict(front=38.7, back=38.7, spine=9.525, spine_thin=6.35)
PANEL_H = 58.35


def fit(a, src, wmm):
    """Set a.pxmm, a.cx, a.cy so the content box clears the cut and fold margins."""
    if a.content:
        L, T, R, B = a.content
    elif a.content_rgb and a.region:
        rl, rt, rr, rb = (int(v) for v in a.region)
        sub = src[rt:rb, rl:rr]
        m = np.sqrt(((sub - a.content_rgb[:3]) ** 2).sum(-1)) < a.content_rgb[3]
        cols, rows = np.where(m.sum(0) > 2)[0], np.where(m.sum(1) > 2)[0]
        if not len(cols):
            raise SystemExit('no content of that color in --region')
        L, R, T, B = cols.min() + rl, cols.max() + rl + 1, rows.min() + rt, rows.max() + rt + 1
        print(f'content found: x {L:.0f}..{R:.0f}, y {T:.0f}..{B:.0f}')
    else:
        raise SystemExit('--fit needs --content, or --content-rgb with --region')
    BL, VIS_W, VIS_H = 0.6, wmm - (0.6 if a.kind != 'spine' else 0), PANEL_H - 1.2
    cut = a.cut_mm
    fold = a.fold_mm if a.fold_mm is not None else (0.8 if a.kind == 'spine' else 1.0)
    side = 2 * fold if a.kind == 'spine' else cut + fold
    w, h = R - L, B - T
    need = max(w / (VIS_W - side), h / (VIS_H - 2 * cut))
    p = max(need, a.pxmm or 0)
    if a.pxmm and need > a.pxmm:
        print(f'content needs a {100 * (1 - a.pxmm / need):.1f}% shrink to fit the margins')
    # horizontal gaps (px) inside the visible panel
    slack = VIS_W * p - w
    if a.kind == 'spine':
        g_left = slack / 2
    else:
        g_fold, g_cut = slack / 2, slack / 2
        if g_fold < fold * p or g_cut < cut * p:
            g_cut = max(cut * p, slack - max(fold * p, slack / 2)) if g_cut < cut * p else slack - fold * p
            g_cut = max(g_cut, cut * p); g_fold = slack - g_cut
        g_left = g_fold if a.kind == 'front' else g_cut
    x0 = L - g_left - (BL * p if a.kind == 'back' else 0)          # panel left edge incl. bleed
    # vertical
    ch = PANEL_H * p
    if a.v_align == 'scan-top':
        y0 = 0.0
    elif a.v_align == 'scan-bottom':
        y0 = src.shape[0] - ch
    else:
        y0 = (T + B) / 2 - ch / 2
    a.pxmm, a.cx, a.cy = p, x0 + wmm * p / 2, y0 + ch / 2
    # report clearances from the visible edges, in mm
    vx0 = x0 + (BL * p if a.kind == 'back' else 0)
    left, right = (L - vx0) / p, (vx0 + VIS_W * p - R) / p
    top, bot = (T - (y0 + BL * p)) / p, (y0 + ch - BL * p - B) / p
    names = {'front': ('fold', 'cut'), 'back': ('cut', 'fold'), 'spine': ('fold', 'fold')}[a.kind]
    print(f'fit: --pxmm {p:.3f} --cx {a.cx:.1f} --cy {a.cy:.1f} | clearances mm: left ({names[0]}) {left:.2f}, '
          f'right ({names[1]}) {right:.2f}, top {top:.2f}, bottom {bot:.2f}')
    worst = min(top, bot, left if names[0] == 'cut' else 9, right if names[1] == 'cut' else 9)
    if worst < 1.5 - 1e-6:
        print(f'WARNING: content is {worst:.2f} mm from a cut (under 1.5). Raise --cut-mm, or use --v-align center')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scan'); ap.add_argument('out')
    ap.add_argument('--kind', choices=['front', 'back', 'spine'], required=True)
    ap.add_argument('--thin', action='store_true')
    ap.add_argument('--pxmm', type=float)
    ap.add_argument('--cx', type=float)
    ap.add_argument('--cy', type=float)
    ap.add_argument('--fit', action='store_true', help='compute pxmm, cx, cy from the content box')
    ap.add_argument('--content', type=float, nargs=4, metavar=('L', 'T', 'R', 'B'))
    ap.add_argument('--content-rgb', type=float, nargs=4, metavar=('R', 'G', 'B', 'TOL'))
    ap.add_argument('--region', type=float, nargs=4, metavar=('L', 'T', 'R', 'B'))
    ap.add_argument('--cut-mm', type=float, default=1.8)
    ap.add_argument('--fold-mm', type=float)
    ap.add_argument('--v-align', choices=['center', 'scan-top', 'scan-bottom'], default='center')
    ap.add_argument('--keep-x', type=float, nargs=2, metavar=('L', 'R'))
    ap.add_argument('--field-rgb', type=float, nargs=4, metavar=('R', 'G', 'B', 'TOL'),
                    help='background color for the fill: only pixels within TOL of it are used '
                         '(use when light plates or labels touch the filled strip)')
    ap.add_argument('--column-fill', action='store_true',
                    help='rows past the top or bottom of the scan continue each column\'s own '
                         'edge color instead of the smooth background (edge has stripes or a '
                         'dark stroke next to plain color, like the PHB spine top)')
    ap.add_argument('--trim', type=int, nargs=2, metavar=('T', 'B'),
                    help='drop T scan rows at the top and B at the bottom first (photo edge glare, '
                         'deskew wedge, edge shadow). --content, --region and --cy stay in the '
                         'original scan coordinates')
    ap.add_argument('--texture-fill', action='store_true',
                    help='head and tail fill built from the scan\'s own background texture '
                         '(texture_fill.py) instead of smooth color plus grain. Use on photos of '
                         'cloth or textured boards; sides still use the smooth fill')
    ap.add_argument('--donor', type=int, default=12,
                    help='plain rows next to each edge that --texture-fill learns from (stay short '
                         'of the frame line)')
    ap.add_argument('--seed', type=int, default=3)
    ap.add_argument('--bright-cut', type=float, default=170,
                    help='background pixels brighter than this are not used for the fill (default 170; '
                         'use about 250 for cream or white paper, Ingrained back)')
    a = ap.parse_args()
    k = 'spine_thin' if a.kind == 'spine' and a.thin else a.kind
    ow, wmm = W[k], MM[k]

    src = np.asarray(Image.open(a.scan).convert('RGB'), np.float32)
    if a.trim:
        t0, t1 = a.trim
        src = src[t0:src.shape[0] - t1]
        if a.content:
            a.content = [a.content[0], a.content[1] - t0, a.content[2], a.content[3] - t0]
        if a.region:
            a.region = [a.region[0], a.region[1] - t0, a.region[2], a.region[3] - t0]
        if a.cy is not None:
            a.cy -= t0
    sh, sw, _ = src.shape
    if a.fit:
        fit(a, src, wmm)
    elif a.pxmm is None or a.cx is None or a.cy is None:
        ap.error('give --pxmm, --cx and --cy, or --fit with --content or --content-rgb/--region')
    cw, ch = wmm * a.pxmm, PANEL_H * a.pxmm
    if a.texture_fill:
        import os, sys
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from texture_fill import extend_rows
        y0 = a.cy - ch / 2
        nt = int(np.ceil(max(0, -y0))) + 8 if y0 < 0 else 0
        nb = int(np.ceil(max(0, y0 + ch - sh))) + 8 if y0 + ch > sh else 0
        if nt or nb:
            src = extend_rows(src, nt, nb, a.donor)
            a.cy += nt
            sh = src.shape[0]
            print(f'texture fill: {nt} rows at the head, {nb} at the tail (scan px)')
    x0, y0 = a.cx - cw / 2, a.cy - ch / 2
    # sample the scan on the output grid (bilinear), noting which pixels are real
    xs = x0 + (np.arange(ow) + 0.5) * cw / ow - 0.5
    ys = y0 + (np.arange(H) + 0.5) * ch / H - 0.5
    X, Y = np.meshgrid(xs, ys)
    real = (X >= 0) & (X <= sw - 1) & (Y >= 0) & (Y <= sh - 1)
    if a.keep_x:
        real &= (X >= a.keep_x[0]) & (X <= a.keep_x[1])
    Xc, Yc = np.clip(X, 0, sw - 1.001), np.clip(Y, 0, sh - 1.001)
    xi, yi = Xc.astype(int), Yc.astype(int); fx, fy = (Xc - xi)[..., None], (Yc - yi)[..., None]
    img = (src[yi, xi] * (1 - fx) * (1 - fy) + src[yi, xi + 1] * fx * (1 - fy)
           + src[yi + 1, xi] * (1 - fx) * fy + src[yi + 1, xi + 1] * fx * fy)
    if real.all():
        print('panel fits inside the scan; no fill needed')
    # background = real pixels that are not art (close to the local median, not bright)
    L = img.mean(2)
    med = median_filter(np.where(real, L, np.nan_to_num(L)), size=31)
    field = real & (np.abs(L - med) < 18) & (L < a.bright_cut)
    if a.field_rgb:                     # only pixels near the background color count (no plate edges)
        field &= np.sqrt(((img - a.field_rgb[:3]) ** 2).sum(-1)) < a.field_rgb[3]
    fill = None
    for sg in (8, 25, 80, 250):
        num = np.stack([gaussian_filter(img[..., c] * field, sg) for c in range(3)], -1)
        den = gaussian_filter(field.astype(float), sg)[..., None]
        f = num / np.maximum(den, 1e-9)
        if fill is None:
            fill, have = f, den[..., 0] > 0.05
        else:
            m = ~have & (den[..., 0] > 0.05); fill[m] = f[m]; have |= m
    hp = (img - gaussian_filter(img, (3, 3, 0)))[field]
    grain = 1.4826 * np.median(np.abs(hp - np.median(hp)))   # robust: text edges are not grain
    # one noise field for all channels: grain varies in lightness, not hue (per-channel
    # noise showed as rainbow speckle on cream paper, Ingrained back)
    n = gaussian_filter(np.random.default_rng(a.seed).normal(0, 1, img.shape[:2]), 0.8)[..., None]
    fill = fill + n * (grain / n.std())
    if a.column_fill:
        # rows above or below the scan: continue each column's own edge color straight up or
        # down (keeps a dark brush stroke dark and red edges red), only inside the kept columns
        inx = (X >= 0) & (X <= sw - 1)
        if a.keep_x:
            inx &= (X >= a.keep_x[0]) & (X <= a.keep_x[1])
        xcol = np.clip(np.round(X[0]).astype(int), 0, sw - 1)
        top = np.median(src[:6, xcol], 0); bot = np.median(src[-6:, xcol], 0)
        for edge, m in ((top, inx & (Y < 8)), (bot, inx & (Y > sh - 9))):   # through the 5 px blend too
            if m.any():
                cf = np.broadcast_to(edge[None], img.shape) + n * (grain / n.std())
                fill = np.where(m[..., None], cf, fill)
    # feather real pixels into the fill over 5 px
    from scipy.ndimage import distance_transform_edt
    al = np.clip(distance_transform_edt(real) / 5, 0, 1)[..., None]
    out = img * al + fill * (1 - al)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(a.out)
    print(f'saved {a.out} {ow}x{H}; scan box x {x0:.0f}..{x0 + cw:.0f}, y {y0:.0f}..{y0 + ch:.0f}; '
          f'filled {100 * (1 - real.mean()):.1f}% of the panel')


if __name__ == '__main__':
    main()
