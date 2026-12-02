.. _ch14:

偏微分方程式と差分法
====================

熱の伝わり方、物質の流れ、弦や膜の振動、静電場や定常の温度分布など、空間に広がった量の振る舞いは偏微分方程式で表される。本章では、偏微分方程式を格子の上で近似して解く\ **差分法**\ を中心に、3 つの型（放物型・双曲型・楕円型）の代表的な方程式を取り上げる。常微分方程式（:ref:`12 章 <ch12>`）との最大の違いは、時間の刻み幅 :math:`\Delta t` と空間の格子幅 :math:`\Delta x` の\ **組み合わせ**\ が安定性を決めることである。熱方程式の陽解法は :math:`\Delta t \le \Delta x^2/(2\alpha)` を破ると一瞬で発散し、移流方程式を素直な中心差分で解くと刻み幅をどれだけ小さくしても発散する。本章では、こうした失敗の仕組みをフォン・ノイマンの安定性解析で説明し、陰解法・風上差分・CFL 条件などの対処法を導く。後半では、ポアソン方程式を疎行列の連立 1 次方程式に帰着させて解き、収束の理論的な枠組み（ラックスの同等定理）、有限体積法・有限要素法との関係、実務でよく使う線の方法を紹介する。

.. _ch14-classification:

偏微分方程式の分類
------------------

2 変数の関数 :math:`u(x, y)` に対する 2 階の線形偏微分方程式

.. math::
   :label: eq-ch14-general

   A\,u_{xx} + 2B\,u_{xy} + C\,u_{yy} + (\text{lower-order terms}) = 0

は、2 階の項の係数で決まる判別式 :math:`B^2 - AC` の符号によって 3 つの型に分類される。:math:`B^2 - AC < 0` なら\ **楕円型**、:math:`B^2 - AC = 0` なら\ **放物型**、:math:`B^2 - AC > 0` なら\ **双曲型**\ である。名前は 2 次曲線 :math:`A x^2 + 2Bxy + C y^2 = 1` の分類に由来する。係数が場所によって変わる場合は、型も場所ごとに決まる。

分類は単なる名前ではなく、解の性質と、数値計算で何に注意すべきかを教えてくれる。代表的な方程式とその性質を\ :numref:`tab-ch14-classification` にまとめる。ここで :math:`\alpha > 0` は熱拡散率、:math:`c` は波や流れの速さである。

.. list-table:: 偏微分方程式の 3 つの型
   :name: tab-ch14-classification
   :header-rows: 1
   :widths: 12 26 30 32

   * - 型
     - 代表的な方程式
     - 解の性質
     - 数値計算での主な課題
   * - 楕円型
     - ポアソン方程式 :math:`-(u_{xx} + u_{yy}) = f`
     - 定常状態を表す。領域内のどの点の値も境界全体の値に依存する。解は滑らか。
     - 全格子点が連立する大規模な疎行列の連立 1 次方程式を解く（:ref:`6 章 <ch06>`）。
   * - 放物型
     - 熱方程式 :math:`u_t = \alpha u_{xx}`
     - 拡散を表す。初期値の細かい凹凸は急速に減衰し、解は滑らかになる。
     - 時間発展の安定条件が厳しい（:math:`\Delta t \propto \Delta x^2`）。空間を離散化した系は硬い。
   * - 双曲型
     - 波動方程式 :math:`u_{tt} = c^2 u_{xx}`、移流方程式 :math:`u_t + c u_x = 0`
     - 波の伝播を表す。情報は有限の速さで特性曲線に沿って伝わり、不連続も減衰せずに運ばれる。
     - CFL 条件（:math:`\Delta t \propto \Delta x`）、数値拡散と数値振動。

熱方程式を :math:`\alpha u_{xx} - u_t = 0` と書いて式 :eq:`eq-ch14-general` の :math:`y` を :math:`t` と読み替えると、2 階の項は :math:`u_{xx}` だけなので :math:`A = \alpha`、:math:`B = C = 0` で :math:`B^2 - AC = 0` となり、放物型である。波動方程式を :math:`c^2 u_{xx} - u_{tt} = 0` と書くと :math:`A = c^2`、:math:`B = 0`、:math:`C = -1` なので :math:`B^2 - AC = c^2 > 0` で双曲型である。移流方程式は 1 階の方程式だが、情報が特性曲線 :math:`x - ct = \text{const}` に沿って有限の速さで伝わる点で双曲型に分類される。

偏微分方程式には、方程式のほかに\ **境界条件**\ と（時間発展の問題では）\ **初期条件**\ が必要である。境界で値を指定するディリクレ境界条件（Dirichlet boundary condition）、法線方向の微分（流束）を指定するノイマン境界条件（Neumann boundary condition）、両端をつなげる周期境界条件がよく使われる。楕円型は境界値問題、放物型と双曲型は初期値・境界値問題として設定する。問題が「解が存在し、一意で、データに連続に依存する」とき\ **適切**\ （well-posed）であるといい、数値計算はこの前提の上に成り立つ。たとえば熱方程式を時間の逆向きに解く問題は適切ではなく、どんな数値解法でも安定には解けない。

.. _ch14-grid:

格子と差分近似
--------------

差分法では、空間と時間を格子に区切り、格子点での値だけを未知数とする。1 次元の区間 :math:`[0, L]` を :math:`N` 等分し、格子幅を :math:`\Delta x = L/N`、時間刻みを :math:`\Delta t` として

.. math::

   x_j = j\,\Delta x \quad (j = 0, 1, \dots, N), \qquad t_n = n\,\Delta t \quad (n = 0, 1, 2, \dots)

とおき、格子点 :math:`(x_j, t_n)` での近似値を :math:`u_j^n \approx u(x_j, t_n)` と書く。上付きの :math:`n` は時刻の添字であり、べき乗ではない。

偏微分を差分で置き換えるには、:ref:`10 章 <ch10>`\ で導いた差分公式をそのまま使う。時間微分の前進差分と、空間の 2 階微分の中心差分の打ち切り誤差は、テイラー展開から

.. math::
   :label: eq-ch14-fd

   \begin{aligned}
   \frac{u(x, t + \Delta t) - u(x, t)}{\Delta t} &= u_t + \frac{\Delta t}{2} u_{tt} + O(\Delta t^2), \\
   \frac{u(x + \Delta x, t) - 2u(x, t) + u(x - \Delta x, t)}{\Delta x^2} &= u_{xx} + \frac{\Delta x^2}{12} u_{xxxx} + O(\Delta x^4)
   \end{aligned}

である。前者は :math:`\Delta t` について 1 次、後者は :math:`\Delta x` について 2 次の精度を持つ。以下では、空間の 2 階差分を

.. math::

   \delta_x^2 u_j = u_{j+1} - 2u_j + u_{j-1}

と略記する。

差分スキームは、ある格子点の値を求めるのに周りのどの格子点を使うかで特徴付けられる。この点の組を\ **ステンシル**\ という。:numref:`fig-ch14-stencils` は、次節以降で扱う熱方程式の 3 つのスキームのステンシルである。左の FTCS では時刻 :math:`n+1` の値が時刻 :math:`n` の既知の値だけから直接計算できる（陽解法）。中央と右のスキームでは時刻 :math:`n+1` の未知の値どうしが結び付いているので、各ステップで連立 1 次方程式を解く必要がある（陰解法）。

.. figure:: _generated/images/fig_ch14_stencils.svg
   :name: fig-ch14-stencils
   :width: 95%

   熱方程式の差分スキームのステンシル（青: 時刻 :math:`n` の既知の値、橙: 時刻 :math:`n+1` の未知の値）

境界条件は格子の端で処理する。ディリクレ境界条件なら :math:`u_0^n` と :math:`u_N^n` に与えられた値を入れ、内部の点 :math:`j = 1, \dots, N-1` だけを未知数とする。周期境界条件なら :math:`u_{-1} = u_{N-1}`、:math:`u_N = u_0` のように端を折り返す（NumPy では ``np.roll`` で書ける）。ノイマン境界条件は、境界の外に仮想の点を置いて中心差分で微分を表すなどの方法で処理する。

.. _ch14-ftcs:

熱方程式の陽解法（FTCS）と安定条件
----------------------------------

1 次元の熱方程式

.. math::
   :label: eq-ch14-heat

   u_t = \alpha\,u_{xx} \quad (0 < x < 1,\ t > 0), \qquad u(0, t) = u(1, t) = 0, \qquad u(x, 0) = u_0(x)

を考える。時間微分を前進差分（Forward Time）、空間微分を中心差分（Centered Space）で置き換えると

.. math::

   \frac{u_j^{n+1} - u_j^n}{\Delta t} = \alpha\,\frac{u_{j+1}^n - 2u_j^n + u_{j-1}^n}{\Delta x^2}

となる。これを :math:`u_j^{n+1}` について解くと

.. math::
   :label: eq-ch14-ftcs

   u_j^{n+1} = u_j^n + r\,(u_{j+1}^n - 2u_j^n + u_{j-1}^n), \qquad r = \frac{\alpha\,\Delta t}{\Delta x^2}

が得られる。頭文字を取って **FTCS** スキームと呼ぶ。:math:`r` は\ **拡散数**\ と呼ばれる無次元の量で、FTCS の振る舞いはこの 1 つの数で決まる。各ステップの計算は配列のずらし（スライス）だけで書ける。

.. literalinclude:: ../examples/ch14_pde/heat_1d.py
   :language: python
   :pyobject: ftcs_step
   :linenos:
   :caption: heat_1d.py（FTCS の 1 ステップ）

:download:`heat_1d.py をダウンロード <../examples/ch14_pde/heat_1d.py>`

式 :eq:`eq-ch14-fd` から、FTCS の打ち切り誤差は :math:`O(\Delta t + \Delta x^2)` である。したがって :math:`\Delta t, \Delta x \to 0` で差分方程式は微分方程式に近づく。しかし、それだけでは数値解が厳密解に近づくとは限らない。式 :eq:`eq-ch14-ftcs` を

.. math::
   :label: eq-ch14-ftcs-convex

   u_j^{n+1} = r\,u_{j-1}^n + (1 - 2r)\,u_j^n + r\,u_{j+1}^n

と書き直すと、係数の和は :math:`r + (1 - 2r) + r = 1` である。:math:`r \le 1/2` なら 3 つの係数はすべて 0 以上なので、:math:`u_j^{n+1}` は隣り合う 3 点の値の重み付き平均になり、:math:`\max_j |u_j^{n+1}| \le \max_j |u_j^n|` が成り立つ。数値解は時間とともに大きくならず、熱が「平均化」される物理的な性質（最大値原理）が離散化の後も保たれる。一方 :math:`r > 1/2` では中央の係数 :math:`1 - 2r` が負になる。このとき、隣り合う点で符号が交互に変わる「ギザギザ」の成分 :math:`u_j^n = (-1)^j` を入れると :math:`u_j^{n+1} = (1 - 4r)(-1)^j` となり、:math:`|1 - 4r| > 1` なので 1 ステップごとに振幅が増える。

三角形の初期値 :math:`u_0(x) = 1 - |2x - 1|` を :math:`N = 40` の格子で解き、:math:`t = 0.05` での結果をフーリエ級数で求めた厳密解と比べると次のようになる。

.. literalinclude:: _generated/outputs/heat_1d.txt
   :language: text
   :lines: 1-7

:math:`r \le 0.5` では数値解は厳密解に近いが、:math:`r = 0.55` ではわずか 145 ステップで値が :math:`10^8` を超えた。:numref:`fig-ch14-heat-stability` は解の時間変化である。:math:`r = 0.4` では山がなだらかに下がっていくのに対し、:math:`r = 0.55` ではギザギザの成分が指数関数的に成長している。この成分は、三角形の頂点の角に含まれていたわずかな高周波成分が増幅されたものである。初期値が滑らかでも、丸め誤差が同じ役割を果たすので、ステップ数が増えればいずれ発散する。

.. figure:: _generated/images/fig_ch14_heat_stability.svg
   :name: fig-ch14-heat-stability
   :width: 95%

   熱方程式の FTCS（:math:`N = 40`）。左: :math:`r = 0.4`\ （安定）、右: :math:`r = 0.55`\ （不安定）

同じ計算を動画で示す。左右で同じ時刻まで進めているが、右の :math:`r = 0.55` ではギザギザの成分が成長して解が崩れる。

.. raw:: html

   <div class="video-figure"><video controls loop muted playsinline preload="metadata" src="_static/anim_ch14_heat.mp4"></video><p>動画: 熱方程式の FTCS（左: r = 0.4 で安定、右: r = 0.55 で不安定。灰色の線は厳密解）</p></div>

なお、:math:`r = 0.5` の誤差が :math:`r = 0.4` より 1 桁大きいのは、ギザギザの成分の倍率が :math:`1 - 4r = -1` となって減衰しないためである。安定の限界ちょうどでは、発散はしないものの高周波の成分が残り続ける。

安定条件 :math:`r \le 1/2` は、時間刻みに :math:`\Delta t \le \Delta x^2 / (2\alpha)` という制約を課す。格子幅を半分にすると時間刻みは 1/4 になり、格子点の数が 2 倍になるので、同じ時刻まで計算する手間は 8 倍になる。精度のためには :math:`\Delta t` を :math:`\Delta x` 程度にすれば十分な場面でも、安定性のために :math:`\Delta x^2` に比例する小さな刻み幅を強いられる。これが陽解法の弱点であり、後で述べる陰解法の動機になる。

.. _ch14-von-neumann:

フォン・ノイマンの安定性解析
----------------------------

前節では、ギザギザの成分を代入して不安定性を見つけた。これを一般化し、あらゆる波長の成分について調べる方法が\ **フォン・ノイマンの安定性解析**\ （von Neumann stability analysis）である。係数が定数の線形な差分スキームで、境界の影響を無視（周期境界を仮定）すると、格子上の任意の関数はフーリエモード :math:`e^{\mathrm{i} k x_j}` の重ね合わせで表せる。スキームが線形なので各モードは互いに混ざらず、1 ステップで定数倍されるだけである。そこで

.. math::
   :label: eq-ch14-mode

   u_j^n = G^n\,e^{\mathrm{i} j \theta}, \qquad \theta = k\,\Delta x \in [-\pi, \pi]

をスキームに代入して、1 ステップあたりの倍率 :math:`G(\theta)` を求める。:math:`G` を\ **増幅率**\ という（:math:`\mathrm{i}` は虚数単位であり、格子の添字 :math:`j` とは別のものである）。:math:`\theta` は 1 格子幅あたりの位相の変化で、:math:`\theta \approx 0` が格子に比べて波長の長いモード、:math:`\theta = \pi` が波長 :math:`2\Delta x` の最も細かいモード（ギザギザの成分）に当たる。すべての :math:`\theta` で

.. math::
   :label: eq-ch14-vn-condition

   |G(\theta)| \le 1

が成り立てば、どのモードも増幅されないので、スキームは安定である。厳密には :math:`|G| \le 1 + C\,\Delta t`\ （:math:`C` は定数）まで許されるが、本章で扱うスキームではすべて式 :eq:`eq-ch14-vn-condition` の形で判定できる。

FTCS（式 :eq:`eq-ch14-ftcs`）に式 :eq:`eq-ch14-mode` を代入し、両辺を :math:`G^n e^{\mathrm{i} j\theta}` で割ると

.. math::
   :label: eq-ch14-g-ftcs

   G = 1 + r\,(e^{\mathrm{i}\theta} - 2 + e^{-\mathrm{i}\theta}) = 1 - 2r\,(1 - \cos\theta) = 1 - 4r \sin^2\frac{\theta}{2}

が得られる。:math:`G` は実数で、:math:`\theta = 0` で最大値 1、:math:`\theta = \pi` で最小値 :math:`1 - 4r` をとる。したがって :math:`|G| \le 1` は :math:`1 - 4r \ge -1`、すなわち :math:`r \le 1/2` と同値であり、前節の結論が全モードについて確かめられた。

比較のため、熱方程式の厳密解では波数 :math:`k` のモードが :math:`e^{-\alpha k^2 t}` で減衰するので、1 ステップあたりの厳密な倍率は :math:`e^{-\alpha k^2 \Delta t} = e^{-r\theta^2}` である。差分スキームの増幅率がこれにどれだけ近いかが精度を表し、:math:`|G| \le 1` かどうかが安定性を表す。:numref:`fig-ch14-amplification` の左は、FTCS と次節の陰解法の増幅率である（右の移流方程式のスキームは後の節で説明する）。FTCS の :math:`r = 0.55` の曲線は :math:`\theta` が :math:`\pi` に近いところで灰色の帯（:math:`|G| \le 1`）からはみ出している。

.. figure:: _generated/images/fig_ch14_amplification.svg
   :name: fig-ch14-amplification
   :width: 95%

   増幅率 :math:`G(\theta)`。左: 熱方程式（灰色の帯は :math:`|G| \le 1`、点線は厳密な倍率 :math:`e^{-r\theta^2}`）、右: 移流方程式（:math:`\nu = 0.8`）の :math:`|G|`

増幅率は式から計算できるので、各スキームについて :math:`\max_\theta |G(\theta)|` を数値で確かめておく。サンプルの ``von_neumann.py`` は、本章で扱うスキームの増幅率を関数として定義し、:math:`\theta \in [0, \pi]` で最大値を求める（:math:`|G(-\theta)| = |G(\theta)|` なので半分の範囲で十分である）。

.. literalinclude:: _generated/outputs/von_neumann.txt
   :language: text

:download:`von_neumann.py をダウンロード <../examples/ch14_pde/von_neumann.py>`

FTCS の :math:`\max|G|` は :math:`r = 0.55` で 1.2、:math:`r = 10` で 39 となり、:math:`|1 - 4r|` に一致する。移流方程式の結果は :numref:`ch14-advection`\ で説明する。

フォン・ノイマンの解析は、係数が定数で周期境界の線形問題についての解析である。実際の問題では境界条件や変数係数、非線形項があるので、この条件は厳密には必要条件の目安にとどまる。それでも、多くの場合に実際の安定限界をよく予測するので、新しいスキームを作ったら最初に行うべき検査である。

.. _ch14-implicit:

陰解法とクランク・ニコルソン法
------------------------------

FTCS の厳しい安定条件を避けるには、空間の差分を新しい時刻 :math:`n+1` で評価すればよい。

.. math::
   :label: eq-ch14-btcs

   \frac{u_j^{n+1} - u_j^n}{\Delta t} = \alpha\,\frac{\delta_x^2 u_j^{n+1}}{\Delta x^2}
   \quad\Longleftrightarrow\quad
   -r\,u_{j-1}^{n+1} + (1 + 2r)\,u_j^{n+1} - r\,u_{j+1}^{n+1} = u_j^n

これは時間方向に後退オイラー法（:ref:`12 章 <ch12>`）を使ったものなので、本章でも\ **後退オイラー法**\ （backward Euler method）と呼ぶ。未知数 :math:`u_1^{n+1}, \dots, u_{N-1}^{n+1}` が互いに結び付いているので、各ステップで 3 重対角の連立 1 次方程式を解く必要がある。3 重対角行列はトーマス法（:ref:`5 章 <ch05>`）で :math:`O(N)` の手間で解けるので、1 ステップの手間は陽解法と同じ程度である。

増幅率は、式 :eq:`eq-ch14-mode` を代入して

.. math::

   G\,(1 + 4r\,s) = 1 \quad\Longrightarrow\quad G = \frac{1}{1 + 4r\,s}, \qquad s = \sin^2\frac{\theta}{2}

となる。:math:`r > 0` と :math:`0 \le s \le 1` から :math:`0 < G \le 1` がどんな :math:`r` でも成り立つので、後退オイラー法は\ **無条件安定**\ である。ただし時間方向は 1 次精度なので、打ち切り誤差は :math:`O(\Delta t + \Delta x^2)` である。

時間方向も 2 次精度にするには、空間の差分を時刻 :math:`n` と :math:`n+1` の平均で評価する。

.. math::
   :label: eq-ch14-cn

   \frac{u_j^{n+1} - u_j^n}{\Delta t} = \frac{\alpha}{2}\left( \frac{\delta_x^2 u_j^{n+1}}{\Delta x^2} + \frac{\delta_x^2 u_j^n}{\Delta x^2} \right)

これが\ **クランク・ニコルソン法**\ （Crank–Nicolson method）で、時間方向には台形則（:ref:`12 章 <ch12>`\ の台形法）に当たる。時刻 :math:`t_{n+1/2}` のまわりでテイラー展開すると 1 次の誤差項が打ち消し合い、打ち切り誤差は :math:`O(\Delta t^2 + \Delta x^2)` になる。増幅率は

.. math::
   :label: eq-ch14-g-cn

   G = \frac{1 - 2r\,s}{1 + 2r\,s}

で、:math:`r\,s \ge 0` なら分子の絶対値は分母を超えないので、これも無条件安定である。

FTCS・後退オイラー法・クランク・ニコルソン法は、パラメータ :math:`\vartheta \in [0, 1]` を使って

.. math::
   :label: eq-ch14-theta

   (I - \vartheta\,r\,D)\,\bm{u}^{n+1} = (I + (1 - \vartheta)\,r\,D)\,\bm{u}^n, \qquad D = \operatorname{tridiag}(1, -2, 1)

とまとめて書ける（**θ 法**）。:math:`\vartheta = 0` が FTCS、:math:`1` が後退オイラー法、:math:`1/2` がクランク・ニコルソン法である。ここで :math:`\bm{u}^n` は内部の格子点の値を並べたベクトルである。サンプルでは、左辺の 3 重対角行列を帯行列の形式で作り、SciPy の ``solve_banded`` で解く。

.. literalinclude:: ../examples/ch14_pde/heat_1d.py
   :language: python
   :pyobject: heat_theta
   :linenos:
   :caption: heat_1d.py（θ 法）

:download:`heat_1d.py をダウンロード <../examples/ch14_pde/heat_1d.py>`

初期値 :math:`\sin\pi x`\ （厳密解は :math:`e^{-\pi^2 t}\sin\pi x`）で :math:`t = 0.1` まで解き、3 つの手法の誤差を比べる。FTCS は :math:`r \approx 0.4`\ （:math:`\Delta t \propto \Delta x^2`）、陰解法の 2 つは :math:`\Delta t = \Delta x` とした。:math:`\Delta t = \Delta x` では :math:`r = \alpha/\Delta x` が 10〜160 と大きいが、陰解法は安定に計算できる。

.. literalinclude:: _generated/outputs/heat_1d.txt
   :language: text
   :lines: 9-

.. figure:: _generated/images/fig_ch14_heat_convergence.svg
   :name: fig-ch14-heat-convergence
   :width: 75%

   熱方程式の 3 つの手法の誤差（:math:`t = 0.1`）。陰解法は :math:`\Delta t = \Delta x`

:numref:`fig-ch14-heat-convergence` のとおり、後退オイラー法の誤差は :math:`\Delta x` に比例し（時間の 1 次誤差 :math:`O(\Delta t) = O(\Delta x)` が支配的）、クランク・ニコルソン法は :math:`\Delta x^2` に比例する。FTCS も :math:`\Delta x^2` に比例して誤差が最も小さいが、これは :math:`\Delta t` を :math:`\Delta x^2` に比例させているからで、ステップ数は :math:`N = 160` で 6400 に達する（陰解法は 16 ステップ）。この例のように解が滑らかな問題では、クランク・ニコルソン法で大きな時間刻みを使うのが効率がよい。

ただし、クランク・ニコルソン法には弱点がある。式 :eq:`eq-ch14-g-cn` で :math:`r\,s \to \infty` とすると :math:`G \to -1` になる。つまり :math:`r` が大きいと、波長の短いモードはほとんど減衰せず、1 ステップごとに符号を反転しながら残る。厳密解ではこれらのモードは :math:`e^{-r\theta^2}` で瞬時に消えるはずなので、:numref:`fig-ch14-amplification` の左で赤い曲線（CN、:math:`r = 5`）が :math:`\theta \to \pi` で :math:`-1` に近づくのは定性的に誤った振る舞いである。初期値が滑らかなら短い波長の成分はもともと小さいので問題にならないが、不連続な初期値（たとえば内部の値が 1、境界値が 0）ではこれが目に見える振動になる（:numref:`fig-ch14-cn-oscillation`）。後退オイラー法の増幅率は :math:`r\,s \to \infty` で 0 に近づくので、このような振動は起きない。:ref:`12 章 <ch12>`\ の用語でいえば、後退オイラー法は L 安定、台形則は A 安定だが L 安定ではない、という違いである。実務では、最初の数ステップだけ後退オイラー法を使ってからクランク・ニコルソン法に切り替える、あるいは不連続の近くで時間刻みを小さくする、といった対策をとる。

.. figure:: _generated/images/fig_ch14_cn_oscillation.svg
   :name: fig-ch14-cn-oscillation
   :width: 95%

   不連続な初期値（内部で 1、境界で 0）に対する陰解法（:math:`N = 50`、:math:`\Delta t = 0.01`、:math:`r = 25`）

.. _ch14-advection:

移流方程式
----------

物質が一定の速さ :math:`c` で流れに運ばれる様子は、移流方程式

.. math::
   :label: eq-ch14-advection

   u_t + c\,u_x = 0

で表される。厳密解は :math:`u(x, t) = u_0(x - ct)` で、初期の形が崩れずに速さ :math:`c` で平行移動する。値は直線 :math:`x - ct = \text{const}`\ （**特性曲線**）に沿って一定である。以下、:math:`c > 0`、区間 :math:`[0, 1)` で周期境界条件とし、無次元の\ **クーラン数**\ （Courant number）

.. math::

   \nu = \frac{c\,\Delta t}{\Delta x}

を使う。:math:`\nu` は 1 ステップの間に波が何格子幅進むかを表す。

中心差分の破綻
^^^^^^^^^^^^^^

熱方程式と同じように、時間を前進差分、空間を中心差分で近似すると

.. math::

   u_j^{n+1} = u_j^n - \frac{\nu}{2}\,(u_{j+1}^n - u_{j-1}^n)

となる。空間の打ち切り誤差は :math:`O(\Delta x^2)` で、一見よさそうなスキームである。ところが増幅率は

.. math::
   :label: eq-ch14-g-ftcs-adv

   G = 1 - \frac{\nu}{2}\,(e^{\mathrm{i}\theta} - e^{-\mathrm{i}\theta}) = 1 - \mathrm{i}\,\nu \sin\theta, \qquad |G|^2 = 1 + \nu^2 \sin^2\theta

であり、:math:`\theta \ne 0, \pi` のすべてのモードで :math:`|G| > 1` になる。:math:`\Delta t` をどれだけ小さくしても :math:`|G| > 1` は変わらないので、このスキームは\ **無条件に不安定**\ である。

この結果は :ref:`12 章 <ch12>`\ の安定領域の考え方で理解できる。空間の中心差分の演算子は反対称な行列で表され、その固有値は純虚数 :math:`\pm \mathrm{i}\,\omega` である（:math:`\omega` はモードごとの振動数）。純虚数の固有値に前進オイラー法を適用すると、倍率は :math:`|1 + \mathrm{i}\,\omega\Delta t| > 1` となる。前進オイラー法の安定領域は虚軸を含まないので、純粋な振動（減衰しない波）を表す系には使えない。熱方程式では中心差分の固有値が負の実数だったので、:math:`\Delta t` が十分小さければ前進オイラー法の安定領域に入れることができた。

風上差分と CFL 条件
^^^^^^^^^^^^^^^^^^^

移流方程式では、情報は上流（:math:`c > 0` なら左）から流れてくる。そこで空間微分を上流側の片側差分で近似する。

.. math::
   :label: eq-ch14-upwind

   u_j^{n+1} = u_j^n - \nu\,(u_j^n - u_{j-1}^n) = (1 - \nu)\,u_j^n + \nu\,u_{j-1}^n

これを\ **風上差分**\ （upwind scheme）という。:math:`c < 0` なら逆に :math:`u_{j+1}^n - u_j^n` を使う。増幅率は

.. math::
   :label: eq-ch14-g-upwind

   G = 1 - \nu + \nu\,e^{-\mathrm{i}\theta}, \qquad |G|^2 = (1 - \nu + \nu\cos\theta)^2 + \nu^2 \sin^2\theta = 1 - 4\nu(1 - \nu)\sin^2\frac{\theta}{2}

である。:math:`0 \le \nu \le 1` なら :math:`\nu(1 - \nu) \ge 0` なので :math:`|G| \le 1`、:math:`\nu > 1` なら :math:`\theta = \pi` で :math:`|G| = |1 - 2\nu| > 1` となる。風上差分の安定条件は

.. math::
   :label: eq-ch14-cfl

   \nu = \frac{c\,\Delta t}{\Delta x} \le 1

である。式 :eq:`eq-ch14-upwind` の右の形を見ると、:math:`0 \le \nu \le 1` では新しい値が 2 点の重み付き平均になっており、FTCS の熱方程式と同じ理由で値が増えないことも分かる。

式 :eq:`eq-ch14-cfl` は **CFL 条件**\ （Courant–Friedrichs–Lewy condition）と呼ばれる条件の代表例であり、次のように物理的に解釈できる。厳密解では、:math:`u(x_j, t_{n+1})` は 1 ステップ前の点 :math:`x_j - c\,\Delta t` の値で決まる。一方、風上差分の :math:`u_j^{n+1}` は :math:`u_{j-1}^n` と :math:`u_j^n` だけから計算されるので、区間 :math:`[x_{j-1}, x_j]` の外の情報は使えない。:math:`c\,\Delta t > \Delta x` だと、厳密解が依存する点がこの区間の外に出てしまい、スキームは正しい情報を参照できない。一般に「数値解の依存領域が、厳密解の依存領域を含まなければならない」というのが CFL 条件である。これは収束のための\ **必要条件**\ であって十分条件ではない。実際、中心差分の FTCS は :math:`\nu \le 1` なら CFL 条件を満たすが、上で見たとおり不安定である。

数値拡散
^^^^^^^^

風上差分は安定だが、空間方向に 1 次精度しかない。その誤差がどのような振る舞いとして現れるかを調べるには、**修正方程式**\ （modified equation）を求める。差分スキームの式 :eq:`eq-ch14-upwind` に滑らかな関数 :math:`u(x, t)` を代入してテイラー展開すると

.. math::

   u_t + \frac{\Delta t}{2} u_{tt} + c\,u_x - \frac{c\,\Delta x}{2} u_{xx} = O(\Delta t^2, \Delta x^2)

となる。主要部分 :math:`u_t = -c\,u_x` から :math:`u_{tt} = c^2 u_{xx}` なので、これを代入して整理すると

.. math::
   :label: eq-ch14-modified-upwind

   u_t + c\,u_x = \frac{c\,\Delta x}{2}\,(1 - \nu)\,u_{xx} + O(\Delta x^2)

が得られる。つまり風上差分の数値解は、移流方程式ではなく、拡散係数 :math:`D_{\mathrm{num}} = c\,\Delta x\,(1 - \nu)/2` の移流拡散方程式をより正確に近似している。この人工的な拡散を\ **数値拡散**\ （numerical diffusion）という。数値拡散のために、運ばれる波形はなまって広がり、山は低くなる。:math:`\nu = 1` なら :math:`D_{\mathrm{num}} = 0` で、実際に式 :eq:`eq-ch14-upwind` は :math:`u_j^{n+1} = u_{j-1}^n` という厳密な平行移動になる。

.. literalinclude:: ../examples/ch14_pde/advection_1d.py
   :language: python
   :pyobject: step_upwind
   :linenos:
   :caption: advection_1d.py（風上差分）

ラックス・ヴェンドロフ法と数値振動
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

2 次精度のスキームを作るには、時間方向のテイラー展開

.. math::

   u(x, t + \Delta t) = u + \Delta t\,u_t + \frac{\Delta t^2}{2} u_{tt} + O(\Delta t^3)

で、方程式を使って時間微分を空間微分に置き換える（:math:`u_t = -c\,u_x`、:math:`u_{tt} = c^2 u_{xx}`）。空間微分を中心差分で近似すると

.. math::
   :label: eq-ch14-lw

   u_j^{n+1} = u_j^n - \frac{\nu}{2}\,(u_{j+1}^n - u_{j-1}^n) + \frac{\nu^2}{2}\,(u_{j+1}^n - 2u_j^n + u_{j-1}^n)

となる。これが\ **ラックス・ヴェンドロフ法**\ （Lax–Wendroff method）で、時間・空間ともに 2 次精度である。中心差分の FTCS に、2 階差分の項（:math:`u_{tt}` の補正）が加わった形をしている。増幅率は

.. math::
   :label: eq-ch14-g-lw

   G = 1 - \mathrm{i}\,\nu\sin\theta - 2\nu^2 \sin^2\frac{\theta}{2}

である。:math:`s = \sin^2(\theta/2)` とおき、:math:`\sin^2\theta = 4s(1 - s)` を使うと

.. math::

   |G|^2 = (1 - 2\nu^2 s)^2 + 4\nu^2 s\,(1 - s) = 1 - 4\nu^2 (1 - \nu^2)\,s^2

となるので、安定条件は風上差分と同じ :math:`|\nu| \le 1` である。中心差分の FTCS で不足していた減衰を、:math:`u_{tt}` の補正項がちょうど補っている。

.. literalinclude:: ../examples/ch14_pde/advection_1d.py
   :language: python
   :pyobject: step_lax_wendroff
   :linenos:
   :caption: advection_1d.py（ラックス・ヴェンドロフ法）

:download:`advection_1d.py をダウンロード <../examples/ch14_pde/advection_1d.py>`

ラックス・ヴェンドロフ法の修正方程式は

.. math::
   :label: eq-ch14-modified-lw

   u_t + c\,u_x = -\frac{c\,\Delta x^2}{6}\,(1 - \nu^2)\,u_{xxx} + O(\Delta x^3)

である。右辺は 3 階微分なので、主な誤差は拡散ではなく\ **分散**\ （波長によって伝わる速さが変わること）として現れる。この場合、短い波長の成分ほど正しい速さより遅れるので、急な変化の後ろ側（上流側）に、置き去りにされた短い波長の成分が振動として残る。これを\ **数値振動**\ という。

:numref:`fig-ch14-advection` は、矩形パルスとガウス型のパルスを :math:`N = 200`、:math:`\nu = 0.8` で 1 周期（:math:`t = 1`）移流させた結果である。風上差分では矩形パルスの角が丸まり、ガウス型のパルスの山が低くなっている（数値拡散）。ラックス・ヴェンドロフ法では滑らかなガウス型のパルスはほぼ正確に運ばれるが、矩形パルスの不連続の後ろ側に振動が現れ、値が初期値の範囲 :math:`[0, 1]` をはみ出している（数値振動）。

.. figure:: _generated/images/fig_ch14_advection.svg
   :name: fig-ch14-advection
   :width: 95%

   移流方程式の 1 周期後の解（:math:`N = 200`、:math:`\nu = 0.8`）。左: 矩形パルス、右: ガウス型パルス

数値で確かめると次のようになる。前半は矩形パルスでの最大値・最小値・誤差、後半はガウス型パルス（幅 0.1）での最大誤差の収束である。

.. literalinclude:: _generated/outputs/advection_1d.txt
   :language: text

中心差分の FTCS は :math:`10^{25}` に発散した。風上差分の値は :math:`[0, 1]` に収まっている（最小値の :math:`10^{-50}` は、正の値が数値拡散で裾まで広がったものである）。ラックス・ヴェンドロフ法では最大値 1.195、最小値 :math:`-0.195` のはみ出しがある。ガウス型パルスの誤差は、風上差分が 1 次、ラックス・ヴェンドロフ法が 2 次で減少しており、打ち切り誤差の次数と一致する。修正方程式 :eq:`eq-ch14-modified-upwind` からも風上差分の誤差を見積もれる。:math:`N = 200` では :math:`D_{\mathrm{num}} = 0.005 \times 0.2 / 2 = 5 \times 10^{-4}` で、ガウス関数 :math:`e^{-(x/0.1)^2}` の分散 :math:`0.005` が :math:`t = 1` までに :math:`2D_{\mathrm{num}} t = 0.001` だけ増えるので、山の高さは :math:`\sqrt{0.005/0.006} \approx 0.913` 倍になる。実験の誤差 :math:`8.7 \times 10^{-2}` はこの予測（約 0.087 の低下）とよく合う。

次の動画は、同じ 2 種類のパルスを並べた初期値を 1 周期移流させる様子である。

.. raw:: html

   <div class="video-figure"><video controls loop muted playsinline preload="metadata" src="_static/anim_ch14_advection.mp4"></video><p>動画: 移流方程式（灰色: 厳密解、橙: 風上差分、緑: ラックス・ヴェンドロフ法。N = 200、ν = 0.8）</p></div>

数値拡散と数値振動はどちらか一方を避けると他方が現れる関係にある。実際、新しい値が古い値の重みが非負の平均として書ける（単調な）線形スキームは高々 1 次精度であることが知られている（ゴドノフの定理、Godunov's theorem）。この壁を越えるために、解が滑らかなところでは 2 次精度、急な変化の近くでは 1 次精度に自動で切り替える\ **流束制限関数**\ （flux limiter）を使った非線形のスキーム（TVD スキームなど）が開発されている。数値流体力学の専門書で扱われる内容なので、本書ではこれ以上立ち入らない。

.. _ch14-wave:

波動方程式
----------

両端を固定した弦の振動は、1 次元の波動方程式

.. math::
   :label: eq-ch14-wave

   u_{tt} = c^2 u_{xx} \quad (0 < x < 1), \qquad u(0, t) = u(1, t) = 0, \qquad u(x, 0) = f(x), \quad u_t(x, 0) = 0

で表される。時間と空間の 2 階微分をどちらも中心差分で近似すると

.. math::
   :label: eq-ch14-leapfrog

   u_j^{n+1} = 2u_j^n - u_j^{n-1} + \nu^2\,(u_{j+1}^n - 2u_j^n + u_{j-1}^n), \qquad \nu = \frac{c\,\Delta t}{\Delta x}

という陽解法が得られる。時刻 :math:`n-1` と :math:`n` の 2 段の値を使うので、最初の 1 ステップは別に求める。初速度が 0 なら、テイラー展開 :math:`u(x, \Delta t) = f + \frac{\Delta t^2}{2} c^2 f'' + O(\Delta t^4)` から :math:`u_j^1 = u_j^0 + \frac{\nu^2}{2}\,\delta_x^2 u_j^0` とすればよい。打ち切り誤差は :math:`O(\Delta t^2 + \Delta x^2)` である。

.. literalinclude:: ../examples/ch14_pde/wave_1d.py
   :language: python
   :pyobject: wave_solve
   :linenos:
   :caption: wave_1d.py（波動方程式の陽解法）

:download:`wave_1d.py をダウンロード <../examples/ch14_pde/wave_1d.py>`

2 段のスキームなので、フォン・ノイマンの解析では式 :eq:`eq-ch14-mode` を代入すると :math:`G` についての 2 次方程式

.. math::
   :label: eq-ch14-g-wave

   G^2 - 2\,(1 - 2\nu^2 s)\,G + 1 = 0, \qquad s = \sin^2\frac{\theta}{2}

が得られる。2 つの根の積は 1 なので、両方が :math:`|G| \le 1` を満たすには 2 つの根が絶対値 1 の複素共役（または重根）でなければならない。それには判別式が 0 以下、すなわち :math:`|1 - 2\nu^2 s| \le 1` が必要で、すべての :math:`s \in [0, 1]` でこれが成り立つ条件は :math:`\nu \le 1` である。やはり CFL 条件が安定条件になる。:math:`\nu \le 1` では :math:`|G| = 1` なので、波の振幅は減衰も増幅もせず、誤差は位相のずれ（分散）として現れる。

定在波 :math:`\sin\pi x \cos\pi t` での誤差の収束と、ガウス型の初期変位でクーラン数を変えた結果は次のとおりである。ガウス型の初期変位の厳密解は、初期値を奇関数として周期的に拡張したダランベールの解 :math:`u = \{F(x - ct) + F(x + ct)\}/2` で求めた。

.. literalinclude:: _generated/outputs/wave_1d.txt
   :language: text

誤差は 2 次で減少している。:math:`\nu = 1.02` では CFL 条件を破るのでわずかな超過でも発散する。一方 :math:`\nu = 1` では誤差が丸め誤差の水準まで下がった。:math:`\nu = 1` のとき式 :eq:`eq-ch14-leapfrog` は :math:`u_j^{n+1} = u_{j+1}^n + u_{j-1}^n - u_j^{n-1}` となり、ダランベールの解を格子上で厳密に満たすからである。これは 1 次元で係数が定数の場合だけの特別な性質であり、一般には :math:`\nu` を 1 より少し小さく選ぶ。

:numref:`fig-ch14-wave` の左は、初期のガウス型の山が左右に分かれ、固定端で反射して上下が反転する様子である。右は粗い格子（:math:`N = 50`）で :math:`t = 1` まで計算した結果で、:math:`\nu = 0.5` では波形の後ろに細かい振動が付いている。これが分散による誤差で、短い波長の成分ほど遅れて伝わるために生じる。

.. figure:: _generated/images/fig_ch14_wave.svg
   :name: fig-ch14-wave
   :width: 95%

   波動方程式の陽解法。左: :math:`N = 200`、:math:`\nu = 0.9` の解（破線）と厳密解（灰色の実線）、右: :math:`N = 50` での :math:`t = 1` の解

次の動画では、細かい格子（:math:`N = 200`）と粗い格子（:math:`N = 50`）の解を厳密解と重ねて :math:`t = 2` まで示す。:math:`t = 2` で波は両端で 1 回ずつ反射して初期の形に戻る。粗い格子では分散による振動が時間とともに目立ってくる。

.. raw:: html

   <div class="video-figure"><video controls loop muted playsinline preload="metadata" src="_static/anim_ch14_wave.mp4"></video><p>動画: 両端を固定した弦の波動方程式（灰色: 厳密解、青: N = 200、赤: N = 50。どちらも ν = 0.5）</p></div>

2 次元で両方向の格子幅が等しい（:math:`\Delta x = \Delta y = h`）場合、同じ解析から安定条件は :math:`c\,\Delta t / h \le 1/\sqrt{2}` となる。次元が増えると、最も細かいモード（市松模様）の空間差分の大きさが次元の数に比例して大きくなるためである。

.. _ch14-poisson:

ポアソン方程式
--------------

単位正方形 :math:`\Omega = (0, 1)^2` でのポアソン方程式

.. math::
   :label: eq-ch14-poisson

   -(u_{xx} + u_{yy}) = f \quad \text{in } \Omega, \qquad u = 0 \quad \text{on } \partial\Omega

を考える。これは時間を含まない楕円型の境界値問題で、熱方程式の定常状態（:math:`u_t = 0`）や、静電ポテンシャル、膜のたわみなどを表す。各方向を :math:`N` 等分した格子 :math:`(x_i, y_j) = (ih, jh)`\ （:math:`h = 1/N`）で 2 つの 2 階微分をそれぞれ中心差分で置き換えると

.. math::
   :label: eq-ch14-5point

   \frac{4u_{i,j} - u_{i+1,j} - u_{i-1,j} - u_{i,j+1} - u_{i,j-1}}{h^2} = f_{i,j} \qquad (1 \le i, j \le N-1)

となる。中心とその上下左右の 5 点を使うので **5 点差分**\ という。式 :eq:`eq-ch14-fd` から打ち切り誤差は :math:`\frac{h^2}{12}(u_{xxxx} + u_{yyyy}) + O(h^4)` で、2 次精度である。

時間発展の問題とは異なり、式 :eq:`eq-ch14-5point` の未知数 :math:`(N-1)^2` 個はすべて同時に結び付いており、1 つの大きな連立 1 次方程式 :math:`A\bm{u} = \bm{f}` を解く必要がある。未知数を :math:`x` 方向の添字が速く変わる順に並べると、係数行列はクロネッカー積を使って

.. math::
   :label: eq-ch14-kron

   A = I \otimes T + T \otimes I, \qquad T = \frac{1}{h^2}\operatorname{tridiag}(-1, 2, -1)

と書ける。:math:`T` は 1 次元の :math:`-d^2/dx^2` の差分行列で、:math:`I \otimes T` が :math:`x` 方向、:math:`T \otimes I` が :math:`y` 方向の差分を表す。これが :ref:`6 章 <ch06>`\ で反復法の例題として使った 2 次元ポアソン行列の出どころである。:math:`A` は対称正定値で、各行に高々 5 個しか非零要素がない疎行列である。境界値が 0 でない場合は、式 :eq:`eq-ch14-5point` で境界の点に当たる既知の値を右辺に移せばよい。

.. literalinclude:: ../examples/ch14_pde/poisson_2d.py
   :language: python
   :pyobject: laplacian_2d
   :linenos:
   :caption: poisson_2d.py（5 点差分の行列）

.. literalinclude:: ../examples/ch14_pde/poisson_2d.py
   :language: python
   :pyobject: solve_poisson
   :linenos:
   :caption: poisson_2d.py（疎行列の直接法で解く）

:download:`poisson_2d.py をダウンロード <../examples/ch14_pde/poisson_2d.py>`

``spsolve`` は疎行列用の直接法（LU 分解）で、非零要素の並べ替えによってフィルイン（分解で新たに生じる非零要素）を抑える。プログラムが正しく、誤差が理論どおりの次数で減ることを確かめるには、厳密解の分かる問題が必要である。そこで、まず境界条件を満たす適当な関数 :math:`u` を選び、それを方程式に代入して右辺 :math:`f = -\Delta u` を作る。この方法を\ **製造解の方法**\ （method of manufactured solutions）という。ここでは :math:`u = e^x \sin(\pi x)\,y(1 - y)` とした（3 次以下の多項式を選ぶと 4 階微分が 0 になり、打ち切り誤差が消えてしまうので検証に向かない）。

.. literalinclude:: _generated/outputs/poisson_2d.txt
   :language: text

誤差は :math:`h` を半分にするごとに 1/4 になり、2 次精度が確かめられた（:numref:`fig-ch14-poisson`）。:math:`N = 256` では未知数が 65025 個あるが、非零要素は約 32 万個にすぎない。同じ行列を密行列として保存すると :math:`65025^2 \times 8` バイト、すなわち約 34 GB が必要になり、ガウスの消去法の手間 :math:`O(n^3)` も現実的でない。偏微分方程式の離散化では、疎行列として扱うことが前提である。

.. figure:: _generated/images/fig_ch14_poisson.png
   :name: fig-ch14-poisson
   :width: 95%

   2 次元のポアソン方程式。左: 数値解（:math:`N = 64`）、右: 格子幅と最大誤差

格子を細かくすると、直接法ではフィルインのためにメモリと手間が急に増える（2 次元では比較的穏やかだが、3 次元では深刻になる）。その場合は :ref:`6 章 <ch06>`\ の共役勾配法などの反復法を使う。:math:`A` の固有値は :math:`\frac{4}{h^2}\left(\sin^2\frac{p\pi h}{2} + \sin^2\frac{q\pi h}{2}\right)`\ （:math:`1 \le p, q \le N-1`）なので、最大は約 :math:`8/h^2`、最小は約 :math:`2\pi^2` であり、条件数は :math:`\cond(A) \approx 4/(\pi^2 h^2)` と :math:`h^{-2}` に比例して大きくなる。格子を細かくするほど反復回数が増えるので、前処理が重要になる。

.. _ch14-lax:

適合性・安定性・収束
--------------------

ここまでの例で、打ち切り誤差が小さいだけでは数値解が正しくならないことを何度も見た。差分法の正しさを支える 3 つの概念を整理しておく。

- **適合性**\ （consistency）: 厳密解を差分スキームに代入したときの残り（局所打ち切り誤差）が、:math:`\Delta t, \Delta x \to 0` で 0 に近づくこと。スキームが正しい方程式を近似しているかどうかを表す。
- **安定性**\ （stability）: 有限の時刻 :math:`T` までの計算で、数値解の大きさが :math:`\|\bm{u}^n\| \le K\,\|\bm{u}^0\|`\ （:math:`n\Delta t \le T`）のように、刻み幅によらない定数 :math:`K` で抑えられること。誤差が計算の途中で増幅されないかどうかを表す。
- **収束**\ （convergence）: 刻み幅を 0 に近づけると、数値解が厳密解に近づくこと。

線形のスキーム :math:`\bm{u}^{n+1} = Q\,\bm{u}^n` について、誤差 :math:`\bm{e}^n = \bm{u}^n - \bm{u}(t_n)` は :math:`\bm{e}^{n+1} = Q\,\bm{e}^n - \Delta t\,\bm{\tau}^n` を満たす（:math:`\bm{\tau}^n` は局所打ち切り誤差）。これを繰り返すと

.. math::

   \bm{e}^n = Q^n \bm{e}^0 - \Delta t \sum_{m=0}^{n-1} Q^{n-1-m}\,\bm{\tau}^m

となる。安定なら :math:`\|Q^m\| \le K` なので、:math:`\|\bm{e}^n\| \le K\|\bm{e}^0\| + K\,T \max_m \|\bm{\tau}^m\|` が成り立つ。つまり\ **安定なスキームでは、大域誤差は局所打ち切り誤差と同じ次数で 0 に近づく**。逆に不安定なら :math:`\|Q^m\|` が際限なく大きくなり、打ち切り誤差や丸め誤差が増幅される。

この関係を一般的に述べたのが\ **ラックスの同等定理**\ （Lax equivalence theorem）である。

   適切な線形の初期値問題に対して、適合する線形の差分スキームが収束するための必要十分条件は、そのスキームが安定であることである。

この定理により、収束という直接確かめにくい性質を、テイラー展開で調べられる適合性と、フォン・ノイマンの解析で調べられる安定性に分けて検証できる。本章の例でいえば、中心差分の FTCS（移流方程式）や :math:`r > 1/2` の FTCS（熱方程式）は適合しているが安定でないので収束しない。常微分方程式の線形多段法についても、ダールキストの同等定理として同じ構造の結果（適合性とゼロ安定性があれば収束し、その逆も成り立つ）が知られている。この定理は :ref:`3 章 <ch03>`\ で述べた「問題の条件」と「解き方の安定性」の区別の、偏微分方程式での現れといえる。なお、この定理は線形問題についてのものであり、非線形問題（衝撃波を含む流れなど）では安定性の扱いがさらに難しくなる。

.. _ch14-fvm-fem:

有限体積法と有限要素法の入口
----------------------------

差分法は格子点での微分を近似する方法で、規則的な格子では簡単で効率がよい。しかし、複雑な形の領域や、保存則を厳密に守りたい問題では、別の考え方に基づく\ **有限体積法**\ （finite volume method, FVM）と\ **有限要素法**\ （finite element method, FEM）が広く使われる。ここでは 1 次元のポアソン方程式

.. math::
   :label: eq-ch14-poisson1d

   -u'' = f \quad (0 < x < 1), \qquad u(0) = u(1) = 0

を 3 つの方法で離散化して比べる。節点は :math:`x_i = ih`\ （:math:`h = 1/N`）とする。差分法では、節点ごとに :math:`(-u_{i-1} + 2u_i - u_{i+1})/h^2 = f(x_i)` とする。

有限体積法
^^^^^^^^^^

有限体積法では、各節点 :math:`x_i` を囲む小区間（**検査体積**）\ :math:`V_i = [x_{i-1/2}, x_{i+1/2}]` で方程式を積分する（:math:`x_{i\pm 1/2} = x_i \pm h/2`）。流束を :math:`q = -u'` と書くと、:math:`-u'' = q'` なので

.. math::
   :label: eq-ch14-fvm

   q(x_{i+1/2}) - q(x_{i-1/2}) = \int_{V_i} f\,dx

となる。これは「検査体積から出ていく正味の流束 = 内部の湧き出し」という保存則そのもので、ここまでは近似を含まない。次に、境界面での流束を両側の節点の値で :math:`q_{i+1/2} \approx -(u_{i+1} - u_i)/h` と近似すると

.. math::

   \frac{-u_{i-1} + 2u_i - u_{i+1}}{h} = \int_{V_i} f\,dx \approx h\,f(x_i)

が得られる。左辺の行列は差分法の行列の :math:`h` 倍である。重要なのは、面 :math:`x_{i+1/2}` の流束 :math:`q_{i+1/2}` が、左の検査体積 :math:`V_i` では流出、右の :math:`V_{i+1}` では流入として、**同じ値**\ で使われることである。そのため全体で和をとると内部の流束は打ち消し合い、境界の流束の差が湧き出しの総和に一致する（離散的な保存則）。サンプルの ``fvm_system`` は、行列を面ごとの流束から組み立てることで、この構造をそのまま表している。

.. literalinclude:: ../examples/ch14_pde/fvm_fem_1d.py
   :language: python
   :pyobject: fvm_system
   :linenos:
   :caption: fvm_fem_1d.py（有限体積法）

保存則が離散化の後も厳密に成り立つことは、質量や運動量、エネルギーの収支が重要な流体の計算で特に大切であり、数値流体力学では有限体積法が主流である。係数が不連続な問題（熱伝導率の異なる材料の境界など）でも、面の流束を適切に評価すれば自然に扱える。

有限要素法
^^^^^^^^^^

有限要素法では、まず方程式を\ **弱形式**\ に書き直す。式 :eq:`eq-ch14-poisson1d` の両辺に、境界で 0 になる任意の関数（試験関数）\ :math:`v` を掛けて積分し、部分積分すると

.. math::
   :label: eq-ch14-weak

   \int_0^1 u'\,v'\,dx = \int_0^1 f\,v\,dx \quad \text{for all } v \text{ with } v(0) = v(1) = 0

となる。弱形式には :math:`u` の 1 階微分しか現れないので、折れ線のような滑らかでない関数でも意味を持つ。そこで、:numref:`fig-ch14-fvm-fem` の左に示す区分線形の\ **帽子関数** :math:`\varphi_i`\ （節点 :math:`x_i` で 1、ほかの節点で 0）を使って、近似解を :math:`u_h = \sum_j U_j \varphi_j` と表し、試験関数も :math:`v = \varphi_i` に限る（**ガラーキン法**、Galerkin method）。すると式 :eq:`eq-ch14-weak` は連立 1 次方程式

.. math::

   \sum_j K_{ij}\,U_j = b_i, \qquad K_{ij} = \int_0^1 \varphi_i'\,\varphi_j'\,dx, \qquad b_i = \int_0^1 f\,\varphi_i\,dx

になる。:math:`\varphi_i'` は :math:`[x_{i-1}, x_i]` で :math:`1/h`、:math:`[x_i, x_{i+1}]` で :math:`-1/h`、それ以外で 0 なので、:math:`K_{ii} = 2/h`、:math:`K_{i,i\pm1} = -1/h`、それ以外は 0 となる。**剛性行列** :math:`K` は等間隔の格子では有限体積法と同じ :math:`\frac{1}{h}\operatorname{tridiag}(-1, 2, -1)` であり、差分法の行列の :math:`h` 倍に一致する。違いは右辺 :math:`b_i` で、:math:`f` を帽子関数で重み付けした積分になる。実際のプログラムでは、要素（隣り合う節点の間の区間）ごとに小さな行列とベクトルを計算して全体に足し込む（**組み立て**）。

.. literalinclude:: ../examples/ch14_pde/fvm_fem_1d.py
   :language: python
   :pyobject: fem_system
   :linenos:
   :caption: fvm_fem_1d.py（有限要素法）

:download:`fvm_fem_1d.py をダウンロード <../examples/ch14_pde/fvm_fem_1d.py>`

厳密解を :math:`u = x(1 - x)e^x`\ （:math:`f = x(3 + x)e^x`）として 3 つの方法を比べる。右辺の積分は各区間で 3 点のガウス・ルジャンドル公式（:ref:`11 章 <ch11>`）で計算した。

.. literalinclude:: _generated/outputs/fvm_fem_1d.txt
   :language: text

3 つの行列は、差分法の行列を :math:`h^2` 倍、ほかの 2 つを :math:`h` 倍するとすべて一致する。節点での誤差は、差分法と有限体積法が 2 次で減少するのに対し、有限要素法は :math:`10^{-10}` 以下である。これは偶然ではなく、1 次元で係数が定数の問題 :math:`-u'' = f` に区分線形要素を使うと、右辺の積分を正確に行えば節点値が厳密解に一致するという特別な性質による（ここでは数値積分の誤差だけが残っている）。節点の間では :math:`u_h` は折れ線なので、誤差は :math:`O(h^2)` 程度ある。2 次元以上や一般の問題では、このような節点での一致は起きない。

.. figure:: _generated/images/fig_ch14_fvm_fem.svg
   :name: fig-ch14-fvm-fem
   :width: 95%

   左: 帽子関数 :math:`\varphi_i` と有限体積法の検査体積（灰色）、右: :math:`N = 5` での 3 つの方法の解

この例では 3 つの方法の違いはわずかだが、得意な場面は異なる。差分法は構造格子で単純かつ高速である。有限体積法は保存則を厳密に満たし、流体や輸送の問題に強い。有限要素法は三角形や四面体の要素で複雑な形の領域を扱いやすく、ノイマン境界条件が弱形式に自然に組み込まれ、誤差の理論（エネルギーノルムでの最良近似性など）が整っているので、構造解析や電磁場解析で標準的に使われる。

.. _ch14-mol:

線の方法
--------

ここまでは時間と空間を同時に離散化したが、実務では\ **空間だけを先に離散化**\ し、残った常微分方程式系を :ref:`12 章 <ch12>`\ の汎用のソルバーで解く方法がよく使われる。これを\ **線の方法**\ （method of lines）という。熱方程式 :eq:`eq-ch14-heat` の空間微分を中心差分で置き換えると、内部の格子点の値 :math:`\bm{u}(t) = (u_1(t), \dots, u_{N-1}(t))` について

.. math::
   :label: eq-ch14-mol

   \frac{d\bm{u}}{dt} = \frac{\alpha}{\Delta x^2}\,D\,\bm{u}, \qquad D = \operatorname{tridiag}(1, -2, 1)

という線形の常微分方程式系が得られる。名前は、時空間の格子のうち空間方向だけを離散化し、時間方向には連続な「線」が残ることに由来する。

行列 :math:`\frac{\alpha}{\Delta x^2} D` の固有値は

.. math::

   \lambda_k = -\frac{4\alpha}{\Delta x^2}\sin^2\frac{k\pi\Delta x}{2} \qquad (k = 1, \dots, N-1)

で、絶対値が最小のものは約 :math:`-\alpha\pi^2`、絶対値が最大のものは約 :math:`-4\alpha/\Delta x^2` である。両者の比は :math:`\Delta x^{-2}` に比例するので、格子を細かくするほど系は\ **硬く**\ なる。この系に前進オイラー法を適用したものが FTCS であり、安定条件 :math:`\Delta t\,|\lambda_{\max}| \le 2` は :math:`r \le 1/2` に一致する。後退オイラー法とクランク・ニコルソン法も、この系に後退オイラー法と台形則を適用したものである。つまり、本章の熱方程式の安定性の議論は、:ref:`12 章 <ch12>`\ の安定領域の議論と同じものである。

この見方に立つと、空間の離散化は自分で書き、時間積分は ``solve_ivp`` の刻み幅制御付きのソルバーに任せることができる。硬い系なので、陰的な BDF 法を選ぶ。BDF 法は各ステップでヤコビ行列を使って連立方程式を解くが、ヤコビ行列を与えないと差分で近似し、密行列として扱う。そこで ``jac_sparsity`` に非零パターン（ここでは 3 重対角）を渡すと、SciPy は互いに重ならない列をまとめて少ない回数の関数評価でヤコビ行列を近似し、疎行列の LU 分解を使う。

.. literalinclude:: ../examples/ch14_pde/method_of_lines.py
   :language: python
   :pyobject: solve_mol
   :linenos:
   :caption: method_of_lines.py（線の方法）

:download:`method_of_lines.py をダウンロード <../examples/ch14_pde/method_of_lines.py>`

初期値 :math:`\sin\pi x` で :math:`t = 0.2` まで解き、陽的な RK45 と陰的な BDF を比べる。誤差は、空間の離散化を含まない半離散系 :eq:`eq-ch14-mol` の厳密解 :math:`e^{\lambda_1 t}\sin\pi x` との差で測った。

.. literalinclude:: _generated/outputs/method_of_lines.txt
   :language: text

RK45 のステップ数は :math:`N` を 2 倍にするごとに約 4 倍（142、574、2392）になっている。誤差は十分小さいので、刻み幅は精度ではなく安定性（:math:`\Delta t\,|\lambda_{\max}|` が安定領域に収まること）で決まっており、FTCS と同じく :math:`\Delta t \propto \Delta x^2` の制約を受けている。BDF のステップ数は :math:`N` によらず 36 で、刻み幅は解の滑らかさ（精度）だけで決まる。``jac_sparsity`` を与えない BDF では、差分によるヤコビ行列の近似のために、右辺の関数の呼び出し回数が未知数の数に応じて増える。非零パターンを与えると呼び出し回数は :math:`N` によらずほぼ一定になる。2 次元・3 次元の問題では未知数が数万〜数百万になるので、非零パターン（またはヤコビ行列そのもの）を疎行列で与えることが必須である。この例のように右辺が線形 :math:`A\bm{u}` なら、``jac=A`` として行列を直接渡すのが最も簡単で正確である。

線の方法の利点は、空間の離散化と時間積分を分けて考えられることである。時間方向の誤差制御・刻み幅の自動調整・硬さへの対処は成熟した常微分方程式のソルバーに任せ、利用者は空間の離散化（差分法・有限体積法・有限要素法のどれでもよい）に集中できる。2 次元の熱伝導の問題は :ref:`16 章 <ch16>`\ で総合演習として扱う。

まとめ
------

本章では、偏微分方程式を差分法で解く基本と、そこで現れる安定性の問題を学んだ。主なスキームの性質を\ :numref:`tab-ch14-schemes` にまとめる。

.. list-table:: 本章で扱った差分スキーム
   :name: tab-ch14-schemes
   :header-rows: 1
   :widths: 22 18 22 38

   * - スキーム
     - 方程式
     - 精度
     - 安定条件・特徴
   * - FTCS
     - 熱方程式
     - :math:`O(\Delta t + \Delta x^2)`
     - :math:`r = \alpha\Delta t/\Delta x^2 \le 1/2`
   * - 後退オイラー法
     - 熱方程式
     - :math:`O(\Delta t + \Delta x^2)`
     - 無条件安定。3 重対角の連立方程式を解く。
   * - クランク・ニコルソン法
     - 熱方程式
     - :math:`O(\Delta t^2 + \Delta x^2)`
     - 無条件安定。:math:`r` が大きいと不連続な初期値で振動する。
   * - 中心差分（FTCS）
     - 移流方程式
     - :math:`O(\Delta t + \Delta x^2)`
     - 無条件に不安定
   * - 風上差分
     - 移流方程式
     - :math:`O(\Delta t + \Delta x)`
     - :math:`\nu = c\Delta t/\Delta x \le 1`。数値拡散がある。
   * - ラックス・ヴェンドロフ法
     - 移流方程式
     - :math:`O(\Delta t^2 + \Delta x^2)`
     - :math:`\nu \le 1`。不連続の後ろに数値振動が出る。
   * - 中心差分（2 段）
     - 波動方程式
     - :math:`O(\Delta t^2 + \Delta x^2)`
     - :math:`\nu \le 1`。誤差は分散として現れる。
   * - 5 点差分
     - ポアソン方程式
     - :math:`O(h^2)`
     - 疎な対称正定値行列の連立 1 次方程式を解く。

- 偏微分方程式は楕円型・放物型・双曲型に分類され、型によって解の性質と数値計算の課題が異なる。
- 適合したスキームでも、安定でなければ収束しない（ラックスの同等定理）。安定性はフォン・ノイマンの解析で増幅率 :math:`|G(\theta)| \le 1` を調べて判定する。
- 熱方程式の陽解法は :math:`\Delta t \propto \Delta x^2` の厳しい制約を受ける。陰解法は無条件安定で、1 次元では 3 重対角の方程式を :math:`O(N)` で解ける。
- 移流方程式では、上流側の情報を使う風上差分と CFL 条件 :math:`c\Delta t \le \Delta x` が基本である。1 次精度のスキームは数値拡散を、2 次精度の線形スキームは数値振動を生じる。
- 楕円型の問題は大規模な疎行列の連立 1 次方程式になる。製造解を使って誤差の次数を確かめる。
- 有限体積法は保存則を、有限要素法は弱形式を出発点とする。1 次元の等間隔格子では、どちらも差分法と同じ形の 3 重対角行列を与える。
- 線の方法では、空間を離散化した硬い常微分方程式系を BDF 法などの陰的なソルバーで解き、ヤコビ行列の疎な構造を与える。

確認問題
--------

.. _ex-ch14-1:

**問 14.1**\ （計算・導出）移流方程式 :math:`u_t + c\,u_x = 0` に対するラックス・フリードリクス法（Lax–Friedrichs method）\ :math:`u_j^{n+1} = \frac{1}{2}(u_{j+1}^n + u_{j-1}^n) - \frac{\nu}{2}(u_{j+1}^n - u_{j-1}^n)` の増幅率 :math:`G(\theta)` を求め、安定条件が :math:`|\nu| \le 1` であることを示せ。また、このスキームの修正方程式の数値拡散係数を求めよ。:ref:`→ 解答 <ans-ch14-1>`

.. _ex-ch14-2:

**問 14.2**\ （計算・導出）2 次元の熱方程式 :math:`u_t = u_{xx} + u_{yy}` を、両方向の格子幅 :math:`h` の FTCS :math:`u_{i,j}^{n+1} = u_{i,j}^n + r\,(u_{i+1,j}^n + u_{i-1,j}^n + u_{i,j+1}^n + u_{i,j-1}^n - 4u_{i,j}^n)`\ （:math:`r = \Delta t/h^2`）で解く。フォン・ノイマンの解析で増幅率を求め、安定条件が :math:`r \le 1/4` であることを示せ。:ref:`→ 解答 <ans-ch14-2>`

.. _ex-ch14-3:

**問 14.3**\ （考察）1 次元の熱方程式を区間 :math:`[0, 1]`、時刻 :math:`T` まで解く。FTCS（:math:`r` を一定に保つ）と、クランク・ニコルソン法（:math:`\Delta t \propto \Delta x`）のそれぞれについて、格子幅 :math:`\Delta x` を小さくしたときの全体の計算量が :math:`\Delta x` のどのようなべきに比例するかを見積もれ。また、陽解法が実用的に選ばれるのはどのような場合か、2 次元・3 次元の場合も含めて考察せよ。:ref:`→ 解答 <ans-ch14-3>`

.. _ex-ch14-4:

**問 14.4**\ （実装）問 14.2 の 2 次元の FTCS を実装し、単位正方形（境界で :math:`u = 0`）で :math:`r = 0.2, 0.25, 0.26, 0.3` について :math:`t = 0.05` まで計算して、安定条件 :math:`r \le 1/4` を実験で確かめよ。初期値には、角を持つ山形の関数 :math:`(1 - |2x - 1|)(1 - |2y - 1|)` を使え。:ref:`→ 解答 <ans-ch14-4>`

.. _ex-ch14-5:

**問 14.5**\ （実装）熱方程式の後退オイラー法とクランク・ニコルソン法について、空間の格子を :math:`N = 200` に固定して時間刻みだけを半分にしていき、時間方向の収束次数がそれぞれ 1 と 2 であることを確かめよ。空間の誤差の影響を除くため、半離散系 :eq:`eq-ch14-mol` の厳密解と比較せよ。:ref:`→ 解答 <ans-ch14-5>`

.. _ex-ch14-6:

**問 14.6**\ （考察）\ :math:`c < 0` の移流方程式に、:math:`c > 0` 用の風上差分 :math:`u_j^{n+1} = u_j^n - \nu\,(u_j^n - u_{j-1}^n)`\ （:math:`\nu = c\Delta t/\Delta x < 0`）をそのまま使うとどうなるか。増幅率と CFL 条件の 2 つの観点から説明せよ。:ref:`→ 解答 <ans-ch14-6>`
