環境構築と最初のスライド
========================

Marp を使う方法は主に 2 つある。エディタで原稿を書きながらプレビューするには Marp for VS Code を、変換を自動化するには Marp CLI を使う。両方を併用するのが一般的である。本書では、Marp CLI をコマンドとして使う場面では、パッケージ名（``@marp-team/marp-cli``）に合わせて marp-cli と書く（コマンド名は ``marp``）。

Marp for VS Code
----------------

Visual Studio Code（以下 VS Code）を使っている場合は、拡張機能「Marp for VS Code」（以下 VS Code 拡張）を入れるのが最も手軽である。

1. VS Code の拡張機能ビューで「Marp for VS Code」を検索してインストールする。
2. 拡張子が ``.md`` のファイルを作り、先頭にフロントマター ``marp: true`` を書く（:ref:`first-slide`\ の原稿を参照）。
3. Markdown のプレビューを開く（コマンドパレットの「Markdown: Open Preview to the Side」など）。

``marp: true`` が書かれたファイルでは、プレビューが普通の Markdown の表示からスライドの表示に切り替わる。原稿を編集すると、プレビューもすぐに更新される。

PDF などに書き出すには、コマンドパレットから「Marp: Export Slide Deck...」を実行し、保存先と形式を選ぶ。PDF・PPTX・画像への書き出しにはブラウザ（Chrome、Edge、Firefox のいずれか）が必要である。

marp-cli の導入
---------------

marp-cli は Node.js のパッケージとして配布されている。Node.js（18 以上）を入れたうえで、用途に応じて次のいずれかの方法で使う。

.. code-block:: text
   :linenos:
   :caption: marp-cli を使う 3 つの方法

   # 1. インストールせずに実行する（初回はダウンロードに時間がかかる）
   npx @marp-team/marp-cli@latest slide.md

   # 2. コンピュータ全体にインストールする（marp コマンドが使えるようになる）
   npm install -g @marp-team/marp-cli

   # 3. プロジェクトの開発用の依存関係としてインストールする
   npm install --save-dev @marp-team/marp-cli
   npx marp slide.md

試すだけなら 1 が手軽である。日常的に使うなら 2、チームで版をそろえたいなら 3 がよい。3 の方法では ``package.json`` に版が記録されるので、全員が同じ版の marp-cli で変換できる。

このほか、Node.js を使わない単体の実行ファイルや Docker イメージも提供されている。Docker イメージの使い方は\ :doc:`ch11_practice`\ で説明する。

導入できたら、版を確認しておく。

.. code-block:: text
   :linenos:
   :caption: 版の確認

   marp --version

``@marp-team/marp-cli v4.5.1 (w/ @marp-team/marp-core v4.4.0)`` のように、marp-cli と、同梱されている Marp Core の版が表示される。

ブラウザが必要な理由
--------------------

marp-cli は、Markdown から HTML への変換を自分で行う。一方、PDF・PPTX・画像への変換では、生成した HTML をブラウザで開いて描画し、その結果を PDF や画像として保存する。そのため、これらの形式に変換するにはブラウザが必要である。

marp-cli は、Chrome、Edge、Firefox のいずれかを自動で探して使う。見つからない場合や、特定のブラウザを使いたい場合は ``--browser`` と ``--browser-path`` で指定する（:doc:`ch10_cli`）。HTML だけを出力する場合はブラウザは不要である。

.. _first-slide:

最初のスライド
--------------

最初のスライドを作ってみる。次の内容で ``first.md`` を作る。

.. literalinclude:: ../examples/01_first/first.md
   :language: markdown
   :linenos:
   :caption: examples/01_first/first.md

1〜3 行目の ``---`` で囲んだ部分はフロントマターと呼ばれ、スライド全体の設定を YAML で書く。``marp: true`` は「このファイルは Marp のスライドである」という印で、VS Code 拡張はこれを見てスライドとして表示する。marp-cli は指定されたファイルをすべて Marp の原稿として扱うため、``marp: true`` が無くても変換できる。ただし、VS Code でも表示できるように常に書いておくのがよい。

9 行目と 17 行目の ``---`` はスライドの区切りである。この原稿は 3 枚のスライドになる。

HTML に変換する
^^^^^^^^^^^^^^^

ファイルを置いたディレクトリで、次のコマンドを実行する。

.. code-block:: text
   :linenos:
   :caption: HTML への変換

   marp first.md

同じディレクトリに ``first.html`` ができる。ブラウザで開くと、:numref:`fig-first-slides` のようなスライドが表示され、矢印キーでページを送れる。

.. _fig-first-slides:

.. figure:: /_generated/slides/01_first/first.001.png
   :width: 480px
   :class: slide-image
   :alt: 1 枚目のスライド。「はじめての Marp」という見出しと副題が表示されている。

   first.md の 1 枚目のスライド

.. figure:: /_generated/slides/01_first/first.002.png
   :width: 480px
   :class: slide-image
   :alt: 2 枚目のスライド。「Marp でできること」という見出しと 3 項目の箇条書きが表示されている。

   first.md の 2 枚目のスライド

変換した HTML を次に埋め込む。クリックしてから矢印キーを押すとページが切り替わる。

.. raw:: html

   <div class="slide-frame"><iframe src="examples/01_first/first.html" title="first.md を HTML に変換したスライド" loading="lazy"></iframe></div>

PDF・PPTX・画像に変換する
^^^^^^^^^^^^^^^^^^^^^^^^^

ほかの形式へは、オプションか出力ファイルの拡張子で指定する。

.. code-block:: text
   :linenos:
   :caption: 各形式への変換

   marp first.md --pdf                # first.pdf を出力する
   marp first.md --pptx               # first.pptx を出力する
   marp first.md --images png         # first.001.png、first.002.png、… を出力する
   marp first.md -o slides.pdf        # 拡張子から PDF と判断する

``-o``\ （``--output``）で出力先を指定すると、その拡張子（``.html``・``.pdf``・``.pptx``・``.png``・``.jpg``）から形式が決まる。変換した結果は `HTML <examples/01_first/first.html>`__ と `PDF <examples/01_first/first.pdf>`__ で確認できる。

プレビューしながら書く
^^^^^^^^^^^^^^^^^^^^^^

VS Code を使わない場合でも、marp-cli の監視モードを使えば、保存のたびに変換し直せる。

.. code-block:: text
   :linenos:
   :caption: 監視モードとプレビューウィンドウ

   marp -w first.md     # 保存のたびに first.html を作り直す
   marp -p first.md     # プレビュー用のウィンドウを開く（監視モードも有効になる）

監視モードで生成した HTML をブラウザで開いておくと、保存したときに自動で再読み込みされる。詳しくは :doc:`ch10_cli`\ で説明する。
