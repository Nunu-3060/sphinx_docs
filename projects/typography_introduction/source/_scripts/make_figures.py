"""本書の図を生成するスクリプト。

conf.py からビルドの開始時に呼び出される。単独でも実行できる::

    python make_figures.py 出力先ディレクトリ

フォントの探索と一部の組版処理は examples/ のモジュールを再利用する。
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE.parents[1] / "examples"
sys.path.insert(0, str(EXAMPLES))

import matplotlib  # noqa: E402

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import glyph_box  # noqa: E402
import kinsoku  # noqa: E402
import tsume  # noqa: E402
from char_class import SMALL_KANA  # noqa: E402
from jpfont import find_candidate, font_label, load_font  # noqa: E402

Font = ImageFont.FreeTypeFont
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (110, 110, 110)
LIGHT = (200, 210, 230)
ACCENT = (210, 60, 60)
BLUE = (40, 90, 220)
BASELINE = 0.88  # 和文の仮想ボディ上端からベースラインまでの距離（em）


# ---------------------------------------------------------------------------
# 共通の描画処理
# ---------------------------------------------------------------------------


def new_canvas(width: float, height: float) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGB", (int(width), int(height)), WHITE)
    return image, ImageDraw.Draw(image)


def put(draw: ImageDraw.ImageDraw, x: float, y: float, ch: str, font: Font, size: int,
        fill: tuple[int, int, int] = BLACK) -> None:
    """仮想ボディの左上が (x, y) になるように 1 字を描く。"""
    draw.text((x, y + size * BASELINE), ch, font=font, fill=fill, anchor="ls")


def label(draw: ImageDraw.ImageDraw, xy: tuple[float, float], text: str, size: int = 20,
          fill: tuple[int, int, int] = GRAY, anchor: str = "la") -> None:
    draw.text(xy, text, font=load_font("gothic", size), fill=fill, anchor=anchor)


def glyph_tile(ch: str, font: Font, size: int) -> Image.Image:
    """1 字を仮想ボディの大きさのマスク画像（L モード）に描く。"""
    tile = Image.new("L", (size, size), 0)
    ImageDraw.Draw(tile).text((0, size * BASELINE), ch, font=font, fill=255, anchor="ls")
    return tile


def paste_mask(image: Image.Image, mask: Image.Image, x: float, y: float,
               color: tuple[int, int, int] = BLACK) -> None:
    image.paste(Image.new("RGB", mask.size, color), (int(round(x)), int(round(y))), mask)


# ---------------------------------------------------------------------------
# 第 2 章 歴史
# ---------------------------------------------------------------------------


def setup_matplotlib() -> None:
    """matplotlib で日本語を表示できるようにする。可変フォントは避ける。"""
    for kind in ("ud_gothic", "yu_gothic", "gothic"):
        found = find_candidate(kind)
        if found is None or "VF" in found[0].name or "[" in found[0].name:
            continue
        font_manager.fontManager.addfont(str(found[0]))
        name = font_manager.FontProperties(fname=str(found[0])).get_name()
        plt.rcParams["font.family"] = name
        return


def history_timeline(out: Path) -> None:
    eras = [
        ("活版印刷", 1869, 1990, "#8c6d46"),
        ("写真植字", 1929, 2005, "#4f7cac"),
        ("DTP", 1985, 2026, "#5a9e6f"),
        ("Web・電子書籍", 1995, 2026, "#c0703c"),
    ]
    events = [
        (1978, "JIS C 6226\n(後の JIS X 0208)"),
        (1985, "PostScript\nDTP の誕生"),
        (1991, "Unicode 1.0"),
        (1993, "JIS X 4051"),
        (1996, "OpenType"),
        (2000, "JIS X 0213"),
        (2009, "JLReq"),
        (2011, "EPUB 3"),
    ]
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(11, 6.4), dpi=110, gridspec_kw={"height_ratios": [1.1, 1]})
    for i, (name, start, end, color) in enumerate(eras):
        y = len(eras) - i
        ax.barh(y, end - start, left=start, height=0.6, color=color, alpha=0.85)
        ax.text(start + 2, y, f"{name}（{start}〜）", va="center", ha="left", color="white", fontsize=11)
    ax.axvspan(1975, 2015, color="#eeeeee", zorder=0)
    ax.text(1995, 0.35, "下の図の範囲", ha="center", fontsize=9, color="#666666")
    ax.set_xlim(1860, 2030)
    ax.set_ylim(0, len(eras) + 0.7)
    ax.set_yticks([])
    for side in ("left", "right", "top"):
        ax.spines[side].set_visible(False)
    ax.set_title("組版技術の変遷（期間はおおよその主流の時期）", fontsize=12)
    # 古い出来事ほど上の段に置き、注記が後の出来事の線と重ならないようにする。
    for j, (year, text) in enumerate(events):
        level = len(events) - j
        ax2.plot([year, year], [0, level], color="#999999", linewidth=0.8)
        ax2.plot(year, 0, marker="o", color="#333333")
        ax2.text(year + 0.3, level, f"{year}  " + text.replace("\n", " "), ha="left", va="center", fontsize=9.5)
    ax2.set_xlim(1974, 2022)
    ax2.set_ylim(-0.4, len(events) + 0.8)
    ax2.set_yticks([])
    for side in ("left", "right", "top"):
        ax2.spines[side].set_visible(False)
    ax2.set_title("文字コードと組版に関する主な規格・技術", fontsize=12)
    fig.tight_layout()
    fig.savefig(out / "history_timeline.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# 第 4 章 書体
# ---------------------------------------------------------------------------


def typeface_table(out: Path, name: str, rows: list[tuple[str, str]], sample: str, size: int = 52) -> None:
    label_w = 230
    image, draw = new_canvas(label_w + size * len(sample) * 0.85 + 60, (size + 50) * len(rows) + 20)
    for i, (title, kind) in enumerate(rows):
        top = 20 + i * (size + 50)
        font = load_font(kind, size)
        label(draw, (20, top + size * 0.35), title, 24, BLACK)
        label(draw, (20, top + size * 0.35 + 30), font_label(font), 15)
        draw.text((label_w, top + size * BASELINE), sample, font=font, fill=BLACK, anchor="ls")
        draw.line((20, top + size + 30, image.width - 20, top + size + 30), fill=LIGHT)
    image.save(out / name)


def typefaces(out: Path) -> None:
    typeface_table(out, "typefaces_ja.png", [
        ("明朝体", "yu_mincho"),
        ("ゴシック体", "yu_gothic"),
        ("丸ゴシック体", "maru"),
        ("楷書体", "kaisho"),
        ("教科書体", "kyokasho"),
        ("UD 書体", "ud_gothic"),
    ], "永遠の組版、あア Type 123")
    typeface_table(out, "typefaces_latin.png", [
        ("セリフ", "serif"),
        ("セリフ（ガラモン系）", "oldstyle"),
        ("サンセリフ", "sans"),
        ("スラブセリフ", "slab"),
        ("等幅", "mono"),
    ], "Typography 0123 Rag", size=56)


def weights(out: Path) -> None:
    size = 52
    values = [100, 200, 300, 400, 500, 600, 700, 800, 900]
    image, draw = new_canvas(780, (size + 24) * len(values) + 30)
    for i, weight in enumerate(values):
        font = load_font("gothic", size, weight=weight)
        top = 15 + i * (size + 24)
        label(draw, (20, top + size * 0.45), f"wght {weight}", 22, BLACK)
        draw.text((170, top + size * BASELINE), "永遠の組版 Type", font=font, fill=BLACK, anchor="ls")
    label(draw, (20, image.height - 26), f"{font_label(load_font('gothic', 10))}（可変フォント）", 15)
    image.save(out / "weights.png")


def face_size(out: Path) -> None:
    tiles = [glyph_box.render("国あアが", kind, 120) for kind in ("ms_mincho", "yu_mincho", "ud_mincho")]
    width = max(t.width for t in tiles)
    image, _ = new_canvas(width, sum(t.height for t in tiles))
    y = 0
    for tile in tiles:
        image.paste(tile, (0, y))
        y += tile.height
    image.save(out / "face_size.png")


# ---------------------------------------------------------------------------
# 第 5 章 単位
# ---------------------------------------------------------------------------


def glyph_box_figure(out: Path) -> None:
    glyph_box.render("永あア字gA", "mincho", 150).save(out / "glyph_box.png")


# ---------------------------------------------------------------------------
# 第 6 章 版面
# ---------------------------------------------------------------------------


def page_layout(out: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, 6.6), dpi=110)
    page_w, page_h = 148, 210
    top, bottom, gutter, fore = 22, 28, 20, 18
    for p in range(2):
        x0 = p * page_w
        ax.add_patch(Rectangle((x0, 0), page_w, page_h, fill=False, linewidth=1.5))
        left = x0 + (fore if p == 0 else gutter)
        body_w = page_w - gutter - fore
        body_h = page_h - top - bottom
        ax.add_patch(Rectangle((left, bottom), body_w, body_h, facecolor="#dfe8f5", edgecolor="#4f7cac"))
        for k in range(30):
            y = page_h - top - 3 - k * 5.4
            ax.plot([left + 2, left + body_w - 2], [y, y], color="#9db3d1", linewidth=1.2)
        outer = x0 + 8 if p == 0 else x0 + page_w - 8
        ha = "left" if p == 0 else "right"
        ax.text(outer, page_h - 12, "第 6 章 版面設計" if p == 1 else "日本語組版入門", ha=ha, fontsize=9, color="#555555")
        ax.text(outer, 10, str(24 + p), ha=ha, fontsize=10)
    ax.annotate("柱", xy=(page_w * 2 - 30, page_h - 10), xytext=(page_w * 2 + 12, page_h - 4), fontsize=11,
                arrowprops={"arrowstyle": "->"})
    ax.annotate("ノンブル", xy=(page_w * 2 - 10, 12), xytext=(page_w * 2 + 12, 4), fontsize=11,
                arrowprops={"arrowstyle": "->"})
    ax.annotate("版面", xy=(page_w + 80, 110), xytext=(page_w * 2 + 12, 110), fontsize=11,
                arrowprops={"arrowstyle": "->"})

    def dim(x1: float, y1: float, x2: float, y2: float, text: str, dx: float = 0, dy: float = 0) -> None:
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="<->", mutation_scale=10, color=(0.8, 0.2, 0.2)))
        ax.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, text, color=(0.8, 0.2, 0.2), fontsize=11,
                ha="center", va="center")

    dim(60, page_h, 60, page_h - top, "天", dx=7)
    dim(60, 0, 60, bottom, "地", dx=7)
    dim(page_w - gutter, 60, page_w, 60, "ノド", dy=6)
    dim(page_w, 60, page_w + gutter, 60, "ノド", dy=6)
    dim(0, 60, fore, 60, "小口", dy=6)
    dim(page_w * 2 - fore, 60, page_w * 2, 60, "小口", dy=6)
    ax.set_xlim(-5, page_w * 2 + 45)
    ax.set_ylim(-5, page_h + 5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("見開きページの各部の名称（横組み・左綴じの例）", fontsize=12)
    fig.tight_layout()
    fig.savefig(out / "page_layout.png")
    plt.close(fig)


def paper_sizes(out: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.6), dpi=110)
    series = {"A": (420, 594), "B": (515, 728)}
    for ax, (prefix, (w, h)) in zip(axes, series.items()):
        x, y = 0.0, 0.0
        cw, ch = w, h
        ax.add_patch(Rectangle((x, y), cw, ch, fill=False, linewidth=1.5))
        for n in range(3, 7):
            # 長辺を半分にすると次の番号の紙になる。片方の半分に名前を書き、もう片方をさらに分ける。
            if cw < ch:
                ch = ch // 2
                rect = (x, y + ch, cw, ch)
            else:
                cw = cw // 2
                rect = (x + cw, y, cw, ch)
            ax.add_patch(Rectangle(rect[:2], rect[2], rect[3], fill=False, linewidth=1.2))
            short, long_ = sorted((cw, ch))
            ax.text(rect[0] + rect[2] / 2, rect[1] + rect[3] / 2, f"{prefix}{n}\n{short}×{long_}", ha="center",
                    va="center", fontsize=13 - n)
            if n == 6:
                ax.text(x + cw / 2, y + ch / 2, f"{prefix}{n}", ha="center", va="center", fontsize=13 - n)
        ax.set_xlim(-10, w + 10)
        ax.set_ylim(-10, h + 10)
        ax.set_aspect("equal")
        ax.axis("off")
        title = "A 判" if prefix == "A" else "B 判（JIS）"
        ax.set_title(f"{title}：{prefix}2（{w}×{h}）を半分ずつに分けたもの（mm）", fontsize=12)
    fig.tight_layout()
    fig.savefig(out / "paper_sizes.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# 第 7 章 文字組み
# ---------------------------------------------------------------------------


def kumi_compare(out: Path) -> None:
    tsume.render(tsume.SAMPLE, 46).save(out / "kumi_compare.png")


def punctuation_body(out: Path) -> None:
    size = 110
    chars = [("「", (0.0, 0.5)), ("」", (0.5, 1.0)), ("（", (0.0, 0.5)), ("）", (0.5, 1.0)),
             ("、", (0.5, 1.0)), ("。", (0.5, 1.0)), ("・", None)]
    font = load_font("mincho", size)
    image, draw = new_canvas(40 + (size + 30) * len(chars), size + 90)
    for i, (ch, blank) in enumerate(chars):
        x = 30 + i * (size + 30)
        y = 30
        if blank is None:
            draw.rectangle((x, y, x + size * 0.25, y + size), fill=(250, 220, 200))
            draw.rectangle((x + size * 0.75, y, x + size, y + size), fill=(250, 220, 200))
        else:
            draw.rectangle((x + size * blank[0], y, x + size * blank[1], y + size), fill=(250, 220, 200))
        draw.line((x + size / 2, y, x + size / 2, y + size), fill=LIGHT)
        draw.rectangle((x, y, x + size, y + size), outline=GRAY, width=2)
        put(draw, x, y, ch, font, size)
        caption = "四分＋四分" if blank is None else "二分アキ"
        label(draw, (x + size / 2, y + size + 12), caption, 18, anchor="ma")
    image.save(out / "punctuation_body.png")


def waou(out: Path) -> None:
    size = 46
    font = load_font("gothic", size)
    space_em = font.getlength(" ") / size
    rows = [
        ("アキ無し", ["組版は", "Typesetting", "という"], 0.0),
        (f"半角空白（{space_em:.2f} em）", ["組版は", " Typesetting ", "という"], 0.0),
        ("四分アキ（0.25 em）", ["組版は", "Typesetting", "という"], 0.25),
    ]
    image, draw = new_canvas(940, 40 + len(rows) * (size + 40))
    for i, (title, parts, gap) in enumerate(rows):
        top = 25 + i * (size + 40)
        label(draw, (20, top + size * 0.5), title, 20, BLACK, anchor="lm")
        x = 330.0
        for j, part in enumerate(parts):
            if j > 0 and gap > 0:
                draw.rectangle((x, top, x + gap * size, top + size), fill=(250, 220, 200))
                x += gap * size
            draw.text((x, top + size * BASELINE), part, font=font, fill=BLACK, anchor="ls")
            x += font.getlength(part)
    image.save(out / "waou.png")


# ---------------------------------------------------------------------------
# 第 8 章 禁則処理
# ---------------------------------------------------------------------------


def draw_lines(draw: ImageDraw.ImageDraw, lines: list[kinsoku.Line], length: float, x0: float, y0: float,
               font: Font, size: int, pitch: float, mark_errors: bool = False) -> None:
    """行の配列を横組みで描く。行長の範囲を枠で示す。"""
    for n, line in enumerate(lines):
        top = y0 + n * pitch
        draw.rectangle((x0, top, x0 + length * size, top + size), outline=LIGHT)
        for k, (ch, pos) in enumerate(kinsoku.place(line, length)):
            color = BLACK
            if mark_errors and k == 0 and ch in kinsoku.NOT_STARTING:
                color = ACCENT
            if mark_errors and k == len(line.text) - 1 and ch in kinsoku.NOT_ENDING:
                color = ACCENT
            if line.hanging and k == len(line.text) - 1:
                color = BLUE
            put(draw, x0 + pos * size, top, ch, font, size, color)
        if line.method in ("oikomi", "oidashi", "hanging"):
            name = {"oikomi": "追い込み", "oidashi": "追い出し", "hanging": "ぶら下げ"}[line.method]
            label(draw, (x0 + length * size + 14 + (size if line.hanging else 0), top + size / 2), name, 16,
                  ACCENT, anchor="lm")


def kinsoku_compare(out: Path) -> None:
    size = 30
    pitch = size * 1.7
    font = load_font("mincho", size)
    text = kinsoku.SAMPLE
    # ぶら下げの例が現れるように、最後の図だけ行長を変えている。
    panels: list[tuple[str, float, list[kinsoku.Line], bool]] = [
        ("禁則処理なし（行長 12 字）", 12.0, kinsoku.break_lines(text, 12.0, "none"), True),
        ("追い込み（行長 12 字）", 12.0, kinsoku.break_lines(text, 12.0, "oikomi"), False),
        ("追い出し（行長 12 字）", 12.0, kinsoku.break_lines(text, 12.0, "oidashi"), False),
        ("ぶら下げ＋追い込み（行長 13 字）", 13.0, kinsoku.break_lines(text, 13.0, "oikomi", hanging=True), False),
    ]
    col_w = 13 * size + 160
    rows = max(len(p[2]) for p in panels)
    image, draw = new_canvas(30 + col_w * 2, 2 * (rows * pitch + 70) + 20)
    for i, (title, length, lines, marks) in enumerate(panels):
        x0 = 30 + (i % 2) * col_w
        y0 = 20 + (i // 2) * (rows * pitch + 70)
        label(draw, (x0, y0), title, 22, BLACK)
        draw_lines(draw, lines, length, x0, y0 + 40, font, size, pitch, marks)
    image.save(out / "kinsoku_compare.png")


# ---------------------------------------------------------------------------
# 第 9 章 行間と段落
# ---------------------------------------------------------------------------


PARAGRAPH = "行送りは、文字の大きさと行長に合わせて決める。行間が狭すぎると隣の行が目に入って読みにくく、広すぎると次の行の頭を探しにくい。"


def line_spacing(out: Path) -> None:
    size = 24
    length = 14.0
    font = load_font("mincho", size)
    lines = kinsoku.break_lines(PARAGRAPH, length, "oikomi")
    ratios = [1.0, 1.5, 1.75, 2.0]
    col_w = length * size + 40
    height = 60 + len(lines) * size * 2.0 + 20
    image, draw = new_canvas(20 + col_w * len(ratios), height)
    for i, ratio in enumerate(ratios):
        x0 = 20 + i * col_w
        label(draw, (x0, 15), f"行送り {ratio:g} em（行間 {ratio - 1:g} em）", 18, BLACK)
        for n, line in enumerate(lines):
            top = 60 + n * size * ratio
            for ch, pos in kinsoku.place(line, length):
                put(draw, x0 + pos * size, top, ch, font, size)
    image.save(out / "line_spacing.png")


def heading_layout(out: Path) -> None:
    size = 22
    length = 24.0
    pitch = size * 1.75
    font = load_font("mincho", size)
    head_font = load_font("gothic", int(size * 1.5))
    paragraphs = [
        "　見出しは、本文の行の位置を基準にして配置する。この例では見出しに本文3行分の領域を割り当て、その中央に見出しを置いている。これを3行取りという。",
        "　見出しの後の本文は、元の行の位置にそろうため、見開きの左右のページで行の位置がそろう。段落の先頭は全角1字分下げる。",
    ]
    total_lines = 14
    margin = 70
    image, draw = new_canvas(length * size + margin * 2 + 120, total_lines * pitch + margin * 2)
    for n in range(total_lines):
        top = margin + n * pitch
        draw.rectangle((margin, top, margin + length * size, top + size), fill=(242, 245, 250))
    y_line = 1
    # 3 行取りの見出し
    head_top = margin + y_line * pitch
    head_bottom = margin + (y_line + 2) * pitch + size
    draw.rectangle((margin - 6, head_top - 6, margin + length * size + 6, head_bottom + 6), outline=ACCENT, width=2)
    center = (head_top + head_bottom) / 2
    draw.text((margin + size * 2, center), "第1節　見出しの組み方", font=head_font, fill=BLACK, anchor="lm")
    label(draw, (margin + length * size + 14, center), "3 行取り", 18, ACCENT, anchor="lm")
    y_line += 3
    for para in paragraphs:
        for line in kinsoku.break_lines(para, length, "oikomi"):
            top = margin + y_line * pitch
            for ch, pos in kinsoku.place(line, length):
                put(draw, margin + pos * size, top, ch, font, size)
            y_line += 1
    label(draw, (margin + length * size + 14, margin + 4 * pitch + size / 2), "← 字下げ", 18, BLUE, anchor="lm")
    image.save(out / "heading_layout.png")


# ---------------------------------------------------------------------------
# 第 10 章 縦組み
# ---------------------------------------------------------------------------


ROTATE_IN_VERTICAL = "「」『』（）〔〕［］【】〈〉《》ー―…‥〜～－-–—"
PUNCT_IN_VERTICAL = "、。，．"


def vertical_tile(ch: str, font: Font, size: int) -> tuple[Image.Image, float, float]:
    """縦組み用の字形を作る。戻り値は (マスク, x 方向のずれ, y 方向のずれ)。

    OpenType の vert 機能の代わりに、括弧類や長音記号は 90 度回転し、
    句読点は仮想ボディの右上へ移動する。小書きの仮名は少し右上に寄せる。
    """
    tile = glyph_tile(ch, font, size)
    if ch in ROTATE_IN_VERTICAL:
        return tile.rotate(-90), 0.0, 0.0
    if ch in PUNCT_IN_VERTICAL:
        box = tile.getbbox()
        if box is None:
            return tile, 0.0, 0.0
        return tile, size * 0.86 - box[2], size * 0.12 - box[1]
    if ch in SMALL_KANA:
        return tile, size * 0.08, -size * 0.08
    return tile, 0.0, 0.0


def tokenize_vertical(text: str) -> list[tuple[str, str]]:
    """縦組み用に文字列を分ける。("char", 字) / ("tcy", 2 桁以下の数字) / ("latin", 欧文)。"""
    tokens: list[tuple[str, str]] = []
    i = 0
    while i < len(text):
        j = i
        if text[i].isascii() and text[i].isdigit():
            while j < len(text) and text[j].isascii() and text[j].isdigit():
                j += 1
            run = text[i:j]
            tokens.append(("tcy" if len(run) <= 2 else "latin", run))
        elif text[i].isascii() and text[i].isalpha():
            while j < len(text) and text[j].isascii() and (text[j].isalpha() or text[j] == " "):
                j += 1
            tokens.append(("latin", text[i:j]))
        else:
            j = i + 1
            tokens.append(("char", text[i]))
        i = j
    return tokens


def draw_vertical(image: Image.Image, text: str, x: float, y: float, font: Font, size: int,
                  marks: bool = False) -> None:
    """(x, y) を先頭の字の仮想ボディの左上として、1 行を縦に組む。"""
    draw = ImageDraw.Draw(image)
    for kind, run in tokenize_vertical(text):
        if kind == "char":
            tile, dx, dy = vertical_tile(run, font, size)
            paste_mask(image, tile, x + dx, y + dy)
            y += size
        elif kind == "tcy":
            width = font.getlength(run)
            scale = min(1.0, size / width) if width else 1.0
            tcy_font = font.font_variant(size=int(size * scale)) if scale < 1.0 else font
            w = tcy_font.getlength(run)
            draw.text((x + (size - w) / 2, y + size * BASELINE), run, font=tcy_font, fill=BLACK, anchor="ls")
            if marks:
                draw.rectangle((x - 3, y, x + size + 3, y + size), outline=BLUE)
            y += size
        else:
            length = font.getlength(run)
            strip = Image.new("L", (int(length) + 2, size), 0)
            ImageDraw.Draw(strip).text((0, size * BASELINE), run, font=font, fill=255, anchor="ls")
            paste_mask(image, strip.rotate(-90, expand=True), x, y)
            if marks:
                draw.rectangle((x - 3, y, x + size + 3, y + length), outline=ACCENT)
            y += length


def tategaki(out: Path) -> None:
    size = 40
    font = load_font("mincho", size)
    columns = [
        "「縦組み」では、句読点や括弧の",
        "向きと位置が変わる。長音記号",
        "も縦向きになる（ラーメン）。",
        "数字は12月25日のように縦中",
        "横で組むか、二〇二六年のよう",
        "に漢数字で組む。欧文はType",
        "のように時計回りに回転する。",
    ]
    lines = 15
    pitch = size * 1.8
    width = int(pitch * len(columns) + 80)
    height = int(size * lines + 80)
    image, draw = new_canvas(width, height)
    for i, column in enumerate(columns):
        x = width - 40 - pitch * (i + 1) + (pitch - size)
        draw.rectangle((x, 40, x + size, 40 + size * lines), outline=LIGHT)
        draw_vertical(image, column, x, 40, font, size, marks=True)
    image.save(out / "tategaki.png")


def vertical_forms(out: Path) -> None:
    size = 80
    font = load_font("mincho", size)
    chars = "、。「」（）ー〜…ょ"
    image, draw = new_canvas(170 + len(chars) * (size + 16), size * 2 + 110)
    label(draw, (20, 30 + size / 2), "横組み", 22, BLACK, anchor="lm")
    label(draw, (20, 80 + size * 1.5), "縦組み", 22, BLACK, anchor="lm")
    for i, ch in enumerate(chars):
        x = 150 + i * (size + 16)
        for row in range(2):
            y = 30 + row * (size + 50)
            draw.rectangle((x, y, x + size, y + size), outline=GRAY, width=2)
            draw.line((x + size / 2, y, x + size / 2, y + size), fill=LIGHT)
            draw.line((x, y + size / 2, x + size, y + size / 2), fill=LIGHT)
            if row == 0:
                put(draw, x, y, ch, font, size)
            else:
                tile, dx, dy = vertical_tile(ch, font, size)
                paste_mask(image, tile, x + dx, y + dy)
    image.save(out / "vertical_forms.png")


# ---------------------------------------------------------------------------
# 第 11 章 ルビ・圏点
# ---------------------------------------------------------------------------


def draw_ruby_run(draw: ImageDraw.ImageDraw, ruby: str, left: float, right: float, top: float,
                  font: Font, rsize: int, spread: bool) -> None:
    """ルビ文字列を [left, right] の範囲に配置する。spread なら 1:2:…:2:1 の比で字間を空ける。"""
    total = len(ruby) * rsize
    room = right - left
    if spread and room > total:
        unit = (room - total) / (2 * len(ruby))
        x = left + unit
        for ch in ruby:
            put(draw, x, top, ch, font, rsize)
            x += rsize + unit * 2
    else:
        x = left + (room - total) / 2
        for ch in ruby:
            put(draw, x, top, ch, font, rsize)
            x += rsize


def ruby(out: Path) -> None:
    size = 64
    rsize = size // 2
    font = load_font("mincho", size)
    rfont = load_font("mincho", rsize)
    image, draw = new_canvas(1120, 3 * (size + rsize + 70) + 40)

    def row(index: int, title: str, note: str) -> float:
        top = 30 + index * (size + rsize + 70)
        label(draw, (20, top + rsize + size / 2 - 12), title, 22, BLACK, anchor="lm")
        label(draw, (20, top + rsize + size / 2 + 16), note, 15, anchor="lm")
        return top

    # モノルビ: 親文字 1 字ごとにルビを付ける。ルビが長い字は前後の仮名に掛ける。
    top = row(0, "モノルビ", "1 字ごとに対応")
    x = 330.0
    put(draw, x, top + rsize, "の", font, size)
    x += size
    put(draw, x, top + rsize, "東", font, size)
    draw_ruby_run(draw, "とう", x, x + size, top, rfont, rsize, False)
    # 「京」のルビは 1.5 字分ある。前の「東」はルビ付きの漢字なので掛けられず、四分空ける。
    x += size * 1.25
    put(draw, x, top + rsize, "京", font, size)
    draw_ruby_run(draw, "きょう", x, x + size, top, rfont, rsize, False)
    x += size
    put(draw, x, top + rsize, "へ", font, size)
    x += size
    label(draw, (x + 30, top + rsize + size / 2), "「京」のルビは後ろの仮名に掛け、前の親文字との間は空ける", 16, anchor="lm")

    # グループルビ: 熟字訓など、まとまりにルビを付ける。
    top = row(1, "グループルビ", "まとまりに対応")
    x = 330.0
    put(draw, x, top + rsize, "の", font, size)
    x += size
    for k, ch in enumerate("五月雨"):
        put(draw, x + k * size, top + rsize, ch, font, size)
    draw_ruby_run(draw, "さみだれ", x, x + size * 3, top, rfont, rsize, True)
    put(draw, x + size * 3, top + rsize, "が", font, size)
    label(draw, (x + size * 4 + 30, top + rsize + size / 2), "ルビの字間を 1:2:2:2:1 で配分", 16, anchor="lm")

    # 熟語ルビ: 字ごとの対応を保ちつつ、熟語全体で配置を調整する。
    top = row(2, "熟語ルビ", "熟語全体で調整")
    x = 330.0
    put(draw, x, top + rsize, "の", font, size)
    x += size
    for k, ch in enumerate("東京"):
        put(draw, x + k * size, top + rsize, ch, font, size)
    draw_ruby_run(draw, "とうきょう", x, x + size * 2, top, rfont, rsize, False)
    put(draw, x + size * 2, top + rsize, "へ", font, size)
    label(draw, (x + size * 3 + 30, top + rsize + size / 2), "ルビ全体を熟語の中央にそろえる", 16, anchor="lm")
    image.save(out / "ruby.png")


def kenten(out: Path) -> None:
    size = 56
    font = load_font("mincho", size)
    text = "ここが最も重要な点である。"
    marked = range(4, 8)
    image, draw = new_canvas(size * len(text) + 60, 2 * (size + 40) + 40)
    for row, kind in enumerate(("●", "○")):
        top = 30 + row * (size + 40)
        for k, ch in enumerate(text):
            x = 30 + k * size
            put(draw, x, top + 14, ch, font, size)
            if k in marked:
                r = size * 0.08
                cx, cy = x + size / 2, top + 4
                if kind == "●":
                    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=BLACK)
                else:
                    draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=BLACK, width=2)
    image.save(out / "kenten.png")


# ---------------------------------------------------------------------------
# 第 12 章 欧文
# ---------------------------------------------------------------------------


def dashes(out: Path) -> None:
    size = 72
    items = [
        ("serif", "-", "ハイフンマイナス\nU+002D"),
        ("serif", "‐", "ハイフン\nU+2010"),
        ("serif", "–", "エンダッシュ\nU+2013"),
        ("serif", "—", "エムダッシュ\nU+2014"),
        ("serif", "−", "マイナス\nU+2212"),
        ("mincho", "―", "ホリゾンタルバー\nU+2015"),
        ("mincho", "ー", "長音記号\nU+30FC"),
        ("mincho", "〜", "波ダッシュ\nU+301C"),
        ("mincho", "～", "全角チルダ\nU+FF5E"),
    ]
    cell = 150
    image, draw = new_canvas(20 + cell * len(items), size + 150)
    small = load_font("gothic", 15)
    for i, (kind, ch, name) in enumerate(items):
        font = load_font(kind, size)
        x = 20 + i * cell
        draw.rectangle((x + 10, 20, x + cell - 10, 20 + size * 1.2), outline=LIGHT)
        w = font.getlength(ch)
        draw.text((x + (cell - w) / 2, 20 + size * 0.95), ch, font=font, fill=BLACK, anchor="ls")
        draw.multiline_text((x + cell / 2, 40 + size * 1.2), name, font=small, fill=GRAY, anchor="ma", align="center")
    image.save(out / "dashes.png")


KERN_PAIRS = {"AV": -0.08, "VA": -0.08, "AT": -0.06, "TA": -0.06, "Ty": -0.08, "Wo": -0.06, "yp": -0.01}


def kerning(out: Path) -> None:
    size = 90
    font = load_font("serif", size)
    words = ["AVATAR", "Typo", "Wolf"]
    image, draw = new_canvas(1150, 2 * (size + 60) + 30)
    for row, kern in enumerate((False, True)):
        top = 20 + row * (size + 60)
        label(draw, (20, top + size * 0.6), "カーニングあり" if kern else "カーニングなし", 22, BLACK, anchor="lm")
        x = 230.0
        for word in words:
            for k, ch in enumerate(word):
                draw.text((x, top + size), ch, font=font, fill=BLACK, anchor="ls")
                x += font.getlength(ch)
                if kern and k + 1 < len(word):
                    x += KERN_PAIRS.get(word[k:k + 2], 0.0) * size
            x += size * 0.5
    image.save(out / "kerning.png")


# ---------------------------------------------------------------------------


FIGURES: list[Callable[[Path], None]] = [
    history_timeline,
    typefaces,
    weights,
    face_size,
    glyph_box_figure,
    page_layout,
    paper_sizes,
    kumi_compare,
    punctuation_body,
    waou,
    kinsoku_compare,
    line_spacing,
    heading_layout,
    tategaki,
    vertical_forms,
    ruby,
    kenten,
    dashes,
    kerning,
]


def main(argv: list[str]) -> None:
    out = Path(argv[1]) if len(argv) > 1 else HERE.parent / "_generated"
    out.mkdir(parents=True, exist_ok=True)
    setup_matplotlib()
    for figure in FIGURES:
        figure(out)


if __name__ == "__main__":
    main(sys.argv)
