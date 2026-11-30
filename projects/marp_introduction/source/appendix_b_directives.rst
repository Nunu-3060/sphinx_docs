付録 B ディレクティブ一覧
=========================

本書で確認した版（Marp CLI 4.5.1、Marp Core 4.4.0、Marpit 3.2.3）で使えるディレクティブの一覧である。書き方と適用範囲の規則は\ :doc:`ch05_directives`\ を参照。

グローバルディレクティブ
------------------------

.. list-table:: グローバルディレクティブ
   :header-rows: 1
   :widths: 20 15 30 35

   * - 名前
     - 提供元
     - 値
     - 内容
   * - ``theme``
     - Marpit
     - テーマの名前
     - 使うテーマ。登録されていない名前は無視され、既定のテーマになる。
   * - ``style``
     - Marpit
     - CSS
     - テーマに追加する CSS。
   * - ``headingDivider``
     - Marpit
     - 1〜6、その配列、``false``
     - 指定した見出しの前で自動的にスライドを区切る。数値なら、その数以下の階層の見出しが対象。
   * - ``lang``
     - Marpit
     - 言語タグ（``ja`` など）
     - 各スライドの ``lang`` 属性。
   * - ``size``
     - Marp Core
     - テーマが定義する名前（組み込みテーマでは ``16:9``、``4:3``）
     - スライドの大きさ。
   * - ``math``
     - Marp Core
     - ``mathjax``、``katex``
     - 数式のライブラリ。既定は ``mathjax``。
   * - ``title``
     - Marp CLI
     - 文字列
     - 題名。HTML の ``<title>``、PDF の文書のプロパティに使う。
   * - ``description``
     - Marp CLI
     - 文字列
     - 説明。
   * - ``author``
     - Marp CLI
     - 文字列
     - 作者。
   * - ``keywords``
     - Marp CLI
     - 文字列（コンマ区切り）または配列
     - キーワード。
   * - ``url``
     - Marp CLI
     - URL
     - 正式な URL（``<link rel="canonical">``）。
   * - ``image``
     - Marp CLI
     - URL
     - Open Graph の画像（SNS で共有したときに表示される画像）。

ローカルディレクティブ
----------------------

名前の前に ``_`` を付けると、そのスライドだけに適用されるスポットディレクティブになる。

.. list-table:: ローカルディレクティブ
   :header-rows: 1
   :widths: 22 15 28 35

   * - 名前
     - 提供元
     - 値
     - 内容
   * - ``paginate``
     - Marpit
     - ``true``、``false``、``hold``、``skip``
     - ページ番号の表示と、番号を進めるかどうか（:doc:`ch05_directives`\ の表を参照）。
   * - ``header``
     - Marpit
     - 文字列（Markdown を書ける）
     - スライドの上部に表示する内容。
   * - ``footer``
     - Marpit
     - 文字列（Markdown を書ける）
     - スライドの下部に表示する内容。
   * - ``class``
     - Marpit
     - クラス名（空白区切り）
     - ``section`` 要素に付けるクラス。
   * - ``backgroundColor``
     - Marpit
     - CSS の色
     - 背景色。
   * - ``backgroundImage``
     - Marpit
     - CSS の ``background-image`` の値
     - 背景画像やグラデーション。
   * - ``backgroundPosition``
     - Marpit
     - CSS の ``background-position`` の値
     - 背景画像の位置（既定は ``center``）。
   * - ``backgroundRepeat``
     - Marpit
     - CSS の ``background-repeat`` の値
     - 背景画像の繰り返し（既定は ``no-repeat``）。
   * - ``backgroundSize``
     - Marpit
     - CSS の ``background-size`` の値
     - 背景画像の大きさ（既定は ``cover``）。
   * - ``color``
     - Marpit
     - CSS の色
     - 文字の色。
   * - ``transition``
     - Marp CLI
     - 効果の名前（と時間）
     - HTML 出力で、このスライドから次のスライドへ切り替えるときの効果。

画像の記法のキーワード
----------------------

ディレクティブではないが、スライドの設定に関わる画像の記法のキーワードもまとめておく（:doc:`ch06_images`）。

.. list-table:: 画像の記法のキーワード
   :header-rows: 1
   :widths: 35 65

   * - キーワード
     - 内容
   * - ``width:値``、``w:値``
     - 画像の幅。単位を省略するとピクセル。
   * - ``height:値``、``h:値``
     - 画像の高さ。
   * - ``blur``、``brightness``、``contrast``、``drop-shadow``、``grayscale``、``hue-rotate``、``invert``、``opacity``、``saturate``、``sepia``
     - CSS フィルタ。``blur:4px`` のように値を付けられる。
   * - ``bg``
     - 背景画像にする。
   * - ``cover``、``contain``、``fit``、``auto``、``50%`` など
     - 背景画像の大きさ（``bg`` と組み合わせる）。
   * - ``left``、``right``、``left:30%`` など
     - 分割背景（``bg`` と組み合わせる）。
   * - ``vertical``
     - 複数の背景画像を縦に並べる（最初の ``bg`` 画像に付ける）。
