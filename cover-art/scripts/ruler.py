#!/usr/bin/env python3
"""Zoomed crop of a scan with a pixel ruler, for reading fold and edge positions.

  python3 ruler.py scan.png out.png X0 Y0 X1 Y1 [--zoom 2] [--step 50]

Ticks every --step px along the top (x) and left (y) edges, labels every 2 steps, in SCAN
coordinates, so numbers can go straight into split_jacket.py, deskew.py or flat_panel.py.
Look at it (it is meant to be viewed), then read the fold x off the ruler.
"""
import argparse
from PIL import Image, ImageDraw

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scan'); ap.add_argument('out')
    ap.add_argument('box', type=int, nargs=4)
    ap.add_argument('--zoom', type=float, default=1.0)
    ap.add_argument('--step', type=int, default=50)
    a = ap.parse_args()
    x0, y0, x1, y1 = a.box
    z, s = a.zoom, a.step
    c = Image.open(a.scan).convert('RGB').crop((x0, y0, x1, y1))
    c = c.resize((round(c.width * z), round(c.height * z)), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    for x in range((x0 // s + 1) * s, x1, s):
        big = x % (2 * s) == 0; X = (x - x0) * z
        d.line([(X, 0), (X, 30 if big else 12)], fill=(255, 255, 0), width=2)
        if big: d.text((X + 3, 30), str(x), fill=(255, 255, 0))
    for y in range((y0 // s + 1) * s, y1, s):
        big = y % (2 * s) == 0; Y = (y - y0) * z
        d.line([(0, Y), (30 if big else 12, Y)], fill=(0, 255, 255), width=2)
        if big: d.text((34, Y - 6), str(y), fill=(0, 255, 255))
    c.save(a.out); print(f'saved {a.out} {c.size}')

if __name__ == '__main__':
    main()
