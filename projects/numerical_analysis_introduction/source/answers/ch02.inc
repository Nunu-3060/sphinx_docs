.. _ans-ch02:

浮動小数点数と誤差
------------------

.. _ans-ch02-1:

**問 2.1**\ （:ref:`問題に戻る <ex-ch02-1>`）

単精度の仮数はケチ表現の 1 を含めて :math:`p = 24` 桁である。

- 計算機イプシロン: :math:`\eps = 2^{1-p} = 2^{-23} \approx 1.1921 \times 10^{-7}`
- 単位丸め誤差: :math:`u = \eps/2 = 2^{-24} \approx 5.96 \times 10^{-8}`
- 最大の有限の数: 指数部 :math:`E = 254`\ （255 は無限大・NaN に使う）で指数は :math:`254 - 127 = 127`、仮数はすべて 1 なので :math:`(2 - 2^{-23}) \times 2^{127} \approx 3.4028 \times 10^{38}`
- 最小の正の正規化数: :math:`E = 1` で :math:`2^{1-127} = 2^{-126} \approx 1.1755 \times 10^{-38}`
- 最小の正の非正規化数: :math:`0.00\ldots01 \times 2^{-126} = 2^{-23} \times 2^{-126} = 2^{-149} \approx 1.4013 \times 10^{-45}`

いずれも本文の ``np.finfo(np.float32)`` の値（eps 1.1921e-07、max 3.4028e+38、smallest_normal 1.1755e-38、smallest_subnormal 1.4013e-45）と一致する。倍精度でも同じ考え方で、:math:`\eps = 2^{-52}`、最大の数 :math:`(2 - 2^{-52}) \times 2^{1023}`、最小の正規化数 :math:`2^{-1022}`、最小の非正規化数 :math:`2^{-1074}` となる。

.. _ans-ch02-2:

**問 2.2**\ （:ref:`問題に戻る <ex-ch02-2>`）

小数を 2 進数に直すには、2 倍して整数部分を取り出す操作を繰り返す。:math:`0.1 \to 0.2\ (0) \to 0.4\ (0) \to 0.8\ (0) \to 1.6\ (1) \to 1.2\ (1) \to 0.4\ (0) \to \cdots` となり（括弧内が取り出した桁）、小数部分が :math:`0.4` に戻った後は「0, 0, 1, 1」が繰り返す。したがって :math:`0.1 = 0.0\,0011\,0011\,0011\ldots_{(2)}` であり、有限桁では表せない。分母 10 が 2 以外の素因数 5 を持つことが原因で、分母が 2 のべき乗の有理数だけが有限桁の 2 進小数になる。

``0.1``、``0.2``、``0.3`` はそれぞれ最も近い倍精度の数に丸められ、:math:`\mathrm{fl}(0.1) = 0.1 + 5.55 \times 10^{-18}`、:math:`\mathrm{fl}(0.2) = 0.2 + 1.11 \times 10^{-17}`、:math:`\mathrm{fl}(0.3) = 0.3 - 1.11 \times 10^{-17}` である（いずれも近似値）。:math:`\mathrm{fl}(0.1) + \mathrm{fl}(0.2)` の正確な値は :math:`0.3 + 1.67 \times 10^{-17}` で、これは隣り合う 2 つの倍精度の数 :math:`\mathrm{fl}(0.3)` と :math:`0.30000000000000004\ldots` のちょうど中間にある（``fractions.Fraction`` で確かめられる）。偶数側に丸める規則によって後者が選ばれるので、結果は :math:`\mathrm{fl}(0.3)` と 1 単位（:math:`5.55 \times 10^{-17}`）異なり、``==`` は ``False`` を返す。

浮動小数点数の計算結果は、数学的に等しくても最後の数ビットが異なり得るので、``==`` ではなく許容誤差を指定して比較する。量の大きさに合わせて相対許容誤差と絶対許容誤差を決め、``math.isclose(a, b, rel_tol=1e-12, abs_tol=...)`` や ``np.isclose(a, b, rtol=..., atol=...)`` で :math:`|a - b| \le \mathrm{atol} + \mathrm{rtol}\,|b|` を判定するのがよい。

.. _ans-ch02-3:

**問 2.3**\ （:ref:`問題に戻る <ex-ch02-3>`）

分子と分母に :math:`\sqrt{x + 1} + \sqrt{x}` を掛けると

.. math::

   \sqrt{x + 1} - \sqrt{x} = \frac{(x + 1) - x}{\sqrt{x + 1} + \sqrt{x}} = \frac{1}{\sqrt{x + 1} + \sqrt{x}}

となり、引き算が無くなる（分子の :math:`(x + 1) - x = 1` は式の上で計算済みである）。

.. literalinclude:: ../examples/exercises/ex02_3_sqrt_difference.py
   :language: python
   :pyobject: diff_stable
   :linenos:
   :caption: ex02_3_sqrt_difference.py（変形した式）

:download:`ex02_3_sqrt_difference.py をダウンロード <../examples/exercises/ex02_3_sqrt_difference.py>`

実行結果は次のとおりである。

.. literalinclude:: _generated/outputs/ex02_3_sqrt_difference.txt
   :language: text

そのまま計算した場合（naive）の相対誤差はおよそ :math:`x` に比例して増え、:math:`x = 10^{14}` で 3 桁弱、:math:`x = 10^{16}` では :math:`x + 1` が :math:`x` に丸められて結果が 0 になる。:math:`\sqrt{x}` の絶対誤差は :math:`u\sqrt{x}` 程度であり、それを結果の大きさ :math:`1/(2\sqrt{x})` で割ると相対誤差は :math:`2ux` 程度になるからである。変形した式の相対誤差はどの :math:`x` でも :math:`u` 程度にとどまる。

.. _ans-ch02-4:

**問 2.4**\ （:ref:`問題に戻る <ex-ch02-4>`）

0.1 は 2 進数で正確に表せないので、``t += 0.1`` を 10 回繰り返した結果は 1.0 ではなく ``0.9999999999999999`` になる（本文の ``naive_sum([0.1] * 10)`` の結果と同じ）。``t != 1.0`` は常に真のままなので、ループは終了せず、``t`` は 1 を通り過ぎて増え続ける。

対策は 2 つある。第一に、浮動小数点数の等号で終了を判定せず、ステップ数を整数で数える。第二に、時刻を足し込みで更新せず、整数の添字から毎回計算する。

.. code-block:: python
   :linenos:

   dt = 0.1
   n = round(1.0 / dt)  # ステップ数（整数）
   for i in range(1, n + 1):
       t = i * dt  # 足し込まずに毎回計算する
       ...

``t += dt`` を :math:`n` 回繰り返すと、:numref:`ch02-propagation`\ で見たように丸め誤差が最大で :math:`n` に比例して積み重なる。一方、``t = i * dt`` は 1 回の掛け算なので、誤差は :math:`\mathrm{fl}(\Delta t)` の表現誤差を含めても相対誤差 :math:`2u` 程度で、ステップ数によらない。終了時刻をちょうど 1 にしたい場合は ``np.linspace(0.0, 1.0, n + 1)`` で時刻の配列を作るのもよい。

.. _ans-ch02-5:

**問 2.5**\ （:ref:`問題に戻る <ex-ch02-5>`）

3 つの方法を実装したプログラムの 1 パス公式とウェルフォード法の部分を示す。

.. literalinclude:: ../examples/exercises/ex02_5_variance.py
   :language: python
   :pyobject: variance_welford
   :linenos:
   :caption: ex02_5_variance.py（ウェルフォード法）

:download:`ex02_5_variance.py をダウンロード <../examples/exercises/ex02_5_variance.py>`

実行結果は次のとおりである。

.. literalinclude:: _generated/outputs/ex02_5_variance.txt
   :language: text

1 パス公式は、ずらす量（shift）が :math:`10^6` で 3 桁、:math:`10^8` では 0、:math:`10^{10}` では負の値という明らかに誤った結果になる。データの平均を :math:`m`、分散を :math:`\sigma^2` とすると、:math:`\frac{1}{n}\sum x_i^2 \approx m^2 + \sigma^2` と :math:`\bar{x}^2 \approx m^2` はどちらも :math:`m^2` 程度の大きさで、その差 :math:`\sigma^2` を求めるので桁落ちが起きる。それぞれに相対誤差 :math:`u` 程度の誤差があるので、結果の誤差は :math:`u m^2` 程度になり、:math:`m = 10^8` では :math:`u m^2 \approx 10^{0}` と、分散そのものと同じ大きさになる。

2 パス公式は、先に平均を引いて偏差 :math:`x_i - \bar{x}` を作るので、大きな数どうしの引き算は各データについて 1 回だけで済み、:math:`10^{10}` ずらしても 7 桁程度正しい（残る誤差は、:math:`x_i` そのものを格納するときに :math:`u \times 10^{10} \approx 10^{-6}` 程度の丸め誤差が入るためである）。ウェルフォード法は、平均と偏差の 2 乗和を逐次更新する方法で、データを 1 回読むだけで 2 パス公式に近い精度が得られる。データが大量で 2 回読めない場合（ストリーミング）に使う。

教訓は、:math:`\frac{1}{n}\sum x_i^2 - \bar{x}^2` の形の公式は数学的には正しくても、数値計算では使ってはならないということである。NumPy の ``np.var`` は 2 パスの方法で計算している。
