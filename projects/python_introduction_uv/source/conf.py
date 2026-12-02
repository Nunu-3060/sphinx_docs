"""Sphinx の設定ファイルである。

設定項目の一覧は次を参照する。
https://www.sphinx-doc.org/ja/master/usage/configuration.html
"""

import pathlib
import zipfile

from sphinx.application import Sphinx

# -- プロジェクト情報 ---------------------------------------------------------

project = "Python uv 入門"
copyright = "2026, Nunu_3060"
author = "Nunu_3060"
version = "1.0"
release = "1.0"

# -- 一般設定 -----------------------------------------------------------------

extensions = [
    "sphinx.ext.githubpages",  # .nojekyll を出力する
    "sphinx.ext.graphviz",  # Graphviz の図をビルド時に生成する
    "sphinx_copybutton",  # コード例にコピーボタンを付ける
]

language = "ja"
exclude_patterns: list[str] = []

# 図・表・コードに番号を付け、:numref: で参照できるようにする
numfig = True
numfig_format = {
    "figure": "図 %s",
    "table": "表 %s",
    "code-block": "コード %s",
    "section": "%s 節",
}

# コピーボタンでは「PS> 」の後ろのコマンドだけをコピーし、行番号と出力はコピーしない
copybutton_exclude = ".linenos, .gp"
copybutton_prompt_text = r"PS> |\$ "
copybutton_prompt_is_regexp = True
copybutton_only_copy_prompt_lines = True

# -- Graphviz の設定 ----------------------------------------------------------

graphviz_output_format = "svg"
graphviz_dot_args = [
    "-Gfontname=Meiryo",
    "-Nfontname=Meiryo",
    "-Efontname=Meiryo",
]

# -- HTML 出力の設定 ----------------------------------------------------------

html_theme = "sphinx_rtd_theme"
html_title = f"{project} {release}"
html_search_language = "ja"
html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_theme_options = {
    "navigation_depth": 3,
    "collapse_navigation": False,
}

# 出力された HTML から rst ソースを閲覧できないようにする
html_copy_source = False
html_show_sourcelink = False

# -- linkcheck の設定 ---------------------------------------------------------

linkcheck_timeout = 30
linkcheck_retries = 2

# -- examples.zip の作成 ------------------------------------------------------

# zip に含めないフォルダー（仮想環境、ビルド結果、キャッシュ）
EXCLUDED_DIRS = {".venv", "dist", "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache"}


def generate_examples_zip(app: Sphinx) -> None:
    """examples フォルダーを _static/downloads/examples.zip にまとめる。"""
    src_dir = pathlib.Path(app.srcdir)
    examples_dir = src_dir.parent / "examples"
    output_dir = src_dir / "_static" / "downloads"
    output_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(output_dir / "examples.zip", "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(examples_dir.rglob("*")):
            relative = path.relative_to(examples_dir)
            if path.is_file() and not EXCLUDED_DIRS.intersection(relative.parts):
                zf.write(path, arcname=f"examples/{relative.as_posix()}")


def remove_empty_sources_dir(app: Sphinx, exception: Exception | None) -> None:
    """html_copy_source = False でも作られる空の _sources フォルダーを削除する。"""
    sources_dir = pathlib.Path(app.outdir) / "_sources"
    if exception is None and sources_dir.is_dir() and not any(sources_dir.iterdir()):
        sources_dir.rmdir()


def setup(app: Sphinx) -> None:
    app.connect("builder-inited", generate_examples_zip)
    app.connect("build-finished", remove_empty_sources_dir)
