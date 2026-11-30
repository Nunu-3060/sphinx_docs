独自テーマの作成
================

``style`` ディレクティブや ``<style>`` による調整は、1 つの原稿の中でしか使えない。複数のスライドで同じ見た目を使いたい場合は、独自のテーマ CSS を作る。テーマは普通の CSS ファイルで、先頭のコメントにテーマの名前を書くだけで Marp のテーマになる。

テーマ CSS の基本
-----------------

最小のテーマを示す。

.. literalinclude:: ../examples/06_theme/themes/minimal.css
   :language: css
   :linenos:
   :caption: examples/06_theme/themes/minimal.css

1 行目のコメント ``/* @theme minimal */`` がテーマの名前を宣言している。原稿では ``theme: minimal`` と書いてこのテーマを選ぶ。``@theme`` が無い CSS はテーマとして登録されない。

4〜13 行目の ``section`` がスライド 1 枚の見た目である。``width`` と ``height`` で指定した値がスライドの大きさになる。

このテーマを使った原稿と変換結果を示す。

.. literalinclude:: ../examples/06_theme/minimal.md
   :language: markdown
   :linenos:
   :caption: examples/06_theme/minimal.md

.. figure:: /_generated/slides/06_theme/minimal.002.png
   :width: 480px
   :class: slide-image
   :alt: 白地に青い見出しと黒い箇条書きのスライド。余白は狭く、装飾は無い。

   最小のテーマ（minimal.md の 2 枚目）

テーマを読み込ませる方法は後の節で説明する。ここでは、次のように ``--theme-set`` でテーマのディレクトリを指定して変換する。

.. code-block:: text
   :linenos:
   :caption: 独自テーマを使った変換

   marp minimal.md --theme-set themes

``--theme-set`` は複数の値を取るオプションなので、入力ファイルより後に書く。前に書くと、入力ファイルもテーマとして解釈されてしまう。

最小のテーマでは、書いていない要素（箇条書きの記号、コードブロック、表など）はブラウザの既定の見た目になる。すべての要素を一から作るのは手間がかかるので、実際には組み込みテーマを土台にすることが多い。

既存のテーマを継承する
----------------------

``@import`` で既存のテーマを読み込むと、その上に差分だけを書ける。``default`` テーマを継承したテーマを示す。

.. literalinclude:: ../examples/06_theme/themes/my-theme.css
   :language: css
   :linenos:
   :caption: examples/06_theme/themes/my-theme.css

各部分の働きは次のとおりである。

* 1〜6 行目：テーマのメタデータ。``@theme`` のほかに、``@auto-scaling`` と ``@size`` を書いている（後述）。
* 9 行目：``default`` テーマを読み込む。組み込みテーマや、同時に読み込んだ独自テーマの名前を書ける。
* 11〜17 行目：色を CSS 変数（カスタムプロパティ）にまとめている。色を変えたくなったら、ここだけを直せばよい。``default`` テーマはスライドの内容を上下中央に配置するので、``justify-content`` で上寄せに変えている。
* 30〜33 行目：ページ番号を「現在 / 総数」の形式にしている。
* 40〜64 行目：表紙用の ``title`` クラスと、章扉用の ``chapter`` クラスを定義している。原稿ではスポットディレクティブ ``<!-- _class: title -->`` で使う。

このテーマを使った原稿を示す。

.. literalinclude:: ../examples/06_theme/my_theme.md
   :language: markdown
   :linenos:
   :caption: examples/06_theme/my_theme.md

.. raw:: html

   <div class="slide-frame"><iframe src="examples/06_theme/my_theme.html" title="my_theme.md を HTML に変換したスライド" loading="lazy"></iframe></div>

`HTML <examples/06_theme/my_theme.html>`__ と `PDF <examples/06_theme/my_theme.pdf>`__ でも確認できる。

.. figure:: /_generated/slides/06_theme/my_theme.001.png
   :width: 480px
   :class: slide-image
   :alt: 濃い青の背景に白い見出しと橙色の下線がある表紙。

   title クラスの表紙（1 枚目）

.. figure:: /_generated/slides/06_theme/my_theme.002.png
   :width: 480px
   :class: slide-image
   :alt: 見出しの左に橙色の線があるスライド。右下に「1 / 3」、左下にフッタが表示されている。

   本文のスライド（2 枚目）

.. figure:: /_generated/slides/06_theme/my_theme.003.png
   :width: 480px
   :class: slide-image
   :alt: 左端に橙色の帯がある章扉のスライド。

   chapter クラスの章扉（3 枚目）

テーマのメタデータ
------------------

テーマ CSS の先頭のコメントには、``@`` で始まるメタデータを書ける。

.. list-table:: テーマのメタデータ
   :header-rows: 1
   :widths: 25 15 60

   * - メタデータ
     - 提供元
     - 内容
   * - ``@theme 名前``
     - Marpit
     - テーマの名前（必須）。
   * - ``@size 名前 幅 高さ``
     - Marp Core
     - ``size`` ディレクティブで選べる大きさを定義する。複数書ける。``size`` を指定しない原稿では、``section`` の ``width`` と ``height`` の大きさになる。
   * - ``@auto-scaling 値``
     - Marp Core
     - 自動で拡大・縮小する機能を有効にする。``true`` ですべて有効になる。``fittingHeader``、``math``、``code`` をコンマで区切って、個別に有効にすることもできる。

``@auto-scaling`` を書かないと、:doc:`ch09_extensions`\ で説明する見出しの自動拡大（``<!-- fit -->``）やコードブロックの自動縮小が、そのテーマでは働かない。

``@auto-scaling`` と ``@size`` は ``@import`` したテーマから引き継がれるので、組み込みテーマを継承する ``my-theme.css`` では 3〜5 行目を省略しても動作は変わらない。ただし、テーマの機能と使える大きさが一目で分かるよう、明示しておくのがよい。

Marp がテーマに施す処理
-----------------------

テーマ CSS は、そのままページに読み込まれるのではなく、Marpit によって次のように加工される。

* セレクタがスライドの中だけに効くように書き換えられる（:doc:`ch07_style`\ で述べた ``<style>`` と同じ）。
* ``section`` の ``width`` と ``height`` からスライドの大きさが決まる。
* ページ番号の ``section::after`` の ``content`` は、``attr(data-marpit-pagination)`` を含む場合だけ有効になる。それ以外の値を書いても無視される。
* ``header`` と ``footer`` は、``section`` の中で絶対位置に配置される（組み込みテーマの場合）。位置を変えたい場合は ``top``・``bottom``・``left`` などを上書きする。

テーマを読み込ませる方法
------------------------

作ったテーマを使うには、変換するツールにテーマの場所を教える。

.. list-table:: テーマの読み込み方
   :header-rows: 1
   :widths: 30 70

   * - ツール
     - 方法
   * - marp-cli
     - ``--theme-set`` にテーマ CSS のファイルかディレクトリを指定する。設定ファイルでは ``themeSet`` に書く（:doc:`ch10_cli`）。
   * - marp-cli（強制）
     - ``--theme`` にテーマの名前か CSS ファイルを指定すると、原稿の ``theme`` ディレクティブより優先して、そのテーマで変換する。
   * - Marp for VS Code
     - 設定 ``markdown.marp.themes`` に、テーマ CSS のパス（ワークスペースからの相対パス）か URL を配列で書く。

VS Code の設定は、ワークスペースの ``.vscode/settings.json`` に書くと、リポジトリと一緒に共有できる。

.. code-block:: json
   :linenos:
   :caption: .vscode/settings.json の例

   {
     "markdown.marp.themes": [
       "./themes/my-theme.css"
     ]
   }

テーマを配布する
----------------

社内や組織で同じテーマを使う場合は、テーマ CSS と、それを使ったひな形の原稿と設定ファイルを 1 つのディレクトリにまとめて配布するとよい。サンプルの ``examples/template`` がその例である。

.. code-block:: text
   :linenos:
   :caption: examples/template の構成

   template/
     marp.config.mjs        marp-cli の設定ファイル（themeSet を指定）
     themes/template.css    テーマ（my-theme.css に 2 段組みとまとめのクラスを加えたもの）
     slides/template.md     ひな形の原稿（表紙、目次、章扉、本文、2 段組み、まとめ）

``template`` ディレクトリで ``marp --input-dir slides --output dist`` を実行すると、``slides`` のすべての原稿が ``dist`` に変換される。ひな形の変換結果は `HTML <examples/template/slides/template.html>`__ と `PDF <examples/template/slides/template.pdf>`__ で確認できる。

.. figure:: /_generated/slides/template/slides/template.005.png
   :width: 480px
   :class: slide-image
   :alt: 「従来の方法」と「提案する方法」が左右に並んだ 2 段組みのスライド。

   ひな形の 2 段組みのスライド（template.md の 5 枚目）

テーマで定義したクラスの一覧と使い方を、ひな形の原稿の中に書いておくと、利用者がテーマの CSS を読まずに済む。
