Marp とは
=========

Markdown でスライドを書くという考え方
-------------------------------------

Marp は「Markdown Presentation Ecosystem」の略で、Markdown の原稿からスライドを作るためのツール群である。PowerPoint のようにスライド上で図形や文字を配置するのではなく、テキストファイルに内容を書き、見た目はテーマ（CSS）に任せる。

この方式には次の利点がある。

* **テキストで管理できる。** 原稿は普通のテキストファイルなので、好みのエディタで書け、Git で差分を確認できる。
* **内容と見た目が分かれる。** 書き手は内容に集中でき、見た目はテーマを差し替えるだけで統一できる。
* **再利用しやすい。** 文書やメモに書いた Markdown を、ほとんどそのままスライドにできる。
* **変換を自動化できる。** コマンド 1 つで HTML・PDF・PPTX・画像を作れるので、CI に組み込める。

一方で、スライド上の要素を 1 つずつ好きな位置に置くような自由な配置は苦手である。配置を細かく調整したい場合は CSS を書く必要がある。

Marp の構成要素
---------------

Marp は 1 つのアプリケーションではなく、役割の異なる複数のソフトウェアからなる（各名前の意味は\ :doc:`glossary`\ にもまとめた）。:numref:`fig-ecosystem` に関係を示す。

.. _fig-ecosystem:

.. graphviz::
   :caption: Marp を構成するソフトウェアの関係
   :align: center

   digraph ecosystem {
       rankdir=BT;
       node [shape=box, style="rounded,filled", fillcolor="#ebf4ff", color="#2b6cb0", fontsize=12];
       edge [color="#2b6cb0", arrowhead=none];

       mdit [label="markdown-it\n（Markdown パーサ）", fillcolor="#f7fafc"];
       marpit [label="Marpit\n（スライド化のフレームワーク）"];
       core [label="Marp Core\n（テーマと拡張機能）"];
       cli [label="Marp CLI\n（変換ツール）"];
       vscode [label="Marp for VS Code\n（エディタ拡張）"];

       mdit -> marpit;
       marpit -> core;
       core -> cli;
       core -> vscode;
   }

下の層の機能は、上の層からも使える。たとえば Marpit が定めたディレクティブの文法は、Marp CLI でも Marp for VS Code でも同じように使える。

.. list-table:: Marp の構成要素
   :header-rows: 1
   :widths: 22 78

   * - 名前
     - 役割
   * - Marpit
     - Markdown をスライドに変換するためのフレームワーク。スライドの区切り、ディレクティブ、画像の拡張記法、テーマ CSS の仕組みを提供する。テーマそのものは持たない。
   * - Marp Core
     - Marpit に、組み込みテーマ（``default``・``gaia``・``uncover``）、数式、絵文字、見出しの自動拡大、コードブロックの自動縮小、``size`` ディレクティブ、安全な HTML の許可リストなどを加えたもの。
   * - Marp CLI
     - Marp Core を使って、Markdown を HTML・PDF・PPTX・画像に変換するコマンドラインツール。PDF などへの変換にはブラウザを使う。監視モード、サーバモード、設定ファイルにも対応する。
   * - Marp for VS Code
     - Visual Studio Code の拡張機能。Markdown のプレビューにスライドを表示し、PDF などへの書き出しもできる。

機能について調べるときは、それがどの層のものかを意識するとよい。たとえば「ディレクティブの書き方」は Marpit の文書に、「数式の設定」は Marp Core の文書に、「PDF のオプション」は Marp CLI の文書に書かれている。本書でも、機能ごとにどの層が提供しているかを示す。

他の手段との比較
----------------

スライドを作る手段は Marp 以外にも多い。代表的なものと比べると、Marp の位置付けが分かる。

.. list-table:: スライドを作る主な手段
   :header-rows: 1
   :widths: 20 25 55

   * - 手段
     - 原稿の形式
     - 特徴
   * - PowerPoint、Google スライド
     - 専用の形式（GUI で編集）
     - 図形の配置やアニメーションを自由に作れる。共同編集にも強い。一方、差分の管理や自動生成は難しい。
   * - reveal.js
     - HTML（Markdown も使える）
     - ブラウザで動くスライドのフレームワーク。段階的な表示やアニメーションが豊富で、JavaScript で拡張できる。
   * - Slidev
     - Markdown と Vue のコンポーネント
     - 開発者向けのスライドツール。Vue のコンポーネントを埋め込め、動きのある表現が得意。実行には Node.js の開発サーバを使う。
   * - LaTeX Beamer
     - LaTeX
     - 数式の組版に優れ、論文と同じ環境で書ける。出力は主に PDF で、学習の負担は大きい。
   * - Marp
     - Markdown（ディレクティブとテーマ CSS）
     - 普通の Markdown にほぼそのまま書け、覚えることが少ない。静的な HTML・PDF・PPTX・画像を出力する。

Marp の強みは「普通の Markdown として読める原稿から、手間をかけずに整ったスライドを作れる」ことにある。原稿の中に Marp 独自の記法はわずかしか現れず、その多くは HTML コメントなので、GitHub などで Markdown として表示しても崩れにくい。

向いている用途と向いていない用途
--------------------------------

Marp が向いているのは次のような用途である。

* 技術的な発表、勉強会、社内の報告など、文字とコードと図が中心のスライド
* 同じひな形で何度も作るスライド（定例の報告、講義資料など）
* Git で管理し、レビューや CI による変換を行いたいスライド
* 文書から抜き出して作るスライド

一方、次のような用途には向いていない。

* 要素を 1 つずつ登場させるアニメーションを多用するスライド
* 図形を自由に配置して作り込む、デザイン重視のスライド
* Markdown に慣れていない人と共同で編集するスライド

Marp の PPTX 出力は各スライドを画像として貼り付けたものなので、受け取った人に PowerPoint で編集してもらう前提の資料にも向かない（:doc:`ch10_cli`）。
