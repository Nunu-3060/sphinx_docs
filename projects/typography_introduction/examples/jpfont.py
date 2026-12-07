"""日本語の図を描くためのフォント探索モジュール。

OS ごとに異なるフォントの置き場所を探し、書体の種類（明朝体、ゴシック体など）を
指定するとフォントを読み込んで返す。目的のフォントが見つからない場合は、
同じ種類の代替フォントへ、それも無ければ他の日本語フォントへフォールバックする。

使い方::

    from jpfont import load_font

    font = load_font("mincho", 48)
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from PIL import ImageFont


@dataclass(frozen=True)
class FontCandidate:
    """フォントの候補を表す。

    Attributes:
        filename: フォントファイルの名前（大文字と小文字は区別しない）。
        index: TTC（フォントコレクション）の中の番号。
        weight: 可変フォントの場合に指定するウエイト（100〜900）。
    """

    filename: str
    index: int = 0
    weight: int | None = None


# 書体の種類ごとの候補。先頭ほど優先度が高い。
# 本書の図は Noto Sans JP / Noto Serif JP を基本とし、無ければ OS 付属のフォントを使う。
CANDIDATES: dict[str, list[FontCandidate]] = {
    "mincho": [
        FontCandidate("NotoSerifJP-VF.ttf", weight=400),
        FontCandidate("NotoSerifJP[wght].ttf", weight=400),
        FontCandidate("NotoSerifJP-Regular.ttf"),
        FontCandidate("NotoSerifCJKjp-Regular.otf"),
        FontCandidate("NotoSerifCJK-Regular.ttc"),
        FontCandidate("yumin.ttf"),
        FontCandidate("ipaexm.ttf"),
        FontCandidate("msmincho.ttc"),
    ],
    "gothic": [
        FontCandidate("NotoSansJP-VF.ttf", weight=400),
        FontCandidate("NotoSansJP[wght].ttf", weight=400),
        FontCandidate("NotoSansJP-Regular.ttf"),
        FontCandidate("NotoSansCJKjp-Regular.otf"),
        FontCandidate("NotoSansCJK-Regular.ttc"),
        FontCandidate("YuGothM.ttc"),
        FontCandidate("ipaexg.ttf"),
        FontCandidate("msgothic.ttc"),
    ],
    # 以下は書体見本で使う。見つからなければ "mincho" か "gothic" に代わる。
    "yu_mincho": [FontCandidate("yumin.ttf")],
    "yu_gothic": [FontCandidate("YuGothM.ttc")],
    "ms_mincho": [FontCandidate("msmincho.ttc")],
    "ud_mincho": [FontCandidate("BIZ-UDMinchoM.ttc")],
    "ud_gothic": [FontCandidate("BIZ-UDGothicR.ttc")],
    "maru": [FontCandidate("HGRSMP.TTF"), FontCandidate("HGRSGU.TTC")],
    "kaisho": [FontCandidate("HGRSKP.TTF"), FontCandidate("HGRKK.TTC")],
    "kyokasho": [FontCandidate("UDDigiKyokashoN-R.ttc"), FontCandidate("HGRKK.TTC")],
    # 欧文書体
    "serif": [
        FontCandidate("times.ttf"),
        FontCandidate("LiberationSerif-Regular.ttf"),
        FontCandidate("DejaVuSerif.ttf"),
    ],
    "oldstyle": [FontCandidate("GARA.TTF"), FontCandidate("georgia.ttf"), FontCandidate("DejaVuSerif.ttf")],
    "sans": [
        FontCandidate("arial.ttf"),
        FontCandidate("LiberationSans-Regular.ttf"),
        FontCandidate("DejaVuSans.ttf"),
    ],
    "slab": [FontCandidate("ROCK.TTF"), FontCandidate("DejaVuSerif.ttf")],
    "mono": [FontCandidate("consola.ttf"), FontCandidate("cour.ttf"), FontCandidate("DejaVuSansMono.ttf")],
}

# 候補が見つからない場合に代わりに使う種類。
FALLBACK: dict[str, str] = {
    "yu_mincho": "mincho",
    "ms_mincho": "mincho",
    "ud_mincho": "mincho",
    "kaisho": "mincho",
    "kyokasho": "mincho",
    "yu_gothic": "gothic",
    "ud_gothic": "gothic",
    "maru": "gothic",
    "mincho": "gothic",
    "gothic": "mincho",
    "serif": "mincho",
    "oldstyle": "serif",
    "sans": "gothic",
    "slab": "serif",
    "mono": "gothic",
}


def font_dirs() -> list[Path]:
    """フォントが置かれている可能性のあるディレクトリを返す。"""
    home = Path.home()
    dirs = [
        Path(os.environ.get("SystemRoot", "C:/Windows")) / "Fonts",
        Path(os.environ.get("LOCALAPPDATA", str(home))) / "Microsoft" / "Windows" / "Fonts",
        Path("/usr/share/fonts"),
        Path("/usr/local/share/fonts"),
        home / ".fonts",
        home / ".local" / "share" / "fonts",
        Path("/System/Library/Fonts"),
        Path("/Library/Fonts"),
        home / "Library" / "Fonts",
    ]
    return [d for d in dirs if d.is_dir()]


@lru_cache(maxsize=1)
def font_index() -> dict[str, Path]:
    """フォントファイル名（小文字）からパスへの対応表を作る。"""
    index: dict[str, Path] = {}
    for directory in font_dirs():
        for path in directory.rglob("*"):
            if path.suffix.lower() in {".ttf", ".ttc", ".otf"}:
                index.setdefault(path.name.lower(), path)
    return index


def find_candidate(kind: str) -> tuple[Path, FontCandidate] | None:
    """種類 kind のフォントを探す。代替の種類もたどる。"""
    visited: set[str] = set()
    current: str | None = kind
    while current is not None and current not in visited:
        visited.add(current)
        for candidate in CANDIDATES.get(current, []):
            path = font_index().get(candidate.filename.lower())
            if path is not None:
                return path, candidate
        current = FALLBACK.get(current)
    return None


def load_font(kind: str, size: int, weight: int | None = None) -> ImageFont.FreeTypeFont:
    """種類 kind のフォントを大きさ size（ピクセル）で読み込む。

    Args:
        kind: CANDIDATES のキー（"mincho"、"gothic" など）。
        size: 文字の大きさ（ピクセル）。全角文字の仮想ボディの一辺になる。
        weight: 可変フォントのウエイト。None なら候補の既定値を使う。

    Raises:
        RuntimeError: 日本語フォントがひとつも見つからない場合。
    """
    found = find_candidate(kind)
    if found is None:
        raise RuntimeError(f"フォントが見つかりません: {kind}。Noto Sans JP などの日本語フォントを導入してください。")
    path, candidate = found
    font = ImageFont.truetype(str(path), size, index=candidate.index)
    use_weight = weight if weight is not None else candidate.weight
    if use_weight is not None:
        try:
            font.set_variation_by_axes([use_weight])
        except OSError:
            pass  # 可変フォントでなければウエイトは変えられない
    return font


def font_label(font: ImageFont.FreeTypeFont) -> str:
    """図の注記に使うフォントのファミリ名を返す。

    可変フォントではウエイトを変えてもスタイル名が更新されないため、ファミリ名だけを返す。
    """
    family, _ = font.getname()
    return family or "unknown"


if __name__ == "__main__":
    for name in CANDIDATES:
        result = find_candidate(name)
        print(f"{name:10s} -> {result[0] if result else '(見つからない)'}")
