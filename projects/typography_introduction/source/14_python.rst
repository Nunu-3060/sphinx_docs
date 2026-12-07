Python で組版を体験する
=======================

この章では、これまでの章で学んだ規則の一部を Python で実装し、実際に動かして確かめる。組版ソフトウェアやブラウザが内部で行っている処理を自分で書いてみると、規則の意味と、組版処理の難しさが具体的に分かる。

サンプルコードの構成
--------------------

この章で使うサンプルコードを次に示す。すべて :download:`examples.zip <_static/downloads/examples.zip>` からまとめてダウンロードできるほか、表のリンクから個別にダウンロードできる。

.. list-table:: サンプルコードの一覧
   :header-rows: 1
   :widths: 30 70

   * - ファイル
     - 内容
   * - :download:`jpfont.py <../examples/jpfont.py>`
     - 日本語フォントを探して読み込む補助モジュール。
   * - :download:`char_class.py <../examples/char_class.py>`
     - 文字列の各文字を文字クラスに分類して表示する。
   * - :download:`glyph_box.py <../examples/glyph_box.py>`
     - 文字の仮想ボディ・字面・ベースラインを画像にする。
   * - :download:`kinsoku.py <../examples/kinsoku.py>`
     - 禁則処理付きで文章を行に分割する。
   * - :download:`tsume.py <../examples/tsume.py>`
     - 約物の詰め処理を行い、組み方の違いを画像で比較する。
   * - :download:`check_notation.py <../examples/check_notation.py>`
     - 文章の表記を検査する（付録 A で使う）。
   * - :download:`setup.cfg <../examples/setup.cfg>`
     - flake8 と mypy の設定ファイル。

動作には Python 3.10 以降と Pillow が必要である。また、図を描くサンプルには日本語フォントが必要である。``jpfont.py`` は、Windows、macOS、Linux の標準的なフォントの置き場所から Noto Sans JP、Noto Serif JP、游明朝などを探し、見つからない場合は別の日本語フォントで代用する。本書の図の生成に使用したソフトウェアとフォントは、第 1 章の「本書のビルド環境」に示した。

.. code-block:: bash
   :linenos:

   pip install pillow
   cd examples
   python jpfont.py   # 見つかったフォントの一覧を表示する

サンプルコードは、flake8（行長 120 字まで）と mypy（strict モード）による検査に合格するように書いている。

.. code-block:: bash
   :linenos:

   pip install flake8 mypy
   flake8 .
   mypy .

文字を分類する
--------------

最初に、文字列の各文字を第 3 章で説明した文字クラスに分類するプログラムを作る。JLReq の文字クラスを簡略化し、クラスごとに属する文字を文字列で定義している。どのクラスにも属さない文字は、Unicode の符号位置と East Asian Width から、平仮名、片仮名、漢字等、欧文用文字に振り分ける。

.. literalinclude:: ../examples/char_class.py
   :language: python
   :linenos:
   :start-at: # JLReq の文字クラス
   :end-before: def describe

実行結果は次のとおりである。

.. code-block:: text

   $ python char_class.py "「組版」は、Typesetting のこと。"
   文字  符号位置  文字クラス      EAW  カテゴリ
   「    U+300C    始め括弧類　　　W    Ps
   組    U+7D44    漢字等　　　　　W    Lo
   版    U+7248    漢字等　　　　　W    Lo
   」    U+300D    終わり括弧類　　W    Pe
   は    U+306F    平仮名　　　　　W    Lo
   、    U+3001    読点類　　　　　W    Po
   T     U+0054    欧文用文字　　　Na   Lu
   （中略）
   SP    U+0020    欧文間隔　　　　Na   Zs
   の    U+306E    平仮名　　　　　W    Lo
   こ    U+3053    平仮名　　　　　W    Lo
   と    U+3068    平仮名　　　　　W    Lo
   。    U+3002    句点類　　　　　W    Po

一般カテゴリの列を見ると、Unicode でも始め括弧は Ps（Punctuation, open）、終わり括弧は Pe（Punctuation, close）と区別されていることが分かる。ただし、Unicode の一般カテゴリだけでは、句点と読点や中点の違いなど、組版に必要な区別はできない。そのため、組版処理では独自の文字クラスの表を持つ必要がある。

字面を可視化する
----------------

次に、第 5 章の\ :numref:`fig-glyph-box` を描いたプログラムを見る。Pillow の ``ImageDraw.text()`` で文字を描くと、指定した位置を基準に文字が描かれる。引数 ``anchor="ls"`` は、基準の位置を「左端（l）・ベースライン（s）」にするという指定である。

字面の範囲は、白紙の画像に文字を描いてから、インクの乗った範囲を ``Image.getbbox()`` で求めている。

.. literalinclude:: ../examples/glyph_box.py
   :language: python
   :linenos:
   :pyobject: ink_bbox

和文の仮想ボディの上端からベースラインまでの距離は、多くのフォントで全角の 88% 前後であるため、定数 ``BASELINE_RATIO = 0.88`` で近似している。実際のフォントでは、OpenType の BASE テーブルや OS/2 テーブルに仮想ボディの位置の情報が記録されている。

.. code-block:: bash
   :linenos:

   python glyph_box.py glyph.png 永あア字gA

禁則処理付きの行分割
--------------------

第 8 章で説明した禁則処理を実装する。簡単のため、全角の文字の字幅を 1、半角の文字の字幅を 0.5 として、行長を全角の字数で指定する。

まず、2 つの文字の間で改行してよいかを判定する関数を作る。行頭禁則の文字の前、行末禁則の文字の後ろ、分離禁止の文字の間、欧文の単語や連数字の途中では改行しない。

.. literalinclude:: ../examples/kinsoku.py
   :language: python
   :linenos:
   :pyobject: can_break

行分割の本体では、行長に収まるところまで文字を並べ、その位置で改行できるかを調べる。改行できない場合は、ぶら下げ、追い込み、追い出しの順に試す。追い込みでは、改行できる位置まで後ろの文字を取り込み、はみ出した量が約物のアキ（関数 ``squeezable()`` が返す量の合計）で吸収できるかを調べる。

.. literalinclude:: ../examples/kinsoku.py
   :language: python
   :linenos:
   :pyobject: break_lines

実行すると、禁則処理をしない場合、追い込みを優先する場合、常に追い出しをする場合、ぶら下げを使う場合の分割結果が表示される。行の右の「|」の後ろは、その行に適用した処理である。

.. code-block:: text

   $ python kinsoku.py 12
   --- mode = none ---
   組版とは、文字や図版を紙|normal
   面や画面に配置する作業で|normal
   ある。日本語の組版では「|normal
   行頭禁則」や「行末禁則」|normal
   といった規則にしたがって|normal
   行を分割する。　　　　　|last
   --- mode = oikomi ---
   組版とは、文字や図版を紙|normal
   面や画面に配置する作業で|normal
   ある。日本語の組版では「行|oikomi
   頭禁則」や「行末禁則」と|normal
   いった規則にしたがって行|normal
   を分割する。　　　　　　|last
   --- mode = oidashi ---
   組版とは、文字や図版を紙|normal
   面や画面に配置する作業で|normal
   ある。日本語の組版では　|oidashi
   「行頭禁則」や「行末禁　|oidashi
   則」といった規則にした　|oidashi
   がって行を分割する。　　|last
   （以下略）

禁則処理をしない場合（``none``）は、3 行目の行末に始め括弧が来ている。追い込み（``oikomi``）では、3 行目に「行」を取り込んで 13 字を 12 字分に収めている。追い出し（``oidashi``）では、始め括弧を次の行に送った影響で、後続の行でも禁則に当たり、追い出しが 3 行続いている。追い出しは後の行に影響が波及しやすいことが分かる。

各行の文字の位置は、関数 ``place()`` で計算する。追い込んだ行では約物のアキを同じ割合で詰め、追い出した行では字間を均等に空ける。第 8 章の\ :numref:`fig-kinsoku-compare` は、この関数で求めた位置に文字を描いたものである。

.. literalinclude:: ../examples/kinsoku.py
   :language: python
   :linenos:
   :pyobject: place

約物の詰めを実装する
--------------------

第 7 章で説明した、連続する約物の詰めを実装する。各約物の字面の前後のアキを ``Spacing`` として定義し、隣り合う 2 文字のアキの組み合わせから、残すアキの量を求める。

.. literalinclude:: ../examples/tsume.py
   :language: python
   :linenos:
   :pyobject: gap_between

この関数を使って、各文字の仮想ボディの位置を計算する。

.. literalinclude:: ../examples/tsume.py
   :language: python
   :linenos:
   :pyobject: layout_tsume

``tsume.py`` を実行すると、第 7 章の\ :numref:`fig-kumi-compare` と同じ比較の画像が出力される。

.. code-block:: bash
   :linenos:

   python tsume.py tsume.png

実装から分かる組版処理の難しさ
------------------------------

ここで作ったプログラムは、実際の組版処理を大幅に簡略化している。主な簡略化と、実際の組版処理で必要になることを次に示す。

.. list-table:: サンプルコードの簡略化と実際の組版処理
   :header-rows: 1
   :widths: 40 60

   * - サンプルコードの簡略化
     - 実際の組版処理で必要になること
   * - 字幅を全角 1、半角 0.5 で近似している。
     - 欧文はフォントの字幅とカーニングの情報から実際の幅を求める。
   * - 1 行ずつ前から順に分割位置を決めている。
     - 段落全体を見渡して、字間の調整量がなるべく均一になる分割位置を探す。
   * - 追い込みでは約物のアキだけを詰めている。
     - 和欧間のアキ、欧文の単語間のアキなども、優先順位を付けて調整する。
   * - 約物の詰めと行の調整を別々に処理している。
     - 約物の詰め、和欧間のアキ、行の調整、ルビ、縦中横などを組み合わせて処理する。
   * - 文字クラスの表が簡略化されている。
     - JLReq の文字クラスは約 30 種類あり、組み合わせごとにアキや禁則が定められている。

例えば段落全体を見渡す分割は、欧文の組版ソフトウェアの TeX で使われている動的計画法による方法が知られている。各分割の候補について行の「悪さ」を数値化し、段落全体の合計が最小になる分割の組み合わせを求めるものである。

組版処理は、多くの規則が互いに影響し合う処理であり、規則を 1 つずつ実装するだけでは良い結果にならない。それでも、ここで作ったような小さなプログラムで規則を確かめると、組版ソフトウェアやブラウザの振る舞いを理解し、その設定を適切に選ぶための助けになる。
