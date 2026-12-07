"""文字の仮想ボディ・字面・ベースラインを画像にする。

各文字について次の線を描く。

* 灰色の枠: 仮想ボディ（全角文字の字幅と高さ。和文フォントでは 1 em の正方形）
* 赤い枠: 字面（実際にインクが乗る範囲）
* 青い線: 欧文のベースライン
* 緑の破線: 仮想ボディの中心線

使い方::

    python glyph_box.py out.png 永あア字gA
"""

from __future__ import annotations

import sys

from PIL import Image, ImageDraw, ImageFont

from jpfont import font_label, load_font

# 和文の仮想ボディの上端からベースラインまでの距離（em）。多くの和文フォントは 0.88 em 前後である。
BASELINE_RATIO = 0.88


def ink_bbox(font: ImageFont.FreeTypeFont, ch: str, size: int) -> tuple[int, int, int, int] | None:
    """仮想ボディの左上を原点とした字面の範囲 (left, top, right, bottom) を返す。"""
    canvas = Image.new("L", (size * 3, size * 3), 0)
    ImageDraw.Draw(canvas).text((size, size + size * BASELINE_RATIO), ch, font=font, fill=255, anchor="ls")
    box = canvas.getbbox()
    if box is None:
        return None
    return box[0] - size, box[1] - size, box[2] - size, box[3] - size


def dashed_line(
    draw: ImageDraw.ImageDraw,
    start: tuple[float, float],
    end: tuple[float, float],
    color: tuple[int, int, int],
) -> None:
    """水平または垂直の破線を描く。"""
    (x0, y0), (x1, y1) = start, end
    length = max(abs(x1 - x0), abs(y1 - y0))
    step = 8.0
    t = 0.0
    while t < length:
        a, b = t / length, min(t + step / 2, length) / length
        draw.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill=color, width=1)
        t += step


def render(text: str, kind: str = "mincho", size: int = 160) -> Image.Image:
    """文字列 text の各文字について仮想ボディと字面を描いた画像を作る。"""
    font = load_font(kind, size)
    caption_font = load_font("gothic", 18)
    margin = 30
    advances = [font.getlength(ch) for ch in text]
    width = int(sum(advances) + margin * 2 + 20 * (len(text) - 1))
    height = size + margin * 2 + 30
    image = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(image)
    x = float(margin)
    top = margin
    for ch, adv in zip(text, advances):
        draw.rectangle((x, top, x + adv, top + size), outline=(150, 150, 150), width=2)
        dashed_line(draw, (x, top + size / 2), (x + adv, top + size / 2), (40, 160, 60))
        dashed_line(draw, (x + adv / 2, top), (x + adv / 2, top + size), (40, 160, 60))
        baseline = top + size * BASELINE_RATIO
        draw.line((x, baseline, x + adv, baseline), fill=(40, 90, 220), width=2)
        draw.text((x, baseline), ch, font=font, fill=(0, 0, 0), anchor="ls")
        box = ink_bbox(font, ch, size)
        if box is not None:
            draw.rectangle((x + box[0], top + box[1], x + box[2], top + box[3]), outline=(220, 50, 50), width=2)
        x += adv + 20
    draw.text((margin, height - 22), font_label(font), font=caption_font, fill=(100, 100, 100))
    return image


def main(argv: list[str]) -> None:
    output = argv[1] if len(argv) > 1 else "glyph_box.png"
    text = argv[2] if len(argv) > 2 else "永あア字gA"
    render(text).save(output)
    print(f"saved: {output}")


if __name__ == "__main__":
    main(sys.argv)
