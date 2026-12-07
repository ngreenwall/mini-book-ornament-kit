#!/usr/bin/env python3
"""Render a print sheet PDF at 300 dpi and cut out every fold for a zoomed look.
This is the "render the PDF and look at each fold" check, done on the real PDF, not the panels.

  python render_pdf.py ../book-wraps-set3.pdf [--out-dir DIR] [--dpi 300] [--zoom 2]

Writes, per page: PDFNAME_pN.png (the whole page) and PDFNAME_pN_folds.png. For every wrap
the folds sheet shows two strips side by side (back|spine fold, then spine|front fold),
each 3 mm either side of the fold, full height, upscaled by --zoom. Look for: vertical
lines or gaps at the fold, a color band between panels, streaks, spine text off center.
Wraps are found from the images drawn on the page; fold positions come from the wrap width
(regular or thin spine is detected).
"""
import argparse, os
import pymupdf
from PIL import Image, ImageDraw

IN = 25.4
PANEL, BLEED, SIDE = 38.1, 0.6, 3.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pdf')
    ap.add_argument('--out-dir', default='.')
    ap.add_argument('--dpi', type=int, default=300)
    ap.add_argument('--zoom', type=float, default=2.0)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    base = os.path.splitext(os.path.basename(a.pdf))[0]
    doc = pymupdf.open(a.pdf)
    pxmm = a.dpi / IN
    for pn, page in enumerate(doc, 1):
        pix = page.get_pixmap(dpi=a.dpi)
        img = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
        pout = os.path.join(a.out_dir, f'{base}_p{pn}.png')
        img.save(pout)
        s = a.dpi / 72
        boxes = sorted((b['bbox'] for b in page.get_image_info()), key=lambda b: (round(b[1]), b[0]))
        strips = []
        for i, (x0, y0, x1, y1) in enumerate(boxes, 1):
            w_mm = (x1 - x0) / 72 * IN
            spine = w_mm - 2 * BLEED - 2 * PANEL
            if not 5 < spine < 11:
                continue                                    # not a wrap
            folds = [BLEED + PANEL, BLEED + PANEL + spine]
            for k, f in enumerate(folds):
                cx = x0 * s + f * pxmm
                c = img.crop((round(cx - SIDE * pxmm), round(y0 * s), round(cx + SIDE * pxmm), round(y1 * s)))
                c = c.resize((round(c.width * a.zoom), round(c.height * a.zoom)), Image.LANCZOS)
                strips.append((f'wrap {i} {"back|spine" if k == 0 else "spine|front"} ({spine:.2f} mm spine)', c))
        if not strips:
            print(f'page {pn}: no wraps found'); continue
        gap, lab = 30, 24
        W = sum(c.width for _, c in strips) + gap * (len(strips) - 1)
        Hh = max(c.height for _, c in strips) + lab
        sheet = Image.new('RGB', (W, Hh), (40, 40, 40))
        d = ImageDraw.Draw(sheet)
        x = 0
        for t, c in strips:
            sheet.paste(c, (x, lab))
            d.line([(x + c.width // 2, lab - 8), (x + c.width // 2, lab - 2)], fill=(0, 255, 255), width=2)
            d.text((x + 2, 2), t, fill=(255, 255, 255))
            x += c.width + gap
        fout = os.path.join(a.out_dir, f'{base}_p{pn}_folds.png')
        sheet.save(fout)
        print(f'page {pn}: {len(strips) // 2} wrap(s) -> {pout}, {fout} (cyan tick = fold)')


if __name__ == '__main__':
    main()
