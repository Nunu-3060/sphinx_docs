はじめに
========

本書の目的
----------

本書の目的は、Marp を理解し、日々の発表資料づくりに使いこなせるようになることである。具体的には、次のことができるようになるのを目標とする。

* Marp の構成要素（Marpit・Marp Core・Marp CLI・Marp for VS Code）の役割を説明できる。
* Markdown とディレクティブでスライドを書き、画像や背景を自由に配置できる。
* 組み込みテーマを調整し、必要なら独自のテーマ CSS を作れる。
* marp-cli で HTML・PDF・PPTX・画像に変換し、設定ファイルや CI で変換を自動化できる。
* うまく表示されないときに、原因を切り分けて対処できる。

本書は Marp というツールの使い方に絞って説明する。話の組み立て方や配色の考え方など、プレゼンテーションそのものの技法は扱わない。

対象読者と前提知識
------------------

本書はエンジニアを対象とする。次の知識があることを前提とし、本文では説明を省く。

* Markdown の基本的な書き方（見出し、リスト、コードブロックなど）
* CSS の基本（セレクタ、プロパティ、クラス）
* コマンドラインの基本的な操作

テーマ作成（:doc:`ch08_custom_theme`）では CSS を書くが、必要な事項はその都度説明する。Node.js の知識は無くても読めるが、:doc:`ch11_practice`\ の「エンジンの拡張」の節では JavaScript のコードを読む。

対象バージョンと動作環境
------------------------

Marp は活発に開発されており、版によって既定値や機能が変わる。本書の記述は次の版で確認した。

.. list-table:: 本書で確認したソフトウェアの版
   :header-rows: 1
   :widths: 30 20 50

   * - ソフトウェア
     - 版
     - 備考
   * - Marp CLI（@marp-team/marp-cli）
     - 4.5.1
     - 本書で変換に使ったコマンド
   * - Marp Core（@marp-team/marp-core）
     - 4.4.0
     - Marp CLI に同梱されている版
   * - Marpit（@marp-team/marpit）
     - 3.2.3
     - Marp Core が使っている版
   * - Node.js
     - 26.13.0
     - Marp CLI 4.5.1 は Node.js 18 以上を要求する
   * - ブラウザ
     - Google Chrome
     - PDF・PPTX・画像への変換に使う

これより新しい版では、本書の説明と異なる場合がある。版による違いが分かっている箇所は本文で触れる。

サンプルの使い方
----------------

本書の説明に使うスライドは、すべてサンプルとして用意してある。一式は `examples.zip <examples.zip>`__ からダウンロードできる。個々のファイルの一覧は\ :doc:`appendix_a_examples`\ にまとめた。

本文では、各サンプルについて次の順に示す。

1. Markdown の原稿（行番号付き）
2. marp-cli で変換したスライドの画像
3. HTML で開くリンクと、PDF をダウンロードするリンク

いくつかの章では、HTML に変換したスライドを本文に埋め込んである。埋め込んだスライドはクリックしてから矢印キーでページを送れる。

サンプルの画像素材（:doc:`ch06_images`\ の風景やロゴ、:doc:`ch09_extensions`\ の Graphviz の図）は、本書のビルド時に生成している。``examples.zip`` には生成した画像も含めてある。

本書の構成
----------

.. list-table:: 各章の内容
   :header-rows: 1
   :widths: 30 70

   * - 章
     - 内容
   * - :doc:`ch02_what_is_marp`
     - Marp の考え方と構成要素、他の手段との比較
   * - :doc:`ch03_setup`
     - VS Code 拡張と marp-cli の導入、最初のスライドの変換
   * - :doc:`ch04_basics`
     - スライドの区切り方、Markdown の要素、発表者ノート、HTML の扱い
   * - :doc:`ch05_directives`
     - スライドの設定を書くディレクティブの文法と種類
   * - :doc:`ch06_images`
     - 画像の大きさ・フィルタ、背景画像、分割背景
   * - :doc:`ch07_style`
     - 組み込みテーマ、``<style>`` による調整、スライドの DOM 構造
   * - :doc:`ch08_custom_theme`
     - テーマ CSS の作り方と配布の方法
   * - :doc:`ch09_extensions`
     - 数式、絵文字、見出しの自動拡大、コードブロックの自動縮小、図の入れ方
   * - :doc:`ch10_cli`
     - marp-cli の出力形式、監視モード、設定ファイル、HTML 出力の機能
   * - :doc:`ch11_practice`
     - Git での管理、CI による自動変換、Docker、エンジンの拡張
   * - :doc:`ch12_troubleshooting`
     - よくある問題と対処、Marp の限界、まとめ

初めて Marp を使う場合は、:doc:`ch02_what_is_marp`\ から\ :doc:`ch06_images`\ までを順に読むとよい。そこまでで、組み込みテーマを使ったスライドは一通り作れるようになる。見た目を作り込みたい場合は\ :doc:`ch07_style`\ と\ :doc:`ch08_custom_theme`\ を、変換を自動化したい場合は :doc:`ch10_cli`\ と\ :doc:`ch11_practice`\ を読む。
