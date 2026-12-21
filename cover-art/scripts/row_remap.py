#!/usr/bin/env python3
"""Move a panel's rows so a band or rule lines up with the same band on the other panels.

Separate photos put a band that runs across the folds (a publisher band, a stripe, a rule)
at different heights on back, spine and front. Shifting a whole panel can push text into the
cut, so this remaps rows piecewise: squeeze or stretch plain rows, keep text rows 1:1, and
stretch the band itself a little if its height differs.

  python row_remap.py IN OUT --map OUT:SRC OUT:SRC ...

Each OUT:SRC pair says output row OUT shows source row SRC; rows between pairs are linear.
0:0 and the last row are added when missing (last row maps to itself). Keep a 1:1 segment
over text, and put the squeeze or stretch in plain background only. The script prints each
segment's scale and warns above 8% on segments you mark as content with --content A B
(output rows), or when a plain segment goes under 0.6x or over 2.5x.

Measure first: the band's first and last rows on every panel (rows where a column strip's
mean is over about 180). Line up to the panel with the least room (Persuasion: the back,
whose barcode box sat 1.7 mm from the tail cut). Move a front with crop_pad.py --cy instead
when its top or bottom is plain.

Persuasion spine (Dec 2026): band at 1595.5..1787.5 to the back's 1512..1716; PERSUASION ends
at 1251, PENGUIN CLASSICS at 2306:
  row_remap.py spine.png spine_aligned.png --map 1300:1300 1512:1595.5 1716:1787.5 \\
      2250:2321.5 --content 1512 1716
"""
import argparse
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--map', nargs='+', required=True, metavar='OUT:SRC')
    ap.add_argument('--content', type=int, nargs=2, action='append', default=[], metavar=('A', 'B'))
    a = ap.parse_args()
    s = np.asarray(Image.open(a.src).convert('RGB')).astype(float)
    H, W = s.shape[:2]
    pts = sorted((float(o), float(r)) for o, r in (p.split(':') for p in a.map))
    if pts[0][0] > 0:
        pts.insert(0, (0.0, 0.0))
    if pts[-1][0] < H - 1:
        pts.append((H - 1.0, H - 1.0))
    ok, sk = [p[0] for p in pts], [p[1] for p in pts]
    if any(np.diff(ok) <= 0) or any(np.diff(sk) <= 0):
        raise SystemExit('OUT and SRC must both increase')
    for (o0, r0), (o1, r1) in zip(pts, pts[1:]):
        sc = (o1 - o0) / (r1 - r0)
        content = any(o0 >= c0 - 1 and o1 <= c1 + 1 for c0, c1 in a.content)
        note = ''
        if content and abs(sc - 1) > 0.08:
            note = '  WARNING: content stretched over 8%'
        elif not content and not 0.6 <= sc <= 2.5:
            note = '  WARNING: plain rows scaled past 0.6x..2.5x'
        print(f'out {o0:.0f}..{o1:.0f} <- src {r0:.1f}..{r1:.1f}  x{sc:.3f}{note}')
    src = np.interp(np.arange(H), ok, sk)
    yy, xx = np.meshgrid(src, np.arange(W), indexing='ij')
    o = np.stack([map_coordinates(s[..., c], [yy, xx], order=3, mode='nearest') for c in range(3)], -1)
    Image.fromarray(np.clip(o, 0, 255).round().astype(np.uint8)).save(a.out)
    print('saved', a.out)


if __name__ == '__main__':
    main()
