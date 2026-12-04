"""Sphinx configuration for "対称性・タイリング・群論入門".

図と動画は examples のサンプルから生成済みのものを source/images と
source/_static/videos に置いてあり、ビルド時には生成しない
（作り直すときはプロジェクト直下の make_figures.bat を実行する）。
ビルド時に行うのは、examples の一括 ZIP の作成と、WebGL デモへのシェーダーの
書き込み（自作拡張 _ext/glsl_demo.py）だけである。
"""

import os
import sys
import tempfile
import zipfile
from pathlib import Path

_SOURCE = Path(__file__).resolve().parent
_ROOT = _SOURCE.parent
_EXAMPLES = _ROOT / "examples"
_EXTRA = _ROOT / "build" / "extra"

sys.path.insert(0, str(_SOURCE / "_ext"))

project = "対称性・タイリング・群論入門"
author = "Nunu_3060"
copyright = "2026, Nunu_3060"
release = "1.0"

language = "ja"

extensions = [
    "sphinx.ext.githubpages",  # .nojekyll を出力する
    "sphinx.ext.mathjax",
    "sphinx_copybutton",
    "glsl_demo",  # WebGL デモと動画の埋め込み（source/_ext/glsl_demo.py）
]

templates_path: list[str] = []
exclude_patterns: list[str] = []

html_theme = "sphinx_rtd_theme"
html_theme_options = {"navigation_depth": 3}
html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_title = project

# 出力された HTML から rst ソースを閲覧できないようにする
html_copy_source = False
html_show_sourcelink = False

# 図、表、コードに番号を付け、:numref: で参照できるようにする
numfig = True
numfig_format = {
    "figure": "図 %s",
    "table": "表 %s",
    "code-block": "リスト %s",
}

# コードブロックの既定の言語
highlight_language = "python"

# コピーボタンでプロンプト（$ や >>>）をコピー対象から除く
copybutton_prompt_text = r"\$ |>>> |> "
copybutton_prompt_is_regexp = True

# 数式の表記を短くするためのマクロ
mathjax3_config = {
    "tex": {
        "macros": {
            "RR": r"\mathbb{R}",
            "ZZ": r"\mathbb{Z}",
            "CC": r"\mathbb{C}",
            "QQ": r"\mathbb{Q}",
            "id": r"\mathrm{id}",
            "Stab": r"\operatorname{Stab}",
            "Orb": r"\operatorname{Orb}",
            "Fix": r"\operatorname{Fix}",
            "Ker": r"\operatorname{Ker}",
            "Img": r"\operatorname{Im}",
            "tr": r"\operatorname{tr}",
            "Iso": r"\operatorname{Isom}",
        },
    },
}


def _make_examples_zip() -> None:
    """examples フォルダーのサンプル（py、cfg、glsl/*.frag）を ZIP にまとめる.

    同時に複数のビルドが走っても壊れたファイルができないように、一時ファイルに
    書いてから置き換える。
    """
    _EXTRA.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in _EXAMPLES.rglob("*")
                   if p.is_file() and p.suffix in (".py", ".cfg", ".frag") and "__pycache__" not in p.parts)
    fd, tmp_name = tempfile.mkstemp(suffix=".zip", dir=_EXTRA)
    os.close(fd)
    with zipfile.ZipFile(tmp_name, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in files:
            zf.write(path, Path("examples") / path.relative_to(_EXAMPLES))
    os.replace(tmp_name, _EXTRA / "examples.zip")


# 本文から :download: で参照するため、文書の読み込みより前に作る
_make_examples_zip()


def _remove_empty_sources(app: object, exception: Exception | None) -> None:
    """html_copy_source = False でも作られる空の _sources フォルダーを消す."""
    sources = Path(app.outdir) / "_sources"  # type: ignore[attr-defined]
    if exception is None and sources.is_dir() and not any(sources.iterdir()):
        sources.rmdir()


def setup(app: object) -> None:
    """Sphinx の拡張機能として、ビルド後の処理を登録する."""
    app.connect("build-finished", _remove_empty_sources)  # type: ignore[attr-defined]
