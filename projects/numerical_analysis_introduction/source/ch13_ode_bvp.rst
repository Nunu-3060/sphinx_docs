.. _ch13:

常微分方程式（境界値問題）
==========================

:ref:`12 章 <ch12>`\ の初期値問題では、ある時刻の状態をすべて与えて時間方向に解を進めた。しかし、梁のたわみや定常状態の温度分布のように、条件が区間の\ **両端**\ に分かれて与えられる問題も多い。これを\ **境界値問題**\ と呼ぶ。境界値問題は、片方の端から解を進めるだけでは解けず、解の存在や一意性も初期値問題ほど単純ではない。本章では、境界値問題を初期値問題と非線形方程式の組に帰着するシューティング法と、微分を差分で置き換えて三重対角行列の連立方程式に帰着する差分法を学ぶ。差分法については、ディリクレ条件とノイマン条件の扱い方による精度の違いを収束次数の実験で確かめる。さらに、ニュートン法と組み合わせた非線形の境界値問題、行列の固有値問題に帰着する弦の振動を扱い、最後に ``scipy.integrate.solve_bvp`` の使い方を示す。本章の差分法は、:ref:`14 章 <ch14>`\ の偏微分方程式の差分法の 1 次元版でもある。

.. _ch13-examples:

境界値問題の例
--------------

最も基本的な例は、断面が一様な棒の\ **定常熱伝導**\ である。棒の位置を :math:`x \in [0, 1]`、温度を :math:`u(x)`、熱伝導率を :math:`k`、単位長さあたりの発熱を :math:`q(x)` とすると、定常状態では :math:`-ku'' = q` が成り立つ。棒の側面から周囲（温度 0）へ熱が逃げる冷却フィンでは、逃げる熱が温度に比例するとして

.. math::
   :label: eq-ch13-fin

   -u'' + m^2 u = 0, \qquad 0 < x < 1

となる（:math:`m^2` は側面の熱伝達と熱伝導の比を表す定数）。根元の温度が :math:`u(0) = 1` に保たれ、先端も温度 0 の壁に接していれば :math:`u(1) = 0` である。このように解の値を指定する条件を\ **ディリクレ条件**\ （Dirichlet condition）と呼ぶ。先端が断熱されていれば熱の流れ :math:`-ku'` が 0 なので :math:`u'(1) = 0` となる。このように微分の値を指定する条件を\ **ノイマン条件**\ （Neumann condition）と呼ぶ。式 :eq:`eq-ch13-fin` の厳密解は、ディリクレ条件では :math:`u = \sinh(m(1 - x))/\sinh m`、断熱条件では :math:`u = \cosh(m(1 - x))/\cosh m` であり、本章ではこれを使って誤差を調べる。

もう 1 つの代表例は\ **梁のたわみ**\ である。両端を単純支持した梁に分布荷重 :math:`q(x)` がかかると、たわみ :math:`w(x)` は :math:`EIw'''' = q`\ （:math:`EI` は曲げ剛性）を満たし、境界条件は両端で :math:`w = 0`\ （変位が無い）と :math:`w'' = 0`\ （曲げモーメントが無い）である。4 階の方程式に対して条件が両端に 2 つずつある。

初期値問題では、右辺が滑らかなら解がただ 1 つ存在した。境界値問題ではそうとは限らない。例えば :math:`u'' + \pi^2 u = 0`、:math:`u(0) = u(1) = 0` は :math:`u = C\sin(\pi x)` の形の解を無数に持ち、境界条件を :math:`u(1) = 1` に変えると解が存在しない。非線形の問題では、解が複数あったりパラメータによって解が消えたりする（:numref:`ch13-nonlinear`）。数値解法の結果を読むときには、この点を意識する必要がある。

本章では、主に 2 階の方程式

.. math::
   :label: eq-ch13-bvp

   u'' = g(x, u, u'), \qquad 0 < x < 1, \qquad \text{boundary conditions at } x = 0 \text{ and } x = 1

を扱う。

.. _ch13-shooting:

シューティング法
----------------

考え方
^^^^^^

境界値問題 :eq:`eq-ch13-bvp` で、左端の条件 :math:`u(0) = \alpha` は与えられているが、:math:`u'(0)` は分からないとする。:math:`u'(0) = s` と仮に決めれば初期値問題になり、:ref:`12 章 <ch12>`\ の方法で :math:`x = 1` まで解ける。その解を :math:`u(x; s)` と書き、右端の条件のずれ

.. math::
   :label: eq-ch13-shooting-function

   F(s) = u(1; s) - \beta

を考える（:math:`\beta` は右端で指定された値）。:math:`F(s) = 0` となる :math:`s` を見つければ、そのときの :math:`u(x; s)` が境界値問題の解である。大砲の角度を調整して的に当てる様子に似ているので、この方法を\ **シューティング法**\ （shooting method）と呼ぶ。境界値問題が、「初期値問題を解く」関数 :math:`F` の根を求める 1 変数の非線形方程式（:ref:`4 章 <ch04>`）に帰着される。:math:`F` の微分は簡単には得られないので、割線法やブレント法（``scipy.optimize.brentq``）のように導関数を使わない方法が便利である。

例題と実装
^^^^^^^^^^

非線形の例として

.. math::
   :label: eq-ch13-shooting-example

   u'' = \frac{3}{2}u^2, \qquad u(0) = 4, \quad u(1) = 1

を解く。:math:`u = 4/(1 + x)^2` が厳密解の 1 つであることは代入すれば確かめられる（:math:`u'(0) = -8`）。初期値問題は ``solve_ivp`` で精度よく解く。

.. literalinclude:: ../examples/ch13_ode_bvp/bvp_shooting.py
   :language: python
   :pyobject: shoot
   :linenos:
   :caption: bvp_shooting.py（初期勾配 s を与えて初期値問題を解く）

.. literalinclude:: ../examples/ch13_ode_bvp/bvp_shooting.py
   :language: python
   :pyobject: secant
   :linenos:
   :caption: bvp_shooting.py（割線法）

:download:`bvp_shooting.py をダウンロード <../examples/ch13_ode_bvp/bvp_shooting.py>`

.. literalinclude:: _generated/outputs/bvp_shooting.txt
   :language: text

:numref:`fig-ch13-shooting` の左は試行の軌道、右はシューティング関数 :math:`F(s)` である。:math:`F` は 2 か所で 0 になり、この境界値問題には 2 つの解がある。割線法は :math:`s_0 = -1`、:math:`s_1 = -2` から 10 回ほどの反復で :math:`s = -8` に収束し、最後の数回で正しい桁数が急に増える超 1 次収束（:ref:`3 章 <ch03>`）の様子が見える。もう 1 つの解 :math:`s \approx -35.86` は、符号の変わる区間 :math:`[-40, -30]` を与えた ``brentq`` で求めた。この解は途中で :math:`u \approx -10.5` まで下がる。どちらの解が得られるかは初期値や区間の選び方で決まるので、:math:`F(s)` を粗く描いて根の位置の見当をつけるのがよい。

.. figure:: _generated/images/fig_ch13_shooting.svg
   :name: fig-ch13-shooting
   :width: 100%

   シューティング法。左: 初期勾配 :math:`s` を変えた試行の軌道、右: シューティング関数 :math:`F(s)`

利点と限界
^^^^^^^^^^

シューティング法は、精度の高い初期値問題のソルバー（刻み幅の自動制御付き）をそのまま使えるのが利点である。方程式が線形なら :math:`F(s)` は :math:`s` の 1 次関数なので、2 回の試行の重ね合わせで解が直接求まる（確認問題）。

一方、初期値問題が不安定な場合には破綻する。例えばフィンの方程式 :eq:`eq-ch13-fin` の一般解は :math:`e^{mx}` と :math:`e^{-mx}` の組み合わせであり、境界値問題の解は減衰する :math:`e^{-mx}` が主である。しかし左端から積分すると、:math:`s` のわずかな誤差が :math:`e^{m}` 倍に増幅されて右端に届く。:math:`m = 40` なら :math:`e^{40} \approx 2 \times 10^{17}` であり、倍精度の丸め誤差（:math:`\eps \approx 2 \times 10^{-16}`）でも結果がまったく信頼できなくなる。区間をいくつかに分け、各区間でシューティングして境目の連続条件を連立させる\ **多重シューティング法**\ はこの問題を緩和するが、本書では扱わない。次節の差分法は、区間全体の未知数を同時に解くのでこの問題が起きない。

.. _ch13-fd:

差分法
------

離散化
^^^^^^

区間 :math:`[0, 1]` を :math:`n` 等分し、格子点 :math:`x_i = ih`\ （:math:`h = 1/n`、:math:`i = 0, \dots, n`）での近似値を :math:`u_i \approx u(x_i)` とする。2 階微分を :ref:`10 章 <ch10>`\ の中心差分で置き換えると

.. math::
   :label: eq-ch13-central

   u''(x_i) = \frac{u(x_{i-1}) - 2u(x_i) + u(x_{i+1})}{h^2} - \frac{h^2}{12}u''''(x_i) + O(h^4)

であり、打ち切り誤差は :math:`O(h^2)` である。線形の方程式

.. math::
   :label: eq-ch13-linear-bvp

   -u'' + c(x)u = f(x), \qquad u(0) = \alpha, \quad u(1) = \beta

に適用し、各内部点 :math:`i = 1, \dots, n - 1` で式を立てると

.. math::
   :label: eq-ch13-fd-equation

   \frac{-u_{i-1} + 2u_i - u_{i+1}}{h^2} + c_i u_i = f_i

となる。:math:`i = 1` の式の :math:`u_0 = \alpha` と :math:`i = n - 1` の式の :math:`u_n = \beta` は既知なので右辺へ移す。未知数 :math:`\bm{u} = (u_1, \dots, u_{n-1})^{\mathsf{T}}` についての連立一次方程式

.. math::
   :label: eq-ch13-fd-matrix

   \frac{1}{h^2}\begin{pmatrix}
   2 + c_1h^2 & -1 & & \\
   -1 & 2 + c_2h^2 & \ddots & \\
   & \ddots & \ddots & -1 \\
   & & -1 & 2 + c_{n-1}h^2
   \end{pmatrix}\bm{u}
   = \begin{pmatrix} f_1 + \alpha/h^2 \\ f_2 \\ \vdots \\ f_{n-1} + \beta/h^2 \end{pmatrix}

が得られる。各式は隣り合う 3 点しか含まないので、行列は\ **三重対角行列**\ になる。

三重対角行列の解法
^^^^^^^^^^^^^^^^^^

三重対角の連立方程式は、:ref:`5 章 <ch05>`\ のトーマス法（三重対角行列に特化したガウスの消去法）で :math:`O(n)` の計算量で解ける。:math:`c(x) \ge 0` なら行列は対称で対角優位（かつ正定値）なので、ピボット選択なしでも安定に解ける。本章のサンプルは章のフォルダだけで動くように、トーマス法を次のように実装している。

.. literalinclude:: ../examples/ch13_ode_bvp/bvp_finite_difference.py
   :language: python
   :pyobject: thomas
   :linenos:
   :caption: bvp_finite_difference.py（トーマス法）

:download:`bvp_finite_difference.py をダウンロード <../examples/ch13_ode_bvp/bvp_finite_difference.py>`

実務では ``scipy.linalg.solve_banded`` を使えばよい。サンプルの実行結果の最後の行のとおり、両者の解は丸め誤差の範囲で一致する。格子点が 100 万点でも計算はすぐに終わる。

誤差の次数
^^^^^^^^^^

差分方程式の打ち切り誤差が :math:`O(h^2)` であることから、解の誤差も :math:`O(h^2)` になると期待される。厳密には、打ち切り誤差 :math:`\bm{\tau}` と誤差 :math:`\bm{e} = \bm{u} - \bm{u}_{\mathrm{exact}}` の間に :math:`A_h\bm{e} = -\bm{\tau}`\ （:math:`A_h` は式 :eq:`eq-ch13-fd-matrix` の行列）が成り立つので、:math:`\|\bm{e}\| \le \|A_h^{-1}\|\,\|\bm{\tau}\|` である。:math:`\|A_h^{-1}\|` が :math:`h` によらず有界（安定）であれば、誤差は打ち切り誤差と同じ :math:`O(h^2)` になる。:math:`c \ge 0` の場合、対称行列 :math:`A_h` の最小固有値は :math:`c = 0` のときの値 :math:`(4/h^2)\sin^2(\pi h/2)`\ （:numref:`ch13-eigen`）以上であり、これは :math:`h \le 1/2` で 8 以上（:math:`h 	o 0` で :math:`\pi^2`）なので、:math:`\|A_h^{-1}\|_2 \le 1/8` となり安定である。「打ち切り誤差が小さい（適合性）+ 安定性 = 収束」という関係は、:ref:`14 章 <ch14>`\ でラックスの同等定理として再び現れる。

.. _ch13-bc:

境界条件の扱い
--------------

ディリクレ条件
^^^^^^^^^^^^^^

ディリクレ条件は、上で見たように既知の境界値を右辺に移すだけでよい。境界での近似誤差は無いので、全体の誤差は内部の差分の :math:`O(h^2)` で決まる。

ノイマン条件と仮想点
^^^^^^^^^^^^^^^^^^^^

右端がノイマン条件 :math:`u'(1) = g` の場合、:math:`u_n` も未知数になり、そのための式が 1 本必要になる。素朴な方法は片側差分 :math:`(u_n - u_{n-1})/h = g` を使うことだが、この近似の打ち切り誤差は :math:`O(h)` であり、境界の 1 か所の誤差が解全体の精度を 1 次に落としてしまう。

2 次の精度を保つには、:numref:`fig-ch13-grid` のように区間の外に\ **仮想点**\ （ghost point）\ :math:`x_{n+1} = 1 + h` を考え、中心差分

.. math::
   :label: eq-ch13-ghost

   \frac{u_{n+1} - u_{n-1}}{2h} = g \quad\Longrightarrow\quad u_{n+1} = u_{n-1} + 2hg

で境界条件を近似する。この近似の誤差は :math:`O(h^2)` である。:math:`x_n` でも内部と同じ差分方程式 :eq:`eq-ch13-fd-equation` を立て、仮想点の値を代入して消去すると

.. math::
   :label: eq-ch13-ghost-row

   \frac{-2u_{n-1} + 2u_n}{h^2} + c_n u_n = f_n + \frac{2g}{h}

となる。行列の大きさは 1 つ増えるが、三重対角のままである。

.. figure:: _generated/images/fig_ch13_grid.svg
   :name: fig-ch13-grid
   :width: 85%

   差分法の格子と、右端のノイマン条件のための仮想点 :math:`x_{n+1}`

次の関数は、フィンの方程式 :eq:`eq-ch13-fin` を 3 種類の右端の条件（ディリクレ条件、仮想点によるノイマン条件、片側差分によるノイマン条件）で解くものである。行列を組み立てる部分で、右端の行だけを条件に応じて書き換えている。

.. literalinclude:: ../examples/ch13_ode_bvp/bvp_finite_difference.py
   :language: python
   :pyobject: solve_fin
   :linenos:
   :caption: bvp_finite_difference.py（フィンの問題を差分法で解く）

.. literalinclude:: _generated/outputs/bvp_finite_difference.txt
   :language: text

.. figure:: _generated/images/fig_ch13_fd_convergence.svg
   :name: fig-ch13-fd-convergence
   :width: 100%

   フィンの問題（:math:`m = 2`）。左: 粗い格子（:math:`n = 5`）での差分解と厳密解、右: 刻み幅に対する最大誤差

ディリクレ条件と仮想点によるノイマン条件は 2 次、片側差分によるノイマン条件は 1 次で収束する。:numref:`fig-ch13-fd-convergence` の左を見ると、片側差分では :math:`n = 5` の粗い格子で先端付近の値が明らかにずれている。:math:`n = 320` で比べると、片側差分の誤差は仮想点の約 1000 倍である。境界条件の近似は 1 か所だけなので軽く見られがちだが、**全体の精度は最も精度の低い部分で決まる**\ ことに注意する。

なお、両端ともノイマン条件で :math:`c = 0`\ （:math:`-u'' = f`）の場合は、解に任意の定数を加えても方程式と境界条件を満たすので、解は一意に決まらず、行列は特異になる。さらに、解が存在するには :math:`\int_0^1 f\,dx = u'(0) - u'(1)`\ （発熱の総量と境界から出る熱が釣り合う）という条件が必要である。熱伝導の問題では「温度の基準をどこかで決める」必要がある、と考えれば自然である。

.. _ch13-nonlinear:

非線形の境界値問題
------------------

ブラトゥ問題
^^^^^^^^^^^^

方程式が非線形なら、差分化すると非線形の連立方程式になる。燃焼の理論に現れる\ **ブラトゥ問題**\ （Bratu problem）

.. math::
   :label: eq-ch13-bratu

   u'' + \lambda e^u = 0, \qquad u(0) = u(1) = 0

を例にとる（:math:`\lambda > 0` は発熱の強さを表すパラメータ）。厳密解は

.. math::
   :label: eq-ch13-bratu-exact

   u(x) = -2\ln\left[\frac{\cosh\bigl((x - \tfrac{1}{2})\theta/2\bigr)}{\cosh(\theta/4)}\right], \qquad \theta = \sqrt{2\lambda}\,\cosh(\theta/4)

で与えられる。:math:`\theta` の方程式は :math:`\lambda < \lambda_c \approx 3.5138` では 2 つの解、:math:`\lambda > \lambda_c` では解を持たない。すなわち、境界値問題の解は 2 つあるか、まったく無いかである。

ニュートン法との組み合わせ
^^^^^^^^^^^^^^^^^^^^^^^^^^

内部点 :math:`i = 1, \dots, n - 1` で差分化した方程式

.. math::
   :label: eq-ch13-bratu-discrete

   G_i(\bm{u}) = \frac{u_{i-1} - 2u_i + u_{i+1}}{h^2} + \lambda e^{u_i} = 0

を、多変数のニュートン法（:ref:`4 章 <ch04>`）で解く。:math:`G_i` は :math:`u_{i-1}, u_i, u_{i+1}` だけに依存するので、ヤコビ行列 :math:`J = \partial\bm{G}/\partial\bm{u}` は対角成分 :math:`-2/h^2 + \lambda e^{u_i}`、副対角成分 :math:`1/h^2` の三重対角行列になる。したがって、ニュートン法の各反復 :math:`J\Delta\bm{u} = -\bm{G}` はトーマス法により :math:`O(n)` で解ける。差分法は非線形の問題でも疎な構造を保つ点が強みである。

.. literalinclude:: ../examples/ch13_ode_bvp/bvp_bratu.py
   :language: python
   :pyobject: bratu_newton
   :linenos:
   :caption: bvp_bratu.py（ブラトゥ問題をニュートン法で解く）

:download:`bvp_bratu.py をダウンロード <../examples/ch13_ode_bvp/bvp_bratu.py>`

.. literalinclude:: _generated/outputs/bvp_bratu.txt
   :language: text

初期値 :math:`\bm{u} = \bm{0}` からは下側の解（:math:`\max u \approx 0.14`）に、初期値 :math:`4\sin(\pi x)` からは上側の解（:math:`\max u \approx 4.09`）に収束する。残差は 1 回の反復ごとに桁数がほぼ 2 倍になっており、ニュートン法の 2 次収束が見える（残差が :math:`10^{-13}` 程度で止まるのは、:math:`1/h^2` 倍された丸め誤差のためである）。どちらの解も格子を細かくすると 2 次で収束する。:math:`\lambda = 3.6 > \lambda_c` では解が存在しないので、ニュートン法は収束しない。

.. figure:: _generated/images/fig_ch13_bratu.svg
   :name: fig-ch13-bratu
   :width: 100%

   ブラトゥ問題。左: :math:`\lambda = 1` の 2 つの解、右: :math:`\lambda` と :math:`\max u` の関係（解の分岐）

:numref:`fig-ch13-bratu` の右は、厳密解の :math:`\theta` を動かして描いた :math:`\lambda` と :math:`\max u = u(1/2)` の関係である。曲線は :math:`\lambda_c` で折り返しており、この点ではヤコビ行列が特異になる。折り返し点の近くでは、ニュートン法の収束が遅くなったり初期値の選び方が難しくなったりする。パラメータを少しずつ変えながら、前の解を次の初期値に使う\ **パラメータ継続法**\ を使うと、解の枝を順にたどることができる（折り返し点を越えるには弧長をパラメータにする工夫が必要になる）。

.. _ch13-eigen:

固有値問題としての境界値問題
----------------------------

弦の振動と固有値
^^^^^^^^^^^^^^^^

両端を固定した弦の振動 :math:`\partial^2 w/\partial t^2 = c^2\,\partial^2 w/\partial x^2` で、時間について単振動する解 :math:`w(x, t) = u(x)\cos(\omega t)` を探すと、:math:`u` は

.. math::
   :label: eq-ch13-eigen

   -u'' = \lambda u, \qquad u(0) = u(1) = 0, \qquad \lambda = \omega^2/c^2

を満たす。:math:`u = 0` は常に解だが、:math:`u \neq 0` の解は特定の :math:`\lambda` でしか存在しない。これは微分作用素 :math:`-d^2/dx^2` の\ **固有値問題**\ であり、厳密な固有値は :math:`\lambda_k = (k\pi)^2`、固有関数は :math:`u_k = \sin(k\pi x)`\ （:math:`k = 1, 2, \dots`）である。固有値は弦の固有振動数、固有関数は振動モードの形を表す。

差分法で離散化すると、式 :eq:`eq-ch13-fd-matrix` で :math:`c = 0` とした対称三重対角行列 :math:`A_h = h^{-2}\,\mathrm{tridiag}(-1, 2, -1)`\ （大きさ :math:`n - 1`）の固有値問題 :math:`A_h\bm{u} = \lambda\bm{u}` になる（:ref:`7 章 <ch07>`）。対称三重対角行列の固有値は ``scipy.linalg.eigh_tridiagonal`` で効率よく求められる。

.. literalinclude:: ../examples/ch13_ode_bvp/bvp_string_eigen.py
   :language: python
   :pyobject: string_eigen
   :linenos:
   :caption: bvp_string_eigen.py（弦の振動の固有値問題）

:download:`bvp_string_eigen.py をダウンロード <../examples/ch13_ode_bvp/bvp_string_eigen.py>`

差分近似の固有値の精度
^^^^^^^^^^^^^^^^^^^^^^

この行列の固有値と固有ベクトルは厳密に求まる。固有ベクトルの第 :math:`j` 成分を :math:`\sin(k\pi x_j)` とおいて代入すると、三角関数の加法定理から

.. math::
   :label: eq-ch13-discrete-eigen

   \lambda_k^{(h)} = \frac{4}{h^2}\sin^2\left(\frac{k\pi h}{2}\right) = (k\pi)^2\left(1 - \frac{(k\pi h)^2}{12} + O(h^4)\right)

を得る（確認問題）。固有ベクトルは厳密な固有関数を格子点で標本化したものそのものであり、固有値の相対誤差は :math:`-(k\pi h)^2/12` である。

.. literalinclude:: _generated/outputs/bvp_string_eigen.txt
   :language: text

.. figure:: _generated/images/fig_ch13_string.svg
   :name: fig-ch13-string
   :width: 100%

   弦の振動の固有値問題（:math:`n = 50`）。左: 固有値の差分近似と厳密値、右: 低次のモードの固有ベクトル

実行結果と\ :numref:`fig-ch13-string` から、低次のモードの固有値は 2 次の精度で正確だが、番号 :math:`k` が大きくなると誤差が急に増えることが分かる。:math:`k = 49`\ （:math:`n = 50` での最大）では、差分近似の固有値は厳密値の半分以下である。差分近似の固有値はすべて上限 :math:`4/h^2` 以下に収まる。:math:`k` が大きいモードは 1 波長あたりの格子点が少なく、差分で正しく表せないからである。したがって、格子は\ **関心のあるモードの波長を十分な点数で分解できる**\ 細かさにする必要がある。目安として、相対誤差を 1 % 以下にするには :math:`k\pi h \le 0.35` 程度、すなわち 1 波長（:math:`2/k`）に約 18 点以上が必要である。

この結果は :ref:`14 章 <ch14>`\ でも重要になる。熱方程式 :math:`u_t = u_{xx}` を空間だけ差分化すると :math:`\bm{u}' = -A_h\bm{u}` という常微分方程式の連立系になり（線の方法）、その固有値は :math:`-\lambda_k^{(h)}` である。最大の固有値の大きさ :math:`4/h^2` が :ref:`12 章 <ch12>`\ の前進オイラー法の安定条件 :math:`\Delta t\,|\lambda| \le 2` に入るので、:math:`\Delta t \le h^2/2` という厳しい制限が生じる。格子を細かくするほど問題が硬くなるのである。

.. _ch13-solve-bvp:

SciPy による求解
----------------

``scipy.integrate.solve_bvp`` は、1 階の連立方程式 :math:`\bm{y}' = \bm{f}(x, \bm{y}, \bm{p})` と境界条件 :math:`\bm{b}(\bm{y}(a), \bm{y}(b), \bm{p}) = \bm{0}` の形の境界値問題を解く。内部では、区間を小区間に分け、各小区間で解を 3 次多項式で近似して、両端と中点で微分方程式を満たすように決める（選点法、4 次の精度）。得られた非線形の連立方程式をニュートン法で解き、残差が大きい小区間に格子点を追加することを繰り返す。差分法とシューティング法の中間のような方法であり、格子の自動調整を備えている。

使い方の要点は次のとおりである。

- 高階の方程式は :ref:`12 章 <ch12>`\ と同じく 1 階化する。右辺 ``fun(x, y)`` は、``x`` が形状 ``(m,)`` の配列、``y`` が形状 ``(n, m)`` の配列（各列が 1 つの点）で呼ばれ、同じ形状の配列を返す。``solve_ivp`` と違い、すべての点をまとめて計算するように書く。
- 境界条件 ``bc(ya, yb)`` は、両端の値から残差の配列を返す。
- 初期の格子 ``x`` と、各点での解の初期推定 ``y`` を与える。非線形の問題では、初期推定によってどの解に収束するかが決まる。
- 未知のパラメータ ``p`` を含めることができる。その場合は、パラメータの個数だけ境界条件を増やす。
- ``tol`` は残差の許容誤差、``max_nodes`` は格子点数の上限である。``sol.success`` で収束したかを必ず確かめる。

次のサンプルでは、ブラトゥ問題（:math:`\lambda = 1`）を 2 つの初期推定から解き、さらに固有値問題 :eq:`eq-ch13-eigen` を、固有値 :math:`\lambda` を未知のパラメータとして解く。固有値問題では :math:`u` の定数倍も解になるので、大きさを決める正規化条件 :math:`u'(0) = 1` を 3 つ目の境界条件として加える。

.. literalinclude:: ../examples/ch13_ode_bvp/bvp_solve_bvp_demo.py
   :language: python
   :lines: 14-31
   :linenos:
   :caption: bvp_solve_bvp_demo.py（右辺と境界条件）

:download:`bvp_solve_bvp_demo.py をダウンロード <../examples/ch13_ode_bvp/bvp_solve_bvp_demo.py>`

.. literalinclude:: _generated/outputs/bvp_solve_bvp_demo.txt
   :language: text

ブラトゥ問題では、小さい初期推定から下側の解、大きい初期推定から上側の解が得られ、どちらも厳密解との差は :math:`10^{-8}` 程度である。上側の解は変化が大きいので、格子点が自動的に 193 点まで増やされている。固有値問題では、初期推定の形（:math:`\sin(k\pi x)`）に応じて :math:`k` 番目の固有値 :math:`(k\pi)^2` が求まる。:math:`k = 3` では初期推定の値 100 から 88.83 に収束しており、固有値の初期推定が多少ずれていても関数の形が合っていれば正しい固有値に収束する。

まとめ
------

- 境界値問題は条件が区間の両端に分かれた問題であり、解が存在しない場合や複数ある場合がある。
- シューティング法は、未知の初期値 :math:`s` に対する右端のずれ :math:`F(s)` の根を求める問題に帰着する。初期値問題のソルバーをそのまま使えるが、初期値問題が不安定（増大する解を含む）だと破綻する。
- 差分法は 2 階微分を中心差分で置き換え、三重対角行列の連立方程式に帰着する。トーマス法（``solve_banded``）で :math:`O(n)` で解け、誤差は :math:`O(h^2)` である。
- ノイマン条件は仮想点と中心差分で近似すると 2 次の精度を保てる。片側差分では全体の精度が 1 次に落ちる。
- 非線形の境界値問題は、差分化した方程式をニュートン法で解く。ヤコビ行列も三重対角になる。解の個数や折り返し点に注意し、初期値を工夫する。
- 弦の振動のような固有値問題は、対称三重対角行列の固有値問題になる。低次のモードは 2 次の精度で求まるが、高次のモードの誤差は大きい。
- 実務では ``solve_bvp`` を使い、初期推定と ``sol.success`` に注意する。未知のパラメータ（固有値など）も扱える。

確認問題
--------

.. _ex-ch13-1:

**問 13.1**\ （計算・導出）右端のノイマン条件 :math:`u'(1) = g` を仮想点で扱うとき、境界の近似 :eq:`eq-ch13-ghost` の打ち切り誤差が :math:`O(h^2)` であることを示し、式 :eq:`eq-ch13-ghost-row` を導け。また、この最後の行を 2 で割ると行列全体が対称になることを確かめよ。:ref:`→ 解答 <ans-ch13-1>`

.. _ex-ch13-2:

**問 13.2**\ （計算・導出）行列 :math:`A_h = h^{-2}\,\mathrm{tridiag}(-1, 2, -1)`\ （大きさ :math:`n - 1`、:math:`h = 1/n`）について、第 :math:`j` 成分が :math:`\sin(k\pi jh)` のベクトルが固有ベクトルであることを示し、固有値の式 :eq:`eq-ch13-discrete-eigen` とその相対誤差の主要項を導け。:ref:`→ 解答 <ans-ch13-2>`

.. _ex-ch13-3:

**問 13.3**\ （実装）線形の境界値問題 :math:`u'' = m^2u`、:math:`u(0) = 1`、:math:`u(1) = 0` を、:math:`s = 0` と :math:`s = 1` の 2 回の試行の重ね合わせによるシューティング法で解け。:math:`m = 2, 10, 20, 30, 40` について、厳密解 :math:`\sinh(m(1 - x))/\sinh m` との誤差を差分法と比べ、結果を説明せよ。:ref:`→ 解答 <ans-ch13-3>`

.. _ex-ch13-4:

**問 13.4**\ （考察）ブラトゥ問題で、:math:`\lambda` を 0 から少しずつ大きくしながら、前の解を初期値にしてニュートン法で解いていく（パラメータ継続法）。:math:`\lambda` が :math:`\lambda_c` に近づくと何が起こるかを、ヤコビ行列の性質と\ :numref:`fig-ch13-bratu` の右の図を使って説明せよ。:ref:`→ 解答 <ans-ch13-4>`

.. _ex-ch13-5:

**問 13.5**\ （実装）フィンの先端から周囲へ熱が逃げる場合、右端の条件はロバン条件 :math:`u'(1) + \beta u(1) = 0` になる。:math:`m = 2`、:math:`\beta = 1.5`、:math:`u(0) = 1` として、この条件を仮想点で扱う差分法を実装し、厳密解との誤差が 2 次で収束することを確かめよ。:ref:`→ 解答 <ans-ch13-5>`
