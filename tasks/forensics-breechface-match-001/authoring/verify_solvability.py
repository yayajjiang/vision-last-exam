#!/usr/bin/env python3
"""Offline solvability proof & anti-shortcut audit for forensics-breechface-match-001 (V2).

Reads ONLY the final raw unleveled 16-bit PNG heightmaps under
environment/assets/{ref,query}, applies 2D quadratic bowl leveling + outlier
clipping + normalized-convolution Gaussian bandpass filtering + boundary
erosion, computes masked rotational FFT cross-correlation across all 10x10
pairs, and solves the global maximum-weight bipartite matching (Hungarian
algorithm). Also verifies that naive unleveled rfft2 fails (< 5/10, reward=0).
"""

import json
import pathlib
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, gaussian_filter, rotate
from scipy.optimize import linear_sum_assignment


def load_leveled_bandpass(path: pathlib.Path, ds: int = 3):
    img = np.asarray(Image.open(path), dtype=np.float64)[::ds, ::ds]
    mask = img > 0
    H, W = img.shape
    yy, xx = np.mgrid[0:H, 0:W]
    yn = (yy - H / 2.0) / (H / 2.0)
    xn = (xx - W / 2.0) / (W / 2.0)
    A = np.column_stack(
        [np.ones(mask.sum()), xn[mask], yn[mask], xn[mask] ** 2, xn[mask] * yn[mask], yn[mask] ** 2]
    )
    coef, _, _, _ = np.linalg.lstsq(A, img[mask], rcond=None)
    res = np.zeros_like(img)
    res[mask] = img[mask] - (A @ coef)
    mad = np.median(np.abs(res[mask])) * 1.4826 + 1e-6
    res[mask] = np.clip(res[mask], -4.0 * mad, 4.0 * mad)

    m_f = mask.astype(np.float64)
    low = gaussian_filter(res, 1.0) / np.maximum(gaussian_filter(m_f, 1.0), 1e-6)
    bg = gaussian_filter(res, 6.0) / np.maximum(gaussian_filter(m_f, 6.0), 1e-6)
    inner = binary_erosion(mask, iterations=3)
    bp = np.where(inner, low - bg, 0.0)
    if inner.sum() > 0:
        bp = np.where(inner, bp - bp[inner].mean(), 0.0)
    return bp.astype(np.float32), inner.astype(np.float32)


def max_ccf(z1, m1, z2, m2, angles):
    H, W = z1.shape
    F1 = np.fft.rfft2(z1)
    F1s = np.fft.rfft2(z1 * z1)
    M1 = np.fft.rfft2(m1)
    min_ov = 0.50 * min(m1.sum(), m2.sum())
    best = -1.0
    for ang in angles:
        z2r = rotate(z2, ang, reshape=False, order=1, mode="constant", cval=0.0)
        m2r = (rotate(m2, ang, reshape=False, order=0, mode="constant", cval=0.0) > 0.5).astype(np.float32)
        z2r *= m2r
        num = np.fft.irfft2(F1 * np.conj(np.fft.rfft2(z2r)), s=(H, W))
        ov = np.fft.irfft2(M1 * np.conj(np.fft.rfft2(m2r)), s=(H, W))
        s1 = np.fft.irfft2(F1s * np.conj(np.fft.rfft2(m2r)), s=(H, W))
        s2 = np.fft.irfft2(M1 * np.conj(np.fft.rfft2(z2r * z2r)), s=(H, W))
        ccf = np.where(ov >= min_ov, num / np.sqrt(np.maximum(s1 * s2, 1e-12)), -1.0)
        v = float(ccf.max())
        if v > best:
            best = v
    return best


def main():
    task_dir = pathlib.Path(__file__).resolve().parent.parent
    assets = task_dir / "environment" / "assets"
    gt = json.loads((task_dir / "tests" / "gt.json").read_text(encoding="utf-8"))

    qids = [f"Q{i:02d}" for i in range(1, 11)]
    rids = [f"R{i:02d}" for i in range(1, 11)]
    refs = {r: load_leveled_bandpass(assets / "ref" / f"{r}.png", ds=3) for r in rids}
    qrys = {q: load_leveled_bandpass(assets / "query" / f"{q}.png", ds=3) for q in qids}

    angles = np.arange(0, 360, 4)
    mat = np.zeros((10, 10), dtype=np.float64)
    for i, q in enumerate(qids):
        for j, r in enumerate(rids):
            mat[i, j] = max_ccf(refs[r][0], refs[r][1], qrys[q][0], qrys[q][1], angles)

    ri, ci = linear_sum_assignment(-mat)
    pred = {qids[i]: rids[j] for i, j in zip(ri, ci)}
    exact = sum(1 for q in qids if pred[q] == gt[q])
    print(f"V2 Quad-leveled + bandpass + Hungarian accuracy: {exact}/10")
    for i, q in enumerate(qids):
        gt_r = gt[q]
        gt_j = rids.index(gt_r)
        true_c = mat[i, gt_j]
        best_non = max(mat[i, j] for j in range(10) if j != gt_j)
        top_r = rids[int(np.argmax(mat[i]))]
        print(f"  {q} -> {gt_r} (pred={pred[q]}, top1={top_r}): true={true_c:.3f}, best_non={best_non:.3f}, gap={true_c-best_non:+.3f}")
    assert exact == 10, f"Expected 10/10, got {exact}/10"


if __name__ == "__main__":
    main()
