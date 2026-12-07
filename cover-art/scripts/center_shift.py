#!/usr/bin/env python3
"""Shift a panel's content sideways by dx px (+ = right) to center it in the visible
panel. The vacated edge is filled by reflecting the real pixels next to it (use only
where that edge strip is plain background).

Usage: python center_shift.py in.png out.png DX"""
import sys
import numpy as np
from PIL import Image

def shift_x(src, out, dx):
    a = np.array(Image.open(src).convert('RGB'))
    if dx > 0:
        a = np.pad(a, ((0, 0), (dx, 0), (0, 0)), mode='symmetric')[:, :-dx]
    elif dx < 0:
        a = np.pad(a, ((0, 0), (0, -dx), (0, 0)), mode='symmetric')[:, -dx:]
    Image.fromarray(a).save(out)
    print('saved', out, 'dx', dx)

if __name__ == '__main__':
    if len(sys.argv) != 4 or not sys.argv[3].lstrip('-').isdigit():
        sys.exit(__doc__)
    shift_x(sys.argv[1], sys.argv[2], int(sys.argv[3]))
