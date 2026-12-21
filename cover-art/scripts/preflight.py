#!/usr/bin/env python3
"""Pre-flight check for mini book wrap covers. Run before building the final PDF.
  python3 preflight.py --books sun evelyn prydain          (reads ../panels/NAME_*.png)
  python3 preflight.py --book eye f.png s.png b.png --book got f.png s.png b.png ...
Preflight cannot read text on photo art or faint logos: always open the sheet and look.
Flags: low effective dpi, squeeze, spine text centering/margins (flat spines only),
hairline gaps at the folds, and ink inside the 1.5 mm safe zone on the outer edges of
fronts and backs (plain backgrounds only). Busy art is reported as 'check edges by eye':
open preflight_edges.png (outer edges at 2x, red cut, yellow safe line) for those. Also writes preflight_sheet_seams.png: head, tail and spine strips at 4x contrast, where fill
steps and spine edge-light lines show plainly; look at it for photo and filled covers. Writes preflight_sheet.png: cut line red, 1.5 mm safe line
yellow, visible-panel center cyan. LOOK at the sheet: text must sit inside yellow and
content should straddle cyan. For numbers on one panel:
  python3 preflight.py --measure panel.png back light 0 0.6   (light text; dark = dark text)
  python3 preflight.py --measure panel.png front rgb:200,120,80,45   (colored text: RGB, tolerance)"""
import argparse
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import grey_opening, grey_closing
import make_wrap_sheet as m

IN, DPI = 25.4, 300
PXMM = DPI / IN
BLEED, PW, SW, PH = m.BLEED, 1.5 * IN, 0.375 * IN, 2.25 * IN
SAFE = 1.5          # mm, min text clearance from the cut line
CENTER_TOL = 0.5    # mm, flag content offset above this
SPINE_MARGIN = 0.6  # mm, min spine text margin each side (target 0.8)
RATIO_PANEL = (PW + BLEED) / (PH + 2 * BLEED)     # 0.6632
RATIO_SPINE = SW / (PH + 2 * BLEED)               # 0.1632

def canvas(path, w_mm, h_mm, rotate_wide=False):
    im = Image.open(path).convert('RGB')
    if rotate_wide and im.width > im.height: im = im.rotate(-90, expand=True)
    return im, m.fill(im, w_mm, h_mm)

def ink_mask(L, thr=45, k=9):
    return np.maximum(L - grey_opening(L, size=(k, k)), grey_closing(L, size=(k, k)) - L) > thr

def span(profile, base_mult=2.5, floor=0.015):
    base = np.median(profile)
    idx = np.where(profile > max(floor, base_mult * base))[0]
    return (idx.min(), idx.max()) if len(idx) else None

def panel_report(path, kind):
    w_mm = PW + BLEED; h_mm = PH + 2 * BLEED
    src, im = canvas(path, w_mm, h_mm)
    res = {'img': im, 'notes': [], 'dpi': round(src.height / (h_mm / IN))}
    res['notes'] += edge_check(im, kind)
    sq = (src.width / src.height / RATIO_PANEL - 1) * 100
    if abs(sq) > 4: res['notes'].append(f'squeeze {sq:+.1f}% (fill crops/stretches; keep under ~4%)')
    if res['dpi'] < 250: res['notes'].append(f'soft: {res["dpi"]} dpi effective (want 300)')
    return res

def measure(path, kind, mode, row0=0.0, row1=1.0):
    """Numeric text clearance/centering for ONE panel. mode: light (bright text on dark),
    dark (dark text on light). Rows limit the scan (fractions of height) to skip barcodes etc."""
    _, im = canvas(path, PW + BLEED, PH + 2 * BLEED)
    L = np.asarray(im.convert('L'), float); H, W = L.shape
    if mode.startswith('rgb:'):
        v = [float(x) for x in mode[4:].split(',')]; tol = v[3] if len(v) > 3 else 45
        mask = np.abs(np.asarray(im, float) - v[:3]).max(2) < tol
    else:
        mask = (L > 170) if mode == 'light' else (L < 90)
    y0, y1 = int(row0 * H), int(row1 * H)
    cols = np.where(mask[y0:y1].mean(0) > 0.01)[0]; rows = np.where(mask[y0:y1, int(.05 * W):int(.95 * W)].mean(1) > 0.01)[0] + y0
    vx0, vx1 = (BLEED * PXMM, W) if kind == 'back' else (0, PW * PXMM)
    left, right = (cols.min() - vx0) / PXMM, (vx1 - cols.max()) / PXMM
    top, bot = (rows.min() - BLEED * PXMM) / PXMM, (H - BLEED * PXMM - rows.max()) / PXMM
    print(f'{path}: gaps mm left {left:.2f} right {right:.2f} top {top:.2f} bottom {bot:.2f}; '
          f'offset {((right - left) / -2):+.2f} mm (+ = content sits right of center)')

def edge_check(im, kind):
    """Ink in the band between the cut line and the 1.5 mm safe line, outer edges only
    (the fold side wraps onto the spine, so it is not cut). Plain backgrounds only."""
    L = np.asarray(im.convert('L'), float); H, W = L.shape
    ink = ink_mask(L)
    b0, b1 = round(BLEED * PXMM), round((BLEED + SAFE) * PXMM)
    inner = ink[b1 + 40:H - b1 - 40, 40:W - 40].mean()
    if inner > 0.12:
        return ['busy art: check edges by eye (preflight_edges.png)']
    bands = {'top': ink[b0:b1, b1:W - b1].mean(1), 'bottom': ink[H - b1:H - b0, b1:W - b1].mean(1)[::-1]}
    if kind == 'back': bands['outer'] = ink[b1:H - b1, b0:b1].mean(0)
    else: bands['outer'] = ink[b1:H - b1, W - b1:W - b0].mean(0)[::-1]
    out = []
    for side, prof in bands.items():           # prof[0] is at the cut line
        hit = np.where(prof > max(0.01, 3 * inner))[0]
        if len(hit):
            out.append(f'ink {hit.min() / PXMM:.2f} mm inside the cut on the {side} edge (want 1.5)')
    return out

def spine_report(path):
    src, im = canvas(path, SW, PH + 2 * BLEED, rotate_wide=True)
    a = np.asarray(im, float); H, W = a.shape[:2]
    bg = np.median(a.reshape(-1, 3), axis=0)
    ink = np.abs(a - bg).max(2) > 60
    res = {'img': im, 'notes': []}
    sq = (src.width / src.height / RATIO_SPINE - 1) * 100
    if abs(sq) > 4: res['notes'].append(f'spine ratio off {sq:+.1f}% (squeeze/crop)')
    if ink.mean() > 0.25:
        res['notes'].append('busy spine art: check text centering by eye'); return res
    cols = np.where(ink.mean(0) > 0.01)[0]
    if len(cols) and cols.min() < 2 and cols.max() > W - 3:
        res['notes'].append('full-bleed spine art: check text centering by eye'); return res
    if len(cols):
        l, r = cols.min() / PXMM, (W - 1 - cols.max()) / PXMM
        off = (l - r) / 2
        if abs(off) > 0.3: res['notes'].append(f'spine content {off:+.2f} mm off center')
        if min(l, r) < SPINE_MARGIN: res['notes'].append(f'spine content margin {min(l, r):.2f} mm (<{SPINE_MARGIN})')
    return res

def hairline_check(wrap):
    L = np.asarray(wrap.convert('L'), float)
    wb = PW + BLEED
    edges = [round(wb / IN * DPI), round((wb + SW) / IN * DPI)]
    out = []
    for e in edges:
        for c in range(e - 2, e + 3):
            d1, d2 = L[:, c] - L[:, c - 1], L[:, c] - L[:, c + 1]
            spike = np.where(np.sign(d1) == np.sign(d2), np.minimum(abs(d1), abs(d2)), 0)
            if np.median(spike) > 15: out.append(f'hairline at fold x={c}'); break
    return out

def seam_view(wrap, name):
    """Contrast-boosted head, tail and spine strips. Tone steps where a fill meets a photo, and
    bright edge-light lines on spine photos, are hard to see at normal contrast and easy here
    (Hazardous Tales, Dec 2026). Auto-detecting them flagged clean covers too, so this is an
    eye check: look at every book's row on preflight_sheet_seams.png."""
    from scipy.ndimage import gaussian_filter
    A = np.asarray(wrap, float)
    boost = np.clip((A - gaussian_filter(A, (40, 40, 0))) * 4 + 128, 0, 255).astype(np.uint8)
    B = Image.fromarray(boost)
    W, H = wrap.size
    ew = round(9 * PXMM)
    wb_px = round((PW + BLEED) / IN * DPI); wf0 = round((PW + BLEED + SW) / IN * DPI)
    sp = B.crop((wb_px - round(2 * PXMM), 0, wf0 + round(2 * PXMM), H)).rotate(90, expand=True)
    parts = [B.crop((0, 0, W, ew)), B.crop((0, H - ew, W, H)), sp]
    row = Image.new('RGB', (max(p_.width for p_ in parts), 24 + sum(p_.height + 8 for p_ in parts)), (40, 40, 40))
    ImageDraw.Draw(row).text((4, 4), f'{name}: head | tail | spine (turned, head at left), contrast x4', fill=(255, 255, 255))
    y = 24
    for p_ in parts:
        row.paste(p_, (0, y)); y += p_.height + 8
    return row.resize((row.width * 2, row.height * 2), Image.LANCZOS)     # 2x: steps are subtle


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--book', nargs=4, action='append', metavar=('NAME', 'FRONT', 'SPINE', 'BACK'))
    ap.add_argument('--books', nargs='+', help='book names, panels from make_wrap_sheet.PANELS')
    ap.add_argument('--measure', nargs='+', metavar='PATH KIND MODE [ROW0 ROW1]', help='kind=front|back, mode=light|dark')
    ap.add_argument('--sheet', default='preflight_sheet.png')
    ap.add_argument('--spine-in', type=float, default=None,
                    help='0.375 regular, 0.25 thin (default: read from the first spine panel shape)')
    a = ap.parse_args()
    global SW, RATIO_SPINE
    if a.spine_in is None:
        a.spine_in = 0.375
        first = (a.book or [[None, None, None]])[0][2] if a.book else \
            (m.panel_paths(a.books[:1])[1][0] if a.books else None)
        if first:
            w_, h_ = Image.open(first).size
            r_ = min(w_, h_) / max(w_, h_)
            a.spine_in = 0.25 if abs(r_ - 0.1088) < abs(r_ - 0.1632) else 0.375
            print(f'spine size: {"thin 1/4" if a.spine_in == 0.25 else "regular 3/8"} in '
                  f'(read from the spine panel; --spine-in overrides)')
    SW = a.spine_in * IN; RATIO_SPINE = SW / (PH + 2 * BLEED); m.set_spine(a.spine_in)
    if a.measure:
        p, k, md, *r = a.measure; measure(p, k, md, *[float(x) for x in r]); return
    books = list(a.book or [])
    if a.books:
        fr, sp, bk = m.panel_paths(a.books)
        books += list(zip(a.books, fr, sp, bk))
    tiles, edges, seams, total, nchk = [], [], [], 0, 0
    for name, f, s, b in books:
        rf, rs, rb = panel_report(f, 'front'), spine_report(s), panel_report(b, 'back')
        wrap = m.build_wrap(f, s, b)
        notes = [f'front: {n}' for n in rf['notes']] + [f'spine: {n}' for n in rs['notes']] + \
                [f'back: {n}' for n in rb['notes']] + hairline_check(wrap)
        checks = [x for x in notes if 'by eye' in x]; notes = [x for x in notes if x not in checks]
        total += len(notes); nchk += len(checks)
        print(f'\n== {name}: ' + ('OK' if not notes else f'{len(notes)} flag(s)') + (f', {len(checks)} eye check(s)' if checks else ''))
        for x in notes: print('   -', x)
        for x in checks: print('   ~', x)
        seams.append(seam_view(wrap, name))
        d = ImageDraw.Draw(wrap)
        bl, sf = BLEED * PXMM, (BLEED + SAFE) * PXMM
        W, H = wrap.size
        d.rectangle((bl, bl, W - bl, H - bl), outline=(255, 0, 0), width=3)
        d.rectangle((sf, sf, W - sf, H - sf), outline=(255, 255, 0), width=2)
        wb_px = round((PW + BLEED) / IN * DPI); wf0 = round((PW + BLEED + SW) / IN * DPI)
        for cxv in ((bl + wb_px) / 2, wf0 + (PW * PXMM) / 2):   # visible-panel centers
            d.line((cxv, 0, cxv, H), fill=(0, 255, 255), width=2)
        tiles.append(wrap.resize((1000, round(H * 1000 / W)), Image.LANCZOS))
        ew = round(8 * PXMM); Z = 1.5            # outer 8 mm of every cut edge, 1.5x, unrotated
        head, tail = wrap.crop((0, 0, W, ew)), wrap.crop((0, H - ew, W, H))
        cols_ = [wrap.crop((0, 0, ew, H)), wrap.crop((W - ew, 0, W, H))]
        zw = lambda im_: im_.resize((round(im_.width * Z), round(im_.height * Z)))
        head, tail, cols_ = zw(head), zw(tail), [zw(c_) for c_ in cols_]
        row = Image.new('RGB', (head.width, 24 + head.height + cols_[0].height + tail.height + 30), (40, 40, 40))
        ImageDraw.Draw(row).text((4, 4), f'{name}: head edge, back outer | front outer, tail edge', fill=(255, 255, 255))
        row.paste(head, (0, 24)); y_ = 34 + head.height
        row.paste(cols_[0], (0, y_)); row.paste(cols_[1], (head.width - cols_[1].width, y_))
        row.paste(tail, (0, y_ + cols_[0].height + 10))
        edges.append(row)
    sheet = Image.new('RGB', (2000, sum(t.height + 6 for t in tiles[::2]) + 6), (40, 40, 40))
    y = 0
    for i in range(0, len(tiles), 2):
        for j, t in enumerate(tiles[i:i + 2]): sheet.paste(t, (j * 1000, y))
        y += tiles[i].height + 6
    sheet.save(a.sheet)
    ew_ = max(e.width for e in edges); eh = sum(e.height for e in edges)
    es = Image.new('RGB', (ew_, eh), (40, 40, 40)); y = 0
    for e in edges: es.paste(e, (0, y)); y += e.height
    epath = a.sheet.replace('.png', '_edges.png'); es.save(epath)
    sw_ = max(e.width for e in seams); ss = Image.new('RGB', (sw_, sum(e.height for e in seams)), (40, 40, 40)); y = 0
    for e in seams: ss.paste(e, (0, y)); y += e.height
    spath = a.sheet.replace('.png', '_seams.png'); ss.save(spath)
    print(f'\n{total} flag(s), {nchk} eye check(s). Sheet: {a.sheet}  Edges (look at busy covers): {epath}')
    print(f'Seams (fill steps, spine edge lines; always look on photo and filled covers): {spath}')

if __name__ == '__main__':
    main()
