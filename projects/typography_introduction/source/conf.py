# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import os
import pathlib
import subprocess
import sys
import zipfile

from sphinx.application import Sphinx

# -- Project information -----------------------------------------------------

project = "日本語組版・タイポグラフィ入門"
copyright = "2026, Nunu_3060"
author = "Nunu_3060"

version = "1.0"
release = "1.0"

# -- General configuration ---------------------------------------------------

extensions = [
    "sphinx.ext.githubpages",  # 出力先に .nojekyll を作る
    "sphinx.ext.graphviz",
    "sphinx.ext.mathjax",
]

templates_path = ["_templates"]
exclude_patterns: list[str] = ["_scripts"]

language = "ja"

# 図・表・コードに番号を付け、:numref: で参照できるようにする。
numfig = True
numfig_format = {"figure": "図 %s", "table": "表 %s", "code-block": "コード %s"}

# Graphviz の図は PNG で出力する（閲覧環境のフォントに左右されないようにするため）。
graphviz_output_format = "png"
graphviz_dot_args = [
    "-Gdpi=110",
    "-Nfontname=Noto Sans JP",
    "-Efontname=Noto Sans JP",
    "-Gfontname=Noto Sans JP",
]

# -- Options for HTML output -------------------------------------------------

html_theme = "sphinx_rtd_theme"
html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_title = project

# 出力した HTML から rst のソースを閲覧できないようにする。
html_copy_source = False
html_show_sourcelink = False

# -- Generate figures --------------------------------------------------------


def generate_figures(app: Sphinx) -> None:
    """_scripts/make_figures.py を実行し、図を _generated に保存する。"""
    src_dir = pathlib.Path(app.srcdir)
    script = src_dir / "_scripts" / "make_figures.py"
    output_dir = src_dir / "_generated"
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    subprocess.run([sys.executable, str(script), str(output_dir)], env=env, check=True)


def generate_examples_zip(app: Sphinx) -> None:
    """examples/ のサンプルコードを _static/downloads/examples.zip にまとめる。"""
    src_dir = pathlib.Path(app.srcdir)
    examples_dir = src_dir.parent / "examples"
    output_dir = src_dir / "_static" / "downloads"
    output_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_dir / "examples.zip", "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(examples_dir.iterdir()):
            if path.suffix in (".py", ".cfg"):
                zf.write(path, arcname=f"examples/{path.name}")


def setup(app: Sphinx) -> None:
    app.connect("builder-inited", generate_figures)
    app.connect("builder-inited", generate_examples_zip)
