.. _ans-ch16:

シミュレーションの実践とまとめ
------------------------------

.. _ans-ch16-1:

**問 16.1**\ （:ref:`問題に戻る <ex-ch16-1>`）

長さの尺度を初期変位 :math:`X_0`、時間の尺度を固有角振動数の逆数 :math:`1/\omega_0`\ （:math:`\omega_0 = \sqrt{k/m}`）とし、:math:`\hat{x} = x/X_0`、:math:`\tau = \omega_0 t` とおく。:math:`\dot{x} = X_0 \omega_0\, d\hat{x}/d\tau`、:math:`\ddot{x} = X_0 \omega_0^2\, d^2\hat{x}/d\tau^2` を代入して :math:`m X_0 \omega_0^2 = k X_0` で割ると

.. math::

   \frac{d^2 \hat{x}}{d\tau^2} + 2\zeta \frac{d\hat{x}}{d\tau} + \hat{x} = 0, \qquad \zeta = \frac{c}{2\sqrt{mk}}, \qquad \hat{x}(0) = 1, \quad \frac{d\hat{x}}{d\tau}(0) = 0

となる。方程式にも初期条件にも残るパラメータは減衰比 :math:`\zeta` だけである。したがって、元の 4 つのパラメータ :math:`m, c, k, X_0` の組み合わせは無数にあっても、解の形は :math:`\zeta` だけで決まり、:math:`\zeta < 1` なら減衰振動、:math:`\zeta = 1` なら臨界減衰、:math:`\zeta > 1` なら過減衰になる。数値実験も :math:`\zeta` を変えるだけで済む。

.. _ans-ch16-2:

**問 16.2**\ （:ref:`問題に戻る <ex-ch16-2>`）

格子点を :math:`x_i = ih`\ （:math:`h = 1/n`、:math:`i = 1, \dots, n`、:math:`x_n = 1`）とする。内部の点では 2 次の中心差分 :math:`(-u_{i-1} + 2u_i - u_{i+1})/h^2 = f_i` を使う。右端の点では、(a) は片側差分の式をそのまま 1 本の方程式とし、(b) は点 :math:`x_n` でも中心差分の式を立て、境界条件の中心差分 :math:`(u_{n+1} - u_{n-1})/(2h) = \beta` から得られる仮想点の値 :math:`u_{n+1} = u_{n-1} + 2h\beta` を代入して消去する。製造解 :math:`u = e^x \sin(\pi x)` から :math:`f = -u''` と :math:`\beta = u'(1) = -\pi e` を作る。

.. literalinclude:: ../examples/exercises/ex16_2_mms_neumann.py
   :language: python
   :linenos:
   :caption: ex16_2_mms_neumann.py

:download:`ex16_2_mms_neumann.py をダウンロード <../examples/exercises/ex16_2_mms_neumann.py>`

.. literalinclude:: _generated/outputs/ex16_2_mms_neumann.txt
   :language: text

片側差分は次数 1、仮想点は次数 2 になった。片側差分 :math:`(u_n - u_{n-1})/h = u'(x_n) - \frac{h}{2} u''(x_n) + O(h^2)` の打ち切り誤差は :math:`O(h)` で、境界の 1 点だけの誤差でも解全体に広がり、大域誤差を :math:`O(h)` に下げてしまう。内部をいくら高精度に離散化しても、境界条件の扱いが全体の次数を決めることがある。この種の誤りは境界条件まで含めた製造解の方法でないと見つけにくく、ディリクレ条件だけの試験問題では見逃される。製造解を選ぶときは、検証したいすべての項（ここでは :math:`u'(1) \ne 0`）が 0 にならないようにする。

.. _ans-ch16-3:

**問 16.3**\ （:ref:`問題に戻る <ex-ch16-3>`）

ケプラー問題ではエネルギーと軌道長半径が :math:`E = -1/(2a)` で結び付いているので、エネルギーが保たれていれば軌道の大きさと周期はほぼ正しい。しかし、軌道上の\ **位置（位相）**\ の誤差はエネルギーでは測れない。シンプレクティック積分法の数値解は、元のハミルトニアンを :math:`O(\Delta t^2)` だけ変えた修正ハミルトニアンの厳密解に非常に近いことが知られている。そのためエネルギーの誤差は有界に保たれるが、数値的な運動は元の運動とわずかに周期が異なり、近日点の方向も少しずつ回転する（本文の例では 10 周期で約 0.55 度）。周期や位相のわずかな違いは時間に比例して蓄積するので、位置の誤差は時間とともに増え続ける。

軌道計算の結果を評価するときは、エネルギーに加えて、(1) 参照解（厳しい許容誤差の解）と比べた位置の誤差、(2) 角運動量、(3) ルンゲ・レンツ・ベクトルの向き（歳差）、(4) 周期（イベント検出で測る）を確かめ、さらに (5) 刻み幅を変えた収束試験で、これらの誤差が理論の次数で減ることを確認する。何を知りたいか（軌道の形か、ある時刻の位置か）によって、重視すべき量が変わる。

.. _ans-ch16-4:

**問 16.4**\ （:ref:`問題に戻る <ex-ch16-4>`）

:math:`r_x = \alpha \Delta t / h_x^2`、:math:`r_y = \alpha \Delta t / h_y^2` とすると、FTCS は

.. math::

   u_{i,j}^{k+1} = u_{i,j}^{k} + r_x (u_{i+1,j}^{k} - 2u_{i,j}^{k} + u_{i-1,j}^{k}) + r_y (u_{i,j+1}^{k} - 2u_{i,j}^{k} + u_{i,j-1}^{k})

である。:math:`u_{i,j}^{k} = G^k e^{\mathrm{i}(\xi i h_x + \eta j h_y)}` を代入すると、:math:`e^{\mathrm{i}\theta} - 2 + e^{-\mathrm{i}\theta} = -4\sin^2(\theta/2)` より

.. math::

   G = 1 - 4 r_x \sin^2\frac{\xi h_x}{2} - 4 r_y \sin^2\frac{\eta h_y}{2}

となる。:math:`G \le 1` は常に成り立ち、:math:`G \ge -1` が最も厳しくなるのは両方の :math:`\sin^2` が 1 のときで、:math:`1 - 4r_x - 4r_y \ge -1` すなわち

.. math::

   r_x + r_y \le \frac{1}{2} \quad \Longleftrightarrow \quad \Delta t \le \frac{1}{2\alpha} \left( \frac{1}{h_x^2} + \frac{1}{h_y^2} \right)^{-1}

が安定条件である。:math:`h_x = h_y = h` なら :math:`\alpha \Delta t / h^2 \le 1/4` となり、本文の結果と一致する。一方の格子だけを細かくしても、時間刻みはその細かい方の間隔でほぼ決まることに注意する。

計算量は、ステップ数が :math:`T/\Delta t \propto h^{-2}`、1 ステップの計算が格子点数 :math:`\propto h^{-2}` に比例するので全体で :math:`\propto h^{-4}` である。:math:`h` を半分にすると、ステップ数が 4 倍、格子点数が 4 倍で、計算量は 16 倍になる。誤差は :math:`O(h^2)` なので 4 分の 1 になる。精度を 1 桁上げる（誤差を 1/10 にする）には :math:`h` を約 :math:`1/\sqrt{10}` 倍にする必要があり、計算量は 100 倍になる。

.. _ans-ch16-5:

**問 16.5**\ （:ref:`問題に戻る <ex-ch16-5>`）

近日点（:math:`y = 0`）から出発するので、「:math:`y` が負から正へ 0 を横切る」イベントを使うと出発の瞬間を検出してしまう。そこで、軌道が :math:`x` 軸について対称であることを使い、遠日点（:math:`y` が正から負へ横切る点）までの時間の 2 倍を周期とした。

.. literalinclude:: ../examples/exercises/ex16_5_kepler_period.py
   :language: python
   :linenos:
   :caption: ex16_5_kepler_period.py

:download:`ex16_5_kepler_period.py をダウンロード <../examples/exercises/ex16_5_kepler_period.py>`

.. literalinclude:: _generated/outputs/ex16_5_kepler_period.txt
   :language: text

結果から次のことが分かる。第一に、許容誤差を厳しくすると周期の誤差は小さくなるが、誤差は ``rtol`` に比例するわけではない。``rtol`` は各ステップの局所誤差の目標であり、大域誤差を直接保証するものではないからである。第二に、厳しい許容誤差では高次の DOP853 の方が評価回数がずっと少なく（:math:`e = 0.6`、``rtol = 1e-12`` で 545 回と 1964 回）、高精度が必要なときは高次の手法が有利である。逆に緩い許容誤差では RK45 の評価回数が少ない。第三に、離心率が大きいほど評価回数が増える。近日点付近で速度が大きく変化し、刻み幅を小さくする必要があるからである。イベントの時刻は、ステップの間を補間する連続出力（dense output）を使って求められるので、刻み幅より細かい精度で得られる。
