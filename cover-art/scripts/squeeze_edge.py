#!/usr/bin/env python3
"""Pull edge text away from the cut on BUSY art, where smooth fills and mirrors show.

  python3 squeeze_edge.py panel.png out.png --side right --scale 0.97 [--strip-mm 1.3]

Squeezes the panel along one axis by --scale (keep 0.96 or more, the 4% squeeze rule),
anchored on the opposite side (for a front panel use --side right so the fold side stays
put; for a back panel use --side left). The gap that opens at --side is filled by stretching
the outer --strip-mm of art (must hold no text). Prints text-free strip size so you can check.
Used for Mistborn front: title and author 0.93 mm from the cut -> 2.05 mm at 0.97.
Measure before and after with preflight.py --measure (rgb mode works for colored text).
"""
import argparse
from PIL import Image

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--side', choices=['left', 'right'], required=True)
    ap.add_argument('--scale', type=float, required=True)
    ap.add_argument('--strip-mm', type=float, default=1.3)
    a = ap.parse_args()
    if a.scale < 0.96: print('warning: more than 4% squeeze, letters will look narrow')
    f = Image.open(a.src).convert('RGB'); W, H = f.size; px = H / 58.35
    if a.side == 'left': f = f.transpose(Image.FLIP_LEFT_RIGHT)
    nw = round(W * a.scale); sq = f.resize((nw, H), Image.LANCZOS)
    k = round(a.strip_mm * px)
    g = Image.new('RGB', (W, H)); g.paste(sq.crop((0, 0, nw - k, H)), (0, 0))
    g.paste(sq.crop((nw - k, 0, nw, H)).resize((W - nw + k, H), Image.LANCZOS), (nw - k, 0))
    if a.side == 'left': g = g.transpose(Image.FLIP_LEFT_RIGHT)
    g.save(a.out)
    print(f'saved {a.out}: content moved {(W - nw) / px:.2f} mm in from the {a.side} cut, '
          f'outer {a.strip_mm} mm stretched x{(W - nw + k) / k:.2f}')

if __name__ == '__main__':
    main()
