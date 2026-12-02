.. _ans-ch13:

常微分方程式（境界値問題）
--------------------------

.. _ans-ch13-1:

**問 13.1**\ （:ref:`問題に戻る <ex-ch13-1>`）

:math:`x = 1` の周りでテイラー展開すると :math:`u(1 \pm h) = u \pm hu' + \frac{h^2}{2}u'' \pm \frac{h^3}{6}u''' + O(h^4)` なので

.. math::

   \frac{u(1 + h) - u(1 - h)}{2h} = u'(1) + \frac{h^2}{6}u'''(1) + O(h^4)

であり、境界の近似の打ち切り誤差は :math:`O(h^2)` である（ここでは解を区間の外まで滑らかに延長できると仮定している）。

:math:`x_n` での差分方程式 :math:`(-u_{n-1} + 2u_n - u_{n+1})/h^2 + c_nu_n = f_n` に :math:`u_{n+1} = u_{n-1} + 2hg` を代入すると

.. math::

   \frac{-u_{n-1} + 2u_n - u_{n-1} - 2hg}{h^2} + c_nu_n = f_n \quad\Longrightarrow\quad \frac{-2u_{n-1} + 2u_n}{h^2} + c_nu_n = f_n + \frac{2g}{h}

となり、式 :eq:`eq-ch13-ghost-row` を得る。

行列の対称性を見る。:math:`n - 1` 行目の :math:`u_n` の係数は :math:`-1/h^2`、:math:`n` 行目（最後の行）の :math:`u_{n-1}` の係数は :math:`-2/h^2` で、このままでは対称でない。最後の行を 2 で割ると

.. math::

   \frac{-u_{n-1} + u_n}{h^2} + \frac{c_n}{2}u_n = \frac{f_n}{2} + \frac{g}{h}

となり、:math:`u_{n-1}` の係数が :math:`-1/h^2` になって行列全体が対称になる。この式は、:math:`x_n` を中心とする幅 :math:`h/2` の半分の区間で熱の収支をとった式（:ref:`14 章 <ch14>`\ の有限体積法の考え方）と一致する。対称性を保つと、共役勾配法（:ref:`6 章 <ch06>`）やコレスキー分解（:ref:`5 章 <ch05>`）が使える。

.. _ans-ch13-2:

**問 13.2**\ （:ref:`問題に戻る <ex-ch13-2>`）

:math:`\theta = k\pi h` とし、:math:`v_j = \sin(j\theta)`\ （:math:`j = 1, \dots, n - 1`）とおく。:math:`v_0 = \sin 0 = 0`、:math:`v_n = \sin(k\pi) = 0` なので、:math:`A_h\bm{v}` の第 1 行と第 :math:`n - 1` 行も、両端に 0 を補った一般の行と同じ形 :math:`h^{-2}(-v_{j-1} + 2v_j - v_{j+1})` で書ける。加法定理 :math:`\sin((j - 1)\theta) + \sin((j + 1)\theta) = 2\sin(j\theta)\cos\theta` から

.. math::

   (A_h\bm{v})_j = \frac{2 - 2\cos\theta}{h^2}\sin(j\theta) = \frac{4}{h^2}\sin^2\frac{\theta}{2}\,v_j

となるので、:math:`\bm{v}` は固有値 :math:`\lambda_k^{(h)} = (4/h^2)\sin^2(k\pi h/2)` の固有ベクトルである。:math:`k = 1, \dots, n - 1` で異なる :math:`n - 1` 個の固有値が得られるので、これですべてである。

:math:`\sin^2(\theta/2) = \theta^2/4 - \theta^4/48 + O(\theta^6)` を使うと

.. math::

   \lambda_k^{(h)} = \frac{4}{h^2}\left(\frac{(k\pi h)^2}{4} - \frac{(k\pi h)^4}{48} + \cdots\right) = (k\pi)^2\left(1 - \frac{(k\pi h)^2}{12} + O(h^4)\right)

であり、相対誤差の主要項は :math:`-(k\pi h)^2/12` である。差分近似の固有値は常に厳密値より小さい。``bvp_string_eigen.py`` の実行結果の最後の列はこの値であり、:math:`k` が小さいモードでは相対誤差とよく一致する。

.. _ans-ch13-3:

**問 13.3**\ （:ref:`問題に戻る <ex-ch13-3>`）

方程式が線形なので、:math:`u(x; s)` は :math:`s` の 1 次関数 :math:`u(x; s) = u(x; 0) + s\,(u(x; 1) - u(x; 0))` である。:math:`s = 0, 1` の 2 回だけ初期値問題を解けば、右端の条件 :math:`u(1; s) = 0` から :math:`s` が直接求まる。

.. literalinclude:: ../examples/exercises/ex13_3_linear_shooting.py
   :language: python
   :pyobject: linear_shooting
   :linenos:
   :caption: ex13_3_linear_shooting.py

:download:`ex13_3_linear_shooting.py をダウンロード <../examples/exercises/ex13_3_linear_shooting.py>`

.. literalinclude:: _generated/outputs/ex13_3_linear_shooting.txt
   :language: text

:math:`m = 2` ではシューティング法のほうが差分法より正確である（初期値問題を許容誤差 :math:`10^{-12}` で解いているため）。しかし :math:`m` が大きくなると、シューティング法の誤差は指数関数的に増え、:math:`m = 40` では :math:`10^{6}` を超える。

理由は次のとおりである。試行解 :math:`u(x; 0)`、:math:`u(x; 1)` は :math:`e^{mx}` の成分を含み、右端では :math:`e^{m}/2` 程度の大きさになる（:math:`m = 40` で約 :math:`10^{17}`）。一方、求める解は 0 から 1 の間の値で、:math:`e^{mx}` の成分がほぼ完全に打ち消し合った結果である。大きな数どうしの差から小さな数を求める桁落ち（:ref:`2 章 <ch02>`）が起き、初期値問題のわずかな誤差（相対誤差 :math:`10^{-12}` 程度や丸め誤差）が :math:`e^{m}` 倍に増幅される。差分法は区間全体の未知数を同時に解くので、このような増幅が起きず、誤差は :math:`O(m^4h^2)` 程度にとどまる。

.. _ans-ch13-4:

**問 13.4**\ （:ref:`問題に戻る <ex-ch13-4>`）

:math:`\lambda` が小さいうちは、前の :math:`\lambda` の解が良い初期値になり、ニュートン法は数回の反復で下側の解の枝に沿って収束する。:math:`\lambda` が :math:`\lambda_c` に近づくと、:numref:`fig-ch13-bratu` の右の曲線は垂直に近くなり、:math:`\lambda` のわずかな変化に対して解が大きく変わる（:math:`d(\max u)/d\lambda \to \infty`）。そのため前の解は次の解の良い初期値でなくなり、反復回数が増える。

これはヤコビ行列 :math:`J = \partial\bm{G}/\partial\bm{u}` の性質で説明できる。:math:`\bm{G}(\bm{u}(\lambda), \lambda) = \bm{0}` を :math:`\lambda` で微分すると :math:`J\,d\bm{u}/d\lambda = -\partial\bm{G}/\partial\lambda = -e^{\bm{u}}` となる。折り返し点では :math:`d\bm{u}/d\lambda` が無限大になるので、:math:`J` は特異（固有値の 1 つが 0）でなければならない。:math:`\lambda_c` に近づくと :math:`J` の最小固有値が 0 に近づき、ニュートン法の修正量 :math:`J^{-1}\bm{G}` が大きく不安定になり、2 次収束が得られる範囲も狭くなる。:math:`\lambda > \lambda_c` では解そのものが存在しないので、どんな初期値からも収束しない。

折り返し点を越えて上側の解の枝をたどるには、:math:`\lambda` ではなく曲線の弧長をパラメータにして :math:`(\bm{u}, \lambda)` を同時に未知数とする弧長継続法を使う。拡大したヤコビ行列は折り返し点でも正則になるので、ニュートン法が破綻しない。

.. _ans-ch13-5:

**問 13.5**\ （:ref:`問題に戻る <ex-ch13-5>`）

中心差分 :math:`(u_{n+1} - u_{n-1})/(2h) = -\beta u_n` から、仮想点の値は :math:`u_{n+1} = u_{n-1} - 2h\beta u_n` である。これを :math:`x_n` での差分方程式に代入すると、最後の行は

.. math::

   \frac{-2u_{n-1} + (2 + 2h\beta)u_n}{h^2} + m^2u_n = 0

となる。行列は三重対角のままである。厳密解は :math:`u = [\cosh(m(1 - x)) + (\beta/m)\sinh(m(1 - x))]/[\cosh m + (\beta/m)\sinh m]` であり、:math:`u'(1) = -\beta/D`、:math:`u(1) = 1/D`\ （:math:`D` は分母）から条件を満たすことが確かめられる。

.. literalinclude:: ../examples/exercises/ex13_5_robin.py
   :language: python
   :pyobject: solve_robin
   :linenos:
   :caption: ex13_5_robin.py

:download:`ex13_5_robin.py をダウンロード <../examples/exercises/ex13_5_robin.py>`

.. literalinclude:: _generated/outputs/ex13_5_robin.txt
   :language: text

観測次数は 2 に近づき、ノイマン条件と同じく仮想点で 2 次の精度が保たれている。:math:`\beta = 0` とすればノイマン条件（断熱）に、:math:`\beta \to \infty` とすればディリクレ条件 :math:`u(1) = 0` に近づく。
