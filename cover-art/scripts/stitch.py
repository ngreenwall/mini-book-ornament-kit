#!/usr/bin/env python3
"""Stitch partial jacket scans into one seamless back | spine | front image.

  python3 stitch.py out.png back_part.jpg [middle_part.jpg ...] front_part.jpg

Give the pieces LEFT TO RIGHT as they sit on the open jacket (back side first, front
last). Each neighbor pair must share an overlap, ideally the spine. For each pair the
script:
  1. matches SIFT features and fits a similarity transform (shift, rotation, scale) with
     RANSAC, so scans at slightly different angles or scanner scale still line up
  2. evens out exposure: per-channel gain from the overlap, applied to the new piece
  3. places a seam inside the overlap along the path where the two scans agree best
     (dynamic programming over pixel difference), then feathers it a few px
It prints inliers, rotation, scale and the alignment error in px. Error under about
1.5 px is clean. A preview of the seam is written next to the output (_seam.png).
Needs opencv-python-headless, numpy, Pillow.
"""
import argparse
import os
import cv2
import numpy as np


def load(p):
    im = cv2.imread(p, cv2.IMREAD_COLOR)
    if im is None:
        raise SystemExit(f'cannot read {p}')
    return im


def match(a, b, max_side=1600):
    """Similarity transform M (2x3) mapping b into a's pixel frame."""
    sa = min(1.0, max_side / max(a.shape[:2])); sb = min(1.0, max_side / max(b.shape[:2]))
    ga = cv2.cvtColor(cv2.resize(a, None, fx=sa, fy=sa, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    gb = cv2.cvtColor(cv2.resize(b, None, fx=sb, fy=sb, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    sift = cv2.SIFT_create(8000)
    ka, da = sift.detectAndCompute(ga, None)
    kb, db = sift.detectAndCompute(gb, None)
    pairs = cv2.BFMatcher(cv2.NORM_L2).knnMatch(db, da, k=2)
    good = [m for m, n in (p for p in pairs if len(p) == 2) if m.distance < 0.72 * n.distance]
    if len(good) < 12:
        raise SystemExit(f'only {len(good)} matches: do these two pieces overlap?')
    pb = np.float32([kb[m.queryIdx].pt for m in good]) / sb
    pa = np.float32([ka[m.trainIdx].pt for m in good]) / sa
    M, inl = cv2.estimateAffinePartial2D(pb, pa, method=cv2.RANSAC, ransacReprojThreshold=3.0,
                                         maxIters=5000, confidence=0.999)
    if M is None:
        raise SystemExit('could not fit a transform')
    inl = inl.ravel().astype(bool)
    # refine on full-res inliers
    M, _ = cv2.estimateAffinePartial2D(pb[inl], pa[inl], method=cv2.LMEDS)
    err = np.linalg.norm((pb[inl] @ M[:, :2].T + M[:, 2]) - pa[inl], axis=1)
    return M, inl.sum(), len(good), float(np.median(err)), pa[inl]


def seam_path(diff):
    """Min-cost top-to-bottom path through diff (h x w); returns x per row."""
    h, w = diff.shape
    cost = diff.copy()
    back = np.zeros((h, w), np.int8)
    for y in range(1, h):
        prev = cost[y - 1]
        l = np.r_[np.inf, prev[:-1]]; r = np.r_[prev[1:], np.inf]
        stack = np.vstack([l, prev, r])
        k = stack.argmin(0)
        cost[y] += stack[k, np.arange(w)]
        back[y] = k - 1
    x = np.zeros(h, int); x[-1] = int(cost[-1].argmin())
    for y in range(h - 1, 0, -1):
        x[y - 1] = np.clip(x[y] + back[y, x[y]], 0, w - 1)
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('pieces', nargs='+')
    ap.add_argument('--feather', type=int, default=6)
    a = ap.parse_args()
    if len(a.pieces) < 2:
        raise SystemExit('give at least two pieces, left to right')

    canvas = load(a.pieces[0]).astype(np.float32)
    have = np.ones(canvas.shape[:2], bool)
    T = np.eye(3)                                   # piece frame -> canvas frame
    off = np.zeros(2)                               # canvas origin shift so far
    seams = []
    prev = load(a.pieces[0])
    prevT = np.eye(3)
    for path in a.pieces[1:]:
        cur = load(path)
        M, ninl, ngood, err, pts = match(prev, cur)
        A = np.vstack([M, [0, 0, 1]])
        Tc = prevT @ A                              # cur -> canvas (before growing)
        ang = np.degrees(np.arctan2(M[1, 0], M[0, 0])); sc = np.hypot(M[0, 0], M[1, 0])
        print(f'{os.path.basename(path)}: {ninl}/{ngood} matches kept, rotation {ang:+.2f} deg, '
              f'scale {sc:.4f}, alignment error {err:.2f} px')
        if err > 1.5:
            print('  WARNING: error over 1.5 px, check the seam preview closely (paper may be warped)')
        # grow canvas to hold cur
        h, w = cur.shape[:2]
        corners = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], float) @ Tc.T
        H0, W0 = canvas.shape[:2]
        x0 = min(0, corners[:, 0].min()); y0 = min(0, corners[:, 1].min())
        x1 = max(W0, corners[:, 0].max()); y1 = max(H0, corners[:, 1].max())
        sx, sy = int(np.floor(-x0)), int(np.floor(-y0))
        NW, NH = int(np.ceil(x1)) + sx, int(np.ceil(y1)) + sy
        big = np.zeros((NH, NW, 3), np.float32); bh = np.zeros((NH, NW), bool)
        big[sy:sy + H0, sx:sx + W0] = canvas; bh[sy:sy + H0, sx:sx + W0] = have
        canvas, have = big, bh
        S = np.array([[1, 0, sx], [0, 1, sy], [0, 0, 1]], float)
        Tc = S @ Tc
        warped = cv2.warpAffine(cur.astype(np.float32), Tc[:2], (NW, NH), flags=cv2.INTER_LANCZOS4,
                                borderValue=(0, 0, 0))
        wm = cv2.warpAffine(np.ones((h, w), np.uint8), Tc[:2], (NW, NH), flags=cv2.INTER_NEAREST) > 0
        wm = cv2.erode(wm.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0     # drop resample edge
        ov = have & wm
        if ov.sum() < 1000:
            raise SystemExit('overlap too small')
        # exposure: per-channel gain from overlap
        g = np.array([np.median(canvas[..., c][ov]) / max(np.median(warped[..., c][ov]), 1) for c in range(3)])
        warped *= g
        print(f'  exposure gain B,G,R {np.round(g, 3)}')
        # seam inside the overlap's column range
        cols = np.where(ov.any(0))[0]; rows = np.where(ov.any(1))[0]
        c0, c1, r0, r1 = cols.min(), cols.max() + 1, rows.min(), rows.max() + 1
        d = np.abs(canvas[r0:r1, c0:c1] - warped[r0:r1, c0:c1]).sum(2)
        d = cv2.GaussianBlur(d, (0, 0), 2)
        d[~ov[r0:r1, c0:c1]] = 1e6
        # keep the seam away from overlap edges
        m = max(8, (c1 - c0) // 10); d[:, :m] += 1e5; d[:, -m:] += 1e5
        xs = seam_path(d) + c0
        # mask: right of seam comes from the new piece
        right = np.zeros((NH, NW), np.float32)
        X = np.arange(NW)[None, :]
        sx_full = np.full(NH, NW, float); sx_full[r0:r1] = xs
        sx_full[:r0] = xs[0]; sx_full[r1:] = xs[-1]
        right = np.clip((X - sx_full[:, None] + a.feather) / (2 * a.feather), 0, 1)
        right = np.where(wm & ~have, 1, np.where(have & ~wm, 0, right))
        right = np.where(wm | have, right, 0)
        canvas = canvas * (1 - right[..., None]) + warped * right[..., None]
        have = have | wm
        seams.append((xs, r0))
        prev, prevT = cur, Tc

    # crop to rows/cols fully covered
    rows = np.where(have.mean(1) > 0.98)[0]; cols = np.where(have[rows.min():rows.max() + 1].all(0))[0]
    y0, y1, x0, x1 = rows.min(), rows.max() + 1, cols.min(), cols.max() + 1
    out = np.clip(canvas[y0:y1, x0:x1], 0, 255).astype(np.uint8)
    cv2.imwrite(a.out, out)
    prev_img = out.copy()
    for xs, r0 in seams:
        for i, x in enumerate(xs[::3]):
            y = r0 + i * 3 - y0
            if 0 <= y < prev_img.shape[0] and 0 <= x - x0 < prev_img.shape[1]:
                prev_img[y, max(0, x - x0 - 1):x - x0 + 1] = (0, 0, 255)
    root, _ = os.path.splitext(a.out)
    cv2.imwrite(root + '_seam.png', prev_img)
    print(f'saved {a.out} {out.shape[1]}x{out.shape[0]} (cropped to fully covered area); seam preview {root}_seam.png')


if __name__ == '__main__':
    main()
