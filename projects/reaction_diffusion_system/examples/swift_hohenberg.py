"""Swift-Hohenberg 方程式でパターンの選択（縞か六方格子か）を調べる。

    ∂u/∂t = eps u - (1 + ∇²)² u + g u² - u³

線形項 L = eps - (1 - |k|²)² はフーリエ空間で掛け算になるので、
半陰的オイラー法 û(n+1) = (û(n) + dt N̂(u(n))) / (1 - dt L) で解く（周期境界）。

    python swift_hohenberg.py --eps 0.05 --g 0.3 --png out/hexagons.png
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from laplacian import FloatArray
from render import save_image


def simulate(eps: float, g: float, n: int = 128, cells_per_wavelength: int = 8, dt: float = 0.5,
             t_end: float = 1000.0, seed: int = 0) -> FloatArray:
    """小さな乱れから t_end まで計算し、最後の u を返す。

    最も不安定な波数は |k| = 1（波長 2π）なので、1 波長を cells_per_wavelength 点で表す。
    """
    dx = 2.0 * np.pi / cells_per_wavelength
    ky = 2.0 * np.pi * np.fft.fftfreq(n, d=dx)
    kx = 2.0 * np.pi * np.fft.rfftfreq(n, d=dx)
    k2 = ky[:, None] ** 2 + kx[None, :] ** 2
    linear = eps - (1.0 - k2) ** 2
    rng = np.random.default_rng(seed)
    u: FloatArray = 0.01 * rng.standard_normal((n, n))
    for _ in range(int(round(t_end / dt))):
        nonlinear = g * u * u - u**3
        u = np.fft.irfft2((np.fft.rfft2(u) + dt * np.fft.rfft2(nonlinear)) / (1.0 - dt * linear), s=(n, n))
    return u


def stability_limits(g: float) -> dict[str, float]:
    """振幅方程式から得られる安定性の境界（eps の値）。

    係数は γ = 2g、g1 = 3、g2 = 6（本文で導出する）。
    """
    gamma, g1, g2 = 2.0 * g, 3.0, 6.0
    return {
        "hexagon_exists": -(gamma**2) / (4.0 * (g1 + 2.0 * g2)),
        "stripe_stable": gamma**2 * g1 / (g2 - g1) ** 2,
        "hexagon_stable": gamma**2 * (2.0 * g1 + g2) / (g2 - g1) ** 2,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Swift-Hohenberg 方程式")
    parser.add_argument("--eps", type=float, default=0.05, help="線形の成長率 eps")
    parser.add_argument("--g", type=float, default=0.3, help="2 次の項の係数 g")
    parser.add_argument("--png", type=Path, default=Path("out/swift_hohenberg.png"), help="保存する PNG")
    args = parser.parse_args()
    limits = stability_limits(args.g)
    print(f"六方格子が存在する: eps > {limits['hexagon_exists']:.4f}")
    print(f"縞が安定: eps > {limits['stripe_stable']:.4f}")
    print(f"六方格子が安定: eps < {limits['hexagon_stable']:.4f}")
    save_image(args.png, simulate(args.eps, args.g), "viridis", scale=2)
    print(f"画像を保存した: {args.png}")


if __name__ == "__main__":
    main()
