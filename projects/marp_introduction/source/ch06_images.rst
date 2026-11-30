画像と背景
==========

Marp は Markdown の画像の記法 ``![代替テキスト](パス)`` を拡張し、代替テキストの位置にキーワードを書くことで、大きさ・フィルタ・背景を指定できるようにしている。この拡張は Marpit が提供する。本章のサンプル ``images.md`` の全体を示す。

.. literalinclude:: ../examples/04_images/images.md
   :language: markdown
   :linenos:
   :caption: examples/04_images/images.md

変換結果は `HTML <examples/04_images/images.html>`__ と `PDF <examples/04_images/images.pdf>`__ で確認できる。

画像の大きさ
------------

``width`` と ``height`` で画像の大きさを指定する。それぞれ ``w`` と ``h`` に省略できる。値に単位を付けない場合はピクセルとして扱われ、``150px`` や ``5em`` のように CSS の単位も書ける。片方だけを指定すると、縦横比を保って拡大・縮小される（:numref:`fig-images-size`）。

.. _fig-images-size:

.. figure:: /_generated/slides/04_images/images.002.png
   :width: 480px
   :class: slide-image
   :alt: 同じロゴ画像が、大・中・小の 3 つの大きさで並んでいる。

   大きさの指定（13 行目）

キーワードは空白で区切って並べる。代替テキストとして説明を書きたい場合は、キーワード以外の語を入れればよい。たとえば ``![会社のロゴ w:200](logo.png)`` では ``w:200`` だけが大きさの指定として取り除かれる。

CSS フィルタ
------------

CSS の ``filter`` に相当するキーワードで、画像の色や見え方を変えられる（:numref:`fig-images-filter`）。値を省略すると既定値が使われる。

.. list-table:: 画像に使えるフィルタ
   :header-rows: 1
   :widths: 35 25 40

   * - キーワード
     - 既定値
     - 効果
   * - ``blur``
     - ``10px``
     - ぼかす
   * - ``brightness``
     - ``1.5``
     - 明るさを変える
   * - ``contrast``
     - ``2``
     - コントラストを変える
   * - ``drop-shadow``
     - ``0 5px 10px rgba(0,0,0,.4)``
     - 影を付ける
   * - ``grayscale``
     - ``1``
     - 白黒にする
   * - ``hue-rotate``
     - ``180deg``
     - 色相を回転する
   * - ``invert``
     - ``1``
     - 色を反転する
   * - ``opacity``
     - ``.5``
     - 透明にする
   * - ``saturate``
     - ``2``
     - 彩度を変える
   * - ``sepia``
     - ``1``
     - セピア調にする

値を指定するときは ``blur:4px`` のようにコロンでつなぐ。``drop-shadow`` の値は ``drop-shadow:0,5px,10px,rgba(0,0,0,.4)`` のようにコンマで区切る。

.. _fig-images-filter:

.. figure:: /_generated/slides/04_images/images.003.png
   :width: 480px
   :class: slide-image
   :alt: ロゴ画像に白黒、セピア、ぼかし、色相の回転を適用した 4 つの画像が並んでいる。

   フィルタの適用（21 行目）

背景画像
--------

キーワード ``bg`` を書くと、画像がスライドの背景になる（:numref:`fig-images-bg`）。背景画像の記法は、スライドの中のどこに書いてもよい。

.. _fig-images-bg:

.. figure:: /_generated/slides/04_images/images.004.png
   :width: 480px
   :class: slide-image
   :alt: 風景の画像を背景にしたスライド。左上に見出しが表示されている。

   背景画像（27 行目）

背景画像の大きさは、次のキーワードで指定する。

.. list-table:: 背景画像の大きさのキーワード
   :header-rows: 1
   :widths: 25 75

   * - キーワード
     - 効果
   * - ``cover``
     - スライド全体を覆うように拡大・縮小する。はみ出した部分は切り取られる（既定）。
   * - ``contain``、``fit``
     - 画像全体がスライドに収まるように拡大・縮小する（``fit`` は ``contain`` の別名）。
   * - ``auto``
     - 画像の元の大きさで表示する。
   * - ``50%`` など
     - スライドの大きさに対する割合で表示する。

背景画像にもフィルタを使える。文字を重ねる場合は、``opacity`` で薄くすると読みやすくなる（:numref:`fig-images-opacity`）。

.. _fig-images-opacity:

.. figure:: /_generated/slides/04_images/images.006.png
   :width: 480px
   :class: slide-image
   :alt: 半透明にした風景の画像の上に、見出しと本文が重なっている。

   背景を薄くして文字を重ねる（39 行目）

複数の背景画像
--------------

``bg`` の画像を複数書くと、横に並べて表示される（:numref:`fig-images-multi`）。最初の画像に ``vertical`` を付けると、縦に並ぶ（:numref:`fig-images-vertical`）。

.. _fig-images-multi:

.. figure:: /_generated/slides/04_images/images.007.png
   :width: 480px
   :class: slide-image
   :alt: 風景の画像と模様の画像が左右に並んでいる。

   複数の背景を横に並べる（47〜48 行目）

.. _fig-images-vertical:

.. figure:: /_generated/slides/04_images/images.008.png
   :width: 480px
   :class: slide-image
   :alt: 風景の画像と模様の画像が上下に並んでいる。

   縦に並べる（52〜53 行目）

分割背景
--------

``bg left`` または ``bg right`` と書くと、スライドの左半分または右半分が背景画像の領域になり、本文は残りの領域に配置される（:numref:`fig-images-split`）。写真と説明を並べるスライドを簡単に作れる。

.. _fig-images-split:

.. figure:: /_generated/slides/04_images/images.009.png
   :width: 480px
   :class: slide-image
   :alt: スライドの左半分に模様の画像、右半分に見出しと本文がある。

   分割背景（57 行目）

``bg right:35%`` のように割合を付けると、背景画像の領域の幅を変えられる（:numref:`fig-images-split-width`）。さらに大きさのキーワードを組み合わせると、領域の中での画像の大きさも指定できる（:numref:`fig-images-split-size`）。

.. _fig-images-split-width:

.. figure:: /_generated/slides/04_images/images.010.png
   :width: 480px
   :class: slide-image
   :alt: スライドの右側 35% に風景の画像があり、左側に見出しと箇条書きがある。

   背景の領域の幅を指定する（65 行目）

.. _fig-images-split-size:

.. figure:: /_generated/slides/04_images/images.011.png
   :width: 480px
   :class: slide-image
   :alt: スライドの右側 40% の領域の中央に、ロゴ画像が小さめに表示されている。

   領域の幅と画像の大きさを指定する（76 行目）

背景のフィルタ、複数の背景、分割背景は、Marp Core が既定で有効にしている\ :term:`インライン SVG` の仕組みを使って実現されている。Marpit を既定の設定（``inlineSVG`` が無効）で使う場合や、インライン SVG を無効にした場合は、これらは使えない。

背景色と文字色
--------------

背景を色で塗る場合は、:doc:`ch05_directives`\ の ``backgroundColor`` を使う。グラデーションにしたい場合は、``backgroundImage`` に CSS のグラデーションを書く。

.. code-block:: markdown
   :linenos:
   :caption: 背景色とグラデーション

   <!-- _backgroundColor: '#1a365d' -->
   <!-- _color: white -->

   ## 暗い背景のスライド

   ---

   <!-- _backgroundImage: 'linear-gradient(to bottom, #ebf8ff, #ffffff)' -->

   ## グラデーションの背景

``#`` で始まる値は YAML ではコメントとみなされるので、引用符で囲む。

古い解説記事には、``![bg](red)`` のように画像の記法で背景色を指定する例があるが、本書で確認した版（Marpit 3.2.3）ではこの記法は解釈されず、``red`` という名前の画像を読み込もうとする。色の指定にはディレクティブを使う。

画像のパス
----------

画像のパスは、URL か、Markdown ファイルからの相対パスで書く。HTML に変換した場合は、HTML ファイルから同じ相対パスで画像を参照するので、HTML を別の場所に出力するときは画像も一緒に配置する必要がある。

PDF・PPTX・画像に変換する場合、marp-cli は安全のため、既定ではローカルのファイルを読み込まない。ローカルの画像を使った原稿を ``--pdf`` で変換すると、次の警告が出て画像が表示されない。

.. code-block:: text
   :linenos:
   :caption: ローカルの画像を使ったときの警告

   [  WARN ] Marp CLI has detected accessing to local files. They are blocked by
             security reason. Instead we recommend using assets uploaded to online.
             (Or you can use --allow-local-files option if you understand the
             security risk)

``--allow-local-files`` を付けるとローカルの画像を読み込めるようになる。これは、変換に使うブラウザが原稿から任意のローカルファイルを読めるようにすることを意味するので、自分で書いた原稿にだけ使う。この場合も「Insecure local file accessing is enabled」という警告が表示される。

本書のサンプルの変換では、警告を出さないために、画像を\ :term:`データ URI`\ （``data:image/png;base64,...``）として原稿に埋め込んだ一時ファイルを作り、それを変換している。データ URI は PNG・JPEG・GIF・WebP のものだけが画像として扱われ、SVG のデータ URI は使えない点に注意する。
