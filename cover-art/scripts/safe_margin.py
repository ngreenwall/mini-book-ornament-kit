#!/usr/bin/env python3
"""Shrink a panel onto a bigger canvas so edge text clears the cut line.
Padding is a smooth, text-free extension of the nearby background
(normalized gaussian blur of border pixels), never edge replication."""
import argparse
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, median_filter

def safe_margin(src, out, scale, ox, oy, crop=None, W=None, H=None,
                band=14, sigma=8, feather=5, ratio=(38.7, 58.35), bright_cut=190):
    im = Image.open(src).convert('RGB')
    if crop: im = im.crop(crop)                 # trim scan-edge slivers (l,t,r,b)
    W = W or 477
    H = H or round(W * ratio[1] / ratio[0])
    w, h = round(im.width * scale), round(im.height * scale)
    sm = np.array(im.resize((w, h), Image.LANCZOS)).astype(float)
    L = sm.mean(2)
    bg = median_filter(L, size=15)
    ink = np.abs(L - bg) > 25
    ink = gaussian_filter(ink.astype(float), 1.5) > 0.05      # dilate a bit
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]) < band
    known = (edge & ~ink & (L < bright_cut)).astype(float)   # bright_cut: raise for cream or white paper backgrounds
    canvas = np.zeros((H, W, 3)); kfull = np.zeros((H, W))
    canvas[oy:oy+h, ox:ox+w] = sm * known[..., None]
    kfull[oy:oy+h, ox:ox+w] = known
    # multi-scale normalized convolution: fine sigma where support exists,
    # coarser sigma only where the fine one has none (no global-mean fallback)
    fill = None
    for sg in (sigma, sigma * 3, sigma * 8, sigma * 30):
        num = np.stack([gaussian_filter(canvas[..., c], sg) for c in range(3)], -1)
        den = gaussian_filter(kfull, sg)[..., None]
        f = num / np.maximum(den, 1e-9)
        if fill is None:
            fill, have = f, den[..., 0] > 0.02
        else:
            m = ~have & (den[..., 0] > 0.02)
            fill[m] = f[m]; have |= m
    # alpha: 1 inside the art, ramp down over the outer `feather` px
    a = np.zeros((H, W)); a[oy:oy+h, ox:ox+w] = 1
    d = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(float)
    a[oy:oy+h, ox:ox+w] = np.clip(d / feather, 0, 1)
    full = fill.copy()
    full[oy:oy+h, ox:ox+w] = (sm * a[oy:oy+h, ox:ox+w, None]
                              + fill[oy:oy+h, ox:ox+w] * (1 - a[oy:oy+h, ox:ox+w, None]))
    Image.fromarray(np.clip(full, 0, 255).astype(np.uint8)).save(out)
    print('saved', out, (W, H), 'art', (w, h), 'at', (ox, oy))

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--scale', type=float, required=True)
    ap.add_argument('--ox', type=int, required=True)
    ap.add_argument('--oy', type=int, required=True)
    ap.add_argument('--crop', type=int, nargs=4, default=None, metavar=('L','T','R','B'))
    ap.add_argument('--bright-cut', type=float, default=190, help='pixels brighter than this are not used for the fill (default 190; use about 250 for cream or white paper)')
    a = ap.parse_args()
    safe_margin(a.src, a.out, a.scale, a.ox, a.oy, a.crop, bright_cut=a.bright_cut)
