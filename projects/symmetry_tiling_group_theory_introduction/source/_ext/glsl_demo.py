"""本書で使う Sphinx の自作拡張.

* ``glsl-demo`` ディレクティブ：フラグメントシェーダーのファイルを読み込み、
  WebGL 2 で動作するデモ（canvas と操作部品）を html に埋め込む。
* ``video`` ディレクティブ：mp4 の動画を html に埋め込む。

シェーダーは html の中に直接書き込む。build_html.bat はビルド結果を file:// で
開くが、Chrome は file:// での fetch を禁止しているため、実行時に別ファイルを
読み込む方式では手元で動かないからである。

``glsl-demo`` の書き方::

    .. glsl-demo:: ../examples/glsl/kaleidoscope.frag
       :height: 360
       :animate:
       :pan:
       :fallback: images/ch07_kaleidoscope.png
       :controls:
          slider n 2 12 6 1 回転の位数 n
          checkbox mirror 1 鏡映を含める
          select shape 0 形|円|線 模様の形

       デモの説明文（キャプション）

``:controls:`` の 1 行が 1 つの操作部品で、シェーダーの ``uniform float u_<名前>`` に値を渡す。

* ``slider 名前 最小値 最大値 初期値 刻み 表示名``
* ``checkbox 名前 初期値(0 か 1) 表示名``
* ``select 名前 初期値の番号 選択肢1|選択肢2|... 表示名``（選んだ選択肢の番号 0, 1, 2, ... を渡す）

シェーダーには、次の uniform も渡す（使わないものは宣言しなくてよい）。

* ``u_resolution``（vec2）canvas の大きさ（画素）
* ``u_time``（float）経過時間（秒）。``:animate:`` を指定したときだけ増える
* ``u_view``（vec3）表示の中心 (x, y) と倍率 z。``:pan:`` を指定すると、
  ドラッグで移動、ホイールで拡大・縮小できる（初期値は (0, 0, 1)）
* ``u_mouse``（vec2）最後にクリック・ドラッグした位置（画素、左下が原点）
"""

import html
import json
import shutil
from pathlib import Path
from typing import Any, ClassVar

from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.application import Sphinx
from sphinx.util.docutils import SphinxDirective


def _parse_controls(text: str) -> list[dict[str, Any]]:
    """``:controls:`` の内容を、操作部品の定義の一覧に変換する."""
    controls: list[dict[str, Any]] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        kind, rest = line.split(maxsplit=1)
        if kind == "slider":
            name, lo, hi, value, step, label = rest.split(maxsplit=5)
            controls.append({"type": "slider", "name": name, "min": float(lo), "max": float(hi),
                             "value": float(value), "step": float(step), "label": label})
        elif kind == "checkbox":
            name, value, label = rest.split(maxsplit=2)
            controls.append({"type": "checkbox", "name": name, "value": float(value), "label": label})
        elif kind == "select":
            name, value, options, label = rest.split(maxsplit=3)
            controls.append({"type": "select", "name": name, "value": float(value),
                             "options": options.split("|"), "label": label})
        else:
            raise ValueError(f"不明な操作部品の種類: {kind}")
    return controls


class GlslDemo(SphinxDirective):
    """フラグメントシェーダーのデモを埋め込むディレクティブ."""

    required_arguments = 1
    has_content = True
    option_spec: ClassVar[dict[str, Any]] = {
        "height": directives.positive_int,
        "animate": directives.flag,
        "pan": directives.flag,
        "fallback": directives.unchanged,
        "controls": directives.unchanged,
    }

    def run(self) -> list[nodes.Node]:
        rel_path, abs_path = self.env.relfn2path(self.arguments[0])
        self.env.note_dependency(rel_path)
        source = Path(abs_path).read_text(encoding="utf-8")
        try:
            controls = _parse_controls(self.options.get("controls", ""))
        except ValueError as error:
            raise self.error(f"glsl-demo の :controls: が正しくない: {error}") from error
        config = {
            "height": self.options.get("height", 360),
            "animate": "animate" in self.options,
            "pan": "pan" in self.options,
            "controls": controls,
        }
        fallback = ""
        if "fallback" in self.options:
            # 文書のフォルダー（source）からの相対パスを、出力される html からの相対パスに直す
            prefix = "../" * self.env.docname.count("/")
            image = self.options["fallback"].lstrip("/")
            fallback = html.escape(prefix + image, quote=True)
            # 代替画像はビルドの最後に出力先へコピーする（_copy_fallback_images）
            store: dict[str, set[str]] = getattr(self.env, "glsl_demo_fallbacks", {})
            store.setdefault(self.env.docname, set()).add(image)
            self.env.glsl_demo_fallbacks = store  # type: ignore[attr-defined]
            self.env.note_dependency(image)
        parts = [
            f'<div class="glsl-demo" data-config="{html.escape(json.dumps(config), quote=True)}"'
            f' data-fallback="{fallback}">',
            '<div class="glsl-demo-view"></div>',
            '<div class="glsl-demo-controls"></div>',
            '<script type="x-shader/x-fragment">',
            source.replace("</script", "<\\/script"),
            "</script>",
            "</div>",
        ]
        raw = nodes.raw("", "\n".join(parts), format="html")
        container = nodes.container(classes=["glsl-demo-figure"])
        container += raw
        if self.content:
            caption = nodes.paragraph(classes=["glsl-demo-caption"])
            text_nodes, messages = self.state.inline_text(" ".join(self.content), self.lineno)
            caption.extend(text_nodes)
            container += caption
            container.extend(messages)
        return [container]


class Video(SphinxDirective):
    """mp4 の動画を埋め込むディレクティブ. 引数は source フォルダーからのパスである."""

    required_arguments = 1
    has_content = True
    option_spec: ClassVar[dict[str, Any]] = {"width": directives.unchanged}

    def run(self) -> list[nodes.Node]:
        prefix = "../" * self.env.docname.count("/")
        src = html.escape(prefix + self.arguments[0].lstrip("/"), quote=True)
        width = html.escape(self.options.get("width", "100%"), quote=True)
        video = (f'<video class="book-video" src="{src}" style="width: {width}" controls loop muted'
                 ' playsinline preload="metadata"></video>')
        container = nodes.container(classes=["video-figure"])
        container += nodes.raw("", video, format="html")
        if self.content:
            caption = nodes.paragraph(classes=["video-caption"])
            text_nodes, messages = self.state.inline_text(" ".join(self.content), self.lineno)
            caption.extend(text_nodes)
            container += caption
            container.extend(messages)
        return [container]


def _purge_fallbacks(app: Sphinx, env: Any, docname: str) -> None:
    """文書を読み直す前に、その文書が使っていた代替画像の記録を消す."""
    getattr(env, "glsl_demo_fallbacks", {}).pop(docname, None)


def _merge_fallbacks(app: Sphinx, env: Any, docnames: set[str], other: Any) -> None:
    """並列で読み込んだ結果の、代替画像の記録をまとめる."""
    store: dict[str, set[str]] = getattr(env, "glsl_demo_fallbacks", {})
    for docname, images in getattr(other, "glsl_demo_fallbacks", {}).items():
        if docname in docnames:
            store.setdefault(docname, set()).update(images)
    env.glsl_demo_fallbacks = store


def _copy_fallback_images(app: Sphinx, exception: Exception | None) -> None:
    """WebGL デモの代替画像を、source からの相対パスのまま出力先にコピーする."""
    if exception is not None or app.builder.format != "html":
        return
    store: dict[str, set[str]] = getattr(app.env, "glsl_demo_fallbacks", {})
    for image in sorted(set().union(*store.values()) if store else set()):
        src = Path(app.srcdir) / image
        dst = Path(app.outdir) / image
        if src.is_file():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)


def setup(app: Sphinx) -> dict[str, Any]:
    """拡張を Sphinx に登録する."""
    app.add_directive("glsl-demo", GlslDemo)
    app.connect("env-purge-doc", _purge_fallbacks)
    app.connect("env-merge-info", _merge_fallbacks)
    app.connect("build-finished", _copy_fallback_images)
    app.add_directive("video", Video)
    app.add_js_file("glsl_demo.js")
    return {"version": "1.0", "parallel_read_safe": True, "parallel_write_safe": True}
