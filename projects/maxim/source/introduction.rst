第 1 章　格言・ことわざとは
===========================

この章では、本書で扱う言葉の種類と、それらが生まれて伝わる仕組みを説明する。

言葉の種類
----------

人々の間で言い習わされてきた短い言葉には、いくつかの呼び名がある。本書では次のように区別する（詳しい定義は「:ref:`glossary`」を参照）。

.. list-table:: 本書で扱う言葉の種類
   :header-rows: 1
   :widths: 18 42 40

   * - 種類
     - 特徴
     - 例
   * - ことわざ
     - 作者が分からず、民衆の間で言い伝えられてきた言葉。生活の知恵や教訓を短く言い表す。
     - 石の上にも三年、A rolling stone gathers no moss.
   * - 格言
     - 人生の教訓や戒めを簡潔に述べた言葉。作者が分かるものも分からないものも含む。
     - 汝自身を知れ、過ぎたるは猶及ばざるがごとし
   * - 名言
     - 特定の人物が語った、または書いた印象的な言葉。
     - 人間は考える葦である（パスカル）
   * - 故事成語
     - 中国の古典にある出来事（故事）から生まれた言葉。
     - 矛盾、蛇足、背水の陣
   * - 慣用句
     - 2 つ以上の語が結び付き、全体で決まった意味を表す言い回し。
     - 目から鱗が落ちる、流れに棹さす
   * - 四字熟語
     - 漢字 4 字で構成され、まとまった意味を表す語。故事成語と重なるものも多い。
     - 温故知新、一期一会

これらの境界ははっきりしたものではない。たとえば「過ぎたるは猶及ばざるがごとし」は孔子の言葉（名言）であり、教訓を述べた格言でもあり、日本では作者を意識せずにことわざとして使われている。また、作者の分からない「ことわざ」とされてきた言葉の多くは、調べてみると古い書物に元の形が見つかる。本書では、こうした重なりを前提に、教訓や知恵を含む言葉を広く取り上げる。

.. graphviz::
   :caption: 格言・ことわざに関わる言葉の関係
   :align: center

   digraph kinds {
       graph [rankdir=LR, fontname="Yu Gothic", fontsize=11, nodesep=0.35, ranksep=0.6, bgcolor="transparent"];
       node [shape=box, style="rounded,filled", fontname="Yu Gothic", fontsize=11, fillcolor="#f4f1e8", color="#8a7f6a"];
       edge [fontname="Yu Gothic", fontsize=9, color="#666666"];

       subgraph cluster_unknown {
           label="作者・出典がはっきりしない"; fontname="Yu Gothic"; fontsize=10; style="dashed"; color="#999999";
           kotowaza [label="ことわざ"];
           kanyoku [label="慣用句"];
       }
       subgraph cluster_known {
           label="作者・出典がはっきりしている"; fontname="Yu Gothic"; fontsize=10; style="dashed"; color="#999999";
           meigen [label="名言"];
           koji [label="故事成語"];
       }
       kakugen [label="格言\n（教訓を簡潔に述べた言葉）", fillcolor="#e3ecf5", color="#3b6ea8"];
       yoji [label="四字熟語\n（漢字 4 字という形の分類）", fillcolor="#f5e6e3", color="#b5462f"];

       kotowaza -> kakugen [label="教訓を含むもの"];
       meigen -> kakugen [label="教訓を含むもの"];
       koji -> kakugen [label="教訓を含むもの"];
       meigen -> kotowaza [label="作者が忘れられる", style="dotted"];
       koji -> yoji [label="4 字のもの", style="dashed"];
       kanyoku -> yoji [label="4 字のもの", style="dashed"];
   }

ことわざが生まれ、伝わる仕組み
------------------------------

ことわざが広まる道筋は、大きく 3 つに分けられる。

口承
   文字を使わずに、親から子へ、仲間から仲間へと口伝えで広まる。覚えやすいように、リズムや韻を整えたものが多い。アフリカの多くの地域のように、文字による記録が少なかった社会では、ことわざが知識や法を伝える重要な手段だった。

書物
   古典に書かれた言葉が、読み継がれるうちにことわざになる。中国の『論語』『老子』、ヘブライ語聖書や新約聖書、古代ギリシャ・ローマの文学は、それぞれの文化圏で大量のことわざの源になった。

翻訳
   ある言語のことわざが翻訳され、別の言語に根付く。日本語の「二兎を追う者は一兎をも得ず」「天は自ら助くる者を助く」「雄弁は銀、沈黙は金」は、いずれも明治時代以降に西洋の言葉を訳して定着したものである。

.. graphviz::
   :caption: 翻訳によって日本語に入ったことわざの例
   :align: center

   digraph spread {
       graph [rankdir=LR, fontname="Yu Gothic", fontsize=11, nodesep=0.3, ranksep=0.5, bgcolor="transparent"];
       node [shape=box, style="rounded,filled", fontname="Yu Gothic", fontsize=10, fillcolor="#f4f1e8", color="#8a7f6a"];
       edge [color="#666666"];

       hare_la [label="ラテン語の格言\nDuos qui sequitur lepores,\nneutrum capit."];
       hare_en [label="英語\nIf you run after two hares,\nyou will catch neither."];
       hare_ja [label="日本語\n二兎を追う者は\n一兎をも得ず", fillcolor="#f5e6e3", color="#b5462f"];
       hare_la -> hare_en -> hare_ja;

       help_en [label="英語\nHeaven helps those who\nhelp themselves.\n（スマイルズ『自助論』1859 年）"];
       help_ja [label="日本語\n天は自ら助くる者を助く\n（中村正直『西国立志編』1871 年）", fillcolor="#f5e6e3", color="#b5462f"];
       help_en -> help_ja;

       gold_de [label="スイスの銘文とされる言葉\nSprechen ist silbern,\nSchweigen ist golden."];
       gold_en [label="英語\nSpeech is silvern,\nSilence is golden.\n（カーライル『衣装哲学』）"];
       gold_ja [label="日本語\n雄弁は銀、沈黙は金", fillcolor="#f5e6e3", color="#b5462f"];
       gold_de -> gold_en -> gold_ja;
   }

翻訳されたことわざは、元の言語での意味から離れることもある。「:ref:`p-rolling-stone`」のように、同じ英語の言葉が英国と米国で反対の評価を受ける例もある。

ことわざの修辞
--------------

ことわざが長く生き残るのは、覚えやすく、口にしやすい形をしているからである。よく使われる技法には次のものがある。

.. list-table:: ことわざに使われる主な修辞
   :header-rows: 1
   :widths: 15 45 40

   * - 技法
     - 説明
     - 例
   * - 対句
     - 同じ形の句を 2 つ並べて対比させる。
     - 学びて思わざれば則ち罔し、思いて学ばざれば則ち殆うし
   * - 押韻
     - 語の頭や終わりの音をそろえる。
     - Early to bed and early to rise, makes a man healthy, wealthy, and wise.
   * - 比喩
     - 身近な物事にたとえて、抽象的な教訓を具体的に示す。
     - 井の中の蛙、猿も木から落ちる
   * - 誇張
     - 数や程度を大げさに言って印象を強める。
     - 千里の行も足下より始まる、三つ子の魂百まで
   * - 逆説
     - 一見矛盾する言い方で注意を引く。
     - 急がば回れ、Festina lente（ゆっくり急げ）

矛盾することわざ
----------------

ことわざの中には、互いに反対のことを言うものがある。

* 「善は急げ」と「:ref:`p-isogaba`」
* 「:ref:`p-ishi-sannen`」と「:ref:`p-teppan`」（機会は逃すな）
* 「:ref:`p-sannin`」と、英語の「:ref:`p-too-many-cooks`」

これは、ことわざが普遍的な法則ではなく、特定の場面に向けた助言だからである。慎重に進むべき場面では「急がば回れ」が、迷っているうちに機会を失いそうな場面では「善は急げ」が当てはまる。ことわざを使うときは、それがどのような場面に向けた言葉なのかを考えることが大切である。

主な出典の年表
--------------

本書で取り上げる主な出典の成立時期を、次の図に示す。年はおおよその値である。

.. figure:: /_images/timeline.svg
   :alt: 主な出典の年表
   :align: center
   :width: 100%

   主な出典の成立時期
