ディレクティブ
==============

ディレクティブは、テーマ、ページ番号、ヘッダ、背景色など、スライドの設定を書くための Marp の記法である。Markdown の本文とは別に書くので、原稿の内容と設定を分けて管理できる。ディレクティブの文法は Marpit が定めており、一部のディレクティブは Marp Core や Marp CLI が追加している。

ディレクティブの書き方
----------------------

ディレクティブは 2 通りの場所に書ける。

1. **フロントマター**\ ：ファイル先頭の YAML に書く。
2. **HTML コメント**\ ：本文中に ``<!-- 名前: 値 -->`` の形で書く。

.. code-block:: markdown
   :linenos:
   :caption: ディレクティブの 2 通りの書き方

   ---
   marp: true
   theme: gaia
   paginate: true
   ---

   # 1 枚目

   ---

   <!-- backgroundColor: aliceblue -->
   <!--
   header: 第 2 章
   footer: Marp 入門
   -->

   # 2 枚目

HTML コメントの中身も YAML として解釈されるので、12〜15 行目のように 1 つのコメントに複数のディレクティブを書ける。ディレクティブとして解釈できないコメントは、:doc:`ch04_basics`\ で述べた発表者ノートになる。

グローバルディレクティブとローカルディレクティブ
------------------------------------------------

ディレクティブには、スライド全体に効くグローバルディレクティブと、スライドごとに効くローカルディレクティブがある。

グローバルディレクティブ
^^^^^^^^^^^^^^^^^^^^^^^^

グローバルディレクティブは、どこに書いてもスライド全体に適用される。同じディレクティブを複数回書いた場合は、最後に書いた値が使われる。

.. list-table:: 主なグローバルディレクティブ
   :header-rows: 1
   :widths: 22 18 60

   * - 名前
     - 提供元
     - 内容
   * - ``theme``
     - Marpit
     - 使うテーマの名前。組み込みテーマは ``default``・``gaia``・``uncover``。
   * - ``style``
     - Marpit
     - テーマに追加する CSS。:doc:`ch07_style`\ で説明する。
   * - ``headingDivider``
     - Marpit
     - 指定した階層以下の見出しの前で、自動的にスライドを区切る。
   * - ``lang``
     - Marpit
     - スライドの言語（``lang`` 属性）。日本語の原稿では ``ja`` を指定するとよい。
   * - ``size``
     - Marp Core
     - スライドの大きさ。組み込みテーマでは ``16:9``\ （既定）と ``4:3`` を選べる。
   * - ``math``
     - Marp Core
     - 数式の描画に使うライブラリ（``mathjax`` または ``katex``）。:doc:`ch09_extensions`\ で説明する。
   * - ``title``、``description``、``author``、``keywords``、``url``、``image``
     - Marp CLI
     - HTML・PDF などに埋め込むメタデータ（題名、説明、作者など）。

``lang`` を省略すると、marp-cli は OS のロケール（環境変数 ``LANG`` など）から言語を決め、決められない場合は ``en-US`` を使う。変換する環境によって結果が変わり、日本語の原稿が英語として扱われると、読み上げソフトや、ブラウザの単語の区切りに影響する。日本語のスライドでは ``lang: ja`` を書いておくとよい。

ローカルディレクティブ
^^^^^^^^^^^^^^^^^^^^^^

ローカルディレクティブは、書いたスライドと、それ以降のすべてのスライドに適用される。フロントマターに書いた場合は、最初のスライドから適用される。

.. list-table:: ローカルディレクティブ
   :header-rows: 1
   :widths: 25 75

   * - 名前
     - 内容
   * - ``paginate``
     - ページ番号の表示。``true``・``false``・``hold``・``skip`` を指定できる（後述）。
   * - ``header``
     - スライドの上部に表示する文字列。Markdown の強調や画像も書ける。
   * - ``footer``
     - スライドの下部に表示する文字列。
   * - ``class``
     - スライド（``section`` 要素）に付ける HTML のクラス。空白で区切って複数指定できる。
   * - ``backgroundColor``
     - 背景色（CSS の ``background-color``）。
   * - ``backgroundImage``
     - 背景画像（CSS の ``background-image``。``url(...)`` やグラデーションを書く）。
   * - ``backgroundPosition``、``backgroundRepeat``、``backgroundSize``
     - 背景画像の位置・繰り返し・大きさ。``backgroundImage`` を指定したときの既定値はそれぞれ ``center``、``no-repeat``、``cover``。
   * - ``color``
     - 文字の色（CSS の ``color``）。
   * - ``transition``
     - HTML 出力でのページの切り替え効果（Marp CLI が提供）。:doc:`ch10_cli`\ で説明する。

スポットディレクティブ
^^^^^^^^^^^^^^^^^^^^^^

ローカルディレクティブの名前の前に ``_``\ （アンダースコア）を付けると、そのスライドだけに適用され、以降のスライドには引き継がれない。これを\ :term:`スポットディレクティブ`\ と呼ぶ。表紙だけクラスを変える、特定のスライドだけページ番号を消す、といった用途によく使う。

サンプルで確かめる
------------------

ここまでの規則を、サンプル ``directives.md`` で確かめる。

.. literalinclude:: ../examples/03_directives/directives.md
   :language: markdown
   :linenos:
   :caption: examples/03_directives/directives.md

変換したスライドを次に埋め込む。ページを送りながら、背景色やページ番号の変化を確認してほしい。

.. raw:: html

   <div class="slide-frame"><iframe src="examples/03_directives/directives.html" title="directives.md を HTML に変換したスライド" loading="lazy"></iframe></div>

`HTML <examples/03_directives/directives.html>`__ と `PDF <examples/03_directives/directives.pdf>`__ でも確認できる。各行の働きは次のとおりである。

* 2〜8 行目：フロントマターでテーマ・言語（グローバル）と、ページ番号・ヘッダ・フッタ（ローカル）を指定している。ローカルディレクティブなので、最初のスライドから適用される。
* 10〜13 行目：表紙だけ、ページ番号・ヘッダ・フッタを消し、``invert`` クラスで配色を反転している。すべてスポットディレクティブなので、2 枚目以降には影響しない。
* 29 行目：3 枚目のスライドで ``backgroundColor`` を指定している。ローカルディレクティブなので、3 枚目以降のすべてのスライドの背景が水色になる（:numref:`fig-directives-inherit`）。
* 43〜44 行目：スポットディレクティブで、このスライドだけ背景色と文字色を変えている（:numref:`fig-directives-spot`）。次のスライドでは水色の背景に戻る。
* 58 行目：``hold`` で、このスライドのページ番号を進めない（後述）。

.. _fig-directives-inherit:

.. figure:: /_generated/slides/03_directives/directives.004.png
   :width: 480px
   :class: slide-image
   :alt: 水色の背景のスライド。前のスライドで指定した背景色が引き継がれている。

   引き継がれた背景色（directives.md の 4 枚目）

.. _fig-directives-spot:

.. figure:: /_generated/slides/03_directives/directives.005.png
   :width: 480px
   :class: slide-image
   :alt: 薄い黄色の背景に茶色の文字のスライド。

   スポットディレクティブで変えた背景色と文字色（directives.md の 5 枚目）

ページ番号の制御
----------------

``paginate`` に指定できる値の意味を表にまとめる。

.. list-table:: paginate の値
   :header-rows: 1
   :widths: 20 25 55

   * - 値
     - ページ番号の表示
     - ページ番号を進めるか
   * - ``true``
     - 表示する
     - 進める
   * - ``false``
     - 表示しない
     - 進める
   * - ``hold``
     - 表示する
     - 進めない（前のスライドと同じ番号になる）
   * - ``skip``
     - 表示しない
     - 進めない

``directives.md`` では、表紙に ``_paginate: skip`` を指定しているので、表紙は番号に数えられず、2 枚目のスライドが 1 ページ目になる。``false`` を指定した場合は、表紙は表示しないだけで数えられるため、2 枚目は 2 ページ目になる。また、7 枚目は ``_paginate: hold`` なので、6 枚目と同じ「5」が表示される。

ページ番号の見た目（位置や「現在 / 総数」の形式）はテーマの CSS で決まる。変え方は\ :doc:`ch07_style`\ と\ :doc:`ch08_custom_theme`\ で説明する。

headingDivider
--------------

``headingDivider`` を指定すると、``---`` を書かなくても、見出しの前で自動的にスライドが区切られる。値に 2 を指定すると、見出し 1 と見出し 2 の前で区切られる。

.. literalinclude:: ../examples/03_directives/heading_divider.md
   :language: markdown
   :linenos:
   :caption: examples/03_directives/heading_divider.md

この原稿は 3 枚のスライドになる（:numref:`fig-heading-divider`）。見出し 3（18 行目）の前では区切られないので、「第 2 節」と同じスライドに入る。

.. _fig-heading-divider:

.. figure:: /_generated/slides/03_directives/heading_divider.003.png
   :width: 480px
   :class: slide-image
   :alt: 「第 2 節」の見出しと「小見出し」が同じスライドに表示されている。

   見出し 3 は同じスライドに入る（heading_divider.md の 3 枚目）

文書として書いた Markdown をスライドに転用するときに便利である。値には ``[1, 3]`` のように配列も指定でき、その場合は指定した階層の見出しの前だけで区切られる。

スライドの大きさ
----------------

``size`` ディレクティブでスライドの縦横比を選べる。組み込みテーマは ``16:9``\ （1280 × 720 ピクセル、既定）と ``4:3``\ （960 × 720 ピクセル）を用意している。

.. literalinclude:: ../examples/03_directives/size_4x3.md
   :language: markdown
   :linenos:
   :caption: examples/03_directives/size_4x3.md

.. figure:: /_generated/slides/03_directives/size_4x3.001.png
   :width: 360px
   :class: slide-image
   :alt: 縦横比 4:3 のスライド。

   4:3 のスライド

``size`` で選べる大きさはテーマが定義する。独自テーマで大きさを追加する方法は\ :doc:`ch08_custom_theme`\ で説明する。
