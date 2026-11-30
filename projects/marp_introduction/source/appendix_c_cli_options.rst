付録 C marp-cli オプション一覧
==============================

marp-cli 4.5.1 の主なオプションの一覧である。すべてのオプションは ``marp --help`` で確認できる。設定ファイルでは、オプション名をキャメルケースにした名前で指定する（``--theme-set`` なら ``themeSet``）。

基本のオプション
----------------

.. list-table:: 基本のオプション
   :header-rows: 1
   :widths: 35 65

   * - オプション
     - 内容
   * - ``-v``、``--version``
     - marp-cli と Marp Core の版を表示する。
   * - ``-o``、``--output``
     - 出力先のファイル。``-I`` と一緒に使う場合はディレクトリ。拡張子から出力形式を決める。
   * - ``-I``、``--input-dir``
     - 指定したディレクトリ内のすべての Markdown を変換する。
   * - ``-c``、``--config-file``
     - 設定ファイルを指定する。
   * - ``--no-config-file``
     - 設定ファイルを読み込まない。
   * - ``-P``、``--parallel``
     - 同時に変換するファイルの数（既定値 5）。
   * - ``-w``、``--watch``
     - 監視モード。変更のたびに変換し直す。
   * - ``-s``、``--server``
     - サーバモード。
   * - ``-p``、``--preview``
     - プレビューウィンドウを開く。
   * - ``-d``、``--debug``
     - 詳しいログを表示する。
   * - ``--no-stdin``
     - 標準入力から Markdown を読まない。スクリプトから使う場合に指定する（``--help`` の一覧には表示されない）。

変換のオプション
----------------

.. list-table:: 変換のオプション
   :header-rows: 1
   :widths: 35 65

   * - オプション
     - 内容
   * - ``--pdf``
     - PDF に変換する。
   * - ``--pptx``
     - PPTX に変換する。
   * - ``--pptx-editable``
     - 編集可能な PPTX を作る（実験的な機能。LibreOffice が必要）。
   * - ``--notes``
     - 発表者ノートをテキストファイルに出力する。
   * - ``--image png``、``--image jpeg``
     - 最初のスライドを画像にする。
   * - ``--images png``、``--images jpeg``
     - すべてのスライドを画像にする。
   * - ``--image-scale``
     - 画像の拡大率（既定値 1、PPTX では 2）。
   * - ``--jpeg-quality``
     - JPEG の画質（既定値 85）。
   * - ``--allow-local-files``
     - PDF・PPTX・画像への変換で、ローカルのファイルの読み込みを許可する（安全ではない）。
   * - ``--pdf-notes``
     - 発表者ノートを PDF の注釈として入れる。
   * - ``--pdf-outlines``
     - PDF にしおりを付ける。``--pdf-outlines.pages`` と ``--pdf-outlines.headings`` で、ページと見出しのどちらから作るかを選べる。

テンプレートのオプション
------------------------

.. list-table:: テンプレートのオプション
   :header-rows: 1
   :widths: 35 65

   * - オプション
     - 内容
   * - ``--template``
     - HTML のテンプレート（``bespoke`` または ``bare``、既定は ``bespoke``）。
   * - ``--bespoke.osc``
     - オンスクリーンコントローラを表示する（既定は有効）。
   * - ``--bespoke.progress``
     - 進捗バーを表示する（既定は無効）。
   * - ``--bespoke.transition``
     - ページの切り替え効果を使う（既定は有効）。

ブラウザのオプション
--------------------

.. list-table:: ブラウザのオプション
   :header-rows: 1
   :widths: 35 65

   * - オプション
     - 内容
   * - ``--browser``
     - 変換に使うブラウザ（``auto``、``chrome``、``edge``、``firefox``）。
   * - ``--browser-path``
     - ブラウザの実行ファイルの場所。
   * - ``--browser-protocol``
     - ブラウザとの通信方式（``cdp``、``webdriver-bidi``）。
   * - ``--browser-timeout``
     - ブラウザの操作ごとの制限時間（秒、既定値 30、0 で無制限）。

メタデータのオプション
----------------------

``--title``、``--description``、``--author``、``--keywords``、``--url``、``--og-image`` で、出力に埋め込むメタデータを指定する。原稿の同名のディレクティブ（``--og-image`` は ``image``）と同じ働きをする。

Marp・Marpit のオプション
-------------------------

.. list-table:: Marp・Marpit のオプション
   :header-rows: 1
   :widths: 35 65

   * - オプション
     - 内容
   * - ``--engine``
     - 変換に使うエンジン（Marpit を元にしたもの）をモジュール名かパスで指定する。
   * - ``--html``
     - すべての HTML 要素を有効にする。``--no-html`` ですべて無効にする。
   * - ``--theme``
     - 原稿の指定にかかわらず、指定したテーマ（名前または CSS ファイル）で変換する。
   * - ``--theme-set``
     - 追加のテーマ CSS のファイルまたはディレクトリ。複数の値を取るので、入力ファイルより後に書く。
