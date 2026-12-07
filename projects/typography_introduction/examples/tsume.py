"""約物の詰め処理を行い、組み方の違いを画像で比較する。

全角の約物（括弧類・句読点・中点類）は、字面が仮想ボディの半分ほどしかなく、
残りがアキになっている。このアキの扱い方によって、次の組み方を比べる。

* ベタ組み: すべての文字を全角 1 字分の字幅で並べる。
* 約物の詰め: 約物が連続したときに、間のアキが二分を超えないように詰める。
* 約物半角: 約物をすべて半角（二分）の字幅で組む。
* プロポーショナル: 文字ごとの字面の幅に合わせて字幅を変える（OpenType の palt に相当）。

使い方::

    python tsume.py out.png
"""

from __future__ import annotations

import sys
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

from char_class import CLOSING_BRACKETS, COMMAS, FULL_STOPS, MIDDLE_DOTS, OPENING_BRACKETS
from jpfont import load_font


@dataclass(frozen=True)
class Spacing:
    """全角文字の仮想ボディ内での字面の前後のアキ（em 単位）。"""

    before: float
    after: float


def spacing_of(ch: str) -> Spacing:
    """文字 ch の字面の前後のアキを返す。約物以外はアキ無しとみなす。"""
    if ch in OPENING_BRACKETS:
        return Spacing(0.5, 0.0)
    if ch in CLOSING_BRACKETS or ch in FULL_STOPS or ch in COMMAS:
        return Spacing(0.0, 0.5)
    if ch in MIDDLE_DOTS:
        return Spacing(0.25, 0.25)
    return Spacing(0.0, 0.0)


def layout_beta(text: str) -> list[float]:
    """ベタ組み: 各文字の仮想ボディの左端の位置（em）を返す。"""
    return [float(i) for i in range(len(text))]


def gap_between(prev_ch: str, ch: str) -> float:
    """約物が連続するときの、字面と字面の間のアキ（em）を返す。

    JLReq の規定を簡略化した次の規則にしたがう。

    1. 前の字の後ろと次の字の前の両方にアキがあれば、小さい方のアキだけを残す
       （例:「」「」は二分、「」・」は四分）。
    2. 終わり括弧類・句読点の後ろに終わり括弧類・句読点が続けば、間はベタにする（例:「。」」）。
    3. 始め括弧類が続けば、間はベタにする（例:「「『」）。
    4. それ以外はアキをそのまま残す。
    """
    prev, current = spacing_of(prev_ch), spacing_of(ch)
    closing_like = CLOSING_BRACKETS + FULL_STOPS + COMMAS
    if prev.after > 0 and current.before > 0:
        return min(prev.after, current.before)
    if prev_ch in closing_like and ch in closing_like:
        return 0.0
    if prev_ch in OPENING_BRACKETS and ch in OPENING_BRACKETS:
        return 0.0
    return prev.after + current.before


def layout_tsume(text: str) -> list[float]:
    """約物の詰め: 連続する約物の間の余分なアキを gap_between の規則で取り除く。

    行頭の始め括弧類の前のアキも取り除く。
    """
    positions: list[float] = []
    x = 0.0
    for i, ch in enumerate(text):
        if i == 0:
            cut = spacing_of(ch).before  # 行頭の始め括弧類は前のアキを取る
        else:
            natural = spacing_of(text[i - 1]).after + spacing_of(ch).before
            cut = natural - gap_between(text[i - 1], ch)
        x -= cut
        positions.append(x)
        x += 1.0
    return positions


def layout_half(text: str) -> list[float]:
    """約物半角: 約物の字幅をすべて二分にする（中点類は字面の前後を四分ずつ詰める）。"""
    positions: list[float] = []
    x = 0.0
    for ch in text:
        space = spacing_of(ch)
        positions.append(x - space.before)
        x += 1.0 - space.before - space.after
    return positions


def ink_box(font: ImageFont.FreeTypeFont, ch: str, size: int) -> tuple[int, int] | None:
    """文字 ch の字面の左端と右端（ピクセル）を、仮想ボディの左端を 0 として返す。"""
    image = Image.new("L", (size * 2, size * 2), 0)
    ImageDraw.Draw(image).text((size // 2, size), ch, font=font, fill=255, anchor="ls")
    box = image.getbbox()
    if box is None:
        return None
    return box[0] - size // 2, box[2] - size // 2


def layout_proportional(text: str, font: ImageFont.FreeTypeFont, size: int, margin: float = 0.06) -> list[float]:
    """プロポーショナル: 字面の幅に前後 margin（em）のアキを加えて字幅とする。"""
    positions: list[float] = []
    x = 0.0
    for ch in text:
        box = ink_box(font, ch, size)
        if box is None:
            positions.append(x)
            x += 0.5
            continue
        left, right = box[0] / size, box[1] / size
        positions.append(x - left + margin)
        x += (right - left) + margin * 2
    return positions


def draw_row(
    draw: ImageDraw.ImageDraw,
    text: str,
    positions: list[float],
    origin: tuple[int, int],
    font: ImageFont.FreeTypeFont,
    size: int,
    show_box: bool = True,
) -> None:
    """位置 positions（em）に文字を並べる。show_box なら仮想ボディの枠も描く。"""
    ox, oy = origin
    for ch, pos in zip(text, positions):
        x = ox + pos * size
        if show_box:
            draw.rectangle((x, oy, x + size, oy + size), outline=(170, 190, 230))
        # 和文の仮想ボディでは、ベースラインは上端から約 0.88 em の位置にある。
        draw.text((x, oy + size * 0.88), ch, font=font, fill=(0, 0, 0), anchor="ls")


def render(text: str, size: int = 48) -> Image.Image:
    """4 種類の組み方を上下に並べた画像を作る。"""
    font = load_font("gothic", size)
    label_font = load_font("gothic", size // 2)
    rows = [
        ("ベタ組み", layout_beta(text)),
        ("約物の詰め", layout_tsume(text)),
        ("約物半角", layout_half(text)),
        ("プロポーショナル", layout_proportional(text, font, size)),
    ]
    label_width = int(size * 5.5)
    width = label_width + int(size * (len(text) + 1))
    height = int(size * 1.8 * len(rows) + size * 0.4)
    image = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(image)
    for i, (label, positions) in enumerate(rows):
        top = int(size * 0.4 + i * size * 1.8)
        draw.text((size // 4, top + size // 2), label, font=label_font, fill=(80, 80, 80), anchor="lm")
        draw_row(draw, text, positions, (label_width, top), font, size)
    return image


SAMPLE = "「組版」「約物」、（括弧）・中点。"


def main(argv: list[str]) -> None:
    output = argv[1] if len(argv) > 1 else "tsume.png"
    render(SAMPLE).save(output)
    print(f"saved: {output}")


if __name__ == "__main__":
    main(sys.argv)
