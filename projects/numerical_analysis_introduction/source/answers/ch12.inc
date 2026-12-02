.. _ans-ch12:

常微分方程式（初期値問題）
--------------------------

.. _ans-ch12-1:

**問 12.1**\ （:ref:`問題に戻る <ex-ch12-1>`）

試験方程式 :math:`f(t, y) = \lambda y` にホイン法を適用すると、:math:`k_1 = \lambda y_n`、:math:`k_2 = \lambda(y_n + hk_1) = \lambda(1 + z)y_n`\ （:math:`z = h\lambda`）なので

.. math::

   y_{n+1} = y_n + \frac{h}{2}(k_1 + k_2) = \left(1 + \frac{z}{2} + \frac{z(1 + z)}{2}\right)y_n = \left(1 + z + \frac{z^2}{2}\right)y_n

となり、:math:`R(z) = 1 + z + z^2/2` を得る。

:math:`z = x` が実数のとき、:math:`R(x) = \frac{1}{2}(x + 1)^2 + \frac{1}{2} > 0` なので、:math:`|R(x)| \le 1` は :math:`x + x^2/2 \le 0`、すなわち :math:`-2 \le x \le 0` と同値である。安定な区間はオイラー法と同じ :math:`[-2, 0]` である（``ode_stability.py`` の実行結果とも一致する）。

:math:`z = iy` のときは

.. math::

   |R(iy)|^2 = \left(1 - \frac{y^2}{2}\right)^2 + y^2 = 1 + \frac{y^4}{4} > 1 \quad (y \neq 0)

である。したがって、減衰の無い振動（:math:`\lambda` が純虚数）を解くと、振幅は毎ステップ :math:`\sqrt{1 + y^4/4} \approx 1 + y^4/8` 倍に増え、長時間の計算ではゆっくり発散する。刻み幅を小さくすれば 1 ステップあたりの増加は :math:`O(h^4)` と急に小さくなるが、0 にはならない。

.. _ans-ch12-2:

**問 12.2**\ （:ref:`問題に戻る <ex-ch12-2>`）

厳密解を式 :eq:`eq-ch12-ab2` に代入したときのずれ :math:`\tau = y(t_{n+1}) - y(t_n) - \frac{h}{2}(3y'(t_n) - y'(t_{n-1}))` を計算する（:math:`f(t, y(t)) = y'(t)` を使う）。:math:`t_n` の周りでテイラー展開すると

.. math::

   \begin{aligned}
   y(t_{n+1}) - y(t_n) &= hy' + \frac{h^2}{2}y'' + \frac{h^3}{6}y''' + O(h^4), \\
   y'(t_{n-1}) &= y' - hy'' + \frac{h^2}{2}y''' + O(h^3)
   \end{aligned}

である（右辺の導関数はすべて :math:`t_n` での値）。したがって

.. math::

   \frac{h}{2}\bigl(3y' - y'(t_{n-1})\bigr) = \frac{h}{2}\left(2y' + hy'' - \frac{h^2}{2}y'''\right) + O(h^4) = hy' + \frac{h^2}{2}y'' - \frac{h^3}{4}y''' + O(h^4)

となり、

.. math::

   \tau = \left(\frac{1}{6} + \frac{1}{4}\right)h^3y''' + O(h^4) = \frac{5}{12}h^3y'''(t_n) + O(h^4)

を得る。局所誤差が :math:`O(h^3)` なので AB2 は 2 次である。同じ 2 次でも、台形則の誤差定数 :math:`-1/12` と比べると絶対値が 5 倍大きい。

.. _ans-ch12-3:

**問 12.3**\ （:ref:`問題に戻る <ex-ch12-3>`）

右辺が :math:`y` について線形なので、θ 法（:math:`\theta = 1` が後退オイラー法、:math:`\theta = 1/2` が台形則）の各ステップの方程式は割り算だけで解ける。

.. literalinclude:: ../examples/exercises/ex12_3_trapezoid_stiff.py
   :language: python
   :pyobject: solve
   :linenos:
   :caption: ex12_3_trapezoid_stiff.py

:download:`ex12_3_trapezoid_stiff.py をダウンロード <../examples/exercises/ex12_3_trapezoid_stiff.py>`

.. literalinclude:: _generated/outputs/ex12_3_trapezoid_stiff.txt
   :language: text

後退オイラー法の誤差は 1 ステップ目で約 :math:`10^{-2}`、その後は :math:`10^{-5}` 程度に収まる。一方、台形則の誤差は符号を交互に変えながらほとんど減らず、:math:`t = 2` でも 0.45 ある。

原因は安定性関数の :math:`z \to -\infty` での振る舞いである。初期値 :math:`y(0) = 0` と滑らかな解 :math:`\cos t` の差である :math:`-e^{-1000t}` の成分は、各ステップで :math:`R(z)` 倍される。:math:`z = h\lambda = -100` では、後退オイラー法が :math:`R = 1/101 \approx 0.0099` で直ちに消すのに対し、台形則は :math:`R = (1 - 50)/(1 + 50) \approx -0.961` であり、振幅がほとんど減らない。台形則は A 安定なので発散はしないが、L 安定ではないので、速く減衰すべき成分を減衰させられない。2 次という次数は :math:`h|\lambda|` が小さい極限での性質であり、:math:`h|\lambda| = 100` のこの計算では意味を持たない。

対策としては、硬い問題では L 安定な手法（後退オイラー法、BDF2、``Radau``）を使うか、最初の数ステップだけ後退オイラー法で速い成分を減衰させてから台形則に切り替える方法がある。:ref:`14 章 <ch14>`\ のクランク・ニコルソン法でも同じ現象（不連続な初期値の付近の振動）が現れる。

.. _ans-ch12-4:

**問 12.4**\ （:ref:`問題に戻る <ex-ch12-4>`）

(a) 惑星の運動は時間スケールがそろっており、硬くない。要求精度が高いので、高次の陽解法 ``DOP853`` を ``rtol=1e-10`` 程度、``atol`` を位置・速度の大きさに見合った小さな値にして使うのがよい。高次の手法ほど、厳しい許容誤差での評価回数の増え方が緩やかである（``ode_solve_ivp_methods.py`` の実行結果）。1 年程度なら RK 系の手法のエネルギーのドリフトは許容誤差の範囲に収まる。数百万年のような非常に長い時間ではドリフトが問題になるので、シンプレクティック積分法を検討する。

(b) 反応速度定数が 10 桁にわたって分布しており、ヤコビ行列の固有値も大きく異なるので、典型的な硬い問題である。陰解法の ``BDF`` か ``Radau`` を使う。50 元程度ならヤコビ行列を解析的に与えると速く正確になり、行列が疎であれば ``jac_sparsity`` を指定するとさらに効率がよい。``LSODA`` も選択肢である。

(c) 解がほとんど変化しないのにステップ数が多いのは、精度ではなく安定性で刻み幅が制限されている、すなわち問題が硬い証拠である（本文の Robertson の問題と同じ状況）。``Radau`` か ``BDF`` に替えれば、ステップ数は桁違いに減る。

.. _ans-ch12-5:

**問 12.5**\ （:ref:`問題に戻る <ex-ch12-5>`）

イベント関数 :math:`g = z` を ``terminal=True``、``direction=-1`` として着地で積分を止め、そのときの速度 :math:`v` を :math:`-0.8v` に書き換えて積分を再開する、という処理を繰り返す。

.. literalinclude:: ../examples/exercises/ex12_5_bouncing_ball.py
   :language: python
   :pyobject: bounce_times
   :linenos:
   :caption: ex12_5_bouncing_ball.py

:download:`ex12_5_bouncing_ball.py をダウンロード <../examples/exercises/ex12_5_bouncing_ball.py>`

.. literalinclude:: _generated/outputs/ex12_5_bouncing_ball.txt
   :language: text

解析解は、初速 :math:`v_0` の最初の滞空時間が :math:`2v_0/g`、その後は速度が 0.8 倍になるたびに滞空時間も 0.8 倍になることから得られる。数値解との差は :math:`10^{-14}` 程度である。自由落下の解は :math:`t` の 2 次式であり、2 次以上のルンゲ・クッタ法では積分そのものの誤差が生じないので、差はイベントの時刻を求める根の探索と丸め誤差によるものである。

なお、滞空時間は等比数列で減るので、衝突は :math:`2v_0/(g(1 - 0.8)) \approx 10.19` 秒までに無限回起こる（ゼノン的な振る舞い）。この処理を際限なく繰り返すと、刻み幅が極端に小さくなって計算が進まなくなるので、実際の計算では跳ね返りの速度が一定値より小さくなったら静止したとみなすなどの打ち切りが必要である。
