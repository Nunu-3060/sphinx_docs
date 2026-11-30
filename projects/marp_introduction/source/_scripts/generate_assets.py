"""サンプルのスライドで使う画像素材を Pillow で描く.

build_examples.py から呼び出し、指定したディレクトリに PNG を書き出す。外部の素材を使わずに済むよう、
風景・ロゴ・模様の 3 種類を図形の組み合わせで描く。
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

Color = tuple[int, int, int]


def lerp_color(start: Color, end: Color, t: float) -> Color:
    """2 色の間を t（0〜1）で線形補間した色を返す."""
    r = round(start[0] + (end[0] - start[0]) * t)
    g = round(start[1] + (end[1] - start[1]) * t)
    b = round(start[2] + (end[2] - start[2]) * t)
    return (r, g, b)


def draw_landscape(path: Path) -> None:
    """背景画像の例：夕方の空と山の風景（1600 × 900）."""
    width, height = 1600, 900
    image = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(image)
    for y in range(height):
        draw.line([(0, y), (width, y)], fill=lerp_color((43, 108, 176), (246, 173, 85), y / (height - 1)))
    draw.ellipse([1110, 410, 1330, 630], fill=(254, 252, 191))
    draw.polygon([(0, 900), (0, 620), (260, 380), (520, 640), (760, 420), (1060, 700), (1320, 500),
                  (1600, 680), (1600, 900)], fill=(47, 133, 90))
    draw.polygon([(0, 900), (0, 760), (300, 620), (640, 800), (980, 640), (1300, 780), (1600, 700),
                  (1600, 900)], fill=(34, 84, 61))
    image.save(path, optimize=True)


def draw_logo(path: Path) -> None:
    """インライン画像の例：角の丸い四角に M の字を描いたロゴ（400 × 400）."""
    image = Image.new('RGBA', (400, 400), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle([20, 20, 380, 380], radius=60, fill=(49, 130, 206))
    draw.line([(90, 300), (90, 110), (200, 230), (310, 110), (310, 300)], fill=(255, 255, 255), width=40,
              joint='curve')
    for x, y in ((90, 300), (310, 300)):
        draw.ellipse([x - 20, y - 20, x + 20, y + 20], fill=(255, 255, 255))
    image.save(path, optimize=True)


def draw_pattern(path: Path) -> None:
    """分割背景・複数背景の例：円と菱形の幾何学模様（800 × 900）."""
    image = Image.new('RGB', (800, 900), (45, 55, 72))
    draw = ImageDraw.Draw(image)
    for cx, cy in ((200, 200), (600, 200), (200, 700), (600, 700)):
        draw.ellipse([cx - 120, cy - 120, cx + 120, cy + 120], outline=(99, 179, 237), width=6)
    draw.polygon([(400, 280), (570, 450), (400, 620), (230, 450)], outline=(246, 173, 85), width=6)
    image.save(path, optimize=True)


def generate(image_dir: Path) -> list[Path]:
    """image_dir に画像素材を書き出し、そのパスを返す."""
    image_dir.mkdir(parents=True, exist_ok=True)
    painters = {
        'landscape.png': draw_landscape,
        'logo.png': draw_logo,
        'pattern.png': draw_pattern,
    }
    paths: list[Path] = []
    for name, painter in painters.items():
        path = image_dir / name
        painter(path)
        paths.append(path)
    return paths


if __name__ == '__main__':
    generate(Path.cwd())
