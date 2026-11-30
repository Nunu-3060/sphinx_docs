Marp Core の拡張機能
====================

Marp Core は、Marpit の上に、技術的な発表で役立つ機能をいくつか加えている。この章ではそれらを順に説明し、あわせて Marp Core に無い図の入れ方も扱う。サンプル ``extensions.md`` の全体を示す。

.. literalinclude:: ../examples/07_extensions/extensions.md
   :language: markdown
   :linenos:
   :caption: examples/07_extensions/extensions.md

変換結果は `HTML <examples/07_extensions/extensions.html>`__ と `PDF <examples/07_extensions/extensions.pdf>`__ で確認できる。

数式
----

``$`` で囲むとインラインの数式、``$$`` で囲むとブロックの数式になる。記法は TeX と同じである（:numref:`fig-ext-math`）。

.. _fig-ext-math:

.. figure:: /_generated/slides/07_extensions/extensions.002.png
   :width: 480px
   :class: slide-image
   :alt: 本文中の E = mc の 2 乗と、ガウス積分のブロックの数式が表示されている。

   数式（12〜16 行目）

数式の描画には MathJax と KaTeX のどちらかを使う。グローバルディレクティブ ``math`` で選び、本書の版では、省略すると MathJax になる。

.. list-table:: 数式のライブラリ
   :header-rows: 1
   :widths: 18 82

   * - 値
     - 特徴
   * - ``mathjax``
     - 既定値。変換時に数式を SVG にして HTML に埋め込むので、表示にネットワークへの接続は要らない。対応する TeX の命令が多い。
   * - ``katex``
     - 描画が速い。数式のフォントを CDN から読み込むため、表示するときにネットワークへの接続が必要である。

KaTeX を使った例を示す。

.. literalinclude:: ../examples/07_extensions/katex.md
   :language: markdown
   :linenos:
   :caption: examples/07_extensions/katex.md

.. figure:: /_generated/slides/07_extensions/katex.001.png
   :width: 480px
   :class: slide-image
   :alt: テイラー展開の式が KaTeX で描画されている。

   KaTeX による数式

原稿の中に ``$`` を数式でない意味で書く場合（金額など）は、``\$`` とエスケープする。

絵文字
------

``:rocket:`` のようなショートコードと、Unicode の絵文字は、Twemoji の画像に置き換えられる（:numref:`fig-ext-emoji`）。OS によって絵文字の見た目が変わるのを防ぐためである。画像は CDN から読み込まれるので、表示や PDF への変換のときにネットワークへの接続が必要である。

.. _fig-ext-emoji:

.. figure:: /_generated/slides/07_extensions/extensions.003.png
   :width: 480px
   :class: slide-image
   :alt: ロケットとクラッカーの絵文字が画像として表示されている。

   絵文字（22 行目）

見出しの自動拡大
----------------

見出しの先頭に ``<!-- fit -->`` を書くと、その見出しが横幅いっぱいに広がる大きさに拡大される（:numref:`fig-ext-fit`）。表紙や、1 つの言葉を大きく見せたいスライドで使う。

.. _fig-ext-fit:

.. figure:: /_generated/slides/07_extensions/extensions.004.png
   :width: 480px
   :class: slide-image
   :alt: 「見出しを領域いっぱいに広げる」という見出しが、スライドの横幅いっぱいの大きさで表示されている。

   見出しの自動拡大（26 行目）

見出しが長い場合は縮小される。どちらの場合も、文字の大きさは見出しの長さで決まるので、短い見出しほど大きくなる。

コードブロックの自動縮小
------------------------

コードブロックがスライドに収まらない場合、文字が自動で小さくなる（:numref:`fig-ext-code`）。行が長すぎる場合だけでなく、行数が多すぎる場合も縮小される。ブロックの数式も同様に縮小される。

.. _fig-ext-code:

.. figure:: /_generated/slides/07_extensions/extensions.005.png
   :width: 480px
   :class: slide-image
   :alt: 長い行を含む JavaScript のコードブロックが、横幅に収まるよう小さな文字で表示されている。

   コードブロックの自動縮小（32〜37 行目）

自動縮小ははみ出しを防ぐだけで、読みやすさは保証しない。この例のように極端に小さくなる場合は、コードを短くするか、改行して整形するべきである。自動縮小の対象はコードブロックと数式だけで、箇条書きや段落がはみ出した場合は縮小されず、はみ出した部分が隠れる。

見出しの自動拡大とコードブロックの自動縮小は、テーマの ``@auto-scaling`` で有効になっている場合だけ働く（:doc:`ch08_custom_theme`）。組み込みテーマではすべて有効である。

コードの色分け
--------------

コードブロックの色分けには highlight.js を使う。言語名は ``python``、``javascript``、``bash`` など、highlight.js が対応している名前を書く。色はテーマの CSS で決まるので、変えたい場合は ``.hljs-keyword`` などのクラスに CSS を書く。

図を入れる
----------

Marp には、Mermaid や Graphviz のような図の記述言語を直接描画する機能は無い。図を入れるには、別のツールで画像にしてから、画像として貼る方法が確実である。サンプルでは、次の Graphviz の図を PNG にして使っている。

.. literalinclude:: ../examples/07_extensions/flow.dot
   :language: text
   :linenos:
   :caption: examples/07_extensions/flow.dot

.. code-block:: text
   :linenos:
   :caption: 図を PNG に変換するコマンド

   dot -Tpng -Gdpi=144 flow.dot -o flow.png

.. figure:: /_generated/slides/07_extensions/extensions.006.png
   :width: 480px
   :class: slide-image
   :alt: Markdown から HTML、HTML から PDF・PPTX・PNG への流れを表す図が貼られたスライド。

   Graphviz で描いた図（43 行目）

HTML で発表するだけなら SVG のほうが拡大しても粗くならない。PDF・PPTX・画像にも変換する場合は、:doc:`ch06_images`\ で述べたように、ローカルの画像の扱いに注意する。

Mermaid の場合は、Mermaid のコマンドラインツール（mermaid-cli）で SVG や PNG にしておく方法が使える。``--html`` を有効にして Mermaid のスクリプトを読み込み、ブラウザで描画させる方法もあるが、HTML の安全性を下げるうえ、PDF への変換で描画が間に合わないことがあるので、本書では勧めない。
