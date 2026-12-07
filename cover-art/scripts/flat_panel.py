#!/usr/bin/env python3
"""Rebuild a FLAT-COLOR panel (plain back, plain spine) from a scan, so the ink can be
scaled and recentered and stickers removed. By default the scan's own texture (stains,
wear, scuffs) is carried over, since worn covers have character. --clean gives a flat,
spotless background instead. Stickers (big white blobs) and --mask boxes are always removed.

  python3 flat_panel.py scan.png out.png --box L T R B --kind spine [options]

--kind spine|back sets the output ratio (spine 0.1632 regular / 0.1088 with --thin,
back 0.6633). Output height = box height.
Ink = anything darker than the background (dark text, dark logos). Each ink blob keeps
its own color, so a black title and a faint purple logo both survive.
Options:
  --no-ink               back panels with nothing worth keeping (drops sticker digits too)
  --mask L T R B         extra box (scan coords) to ignore, e.g. a sticker; repeatable
  --fold-x X             the scan's own fold or crease at scan x (worn band, tear marks):
                         masked out of the texture, since on the mini book it lands mid-panel;
                         repeatable. --fold-w sets the strip width in px (default 60)
  --ink-scale 0.92       shrink the ink around its center (spine text too wide)
  --center               recenter the ink horizontally (spine); default on for spines
  --sep-row Y            ink rows from Y down are centered on their own (publisher logo)
  --edge-trim 14         ignore ink this close to the box sides (fold wear)
  --bg R G B             force the background median to this color (match the back)
  --flatten 0.35         keep this fraction of the fitted gradient (1 = as scanned)
  --weak 14              darkness (L) that still counts as ink, for faint ink
  --clean                drop stains and wear (smooth background + fine grain)
  --light-ink            ink is LIGHTER than the background (gold or white text on a dark
                         cover): the panel is processed as a negative and flipped back
Prints text margins in mm so you can check the 0.8 mm spine rule.
"""
import argparse
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

IN = 25.4
PANEL_H = 2.25 * IN + 1.2


def lum(x):
    return x @ np.array([0.299, 0.587, 0.114])


def polyfield(img, valid, deg, shape):
    h, w, _ = img.shape
    def basis(x, y):
        return np.stack([x ** i * y ** j for i in range(deg + 1) for j in range(deg + 1 - i)], -1)
    yy, xx = np.mgrid[0:h, 0:w]
    B = basis((xx / (w - 1) * 2 - 1)[valid], (yy / (h - 1) * 2 - 1)[valid])
    oh, ow = shape
    oy, ox = np.mgrid[0:oh, 0:ow]
    Bo = basis(ox / (ow - 1) * 2 - 1, oy / (oh - 1) * 2 - 1)
    out = np.zeros((oh, ow, 3))
    for c in range(3):
        v = img[..., c][valid]; m = np.ones(len(v), bool)
        for _ in range(4):
            co, *_ = np.linalg.lstsq(B[m], v[m], rcond=None)
            r = v - B @ co; m = np.abs(r) < 2.5 * r[m].std()
        out[..., c] = Bo @ co
    return out


def resize_f(arr, size):
    return np.array(Image.fromarray(arr.astype(np.float32), mode='F').resize(size, Image.LANCZOS))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--box', type=int, nargs=4, required=True)
    ap.add_argument('--kind', choices=['spine', 'back'], required=True)
    ap.add_argument('--thin', action='store_true')
    ap.add_argument('--no-ink', action='store_true')
    ap.add_argument('--mask', type=int, nargs=4, action='append', default=[])
    ap.add_argument('--ink-scale', type=float, default=1.0)
    ap.add_argument('--center', action='store_true')
    ap.add_argument('--sep-row', type=int, default=None)
    ap.add_argument('--edge-trim', type=int, default=14)
    ap.add_argument('--bg', type=float, nargs=3, default=None)
    ap.add_argument('--flatten', type=float, default=1.0)
    ap.add_argument('--weak', type=float, default=14)
    ap.add_argument('--seed', type=int, default=5)
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--light-ink', action='store_true')
    ap.add_argument('--fold-x', type=int, action='append', default=[])
    ap.add_argument('--fold-w', type=int, default=60)
    a = ap.parse_args()
    for fx in a.fold_x:
        a.mask.append([fx - a.fold_w // 2, -10 ** 6, fx + a.fold_w // 2, 10 ** 6])

    L0, T0, R0, B0 = a.box
    src = np.asarray(Image.open(a.src).convert('RGB'), float)[T0:B0, L0:R0]
    h, w, _ = src.shape
    orig = src
    if a.light_ink:                     # work on the negative, so light ink reads as dark ink
        src = 255 - src
        if a.bg: a.bg = [255 - v for v in a.bg]
    spine_mm = (0.25 if a.thin else 0.375) * IN
    ratio = spine_mm / PANEL_H if a.kind == 'spine' else (1.5 * IN + 0.6) / PANEL_H
    OW, OH = round(h * ratio), h

    Ls = lum(src)
    bgL = np.median(Ls)
    dark = Ls < bgL - 25
    bright = ndi.binary_dilation(Ls > bgL + 30, iterations=6)
    wl, wn = ndi.label(orig.min(2) > 190)                            # stickers = big white blobs
    wsz = ndi.sum(np.ones((h, w)), wl, range(1, wn + 1))
    white = ndi.binary_dilation(np.isin(wl, 1 + np.where(wsz > 1500)[0]), iterations=25)
    excl = np.zeros((h, w), bool)
    for l, t, r, b in a.mask:
        excl[max(0, t - T0):b - T0, max(0, l - L0):r - L0] = True
    valid = ~(ndi.binary_dilation(dark, iterations=6) | bright | white | excl)
    print(f'background fit on {valid.mean():.0%} of the box')
    bg_src = polyfield(src, valid, 3 if a.kind == 'spine' else 2, (h, w))
    bg_out = polyfield(src, valid, 3 if a.kind == 'spine' else 2, (OH, OW))
    grain = (src - bg_src)[valid].std()

    med = np.median(bg_out.reshape(-1, 3), 0)
    target = np.array(a.bg) if a.bg else med
    bg_out = target + a.flatten * (bg_out - med)

    if not a.clean:
        # carry the scan texture over: residual vs the fitted bg, with ink, stickers and
        # masks filled in from the texture around them
        ink_any = ndi.binary_dilation(Ls < lum(bg_src) - a.weak, iterations=3)
        hole = ink_any | white | excl
        res = src - bg_src; k = (~hole).astype(float)
        fill = np.zeros_like(res); have = np.zeros((h, w), bool)
        for sg in (3, 10, 40):
            num = np.stack([ndi.gaussian_filter(res[..., c] * k, sg) for c in range(3)], -1)
            den = ndi.gaussian_filter(k, sg)
            m = ~have & (den > 0.05); fill[m] = (num / np.maximum(den, 1e-9)[..., None])[m]; have |= m
        hn = ndi.gaussian_filter(np.random.default_rng(a.seed + 1).normal(0, 1, (h, w, 3)), (0.8, 0.8, 0))
        res = np.where(hole[..., None], fill + hn * (res[~hole].std() * 0.6 / hn.std()), res)
        texture = np.stack([resize_f(res[..., c], (OW, OH)) for c in range(3)], -1)
        bg_out = bg_out + texture
    out = bg_out.copy()
    inkmask = np.zeros((OH, OW))
    if not a.no_ink:
        Lbg = lum(bg_src)
        # bright = glare to keep out of the ink; on a negative it is the cover's dark scratches,
        # which would eat holes in thin light lines, so skip it there
        weak = (Ls < Lbg - a.weak) & ~excl & ~white & (True if a.light_ink else ~bright)
        weak[:, :a.edge_trim] = False; weak[:, w - a.edge_trim:] = False
        lab, n = ndi.label(ndi.binary_dilation(weak, iterations=2))
        sizes = ndi.sum(weak, lab, range(1, n + 1))
        keep = np.isin(lab, 1 + np.where(sizes > 25)[0])
        # ink strength: dark ink is near black (L about 20); light ink seen as a negative is not,
        # so measure its real depth instead or it comes out faint
        depth = np.maximum(Lbg - 20, 1)
        if a.light_ink and keep.any():
            depth = max(np.percentile((Lbg - Ls)[keep & weak], 90) - a.weak * 0.7, 1)
        alpha = np.clip((Lbg - Ls - a.weak * 0.7) / depth, 0, 1) * keep
        # per-blob ink color, from its darkest pixels
        col = np.zeros_like(src)
        for i in np.unique(lab[keep]):
            sel = (lab == i) & (alpha > 0.5)
            if sel.sum() < 5: sel = (lab == i) & (alpha > 0)
            col[lab == i] = np.median(src[sel], 0)
        groups = [(0, h)] if a.sep_row is None else [(0, a.sep_row - T0), (a.sep_row - T0, h)]
        S = a.ink_scale
        sx = sy = OH / h                       # same scale both ways, never distort letters
        center = a.center or a.kind == 'spine'
        for g0, g1 in groups:
            al = np.zeros_like(alpha); al[g0:g1] = alpha[g0:g1]
            rows = np.where((al > 0.3).sum(1) > 0)[0]; cols = np.where((al > 0.3).sum(0) > 0)[0]
            if not len(rows): continue
            cy, cx = (rows.min() + rows.max() + 1) / 2, (cols.min() + cols.max() + 1) / 2
            nw, nh = max(1, round(w * sx * S)), max(1, round(h * sy * S))
            A = resize_f(al, (nw, nh)).clip(0, 1)
            C = np.stack([resize_f(col[..., c] * (al > 0), (nw, nh)) for c in range(3)], -1)
            Wt = resize_f((al > 0).astype(float), (nw, nh))
            C = C / np.maximum(Wt, 1e-3)[..., None]
            ox = round(OW / 2 - cx * sx * S) if center else round(cx * sx - cx * sx * S)
            oy = round(cy * sy - cy * sy * S)
            ys0, xs0 = max(0, -oy), max(0, -ox)
            ys1, xs1 = min(nh, OH - oy), min(nw, OW - ox)
            Ar = A[ys0:ys1, xs0:xs1]; Cr = C[ys0:ys1, xs0:xs1]
            reg = out[oy + ys0:oy + ys1, ox + xs0:ox + xs1]
            out[oy + ys0:oy + ys1, ox + xs0:ox + xs1] = reg * (1 - Ar[..., None]) + Cr * Ar[..., None]
            inkmask[oy + ys0:oy + ys1, ox + xs0:ox + xs1] = np.maximum(
                inkmask[oy + ys0:oy + ys1, ox + xs0:ox + xs1], Ar)

    rng = np.random.default_rng(a.seed)
    noise = ndi.gaussian_filter(rng.normal(0, 1, (OH, OW, 3)), (0.8, 0.8, 0))
    if a.clean:
        out += noise * (grain * 0.6 / noise.std()) * (1 - inkmask[..., None])
    if a.light_ink:
        out, target = 255 - out, 255 - target
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(a.out)

    mm = spine_mm / OW if a.kind == 'spine' else (1.5 * IN + 0.6) / OW
    print(f'saved {a.out} {OW}x{OH}, background {np.round(target).astype(int)}, grain {grain:.1f}')
    cols = np.where((inkmask > 0.3).sum(0) > 2)[0]
    if len(cols):
        l, r = cols.min() * mm, (OW - 1 - cols.max()) * mm
        print(f'ink margins mm: left {l:.2f} right {r:.2f}, offset {(l - r) / 2:+.2f}, width {(cols.max() + 1 - cols.min()) * mm:.2f}')


if __name__ == '__main__':
    main()
