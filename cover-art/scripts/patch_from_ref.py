#!/usr/bin/env python3
"""Replace glare (or damage) on a cover photo with clean pixels from another image of the same art.

  python3 patch_from_ref.py photo.jpg ref.png out.png --region e:CX,CY,RX,RY [--region ...]
      [--exclude r:X0,Y0,X1,Y1 ...] [--feather 25] [--preview-dir DIR]

Use when a photo has glare over art and a clean image of the SAME artwork exists: a
publisher image, another edition, a box set cover. The text can differ (Ranger's
Apprentice: the clean image was the Collection box set, which says COLLECTION where the
book says THE RUINS OF GORLAN); only the art inside --region is taken from it.

Steps:
  1. SIFT matches + homography (RANSAC) warp the reference onto the photo. Prints the
     inlier count; under 60 stops (wrong image, or too little shared art).
  2. Color: an affine color map (reference -> photo) is fit on pixels outside the regions
     and --exclude boxes (put text that differs between the two in --exclude), trimmed
     for outliers, then a smooth residual (sigma 120 px) follows the photo's lighting.
  3. The mapped reference replaces the photo inside the regions, feathered.
Regions, all in photo pixels, repeatable:
  e:CX,CY,RX,RY       ellipse          r:X0,Y0,X1,Y1    rectangle
  p:X,Y;X,Y;X,Y...    polygon (quote it in the shell)
Keep regions off any text the reference does not share, or its letters leak in. Writes
out.png, plus in --preview-dir (default: next to out): NAME_overlay.png (50/50 blend: look
for doubled text near your regions) and NAME_cmp.png (before | after crop of each region).
Single-photo glare removal (dark-channel or veil estimates) was tried first on that cover
and failed: light, misty art reads as glare. Prefer this, or a reshoot with the light moved.
Needs opencv-python-headless, numpy.
"""
import argparse
import os
import cv2
import numpy as np


def shape_mask(spec, h, w):
    m = np.zeros((h, w), np.uint8)
    kind, nums = spec.split(':', 1)
    if kind == 'p':
        pts = np.array([[int(float(v)) for v in xy.split(',')] for xy in nums.split(';')], np.int32)
        cv2.fillPoly(m, [pts], 1)
        return m
    n = [int(float(v)) for v in nums.split(',')]
    if kind == 'e':
        cv2.ellipse(m, (n[0], n[1]), (n[2], n[3]), 0, 0, 360, 1, -1)
    elif kind == 'r':
        cv2.rectangle(m, (n[0], n[1]), (n[2], n[3]), 1, -1)
    else:
        raise SystemExit(f'unknown region kind {kind!r} (use e:, r: or p:)')
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('photo'); ap.add_argument('ref'); ap.add_argument('out')
    ap.add_argument('--region', action='append', required=True)
    ap.add_argument('--exclude', action='append', default=[])
    ap.add_argument('--feather', type=float, default=25)
    ap.add_argument('--min-inliers', type=int, default=60)
    ap.add_argument('--preview-dir')
    a = ap.parse_args()

    p = cv2.imread(a.photo); r = cv2.imread(a.ref)
    if p is None or r is None:
        raise SystemExit('could not read the photo or the reference')
    h, w = p.shape[:2]
    sift = cv2.SIFT_create(8000)
    k1, d1 = sift.detectAndCompute(cv2.cvtColor(r, cv2.COLOR_BGR2GRAY), None)
    k2, d2 = sift.detectAndCompute(cv2.cvtColor(p, cv2.COLOR_BGR2GRAY), None)
    good = [m for m, n in cv2.BFMatcher().knnMatch(d1, d2, k=2) if m.distance < 0.7 * n.distance]
    if len(good) < 8:
        raise SystemExit('too few feature matches: is the reference the same art?')
    src = np.float32([k1[g.queryIdx].pt for g in good]); dst = np.float32([k2[g.trainIdx].pt for g in good])
    H, inl = cv2.findHomography(src, dst, cv2.RANSAC, 4.0)
    ninl = int(inl.sum())
    print(f'matches {len(good)}, inliers {ninl}; reference scale ~{np.sqrt(abs(np.linalg.det(H[:2, :2]))):.2f}x')
    if ninl < a.min_inliers:
        raise SystemExit(f'only {ninl} inliers (need {a.min_inliers}): alignment not trusted')
    warp = cv2.warpPerspective(r, H, (w, h), flags=cv2.INTER_LANCZOS4).astype(np.float32)
    valid = cv2.warpPerspective(np.full(r.shape[:2], 255, np.uint8), H, (w, h))
    valid = cv2.erode(valid, np.ones((15, 15), np.uint8)) > 128

    reg = np.zeros((h, w), np.uint8)
    for s in a.region:
        reg |= shape_mask(s, h, w)
    exc = np.zeros((h, w), np.uint8)
    for s in a.exclude:
        exc |= shape_mask(s, h, w)
    if (reg.astype(bool) & ~valid).mean() > 0.001:
        print('WARNING: part of a region is outside the reference image; that part keeps the photo')

    pf = p.astype(np.float32)
    fit = valid & (cv2.dilate(reg, np.ones((81, 81), np.uint8)) == 0) & (exc == 0)
    if fit.sum() < 5000:
        raise SystemExit('too few clean pixels left to match color: shrink --exclude or the regions')
    ps = cv2.GaussianBlur(pf, (0, 0), 3); ws = cv2.GaussianBlur(warp, (0, 0), 3)
    X = np.c_[ws[fit], np.ones(fit.sum())]; Y = ps[fit]
    for _ in range(3):
        M = np.linalg.lstsq(X, Y, rcond=None)[0]
        res = np.abs(X @ M - Y).sum(1)
        keep = res < np.percentile(res, 80); X, Y = X[keep], Y[keep]
    mapped = (np.c_[warp.reshape(-1, 3), np.ones(h * w)] @ M).reshape(h, w, 3)
    wt = fit.astype(np.float32)
    num = cv2.GaussianBlur((pf - mapped) * wt[..., None], (0, 0), 120)
    den = cv2.GaussianBlur(wt, (0, 0), 120)[..., None]
    mapped += num / np.maximum(den, 1e-3)
    print(f'color fit on {fit.mean():.0%} of the photo, median error {np.median(res):.1f} (sum of RGB)')

    alpha = cv2.GaussianBlur(reg.astype(np.float32), (0, 0), a.feather) * valid
    out = np.clip(pf * (1 - alpha[..., None]) + mapped * alpha[..., None], 0, 255).astype(np.uint8)
    cv2.imwrite(a.out, out)
    print(f'saved {a.out}')

    pdir = a.preview_dir or os.path.dirname(os.path.abspath(a.out))
    base = os.path.splitext(os.path.basename(a.out))[0]
    sc = 1000 / max(h, w)
    ov = cv2.addWeighted(p, 0.5, np.clip(warp, 0, 255).astype(np.uint8), 0.5, 0)
    cv2.imwrite(os.path.join(pdir, base + '_overlay.png'), cv2.resize(ov, None, fx=sc, fy=sc))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(reg)
    crops = []
    for i in range(1, n):
        x, y, bw, bh = stats[i, :4]
        x0, y0 = max(0, x - 40), max(0, y - 40); x1, y1 = min(w, x + bw + 40), min(h, y + bh + 40)
        c = np.hstack([p[y0:y1, x0:x1], np.full((y1 - y0, 8, 3), 255, np.uint8), out[y0:y1, x0:x1]])
        crops.append(cv2.resize(c, (1000, max(1, round(c.shape[0] * 1000 / c.shape[1])))))
    cv2.imwrite(os.path.join(pdir, base + '_cmp.png'), np.vstack(crops))
    print(f'look at {base}_overlay.png (doubled text = keep regions away) and {base}_cmp.png (before | after)')


if __name__ == '__main__':
    main()
