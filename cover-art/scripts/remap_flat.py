#!/usr/bin/env python3
"""Fit a digital flat (back | spine | front, no folds) onto the wrap when its panels are
wider than the mini book (e.g. an ornate frame that would clip if cropped).

  python remap_flat.py scan.png NAME --measure rgb:R,G,B,TOL [--thin]     (step 1: measure, prints step 2)
  python remap_flat.py scan.png NAME --x SRC:MM SRC:MM ... --y-center SRC_Y --y-scale PX_PER_MM [--thin]

--measure finds the art by color (pixels within TOL of R,G,B, e.g. the gold of a frame:
rgb:197,168,120,50; keep TOL near 50, higher can catch a light background), splits it into back, spine and front by the gaps between them, and
prints each one's bounds plus a ready --x/--y command: frames --margin mm (default 1.6)
inside the cut and fold, spine art centered, a --squeeze (default 0.03) horizontal squeeze.
On a digital flat this replaces ruler.py: there are no worn folds to read, so numbers are exact.

--x maps scan x positions to wrap mm (0 = outer bleed edge of the back, fold at 38.7,
spine 38.7 to 38.7+spine, front ends at 2*38.7+spine). Piecewise linear between anchors,
straight-line extension outside them. Typical anchors: each frame's outer and inner edge
(1.6 mm or so inside the cut and fold) plus the spine text center at the spine center.
--y-center: scan row that lands on the wrap's vertical center. --y-scale: scan px per mm
vertically (a slightly smaller value than the horizontal one = a small horizontal squeeze;
keep it within 4%).
Rows above or below the scan are filled from the plain edge strip (--plain-rows deep):
its blurred mirror for color (no seam line) plus its grain shifted sideways, so the
background keeps its texture without reading as a mirror. The fill can be at most
--plain-rows deep, and those rows must hold no art (--measure prints how many rows are
plain). Writes panels/NAME_back.png, NAME_spine.png, NAME_front.png at split_jacket.py sizes.
"""
import argparse, os
import numpy as np
import cv2
from PIL import Image
from scipy.ndimage import gaussian_filter

H = 2400
W_PANEL, W_SPINE, W_THIN = 1592, 392, 261
PANEL_MM, VIS_H_MM = 38.7, 58.35


def pad_rows(a, trim, plain, roll, blend=14):
    """Extend a (h, w, 3) float image by `plain` rows top and bottom.
    Color: the plain edge strip mirrored and blurred (continuous, no seam line).
    Grain: the strip's own texture shifted sideways by `roll` px, so it does not read as a
    mirror, cross-faded to the mirrored grain over the last `blend` rows at the seam."""
    a = a[trim:a.shape[0] - trim]
    n = plain
    out = [a]
    for side in ('top', 'bot'):
        m = a[:n][::-1] if side == 'top' else a[-n:][::-1]      # mirror of the plain strip
        lp = gaussian_filter(m, (6, 6, 0))
        hp = m - lp
        w = np.clip(np.arange(n) / blend, 0, 1)                # 0 at the seam, 1 away from it
        w = (w[::-1] if side == 'top' else w)[:, None, None]
        band = lp + w * np.roll(hp, roll, axis=1) + (1 - w) * hp
        out.insert(0, band) if side == 'top' else out.append(band)
    return np.concatenate(out, 0), n - trim


def measure(a, src, spine_mm, total_mm):
    try:
        r, g, b, tol = (float(v) for v in a.measure.split(':', 1)[1].split(','))
    except (ValueError, IndexError):
        raise SystemExit('--measure wants rgb:R,G,B,TOL, e.g. rgb:197,168,120,50')
    ink = np.sqrt(((src - (r, g, b)) ** 2).sum(-1)) < tol
    cols = np.where(ink.sum(0) > 20)[0]
    if not len(cols):
        raise SystemExit('no ink of that color found; check R,G,B or raise TOL')
    groups = np.split(cols, np.where(np.diff(cols) > 30)[0] + 1)
    for i, gp in enumerate(groups):
        rows = np.where(ink[:, gp[0]:gp[-1] + 1].sum(1) > 3)[0]
        print(f'group {i + 1}: x {gp[0]} to {gp[-1]}, y {rows.min()} to {rows.max()}')
    allrows = np.where(ink.sum(1) > 3)[0]
    print(f'plain rows: top {allrows.min()}, bottom {src.shape[0] - 1 - allrows.max()} (use --plain-rows at or under the smaller)')
    if len(groups) != 3:
        raise SystemExit(f'expected 3 groups (back, spine, front), found {len(groups)}; adjust the color or TOL')
    bk, sp, fr = groups
    m = a.margin
    yb = [np.where(ink[:, g[0]:g[-1] + 1].sum(1) > 3)[0] for g in (bk, fr)]
    top, bot = min(y.min() for y in yb), max(y.max() for y in yb)
    pxmm = ((bk[-1] - bk[0]) + (fr[-1] - fr[0])) / 2 / (PANEL_MM - 0.6 - 2 * m)
    ys = pxmm * (1 - a.squeeze)
    need = (bot - top) / ys
    print(f'frame px/mm {pxmm:.2f}, frame height {need:.1f} mm of {VIS_H_MM - 1.2:.2f} visible')
    if need > VIS_H_MM - 1.2 - 2 * m:
        # frame too tall for the width fit (Wuthering Heights): fit the height instead, keep the
        # squeeze, center each frame in its panel and the spine art on the spine
        ys = (bot - top) / (VIS_H_MM - 1.2 - 2 * m)
        hs = ys * (1 + a.squeeze)
        print(f'frame is too tall for a width fit: fitting the height instead (frames {m} mm from head and tail cuts)')
        fw = [(g[-1] - g[0]) / hs for g in (bk, fr)]
        bc, fc = (0.6 + PANEL_MM) / 2, PANEL_MM + spine_mm + (PANEL_MM - 0.6) / 2
        spw = (sp[-1] - sp[0]) / hs
        sc = PANEL_MM + spine_mm / 2
        anchors = [(bk[0], bc - fw[0] / 2), (bk[-1], bc + fw[0] / 2), (sp[0], sc - spw / 2), (sp[-1], sc + spw / 2),
                   (fr[0], fc - fw[1] / 2), (fr[-1], fc + fw[1] / 2)]
        print(f'frames {fw[0]:.1f} and {fw[1]:.1f} mm wide; spine art {spw:.2f} mm of {spine_mm} '
              f'({(spine_mm - spw) / 2:.2f} mm to each fold)')
        if spw > spine_mm - 0.8:
            print('WARNING: spine art is within 0.4 mm of the folds; raise --squeeze (max 0.04) or --margin')
        x = ' '.join(f'{sx_:g}:{mm:.3f}' for sx_, mm in anchors)
        pad = int(np.ceil(max(0, -(bk[0] - (anchors[0][1]) * hs), (fr[-1] + (total_mm - anchors[-1][1]) * hs) - (src.shape[1] - 1)))) + 6
        rows_need = int(np.ceil((VIS_H_MM * ys - src.shape[0]) / 2)) + 3
        extra = (f' --pad-sides {pad}' if pad > 6 else '') + (f' --plain-rows {max(rows_need, 1)}' if rows_need > 0 else '')
        if rows_need > min(top, src.shape[0] - 1 - bot):
            print(f'WARNING: head and tail need {rows_need} rows of fill but only '
                  f'{min(top, src.shape[0] - 1 - bot)} plain rows exist; lower --margin or accept a smaller frame')
        print(f'next: --x {x} --y-center {(top + bot) / 2:g} --y-scale {ys:.2f}{extra}' + (' --thin' if a.thin else ''))
        return
    x = (f'{bk[0]}:{0.6 + m:g} {bk[-1]}:{PANEL_MM - m:g} {(sp[0] + sp[-1]) / 2:g}:{PANEL_MM + spine_mm / 2:g} '
         f'{fr[0]}:{PANEL_MM + spine_mm + m:g} {fr[-1]}:{total_mm - 0.6 - m:g}')
    print(f'next: --x {x} --y-center {(top + bot) / 2:g} --y-scale {ys:.2f}' + (' --thin' if a.thin else ''))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scan'); ap.add_argument('name')
    ap.add_argument('--measure', metavar='rgb:R,G,B,TOL', help='find the frames and print the --x/--y settings')
    ap.add_argument('--margin', type=float, default=1.6, help='mm from cut and fold to the frame (--measure)')
    ap.add_argument('--squeeze', type=float, default=0.03, help='horizontal squeeze (--measure), keep at or under 0.04')
    ap.add_argument('--x', nargs='+', help='SRC_X:MM anchors')
    ap.add_argument('--y-center', type=float)
    ap.add_argument('--y-scale', type=float)
    ap.add_argument('--thin', action='store_true')
    ap.add_argument('--trim', type=int, default=3, help='scan edge rows to drop first')
    ap.add_argument('--plain-rows', type=int, default=70, help='plain (no art) rows at top and bottom; also the max fill depth')
    ap.add_argument('--roll', type=int, default=731)
    ap.add_argument('--pad-sides', type=int, default=0,
                    help='extend the scan N px left and right by repeating its edge column (plain '
                         'side margins too narrow for the map; never mirror, that copies the frame). '
                         '--x stays in the original scan coordinates')
    ap.add_argument('--out-dir', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'panels'))
    a = ap.parse_args()

    spine_mm = 6.35 if a.thin else 9.525
    w_sp = W_THIN if a.thin else W_SPINE
    total_mm = 2 * PANEL_MM + spine_mm
    W = 2 * W_PANEL + w_sp
    src = np.array(Image.open(a.scan).convert('RGB')).astype(np.float32)
    if a.measure:
        return measure(a, src, spine_mm, total_mm)
    if not (a.x and a.y_center is not None and a.y_scale):
        ap.error('give --measure, or all of --x, --y-center and --y-scale')
    if a.pad_sides:
        src = src[:, 3:-3]                                  # scan edge columns are often dirty
        src = np.pad(src, ((0, 0), (a.pad_sides, a.pad_sides), (0, 0)), mode='edge')
        a.x = [f'{float(p.split(":")[0]) - 3 + a.pad_sides:g}:{p.split(":")[1]}' for p in a.x]

    big, off = pad_rows(src, a.trim, a.plain_rows, a.roll)

    anchors = sorted((float(s), float(m)) for s, m in (p.split(':') for p in a.x))
    sx, mx = np.array([p[0] for p in anchors]), np.array([p[1] for p in anchors])
    # output x in mm for each output column (panel widths are exact px, mm per px differs slightly)
    edges_px = [0, W_PANEL, W_PANEL + w_sp, W]
    edges_mm = [0, PANEL_MM, PANEL_MM + spine_mm, total_mm]
    ox = np.arange(W) + 0.5
    omm = np.interp(ox, edges_px, edges_mm)
    lo = (sx[1] - sx[0]) / (mx[1] - mx[0]); hi = (sx[-1] - sx[-2]) / (mx[-1] - mx[-2])
    srcx = np.where(omm < mx[0], sx[0] + (omm - mx[0]) * lo,
           np.where(omm > mx[-1], sx[-1] + (omm - mx[-1]) * hi, np.interp(omm, mx, sx)))
    ymm = (np.arange(H) + 0.5) / H * VIS_H_MM
    srcy = a.y_center + (ymm - VIS_H_MM / 2) * a.y_scale
    if srcy[0] - a.trim + off < 0 or srcy[-1] - a.trim + off > big.shape[0] - 1:
        raise SystemExit('vertical fill needs more than the padded rows; check --y-scale')
    if srcx[0] < 0 or srcx[-1] > src.shape[1] - 1:
        raise SystemExit(f'x map runs off the scan ({srcx[0]:.0f} to {srcx[-1]:.0f}); add --pad-sides '
                         f'{int(max(-srcx[0], srcx[-1] - src.shape[1] + 1)) + 8} if the side margins are plain')
    mapx = np.tile(srcx.astype(np.float32), (H, 1))
    mapy = np.tile((srcy - a.trim + off).astype(np.float32)[:, None], (1, W))
    img = cv2.remap(big, mapx, mapy, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    img = np.clip(img, 0, 255).astype(np.uint8)

    os.makedirs(a.out_dir, exist_ok=True)
    for k, (l, r) in zip(('back', 'spine', 'front'), zip(edges_px[:-1], edges_px[1:])):
        out = os.path.join(a.out_dir, f'{a.name}_{k}.png')
        Image.fromarray(img[:, l:r]).save(out)
        print(f'{k:5s} {r - l} x {H} -> {out}')
    hsc = np.diff(np.interp(mx, mx, sx)) / np.diff(mx)
    print('horizontal scan px/mm between anchors:', ', '.join(f'{v:.2f}' for v in hsc),
          f'| vertical {a.y_scale:.2f} | fill rows top {max(0, -srcy[0] + a.trim):.0f}, '
          f'bottom {max(0, srcy[-1] - (src.shape[0] - a.trim)):.0f}')


if __name__ == '__main__':
    main()
