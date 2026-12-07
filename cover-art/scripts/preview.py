#!/usr/bin/env python3
"""Quick look at one book's panels before preflight: the crops worth opening every time.

  python preview.py NAME [--out-dir DIR]

Reads panels/NAME_back.png, NAME_spine.png, NAME_front.png and writes three images:
  preview_NAME_wrap.png   back | spine | front at half size (does it read as one book?)
  preview_NAME_ends.png   head and tail 7 mm of back and front at 3/4 size (fill seams,
                          bands where a fill meets a photo, stray art in the margin)
  preview_NAME_spine.png  the spine at full size in three sections, side by side (edge
                          lines, clipped plaques, strip edges)
Open all three with the Read tool. Every issue found on the Hazardous Tales cover was in the
ends or the spine.
"""
import argparse
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name')
    ap.add_argument('--out-dir', default=HERE)
    a = ap.parse_args()
    p = {k: Image.open(os.path.join(HERE, '..', 'panels', f'{a.name}_{k}.png')).convert('RGB')
         for k in ('back', 'spine', 'front')}
    b, s, f = p['back'], p['spine'], p['front']
    H = b.height
    W = b.width + s.width + f.width
    wrap = Image.new('RGB', (W, H))
    wrap.paste(b, (0, 0)); wrap.paste(s, (b.width, 0)); wrap.paste(f, (b.width + s.width, 0))
    out = []
    o = os.path.join(a.out_dir, f'preview_{a.name}_wrap.png')
    wrap.resize((W // 2, H // 2), Image.LANCZOS).save(o); out.append(o)

    e = round(7 * H / 58.35)
    gap = 16
    ends = Image.new('RGB', (b.width + f.width + gap, 2 * e + gap), (30, 30, 30))
    ends.paste(b.crop((0, 0, b.width, e)), (0, 0)); ends.paste(f.crop((0, 0, f.width, e)), (b.width + gap, 0))
    ends.paste(b.crop((0, H - e, b.width, H)), (0, e + gap)); ends.paste(f.crop((0, H - e, f.width, H)), (b.width + gap, e + gap))
    o = os.path.join(a.out_dir, f'preview_{a.name}_ends.png')
    ends.resize((ends.width * 3 // 4, ends.height * 3 // 4), Image.LANCZOS).save(o); out.append(o)

    third = (H + 2) // 3
    sp = Image.new('RGB', (3 * s.width + 2 * gap, third), (30, 30, 30))
    for i in range(3):
        sp.paste(s.crop((0, i * third, s.width, min(H, (i + 1) * third))), (i * (s.width + gap), 0))
    o = os.path.join(a.out_dir, f'preview_{a.name}_spine.png')
    sp.save(o); out.append(o)
    print('\n'.join(out))


if __name__ == '__main__':
    main()
