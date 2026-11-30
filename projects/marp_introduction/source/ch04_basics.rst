基本の書き方
============

この章では、Marp の原稿の基本的な書き方を説明する。サンプル ``basics.md`` の全体を示し、要素ごとに見ていく。

.. literalinclude:: ../examples/02_basics/basics.md
   :language: markdown
   :linenos:
   :caption: examples/02_basics/basics.md

変換結果は `HTML <examples/02_basics/basics.html>`__ と `PDF <examples/02_basics/basics.pdf>`__ で確認できる。

フロントマター
--------------

:doc:`ch03_setup`\ で触れた\ :term:`フロントマター`\ には、``marp: true`` のほかに、テーマやページ番号などの設定（ディレクティブ）を書ける。ディレクティブは\ :doc:`ch05_directives`\ で詳しく説明する。

Marp の YAML の解釈は少し緩く、``header: 第 1 章: 概要`` のように値にコロンを含む文字列も、引用符で囲まずに書ける。ただし、引用符で囲んでおくほうが誤解が無い。

スライドの区切り
----------------

スライドは、``---`` だけの行で区切る。Markdown では本来「水平線」を表す記法で、``***`` や ``___`` でも同じように区切れる。

区切りの ``---`` の前には、必ず空行を入れる。段落の直後に ``---`` を書くと、Markdown の規則によって直前の行が見出し 2 として解釈されてしまう（\ :term:`Setext 形式の見出し`\ ）。

.. code-block:: markdown
   :linenos:
   :caption: 区切りの前に空行が無い誤った例

   ここまでが 1 枚目の本文である。
   ---

   ## 2 枚目

この例では 1 行目と 2 行目が「ここまでが 1 枚目の本文である。」という見出し 2 になり、スライドは区切られない。見出しを境にスライドを区切りたい場合は、:doc:`ch05_directives`\ の ``headingDivider`` を使う方法もある。

段落と改行
----------

段落、強調、リンク、インラインコードは普通の Markdown と同じである。:numref:`fig-basics-paragraph` に表示を示す。

.. _fig-basics-paragraph:

.. figure:: /_generated/slides/02_basics/basics.002.png
   :width: 480px
   :class: slide-image
   :alt: 段落と改行のスライド。原稿の改行がそのまま改行として表示されている。

   段落と改行（basics.md の 2 枚目）

注意が必要なのは改行の扱いである。CommonMark では、段落の途中の改行は空白として扱われ、表示上は 1 行につながる。Marp Core は ``breaks`` という設定を有効にしているため、原稿の改行がそのまま改行（``<br>``）になる。スライドでは行の区切りを書き手が決めたいことが多いので、この既定値は理にかなっている。

また、Marp Core では ``linkify`` も有効なので、``https://marp.app/`` のような URL を書くだけでリンクになる。

リスト・表・コードブロック
--------------------------

箇条書き、番号付きリスト、表、コードブロックも普通の Markdown と同じ記法で書ける（:numref:`fig-basics-list`、:numref:`fig-basics-code`）。

.. _fig-basics-list:

.. figure:: /_generated/slides/02_basics/basics.003.png
   :width: 480px
   :class: slide-image
   :alt: リストのスライド。入れ子の箇条書きと番号付きリストが表示されている。

   リスト（basics.md の 3 枚目）

.. _fig-basics-code:

.. figure:: /_generated/slides/02_basics/basics.005.png
   :width: 480px
   :class: slide-image
   :alt: コードブロックのスライド。Python のコードが色分けされて表示されている。

   コードブロック（basics.md の 5 枚目）

コードブロックに言語名（``python`` など）を書くと、highlight.js によって色分けされる。

1 枚のスライドに収まらない量を書くと、はみ出した部分は表示されない。Marp はページを自動で分けないので、内容を減らすかスライドを分ける。長いコードブロックについては、文字を自動で縮小する機能がある（:doc:`ch09_extensions`）。

発表者ノート
------------

HTML コメント ``<!-- ... -->`` のうち、ディレクティブでないものは\ :term:`発表者ノート`\ になる。発表者ノートはスライドには表示されず、次の場所で使われる。

* HTML 出力の発表者ビュー（:doc:`ch10_cli`）
* PDF の注釈（``--pdf-notes`` を指定した場合）
* PPTX のノート
* ``--notes`` で出力するテキストファイル

``basics.md`` では 9 行目と 63〜66 行目が発表者ノートである。``marp basics.md --notes`` を実行すると、`basics.txt <examples/02_basics/basics.txt>`__ のように、スライドごとのノートを ``---`` で区切ったテキストが出力される。

HTML の扱い
-----------

Markdown の中には HTML を書ける。ただし、Marp Core は安全のため、既定では許可リストに載った HTML 要素だけを通し、それ以外の要素は文字として表示する。

許可されている主な要素は次のとおりである。

* 文字の装飾：``<b>``、``<i>``、``<u>``、``<s>``、``<mark>``、``<small>``、``<sub>``、``<sup>``、``<kbd>``、``<ruby>`` など
* 構造：``<div>``、``<span>``、``<p>``、``<br>``、``<section>``、``<article>``、``<details>``、``<summary>`` など
* 表やリスト：``<table>``、``<tr>``、``<td>``、``<ul>``、``<ol>``、``<li>``、``<dl>`` など
* メディア：``<img>``、``<picture>``、``<video>``、``<audio>`` など

許可された要素でも、使える属性は限られる。多くの要素で使えるのは ``class`` と ``dir`` で、``style`` 属性は使えない。また、``<script>`` や ``<iframe>`` は許可されていない。

すべての HTML を有効にするには、marp-cli では ``--html`` オプションを、設定ファイルでは ``html: true`` を指定する。HTML を有効にした原稿を変換すると、その原稿に書かれたスクリプトも実行される。自分で書いた、信頼できる原稿に限って有効にする。

.. figure:: /_generated/slides/02_basics/basics.006.png
   :width: 480px
   :class: slide-image
   :alt: 引用と HTML のスライド。kbd 要素と mark 要素が装飾されて表示されている。

   許可された HTML 要素の表示（basics.md の 6 枚目）

``<div>`` に ``class`` を付けて CSS で配置を整える方法は、:doc:`ch07_style`\ の 2 段組みの例で使う。
