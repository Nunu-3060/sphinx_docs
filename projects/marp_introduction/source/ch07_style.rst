テーマとスタイル
================

Marp のスライドの見た目は、テーマと呼ばれる CSS で決まる。この章では、Marp Core の組み込みテーマの使い方と、原稿の中で CSS を追加して見た目を調整する方法を説明する。

組み込みテーマ
--------------

Marp Core には ``default``・``gaia``・``uncover`` の 3 つのテーマが組み込まれている。``theme`` ディレクティブで選び、省略した場合は ``default`` になる。

.. list-table:: 組み込みテーマ
   :header-rows: 1
   :widths: 18 52 30

   * - テーマ
     - 特徴
     - 用意されているクラス
   * - ``default``
     - GitHub の Markdown の表示に近い、白地の簡素なテーマ。本文は左揃えで、スライドの上下中央に配置される。
     - ``invert``
   * - ``gaia``
     - クリーム色の背景に濃い青灰色の文字を使う、落ち着いた配色のテーマ。本文は上に寄せて配置される。
     - ``invert``、``lead``、``gaia``
   * - ``uncover``
     - 見出しも本文も中央に揃える、余白の多いテーマ。
     - ``invert``

クラスは ``class`` ディレクティブで指定する。``invert`` は 3 つのテーマすべてにあり、配色を明暗反転する。``gaia`` テーマの ``lead`` は内容を上下左右の中央に寄せるクラスで、表紙や章扉に向く。``gaia`` クラスは別の配色（青い背景）に切り替える。

``gaia`` テーマのサンプルを示す。

.. literalinclude:: ../examples/05_style/builtin_gaia.md
   :language: markdown
   :linenos:
   :caption: examples/05_style/builtin_gaia.md

.. figure:: /_generated/slides/05_style/builtin_gaia.001.png
   :width: 480px
   :class: slide-image
   :alt: クリーム色の背景の中央に「gaia テーマ」という見出しがある表紙。

   gaia テーマの lead クラス（1 枚目）

.. figure:: /_generated/slides/05_style/builtin_gaia.002.png
   :width: 480px
   :class: slide-image
   :alt: クリーム色の背景に、見出しと箇条書きが上に寄せて配置されている。

   gaia テーマの本文のスライド（2 枚目）

.. figure:: /_generated/slides/05_style/builtin_gaia.004.png
   :width: 480px
   :class: slide-image
   :alt: 青い背景に白い文字のスライド。

   gaia クラス（4 枚目）

``uncover`` テーマの例は `uncover の HTML <examples/05_style/builtin_uncover.html>`__ で確認できる（:numref:`fig-uncover`）。

.. _fig-uncover:

.. figure:: /_generated/slides/05_style/builtin_uncover.002.png
   :width: 480px
   :class: slide-image
   :alt: 見出しと箇条書きが中央に揃えて配置されたスライド。

   uncover テーマの本文のスライド

組み込みテーマには、それぞれ ``16:9`` と ``4:3`` の大きさが定義されている（:doc:`ch05_directives`\ の ``size``）。

原稿の中で CSS を追加する
-------------------------

テーマの一部だけを変えたい場合は、原稿の中に CSS を書く。方法は 3 つある。

.. list-table:: 原稿の中で CSS を書く方法
   :header-rows: 1
   :widths: 30 70

   * - 方法
     - 適用範囲
   * - ``style`` ディレクティブ
     - スライド全体。フロントマターに書くことが多い。
   * - ``<style>`` 要素
     - スライド全体（どのスライドに書いても、すべてのスライドに効く）。
   * - ``<style scoped>`` 要素
     - 書いたスライドだけ。

``<style>`` 要素は、:doc:`ch04_basics`\ で述べた HTML の許可リストとは別の仕組みで処理されるので、``--html`` を指定しなくても使える。

サンプル ``style.md`` で 3 つの方法を確かめる。

.. literalinclude:: ../examples/05_style/style.md
   :language: markdown
   :linenos:
   :caption: examples/05_style/style.md

.. raw:: html

   <div class="slide-frame"><iframe src="examples/05_style/style.html" title="style.md を HTML に変換したスライド" loading="lazy"></iframe></div>

`HTML <examples/05_style/style.html>`__ と `PDF <examples/05_style/style.pdf>`__ でも確認できる。

* 5〜11 行目：``style`` ディレクティブで、全スライドのフォントとページ番号の形式を変えている。YAML の ``|`` を使うと、複数行の CSS をそのまま書ける。
* 20〜25 行目：2 枚目に書いた ``<style>`` だが、すべてのスライドの見出し 2 に効く。
* 33〜41 行目：``<style scoped>`` なので、3 枚目のスライドにだけ効く（:numref:`fig-style-scoped`）。4 枚目は 20〜25 行目の指定に戻る。

.. _fig-style-scoped:

.. figure:: /_generated/slides/05_style/style.003.png
   :width: 480px
   :class: slide-image
   :alt: 薄い橙色の背景に、橙色の見出しのスライド。右下に「3 / 5」と表示されている。

   <style scoped> で変えたスライド（3 枚目）

CSS のセレクタは、スライドの中の要素だけに効くように Marp が自動で書き換える。``h2`` と書けばスライド内の見出し 2 だけが対象になり、スライドの外のページ全体には影響しない。

スライドの DOM 構造
-------------------

CSS を書くには、スライドがどのような HTML になるかを知っておく必要がある。Marp Core が出力するスライドは、1 枚ごとに次の構造になる。

.. code-block:: html
   :linenos:
   :caption: 1 枚のスライドの HTML（簡略化したもの）

   <svg data-marpit-svg="" viewBox="0 0 1280 720">
     <foreignObject width="1280" height="720">
       <section id="2" data-paginate="true" data-marpit-pagination="1"
                data-marpit-pagination-total="5" lang="ja" class="invert">
         <header>Marp 入門</header>
         <h2>見出し</h2>
         <p>本文</p>
         <footer>第 5 章 ディレクティブ</footer>
       </section>
     </foreignObject>
   </svg>

* ``section`` 要素が 1 枚のスライドに対応する。テーマの CSS では、``section`` セレクタでスライド全体の大きさ・余白・背景・文字を指定する。
* ``class`` ディレクティブの値は ``section`` 要素のクラスになる。``section.lead`` のようなセレクタで、クラスごとに見た目を変えられる。
* ``header``・``footer`` ディレクティブの値は、``section`` の最初と最後に ``header``・``footer`` 要素として挿入される。
* ページ番号は ``section::after`` 疑似要素で表示される。``data-marpit-pagination`` 属性に現在のページ番号が、``data-marpit-pagination-total`` 属性に総ページ数が入るので、CSS の ``attr()`` で表示できる（``style.md`` の 10 行目）。
* 外側の ``svg`` と ``foreignObject`` は、スライドを画面の大きさに合わせて拡大・縮小するための仕組み（インライン SVG）である。

ディレクティブで指定した値は、``data-*`` 属性としても ``section`` に付く。たとえば ``paginate: true`` は ``data-paginate="true"`` になるので、属性セレクタでも見た目を切り替えられる。

段組み
------

Markdown だけでは段組みを作れないが、許可リストにある ``<div>`` と ``class`` 属性を使えば、CSS Grid で段組みにできる。``style.md`` の 55〜81 行目がその例である（:numref:`fig-style-columns`）。

.. _fig-style-columns:

.. figure:: /_generated/slides/05_style/style.005.png
   :width: 480px
   :class: slide-image
   :alt: 見出しの下に「左の段」と「右の段」が左右に並んだスライド。

   CSS Grid による 2 段組み（5 枚目）

``<div>`` の開始タグの直後と終了タグの直前に空行を入れることが重要である。空行が無いと、``<div>`` の中身は HTML の一部とみなされ、Markdown として解釈されない。

段組みを何度も使う場合は、``.columns`` の定義を ``style`` ディレクティブや独自テーマに移すと、スライドごとに書かなくて済む。

フォントの指定
--------------

フォントは ``section`` の ``font-family`` で指定する。組み込みテーマは主に欧文のフォントを指定しているので、日本語の文字は OS の既定のフォントで表示される。見た目をそろえたい場合は、``style.md`` の 6〜8 行目のように日本語のフォントを明示する。

PDF や画像に変換する場合は、変換に使うコンピュータに入っているフォントで描画される。別のコンピュータで変換すると見た目が変わることがあるので、チームで変換する場合や CI で変換する場合は、使うフォントを決めて全員の環境にそろえる。Web フォントを CSS の ``@import`` で読み込む方法もあるが、変換時にネットワークへの接続が必要になる。
