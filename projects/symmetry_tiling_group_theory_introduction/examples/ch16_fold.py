"""第 16 章：シェーダーと同じ「座標の折り畳み」を numpy で行い、模様を描く.

フラグメントシェーダーは画素ごとに同じ処理を並列に実行する。numpy でも、
すべての画素の座標を配列にして同じ式を一度に計算すれば、同じ絵が描ける。
ここでは examples/glsl の 4 つのシェーダー（translate、fold_p4m、hex_p6m、
rotate_fold）と同じ折り畳みを書き、WebGL が使えない環境のための静止画を作る。
"""

import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from numpy.typing import NDArray
from PIL import Image

import plot_utils

Floats = NDArray[np.float64]
BACKGROUND = np.array([0.96, 0.95, 0.90])


def pixel_coords(width: int, height: int) -> tuple[Floats, Floats]:
    """シェーダーと同じ座標（高さが -0.5〜0.5、上が +y）の配列 x、y を返す."""
    xs = (np.arange(width) + 0.5 - 0.5 * width) / height
    ys = (np.arange(height) + 0.5 - 0.5 * height) / height
    x, y = np.meshgrid(xs, ys[::-1])
    return x, y


def flag_mask(x: Floats, y: Floats, bx: float, by: float, h: float) -> NDArray[np.bool_]:
    """点 (bx, by) に立てた高さ h の旗（ポールと三角形の布）の内側にある点を True とする配列を返す."""
    pole = (np.abs(x - bx) < 0.06 * h) & (y > by) & (y < by + h)
    # 布：頂点 (bx, by + h)、(bx, by + 0.45 h)、(bx + 0.6 h, by + 0.75 h) の三角形
    u = (x - bx) / (0.6 * h)
    top = by + h - 0.25 * h * u
    bottom = by + 0.45 * h + 0.3 * h * u
    cloth = (u >= 0.0) & (u <= 1.0) & (y <= top) & (y >= bottom)
    result: NDArray[np.bool_] = pole | cloth
    return result


def paint(image: Floats, mask: NDArray[np.bool_], color: tuple[float, float, float]) -> Floats:
    """mask が True の画素を color で塗った画像を返す."""
    result: Floats = np.where(mask[..., None], np.array(color), image)
    return result


def translate_pattern(width: int, height: int, cells: float = 4.0) -> Floats:
    """translate.frag と同じ、fract による平行移動の模様（p1）を返す."""
    x, y = pixel_coords(width, height)
    qx, qy = x * cells, y * cells
    fx, fy = qx - np.floor(qx), qy - np.floor(qy)    # fract
    image = np.broadcast_to(BACKGROUND, (height, width, 3)).astype(float)
    image = paint(image, flag_mask(fx, fy, 0.3, 0.2, 0.6), (0.0, 0.45, 0.70))
    grid = np.minimum(np.minimum(fx, 1.0 - fx), np.minimum(fy, 1.0 - fy)) < 0.01
    return paint(image, grid, (0.5, 0.5, 0.5))


def fold_p4m_pattern(width: int, height: int, group: int = 3) -> Floats:
    """fold_p4m.frag と同じ、鏡映の折り畳みの模様を返す（group は 0 p1、1 pm、2 pmm、3 p4m）."""
    x, y = pixel_coords(width, height)
    qx, qy = 4.0 * x, 4.0 * y
    gx, gy = qx - np.floor(qx) - 0.5, qy - np.floor(qy) - 0.5
    fx, fy = gx.copy(), gy.copy()
    if group >= 1:
        fx = np.abs(fx)
    if group >= 2:
        fy = np.abs(fy)
    if group >= 3:
        swap = fy > fx
        fx, fy = np.where(swap, fy, fx), np.where(swap, fx, fy)
    image = np.broadcast_to(BACKGROUND, (height, width, 3)).astype(float)
    image = paint(image, flag_mask(fx, fy, 0.28, 0.04, 0.2), (0.0, 0.45, 0.70))
    if group >= 1:
        d = np.minimum(np.abs(gx), 0.5 - np.abs(gx))
        if group >= 2:
            d = np.minimum(d, np.minimum(np.abs(gy), 0.5 - np.abs(gy)))
        if group >= 3:
            d = np.minimum(d, np.minimum(np.abs(gx - gy), np.abs(gx + gy)) / math.sqrt(2.0))
        image = paint(image, d < 0.008, (0.84, 0.37, 0.0))
    return image


def hex_local(x: Floats, y: Floats) -> tuple[Floats, Floats]:
    """最も近い六角格子の点からの相対座標を返す（hex_p6m.frag の hexLocal と同じ）."""
    rx, ry = 1.0, math.sqrt(3.0)
    ax, ay = np.mod(x, rx) - 0.5 * rx, np.mod(y, ry) - 0.5 * ry
    bx, by = np.mod(x - 0.5 * rx, rx) - 0.5 * rx, np.mod(y - 0.5 * ry, ry) - 0.5 * ry
    use_a = ax * ax + ay * ay < bx * bx + by * by
    return np.where(use_a, ax, bx), np.where(use_a, ay, by)


def hex_p6m_pattern(width: int, height: int, mirror: bool = True, size: float = 0.12) -> Floats:
    """hex_p6m.frag と同じ、六角格子と回転の折り畳みの模様を返す."""
    x, y = pixel_coords(width, height)
    lx, ly = hex_local(2.0 * x, 2.0 * y)
    sector = math.pi / 3.0
    angle = np.mod(np.arctan2(ly, lx), sector)
    if mirror:
        angle = np.minimum(angle, sector - angle)
    r = np.hypot(lx, ly)
    fx, fy = r * np.cos(angle), r * np.sin(angle)
    image = np.broadcast_to(BACKGROUND, (height, width, 3)).astype(float)
    image = paint(image, flag_mask(fx, fy, 0.25, 0.01, size), (0.0, 0.62, 0.45))
    edge = np.zeros_like(lx)
    for k in range(3):
        t = k * sector
        edge = np.maximum(edge, np.abs(lx * math.cos(t) + ly * math.sin(t)))
    return paint(image, np.abs(edge - 0.5) < 0.006, (0.5, 0.5, 0.5))


def rotate_fold_pattern(width: int, height: int, n: int = 6, mirror: bool = False) -> Floats:
    """rotate_fold.frag と同じ、回転の折り畳みの模様を返す（回転の回数で色分けする）."""
    x, y = pixel_coords(width, height)
    sector = 2.0 * math.pi / n
    theta = np.mod(np.arctan2(y, x), 2.0 * math.pi)
    k = np.floor(theta / sector)
    local = theta - k * sector
    mirrored = mirror & (local > 0.5 * sector)
    local = np.where(mirrored, sector - local, local)
    r = np.hypot(x, y)
    fx, fy = r * np.cos(local), r * np.sin(local)
    phase = 2.0 * math.pi * k / n
    image = np.stack([0.55 + 0.4 * np.cos(phase + c) for c in (0.0, 2.1, 4.2)], axis=-1)
    image = np.where(mirrored[..., None], image * 0.75, image)
    image = paint(image, flag_mask(fx, fy, 0.2, 0.01, 0.09), (0.0, 0.45, 0.70))
    return paint(image, flag_mask(fx, fy, 0.36, 0.01, 0.07), (0.8, 0.47, 0.65))


def save_png(image: Floats, path: Path) -> None:
    """値が 0〜1 の RGB 配列を PNG で保存する."""
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(image, 0.0, 1.0) * 255).astype(np.uint8)).save(path, optimize=True)


def create_figure() -> Figure:
    """fold_p4m の 4 段階（p1、pm、pmm、p4m）を並べた図を返す."""
    fig, axes = plt.subplots(1, 4, figsize=(12.0, 3.3))
    for ax, (group, name) in zip(axes, enumerate(["p1（折り畳みなし）", "pm（x の abs）", "pmm（x と y の abs）",
                                                  "p4m（さらに x と y の入れ替え）"])):
        ax.imshow(fold_p4m_pattern(300, 300, group))
        ax.set_title(name, fontsize=10)
        ax.axis("off")
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図と、WebGL デモの代わりの静止画を保存する."""
    plot_utils.save_figure(create_figure(), images / "ch16_fold_steps.png", dpi=110)
    save_png(translate_pattern(640, 300), images / "ch16_translate.png")
    save_png(fold_p4m_pattern(640, 300), images / "ch16_fold_p4m.png")
    save_png(hex_p6m_pattern(640, 300), images / "ch16_hex_p6m.png")
    save_png(rotate_fold_pattern(400, 400), images / "ch16_rotate_fold.png")


def main() -> None:
    """4 つの模様を並べて表示する."""
    plot_utils.setup_font()
    fig, axes = plt.subplots(2, 2, figsize=(10.0, 7.0))
    panels = [(translate_pattern(400, 300), "並進（p1）"), (fold_p4m_pattern(400, 300), "鏡映の折り畳み（p4m）"),
              (hex_p6m_pattern(400, 300), "六角格子（p6m）"), (rotate_fold_pattern(300, 300), "回転の折り畳み（C6）")]
    for ax, (image, title) in zip(axes.ravel(), panels):
        ax.imshow(image)
        ax.set_title(title)
        ax.axis("off")
    plt.show()


if __name__ == "__main__":
    main()
