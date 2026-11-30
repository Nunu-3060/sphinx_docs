付録 A サンプル一覧
===================

本書で使ったサンプルの一覧である。一式は `examples.zip <examples.zip>`__ からダウンロードできる。zip には、ビルド時に生成した画像素材（``04_images/img/*.png`` と ``07_extensions/flow.png``）も含めてある。

各ファイルの名前のリンクから原稿を開ける。ブラウザによっては、拡張子が ``.md`` や ``.mjs`` のファイルは表示されずにダウンロードされる。

スライドの原稿
--------------

表の「変換結果」は、本書のビルドで marp-cli によって変換したものである。

.. list-table:: スライドの原稿
   :header-rows: 1
   :widths: 30 34 18 18

   * - ファイル
     - 内容
     - 説明している章
     - 変換結果
   * - `01_first/first.md <examples/01_first/first.md>`__
     - 最初のスライド（3 枚）
     - :doc:`ch03_setup`
     - `HTML <examples/01_first/first.html>`__ / `PDF <examples/01_first/first.pdf>`__
   * - `02_basics/basics.md <examples/02_basics/basics.md>`__
     - Markdown の要素と発表者ノート
     - :doc:`ch04_basics`
     - `HTML <examples/02_basics/basics.html>`__ / `PDF <examples/02_basics/basics.pdf>`__
   * - `03_directives/directives.md <examples/03_directives/directives.md>`__
     - グローバル・ローカル・スポットディレクティブ
     - :doc:`ch05_directives`
     - `HTML <examples/03_directives/directives.html>`__ / `PDF <examples/03_directives/directives.pdf>`__
   * - `03_directives/heading_divider.md <examples/03_directives/heading_divider.md>`__
     - headingDivider による自動の区切り
     - :doc:`ch05_directives`
     - `HTML <examples/03_directives/heading_divider.html>`__ / `PDF <examples/03_directives/heading_divider.pdf>`__
   * - `03_directives/size_4x3.md <examples/03_directives/size_4x3.md>`__
     - 4:3 のスライド
     - :doc:`ch05_directives`
     - `HTML <examples/03_directives/size_4x3.html>`__ / `PDF <examples/03_directives/size_4x3.pdf>`__
   * - `04_images/images.md <examples/04_images/images.md>`__
     - 画像の大きさ・フィルタ・背景・分割背景
     - :doc:`ch06_images`
     - `HTML <examples/04_images/images.html>`__ / `PDF <examples/04_images/images.pdf>`__
   * - `05_style/builtin_gaia.md <examples/05_style/builtin_gaia.md>`__
     - gaia テーマとクラス
     - :doc:`ch07_style`
     - `HTML <examples/05_style/builtin_gaia.html>`__ / `PDF <examples/05_style/builtin_gaia.pdf>`__
   * - `05_style/builtin_uncover.md <examples/05_style/builtin_uncover.md>`__
     - uncover テーマ
     - :doc:`ch07_style`
     - `HTML <examples/05_style/builtin_uncover.html>`__ / `PDF <examples/05_style/builtin_uncover.pdf>`__
   * - `05_style/style.md <examples/05_style/style.md>`__
     - ``style`` ディレクティブ、``<style>``、``<style scoped>``、2 段組み
     - :doc:`ch07_style`
     - `HTML <examples/05_style/style.html>`__ / `PDF <examples/05_style/style.pdf>`__
   * - `06_theme/minimal.md <examples/06_theme/minimal.md>`__
     - 最小の独自テーマを使う原稿
     - :doc:`ch08_custom_theme`
     - `HTML <examples/06_theme/minimal.html>`__ / `PDF <examples/06_theme/minimal.pdf>`__
   * - `06_theme/my_theme.md <examples/06_theme/my_theme.md>`__
     - default を継承した独自テーマを使う原稿
     - :doc:`ch08_custom_theme`
     - `HTML <examples/06_theme/my_theme.html>`__ / `PDF <examples/06_theme/my_theme.pdf>`__
   * - `07_extensions/extensions.md <examples/07_extensions/extensions.md>`__
     - 数式・絵文字・見出しの自動拡大・コードブロックの自動縮小・図
     - :doc:`ch09_extensions`
     - `HTML <examples/07_extensions/extensions.html>`__ / `PDF <examples/07_extensions/extensions.pdf>`__
   * - `07_extensions/katex.md <examples/07_extensions/katex.md>`__
     - KaTeX による数式
     - :doc:`ch09_extensions`
     - `HTML <examples/07_extensions/katex.html>`__ / `PDF <examples/07_extensions/katex.pdf>`__
   * - `08_cli/cli_demo.md <examples/08_cli/cli_demo.md>`__
     - 設定ファイルとページの切り替え効果
     - :doc:`ch10_cli`
     - `HTML <examples/08_cli/cli_demo.html>`__ / `PDF <examples/08_cli/cli_demo.pdf>`__
   * - `10_engine/engine_demo.md <examples/10_engine/engine_demo.md>`__
     - 自作の markdown-it プラグイン
     - :doc:`ch11_practice`
     - `HTML <examples/10_engine/engine_demo.html>`__ / `PDF <examples/10_engine/engine_demo.pdf>`__
   * - `template/slides/template.md <examples/template/slides/template.md>`__
     - 組織向けのひな形
     - :doc:`ch08_custom_theme`
     - `HTML <examples/template/slides/template.html>`__ / `PDF <examples/template/slides/template.pdf>`__

テーマ・設定・その他のファイル
------------------------------

.. list-table:: テーマ・設定・その他のファイル
   :header-rows: 1
   :widths: 34 46 20

   * - ファイル
     - 内容
     - 説明している章
   * - `02_basics/basics.txt <examples/02_basics/basics.txt>`__
     - ``basics.md`` から ``--notes`` で出力した発表者ノート（変換結果）
     - :doc:`ch04_basics`
   * - `06_theme/themes/minimal.css <examples/06_theme/themes/minimal.css>`__
     - 最小のテーマ
     - :doc:`ch08_custom_theme`
   * - `06_theme/themes/my-theme.css <examples/06_theme/themes/my-theme.css>`__
     - default を継承したテーマ
     - :doc:`ch08_custom_theme`
   * - `07_extensions/flow.dot <examples/07_extensions/flow.dot>`__
     - Graphviz の図の原稿（ビルド時に flow.png を生成する）
     - :doc:`ch09_extensions`
   * - `08_cli/marp.config.mjs <examples/08_cli/marp.config.mjs>`__
     - marp-cli の設定ファイル
     - :doc:`ch10_cli`
   * - `08_cli/themes/my-theme.css <examples/08_cli/themes/my-theme.css>`__
     - 06_theme と同じテーマ（設定ファイルの themeSet で読み込む）
     - :doc:`ch10_cli`
   * - `09_ci/marp-pages.yml <examples/09_ci/marp-pages.yml>`__
     - GitHub Actions のワークフローの例
     - :doc:`ch11_practice`
   * - `10_engine/plugins/mark.mjs <examples/10_engine/plugins/mark.mjs>`__
     - ``==text==`` を ``<mark>`` にする markdown-it プラグイン
     - :doc:`ch11_practice`
   * - `10_engine/marp.config.mjs <examples/10_engine/marp.config.mjs>`__
     - プラグインを組み込む設定ファイル
     - :doc:`ch11_practice`
   * - `10_engine/preview.mjs <examples/10_engine/preview.mjs>`__
     - markdown-it だけでプラグインを確かめるスクリプト（要 npm install）
     - :doc:`ch11_practice`
   * - `10_engine/package.json <examples/10_engine/package.json>`__
     - preview.mjs 用の依存関係
     - :doc:`ch11_practice`
   * - `template/marp.config.mjs <examples/template/marp.config.mjs>`__
     - ひな形の設定ファイル
     - :doc:`ch08_custom_theme`
   * - `template/themes/template.css <examples/template/themes/template.css>`__
     - ひな形のテーマ
     - :doc:`ch08_custom_theme`

変換の方法
----------

各ディレクトリで、本文で示したコマンドを実行する。本書のビルドでは、次の規則で変換している。

* 設定ファイル（``marp.config.mjs``）があるサンプルは、その設定ファイルを読み込んで変換する。
* ``06_theme`` のサンプルは ``--theme-set themes`` を付けて変換する。
* PDF と画像への変換では、ローカルの画像をデータ URI として埋め込んだ一時ファイルを変換する（:doc:`ch06_images`）。
