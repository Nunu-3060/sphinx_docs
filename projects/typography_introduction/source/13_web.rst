Web と日本語組版
================

Web ページの文字の配置は、Web ブラウザが CSS の指定に従って行う。CSS には、これまでの章で説明した日本語組版の処理の多くを指定するためのプロパティが用意されている。この章では、日本語の文章を Web で組むための CSS の主なプロパティと、Web フォントの扱いを説明する。

ブラウザの組版処理の特徴
------------------------

Web ブラウザの組版処理には、紙の組版とは異なる次のような特徴がある。

* 画面の幅、文字の大きさ、使えるフォントが閲覧環境によって変わる。そのため、1 行の字数や行分割の位置を制作者が完全には制御できない。
* 処理の速さが重視されるため、行の調整処理は簡易的である。例えば、追い込みはほとんど行われず、両端そろえ（``text-align: justify``）の場合も主に字間を空ける方向で調整する。
* 対応しているプロパティや処理の細部がブラウザによって異なる。

このため、Web では「どの環境でも崩れずに読める」ことを優先し、そのうえで対応しているブラウザでは表示が改善されるように、段階的に指定するのが現実的である。

言語の指定
----------

日本語のページでは、html 要素の ``lang`` 属性に ``ja`` を指定する。

.. code-block:: html
   :linenos:

   <!DOCTYPE html>
   <html lang="ja">
     <head>
       <meta charset="utf-8">
       <title>日本語組版の例</title>
     </head>
     <body>...</body>
   </html>

漢字の中には、日本、中国、韓国などで字形が異なるものがあり、Unicode では同じ符号位置に統合されている。``lang`` 属性を指定しないと、ブラウザが中国語用のフォントを選んで、日本語として不自然な字形で表示することがある。また、行分割の規則などの言語に依存する処理も ``lang`` 属性によって切り替わる。

フォントの指定
--------------

``font-family`` プロパティには、使いたいフォントを優先順に並べ、最後に総称ファミリ（``sans-serif`` や ``serif``）を指定する。

.. code-block:: css
   :linenos:

   body {
     font-family: "Noto Sans JP", "Hiragino Sans", "Yu Gothic UI", "Meiryo", sans-serif;
     font-size: 16px;
     line-height: 1.8;
   }

先頭に欧文フォントを指定すると、欧文の文字にはそのフォントが使われ、欧文フォントに無い和文の文字には後ろの和文フォントが使われる。これを利用して和文と欧文のフォントを組み合わせることもできるが、和文フォントの中の約物（「」や・など）が欧文フォントで表示されてしまうことがあるので注意する。

行分割と禁則
------------

行分割に関する主なプロパティを次に示す。

.. list-table:: 行分割に関するプロパティ
   :header-rows: 1
   :widths: 25 75

   * - プロパティ
     - 内容
   * - ``line-break``
     - 禁則の厳しさを指定する。``strict`` では小書きの仮名や長音記号も行頭禁則にする（強い禁則）。``normal`` ではこれらの行頭を許す（弱い禁則）。``loose`` はさらに禁則を緩める。``anywhere`` はどこでも分割する。
   * - ``word-break``
     - 単語の途中での分割を指定する。``keep-all`` では日本語の文字の間でも分割せず、空白などの位置だけで分割する。``break-all`` では欧文の単語の途中でも分割する。
   * - ``overflow-wrap``
     - 分割できる位置が無く行からはみ出す場合に、単語の途中で分割するかを指定する。長い URL などのはみ出しを防ぐために ``anywhere`` や ``break-word`` を指定する。

.. code-block:: css
   :linenos:

   p {
     line-break: strict;        /* 小書きの仮名や長音記号も行頭禁則にする */
     overflow-wrap: anywhere;   /* 長い URL などが行からはみ出さないようにする */
   }

見出しなどの短い文章では、「日本語組/版入門」のように単語の途中で改行されると読みにくい。一部のブラウザでは、``word-break: auto-phrase`` を指定すると、文節の区切りを推定して、なるべく文節の途中で改行しないようにできる。対応していないブラウザでは通常の改行になるので、安全に指定できる。

行送り
------

``line-height`` プロパティで行送りを指定する。値は、単位を付けない数値（文字の大きさに対する倍率）で指定するのが一般的である。単位を付けない数値は子要素にも倍率として継承されるため、文字の大きさの異なる要素でも行送りの比率が保たれる。

日本語の本文では 1.7〜2.0 程度がよく使われる。第 9 章で説明したように、行長が長い場合は行送りを広くする。また、Web では行長が画面の幅によって変わるので、``max-width`` で本文の幅を制限し、1 行の字数が多くなりすぎないようにする。

.. code-block:: css
   :linenos:

   main {
     max-width: 40em;  /* 1 行を 40 字程度に制限する */
     line-height: 1.8;
   }

約物の詰めと和欧間のアキ
------------------------

第 7 章で説明した約物の詰めと和欧間のアキは、次のプロパティで指定する。どちらも比較的新しいプロパティであり、対応しているブラウザは限られる。対応していないブラウザでは無視されるだけなので、指定しておいて差し支えない。

.. list-table:: 約物の詰めと和欧間のアキに関するプロパティ
   :header-rows: 1
   :widths: 25 75

   * - プロパティ
     - 内容
   * - ``text-spacing-trim``
     - 全角の約物のアキを詰めるかどうかを指定する。値によって、連続する約物の間のアキや、行頭の始め括弧類の前のアキを詰められる。
   * - ``text-autospace``
     - 和文と欧文、和文と数字の間に自動でアキを入れるかどうかを指定する。``normal`` では和欧間に約 1/8 em のアキを入れる。

.. code-block:: css
   :linenos:

   p {
     text-spacing-trim: trim-start;  /* 連続する約物と行頭の始め括弧のアキを詰める */
     text-autospace: normal;         /* 和欧間にアキを入れる */
   }

``text-autospace`` で入るアキは、JLReq の標準である四分よりも小さいことに注意する。

``text-autospace`` が使える環境では、本書のように和欧間に空白文字を入れる必要はなくなる。ただし、空白文字を入れた文章に ``text-autospace`` を適用すると、空白文字のアキに加えて自動のアキが入るわけではない（空白の隣にはアキを入れない）ので、既存の文章との併用も可能である。

OpenType の機能の指定
---------------------

``font-feature-settings`` プロパティで OpenType の機能を直接指定できる。また、``font-variant-east-asian`` プロパティで東アジアの字形の切り替えを指定できる。

.. code-block:: css
   :linenos:

   h1 {
     font-feature-settings: "palt";  /* プロポーショナルメトリクスで詰める */
     letter-spacing: 0.04em;         /* 詰まりすぎないように少し空ける */
   }

   .old-glyphs {
     font-variant-east-asian: jis78;  /* JIS78 の字形を使う */
   }

``palt`` は見出しには効果的だが、本文に使うと読みにくくなることがある（第 7 章）。``font-variant-east-asian`` には、``jis78``、``jis83``、``jis90``、``jis04``\ （字形の版）、``proportional-width``、``full-width``\ （字幅）、``ruby``\ （ルビ用の字形）などの値がある。いずれもフォントが対応している必要がある。

縦組み
------

``writing-mode`` プロパティで縦組みを指定する。日本語の縦組みには ``vertical-rl``\ （文字は上から下へ、行は右から左へ）を使う。

.. code-block:: css
   :linenos:

   .vertical {
     writing-mode: vertical-rl;
     text-orientation: mixed;   /* 和文は正立、欧文は回転（既定値） */
     height: 30em;
   }

   .tcy {
     text-combine-upright: all;  /* この要素の中の文字列を縦中横にする */
   }

.. code-block:: html
   :linenos:

   <div class="vertical">
     <p>今日は<span class="tcy">12</span>月<span class="tcy">25</span>日である。</p>
   </div>

``text-orientation`` に ``upright`` を指定すると、欧文も 1 字ずつ正立させる。縦組みでは、幅と高さ、上下と左右などの方向が入れ替わる。CSS の ``margin-block-start`` のような論理プロパティを使うと、縦組みと横組みの両方で意図した方向に余白を設定できる。

ルビ
----

HTML の ``ruby`` 要素と ``rt`` 要素でルビを付ける。

.. code-block:: html
   :linenos:

   <!-- グループルビ -->
   <ruby>五月雨<rt>さみだれ</rt></ruby>

   <!-- モノルビ（親文字ごとに rt を置く） -->
   <ruby>東<rt>とう</rt>京<rt>きょう</rt></ruby>

   <!-- ルビに対応していない環境のために括弧を補う -->
   <ruby>組版<rp>（</rp><rt>くみはん</rt><rp>）</rp></ruby>

``rp`` 要素は、ルビに対応していない環境でだけ表示される括弧である。ルビの位置は ``ruby-position`` プロパティで、ルビの配置の方法は ``ruby-align`` プロパティで指定できる。ルビ掛けや熟語ルビの細かい処理は、多くのブラウザでまだ十分に実装されていない。

ぶら下げ
--------

``hanging-punctuation`` プロパティで句読点のぶら下げを指定できるが、対応しているブラウザは限られる。対応していない環境では無視される。

Web フォントとサブセット化
--------------------------

閲覧者の環境に無いフォントを使うには、\ **Web フォント**\ としてフォントのファイルを配信し、CSS の ``@font-face`` 規則で読み込む。

.. code-block:: css
   :linenos:

   @font-face {
     font-family: "MyGothic";
     src: url("fonts/mygothic-subset.woff2") format("woff2");
     font-weight: 400;
     font-display: swap;  /* 読み込み中は代替フォントで表示する */
   }

日本語のフォントは数千から数万の文字を含むため、ファイルの大きさが数 MB になる。そのまま配信すると表示が遅くなるので、次の方法で配信量を減らす。

* **サブセット化**：ページで使う文字だけを含むフォントのファイルを作る。
* **WOFF2 形式**：圧縮されたフォントの形式を使う。
* **unicode-range による分割**：フォントを文字の範囲ごとに複数のファイルに分け、``@font-face`` の ``unicode-range`` 記述子で範囲を指定する。ブラウザはページで使われている文字を含むファイルだけを読み込む。

Python の fontTools に含まれる ``pyftsubset`` コマンドで、サブセット化と WOFF2 形式への変換ができる（WOFF2 の出力には brotli パッケージが必要である）。

.. code-block:: bash
   :linenos:

   pip install fonttools brotli
   pyftsubset NotoSansJP-Regular.ttf --text-file=chars.txt --flavor=woff2 --output-file=subset.woff2

Web フォントとして配信してよいかはフォントのライセンスによって決まる（第 4 章）。サブセット化はフォントの改変にあたるので、ライセンスで認められているかも確認する。

ブラウザの対応状況の確認
------------------------

この章で紹介したプロパティの中には、対応しているブラウザが限られるものがある。使う前に MDN Web Docs や Can I use で対応状況を確認する（:doc:`appendix_c_references`）。CSS の ``@supports`` 規則を使うと、対応しているブラウザだけに適用するスタイルを書ける。

.. code-block:: css
   :linenos:

   @supports (text-autospace: normal) {
     p {
       text-autospace: normal;
     }
   }

実際の表示は、複数のブラウザと、Windows、macOS、Android、iOS などの異なる環境で確認する。とくにフォントの指定と行分割は環境による違いが出やすい。
