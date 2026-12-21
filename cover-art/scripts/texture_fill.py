#!/usr/bin/env python3
"""Extend a scan or photo above and below with its own background texture (cloth, paper grain).

Smooth fill plus synthetic grain reads as a flat band next to real pebbled cloth (Hazardous
Tales front, Dec 2026). This builds new rows from the scan's own background: the fine texture
of a donor strip (the plain rows nearest the edge, minus their blur) is cut into narrow
columns, each stacked from mirrored donor tiles at its own random height and donor position
(brick style, so tile seams never line up), on top of a per-column color taken from the edge
rows and eased into the strip's median color.

crop_pad.py uses it with --texture-fill. Standalone:

  python texture_fill.py scan.png out.png [--rows 100] [--trim T B] [--donor 12]

--trim drops T rows at the top and B at the bottom first (lighter photo edges, deskew wedges,
edge shadow). --donor is how many plain rows next to each edge to learn from: keep it inside
the plain margin, short of any frame line. Columns where the donor rows hold art (flag tips,
a shield poking past the frame) are skipped automatically.
"""
import argparse
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter


def _clean_cols(s, tol=45):
    """columns of strip s whose pixels all sit near the strip's median color (no art)."""
    med = np.median(s.reshape(-1, 3), 0)
    ok = (np.sqrt(((s - med) ** 2).sum(-1)) < tol).all(0)
    return np.convolve(ok, np.ones(9), 'same') == 9           # also drop columns next to art


def _color(s, ok, W):
    xs = np.arange(W)
    m = np.median(s, 0)
    out = np.zeros((W, 3), np.float32)
    for c in range(3):
        v = np.interp(xs, xs[ok], m[ok, c]) if ok.any() else np.full(W, np.median(m[:, c]))
        out[:, c] = gaussian_filter(v, 12, mode='nearest')
    return out


def _texture(s, ok, n, rng, cw=48, ov=8):
    W = s.shape[1]
    h = s.shape[0]
    hp = (s - gaussian_filter(s, (4, 4, 0)))[:, ok]
    if hp.shape[1] < cw + ov + 2:
        print(f'WARNING texture fill: only {hp.shape[1]} plain columns to learn from (need {cw + ov + 2}); '
              'the fill is flat color. Busy or one-way grain (wood): use stretch_edges.py instead')
        return np.zeros((n, W, 3), np.float32)
    out = np.zeros((n, W, 3), np.float32)
    wsum = np.zeros((n, W, 1), np.float32)
    ramp = np.ones(cw + ov, np.float32)
    ramp[:ov] = np.linspace(0.1, 1, ov)
    ramp[-ov:] = np.linspace(1, 0.1, ov)
    for x0 in range(-ov, W, cw):
        col, flip = [], bool(rng.integers(0, 2))
        while sum(c.shape[0] for c in col) < n + h:
            sx = int(rng.integers(0, hp.shape[1] - (cw + ov)))
            blk = hp[:, sx:sx + cw + ov]
            col.append(blk[::-1] if flip else blk)
            flip = not flip
        col = np.concatenate(col, 0)
        ph = int(rng.integers(0, h))
        col = col[ph:ph + n]
        xa, xb = max(0, x0), min(W, x0 + cw + ov)
        r = ramp[xa - x0:xb - x0][None, :, None]
        out[:, xa:xb] += col[:, xa - x0:xb - x0] * r
        wsum[:, xa:xb] += r
    return out / np.maximum(wsum, 1e-6)


def _block(strip, edge, n, rng):
    """n rows growing away from the edge (row 0 touches the scan)."""
    W = strip.shape[1]
    ok = _clean_cols(strip)
    base = _color(strip, ok, W)
    edge_c = _color(edge, _clean_cols(edge) & ok, W)
    t = np.clip(np.arange(n) / 24.0, 0, 1)[:, None, None]
    return _texture(strip, ok, n, rng) + (1 - t) * edge_c[None] + t * base[None]


def extend_rows(src, n_top, n_bot, donor=12, seed=11):
    """src: float (h, w, 3). Returns src with n_top rows added above and n_bot below."""
    rng = np.random.default_rng(seed)
    parts = []
    if n_top:
        parts.append(_block(src[:donor], src[:4], n_top, rng)[::-1])
    parts.append(src)
    if n_bot:
        parts.append(_block(src[-donor:][::-1], src[-4:][::-1], n_bot, rng))
    return np.concatenate(parts, 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scan'); ap.add_argument('out')
    ap.add_argument('--rows', type=int, default=100)
    ap.add_argument('--trim', type=int, nargs=2, default=[0, 0], metavar=('T', 'B'))
    ap.add_argument('--donor', type=int, default=12)
    a = ap.parse_args()
    src = np.asarray(Image.open(a.scan).convert('RGB'), np.float32)
    src = src[a.trim[0]:src.shape[0] - a.trim[1]]
    out = extend_rows(src, a.rows, a.rows, a.donor)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(a.out)
    print(f'saved {a.out} {out.shape[1]}x{out.shape[0]}; scan row y is now y - {a.trim[0]} + {a.rows}')


if __name__ == '__main__':
    main()
