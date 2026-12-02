.. _ans-ch14:

偏微分方程式と差分法
--------------------

.. _ans-ch14-1:

**問 14.1**\ （:ref:`問題に戻る <ex-ch14-1>`）

:math:`u_j^n = G^n e^{\mathrm{i} j\theta}` を代入して :math:`G^n e^{\mathrm{i} j\theta}` で割ると

.. math::

   G = \frac{e^{\mathrm{i}\theta} + e^{-\mathrm{i}\theta}}{2} - \frac{\nu}{2}\,(e^{\mathrm{i}\theta} - e^{-\mathrm{i}\theta}) = \cos\theta - \mathrm{i}\,\nu\sin\theta

となる。したがって

.. math::

   |G|^2 = \cos^2\theta + \nu^2 \sin^2\theta = 1 - (1 - \nu^2)\sin^2\theta

である。:math:`|\nu| \le 1` なら :math:`1 - \nu^2 \ge 0` なのですべての :math:`\theta` で :math:`|G| \le 1` となる。:math:`|\nu| > 1` なら :math:`\theta = \pi/2` で :math:`|G| = |\nu| > 1` となり不安定である。よって安定条件は :math:`|\nu| \le 1` である。中心差分の FTCS との違いは、:math:`u_j^n` を両隣の平均 :math:`(u_{j+1}^n + u_{j-1}^n)/2` で置き換えた点だけであり、この置き換えが減衰を生んで安定化している。

修正方程式を求めるため、スキームを

.. math::

   \frac{u_j^{n+1} - u_j^n}{\Delta t} + c\,\frac{u_{j+1}^n - u_{j-1}^n}{2\Delta x} = \frac{u_{j+1}^n - 2u_j^n + u_{j-1}^n}{2\Delta t}

と書き直してテイラー展開すると、:math:`u_t + \frac{\Delta t}{2} u_{tt} + c\,u_x = \frac{\Delta x^2}{2\Delta t} u_{xx} + \cdots` となる。:math:`u_{tt} = c^2 u_{xx}` を使うと

.. math::

   u_t + c\,u_x = \frac{\Delta x^2}{2\Delta t}\,(1 - \nu^2)\,u_{xx} + \cdots

であり、数値拡散係数は :math:`D_{\mathrm{num}} = \frac{\Delta x^2}{2\Delta t}(1 - \nu^2) = \frac{c\,\Delta x}{2\nu}(1 - \nu^2)` である。風上差分の :math:`\frac{c\,\Delta x}{2}(1 - \nu)` と比べると :math:`(1 + \nu)/\nu` 倍（:math:`0 < \nu < 1` では 2 倍以上）大きく、特に :math:`\nu` が小さいと非常に大きくなる。ラックス・フリードリクス法は安定で簡単だが、拡散の強いスキームである。

.. _ans-ch14-2:

**問 14.2**\ （:ref:`問題に戻る <ex-ch14-2>`）

2 次元のフーリエモード :math:`u_{i,j}^n = G^n e^{\mathrm{i}(i\theta_x + j\theta_y)}` を代入する（ここでは :math:`\mathrm{i}` が虚数単位、:math:`i` が格子の添字である）。:math:`x` 方向の差分 :math:`u_{i+1,j} - 2u_{i,j} + u_{i-1,j}` は 1 次元の場合と同じく :math:`-4\sin^2(\theta_x/2)` 倍、:math:`y` 方向も同様なので

.. math::

   G = 1 - 4r\left(\sin^2\frac{\theta_x}{2} + \sin^2\frac{\theta_y}{2}\right)

となる。:math:`G` は実数で、最大値は :math:`\theta_x = \theta_y = 0` での 1、最小値は :math:`\theta_x = \theta_y = \pi`\ （市松模様のモード）での :math:`1 - 8r` である。したがって :math:`|G| \le 1` は :math:`1 - 8r \ge -1`、すなわち :math:`r \le 1/4` と同値である。

時間刻みの制約は :math:`\Delta t \le h^2/4` となり、1 次元（:math:`\Delta t \le \Delta x^2/2`）の半分になる。同様に :math:`d` 次元では :math:`r \le 1/(2d)` である。次元が増えると、中心の係数 :math:`1 - 2dr` が負にならないための条件が厳しくなる、と考えてもよい。

.. _ans-ch14-3:

**問 14.3**\ （:ref:`問題に戻る <ex-ch14-3>`）

格子点の数は :math:`N \approx 1/\Delta x` である。

- FTCS: :math:`r` を一定に保つので :math:`\Delta t \propto \Delta x^2` で、ステップ数は :math:`T/\Delta t \propto \Delta x^{-2}` である。1 ステップの手間は :math:`O(N) = O(\Delta x^{-1})` なので、全体は :math:`O(\Delta x^{-3})` となる。誤差は :math:`O(\Delta t + \Delta x^2) = O(\Delta x^2)` である。
- クランク・ニコルソン法: :math:`\Delta t \propto \Delta x` なのでステップ数は :math:`\propto \Delta x^{-1}`。1 ステップでは 3 重対角の方程式をトーマス法で :math:`O(N)` で解くので、全体は :math:`O(\Delta x^{-2})` となる。誤差は :math:`O(\Delta t^2 + \Delta x^2) = O(\Delta x^2)` で FTCS と同じ次数である。

同じ次数の精度を得るのに、格子を細かくするほど陰解法が有利になる（:math:`\Delta x` を 1/10 にすると FTCS は 1000 倍、クランク・ニコルソン法は 100 倍）。本文の\ :numref:`fig-ch14-heat-convergence` の実験でも、:math:`N = 160` で FTCS は 6400 ステップ、陰解法は 16 ステップだった。

:math:`d` 次元では格子点が :math:`\Delta x^{-d}` 個になる。FTCS の手間は :math:`O(\Delta x^{-(d+2)})` である。陰解法では各ステップで疎行列の連立 1 次方程式を解く必要があり、その手間は 1 次元のように :math:`O(N)` とはいかない。直接法ではフィルインのために手間が増え、反復法（:ref:`6 章 <ch06>`）では格子が細かいほど反復回数が増える。マルチグリッド法のように未知数に比例する手間で解ける方法を使えば全体は :math:`O(\Delta x^{-(d+1)})` に近づくが、実装は複雑になる。

陽解法が実用的に選ばれるのは、次のような場合である。

- 精度の点からも時間刻みを小さくする必要がある場合（速い現象の短時間の計算など）。安定条件による制約が実質的な損にならない。
- 双曲型の問題。CFL 条件は :math:`\Delta t \propto \Delta x` であり、精度上必要な刻み幅と同程度なので、陽解法が標準的である。
- 非線形の問題で、陰解法では各ステップでニュートン法などの反復が必要になり、1 ステップが非常に高くつく場合。
- 並列計算・GPU 計算。陽解法は各点の更新が独立で、連立方程式を解く必要がないので並列化しやすい。

逆に、拡散が支配的で長時間の挙動（定常状態への緩和など）を知りたい問題では、陰解法や線の方法（BDF 法）が圧倒的に有利である。

.. _ans-ch14-4:

**問 14.4**\ （:ref:`問題に戻る <ex-ch14-4>`）

2 次元の配列のスライスで 5 点の差分を書けば、1 次元とほぼ同じ形で実装できる。

.. literalinclude:: ../examples/exercises/ex14_4_heat_2d_ftcs.py
   :language: python
   :pyobject: ftcs_2d_step
   :linenos:
   :caption: ex14_4_heat_2d_ftcs.py（2 次元の FTCS）

:download:`ex14_4_heat_2d_ftcs.py をダウンロード <../examples/exercises/ex14_4_heat_2d_ftcs.py>`

実行結果は次のとおりである（列 ``1 - 8r`` は市松模様のモードの増幅率）。

.. literalinclude:: _generated/outputs/ex14_4_heat_2d_ftcs.txt
   :language: text

:math:`r = 0.2` と :math:`0.25` では解は約 0.25 に減衰しているが、:math:`r = 0.26` では 6.4、:math:`r = 0.3` では :math:`10^{19}` に達して発散した。増幅率が :math:`-1.08` とわずかに :math:`-1` を下回るだけでも、197 ステップの間に :math:`1.08^{197} \approx 4 \times 10^6` 倍に増幅されるため、初期値に含まれる小さな高周波成分が解を支配する。安定の境界が問 14.2 で導いた :math:`r = 1/4` と一致することが確かめられた。

.. _ans-ch14-5:

**問 14.5**\ （:ref:`問題に戻る <ex-ch14-5>`）

初期値 :math:`\sin\pi x` は差分行列 :math:`D` の固有ベクトルであり、対応する固有値を :math:`\lambda_1 = -\frac{4\alpha}{\Delta x^2}\sin^2\frac{\pi\Delta x}{2}` とすると、半離散系 :eq:`eq-ch14-mol` の厳密解は :math:`e^{\lambda_1 t}\sin\pi x` である。これと比べれば、空間の打ち切り誤差を含まない時間方向の誤差だけを測れる。θ 法の関数は本文の ``heat_theta`` と同じ考え方で、内部の点だけを扱うように書いた。

.. literalinclude:: ../examples/exercises/ex14_5_heat_time_order.py
   :language: python
   :pyobject: theta_scheme
   :linenos:
   :caption: ex14_5_heat_time_order.py（θ 法）

:download:`ex14_5_heat_time_order.py をダウンロード <../examples/exercises/ex14_5_heat_time_order.py>`

実行結果は次のとおりである。

.. literalinclude:: _generated/outputs/ex14_5_heat_time_order.txt
   :language: text

時間刻みを半分にするごとに、後退オイラー法の誤差は約 1/2（次数 1）、クランク・ニコルソン法の誤差は 1/4（次数 2）になっている。:math:`\Delta t = 0.02` では :math:`r = 800` と非常に大きいが、どちらも安定に計算できている。なお、空間の厳密解 :math:`e^{-\pi^2 t}\sin\pi x` と比べると、:math:`\Delta t` が小さいところで空間の誤差 :math:`O(\Delta x^2)` が下限として現れ、時間方向の次数が読み取れなくなる。誤差の次数を確かめるときは、調べたい誤差以外の誤差が十分小さいか、取り除かれていることを確認する必要がある。

.. _ans-ch14-6:

**問 14.6**\ （:ref:`問題に戻る <ex-ch14-6>`）

増幅率は本文の式 :eq:`eq-ch14-g-upwind` と同じく :math:`|G|^2 = 1 - 4\nu(1 - \nu)\sin^2(\theta/2)` である。:math:`\nu < 0` なら :math:`\nu(1 - \nu) < 0` なので

.. math::

   |G|^2 = 1 + 4|\nu|\,(1 + |\nu|)\sin^2\frac{\theta}{2} > 1 \qquad (\theta \ne 0)

となり、:math:`\Delta t` をどれだけ小さくしても不安定である（無条件に不安定）。

CFL 条件の観点では、:math:`c < 0` のとき厳密解 :math:`u(x_j, t_{n+1})` は 1 ステップ前の右側の点 :math:`x_j - c\,\Delta t = x_j + |c|\Delta t` の値で決まる。一方、このスキームは左側の :math:`u_{j-1}^n` と :math:`u_j^n` しか使わないので、数値解の依存領域 :math:`[x_{j-1}, x_j]` は厳密解の依存する点を含まない。情報が流れてくる側（上流）ではなく、流れていく側（下流）の値から新しい値を作っていることになり、どんな刻み幅でも CFL 条件を満たせない。

正しくは、:math:`c < 0` では :math:`u_j^{n+1} = u_j^n - \nu\,(u_{j+1}^n - u_j^n)` のように右側の差分を使う。速度の符号が場所によって変わる問題では、:math:`c^+ = \max(c, 0)`、:math:`c^- = \min(c, 0)` に分けて、それぞれ上流側の差分を使う。「風上」という名前は、風が吹いてくる側の値を使うという意味である。
