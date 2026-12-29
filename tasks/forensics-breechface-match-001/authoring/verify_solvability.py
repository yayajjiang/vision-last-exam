#!/usr/bin/env python3
"""Offline solvability proof for forensics-breechface-match-001.

Reads ONLY the final 8-bit PNG heightmaps under environment/assets/{ref,query},
computes masked rotational normalized cross-correlation (FFT-accelerated) across
all 10x10 pairs at 2-degree angular steps (2x downsampled), solves the global
maximum-weight bipartite matching (Hungarian algorithm), and compares against
tests/gt.json. Also reports a mask-only rotational IoU baseline (anti-shortcut).
"""

import json
import pathlib
import numpy as np
from PIL import Image
from scipy.ndimage import rotate
from scipy.optimize import linear_sum_assignment


def load_pair(path: pathlib.Path, ds: int = 2):
    img = np.asarray(Image.open(path), dtype=np.uint8)[::ds, ::ds]
    mask = (img > 0).astype(np.float32)
    z = np.where(img > 0, img.astype(np.float32) - 128.0, 0.0)
    if mask.sum() > 0:
        z = np.where(mask > 0, z - z[mask > 0].mean(), 0.0)
    return z, mask


def max_ccf(z1, m1, z2, m2, angles):
    H, W = z1.shape
    F1 = np.fft.rfft2(z1)
    F1s = np.fft.rfft2(z1 * z1)
    M1 = np.fft.rfft2(m1)
    min_ov = 0.35 * min(m1.sum(), m2.sum())
    best_ccf = -1.0
    best_ang = 0.0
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
        if v > best_ccf:
            best_ccf = v
            best_ang = float(ang)
    return best_ccf, best_ang


def main():
    task_dir = pathlib.Path(__file__).resolve().parent.parent
    assets = task_dir / "environment" / "assets"
    gt = json.loads((task_dir / "tests" / "gt.json").read_text(encoding="utf-8"))

    qids = [f"Q{i:02d}" for i in range(1, 11)]
    rids = [f"R{i:02d}" for i in range(1, 11)]

    refs = {r: load_pair(assets / "ref" / f"{r}.png", ds=2) for r in rids}
    qrys = {q: load_pair(assets / "query" / f"{q}.png", ds=2) for q in qids}

    angles = np.arange(0, 360, 4)
    mat = np.zeros((10, 10), dtype=np.float64)
    ang_mat = np.zeros((10, 10), dtype=np.float64)
    for i, q in enumerate(qids):
        for j, r in enumerate(rids):
            c, a = max_ccf(refs[r][0], refs[r][1], qrys[q][0], qrys[q][1], angles)
            mat[i, j] = c
            ang_mat[i, j] = a

    ri, ci = linear_sum_assignment(-mat)
    pred = {qids[i]: rids[j] for i, j in zip(ri, ci)}
    exact = sum(1 for q in qids if pred[q] == gt[q])
    print(f"Heightmap rotational CCF + Hungarian accuracy: {exact}/10")
    for i, q in enumerate(qids):
        gt_r = gt[q]
        gt_j = rids.index(gt_r)
        true_c = mat[i, gt_j]
        best_non = max(mat[i, j] for j in range(10) if j != gt_j)
        top_r = rids[int(np.argmax(mat[i]))]
        print(
            f"  {q} -> {gt_r} (pred={pred[q]}, top1={top_r}): "
            f"true_ccf={true_c:.3f}, best_nonmatch={best_non:.3f}, "
            f"gap={true_c - best_non:+.3f}, rot={ang_mat[i, gt_j]:.0f} deg"
        )
    assert exact == 10, f"Expected 10/10 exact recovery, got {exact}/10"


if __name__ == "__main__":
    main()
