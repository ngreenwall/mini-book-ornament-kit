#!/usr/bin/env python3
"""Match the tone and color of separately photographed panels to one reference panel.

  python3 match_panels.py REF IN OUT [IN OUT ...] --hue blue [--preview side.png]

Photos of the front, spine and back taken one at a time (or a digital front next to
photographed panels) differ in brightness, contrast and saturation. This maps each IN
onto REF (usually the front) in Lab, measured on the cover's main background color so
that text and art differences between panels do not skew it:
  - lightness: the 5th, 10th, 50th and 90th percentiles are mapped onto REF's (piecewise
    linear, black and white stay put), so darks, midtones and highlights all line up
  - color: chroma is scaled to REF's mean, and the hue center is moved to REF's
--hue: the background color all panels share: red, orange, yellow, green, teal, blue,
  purple, magenta, or an OpenCV hue range H0,H1 (0..180; wraps when H0 > H1). Required:
  picking it automatically locked onto gold text and wood instead of the blue background.
Ranger's Apprentice: spine was far more saturated (chroma x0.78), back 15% darker; after,
all three within a couple of points on the blue background.
Run before cutting panels. Then look at the panels side by side (--preview writes IN images
and REF in the order given, REF last, at the same height).
"""
import argparse
import cv2
import numpy as np


def mask(img, hue):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h0, h1 = hue
    hh = hsv[..., 0].astype(int)
    inrange = (hh >= h0) & (hh <= h1) if h0 <= h1 else (hh >= h0) | (hh <= h1)
    return inrange & (hsv[..., 1] > 60) & (hsv[..., 2] > 40)


def stats(img, hue):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    m = mask(img, hue)
    if m.mean() < 0.02:
        raise SystemExit(f'under 2% of pixels in hue {hue}: pick --hue for the shared background')
    L = np.percentile(lab[..., 0][m], [5, 10, 50, 90])
    da, db = lab[..., 1][m] - 128, lab[..., 2][m] - 128
    return lab, L, np.hypot(da, db).mean(), da.mean(), db.mean(), m.mean()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ref'); ap.add_argument('pairs', nargs='+', help='IN OUT pairs')
    ap.add_argument('--hue', required=True, help='red|orange|yellow|green|teal|blue|purple|magenta or H0,H1')
    ap.add_argument('--preview')
    a = ap.parse_args()
    if len(a.pairs) % 2:
        raise SystemExit('give IN OUT pairs')
    ref = cv2.imread(a.ref)
    names = {'red': (170, 10), 'orange': (8, 22), 'yellow': (20, 35), 'green': (35, 85),
             'teal': (80, 100), 'blue': (96, 134), 'purple': (125, 155), 'magenta': (145, 172)}
    hue = names.get(a.hue.lower()) or tuple(int(v) for v in a.hue.split(','))
    _, rL, rc, ra, rb, rf = stats(ref, hue)
    print(f'hue range {hue}; reference: {rf:.0%} of pixels, L p5/10/50/90 {rL.round().tolist()}, chroma {rc:.0f}')
    outs = []
    for src, dst in zip(a.pairs[::2], a.pairs[1::2]):
        img = cv2.imread(src)
        lab, L, c, am, bm, f = stats(img, hue)
        lab[..., 0] = np.interp(lab[..., 0], [0, *L, 255], [0, *rL, 255])
        k = rc / c
        da, db = lab[..., 1] - 128, lab[..., 2] - 128
        w = np.clip(np.hypot(da, db) / 30, 0, 1)        # move hue center on colorful pixels only
        lab[..., 1] = 128 + da * k + (ra - am * k) * w
        lab[..., 2] = 128 + db * k + (rb - bm * k) * w
        out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
        cv2.imwrite(dst, out)
        _, nL, nc, _, _, _ = stats(out, hue)
        print(f'{src}: chroma x{k:.2f}, L {L.round().tolist()} -> {nL.round().tolist()}, '
              f'chroma {c:.0f} -> {nc:.0f}  saved {dst}')
        outs.append(out)
    if a.preview:
        H = 1200
        row = [cv2.resize(i, (round(i.shape[1] * H / i.shape[0]), H)) for i in outs + [ref]]
        cv2.imwrite(a.preview, np.hstack(row))
        print(f'preview {a.preview}')


if __name__ == '__main__':
    main()
