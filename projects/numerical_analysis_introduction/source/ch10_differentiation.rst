.. _ch10:

数値微分
========

関数 :math:`f` の導関数を数値で求めることを数値微分（numerical differentiation）という。導関数の定義そのものは極限であり、計算機では極限をとれないので、有限の刻み幅 :math:`h` で差分商を作って近似する。この近似には、:math:`h` を小さくすると減る打ち切り誤差と、:math:`h` を小さくすると増える丸め誤差がある。数値微分は、2 つの誤差がせめぎ合う様子をもっとも分かりやすく観察できる題材である。

本章では、テイラー展開による差分公式の導出と打ち切り誤差の評価から始め、刻み幅と誤差の V 字型の関係と最適な刻み幅を導く。続いて、精度を上げる方法としてリチャードソン補外、桁落ちを根本から避ける方法として複素ステップ微分と自動微分を扱い、最後に測定データのようにノイズを含むデータの微分を考える。ここで導く差分公式（特に 2 階微分の中心差分）は、:ref:`12 章 <ch12>`、:ref:`13 章 <ch13>`、:ref:`14 章 <ch14>`\ で微分方程式を離散化するときにそのまま使う。

.. _ch10-taylor:

差分商とテイラー展開による誤差解析
----------------------------------

導関数は差分商の極限として定義される。

.. math::
   :label: eq-ch10-def

   f'(x) = \lim_{h \to 0} \frac{f(x+h) - f(x)}{h}

計算機では :math:`h \to 0` の極限をとれないので、小さいが有限の :math:`h` で右辺の差分商を計算し、それを :math:`f'(x)` の近似値とする。これが数値微分のもっとも素朴な考え方である。近似の良し悪しを調べるには、差分商と :math:`f'(x)` の差を :math:`h` の式で表せばよい。その道具がテイラー展開である。

:math:`f` が十分に滑らかであれば、:math:`x` のまわりで次のように展開できる。

.. math::
   :label: eq-ch10-taylor

   f(x \pm h) = f(x) \pm h f'(x) + \frac{h^2}{2} f''(x) \pm \frac{h^3}{6} f'''(x) + \frac{h^4}{24} f^{(4)}(x) \pm \frac{h^5}{120} f^{(5)}(x) + \cdots

差分公式は、:math:`f(x)`、:math:`f(x \pm h)`、:math:`f(x \pm 2h)` などの関数値の線形結合である。それぞれを式 :eq:`eq-ch10-taylor` で展開して整理すると、求めたい導関数の項と、:math:`h` のべきが掛かった余りの項に分かれる。余りの項の先頭が :math:`C h^p` であるとき、その公式の\ **打ち切り誤差**\ （truncation error）は :math:`O(h^p)` であり、公式は :math:`p` 次精度であるという。:math:`O(h^p)` の意味は :ref:`2 章 <ch02>`\ で、誤差の次数を両対数グラフで読み取る方法は :ref:`3 章 <ch03>`\ で説明した。:math:`p` 次精度の公式では、:math:`h` を :math:`1/10` にすると打ち切り誤差がおよそ :math:`10^{-p}` 倍になる。

ただし、テイラー展開による評価は「:math:`f` が十分に滑らかである」ことを前提にしている。導関数が不連続な点や、高階の導関数が非常に大きい点の近くでは、:math:`h` が十分に小さくなるまで次数どおりの減り方は観察できない。また、計算機の上では :math:`f` の値そのものに丸め誤差が含まれる。この影響は :numref:`ch10-step`\ で扱う。

.. _ch10-basic:

前進差分・後退差分・中心差分
----------------------------

式 :eq:`eq-ch10-def` の極限をとらずに有限の :math:`h` で止めたものが\ **前進差分**\ （forward difference）である。:math:`x` から左側の点を使えば\ **後退差分**\ （backward difference）になる。

.. math::
   :label: eq-ch10-forward

   D_+ f(x) = \frac{f(x+h) - f(x)}{h} = f'(x) + \frac{h}{2} f''(x) + \frac{h^2}{6} f'''(x) + \cdots

.. math::
   :label: eq-ch10-backward

   D_- f(x) = \frac{f(x) - f(x-h)}{h} = f'(x) - \frac{h}{2} f''(x) + \frac{h^2}{6} f'''(x) - \cdots

右辺の展開は、式 :eq:`eq-ch10-taylor` を代入して :math:`h` で割れば得られる。どちらも誤差の先頭の項は :math:`\pm (h/2) f''(x)` であり、1 次精度である。

2 つの展開を比べると、:math:`h f''(x)/2` の項の符号だけが逆になっている。そこで 2 つの平均をとると、この項が打ち消し合う。これが\ **中心差分**\ （central difference）である。

.. math::
   :label: eq-ch10-central

   D_0 f(x) = \frac{f(x+h) - f(x-h)}{2h} = f'(x) + \frac{h^2}{6} f'''(x) + \frac{h^4}{120} f^{(5)}(x) + \cdots

:math:`f(x+h)` と :math:`f(x-h)` の展開の差をとると、偶数次の項（:math:`f(x)`、:math:`f''`、:math:`f^{(4)}`、…）がすべて消えて奇数次の項だけが残る。そのため中心差分の誤差は :math:`h^2, h^4, \ldots` という偶数乗だけの級数になり、2 次精度である。関数の評価回数は前進差分と同じ 2 回なので、同じ手間で次数が 1 つ上がる。誤差が偶数乗だけの級数になる性質は、:numref:`ch10-richardson`\ で精度をさらに上げるときにも役に立つ。

:numref:`fig-ch10-secant-lines` は、:math:`f(x) = \sin x` について、接線と、各差分公式が表す割線を比べたものである。前進差分の割線は :math:`x` と :math:`x+h` を結ぶので、曲線が曲がっている分だけ傾きがずれる。中心差分の割線は :math:`x` を挟んで対称な 2 点を結ぶので、曲がりの影響が左右で打ち消し合い、接線にほぼ平行になる。

.. figure:: _generated/images/fig_ch10_secant_lines.svg
   :name: fig-ch10-secant-lines
   :width: 85%

   接線と差分公式の割線（:math:`f(x) = \sin x`、:math:`x = 0.9`、:math:`h = 0.6`）

これらの公式は 1 行で書ける。

.. literalinclude:: ../examples/ch10_differentiation/finite_difference.py
   :language: python
   :pyobject: forward_diff
   :linenos:
   :caption: finite_difference.py（前進差分）

.. literalinclude:: ../examples/ch10_differentiation/finite_difference.py
   :language: python
   :pyobject: central_diff
   :linenos:
   :caption: finite_difference.py（中心差分）

:download:`finite_difference.py をダウンロード <../examples/ch10_differentiation/finite_difference.py>`

:math:`f(x) = \sin x` の :math:`x = 1` での微分（厳密値 :math:`\cos 1`）を、刻み幅を :math:`10^{-1}` から :math:`10^{-12}` まで変えながら計算した結果を次に示す。表の「4 次」と「2 階」の列は、次の節で導く 4 次の中心差分と 2 階微分の中心差分である。

.. literalinclude:: _generated/outputs/finite_difference.txt
   :language: text
   :lines: 1-21

:math:`h = 0.1` から :math:`h = 0.01` の範囲では、前進差分・後退差分の誤差は :math:`h` に比例して 1 桁ずつ、中心差分の誤差は :math:`h^2` に比例して 2 桁ずつ減っている。誤差の比から見積もった次数も、それぞれ 1.01、0.99、2.00 であり、テイラー展開による予想と一致する。ところが :math:`h` をさらに小さくしていくと、前進差分では :math:`h = 10^{-8}` 付近、中心差分では :math:`h = 10^{-5}` 付近を境に誤差が逆に増え始める。:math:`h = 10^{-12}` では、前進差分の誤差は :math:`h = 0.1` のときと 3 桁しか違わない。この現象の原因は丸め誤差であり、:numref:`ch10-step`\ で詳しく調べる。

前進差分と後退差分は中心差分より精度が低いが、使われる場面がある。区間の端の点では片側の値しか無いこと、1 回の関数の評価が非常に高価で、すでに計算してある :math:`f(x)` を再利用したいこと（前進差分は追加の評価が 1 回で済む）、時間発展の問題で未来の値を使えないこと、などである。12 章のオイラー法は、微分方程式 :math:`y' = f(t, y)` の左辺を前進差分で置き換えたものと見なせる。

.. _ch10-higher:

高階微分と高次の差分公式
------------------------

2 階微分の中心差分
^^^^^^^^^^^^^^^^^^

微分方程式の離散化でもっともよく使う公式は、2 階微分の中心差分である。式 :eq:`eq-ch10-taylor` の :math:`f(x+h)` と :math:`f(x-h)` を足すと、今度は奇数次の項が消える。

.. math::

   f(x+h) + f(x-h) = 2 f(x) + h^2 f''(x) + \frac{h^4}{12} f^{(4)}(x) + \frac{h^6}{360} f^{(6)}(x) + \cdots

:math:`2 f(x)` を移項して :math:`h^2` で割ると、次の公式が得られる。

.. math::
   :label: eq-ch10-second

   D^2 f(x) = \frac{f(x+h) - 2 f(x) + f(x-h)}{h^2} = f''(x) + \frac{h^2}{12} f^{(4)}(x) + O(h^4)

この公式は 2 次精度であり、誤差は中心差分と同様に :math:`h` の偶数乗だけの級数になる。係数 :math:`(1, -2, 1)` は覚えておくとよい。区間 :math:`[a, b]` を等間隔に :math:`n` 等分した格子点 :math:`x_i = a + i h` での値を並べたベクトル :math:`\bm{u} = (u_1, \ldots, u_{n-1})^{\mathsf{T}}` に式 :eq:`eq-ch10-second` を適用する操作は、対角成分が :math:`-2/h^2`、その両隣が :math:`1/h^2` の三重対角行列を掛けることと同じである。13 章の境界値問題の差分法と 14 章の熱方程式・ポアソン方程式は、この行列から出発する。

片側の差分公式
^^^^^^^^^^^^^^

境界条件に導関数が含まれる場合（ノイマン条件）や、データの端の点で微分したい場合は、片側の点だけを使う公式が必要になる。前進差分は 1 次精度だが、3 点を使えば片側でも 2 次精度にできる。

.. math::
   :label: eq-ch10-onesided

   \frac{-3 f(x) + 4 f(x+h) - f(x+2h)}{2h} = f'(x) - \frac{h^2}{3} f'''(x) + O(h^3)

:math:`f(x+h)` と :math:`f(x+2h)` を展開して代入すると、:math:`f''` の項の係数が :math:`4 \cdot \tfrac{1}{2} - \tfrac{4}{2} = 0` となって消え、:math:`f'''` の係数は :math:`(4 \cdot \tfrac{1}{6} - \tfrac{8}{6}) / 2 = -\tfrac{1}{3}` となる。誤差の係数は中心差分の :math:`1/6` より大きいが、次数は同じ 2 次である。NumPy の ``numpy.gradient`` は、配列の内部の点では中心差分を、両端では ``edge_order=1`` なら 1 次の片側差分を、``edge_order=2`` なら式 :eq:`eq-ch10-onesided` の形の 2 次の片側差分を使う。

高次の中心差分
^^^^^^^^^^^^^^

使う点を増やせば、さらに高い次数の公式が作れる。:math:`x \pm h` と :math:`x \pm 2h` の 4 点を使う 1 階微分の公式（5 点公式と呼ぶことが多い。中央の点の係数は 0 である）は次のとおりである。

.. math::
   :label: eq-ch10-central4

   \frac{-f(x+2h) + 8 f(x+h) - 8 f(x-h) + f(x-2h)}{12 h} = f'(x) - \frac{h^4}{30} f^{(5)}(x) + O(h^6)

この公式は 4 次精度である。導出は :numref:`ch10-richardson`\ で、中心差分にリチャードソン補外を適用した結果として示す。

未定係数法
^^^^^^^^^^

ここまでの公式は、すべて次の手順で機械的に導ける。使う点を :math:`x + s_k h`\ （:math:`s_k` は整数）とし、:math:`d` 階微分を

.. math::

   f^{(d)}(x) \approx \frac{1}{h^d} \sum_k c_k f(x + s_k h)

で近似する。右辺の各項をテイラー展開して :math:`h^m f^{(m)}(x)` の係数を比べると、:math:`m = 0, 1, \ldots` について

.. math::
   :label: eq-ch10-undetermined

   \sum_k c_k \frac{s_k^m}{m!} = \begin{cases} 1 & (m = d) \\ 0 & (m \neq d) \end{cases}

が成り立てばよい。点が :math:`N` 個なら :math:`m = 0, \ldots, N-1` の :math:`N` 本の条件で :math:`N` 個の係数が決まる。これは :math:`s_k^m` を成分に持つバンデルモンド行列を係数行列とする連立一次方程式であり、:ref:`5 章 <ch05>`\ の方法で解ける。この方法を\ **未定係数法**\ （method of undetermined coefficients）という。:ref:`8 章 <ch08>`\ の言葉で言えば、点 :math:`x + s_k h` を通るラグランジュ補間多項式を作り、それを :math:`d` 回微分して :math:`x` で評価したものと同じである。

.. literalinclude:: ../examples/ch10_differentiation/finite_difference.py
   :language: python
   :pyobject: fd_weights
   :linenos:
   :caption: finite_difference.py（未定係数法）

先の実行結果の続きに、この関数で求めた係数を示す。

.. literalinclude:: _generated/outputs/finite_difference.txt
   :language: text
   :lines: 23-27

中心差分の :math:`(-1/2, 0, 1/2)`、2 階微分の :math:`(1, -2, 1)`、式 :eq:`eq-ch10-onesided` の :math:`(-3/2, 2, -1/2)`、式 :eq:`eq-ch10-central4` の :math:`(1/12, -2/3, 0, 2/3, -1/12)` が再現されている。点の数が多いとバンデルモンド行列の条件数が大きくなるので、不等間隔の点で高次の公式を作るときはフォルンベルグ（Fornberg）の漸化式による方法が使われる。主な公式を\ :numref:`tab-ch10-formulas` にまとめる。

.. list-table:: 主な差分公式と打ち切り誤差の先頭の項
   :name: tab-ch10-formulas
   :header-rows: 1
   :widths: 22 48 30

   * - 名前
     - 公式
     - 打ち切り誤差
   * - 前進差分
     - :math:`\dfrac{f(x+h) - f(x)}{h}`
     - :math:`\dfrac{h}{2} f''`
   * - 後退差分
     - :math:`\dfrac{f(x) - f(x-h)}{h}`
     - :math:`-\dfrac{h}{2} f''`
   * - 中心差分
     - :math:`\dfrac{f(x+h) - f(x-h)}{2h}`
     - :math:`\dfrac{h^2}{6} f'''`
   * - 2 次の片側差分
     - :math:`\dfrac{-3 f(x) + 4 f(x+h) - f(x+2h)}{2h}`
     - :math:`-\dfrac{h^2}{3} f'''`
   * - 4 次の中心差分
     - :math:`\dfrac{-f(x+2h) + 8 f(x+h) - 8 f(x-h) + f(x-2h)}{12h}`
     - :math:`-\dfrac{h^4}{30} f^{(5)}`
   * - 2 階微分の中心差分
     - :math:`\dfrac{f(x+h) - 2 f(x) + f(x-h)}{h^2}`
     - :math:`\dfrac{h^2}{12} f^{(4)}`

.. _ch10-step:

刻み幅と誤差のトレードオフ
--------------------------

:numref:`ch10-basic`\ の実験では、:math:`h` を小さくしすぎると誤差が増えた。原因は差分商の分子の引き算である。:math:`h` が小さいと :math:`f(x+h)` と :math:`f(x)` はほぼ等しく、その差をとると有効数字の多くが失われる。これは 2 章で説明した桁落ちそのものである。

丸め誤差のモデル
^^^^^^^^^^^^^^^^

計算機が返す関数値 :math:`\hat{f}(x)` は、真の値に相対誤差 :math:`\delta` が加わった :math:`\hat{f}(x) = f(x)(1 + \delta)` であり、:math:`|\delta|` は計算機イプシロン :math:`\eps` 程度（よく作られた初等関数なら :math:`\eps` 以下）であると仮定する。:math:`\eps \approx 2.2 \times 10^{-16}` である。前進差分の分子の 2 つの関数値がそれぞれ独立にこの誤差を持つとすると、:math:`h` が小さいとき :math:`f(x+h) \approx f(x)` なので、差分商の丸め誤差は

.. math::

   \left| \frac{f(x+h)\delta_1 - f(x)\delta_2}{h} \right| \le \frac{2 \eps |f(x)|}{h}

で抑えられる。打ち切り誤差は :math:`h` に比例して減り、丸め誤差は :math:`1/h` に比例して増える。両者の和を全体の誤差の見積もりとすると、:math:`M_k = |f^{(k)}(x)|` と書いて

.. math::
   :label: eq-ch10-forward-total

   E_+(h) = \frac{h}{2} M_2 + \frac{2 \eps M_0}{h}

となる。

最適な刻み幅
^^^^^^^^^^^^

式 :eq:`eq-ch10-forward-total` を :math:`h` で微分して 0 とおくと、:math:`M_2/2 = 2 \eps M_0 / h^2` から誤差を最小にする刻み幅と、そのときの誤差が得られる。

.. math::
   :label: eq-ch10-forward-opt

   h^*_+ = 2 \sqrt{\frac{\eps M_0}{M_2}}, \qquad E_+(h^*_+) = 2 \sqrt{\eps M_0 M_2}

:math:`M_0` と :math:`M_2` が 1 程度なら、:math:`h^* \approx \sqrt{\eps} \approx 10^{-8}` であり、そのときの誤差も :math:`\sqrt{\eps} \approx 10^{-8}` 程度である。つまり前進差分では、倍精度の 16 桁のうち約半分の 8 桁しか正しい値が得られない。

中心差分についても同様に考える。丸め誤差は :math:`2 \eps M_0 / (2h) = \eps M_0 / h`、打ち切り誤差は :math:`h^2 M_3 / 6` なので、

.. math::
   :label: eq-ch10-central-opt

   \begin{aligned}
   E_0(h) &= \frac{h^2}{6} M_3 + \frac{\eps M_0}{h} \\
   h^*_0 &= \left( \frac{3 \eps M_0}{M_3} \right)^{1/3}, \qquad E_0(h^*_0) = \frac{1}{2} M_3^{1/3} (3 \eps M_0)^{2/3}
   \end{aligned}

となる。:math:`h^* \approx \eps^{1/3} \approx 6 \times 10^{-6}`、最小の誤差は :math:`\eps^{2/3} \approx 4 \times 10^{-11}` 程度であり、約 10 桁が正しい。一般に、打ち切り誤差が :math:`O(h^p)` で、分子の引き算による丸め誤差が :math:`O(\eps/h^d)` の公式（:math:`d` は微分の階数）では、両者が釣り合う :math:`h^* \propto \eps^{1/(p+d)}` で誤差が最小になり、最小の誤差は :math:`O(\eps^{p/(p+d)})` である。:numref:`tab-ch10-opt` にまとめる。

.. list-table:: 差分公式の最適な刻み幅と最小の誤差（:math:`M_k` が 1 程度の場合の目安）
   :name: tab-ch10-opt
   :header-rows: 1
   :widths: 24 32 22 22

   * - 公式
     - 誤差の見積もり
     - 最適な刻み幅 :math:`h^*`
     - 最小の誤差
   * - 前進差分（:math:`p = 1`）
     - :math:`\dfrac{h}{2} M_2 + \dfrac{2\eps M_0}{h}`
     - :math:`\eps^{1/2} \approx 10^{-8}`
     - :math:`\eps^{1/2} \approx 10^{-8}`
   * - 中心差分（:math:`p = 2`）
     - :math:`\dfrac{h^2}{6} M_3 + \dfrac{\eps M_0}{h}`
     - :math:`\eps^{1/3} \approx 10^{-5}`
     - :math:`\eps^{2/3} \approx 10^{-11}`
   * - 4 次の中心差分（:math:`p = 4`）
     - :math:`\dfrac{h^4}{30} M_5 + \dfrac{3\eps M_0}{2h}`
     - :math:`\eps^{1/5} \approx 10^{-3}`
     - :math:`\eps^{4/5} \approx 10^{-13}`
   * - 2 階微分の中心差分（:math:`p = 2`）
     - :math:`\dfrac{h^2}{12} M_4 + \dfrac{4\eps M_0}{h^2}`
     - :math:`\eps^{1/4} \approx 10^{-4}`
     - :math:`\eps^{1/2} \approx 10^{-8}`

:numref:`fig-ch10-error-model` は、:math:`f(x) = \sin x` の :math:`x = 1` での前進差分と中心差分の誤差を、式 :eq:`eq-ch10-forward-total` と式 :eq:`eq-ch10-central-opt` の 2 つの項と重ねて描いたものである。:math:`h` が大きい側では打ち切り誤差の直線（傾き 1 と 2）に、小さい側では丸め誤差の直線（傾き :math:`-1`）に実測値が沿っている。丸め誤差の側で点がばらつくのは、:math:`\delta_1, \delta_2` が :math:`h` によって不規則に変わるためであり、見積もりはその上限を表している。

.. figure:: _generated/images/fig_ch10_error_model.svg
   :name: fig-ch10-error-model
   :width: 100%

   刻み幅と誤差の関係（:math:`f(x) = \sin x`、:math:`x = 1`）。縦線は式 :eq:`eq-ch10-forward-opt`、式 :eq:`eq-ch10-central-opt` の最適な刻み幅

理論の最適な刻み幅と、そこでの誤差の見積もり、実際の誤差は次のとおりである。いずれの公式でも、実際の誤差は見積もり以下に収まっている。

.. literalinclude:: _generated/outputs/finite_difference.txt
   :language: text
   :lines: 29-

各公式の誤差をまとめて描いたものが\ :numref:`fig-ch10-v-shape` である。どの差分公式でも誤差は V 字型になり、次数の高い公式ほど V 字の谷が深く、谷の位置が右（大きい :math:`h`）にずれる。高次の公式を使う利点は、打ち切り誤差の減りが速いことに加えて、丸め誤差が問題にならない大きな刻み幅で高い精度が得られることにある。:math:`h` が :math:`10^{-16}` に近づくと、:math:`x + h` が :math:`x` と区別できなくなり、どの公式も意味のある値を返さなくなる。図中の複素ステップ微分（:numref:`ch10-complex`）だけは V 字にならない。

.. figure:: _generated/images/fig_ch10_v_shape.svg
   :name: fig-ch10-v-shape
   :width: 85%

   各差分公式と複素ステップ微分の誤差（:math:`f(x) = \sin x`、:math:`x = 1`）。:math:`h \gtrsim 10^{-5}` では中心差分と複素ステップ微分の曲線が重なっている

2 階微分の中心差分では、分母が :math:`h^2` なので丸め誤差が :math:`1/h^2` で増え、V 字の左側の傾きが :math:`-2` になる（:numref:`fig-ch10-second-derivative`）。最適な刻み幅は :math:`\eps^{1/4} \approx 10^{-4}` と大きく、最小の誤差は :math:`\sqrt{\eps} \approx 10^{-8}` 程度にとどまる。微分方程式の差分法では :math:`h` が :math:`10^{-4}` より小さくなることはまれなので通常は問題にならないが、格子を極端に細かくした収束試験では、誤差がある所から減らなくなる原因になる。

.. figure:: _generated/images/fig_ch10_second_derivative.svg
   :name: fig-ch10-second-derivative
   :width: 85%

   2 階微分の中心差分の誤差（:math:`f(x) = \sin x`、:math:`x = 1`）

実用上の注意
^^^^^^^^^^^^

最適な刻み幅の式は :math:`M_k` を含むので、厳密には使えない（導関数が分からないから数値微分をしている）。実用上は、:math:`x` の大きさに合わせて :math:`h = \sqrt{\eps} \max(|x|, 1)`\ （前進差分）や :math:`h = \eps^{1/3} \max(|x|, 1)`\ （中心差分）とする経験則がよく使われる。:math:`x` が大きいときに :math:`h` を :math:`|x|` に比例させるのは、:math:`x + h` の計算の丸め誤差が :math:`|x|` に比例するためである。

もう 1 つの細かい注意として、:math:`x + h` を計算した時点で丸めが起き、実際の刻み幅は指定した :math:`h` とわずかに異なる。たとえば :math:`x = 1`、:math:`h = 10^{-8}` では、:math:`(x + h) - x` は :math:`h` と相対的に :math:`10^{-8}` 程度ずれる。これを避けるには、``xh = x + h`` を計算したあとに ``h = xh - x`` として、実際に表現できた刻み幅で割ればよい。:math:`h` を 2 のべき乗にとるのも同じ効果がある。

SciPy には ``scipy.differentiate.derivative`` があり、高次の中心差分（既定は 8 次）を刻み幅を縮めながら繰り返し計算し、誤差の推定値とともに返す。格子上のデータの微分には ``numpy.gradient`` を使う。

.. literalinclude:: ../examples/ch10_differentiation/scipy_derivative.py
   :language: python
   :pyobject: main
   :linenos:
   :caption: scipy_derivative.py（NumPy・SciPy の数値微分）

:download:`scipy_derivative.py をダウンロード <../examples/ch10_differentiation/scipy_derivative.py>`

.. literalinclude:: _generated/outputs/scipy_derivative.txt
   :language: text

``scipy.differentiate.derivative`` は 11 回の評価で :math:`10^{-14}` 程度の誤差を達成しており、:numref:`tab-ch10-opt` の 4 次の中心差分よりもさらに精度が高い。``numpy.gradient`` で :math:`x^3` を微分した結果では、内部の点の誤差は中心差分の打ち切り誤差 :math:`h^2 f'''/6 = h^2 = 0.01` に一致し、右端の誤差は ``edge_order=1``\ （1 次の片側差分）で 0.29 と大きく、``edge_order=2`` では式 :eq:`eq-ch10-onesided` の誤差 :math:`h^2 f'''/3 = 0.02` に下がる。

.. _ch10-richardson:

リチャードソン補外
------------------

中心差分の誤差は :math:`h^2` に比例する。:math:`h` を半分にすれば誤差は約 :math:`1/4` になる。誤差の「形」が分かっているなら、異なる :math:`h` での計算結果を組み合わせて、誤差の先頭の項を消去できるはずである。この考え方を\ **リチャードソン補外**\ （Richardson extrapolation）という。

一般に、ある量 :math:`A` を刻み幅 :math:`h` で近似した値 :math:`A(h)` が

.. math::

   A(h) = A + c\, h^p + O(h^q) \qquad (q > p)

と書けるとする。:math:`c` は :math:`h` によらない（未知の）定数である。:math:`h` と :math:`h/2` での値を並べると

.. math::

   A(h) = A + c\, h^p + O(h^q), \qquad A(h/2) = A + c\, \frac{h^p}{2^p} + O(h^q)

なので、2 番目の式を :math:`2^p` 倍して 1 番目の式を引けば :math:`c` の項が消える。

.. math::
   :label: eq-ch10-richardson

   R(h) = \frac{2^p A(h/2) - A(h)}{2^p - 1} = A + O(h^q)

同じ 2 つの式から、:math:`A(h/2)` の誤差の推定値も得られる。

.. math::
   :label: eq-ch10-richardson-est

   A(h/2) - A \approx \frac{A(h/2) - A(h)}{2^p - 1}

式 :eq:`eq-ch10-richardson-est` は、真の値 :math:`A` を知らなくても、2 つの近似値の差から誤差を見積もれることを示している。この見積もりは 11 章の適応型積分や、12 章の刻み幅の自動制御の基礎になる考え方である。

中心差分 :math:`D_0(h)` に :math:`p = 2` で適用すると、

.. math::

   \frac{4 D_0(h/2) - D_0(h)}{3} = \frac{-f(x+h) + 8 f(x+h/2) - 8 f(x-h/2) + f(x-h)}{6h}

となり、これは刻み幅 :math:`h/2` の 4 次の中心差分（式 :eq:`eq-ch10-central4`）そのものである。中心差分の誤差は :math:`h^2, h^4, h^6, \ldots` の偶数乗の級数なので、補外を繰り返せば :math:`h^4` の項、:math:`h^6` の項、… と順に消せる。:math:`T_{i,0} = D_0(h_0/2^i)` として、

.. math::
   :label: eq-ch10-richardson-table

   T_{i,j} = T_{i,j-1} + \frac{T_{i,j-1} - T_{i-1,j-1}}{4^j - 1} \qquad (j = 1, \ldots, i)

で表を作ると、:math:`T_{i,j}` の誤差は :math:`O(h^{2j+2})` になる。

.. literalinclude:: ../examples/ch10_differentiation/richardson.py
   :language: python
   :pyobject: richardson_table
   :linenos:
   :caption: richardson.py（リチャードソン補外の表）

:download:`richardson.py をダウンロード <../examples/ch10_differentiation/richardson.py>`

:math:`f(x) = \sin x`、:math:`x = 1`、:math:`h_0 = 0.4` での表の誤差は次のとおりである。

.. literalinclude:: _generated/outputs/richardson.txt
   :language: text

左の列（中心差分）では誤差が 1 行ごとに約 :math:`1/4` になるのに対し、補外した列では 1/16、1/64 と速く減る。最後の値の誤差は :math:`10^{-15}` 程度で、関数の評価は 10 回しか使っていない。中心差分を単独で使う場合は、:numref:`ch10-step`\ で見たとおり :math:`10^{-11}` 程度が限界である。補外では :math:`h` を小さくしないので、丸め誤差がほとんど増えないことが効いている。:numref:`fig-ch10-richardson` に表の各列の誤差を示す。

.. figure:: _generated/images/fig_ch10_richardson.svg
   :name: fig-ch10-richardson
   :width: 85%

   リチャードソン補外の表の各列の誤差（:math:`f(x) = \sin x`、:math:`x = 1`、:math:`h_0 = 0.8`）

リチャードソン補外が効くためには、:math:`h` が「漸近的な範囲」にあること、つまり誤差の展開の先頭の項が実際に支配的であることが必要である。:math:`h` が大きすぎると高次の項が無視できず、補外でかえって誤差が増えることがある。また、:math:`f` の滑らかさが足りず誤差の展開が仮定した形にならない場合（たとえば :math:`f` の高階の導関数が存在しない場合）は、補外しても次数は上がらない。補外の各段は誤差の推定を含むので、上の表のように隣り合う値の差を見て、補外が効いているかを確かめるとよい。

.. _ch10-complex:

複素ステップ微分
----------------

差分公式の限界は引き算による桁落ちにあった。引き算をせずに微分を求める方法の 1 つが\ **複素ステップ微分**\ （complex-step derivative）である。

:math:`f` が実数の :math:`x` で実数値をとる解析的な関数（複素数の引数でも計算でき、テイラー展開できる関数）であるとする。式 :eq:`eq-ch10-taylor` の :math:`h` を純虚数 :math:`ih` に置き換えると、

.. math::

   f(x + ih) = f(x) + ih f'(x) - \frac{h^2}{2} f''(x) - i \frac{h^3}{6} f'''(x) + \cdots

となる。:math:`f(x), f'(x), \ldots` はすべて実数なので、虚部をとると :math:`f` の奇数階の項だけが残る。

.. math::
   :label: eq-ch10-complex-step

   f'(x) = \frac{\operatorname{Im} f(x + ih)}{h} + \frac{h^2}{6} f'''(x) + O(h^4)

右辺の第 1 項が複素ステップ微分である。打ち切り誤差は中心差分と同じ :math:`O(h^2)` だが、引き算を含まないので桁落ちが起きない。:math:`\operatorname{Im} f(x + ih)` は :math:`h f'(x)` 程度の大きさの量として、それ自体が相対精度 :math:`\eps` 程度で計算される。したがって :math:`h` をいくらでも小さくでき、:math:`h = 10^{-20}` のように打ち切り誤差 :math:`h^2` が :math:`\eps` よりはるかに小さくなる刻み幅をとれば、導関数が計算機イプシロン程度の誤差で得られる。:numref:`fig-ch10-v-shape` で複素ステップ微分の曲線が V 字にならず、:math:`h < 10^{-8}` で誤差が 0（または :math:`10^{-16}` 程度）になっているのはこのためである。

.. literalinclude:: ../examples/ch10_differentiation/complex_step.py
   :language: python
   :pyobject: complex_step
   :linenos:
   :caption: complex_step.py（複素ステップ微分）

:download:`complex_step.py をダウンロード <../examples/ch10_differentiation/complex_step.py>`

スクワイア（Squire）とトラップ（Trapp）が用いた例 :math:`g(x) = e^x / \sqrt{\sin^3 x + \cos^3 x}` の :math:`x = 1.5` での微分で、中心差分と比較した結果を示す。

.. literalinclude:: _generated/outputs/complex_step.txt
   :language: text

中心差分は :math:`h = 10^{-6}` 付近で誤差が最小になり、:math:`h \le 10^{-16}` では :math:`x \pm h` が :math:`x` と区別できず導関数が 0 になってしまう（誤差が :math:`g'(1.5)` そのものになる）。複素ステップ微分は :math:`h = 10^{-8}` 以下で誤差がほぼ 0 になり、:math:`h = 10^{-300}` でも正しい値を返す。

複素ステップ微分を使うには、次の条件を満たす必要がある。

- 関数のコードが複素数の引数を受け付けること。Python の ``math`` モジュールの関数は複素数を受け付けないので、``cmath`` や NumPy の関数を使う。
- 計算の途中で複素数を実数に変える操作をしないこと。``abs``\ （複素数では絶対値 :math:`|z|` になり解析的でない）、複素共役、実部だけを取り出す操作、大小比較による場合分けなどは、虚部に乗っている微分の情報を壊す。たとえば :math:`|x|` は ``x if x.real >= 0 else -x`` のように書き直す必要がある。
- 関数が解析的であること。区分的に定義された関数でも、評価点を含む区間で解析的であればよい。

計算量の面では、複素数の演算は実数の演算の数倍の手間がかかるが、関数の評価は 1 回で済む。1 回の評価で 1 つの方向の微分が求まる点は、次の節の前進モードの自動微分と同じである。実際、複素ステップ微分は :math:`\varepsilon^2 = 0` を :math:`i^2 h^2 = -h^2 \approx 0` で近似した自動微分と見なすことができる。

.. _ch10-autodiff:

自動微分の考え方（前進モードと双対数）
--------------------------------------

これまでの方法は、関数を「中身の分からない箱」として扱い、関数値だけから微分を推定した。これに対し\ **自動微分**\ （automatic differentiation）は、関数を計算するプログラムが四則演算と初等関数（:math:`\sin`、:math:`\exp` など）の組み合わせでできていることを利用し、各演算に微分の規則（和・積・商の微分と連鎖律）を適用しながら、関数値と同時に微分係数を計算する。微分の規則は厳密なので、打ち切り誤差は無く、誤差は関数値の計算と同程度の丸め誤差だけである。記号微分（数式処理で導関数の式を作る方法）とも異なり、式を組み立てるのではなく、数値を流しながら計算する。

双対数
^^^^^^

自動微分の前進モード（forward mode）は、**双対数**\ （dual number）を使うと簡潔に実装できる。双対数は :math:`a + b\varepsilon` の形の数で、:math:`\varepsilon` は :math:`\varepsilon \neq 0` かつ :math:`\varepsilon^2 = 0` を満たす記号である（:math:`\varepsilon` は計算機イプシロン :math:`\eps` とは無関係である）。双対数どうしの演算は次のようになる。

.. math::

   \begin{aligned}
   (a + b\varepsilon) + (c + d\varepsilon) &= (a + c) + (b + d)\varepsilon \\
   (a + b\varepsilon)(c + d\varepsilon) &= ac + (ad + bc)\varepsilon \\
   \frac{a + b\varepsilon}{c + d\varepsilon} &= \frac{a}{c} + \frac{bc - ad}{c^2}\varepsilon
   \end{aligned}

:math:`\varepsilon` の係数の部分は、和・積・商の微分の規則とまったく同じ形をしている。また、テイラー展開で :math:`\varepsilon^2` 以降の項が消えることから、解析的な関数 :math:`f` について

.. math::
   :label: eq-ch10-dual

   f(a + b\varepsilon) = f(a) + f'(a)\, b\, \varepsilon

が成り立つ。:math:`b = 1` として :math:`x + \varepsilon` を関数に入れると、結果の実部が :math:`f(x)`、:math:`\varepsilon` の係数が :math:`f'(x)` になる。関数が合成関数 :math:`f(g(x))` なら、:math:`g(x + \varepsilon) = g(x) + g'(x)\varepsilon` を :math:`f` に入れて :math:`f(g(x)) + f'(g(x)) g'(x) \varepsilon` となり、連鎖律が自動的に適用される。

Python では、演算子を定義したクラスで双対数を表せる。``val`` が値、``der`` が :math:`\varepsilon` の係数（微分係数）である。

.. literalinclude:: ../examples/ch10_differentiation/dual_number.py
   :language: python
   :pyobject: Dual
   :linenos:
   :caption: dual_number.py（双対数のクラス）

初等関数は式 :eq:`eq-ch10-dual` に従って定義し、微分したい点で微分係数 1 の双対数を作って関数に渡す。

.. literalinclude:: ../examples/ch10_differentiation/dual_number.py
   :language: python
   :lines: 61-75
   :linenos:
   :caption: dual_number.py（初等関数の例）

.. literalinclude:: ../examples/ch10_differentiation/dual_number.py
   :language: python
   :pyobject: derivative
   :linenos:
   :caption: dual_number.py（自動微分）

:download:`dual_number.py をダウンロード <../examples/ch10_differentiation/dual_number.py>`

:math:`h(x) = x^2 \sin x / (1 + e^{-x}) + \log(1 + x^2)` の微分と、反復で平方根を求めるプログラム（バビロニア法 :math:`x_{k+1} = (x_k + a/x_k)/2` を 6 回反復する関数）の :math:`a` についての微分を計算した結果を示す。

.. literalinclude:: _generated/outputs/dual_number.txt
   :language: text

自動微分の結果は、手で微分した導関数と最後の桁まで一致する（差は :math:`\eps` 程度）。反復を含むプログラムでも、ループの各回の演算に微分の規則が適用されるので、微分係数が求まる。ここでは反復が収束しているので、得られた微分は :math:`\sqrt{a}` の導関数 :math:`1/(2\sqrt{a})` と一致している。ただし、自動微分が微分するのは「プログラム」であって「数学的な関数」ではない点に注意する。反復が収束していない場合や、``if`` 文で分岐する点の近くでは、プログラムの微分が意図した関数の微分と一致するとは限らない。

前進モードと後退モード
^^^^^^^^^^^^^^^^^^^^^^

前進モードでは、1 回の計算で 1 つの入力変数（または 1 つの方向）についての微分が求まる。入力が :math:`n` 個の関数 :math:`f: \mathbb{R}^n \to \mathbb{R}` の勾配を求めるには、:math:`n` 回の計算が必要になり、これは差分公式で勾配を求める場合と同じ回数である。入力が多く出力が 1 つの関数（機械学習の損失関数や最適化の目的関数）では、計算を記録しておき出力から入力に向かって連鎖律を逆にたどる\ **後退モード**\ （reverse mode）が使われる。後退モードでは、:math:`n` によらず関数の計算の定数倍の手間で勾配全体が求まる。深層学習の誤差逆伝播法は後退モードの自動微分である。実務では、JAX や PyTorch などのライブラリが両方のモードを提供している。:ref:`15 章 <ch15>`\ の最適化では勾配を使うので、勾配が手で求められないときは自動微分が有力な選択肢になる。

.. list-table:: 微分を求める方法の比較
   :name: tab-ch10-methods
   :header-rows: 1
   :widths: 20 25 25 30

   * - 方法
     - 精度
     - 必要なもの
     - 注意点
   * - 差分公式
     - 中心差分で約 10 桁
     - 関数値だけ
     - 刻み幅の選択が必要
   * - リチャードソン補外
     - 13〜15 桁
     - 関数値だけ
     - 関数が十分に滑らかであること
   * - 複素ステップ微分
     - 約 16 桁
     - 複素数で計算できるコード
     - ``abs`` などを書き換える必要がある
   * - 自動微分
     - 約 16 桁
     - 演算を追跡できるコード（ライブラリ）
     - プログラムの微分であり、分岐に注意

.. _ch10-noisy:

ノイズのあるデータの微分
------------------------

これまでは、関数を任意の点で精度よく評価できると仮定してきた。実験や観測で得たデータを微分する場合は事情が異なる。データ :math:`y_i = f(x_i) + e_i` には測定のノイズ :math:`e_i` が含まれ、その大きさ（標準偏差 :math:`\sigma`）は計算機イプシロンよりはるかに大きい。また、データの間隔 :math:`\Delta x` は測定で決まっており、自由に小さくはできない。

差分はノイズを増幅する
^^^^^^^^^^^^^^^^^^^^^^

間隔 :math:`h` の中心差分を :math:`y_i` に適用すると、

.. math::

   \frac{y_{i+1} - y_{i-1}}{2h} = \frac{f(x_{i+1}) - f(x_{i-1})}{2h} + \frac{e_{i+1} - e_{i-1}}{2h}

となる。第 2 項がノイズの寄与であり、:math:`e_i` が互いに独立で標準偏差 :math:`\sigma` なら、その標準偏差は :math:`\sqrt{2}\sigma/(2h) = \sigma/(\sqrt{2} h)` である。ノイズは :math:`1/h` 倍に増幅される。:numref:`ch10-step`\ の丸め誤差と同じ構造であり、:math:`\eps |f|` が :math:`\sigma` に置き換わったと考えればよい。したがって、打ち切り誤差 :math:`h^2 |f'''| / 6` との和を最小にする最適な間隔は :math:`h^* \propto \sigma^{1/3}` であり、:math:`\sigma` が大きいほど :math:`h` を大きくとらなければならない。微分は「高い周波数の成分を強調する」演算であり、ノイズの多くは高い周波数の成分なので、増幅されるのは避けられない。

:math:`y = \sin x + e`\ （:math:`\sigma = 0.01`、:math:`[0, 2\pi]` に 201 点）のデータで実験した結果を示す。

.. literalinclude:: _generated/outputs/noisy_derivative.txt
   :language: text

データの値の誤差は :math:`0.01`\ （1 % 程度）にすぎないのに、隣の点との中心差分（``numpy.gradient`` と同じ）で求めた導関数の誤差は 0.2 であり、導関数の振幅 1 の 20 % に達する。実測の誤差は理論値 :math:`\sigma/(\sqrt{2}h)` とよく一致している。差を取る間隔を 10 倍の :math:`h = 0.314` に広げると、ノイズの寄与は 1/10 になり、誤差は 0.024 まで下がる。ただし、:math:`h` を広げすぎると今度は打ち切り誤差が増える。

平滑化してから微分する
^^^^^^^^^^^^^^^^^^^^^^

より良い方法は、ノイズを取り除く（平滑化する）操作と微分を組み合わせることである。代表的な方法を挙げる。

- **サビツキー・ゴレイ法**\ （Savitzky–Golay filter）: 各点のまわりの窓（例えば 31 点）のデータに低次の多項式を最小二乗法で当てはめ（:ref:`9 章 <ch09>`）、その多項式の微分を中心の点での値とする。窓の中の点の重み付きの和として計算でき、``scipy.signal.savgol_filter`` に ``deriv=1`` を指定すれば導関数が得られる。
- **平滑化スプライン**\ （smoothing spline）: データへの当てはまりの良さと、曲線の滑らかさ（2 階微分の 2 乗の積分）の重み付きの和を最小にするスプラインを求め、それを微分する。``scipy.interpolate.make_smoothing_spline`` は、2 つの重みの比を一般化交差検証で自動的に選ぶ。8 章の補間スプラインはデータ点を必ず通るのでノイズまで再現してしまうが、平滑化スプラインはデータ点を通らない。
- **モデルの当てはめ**: データが従う関数の形（物理法則など）が分かっているなら、``scipy.optimize.curve_fit`` などでパラメータを推定し、当てはめた関数を解析的に微分するのがもっとも精度がよい。

上の結果では、サビツキー・ゴレイ法と平滑化スプラインの誤差はそれぞれ 0.020 と 0.017 であり、隣の点との中心差分より 1 桁小さい。:numref:`fig-ch10-noisy` に、データと各方法で求めた導関数を示す。

.. literalinclude:: ../examples/ch10_differentiation/noisy_derivative.py
   :language: python
   :pyobject: savgol_derivative
   :linenos:
   :caption: noisy_derivative.py（サビツキー・ゴレイ法による微分）

.. literalinclude:: ../examples/ch10_differentiation/noisy_derivative.py
   :language: python
   :pyobject: spline_derivative
   :linenos:
   :caption: noisy_derivative.py（平滑化スプラインによる微分）

:download:`noisy_derivative.py をダウンロード <../examples/ch10_differentiation/noisy_derivative.py>`

.. figure:: _generated/images/fig_ch10_noisy.svg
   :name: fig-ch10-noisy
   :width: 85%

   ノイズを含むデータ（上）と、各方法で求めた導関数（下）。灰色の線は隣の点との中心差分

平滑化の強さ（窓の幅や多項式の次数、スプラインの滑らかさの重み）は、ノイズの除去と信号の保存のトレードオフを決める。強く平滑化しすぎると、本来の鋭い変化まで丸められて導関数が小さく見積もられる。差分の刻み幅の選び方と同じく、「誤差を減らす操作が別の誤差を増やす」構造である。データの両端では窓が片側に寄るため誤差が大きくなりやすい点にも注意する。

まとめ
------

- 差分公式の打ち切り誤差はテイラー展開で求まる。前進差分・後退差分は :math:`O(h)`、中心差分と 2 階微分の中心差分 :math:`(f(x+h) - 2f(x) + f(x-h))/h^2` は :math:`O(h^2)` である。一般の公式は未定係数法で導ける。
- 差分商の分子の引き算は桁落ちを起こし、丸め誤差は :math:`\eps/h^d` に比例して増える。打ち切り誤差との和は V 字型になり、最適な刻み幅は前進差分で :math:`\sqrt{\eps}`、中心差分で :math:`\eps^{1/3}` 程度、到達できる精度はそれぞれ約 8 桁、約 10 桁である。
- リチャードソン補外は、誤差の形 :math:`c h^p` を利用して異なる刻み幅の結果を組み合わせ、誤差の先頭の項を消す。2 つの近似値の差から誤差を推定する手段にもなる。
- 複素ステップ微分は引き算を含まないので桁落ちが無く、:math:`h` を極端に小さくして計算機イプシロン程度の精度で 1 階微分が求まる。関数のコードが複素数を扱える必要がある。
- 自動微分は、プログラムの各演算に微分の規則を適用して微分係数を厳密に（丸め誤差の範囲で）計算する。前進モードは双対数で実装でき、勾配が必要な場面では後退モードが使われる。
- ノイズを含むデータを差分すると、ノイズが :math:`1/h` 倍に増幅される。平滑化（サビツキー・ゴレイ法、平滑化スプライン）やモデルの当てはめをしてから微分する。

確認問題
--------

.. _ex-ch10-1:

**問 10.1**\ （計算・導出）片側の 3 点 :math:`x, x+h, x+2h` での関数値を使う式 :eq:`eq-ch10-onesided` を、未定係数法（式 :eq:`eq-ch10-undetermined`）で導け。また、打ち切り誤差の先頭の項が :math:`-(h^2/3) f'''(x)` であることを示せ。:ref:`→ 解答 <ans-ch10-1>`

.. _ex-ch10-2:

**問 10.2**\ （計算・導出）中心差分の誤差の見積もり :math:`E_0(h) = h^2 M_3 / 6 + \eps M_0 / h` から、最適な刻み幅 :math:`h^*_0` と最小の誤差 :math:`E_0(h^*_0)`\ （式 :eq:`eq-ch10-central-opt`）を導け。また、:math:`f(x) = e^x`、:math:`x = 0` の場合の :math:`h^*_0` の値を求めよ。:ref:`→ 解答 <ans-ch10-2>`

.. _ex-ch10-3:

**問 10.3**\ （考察）関数 :math:`f(x) = |x| x` のコードを ``def f(x): return abs(x) * x`` と書いて、:math:`x = 1` で複素ステップ微分を計算すると、正しい値 2 が得られない。理由を説明し、正しく計算できるようにコードを直せ。:ref:`→ 解答 <ans-ch10-3>`

.. _ex-ch10-4:

**問 10.4**\ （実装）双対数による自動微分を使って、導関数を手で求めずにニュートン法（:ref:`4 章 <ch04>`）を実行するプログラムを作れ。方程式 :math:`x \cos x - e^{-x} = 0` を初期値 :math:`x_0 = 0.5` から解き、2 次収束していることを確かめよ。:ref:`→ 解答 <ans-ch10-4>`

.. _ex-ch10-5:

**問 10.5**\ （実装）\ :math:`y = \sin x + e`\ （:math:`\sigma = 0.01`、:math:`[0, 2\pi]` に 2001 点）のデータについて、差を取る点の間隔 :math:`h = k \Delta x` を変えながら中心差分の誤差（二乗平均平方根）を計算し、誤差が最小になる :math:`h` を求めよ。それを、打ち切り誤差とノイズの寄与から求めた理論上の最適な :math:`h` と比べよ。:ref:`→ 解答 <ans-ch10-5>`
