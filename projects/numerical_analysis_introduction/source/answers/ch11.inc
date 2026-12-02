.. _ans-ch11:

数値積分
--------

.. _ans-ch11-1:

**問 11.1**\ （:ref:`問題に戻る <ex-ch11-1>`）

区間 :math:`[-1, 1]` では :math:`m = 0` で、:math:`S = \tfrac{2}{6}(f(-1) + 4 f(0) + f(1)) = \tfrac{1}{3}(f(-1) + 4 f(0) + f(1))` である。

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - :math:`f(x)`
     - :math:`S`
     - :math:`\int_{-1}^{1} f(x)\,dx`
   * - :math:`1`
     - :math:`\tfrac{1}{3}(1 + 4 + 1) = 2`
     - :math:`2`
   * - :math:`x`
     - :math:`\tfrac{1}{3}(-1 + 0 + 1) = 0`
     - :math:`0`
   * - :math:`x^2`
     - :math:`\tfrac{1}{3}(1 + 0 + 1) = \tfrac{2}{3}`
     - :math:`\tfrac{2}{3}`
   * - :math:`x^3`
     - :math:`\tfrac{1}{3}(-1 + 0 + 1) = 0`
     - :math:`0`
   * - :math:`x^4`
     - :math:`\tfrac{1}{3}(1 + 0 + 1) = \tfrac{2}{3}`
     - :math:`\tfrac{2}{5}`

3 次までは一致し、:math:`x^4` で初めて :math:`S - I = 2/3 - 2/5 = 4/15` の誤差が出る。式 :eq:`eq-ch11-basic-errors` では :math:`b - a = 2`、:math:`f^{(4)} = 24` なので、:math:`\tfrac{2^5}{2880} \cdot 24 = \tfrac{768}{2880} = \tfrac{4}{15}` となり一致する（:math:`x^4` では :math:`f^{(6)}` 以降が 0 なので、誤差の展開の第 1 項だけで厳密に表される）。積分は線形なので、1、:math:`x`、:math:`x^2`、:math:`x^3` を厳密に積分できれば、3 次以下の任意の多項式を厳密に積分できる。

.. _ans-ch11-2:

**問 11.2**\ （:ref:`問題に戻る <ex-ch11-2>`）

条件は次の 4 本である。

.. math::

   \begin{aligned}
   w_1 + w_2 &= 2, & w_1 x_1 + w_2 x_2 &= 0, \\
   w_1 x_1^2 + w_2 x_2^2 &= \tfrac{2}{3}, & w_1 x_1^3 + w_2 x_2^3 &= 0
   \end{aligned}

2 番目の式に :math:`x_1^2` を掛けて 4 番目から引くと :math:`w_2 x_2 (x_2^2 - x_1^2) = 0` である。:math:`w_2 = 0` や :math:`x_2 = 0` では 2 点の公式にならないので、:math:`x_2^2 = x_1^2`、:math:`x_1 \ne x_2` より :math:`x_2 = -x_1` である。2 番目の式から :math:`(w_1 - w_2) x_1 = 0` なので :math:`w_1 = w_2 = 1`、3 番目の式から :math:`2 x_1^2 = 2/3`、すなわち :math:`x_{1,2} = \mp 1/\sqrt{3}` を得る。一方、:math:`P_2(x) = (3x^2 - 1)/2 = 0` の根も :math:`x = \pm 1/\sqrt{3}` であり、節点が一致する。重み 1, 1 も ``leggauss(2)`` の出力（本文の ``gauss_legendre.py`` の実行結果）と一致する。2 点で 3 次まで厳密という、:numref:`ch11-gauss`\ の :math:`2n - 1` 次の結果の最も簡単な例である。

.. _ans-ch11-3:

**問 11.3**\ （:ref:`問題に戻る <ex-ch11-3>`）

ロンバーグ積分は、台形則の誤差が :math:`c_1 h^2 + c_2 h^4 + \cdots`\ （係数は :math:`h` によらない）という形であることを前提に、:math:`h^2, h^4, \ldots` の項を順に消す。

- :math:`e^x` は何回でも微分でき、オイラー・マクローリンの公式の各係数 :math:`f^{(2k-1)}(1) - f^{(2k-1)}(0) = e - 1` が有限なので、前提がそのまま成り立つ。補外の各段で誤差の次数が 2 ずつ上がり、急速に収束する。
- :math:`\sqrt{x}` は :math:`x = 0` で :math:`f'(x) = 1/(2\sqrt{x})` が発散するので、公式の係数 :math:`f'(1) - f'(0)` が定義されない。実際の誤差は :math:`h^{3/2}` に比例する項（とその後の :math:`h^2` などの項）を含む。補外は :math:`h^2` の項を消すように係数を選ぶので、先頭の :math:`h^{3/2}` の項は消えずに残り、次数は上がらない（係数がわずかに変わるだけである）。
- :math:`e^{\cos x}` を 1 周期にわたって積分すると、すべての :math:`k` で :math:`f^{(2k-1)}(2\pi) = f^{(2k-1)}(0)` なので、:math:`c_k` がすべて 0 である。台形則そのものが指数関数的に収束しており、消すべき :math:`h^{2k}` の項が存在しない。補外は台形則の値の線形結合で、粗い刻み幅の（精度の低い）値を混ぜることになるので、同じ評価回数の台形則より精度はむしろ下がる。例えば 16 点の台形則の誤差は 0（丸め誤差の水準）だが、16 点と 8 点の値から 1 段補外した値の誤差は :math:`4 \times 10^{-7}` 程度になる。

.. _ans-ch11-4:

**問 11.4**\ （:ref:`問題に戻る <ex-ch11-4>`）

:math:`n` を 4 倍ずつ増やし、誤差の比の :math:`\log_4` から次数を求める。

.. literalinclude:: ../examples/exercises/ex11_4_sqrt_order.py
   :language: python
   :pyobject: main
   :linenos:
   :caption: ex11_4_sqrt_order.py（sqrt(x) の積分の収束次数）

:download:`ex11_4_sqrt_order.py をダウンロード <../examples/exercises/ex11_4_sqrt_order.py>`

.. literalinclude:: _generated/outputs/ex11_4_sqrt_order.txt
   :language: text

どちらの公式も次数は 1.5 に近づく。理論の次数 2 と 4 は、:math:`f''`\ （シンプソン則では :math:`f^{(4)}`）が区間で有界であることを前提にしていたが、:math:`\sqrt{x}` では :math:`f''(x) = -x^{-3/2}/4` が :math:`x = 0` で発散する。誤差を小区間ごとに見ると、:math:`x = 0` を含む最初の小区間 :math:`[0, h]` では、台形則の値 :math:`h\sqrt{h}/2` と積分値 :math:`\tfrac{2}{3}h^{3/2}` の差が :math:`h^{3/2}/6` であり、これが :math:`h^{3/2}` に比例する。他の小区間の誤差は :math:`h^3 |f''(x)| \propto h^3 x^{-3/2}` で、:math:`x` が :math:`h` 程度の所の小区間が同じく :math:`h^{3/2}` 程度の寄与をする。全体の誤差は特異点の近くの寄与で決まるので、公式の次数をいくら上げても :math:`O(h^{3/2})` から改善しない。:numref:`ch11-singular`\ の変数変換（例えば :math:`x = t^2` で :math:`\int_0^1 2t^2\,dt`）を使えば被積分関数が滑らかになり、本来の次数が回復する。

.. _ans-ch11-5:

**問 11.5**\ （:ref:`問題に戻る <ex-ch11-5>`）

1 次元の節点と重みを :math:`[0, 1]` に変換し、2 次元の重みを 1 次元の重みの積（外積）として作る。

.. literalinclude:: ../examples/exercises/ex11_5_gauss_2d.py
   :language: python
   :pyobject: gauss_2d_exp_xy
   :linenos:
   :caption: ex11_5_gauss_2d.py（テンソル積のガウス・ルジャンドル公式）

:download:`ex11_5_gauss_2d.py をダウンロード <../examples/exercises/ex11_5_gauss_2d.py>`

.. literalinclude:: _generated/outputs/ex11_5_gauss_2d.txt
   :language: text

:math:`e^{xy}` は滑らかなので、:math:`n` を 1 増やすごとに誤差が約 3 桁ずつ減り、:math:`n = 6`\ （36 点）で丸め誤差の水準に達する。厳密値は、内側の積分 :math:`\int_0^1 e^{xy}\,dx = (e^y - 1)/y` を :math:`y` について積分した :math:`\int_0^1 (e^y - 1)/y\,dy = \mathrm{Ei}(1) - \gamma` から求めた（``scipy.special.expi`` と ``numpy.euler_gamma``）。``dblquad`` も丸め誤差の水準の結果を返すが、``quad`` を入れ子にしているので、評価回数を数えると 441 回（内側・外側とも 21 点のガウス・クロンロッド公式）であった。滑らかな被積分関数で次元が低ければ、テンソル積のガウス公式は少ない評価回数で非常に高い精度を与える。ただし :numref:`ch11-multiple`\ で見たように、次元が上がると評価回数 :math:`n^d` が急増する。
