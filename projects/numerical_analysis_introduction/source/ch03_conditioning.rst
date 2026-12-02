.. _ch03:

条件数・安定性・収束
====================

:ref:`2 章 <ch02>`\ では、浮動小数点数の 1 回の演算の誤差が単位丸め誤差 :math:`u` 以下であることを見た。それでも計算結果が大きく狂うことがあるのはなぜか。本章では、その原因を\ **問題**\ の側と\ **解き方（アルゴリズム）**\ の側に分けて考える。問題の側の性質を表すのが\ **条件数**\ であり、解き方の側の性質を表すのが\ **安定性**\ （特に\ **後退安定**）である。両者を区別すると、「誤差が大きいとき、何を直せばよいか」が判断できるようになる。後半では、反復法の速さを表す\ **収束次数**\ と、刻み幅 :math:`h` に対する誤差の次数を両対数グラフで実験的に測る方法、反復法の停止条件の決め方を扱う。本章の概念と技法は、以降のすべての章で使う。

.. _ch03-condition:

問題の条件数
------------

条件数の定義
^^^^^^^^^^^^

入力 :math:`x` から答え :math:`y = f(x)` を求める問題を考える。入力には、測定の誤差や浮動小数点数に丸めた誤差が必ず含まれている。入力が :math:`x` から :math:`x + \Delta x` にわずかにずれたとき、答えがどれだけずれるかは、どのように計算するか（アルゴリズム）とは無関係に、問題 :math:`f` そのものによって決まる。この感度を表すのが条件数である。

:math:`f` が微分可能なら、:math:`f(x + \Delta x) - f(x) \approx f'(x)\,\Delta x` なので、

.. math::
   :label: eq-ch03-rel-cond

   \frac{|f(x + \Delta x) - f(x)|}{|f(x)|} \approx \kappa_f(x)\,\frac{|\Delta x|}{|x|}, \qquad \kappa_f(x) = \left|\frac{x f'(x)}{f(x)}\right|

となる。:math:`\kappa_f(x)` を、点 :math:`x` での :math:`f` の\ **相対条件数**\ （relative condition number）という。入力の相対誤差が :math:`\kappa_f(x)` 倍に拡大されて答えの相対誤差になる、という意味である。また、絶対誤差どうしの比 :math:`|f'(x)|` を\ **絶対条件数**\ という。本書で単に条件数というときは相対条件数を指す。:ref:`2 章 <ch02>`\ の式 :eq:`eq-ch02-propagation` で現れた係数は、この相対条件数である。

条件数が大きい問題を\ **悪条件**\ （ill-conditioned）、小さい問題を\ **良条件**\ （well-conditioned）という。どこからが「大きい」かは目的によるが、次の目安が役に立つ。入力を倍精度に丸めるだけで相対誤差 :math:`u \approx 10^{-16}` が入るので、どんなに正確に計算しても、答えの相対誤差は :math:`\kappa_f(x)\,u` 程度は避けられない。すなわち

.. math::
   :label: eq-ch03-digits

   (\text{digits lost}) \approx \log_{10} \kappa_f(x)

桁が失われる。:math:`\kappa = 10^4` なら約 16 桁のうち 4 桁を失い、残りは 12 桁程度になる。:math:`\kappa \gtrsim 1/u \approx 10^{16}` なら、答えには 1 桁の意味も無いかもしれない。

いくつかの関数の条件数
^^^^^^^^^^^^^^^^^^^^^^

式 :eq:`eq-ch03-rel-cond` から、代表的な関数の相対条件数は次のようになる。

.. list-table:: 代表的な関数の相対条件数
   :name: tab-ch03-cond
   :header-rows: 1
   :widths: 25 35 40

   * - 関数 :math:`f(x)`
     - 相対条件数 :math:`\kappa_f(x)`
     - 悪条件になる場所
   * - :math:`\sqrt{x}`
     - :math:`1/2`
     - 無し（常に良条件）
   * - :math:`x^n`
     - :math:`|n|`
     - :math:`|n|` が大きいとき
   * - :math:`e^x`
     - :math:`|x|`
     - :math:`|x|` が大きいとき
   * - :math:`\log x`
     - :math:`1/|\log x|`
     - :math:`x \approx 1`
   * - :math:`x - a`
     - :math:`|x|/|x - a|`
     - :math:`x \approx a`\ （桁落ち）
   * - :math:`\sin x`
     - :math:`|x \cot x|`
     - :math:`x \approx k\pi`\ （:math:`k \ne 0`）
   * - :math:`\tan x`
     - :math:`|x| / |\sin x \cos x|`
     - :math:`x \approx \pi/2 + k\pi`

関数の値が 0 になる点の近くでは、相対条件数は大きくなりやすい。答えが小さいので、わずかな絶対的なずれでも相対的には大きなずれになるからである。たとえば :math:`\log x` は :math:`x = 1` で 0 になるので、:math:`x = 1.0001` では条件数が :math:`10^4` になる。これは :ref:`2 章 <ch02>`\ の桁落ちと同じ現象を、問題の性質として表したものである。

条件数を式で求め、さらに入力を実際に相対的に :math:`10^{-9}` だけ変えて出力の変化の比を測ってみる。

.. literalinclude:: ../examples/ch03_conditioning/condition_number.py
   :language: python
   :pyobject: relative_condition_number
   :linenos:
   :caption: condition_number.py（相対条件数）

:download:`condition_number.py をダウンロード <../examples/ch03_conditioning/condition_number.py>`

実行結果は次のとおりである。kappa (formula) が式 :eq:`eq-ch03-rel-cond` の値、measured が実際に入力を変えて測った拡大率である。

.. literalinclude:: _generated/outputs/condition_number.txt
   :language: text

両者はよく一致している。:math:`\sin x` は :math:`x = 3.14159`\ （:math:`\pi` の近く）で条件数が約 :math:`10^6` になり、:math:`\tan x` も :math:`\pi/2` の近くで悪条件になる。:numref:`fig-ch03-condition` は、いくつかの関数の相対条件数を :math:`x` の関数として描いたものである。:math:`\log x` は :math:`x = 1` で、:math:`\sin x` は :math:`x = \pi` で条件数が発散し、:math:`\sqrt{x}` は常に :math:`1/2` である。

.. figure:: _generated/images/fig_ch03_condition.svg
   :name: fig-ch03-condition
   :width: 80%

   関数の値を求める問題の相対条件数（点線は :math:`x = 1` と :math:`x = \pi`）

複数の入力を持つ問題と行列の条件数
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

入力が複数ある場合も考え方は同じである。たとえば引き算 :math:`f(x, y) = x - y` で、:math:`x, y` に相対誤差が :math:`\delta` 以下の誤差があるとき、答えの相対誤差は :math:`\frac{|x| + |y|}{|x - y|}\delta` 以下になる（:ref:`2 章 <ch02>`\ の式 :eq:`eq-ch02-cancel`）。係数 :math:`(|x| + |y|)/|x - y|` が引き算の条件数であり、桁落ちとは「条件数の大きな引き算」のことである。

連立一次方程式 :math:`A\bm{x} = \bm{b}` を解く問題では、行列 :math:`A` の条件数

.. math::
   :label: eq-ch03-matrix-cond

   \cond(A) = \|A\|\,\|A^{-1}\|

が同じ役割を果たす（ノルムは\ :ref:`付録 A <app-a>`）。右辺 :math:`\bm{b}` を :math:`\Delta\bm{b}` だけ変えたとき、解の相対変化は最大で :math:`\cond(A)` 倍の :math:`\|\Delta\bm{b}\|/\|\bm{b}\|` になる。上の実行結果の後半は、ほぼ平行な 2 直線 :math:`x_1 + x_2 = 2`、:math:`x_1 + 1.0001 x_2 = 2.0001` の交点を求める例である。:math:`\cond(A) \approx 4 \times 10^4` であり、右辺の 2 番目の成分を :math:`10^{-4}` だけ変えると、解は :math:`(1, 1)` から :math:`(0, 2)` へと大きく動く。相対変化の比は約 :math:`2.8 \times 10^4` で、条件数以下に収まっている。行列の条件数と、連立一次方程式の解の誤差の評価式は :ref:`5 章 <ch05>`\ で詳しく扱う。

.. _ch03-stability:

アルゴリズムの安定性
--------------------

前進誤差と後退誤差
^^^^^^^^^^^^^^^^^^

条件数は問題の性質であった。次に、アルゴリズムの性質を考える。問題 :math:`y = f(x)` を浮動小数点数で計算するアルゴリズムを :math:`\hat{f}` とし、その計算結果を :math:`\hat{y} = \hat{f}(x)` とする。:math:`\hat{y}` の誤差の測り方には 2 つある（:numref:`fig-ch03-forward-backward`）。

**前進誤差**\ （forward error）は、答えの空間での誤差 :math:`|\hat{y} - y|`\ （または相対誤差 :math:`|\hat{y} - y|/|y|`）である。これは私たちが本当に知りたい誤差である。

**後退誤差**\ （backward error）は、入力の空間で測った誤差である。計算結果 :math:`\hat{y}` が、少しずれた入力に対する正確な答え :math:`\hat{y} = f(x + \Delta x)` になっているとき、そのような :math:`\Delta x` のうち最小のもの :math:`|\Delta x|`\ （または :math:`|\Delta x|/|x|`）を後退誤差という。「計算結果は、どれだけずれた問題の正確な答えか」を問うものである。

.. figure:: _generated/images/fig_ch03_forward_backward.svg
   :name: fig-ch03-forward-backward
   :width: 85%

   前進誤差と後退誤差。実際の計算結果 :math:`\hat{y}` を、ずれた入力 :math:`x + \Delta x` に対する正確な答えとみなす。

後退誤差の考え方が便利なのは、計算の途中で入った丸め誤差を「入力のずれ」に押し付けて評価できるからである。入力にはもともと :math:`u` 程度の誤差（丸め・測定）があるので、後退誤差が :math:`u` 程度なら、計算はそれ以上の害を与えていないといえる。

前進誤差と後退誤差は、条件数で結び付けられる。:math:`\hat{y} = f(x + \Delta x)` に式 :eq:`eq-ch03-rel-cond` を当てはめると、

.. math::
   :label: eq-ch03-fwd-bwd

   \frac{|\hat{y} - y|}{|y|} \lesssim \kappa_f(x) \times \frac{|\Delta x|}{|x|}, \qquad \text{i.e.} \quad (\text{forward error}) \lesssim (\text{condition number}) \times (\text{backward error})

が成り立つ。これは本章で最も重要な関係式である。前進誤差の大きさを、問題の性質（条件数）とアルゴリズムの性質（後退誤差）の積に分解している。

後退安定
^^^^^^^^

どんな入力 :math:`x` に対しても、計算結果 :math:`\hat{y}` の相対後退誤差が :math:`u` の小さな定数倍で抑えられるアルゴリズムを\ **後退安定**\ （backward stable）という。後退安定なアルゴリズムの前進誤差は、式 :eq:`eq-ch03-fwd-bwd` より :math:`\kappa_f(x)\,u` 程度であり、これは入力を丸めただけで避けられない誤差と同じ大きさである。つまり、後退安定なアルゴリズムは「その問題に対して望み得る最善の精度」を与える。

最も簡単な例は、浮動小数点数の 1 回の演算である。:ref:`2 章 <ch02>`\ の式 :eq:`eq-ch02-model` より

.. math::

   \mathrm{fl}(x + y) = (x + y)(1 + \delta) = x(1 + \delta) + y(1 + \delta), \qquad |\delta| \le u

なので、計算結果は入力を相対的に :math:`u` 以下だけずらした :math:`x(1 + \delta)` と :math:`y(1 + \delta)` の正確な和である。したがって足し算は後退安定である。それでも桁落ちで前進誤差が大きくなり得るのは、引き算の条件数 :math:`(|x| + |y|)/|x - y|` が大きいためである。

実用的に重要な例は、連立一次方程式の解法である。部分ピボット選択付きのガウスの消去法（:ref:`5 章 <ch05>`）は、実用上ほぼ後退安定であることが知られている。NumPy の ``np.linalg.solve`` もこの方法（LAPACK）を使う。近似解 :math:`\hat{\bm{x}}` の後退誤差は、残差 :math:`\bm{r} = \bm{b} - A\hat{\bm{x}}` を使って

.. math::
   :label: eq-ch03-backward-linear

   \eta = \frac{\|\bm{b} - A\hat{\bm{x}}\|}{\|A\|\,\|\hat{\bm{x}}\|}

で測れる（:math:`\hat{\bm{x}}` が、行列を相対的に :math:`\eta` だけずらした方程式の正確な解になっている）。また、:math:`\hat{\bm{x}} - \bm{x} = -A^{-1}\bm{r}` より :math:`\|\hat{\bm{x}} - \bm{x}\| \le \|A^{-1}\|\,\|\bm{r}\|` なので、

.. math::
   :label: eq-ch03-linear-bound

   \frac{\|\hat{\bm{x}} - \bm{x}\|}{\|\bm{x}\|} \le \cond(A)\,\frac{\|\bm{r}\|}{\|A\|\,\|\bm{x}\|} \approx \cond(A)\,\eta

が成り立つ。これは式 :eq:`eq-ch03-fwd-bwd` の行列版である。

悪条件の代表であるヒルベルト行列 :math:`H_{ij} = 1/(i + j - 1)` で確かめる。:math:`\bm{b} = H(1, \ldots, 1)^\top` を計算してから ``np.linalg.solve`` で解き、計算機に格納された :math:`H` と :math:`\bm{b}` に対する厳密解（有理数の演算で求める）と比べる。

.. literalinclude:: ../examples/ch03_conditioning/backward_error.py
   :language: python
   :pyobject: errors_for_hilbert
   :linenos:
   :caption: backward_error.py（前進誤差と後退誤差）

:download:`backward_error.py をダウンロード <../examples/ch03_conditioning/backward_error.py>`

実行結果は次のとおりである（forward が前進誤差、backward が式 :eq:`eq-ch03-backward-linear` の後退誤差）。

.. literalinclude:: _generated/outputs/backward_error.txt
   :language: text

後退誤差は次数によらず :math:`10^{-16}` 程度、すなわち :math:`u` 程度であり、``np.linalg.solve`` は後退安定に振る舞っている。一方、前進誤差は条件数とともに増え、:math:`n = 12` では :math:`8 \times 10^{-3}` に達する。いずれの次数でも前進誤差は :math:`\cond(A) \times` 後退誤差（右端の列）以下であり、式 :eq:`eq-ch03-linear-bound` が成り立っている（:numref:`fig-ch03-hilbert`）。前進誤差が大きいのはアルゴリズムが悪いからではなく、問題が悪条件だからである。

.. figure:: _generated/images/fig_ch03_hilbert.svg
   :name: fig-ch03-hilbert
   :width: 80%

   ヒルベルト行列の連立一次方程式を ``np.linalg.solve`` で解いたときの前進誤差・後退誤差・条件数

不安定なアルゴリズムの例
^^^^^^^^^^^^^^^^^^^^^^^^

後退安定でない（不安定な）アルゴリズムは、良条件の問題に対しても大きな誤差を生む。典型的なのは、途中の誤差を拡大し続ける漸化式である。積分

.. math::
   :label: eq-ch03-integral

   I_n = \int_0^1 x^n e^{x - 1}\,dx \qquad (n = 0, 1, 2, \ldots)

は、部分積分により漸化式 :math:`I_n = 1 - n I_{n-1}`、:math:`I_0 = 1 - e^{-1}` を満たす。被積分関数は正で :math:`e^{x-1} \le 1` なので :math:`0 < I_n < 1/(n + 1)` であり、:math:`I_n` は :math:`n` とともに 0 に近づく。この漸化式で :math:`I_1, I_2, \ldots` を順に計算してみる。

.. literalinclude:: ../examples/ch03_conditioning/recurrence_stability.py
   :language: python
   :pyobject: forward_recurrence
   :linenos:
   :caption: recurrence_stability.py（前向きの漸化式）

:download:`recurrence_stability.py をダウンロード <../examples/ch03_conditioning/recurrence_stability.py>`

数値積分（``scipy.integrate.quad``）による基準値と比べた結果は次のとおりである。

.. literalinclude:: _generated/outputs/recurrence_stability.txt
   :language: text

:math:`n = 18` で値が負になり、:math:`n = 20` では :math:`-30` という、:math:`0 < I_n < 1/21` に反する値になる。原因は次のとおりである。:math:`I_0` を丸めたときの誤差を :math:`\varepsilon_0` とすると、計算値 :math:`\hat{I}_n` の誤差 :math:`\varepsilon_n = \hat{I}_n - I_n` は :math:`\varepsilon_n = -n\,\varepsilon_{n-1}` を満たし、:math:`|\varepsilon_n| = n!\,|\varepsilon_0|` と階乗で増える。:math:`20! \approx 2.4 \times 10^{18}` なので、:math:`10^{-17}` 程度の最初の誤差が 30 程度に拡大される（:numref:`fig-ch03-recurrence`）。積分 :math:`I_n` を求める問題そのものは良条件であり、悪いのは解き方である。同じ漸化式を逆向きに :math:`I_{n-1} = (1 - I_n)/n` と使えば、誤差は 1 ステップごとに :math:`1/n` 倍に縮むので安定になる（問 3.5）。

.. figure:: _generated/images/fig_ch03_recurrence.svg
   :name: fig-ch03-recurrence
   :width: 80%

   漸化式 :math:`I_n = 1 - n I_{n-1}` を前向きに計算したときの誤差と :math:`n!\,u`

このように誤差が段階ごとに増幅される現象は、常微分方程式や偏微分方程式の時間発展の計算でも現れる。:ref:`1 章 <ch01>`\ のオイラー法で刻み幅が大きすぎると数値解が発散したのも、1 ステップごとに誤差が :math:`|1 - kh|` 倍されるからである。常微分方程式の解法の安定性は :ref:`12 章 <ch12>`\ で、偏微分方程式の差分法の安定性は :ref:`14 章 <ch14>`\ で扱う。そこでの「安定性」は、本節の考え方を時間発展に当てはめたものである。

.. _ch03-problem-or-algorithm:

「悪い問題」と「悪い解き方」の区別
----------------------------------

計算結果の誤差が大きいとき、その原因は「問題が悪条件である」か「アルゴリズムが不安定である」かのどちらか（または両方）である。式 :eq:`eq-ch03-fwd-bwd` に従って整理すると、:numref:`tab-ch03-diagnosis` のようになる。

.. list-table:: 誤差の原因と対策
   :name: tab-ch03-diagnosis
   :header-rows: 1
   :widths: 20 40 40

   * -
     - 安定なアルゴリズム
     - 不安定なアルゴリズム
   * - 良条件の問題
     - 正確な答えが得られる
     - 誤差が大きい。アルゴリズム（式の形）を変えれば直る
   * - 悪条件の問題
     - 誤差は :math:`\kappa u` 程度。アルゴリズムを変えても直らない。問題の立て方を変えるか、精度を上げる
     - 誤差が大きい。まずアルゴリズムを安定なものにする

2 つの対策はまったく異なるので、どちらの原因かを見分けることが重要である。次の 2 つの例で考える。

例 1: 悪い問題（展開した多項式の評価）
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

多項式 :math:`p(x) = (x - 1)^7` を展開した形

.. math::

   p(x) = x^7 - 7x^6 + 21x^5 - 35x^4 + 35x^3 - 21x^2 + 7x - 1

の係数から、ホーナー法で値を計算する。

.. literalinclude:: ../examples/ch03_conditioning/ill_vs_unstable.py
   :language: python
   :pyobject: horner
   :linenos:
   :caption: ill_vs_unstable.py（ホーナー法）

:download:`ill_vs_unstable.py をダウンロード <../examples/ch03_conditioning/ill_vs_unstable.py>`

:math:`x = 1` の近くで、展開形（expanded）と因数分解形 :math:`(x - 1)^7`\ （factored）を比べた結果は次のとおりである。cond は後述の条件数である。

.. literalinclude:: _generated/outputs/ill_vs_unstable.txt
   :language: text

:math:`x = 1.001` では、真の値 :math:`10^{-21}` に対して展開形は :math:`-2 \times 10^{-15}` と、符号すら合わない。:numref:`fig-ch03-poly7` のように、:math:`x = 1` の近くでは展開形の値は :math:`10^{-15}` 程度の幅でばらつく。

.. figure:: _generated/images/fig_ch03_poly7.svg
   :name: fig-ch03-poly7
   :width: 80%

   :math:`(x - 1)^7` を展開形（ホーナー法）と因数分解形で評価した値

ホーナー法は後退安定であることが知られている。計算値は、各係数 :math:`a_i` を相対的に :math:`2nu` 程度ずらした多項式の正確な値になっている。したがって誤差の原因は問題の側にある。係数 :math:`a_i` の相対的な摂動に対する多項式の値の条件数は

.. math::
   :label: eq-ch03-poly-cond

   \kappa(x) = \frac{\sum_i |a_i|\,|x|^i}{|p(x)|} = \left(\frac{1 + |x|}{|x - 1|}\right)^7 \qquad (\text{for } p(x) = (x - 1)^7,\ x > 0)

であり、:math:`x = 1.001` では約 :math:`10^{23}` にもなる（実行結果の cond の列）。大きさ 35 程度の項を足し引きして :math:`10^{-21}` を作ろうとしているので、各項の :math:`u` 程度の誤差 :math:`35u \approx 4 \times 10^{-15}` がそのまま残る。どれほど丁寧に足しても、「係数から値を求める」という問題の立て方のままでは精度は得られない。対策は問題の立て方を変えること、すなわち根の情報を保った因数分解形 :math:`(x - 1)^7` で計算することである（因数分解形では :math:`x - 1` が正確に計算される）。

例 2: 悪い解き方（:math:`1 - \cos x`）
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

関数 :math:`f(x) = 1 - \cos x` の相対条件数は

.. math::

   \kappa_f(x) = \left|\frac{x \sin x}{1 - \cos x}\right| \to 2 \qquad (x \to 0)

であり、:math:`x` が小さいとき問題は良条件である。ところが実行結果の例 2 のように、そのまま計算すると（naive）、:math:`x = 10^{-7}` で 3 桁、:math:`x = 10^{-9}` では 1 桁も正しくない。:math:`\cos x \approx 1 - x^2/2` の計算値に入る :math:`u` 程度の絶対誤差が、:math:`1` との引き算で答え :math:`x^2/2` に対する相対誤差 :math:`2u/x^2` に拡大されるからである。問題が良条件なのに誤差が大きいので、原因はアルゴリズムにある。三角関数の公式で :math:`1 - \cos x = 2\sin^2(x/2)` と変形すれば、引き算が無くなり、どの :math:`x` でも正確な値が得られる（stable の列）。

まとめると、誤差が大きいときは、まず問題の条件数を見積もる。:math:`\kappa u` が許容誤差より大きければ問題の立て方を見直し（あるいは高精度の演算を使い）、:math:`\kappa u` が十分小さいのに誤差が大きければアルゴリズムを見直す。

.. _ch03-convergence:

収束と収束次数
--------------

反復法と収束
^^^^^^^^^^^^

非線形方程式（:ref:`4 章 <ch04>`）や大規模な連立一次方程式（:ref:`6 章 <ch06>`）、固有値問題（:ref:`7 章 <ch07>`）の多くは、近似解の列 :math:`x_0, x_1, x_2, \ldots` を作って真の解 :math:`x^*` に近づける\ **反復法**\ で解く。反復法の誤差を :math:`e_k = |x_k - x^*|` とし、:math:`e_k \to 0` となるとき反復は\ **収束**\ するという。反復法を比べるには、収束する速さを表す尺度が必要である。

収束次数の定義
^^^^^^^^^^^^^^

ある :math:`p \ge 1` と定数 :math:`C > 0` について

.. math::
   :label: eq-ch03-order

   \lim_{k \to \infty} \frac{e_{k+1}}{e_k^{\,p}} = C

が成り立つとき、反復は\ **収束次数** :math:`p` で収束するという（:math:`p = 1` の場合は :math:`0 < C < 1` とする）。代表的な場合は次のとおりである。

- **1 次収束**\ （linear convergence）\ : :math:`p = 1`。誤差は毎回ほぼ :math:`C` 倍になる。:math:`C` を収束率という。1 回の反復で正しい桁が約 :math:`-\log_{10} C` 桁ずつ増える。:math:`C = 0.1` なら 1 桁ずつ、:math:`C = 0.9` なら約 0.05 桁ずつである。
- **超 1 次収束**\ （superlinear convergence）\ : :math:`e_{k+1}/e_k \to 0`。1 次収束より速い。:math:`1 < p < 2` の収束はこれに含まれる。
- **2 次収束**\ （quadratic convergence）\ : :math:`p = 2`。:math:`e_{k+1} \approx C e_k^2` なので、:math:`e_k` が十分小さくなると、正しい桁数が反復ごとに約 2 倍になる。

1 次収束と 2 次収束の違いは劇的である。誤差 :math:`10^{-1}` から :math:`10^{-16}` まで減らすのに、:math:`C = 0.5` の 1 次収束では約 50 回の反復が必要だが、2 次収束（:math:`C \approx 1`）では :math:`10^{-1} \to 10^{-2} \to 10^{-4} \to 10^{-8} \to 10^{-16}` と 4 回で済む。

3 つの反復の比較
^^^^^^^^^^^^^^^^

次の 3 つの反復で誤差の減り方を比べる（各手法の導出と収束の理由は :ref:`4 章 <ch04>`\ で扱う）。

- 不動点反復 :math:`x_{k+1} = \cos x_k`。方程式 :math:`x = \cos x` の解 :math:`x^* \approx 0.739` に 1 次収束し、収束率は :math:`|\sin x^*| \approx 0.674` である。
- 割線法で :math:`x^2 - 2 = 0` を解く。収束次数は黄金比 :math:`(1 + \sqrt{5})/2 \approx 1.618` である（超 1 次収束）。
- ニュートン法 :math:`x_{k+1} = x_k - (x_k^2 - 2)/(2x_k)`。:math:`\sqrt{2}` に 2 次収束し、:math:`C = 1/(2\sqrt{2}) \approx 0.354` である。

収束次数は、式 :eq:`eq-ch03-order` から :math:`e_{k+1} \approx C e_k^p`、:math:`e_k \approx C e_{k-1}^p` の比の対数をとって

.. math::
   :label: eq-ch03-order-estimate

   p \approx \frac{\log(e_{k+1}/e_k)}{\log(e_k/e_{k-1})}

と推定できる。

.. literalinclude:: ../examples/ch03_conditioning/convergence_order.py
   :language: python
   :pyobject: estimate_orders
   :linenos:
   :caption: convergence_order.py（収束次数の推定）

:download:`convergence_order.py をダウンロード <../examples/ch03_conditioning/convergence_order.py>`

誤差が丸め誤差の水準（:math:`10^{-14}` 以下）に達した点は、推定に使わない（14 行目）。実行結果は次のとおりである。

.. literalinclude:: _generated/outputs/convergence_order.txt
   :language: text

不動点反復では誤差の比 :math:`e_k/e_{k-1}` が :math:`0.674` に近づき、推定した次数は 1 の前後で振動しながら 1 に近づく（:math:`\cos` の導関数が負なので、誤差の符号が交互に変わり、比が振動する）。割線法の推定値は 1.5〜1.7 程度で :math:`1.618` に近く、ニュートン法は 2.258、1.984、2.000 と 2 に収束している。ニュートン法では 5 回の反復で丸め誤差の水準に達し、それ以上の推定はできない。収束が速い方法ほど、次数を推定できる点の数は少ない。

:numref:`fig-ch03-convergence` の左は、反復回数 :math:`k` と誤差 :math:`e_k` を片対数グラフに描いたものである。1 次収束は直線になり、その傾きが :math:`\log_{10} C` である。超 1 次収束と 2 次収束は、下に曲がって急激に落ちる。右は :math:`e_k` と :math:`e_{k+1}` を両対数グラフに描いたもので、:math:`\log e_{k+1} \approx p \log e_k + \log C` なので、点列の傾きが収束次数 :math:`p` を表す。

.. figure:: _generated/images/fig_ch03_convergence.svg
   :name: fig-ch03-convergence
   :width: 100%

   1 次収束・超 1 次収束・2 次収束の誤差の推移（左: 片対数、右: :math:`e_k` と :math:`e_{k+1}` の両対数）

収束次数は速さの目安であって、計算時間そのものではない。ニュートン法は 1 回の反復で導関数（多変数ならヤコビ行列と連立一次方程式）が必要であり、1 回あたりの計算量が大きい。また、収束次数は解の十分近くでの性質であり、初期値が解から遠いと収束しないこともある。これらの兼ね合いは :ref:`4 章 <ch04>`\ で扱う。

なお、「収束次数」（反復回数に対する誤差の減り方）と、次節の「誤差の次数」（刻み幅 :math:`h` に対する誤差の減り方）は別の概念である。どちらも対数をとって傾きとして測る点が共通している。

.. _ch03-order-experiment:

誤差の次数を実験で確かめる
--------------------------

両対数グラフの傾き
^^^^^^^^^^^^^^^^^^

離散化を使う方法（数値微分・数値積分・微分方程式の解法）の誤差は、刻み幅 :math:`h` に対して :math:`E(h) \approx C h^p` と振る舞うことが多い（:ref:`2 章 <ch02>`\ のオーダー記法）。両辺の対数をとると

.. math::
   :label: eq-ch03-loglog

   \log E(h) \approx p \log h + \log C

となるので、:math:`h` と :math:`E(h)` を両対数グラフに描くと、傾き :math:`p` の直線になる。理論で導いた次数 :math:`p` と、実験で測った傾きが一致すれば、理論と実装の両方が正しいことの強い裏付けになる。逆に一致しなければ、実装の誤り（係数の間違い、境界の扱いの誤りなど）を疑う手がかりになる。本書では、誤差の次数を導いた手法について、必ずこの方法で確かめる。

ここでは、:math:`f(x) = e^x` の :math:`x = 1` での微分を、前進差分 :math:`(f(x + h) - f(x))/h` と中心差分 :math:`(f(x + h) - f(x - h))/(2h)` で近似する例を使う。テイラー展開（:ref:`付録 A <app-a>`）から、前進差分の誤差は :math:`\frac{h}{2}f''(x) + O(h^2)` で 1 次、中心差分の誤差は :math:`\frac{h^2}{6}f'''(x) + O(h^4)` で 2 次である（詳しくは :ref:`10 章 <ch10>`）。

次数の求め方は 3 つある。

**(1) 最小二乗法で傾きを当てはめる**。複数の :math:`h` での誤差 :math:`E(h)` から、式 :eq:`eq-ch03-loglog` の直線を最小二乗法で当てはめる。NumPy では ``np.polyfit(np.log(h), np.log(err), 1)`` の 1 次の係数が :math:`p` である。

.. literalinclude:: ../examples/ch03_conditioning/order_estimation.py
   :language: python
   :pyobject: fit_order
   :linenos:
   :caption: order_estimation.py（傾きの当てはめ）

:download:`order_estimation.py をダウンロード <../examples/ch03_conditioning/order_estimation.py>`

**(2) 刻み幅を半分にしたときの比を見る**。:math:`h` を半分にすると誤差は :math:`2^{-p}` 倍になるので、

.. math::
   :label: eq-ch03-observed-order

   p \approx \log_2 \frac{E(h)}{E(h/2)}

で隣り合う 2 点から次数が求まる。:math:`h` を変えるにつれて :math:`p` の値が理論値に近づいていくかを見れば、漸近的な範囲（:math:`C h^p` の項が支配的な範囲）に入っているかも分かる。

**(3) 厳密な値を使わずに求める**。実際の問題では厳密な値が分からないことが多い。近似値を :math:`Q(h) \approx Q + C h^p` とすると、

.. math::

   Q(h) - Q(h/2) \approx C h^p (1 - 2^{-p}), \qquad Q(h/2) - Q(h/4) \approx C h^p 2^{-p} (1 - 2^{-p})

なので、その比から

.. math::
   :label: eq-ch03-order-no-exact

   p \approx \log_2 \frac{|Q(h) - Q(h/2)|}{|Q(h/2) - Q(h/4)|}

が得られる。3 つの刻み幅での近似値だけで次数が分かるので、厳密解の無いシミュレーションの検証（収束試験、:ref:`16 章 <ch16>`）に使える。

実行結果は次のとおりである。log2 ratio が (2) の方法、no exact が (3) の方法で求めた次数である。

.. literalinclude:: _generated/outputs/order_estimation.txt
   :language: text

前進差分の当てはめた傾きは 1.0058、中心差分は 2.0001 で、理論の次数 1 と 2 によく一致する。(2) と (3) の推定値も、:math:`h` が小さくなるにつれて 1 と 2 に近づいている。当てはめた定数 :math:`C` は、前進差分で 1.41、中心差分で 0.453 であり、理論値 :math:`e/2 \approx 1.36`、:math:`e/6 \approx 0.453` に近い（前進差分では :math:`h` の大きい点で :math:`O(h^2)` の項が効くので少しずれる）。

丸め誤差による下限
^^^^^^^^^^^^^^^^^^

実行結果の最後は、中心差分で :math:`h` を極端に小さくした場合である。:math:`h = 10^{-5}` 付近で誤差は最小（約 :math:`6 \times 10^{-11}`）になり、それより小さい :math:`h` では誤差が増える。:ref:`2 章 <ch02>`\ で見た打ち切り誤差と丸め誤差の兼ね合いである。:numref:`fig-ch03-order-loglog` のように、両対数グラフの右側（打ち切り誤差が支配的な範囲）では点が傾き 1 と 2 の直線に乗るが、左側（丸め誤差が支配的な範囲）では傾きがおよそ :math:`-1` で、点がばらつく。

.. figure:: _generated/images/fig_ch03_order_loglog.svg
   :name: fig-ch03-order-loglog
   :width: 80%

   前進差分と中心差分の誤差（両対数）。右側の直線部分の傾きが誤差の次数を表す。

したがって、次数を測るときは次の点に注意する。

- :math:`h` は等比数列（:math:`h, h/2, h/4, \ldots` や :math:`10^{-1}, 10^{-2}, \ldots`）にとる。両対数グラフで点が等間隔に並ぶ。
- **漸近的な範囲で測る**。:math:`h` が大きすぎると高次の項が効いて傾きがずれ、小さすぎると丸め誤差が支配的になる。グラフを描いて、直線に乗っている範囲だけを当てはめに使う。
- 解が滑らかでない（導関数が不連続など）と、理論より低い次数しか出ないことがある。これは実装の誤りではなく、理論の前提が成り立たないためである。
- 誤差の測り方（最大値ノルム、2 ノルム、ある 1 点での誤差など）を決めておく。

計算量との関係も見ておく。1 次元の問題で、刻み幅 :math:`h` の計算量 :math:`W` が :math:`1/h` に比例するなら、誤差は :math:`W^{-p}` に比例する。横軸を計算量（関数の評価回数など）にした両対数グラフでは傾きが :math:`-p` になり、同じ計算量でどちらの方法が精度が良いかを直接比べられる。:numref:`tab-ch03-plots` に、本書で使うグラフの種類をまとめる。

.. list-table:: 誤差の振る舞いを調べるグラフ
   :name: tab-ch03-plots
   :header-rows: 1
   :widths: 30 20 50

   * - 横軸と縦軸
     - 目盛り
     - 読み取れること
   * - 刻み幅 :math:`h` と誤差 :math:`E(h)`
     - 両対数
     - 傾きが誤差の次数 :math:`p`
   * - 計算量 :math:`W` と誤差
     - 両対数
     - 傾きが :math:`-p`\ （1 次元の場合）。手法の効率の比較
   * - 反復回数 :math:`k` と誤差 :math:`e_k`
     - 片対数
     - 直線なら 1 次収束で、傾きが :math:`\log_{10} C`
   * - :math:`e_k` と :math:`e_{k+1}`
     - 両対数
     - 傾きが収束次数 :math:`p`

.. _ch03-stopping:

停止条件の決め方
----------------

反復法は無限に続けることができないので、どこかで止める必要がある。止めるのが早すぎれば精度が足りず、遅すぎれば計算が無駄になる。さらに、許容誤差を厳しくしすぎると、丸め誤差のために永遠に条件が満たされないこともある。よく使う停止条件は次の 3 つである。

1. **更新量による条件**: :math:`|x_{k+1} - x_k| \le \mathrm{atol} + \mathrm{rtol}\,|x_{k+1}|`。近似解がほとんど変わらなくなったら止める。:ref:`2 章 <ch02>`\ の式 :eq:`eq-ch02-mixed` と同じく、相対許容誤差 :math:`\mathrm{rtol}` と絶対許容誤差 :math:`\mathrm{atol}` を組み合わせる（解が 0 の近くにある場合に備えて :math:`\mathrm{atol}` を入れる）。
2. **残差による条件**: :math:`|f(x_k)| \le \mathrm{ftol}`\ （方程式 :math:`f(x) = 0` の場合）、または相対残差 :math:`\|\bm{b} - A\bm{x}_k\| / \|\bm{b}\| \le \mathrm{tol}`\ （連立一次方程式の場合）。方程式がどれだけ満たされているかで判定する。
3. **最大反復回数**: :math:`k` が上限に達したら止め、**収束しなかったことを利用者に知らせる**。どんな反復法にも必ず付ける安全装置である。

3 つを組み合わせたニュートン法の例を示す。

.. literalinclude:: ../examples/ch03_conditioning/stopping_criteria.py
   :language: python
   :pyobject: newton_with_stopping
   :linenos:
   :caption: stopping_criteria.py（停止条件付きのニュートン法）

:download:`stopping_criteria.py をダウンロード <../examples/ch03_conditioning/stopping_criteria.py>`

実行結果は次のとおりである。

.. literalinclude:: _generated/outputs/stopping_criteria.txt
   :language: text

例 1 では、初期値 1 から 6 回、初期値 :math:`10^6` から 25 回の反復で更新量の条件により止まっている。初期値が遠いと、解の近くに来るまでの間（この場合は誤差がほぼ半分ずつしか減らない）に反復回数を要する。最大反復回数を 10 回にすると、まだ :math:`x \approx 977` の段階で打ち切られ、「未収束」と報告される。戻り値に停止の理由を含めておけば、利用者は結果を信用してよいかを判断できる。SciPy の関数も同様で、``scipy.optimize.root_scalar`` の結果の ``converged``、``scipy.integrate.solve_ivp`` の ``success``、``scipy.sparse.linalg.cg`` の戻り値 ``info`` などで収束したかを確かめられる。

残差と誤差の違い
^^^^^^^^^^^^^^^^

残差が小さいことは、誤差が小さいことを意味しない。方程式 :math:`f(x) = 0` の単根 :math:`x^*` の近くでは :math:`f(x) \approx f'(x^*)(x - x^*)` なので、

.. math::
   :label: eq-ch03-residual-error

   |x - x^*| \approx \frac{|f(x)|}{|f'(x^*)|}

である。:math:`|f'(x^*)|` が小さい（グラフが根の近くで平ら）と、残差が小さくても誤差は大きい。:math:`1/|f'(x^*)|` は、根を求める問題の絶対条件数にあたる。重根ではさらに極端で、実行結果の例 2 の :math:`f(x) = (x - 1)^3` では、:math:`x = 1.0001`\ （誤差 :math:`10^{-4}`）で残差が :math:`10^{-12}` になってしまう。残差が :math:`10^{-12}` 以下という条件では、4 桁しか正しくない近似解でも受け入れてしまう。さらに、展開した形 :math:`x^3 - 3x^2 + 3x - 1` で計算すると、:math:`x = 1.000001` では真の残差 :math:`10^{-18}` に対して計算値は :math:`10^{-16}` 程度で、残差の値自体が丸め誤差で決まっている。

連立一次方程式でも同じで、式 :eq:`eq-ch03-linear-bound` のとおり、相対誤差は最大で :math:`\cond(A)` 倍の相対残差になる（:ref:`5 章 <ch05>`、:ref:`6 章 <ch06>`）。

また、残差の大きさは方程式の書き方（スケール）に依存する。例 3 のように、:math:`f(x) = x^2 - 2` を :math:`10^{-10}` 倍した方程式は同じ根を持つが、残差は :math:`10^{-10}` 倍になる。残差に対する絶対的な許容値 :math:`\mathrm{ftol}` は、問題の大きさに合わせて決めなければ意味を持たない。

許容誤差の決め方
^^^^^^^^^^^^^^^^

停止条件の許容誤差を決めるときは、次の点に注意する。

- **更新量は誤差の目安にすぎない**。1 次収束で収束率が :math:`C` のとき、:math:`e_k \approx |x_{k+1} - x_k| \cdot \frac{1}{1 - C}` なので、:math:`C` が 1 に近い（収束が遅い）と、更新量が小さくても誤差は大きい。たとえば :math:`C = 0.99` なら誤差は更新量の約 100 倍である。2 次収束なら、更新量は誤差のよい推定値になる。
- **達成できない許容誤差を指定しない**。:math:`\mathrm{rtol}` を :math:`u` より小さくすると、丸め誤差のために条件が永遠に満たされない。問題の条件数が :math:`\kappa` なら、達成できる精度は :math:`\kappa u` 程度である。実際、:numref:`ch03-convergence`\ の実験のニュートン法では、収束後に隣り合う 2 つの浮動小数点数の間を行き来する様子が見られる（:math:`x_{k+1} = x_k` にはならない）。:math:`\mathrm{rtol}` は :math:`u` の数倍〜数十倍以上にし、最大反復回数を必ず設定する。
- **必要以上に厳しくしない**。:ref:`1 章 <ch01>`\ で述べたように、モデル誤差・データの誤差・離散化の打ち切り誤差より桁違いに小さい許容誤差は無駄である。たとえば陰解法の各ステップで解く非線形方程式（:ref:`12 章 <ch12>`）の許容誤差は、時間方向の打ち切り誤差より少し小さければ十分である。

.. _ch03-summary:

まとめ
------

- 問題の\ **条件数**\ は、入力の相対誤差が答えの相対誤差に何倍に拡大されるかを表す。関数の相対条件数は :math:`\kappa_f(x) = |x f'(x)/f(x)|`、行列の条件数は :math:`\cond(A) = \|A\|\,\|A^{-1}\|`\ （:ref:`5 章 <ch05>`）である。:math:`\log_{10}\kappa` 桁程度の精度は、どう計算しても失われる。
- 前進誤差は答えの空間での誤差、後退誤差は「計算結果がどれだけずれた入力に対する正確な答えか」である。**前進誤差 ≲ 条件数 × 後退誤差**\ が成り立つ。
- 後退誤差が常に :math:`u` 程度のアルゴリズムを\ **後退安定**\ という。後退安定なアルゴリズムの誤差は :math:`\kappa u` 程度で、これが望み得る最善である。部分ピボット選択付きのガウスの消去法（``np.linalg.solve``）やホーナー法は後退安定である。
- 誤差が大きいときは、条件数を見積もって「悪い問題」か「悪い解き方」かを区別する。前者には問題の立て方を変え、後者にはアルゴリズムを変える。
- 反復法の\ **収束次数** :math:`p` は :math:`e_{k+1} \approx C e_k^p` で定義される。1 次収束では誤差が毎回ほぼ :math:`C` 倍に、2 次収束では正しい桁数が毎回ほぼ 2 倍になる。
- 刻み幅に対する誤差の次数は、**両対数グラフの傾き**\ として実験で確かめる。最小二乗法による当てはめ、:math:`\log_2(E(h)/E(h/2))`、厳密な値を使わない :math:`\log_2` の比の 3 つの方法がある。丸め誤差が支配的な範囲を除いて測る。
- 反復法の停止条件には、更新量・残差・最大反復回数を組み合わせる。残差が小さくても誤差が小さいとは限らず、達成できない許容誤差を指定してはならない。

.. _ch03-exercises:

確認問題
--------

.. _ex-ch03-1:

**問 3.1**\ （計算・導出）次の関数の相対条件数 :math:`\kappa_f(x)` を求め、どのような :math:`x` で悪条件になるかを答えよ。(1) :math:`f(x) = x^n`、(2) :math:`f(x) = e^x`、(3) :math:`f(x) = \log x`、(4) :math:`f(x) = \sin x`、(5) :math:`f(x) = \arcsin x`\ （:math:`|x| < 1`）。:ref:`→ 解答 <ans-ch03-1>`

.. _ex-ch03-2:

**問 3.2**\ （計算・導出）浮動小数点数の足し算 :math:`\mathrm{fl}(x + y)` が後退安定であることを示せ。さらに、:math:`x, y` が正確な浮動小数点数のとき、前進誤差（相対誤差）が :math:`\frac{|x| + |y|}{|x + y|}\,u` 以下であることを式 :eq:`eq-ch03-fwd-bwd` の考え方で導き、桁落ちとの関係を説明せよ。:ref:`→ 解答 <ans-ch03-2>`

.. _ex-ch03-3:

**問 3.3**\ （実装）\ :math:`a_n = (1 + 1/n)^n` は :math:`n \to \infty` で :math:`e` に収束する。:math:`n = 10, 10^2, \ldots, 10^{15}` について誤差 :math:`|a_n - e|` を計算し、:math:`h = 1/n` に対する誤差の次数を両対数グラフの傾き（最小二乗法）で求めよ。また、:math:`n` が大きいところで誤差が減らなくなる理由を説明せよ。:ref:`→ 解答 <ans-ch03-3>`

.. _ex-ch03-4:

**問 3.4**\ （考察）ある人が、方程式 :math:`f(x) = 0` をニュートン法で解くプログラムで「:math:`|f(x_k)| < 10^{-10}` になったら止める」という停止条件だけを使っている。この停止条件にはどのような問題があるか。:math:`f(x) = 10^{-12}(x^2 - 2)` の場合と :math:`f(x) = (x - 1)^3` の場合を例に挙げて説明し、改善案を述べよ。:ref:`→ 解答 <ans-ch03-4>`

.. _ex-ch03-5:

**問 3.5**\ （実装）式 :eq:`eq-ch03-integral` の :math:`I_{20}` を、漸化式を後ろ向きに使った :math:`I_{n-1} = (1 - I_n)/n` で求めよ。出発値は :math:`I_N = 0`\ （:math:`N > 20`）とし、:math:`N = 25, 30, 40` で結果を比べよ。なぜこの方法は安定なのか、誤差の伝わり方から説明せよ。:ref:`→ 解答 <ans-ch03-5>`
