#!/usr/bin/env python3
"""Cut a full jacket scan (back | spine | front, flaps already off or ignored) into the three
panels make_wrap_sheet.py reads: panels/NAME_back.png, NAME_spine.png, NAME_front.png.

  python3 split_jacket.py scan.png NAME --back L R --spine L R --front L R [--rows T B] [--thin]

Each L R is a scan x range (use ruler.py on the folds to read them; take edges just inside
worn fold bands). --rows trims scan junk top and bottom (default: full height).
Output is 2400 px tall (about 1045 dpi on the book): back and front 1592 wide (ratio 0.6633),
spine 392 regular or 261 thin. The script prints each piece's squeeze; keep it under 4%.
If a piece is off by more, fix the x range rather than accepting the stretch.
"""
import argparse, os
from PIL import Image

H = 2400
W_PANEL, W_SPINE, W_THIN = 1592, 392, 261

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scan'); ap.add_argument('name')
    for k in ('back', 'spine', 'front'):
        ap.add_argument('--' + k, type=int, nargs=2, required=True, metavar=('L', 'R'))
    ap.add_argument('--rows', type=int, nargs=2, metavar=('T', 'B'))
    ap.add_argument('--thin', action='store_true')
    ap.add_argument('--out-dir', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'panels'))
    a = ap.parse_args()
    im = Image.open(a.scan).convert('RGB')
    t, b = a.rows or (0, im.height)
    worst = 0
    for k, w in (('back', W_PANEL), ('spine', W_THIN if a.thin else W_SPINE), ('front', W_PANEL)):
        l, r = getattr(a, k)
        crop = im.crop((l, t, r, b))
        sq = (w / H) / (crop.width / crop.height) - 1
        worst = max(worst, abs(sq))
        out = os.path.join(a.out_dir, f'{a.name}_{k}.png')
        crop.resize((w, H), Image.LANCZOS).save(out)
        flag = '  <-- over 4%, fix the x range' if abs(sq) > 0.04 else ''
        need = round(crop.height * w / H)
        print(f'{k:5s} {r - l:5d} px wide (ratio wants {need}), squeeze {sq * 100:+.1f}%  -> {out}{flag}')
    if crop.height < 1000:
        print(f'soft source: {crop.height} px tall (under about 1000 px looks soft at this size)')

if __name__ == '__main__':
    main()
