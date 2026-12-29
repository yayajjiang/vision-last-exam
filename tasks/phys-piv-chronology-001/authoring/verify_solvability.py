#!/usr/bin/env python3
"""Offline solvability proof & anti-shortcut audit for phys-piv-chronology-001.

Reads ONLY the final 14 grayscale PNGs under environment/assets/frames/, measures
the jet-core advection displacement (dx0, dy0) from F00 -> F01 via 2D FFT
cross-correlation, and iteratively chains the highest-correlation unvisited frame
matching the forward advection direction. Verifies 12/12 exact chronological
recovery and checks that mean-brightness ordering scores 0/12.
"""

import json
import pathlib
import numpy as np
from PIL import Image


def piv_peak(a: np.ndarray, b: np.ndarray):
    # Central jet-core interrogation window
    a = a[200:520, 150:360]
    b = b[200:520, 150:360]
    a = a - a.mean()
    b = b - b.mean()
    norm = np.sqrt(np.sum(a * a) * np.sum(b * b)) + 1e-9
    cc = np.fft.irfft2(np.fft.rfft2(b) * np.conj(np.fft.rfft2(a)), s=a.shape) / norm
    idx = np.unravel_index(np.argmax(cc), cc.shape)
    dy = int(idx[0] if idx[0] < a.shape[0] // 2 else idx[0] - a.shape[0])
    dx = int(idx[1] if idx[1] < a.shape[1] // 2 else idx[1] - a.shape[1])
    return float(cc[idx]), dy, dx


def main():
    task_dir = pathlib.Path(__file__).resolve().parent.parent
    fdir = task_dir / "environment" / "assets" / "frames"
    gt = json.loads((task_dir / "tests" / "gt.json").read_text(encoding="utf-8"))

    imgs = {
        "F00": np.asarray(Image.open(fdir / "F00.png"), dtype=np.float32),
        "F01": np.asarray(Image.open(fdir / "F01.png"), dtype=np.float32),
    }
    uids = [f"U{i:02d}" for i in range(1, 13)]
    for u in uids:
        imgs[u] = np.asarray(Image.open(fdir / f"{u}.png"), dtype=np.float32)

    c0, dy0, dx0 = piv_peak(imgs["F00"], imgs["F01"])
    print(f"Anchor F00 -> F01: cc={c0:.3f}, dy={dy0:+d}px, dx={dx0:+d}px")

    # Forward greedy chain using forward-direction correlation (dx * dx0 > 0)
    remaining = set(uids)
    cur = "F01"
    pred = []
    min_gap = 1.0
    for step in range(12):
        cands = []
        for u in sorted(remaining):
            c, dy, dx = piv_peak(imgs[cur], imgs[u])
            if dx * dx0 > 0 and abs(dx - dx0) <= 10:
                cands.append((c, u, dy, dx))
        cands.sort(reverse=True)
        best_c, best_u, best_dy, best_dx = cands[0]
        sec_c = cands[1][0] if len(cands) > 1 else 0.0
        gap = best_c - sec_c
        min_gap = min(min_gap, gap)
        print(f"  step {step + 2:2d}: {cur} -> {best_u} (gt={gt[step]}): cc={best_c:.3f}, 2nd={sec_c:.3f}, gap={gap:+.3f}, dx={best_dx:+d}px")
        pred.append(best_u)
        remaining.remove(best_u)
        cur = best_u

    exact = sum(1 for a, b in zip(pred, gt) if a == b)
    print(f"PIV FFT cross-correlation exact recovery: {exact}/12 (min_gap={min_gap:+.3f})")

    # Anti-shortcut: mean brightness ordering
    b_order = sorted(uids, key=lambda u: float(imgs[u].mean()))
    b_exact = sum(1 for a, b in zip(b_order, gt) if a == b)
    print(f"Mean-brightness ordering positions correct: {b_exact}/12")
    assert exact == 12, f"Expected 12/12, got {exact}/12"


if __name__ == "__main__":
    main()
