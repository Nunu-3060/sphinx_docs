"""14 章（発展的な話題）の図を作る。"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from common import image_panels, log, output_dir, plt, save
from gray_scott import initial_state, step
from laplacian import FloatArray
from models import FitzHughNagumo
from solver import random_perturbation

OUT = output_dir(__file__)


def mask_pattern() -> FloatArray:
    """画像（リング）で k を場所ごとに変える。リングの中は斑点、外は迷路になる。"""
    n = 256
    image = Image.new("L", (n, n), 0)
    draw = ImageDraw.Draw(image)
    draw.ellipse((40, 40, 216, 216), fill=255)
    draw.ellipse((90, 90, 166, 166), fill=0)
    mask = ndimage.gaussian_filter(np.asarray(image, np.float32) / 255.0, 3.0)
    feed = 0.030
    kill = (0.057 + 0.005 * mask).astype(np.float32)
    u, v = initial_state((n, n), "random", seed=0)
    for _ in range(15000):
        step(u, v, feed, kill)
    return v


def anisotropic() -> list[FloatArray]:
    """抑制因子 v だけ横方向の拡散を弱めると、縞が横向きにそろう。"""
    model = FitzHughNagumo()
    n = 128
    dt = 0.02
    ky = 2.0 * np.pi * np.fft.fftfreq(n)
    kx = 2.0 * np.pi * np.fft.rfftfreq(n)
    k2_iso = ky[:, None] ** 2 + kx[None, :] ** 2
    results = []
    for ratio in (1.0, 0.3):
        # v の拡散だけ、x 方向の拡散係数を ratio 倍にする。
        k2_v = ky[:, None] ** 2 + ratio * kx[None, :] ** 2
        u, v = random_perturbation((0.0, 0.0), (n, n), 0.01, 4)
        for _ in range(int(round(300.0 / dt))):
            fu, fv = model.reaction(u, v)
            u = np.fft.irfft2(np.fft.rfft2(u + dt * fu) / (1.0 + dt * model.du * k2_iso), s=(n, n))
            v = np.fft.irfft2(np.fft.rfft2(v + dt * fv) / (1.0 + dt * model.dv * k2_v), s=(n, n))
        results.append(u)
    return results


def laplacian_3d(a: FloatArray) -> FloatArray:
    result: FloatArray = -6.0 * a
    for axis in range(3):
        result += np.roll(a, 1, axis) + np.roll(a, -1, axis)
    return result


def gray_scott_3d() -> FloatArray:
    """3 次元の Gray-Scott モデル（迷路のパラメータ）。3 次元では dt <= 1/(6 du) が必要。"""
    n = 64
    feed, kill = 0.030, 0.057
    rng = np.random.default_rng(0)
    u = np.ones((n, n, n), np.float32)
    v = np.zeros((n, n, n), np.float32)
    for _ in range(60):
        z, y, x = (int(i) for i in rng.integers(0, n - 4, 3))
        u[z:z + 4, y:y + 4, x:x + 4] = 0.5
        v[z:z + 4, y:y + 4, x:x + 4] = 0.25
    u += (0.02 * rng.random((n, n, n))).astype(np.float32)
    dt = 0.8
    for _ in range(16000):
        uvv = u * v * v
        u += dt * (0.2 * laplacian_3d(u) - uvv + feed * (1.0 - u))
        v += dt * (0.1 * laplacian_3d(v) + uvv - (feed + kill) * v)
    return v


def plot_3d(v: FloatArray) -> None:
    """立方体の 3 つの面に、その面での v の値を色で塗った図と、中央の断面。"""
    n = v.shape[0]
    cmap = plt.get_cmap("magma")
    grid = np.arange(n + 1, dtype=float)
    a, b = np.meshgrid(grid, grid, indexing="ij")
    full = np.full_like(a, float(n))
    fig = plt.figure(figsize=(9.0, 3.6))
    ax = fig.add_subplot(1, 3, (1, 2), projection="3d")
    faces = (
        (a, b, full, v[:, :, -1]),  # z = n の面（x = a, y = b）
        (a, full, b, v[:, -1, :]),  # y = n の面（x = a, z = b）
        (full, a, b, v[-1, :, :]),  # x = n の面（y = a, z = b）
    )
    for x, y, z, values in faces:
        colors = cmap(np.clip(values / 0.4, 0.0, 1.0))
        ax.plot_surface(x, y, z, facecolors=colors, rstride=1, cstride=1, shade=False, linewidth=0,
                        antialiased=False)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=25, azim=35)
    ax.set_axis_off()
    ax.set_title("立方体の表面での v", fontsize=10)
    ax2 = fig.add_subplot(1, 3, 3)
    ax2.imshow(v[n // 2], cmap="magma", vmin=0.0, vmax=0.4)
    ax2.set_title("中央の断面", fontsize=10)
    ax2.set_axis_off()
    fig.tight_layout()
    save(fig, OUT / "gray_scott_3d.png")


def multiscale() -> FloatArray:
    """McCabe の多重スケールのチューリングパターン（の簡略版）。

    各スケールで「近くの平均（活性）」と「遠くの平均（抑制）」を求め、差が最も小さい
    スケールに従って値を少しだけ増減させる。
    """
    n = 256
    rng = np.random.default_rng(0)
    grid = rng.uniform(-1.0, 1.0, (n, n))
    scales = ((32, 64, 0.05), (16, 32, 0.04), (8, 16, 0.03), (4, 8, 0.02), (2, 4, 0.01))
    for _ in range(80):
        best = np.full((n, n), np.inf)
        delta = np.zeros((n, n))
        for r_act, r_inh, amount in scales:
            activator = ndimage.gaussian_filter(grid, r_act, mode="wrap")
            inhibitor = ndimage.gaussian_filter(grid, r_inh, mode="wrap")
            variation = np.abs(activator - inhibitor)
            chosen = variation < best
            best[chosen] = variation[chosen]
            delta[chosen] = np.where(activator > inhibitor, amount, -amount)[chosen]
        grid += delta
        grid = (grid - grid.min()) / (grid.max() - grid.min()) * 2.0 - 1.0
    return grid


def texture(v: FloatArray) -> None:
    """パターンを高さとみなして陰影を付け、テクスチャにする。"""
    height = ndimage.gaussian_filter(v, 1.0)
    gy, gx = np.gradient(height)
    normal = np.dstack([-gx * 40.0, -gy * 40.0, np.ones_like(height)])
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    light = np.array([-0.5, -0.6, 0.62])
    light /= np.linalg.norm(light)
    diffuse = np.clip(normal @ light, 0.0, 1.0)
    base = plt.get_cmap("copper")(np.clip(height / 0.4, 0.0, 1.0))[..., :3]
    shaded = np.clip(base * (0.35 + 0.75 * diffuse[..., None]), 0.0, 1.0)
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.6))
    axes[0].imshow(v, cmap="gray", vmin=0.0, vmax=0.4)
    axes[0].set_title("計算結果（v）", fontsize=10)
    axes[1].imshow(shaded)
    axes[1].set_title("高さとみなして陰影を付けた例", fontsize=10)
    for ax in axes:
        ax.set_axis_off()
    fig.tight_layout()
    save(fig, OUT / "texture.png")


def coral() -> FloatArray:
    u, v = initial_state((192, 192), "random", seed=5)
    for _ in range(12000):
        step(u, v, 0.054, 0.062)
    return v


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=5) as executor:
        masked = executor.submit(mask_pattern)
        aniso = executor.submit(anisotropic)
        three = executor.submit(gray_scott_3d)
        multi = executor.submit(multiscale)
        coral_v = executor.submit(coral)
        image_panels([masked.result()], [""], OUT / "mask.png", cmap="magma", vmin=0.0, vmax=0.4, size=4.0)
        image_panels(aniso.result(), ["等方的な拡散", "v の横方向の拡散を 0.3 倍"], OUT / "anisotropy.png",
                     cmap="viridis", size=3.2)
        image_panels([multi.result()], [""], OUT / "multiscale.png", cmap="magma", size=4.0)
        texture(coral_v.result())
        plot_3d(three.result())
    log("14 章の図を作った")
