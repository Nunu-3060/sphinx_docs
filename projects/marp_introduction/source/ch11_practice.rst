実践的な運用
============

この章では、Marp のスライドを継続的に作り、管理し、公開するための方法を説明する。

Git での管理
------------

Marp の原稿はテキストなので、Git で管理すると次の利点がある。

* 変更の差分が行単位で読めるので、レビューで「どのスライドの何を変えたか」が分かる。
* 発表ごとにタグやブランチを作れば、過去の版をいつでも取り出せる。
* テーマを別のリポジトリにしておけば、複数の発表で同じテーマを共有できる。

差分を読みやすくするには、1 つの文を 1 行に書くとよい。ただし\ :doc:`ch04_basics`\ で述べたように、Marp では原稿の改行がそのままスライドの改行になるので、行の分け方はスライドの見た目と合わせて決める。

変換した HTML・PDF は原稿から作り直せるので、リポジトリには含めず、``.gitignore`` で除外するのが基本である。配布用の成果物は、次の節のように CI で作る。

ディレクトリ構成の例
--------------------

発表の数が増えてきたら、次のような構成にしておくと管理しやすい。

.. code-block:: text
   :linenos:
   :caption: スライドを管理するリポジトリの構成の例

   slides-repo/
     marp.config.mjs        変換の設定（themeSet、出力の設定など）
     package.json           marp-cli の版を固定する
     .vscode/
       settings.json        VS Code にテーマの場所を教える
     themes/
       company.css          組織のテーマ
     slides/
       2026-04-kickoff.md
       2026-10-review.md
       images/              スライドで使う画像
     .github/
       workflows/
         marp-pages.yml     変換と公開を行うワークフロー

``package.json`` で marp-cli の版を固定しておくと、版の違いによって見た目が変わるのを防げる。画像はスライドからの相対パスで参照し、原稿と一緒に管理する。

GitHub Actions による変換と公開
-------------------------------

GitHub Actions を使うと、原稿をプッシュするたびに HTML と PDF を作り、GitHub Pages で公開できる。ワークフローの例を示す。

.. literalinclude:: ../examples/09_ci/marp-pages.yml
   :language: yaml
   :linenos:
   :caption: examples/09_ci/marp-pages.yml

* 26〜30 行目：``npx`` で marp-cli を実行し、``slides`` の原稿を ``dist`` に HTML と PDF として出力する。版を ``4.5.1`` に固定している。GitHub が用意する Ubuntu の実行環境には Chrome が入っているので、PDF への変換もそのまま行える。
* 32〜34 行目：HTML から相対パスで参照する画像（``slides/images``）を ``dist`` にコピーする。``--input-dir`` は Markdown 以外のファイルをコピーしないので、この手順が無いと公開した HTML で画像が表示されない。
* 36〜38 行目：``dist`` を GitHub Pages に公開するための成果物としてアップロードする。
* 40〜48 行目：アップロードした成果物を GitHub Pages に公開する。

このワークフローを使うには、リポジトリの設定で GitHub Pages の公開元を「GitHub Actions」にしておく。

本書では、このワークフローは構文を確認しただけで、実際の GitHub 上では実行していない。アクションの版（``actions/checkout@v4`` など）は、使う時点の最新の版に合わせてほしい。

原稿でローカルの画像を使っている場合は、:doc:`ch06_images`\ で述べたとおり、PDF への変換で画像が表示されない。CI で変換するのが自分たちの書いた原稿だけであれば、30 行目の PDF の変換に ``--allow-local-files`` を付けてよい。

Docker の利用
-------------

Node.js を入れたくない環境や、変換の環境を完全にそろえたい場合は、公式の Docker イメージ ``marpteam/marp-cli`` を使う。ブラウザも含まれているので、そのまま PDF に変換できる。

.. code-block:: text
   :linenos:
   :caption: Docker イメージによる変換（Linux・macOS のシェルの場合）

   docker run --rm -v "$PWD:/home/marp/app/" -e LANG="$LANG" marpteam/marp-cli slide.md --pdf

カレントディレクトリをコンテナの ``/home/marp/app/`` にマウントして変換する。Docker イメージの中ではプレビューウィンドウ（``-p``）は使えない。

コンテナの中で使えるフォントは、イメージに含まれているものに限られる。日本語のフォントが期待どおりに表示されない場合は、フォントを含めた独自のイメージを作るか、テーマで Web フォントを読み込む。

エンジンの拡張
--------------

Marp は markdown-it の上に作られているので、markdown-it のプラグインを追加して記法を増やせる。marp-cli の設定ファイルの ``engine`` に関数を書くと、変換に使う Marp のインスタンスを受け取って加工できる。

例として、``==text==`` を ``<mark>`` 要素（蛍光ペンの印）に変換するプラグインを作る。

.. literalinclude:: ../examples/10_engine/plugins/mark.mjs
   :language: javascript
   :linenos:
   :caption: examples/10_engine/plugins/mark.mjs

markdown-it のプラグインは、markdown-it のインスタンスを引数に受け取る関数である。

* 8 行目：インラインの規則として ``simple_mark`` を、強調（``emphasis``）の規則の前に追加する。
* 10〜13 行目：現在の位置が ``==`` で始まり、閉じる ``==`` があるかを調べる。無ければ ``false`` を返し、ほかの規則に処理を任せる。
* 16〜21 行目：開きタグ・文字・閉じタグの 3 つのトークンを作る。``silent`` が ``true`` のときは、一致するかどうかだけを答える（リンクの範囲を調べるときなどに markdown-it がこの形で呼ぶ）。
* 22 行目：読み取った位置を ``==`` の後ろまで進める。

このプラグインを Marp に組み込む設定ファイルを示す。

.. literalinclude:: ../examples/10_engine/marp.config.mjs
   :language: javascript
   :linenos:
   :caption: examples/10_engine/marp.config.mjs

7 行目の ``engine`` に渡した関数は、Marp Core のインスタンスを ``marp`` として受け取る。``marp.use()`` は、Marp が内部で使っている markdown-it にプラグインを適用する。原稿と変換結果を示す。

.. literalinclude:: ../examples/10_engine/engine_demo.md
   :language: markdown
   :linenos:
   :caption: examples/10_engine/engine_demo.md

.. figure:: /_generated/slides/10_engine/engine_demo.001.png
   :width: 480px
   :class: slide-image
   :alt: 「蛍光ペン」という語が黄色の背景で強調されているスライド。

   自作プラグインで強調した語（engine_demo.md の 1 枚目）

プラグインが ``state.push()`` で作ったトークンは、Marp Core の HTML の許可リストの対象外なので、``--html`` を指定しなくても表示される。許可リストが制限するのは、原稿に直接書いた HTML だけである。

なお、``engine`` は marp-cli の設定項目なので、VS Code 拡張のプレビューではこのプラグインは働かず、``==`` はそのまま表示される。VS Code 拡張でプラグインを使う方法は本書では扱わない。

markdown-it だけでプラグインを確かめる
--------------------------------------

プラグインを開発するときは、Marp を通さずに markdown-it だけで動作を確かめると、問題の切り分けがしやすい。そのためのスクリプトを示す。

.. literalinclude:: ../examples/10_engine/preview.mjs
   :language: javascript
   :linenos:
   :caption: examples/10_engine/preview.mjs

このスクリプトは markdown-it を ``import`` するので、実行する前に ``examples/10_engine`` ディレクトリで ``npm install`` を行い、``package.json`` に書いた markdown-it をプロジェクトに入れておく必要がある。このスクリプトは本書のビルドでは実行していない。

.. literalinclude:: ../examples/10_engine/package.json
   :language: json
   :linenos:
   :caption: examples/10_engine/package.json

``npm install -g markdown-it`` でコンピュータ全体にインストールしても、このスクリプトからは読み込めない。Node.js の ES モジュール（``import`` 文）は、スクリプトの場所から上のディレクトリの ``node_modules`` を探すだけで、全体にインストールしたパッケージや環境変数 ``NODE_PATH`` は参照しないためである。本書の環境でも、全体にインストールした markdown-it 15.0.3 は ``ERR_MODULE_NOT_FOUND`` で読み込めないことを確認した。

また、Marp CLI 4.5.1 は markdown-it 14.3.3 を同梱しており、変換にはその版が使われる。プロジェクトに入れた markdown-it とは版が異なりうるので、プラグインは markdown-it を自分で ``import`` せず、``mark.mjs`` のように引数で受け取ったインスタンスだけを使って書く。そうすれば、markdown-it だけで確かめる場合にも、Marp に組み込む場合にも、同じプラグインがそのまま動く。

文書と原稿を共有する
--------------------

Markdown で書いた文書の一部をスライドにしたい場合、Marp 独自の記法はほとんどが HTML コメントなので、文書として表示しても邪魔になりにくい。``headingDivider`` を使えば ``---`` も書かずに済む。

ただし、文書とスライドでは適切な分量が違う。文書の段落をそのままスライドに載せると文字が多すぎるので、スライドには要点だけを書き、詳しい説明は発表者ノートや配布資料に回すのがよい。
