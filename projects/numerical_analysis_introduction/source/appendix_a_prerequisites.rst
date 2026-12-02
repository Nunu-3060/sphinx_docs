.. _app-a:

付録 A 前提知識の確認
=====================

本書で前提とする数学の事項（テイラー展開、ベクトルと行列のノルム、固有値と対角化、対称正定値行列、常微分方程式の解の存在と一意性）を、証明を省いて要点だけまとめる。本文を読んでいて記号や定理を確かめたくなったときに参照してほしい。詳しい説明と証明は、微分積分・線形代数・常微分方程式の教科書（:ref:`付録 E <app-e>`）を参照のこと。

.. _app-a-taylor:

テイラー展開
------------

1 変数のテイラー展開
^^^^^^^^^^^^^^^^^^^^

関数 :math:`f` が点 :math:`x` を含む区間で :math:`n + 1` 回連続微分可能なとき、

.. math::
   :label: eq-app-a-taylor

   f(x + h) = f(x) + h f'(x) + \frac{h^2}{2!} f''(x) + \cdots + \frac{h^n}{n!} f^{(n)}(x) + R_{n+1}

が成り立つ。剰余項 :math:`R_{n+1}` は、:math:`x` と :math:`x + h` の間のある数 :math:`\xi` を使って

.. math::
   :label: eq-app-a-remainder

   R_{n+1} = \frac{h^{n+1}}{(n + 1)!} f^{(n+1)}(\xi)

と書ける（ラグランジュの剰余）。積分の形 :math:`R_{n+1} = \frac{1}{n!}\int_0^h (h - s)^n f^{(n+1)}(x + s)\,ds` で書くこともある。:math:`\xi` の具体的な値は分からないが、:math:`|f^{(n+1)}|` の上限 :math:`M` が分かれば :math:`|R_{n+1}| \le \frac{M |h|^{n+1}}{(n + 1)!}` と評価できる。したがって :math:`h \to 0` で :math:`R_{n+1} = O(h^{n+1})` である（:math:`O` 記法は :ref:`2 章 <ch02>`）。

数値解析では、テイラー展開は誤差の次数を導く基本的な道具である。たとえば :math:`f(x + h)` と :math:`f(x - h)` の展開

.. math::

   f(x \pm h) = f(x) \pm h f'(x) + \frac{h^2}{2} f''(x) \pm \frac{h^3}{6} f'''(x) + O(h^4)

の差をとると :math:`\frac{f(x + h) - f(x - h)}{2h} = f'(x) + \frac{h^2}{6} f'''(x) + O(h^4)` となり、中心差分の誤差が :math:`O(h^2)` であることが分かる（:ref:`3 章 <ch03>`、:ref:`10 章 <ch10>`）。

よく使う展開を挙げておく（いずれも :math:`x \to 0`）。

.. math::

   \begin{aligned}
   e^x &= 1 + x + \frac{x^2}{2} + \frac{x^3}{6} + O(x^4), &
   \log(1 + x) &= x - \frac{x^2}{2} + \frac{x^3}{3} + O(x^4), \\
   \sin x &= x - \frac{x^3}{6} + O(x^5), &
   \cos x &= 1 - \frac{x^2}{2} + \frac{x^4}{24} + O(x^6), \\
   \frac{1}{1 - x} &= 1 + x + x^2 + O(x^3), &
   \sqrt{1 + x} &= 1 + \frac{x}{2} - \frac{x^2}{8} + O(x^3)
   \end{aligned}

関連して、次の 2 つの定理もよく使う。

- **平均値の定理**: :math:`f` が :math:`[a, b]` で連続、:math:`(a, b)` で微分可能なら、:math:`f(b) - f(a) = f'(\xi)(b - a)` を満たす :math:`\xi \in (a, b)` がある（式 :eq:`eq-app-a-taylor` の :math:`n = 0` の場合）。
- **中間値の定理**: :math:`f` が :math:`[a, b]` で連続で :math:`f(a)` と :math:`f(b)` の符号が異なれば、:math:`f(c) = 0` となる :math:`c \in (a, b)` がある（二分法の根拠。:ref:`4 章 <ch04>`）。

多変数のテイラー展開
^^^^^^^^^^^^^^^^^^^^

:math:`n` 変数の関数 :math:`f(\bm{x})`\ （:math:`\bm{x} = (x_1, \ldots, x_n)^\top`）が 2 回連続微分可能なとき、

.. math::
   :label: eq-app-a-taylor-multi

   f(\bm{x} + \bm{h}) = f(\bm{x}) + \nabla f(\bm{x})^\top \bm{h} + \frac{1}{2}\bm{h}^\top H(\bm{x})\,\bm{h} + O(\|\bm{h}\|^3)

が成り立つ（最後の項は 3 回連続微分可能な場合）。ここで :math:`\nabla f = (\partial f/\partial x_1, \ldots, \partial f/\partial x_n)^\top` は\ **勾配**、:math:`H = (\partial^2 f / \partial x_i \partial x_j)` は\ **ヘッセ行列**\ （Hessian）である。ヘッセ行列は対称行列である。最適化（:ref:`15 章 <ch15>`）では、勾配が 0 でヘッセ行列が正定値（後述）の点が極小点になる。

ベクトル値関数 :math:`\bm{F}: \mathbb{R}^n \to \mathbb{R}^m` については、

.. math::
   :label: eq-app-a-jacobian

   \bm{F}(\bm{x} + \bm{h}) = \bm{F}(\bm{x}) + J(\bm{x})\,\bm{h} + O(\|\bm{h}\|^2), \qquad J_{ij} = \frac{\partial F_i}{\partial x_j}

となる。:math:`J` を\ **ヤコビ行列**\ （Jacobian）という。多変数のニュートン法（:ref:`4 章 <ch04>`）は、この 1 次の近似を 0 とおいて :math:`\bm{h}` を求める方法である。

.. _app-a-norms:

ベクトルと行列のノルム
----------------------

ベクトルのノルム
^^^^^^^^^^^^^^^^

ベクトルの「大きさ」を測る関数 :math:`\|\cdot\|` で、次の 3 つの性質を満たすものを\ **ノルム**\ という。

1. :math:`\|\bm{x}\| \ge 0`、等号は :math:`\bm{x} = \bm{0}` のときに限る。
2. :math:`\|\alpha \bm{x}\| = |\alpha|\,\|\bm{x}\|`\ （:math:`\alpha` はスカラー）。
3. :math:`\|\bm{x} + \bm{y}\| \le \|\bm{x}\| + \|\bm{y}\|`\ （三角不等式）。

よく使うのは次の :math:`p` ノルムである。

.. math::
   :label: eq-app-a-vector-norms

   \|\bm{x}\|_1 = \sum_{i=1}^{n} |x_i|, \qquad
   \|\bm{x}\|_2 = \left(\sum_{i=1}^{n} |x_i|^2\right)^{1/2}, \qquad
   \|\bm{x}\|_\infty = \max_{1 \le i \le n} |x_i|

:math:`\|\cdot\|_2` は通常の長さ（ユークリッドノルム）であり、本書で添字の無い :math:`\|\cdot\|` は 2 ノルムを表す。NumPy では ``np.linalg.norm(x, ord)`` で計算できる（``ord`` は 1、2、``np.inf``。省略すると 2 ノルム）。

有限次元では、すべてのノルムは同値である。たとえば :math:`\|\bm{x}\|_\infty \le \|\bm{x}\|_2 \le \|\bm{x}\|_1 \le \sqrt{n}\,\|\bm{x}\|_2 \le n\,\|\bm{x}\|_\infty` が成り立つ。したがって「誤差が 0 に収束するか」はノルムの選び方によらない。ただし、定数に :math:`n` が含まれるので、格子点の数 :math:`n` を増やしていく離散化の誤差を比べるときは、どのノルムで測るかを決めておく必要がある（格子の場合は :math:`\sqrt{h}\,\|\cdot\|_2` のように刻み幅で重みを付けた 2 ノルムもよく使う）。

行列のノルム
^^^^^^^^^^^^

行列 :math:`A` に対しても、上の 3 つの性質を満たすノルムを考える。ベクトルのノルム :math:`\|\cdot\|` から

.. math::
   :label: eq-app-a-induced

   \|A\| = \max_{\bm{x} \ne \bm{0}} \frac{\|A\bm{x}\|}{\|\bm{x}\|}

で定めたものを、そのベクトルのノルムから\ **誘導された行列ノルム**\ （作用素ノルム）という。「:math:`A` を掛けるとベクトルの長さが最大で何倍になるか」を表す。定義から次が成り立つ。

.. math::
   :label: eq-app-a-consistent

   \|A\bm{x}\| \le \|A\|\,\|\bm{x}\|, \qquad \|AB\| \le \|A\|\,\|B\|, \qquad \|I\| = 1

:math:`p = 1, 2, \infty` に対する誘導ノルムは、次のように計算できる。

.. list-table:: 誘導された行列ノルム
   :name: tab-app-a-matrix-norms
   :header-rows: 1
   :widths: 25 75

   * - ノルム
     - 計算方法
   * - :math:`\|A\|_1`
     - 列ごとの絶対値の和の最大値 :math:`\max_j \sum_i |a_{ij}|`
   * - :math:`\|A\|_\infty`
     - 行ごとの絶対値の和の最大値 :math:`\max_i \sum_j |a_{ij}|`
   * - :math:`\|A\|_2`
     - 最大の特異値 :math:`\sigma_{\max}(A) = \sqrt{\lambda_{\max}(A^\top A)}`。:math:`A` が対称なら :math:`\max_i |\lambda_i(A)|`

誘導ノルムではないが、よく使う行列ノルムに\ **フロベニウスノルム**\ （Frobenius norm）

.. math::
   :label: eq-app-a-frobenius

   \|A\|_F = \left(\sum_{i,j} |a_{ij}|^2\right)^{1/2} = \sqrt{\operatorname{tr}(A^\top A)}

がある。行列を長いベクトルとみなした 2 ノルムであり、計算が簡単である。:math:`\|A\|_2 \le \|A\|_F \le \sqrt{n}\,\|A\|_2` が成り立ち、:math:`\|AB\|_F \le \|A\|_F \|B\|_F` も満たす（:math:`\|I\|_F = \sqrt{n}` なので誘導ノルムではない）。NumPy では ``np.linalg.norm(A, ord)`` で ``ord`` に 1、2、``np.inf``、``"fro"`` を指定する（行列の既定はフロベニウスノルム）。

行列のノルムを使って、行列の\ **条件数** :math:`\cond(A) = \|A\|\,\|A^{-1}\|` が定義される（:ref:`3 章 <ch03>`、:ref:`5 章 <ch05>`）。2 ノルムでは :math:`\cond_2(A) = \sigma_{\max}/\sigma_{\min}` である。NumPy の ``np.linalg.cond(A)`` は既定で 2 ノルムの条件数を返す。

スペクトル半径
^^^^^^^^^^^^^^

正方行列 :math:`A` の固有値の絶対値の最大値 :math:`\rho(A) = \max_i |\lambda_i|` を\ **スペクトル半径**\ という。任意の誘導ノルムについて :math:`\rho(A) \le \|A\|` が成り立つ。また、:math:`A^k \to O`\ （:math:`k \to \infty`）となるための必要十分条件は :math:`\rho(A) < 1` である。この事実は、反復法 :math:`\bm{x}_{k+1} = M\bm{x}_k + \bm{c}` の収束条件（:ref:`6 章 <ch06>`）や、差分法の安定性（:ref:`14 章 <ch14>`）の基礎になる。

.. _app-a-eigen:

固有値と対角化
--------------

固有値と固有ベクトル
^^^^^^^^^^^^^^^^^^^^

正方行列 :math:`A`\ （:math:`n \times n`）に対して、

.. math::
   :label: eq-app-a-eigen

   A\bm{v} = \lambda \bm{v}, \qquad \bm{v} \ne \bm{0}

を満たす数 :math:`\lambda` を\ **固有値**、:math:`\bm{v}` を\ **固有ベクトル**\ という。固有値は特性方程式 :math:`\det(A - \lambda I) = 0` の根であり、重複を含めて :math:`n` 個ある（実行列でも複素数になり得る）。固有値の和は :math:`A` の対角成分の和（トレース）に、積は行列式に等しい。

固有値の位置の大まかな見積もりには、ゲルシュゴリンの定理（Gershgorin circle theorem）が便利である。:math:`A` のすべての固有値は、複素平面上の円板

.. math::

   D_i = \left\{ z : |z - a_{ii}| \le \sum_{j \ne i} |a_{ij}| \right\}, \qquad i = 1, \ldots, n

の和集合に含まれる。たとえば対角成分が正で、各行で対角成分が非対角成分の絶対値の和より大きい（狭義の優対角）対称行列は、固有値がすべて正、すなわち正定値（後述）である。

対角化
^^^^^^

:math:`A` が :math:`n` 個の 1 次独立な固有ベクトル :math:`\bm{v}_1, \ldots, \bm{v}_n` を持つとき、それらを並べた行列 :math:`V = (\bm{v}_1, \ldots, \bm{v}_n)` と :math:`\Lambda = \diag(\lambda_1, \ldots, \lambda_n)` を使って

.. math::
   :label: eq-app-a-diag

   A = V \Lambda V^{-1}

と書ける。これを\ **対角化**\ という。固有値がすべて異なれば対角化できる。対角化できると、:math:`A^k = V\Lambda^k V^{-1}` や :math:`e^{tA} = V e^{t\Lambda} V^{-1}` が簡単に計算でき、線形の漸化式 :math:`\bm{x}_{k+1} = A\bm{x}_k` や線形の微分方程式 :math:`\bm{y}' = A\bm{y}` が成分ごとの独立な式に分解される。たとえば :math:`\bm{y}' = A\bm{y}` の解は固有ベクトルの方向の成分ごとに :math:`e^{\lambda_i t}` で変化する。この考え方は、常微分方程式の解法の安定性（:ref:`12 章 <ch12>`、試験方程式 :math:`y' = \lambda y`）や、固有振動モード（:ref:`7 章 <ch07>`）の基礎である。

なお、すべての行列が対角化できるわけではない（例: :math:`\begin{pmatrix} 1 & 1 \\ 0 & 1 \end{pmatrix}`）。また、対角化できても :math:`V` の条件数が大きいと、:math:`V\Lambda V^{-1}` を使った計算は丸め誤差に弱い。

対称行列
^^^^^^^^

実対称行列 :math:`A = A^\top` は特に良い性質を持つ。

- 固有値はすべて実数である。
- 異なる固有値に属する固有ベクトルは直交する。
- 直交行列 :math:`Q`\ （:math:`Q^\top Q = I`）によって必ず対角化できる: :math:`A = Q\Lambda Q^\top`。

直交行列はベクトルの 2 ノルムを変えない（:math:`\|Q\bm{x}\|_2 = \|\bm{x}\|_2`）ので、:math:`\cond_2(Q) = 1` であり、直交行列を使った計算は数値的に安定である（QR 分解や QR 法。:ref:`7 章 <ch07>`、:ref:`9 章 <ch09>`）。対称行列では :math:`\|A\|_2 = \max_i |\lambda_i|` が成り立つ。NumPy では、対称行列の固有値は ``np.linalg.eigh`` で、一般の行列の固有値は ``np.linalg.eig`` で求める。

また、対称行列 :math:`A` と :math:`\bm{x} \ne \bm{0}` に対する\ **レイリー商** :math:`R(\bm{x}) = \frac{\bm{x}^\top A\bm{x}}{\bm{x}^\top\bm{x}}` は、最小の固有値と最大の固有値の間の値をとる: :math:`\lambda_{\min} \le R(\bm{x}) \le \lambda_{\max}`。

.. _app-a-spd:

対称正定値行列
--------------

対称行列 :math:`A` が、すべての :math:`\bm{x} \ne \bm{0}` について

.. math::
   :label: eq-app-a-spd

   \bm{x}^\top A\bm{x} > 0

を満たすとき、:math:`A` を\ **対称正定値行列**\ （symmetric positive definite matrix）という。:math:`\ge 0` の場合は半正定値という。次の条件はどれも同値である。

1. :math:`A` は対称正定値である。
2. :math:`A` の固有値がすべて正である。
3. :math:`A = LL^\top` と、対角成分が正の下三角行列 :math:`L` で分解できる（コレスキー分解。:ref:`5 章 <ch05>`）。
4. :math:`A` の左上の :math:`k \times k` の小行列の行列式（首座小行列式）がすべて正である（シルベスターの判定法）。

対称正定値行列は数値解析のいたるところに現れる。最小二乗法の正規方程式の行列 :math:`A^\top A`\ （:math:`A` の列が 1 次独立のとき。:ref:`9 章 <ch09>`）、ポアソン方程式などを差分法で離散化した行列（符号を調整したもの。:ref:`6 章 <ch06>`、:ref:`14 章 <ch14>`）、ばね・質点系の剛性行列や質量行列（:ref:`7 章 <ch07>`）などである。

対称正定値行列は、次の性質のために扱いやすい。

- 連立一次方程式 :math:`A\bm{x} = \bm{b}` は、ピボット選択なしのコレスキー分解で安定に解ける（ガウスの消去法の約半分の計算量）。
- 2 次関数 :math:`\phi(\bm{x}) = \frac{1}{2}\bm{x}^\top A\bm{x} - \bm{b}^\top\bm{x}` は、:math:`A\bm{x} = \bm{b}` の解でただ 1 つの最小値をとる。共役勾配法（:ref:`6 章 <ch06>`）はこの最小化として導かれる。
- 2 ノルムの条件数は :math:`\cond_2(A) = \lambda_{\max}/\lambda_{\min}` と固有値で表せる。

ある行列が対称正定値かどうかを数値的に調べるには、コレスキー分解（``np.linalg.cholesky``）が成功するかを試すのが実用的である（正定値でなければ ``LinAlgError`` になる）。

.. _app-a-ode:

常微分方程式の解の存在と一意性
------------------------------

初期値問題
^^^^^^^^^^

常微分方程式の初期値問題

.. math::
   :label: eq-app-a-ivp

   \frac{d\bm{y}}{dt} = \bm{f}(t, \bm{y}), \qquad \bm{y}(t_0) = \bm{y}_0

を考える（:math:`\bm{y}` はベクトルでもよい）。高階の微分方程式は、導関数を新しい未知数とみなして 1 階の連立方程式に書き直せる。たとえば :math:`y'' = g(t, y, y')` は :math:`\bm{y} = (y, y')^\top` とおけば :math:`\bm{y}' = (y', g(t, y, y'))^\top` となる（:ref:`12 章 <ch12>`）。数値解法を使う前に、解が存在し、ただ 1 つに決まることを確かめておく必要がある。

リプシッツ条件と解の存在・一意性
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

ある定数 :math:`L` が存在して、考えている範囲のすべての :math:`t, \bm{y}, \bm{z}` について

.. math::
   :label: eq-app-a-lipschitz

   \|\bm{f}(t, \bm{y}) - \bm{f}(t, \bm{z})\| \le L\,\|\bm{y} - \bm{z}\|

が成り立つとき、:math:`\bm{f}` は :math:`\bm{y}` について\ **リプシッツ条件**\ （Lipschitz condition）を満たすといい、:math:`L` をリプシッツ定数という。:math:`\bm{f}` が :math:`\bm{y}` について連続微分可能で、ヤコビ行列 :math:`\partial\bm{f}/\partial\bm{y}` のノルムが :math:`L` 以下なら、リプシッツ条件が成り立つ（平均値の定理による）。

**解の存在と一意性の定理**\ （ピカール・リンデレフの定理、Picard–Lindelöf theorem）\ : :math:`\bm{f}` が :math:`t` について連続で、:math:`(t_0, \bm{y}_0)` の近くで :math:`\bm{y}` についてリプシッツ条件を満たすなら、初期値問題 :eq:`eq-app-a-ivp` の解は :math:`t_0` を含むある区間で存在し、ただ 1 つである。リプシッツ条件が :math:`\bm{y}` 全体で（大域的に）成り立てば、解は :math:`t` の全区間で存在する。

条件が満たされない場合の例を挙げる。

- :math:`y' = y^2`、:math:`y(0) = 1` の解は :math:`y = 1/(1 - t)` で、:math:`t = 1` で無限大に発散する（爆発）。:math:`f(y) = y^2` は :math:`y` の有界な範囲ではリプシッツ条件を満たすが、全体では満たさないので、解は局所的にしか存在しない。数値解法でこのような問題を解くと、:math:`t = 1` を越えた先でも何らかの数が出てくることがあるので注意が必要である。
- :math:`y' = \sqrt{|y|}`、:math:`y(0) = 0` は、:math:`y = 0` も :math:`y = t^2/4`\ （:math:`t \ge 0`）も解である。:math:`\sqrt{|y|}` は :math:`y = 0` でリプシッツ条件を満たさず、解が一意でない。

初期値に対する連続依存性
^^^^^^^^^^^^^^^^^^^^^^^^

リプシッツ条件の下では、初期値が少し異なる 2 つの解 :math:`\bm{y}(t)`、:math:`\bm{z}(t)` の差は

.. math::
   :label: eq-app-a-gronwall

   \|\bm{y}(t) - \bm{z}(t)\| \le e^{L(t - t_0)}\,\|\bm{y}_0 - \bm{z}_0\|

で抑えられる（グロンウォールの不等式から導かれる）。初期値の誤差が時間とともに最大で :math:`e^{L(t - t_0)}` 倍に拡大され得ることを意味し、これは初期値問題の\ **条件数**\ にあたる（:ref:`3 章 <ch03>`）。:math:`L(t - t_0)` が大きい問題、たとえばカオス的な力学系の長時間の計算では、どれほど正確な数値解法を使っても、初期値や途中の丸め誤差の影響で解の軌道そのものは予測できなくなる。一方、:math:`y' = -100y` のように解が速く減衰する問題では、:math:`L = 100` と大きくても誤差は実際には減衰するので、式 :eq:`eq-app-a-gronwall` は過大評価になる。このように解が速く減衰する成分を含む問題は「硬い」問題と呼ばれ、陽解法では刻み幅が安定性によって強く制限される（:ref:`12 章 <ch12>`）。

数値解法の誤差解析（オイラー法の大域誤差が :math:`O(h)` であることなど）も、リプシッツ条件を使って各ステップの誤差の伝わり方を評価することで行われる（:ref:`12 章 <ch12>`）。
