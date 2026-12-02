.. _ans-ch15:

モンテカルロ法と最適化
----------------------

.. _ans-ch15-1:

**問 15.1**\ （:ref:`問題に戻る <ex-ch15-1>`）

(a) 累積分布関数は :math:`F(x) = \int_0^x 2s\,ds = x^2`\ （:math:`0 \le x \le 1`）である。:math:`u = F(x) = x^2` を :math:`x` について解くと :math:`x = \sqrt{u}` なので、一様乱数 :math:`U` から :math:`X = \sqrt{U}` とすればよい。確かめると :math:`P(\sqrt{U} \le x) = P(U \le x^2) = x^2 = F(x)` である。

(b) 提案 :math:`x` と :math:`y` は長方形 :math:`R = [a, b] \times [0, M]` 上の一様分布に従い、その密度は :math:`1/(M(b - a))` である。採択されるのは :math:`(x, y)` が曲線の下の領域 :math:`S = \{(x, y) : 0 \le y \le f(x)\}` に入るときで、:math:`f(x) \le M` より :math:`S \subset R` だから、採択率は面積の比

.. math::

   P(\text{accept}) = \frac{|S|}{|R|} = \frac{\int_a^b f(x)\,dx}{M(b - a)} = \frac{1}{M(b - a)}

となる（密度の積分は 1）。さらに採択された :math:`x` の密度は、:math:`x` を固定したときに採択される確率 :math:`f(x)/M` に比例するので :math:`f` に一致する。本文の例では :math:`[a, b] = [0, 1]`、:math:`M = 2.4576` で採択率は :math:`1/M \approx 0.407` となり、実行結果の 0.4062 と一致した。

.. _ans-ch15-2:

**問 15.2**\ （:ref:`問題に戻る <ex-ch15-2>`）

点が四分円に入る確率は :math:`p = \pi/4` なので、:math:`Y_i = 4 \times (\text{点 } i \text{ が四分円に入れば 1、そうでなければ 0})` の平均は :math:`\pi` の推定値になる。:math:`Y_i` の分散は :math:`16 p (1 - p) \approx 2.70` で、標準誤差は :math:`1.64/\sqrt{N}` 程度である。

.. literalinclude:: ../examples/exercises/ex15_2_pi_coverage.py
   :language: python
   :linenos:
   :caption: ex15_2_pi_coverage.py

:download:`ex15_2_pi_coverage.py をダウンロード <../examples/exercises/ex15_2_pi_coverage.py>`

.. literalinclude:: _generated/outputs/ex15_2_pi_coverage.txt
   :language: text

:math:`N \ge 100` では被覆率がほぼ 0.95 になるが、:math:`N = 10` と :math:`30` では約 0.90 にとどまる。原因は 2 つある。第一に、:math:`Y_i` は 0 か 4 しかとらない離散的な変数で、:math:`N` が小さいと標本平均の分布は正規分布から離れている。第二に、標準誤差の中の標準偏差も標本から推定しているので、それ自体のばらつきが大きい（極端な場合、全点が四分円に入ると標本標準偏差が 0 になり、区間の幅が 0 になる）。信頼区間 :math:`\pm 1.96 s/\sqrt{N}` は「:math:`N` が十分大きい」ことを前提にした近似であり、少数の標本や、まれな事象の確率の推定では過信してはならない。

.. _ans-ch15-3:

**問 15.3**\ （:ref:`問題に戻る <ex-ch15-3>`）

直積型の公式では、評価点の数は :math:`10^{10}` になる。1 回の評価に 1 マイクロ秒かかるとしても約 3 時間を要し、被積分関数が高価なら現実的ではない。一方、ガウス・ルジャンドル公式は滑らかな関数に対して非常に精度が高いので、その点数を使えれば誤差は非常に小さくなりうる。つまり、直積型の公式は「点数の最小単位」が次元とともに指数的に増えることが問題である（:ref:`11 章 <ch11>`\ の次元の呪い）。

モンテカルロ法では、誤差は :math:`\sigma/\sqrt{N}` で次元に直接はよらないので、例えば :math:`N = 10^6` で :math:`10^{-3} \sigma` 程度の誤差が得られ、点数を自由に選べる。ただし :math:`\sigma` 自体が次元とともに大きくなる被積分関数もある（例えば本文の :math:`\prod_i (\pi/2)\sin(\pi x_i)` の分散は :math:`(\pi^2/8)^d - 1` で、次元とともに指数的に増える）ので、「次元によらない」のは収束の次数であって誤差の大きさではない。

準モンテカルロ法の点列は決定論的なので、1 回の計算から統計的な誤差は求まらない。コクスマ・フラウカの不等式は評価が難しく過大になりがちで、実用的な誤差の目安にはならない。そこで、スクランブルした点列（``qmc.Sobol(d, scramble=True, rng=...)``）を独立な乱数で :math:`R` 回（10〜30 回程度）作って積分し、:math:`R` 個の推定値の平均と標準誤差 :math:`s_R/\sqrt{R}` から信頼区間を作る。これがランダム化準モンテカルロ法である。

.. _ans-ch15-4:

**問 15.4**\ （:ref:`問題に戻る <ex-ch15-4>`）

最初に 2 点を評価し、その後は 1 回の評価ごとに区間が :math:`\tau = 0.618` 倍になる。:math:`k` 回の更新後の長さは :math:`2\tau^k` なので、:math:`2 \tau^k \le 10^{-8}` から

.. math::

   k \ge \frac{\log(2 \times 10^{8})}{-\log \tau} = \frac{19.11}{0.4812} \approx 39.7

となり、:math:`k = 40` 回の更新、評価の合計は 42 回である。

最小点 :math:`x^*` の近くでは :math:`f'(x^*) = 0` だから

.. math::

   f(x^* + \delta) = f(x^*) + \frac{1}{2} f''(x^*) \delta^2 + O(\delta^3)

である。関数値は相対誤差 :math:`\eps` 程度の丸め誤差を含むので、:math:`\frac{1}{2} |f''(x^*)| \delta^2 \lesssim \eps |f(x^*)|` の範囲では :math:`f(x^* + \delta)` と :math:`f(x^*)` の大小を正しく判定できない。したがって

.. math::

   |\delta| \lesssim \sqrt{\eps} \sqrt{\frac{2 |f(x^*)|}{|f''(x^*)|}}

の範囲の点はどれも最小点と区別できず、位置の精度は :math:`\sqrt{\eps} \approx 1.5 \times 10^{-8}` 程度（に関数の尺度で決まる係数を掛けたもの）が限界になる。本文の例 :math:`f = e^x - 2x` では :math:`f(x^*) = 2 - 2\log 2 \approx 0.614`、:math:`f''(x^*) = 2` なので係数は約 0.78 で、実際の誤差 :math:`7 \times 10^{-9}` と同程度である。最小点を高精度に求めたいときは、:math:`f'(x) = 0` を根の問題として解けば、:math:`\eps` に近い精度が得られる。

.. _ans-ch15-5:

**問 15.5**\ （:ref:`問題に戻る <ex-ch15-5>`）

2 次関数 :math:`f = \frac{1}{2} \bm{x}^{\mathsf T} A \bm{x}` では、方向 :math:`\bm{p}` に沿った :math:`f(\bm{x} + \alpha \bm{p})` は :math:`\alpha` の 2 次式なので、最適な歩幅は :math:`\alpha = -\bm{g}^{\mathsf T} \bm{p} / (\bm{p}^{\mathsf T} A \bm{p})` と式で求まる。勾配降下法（:math:`\bm{p} = -\bm{g}`）では :math:`\alpha = \bm{g}^{\mathsf T} \bm{g} / (\bm{g}^{\mathsf T} A \bm{g})` である。

.. literalinclude:: ../examples/exercises/ex15_5_condition_gd.py
   :language: python
   :linenos:
   :caption: ex15_5_condition_gd.py

:download:`ex15_5_condition_gd.py をダウンロード <../examples/exercises/ex15_5_condition_gd.py>`

.. literalinclude:: _generated/outputs/ex15_5_condition_gd.txt
   :language: text

勾配降下法の反復回数は :math:`\kappa` にほぼ比例して増え、1 反復ごとに誤差が :math:`(\kappa - 1)/(\kappa + 1)` 倍になるとした目安とよく一致する。初期値 :math:`(1, 1/\kappa)` は、勾配が 2 つの固有ベクトルの方向に同じ大きさの成分をもつ最も不利な場合で、反復は谷を横切るジグザグを永遠にくり返す。:math:`(\kappa - 1)/(\kappa + 1) \approx 1 - 2/\kappa` なので、誤差を一定の割合だけ減らすのに必要な反復回数は :math:`O(\kappa)` である。

BFGS 法は :math:`\kappa` によらず 2 回で終わった。厳密な直線探索を使う BFGS 法は、:math:`n` 変数の 2 次関数で高々 :math:`n` 回の反復で最小点に到達し、その時点で :math:`B_n = A^{-1}` となることが知られている（共役勾配法と同じ性質である）。:math:`\kappa = 1` では最初の勾配方向がそのまま最小点を向くので、どちらも 1 回で終わる。この結果は、悪条件の問題で 2 次の情報を使う意味をよく示している。

.. _ans-ch15-6:

**問 15.6**\ （:ref:`問題に戻る <ex-ch15-6>`）

勾配とヘッセ行列は

.. math::

   \nabla f = \begin{pmatrix} 2x \\ -2y + y^3 \end{pmatrix}, \qquad \nabla^2 f = \begin{pmatrix} 2 & 0 \\ 0 & -2 + 3y^2 \end{pmatrix}

である。最小点は :math:`(0, \pm\sqrt{2})`\ （:math:`f = -1`）で、原点は鞍点である。:math:`|y| < \sqrt{2/3}` ではヘッセ行列の :math:`(2, 2)` 成分が負で、ヘッセ行列は正定値でない。

ニュートン法は :math:`\nabla f = \bm{0}` の解を探すので、最小点・極大点・鞍点を区別しない。初期値 :math:`(1, 0.1)` では、:math:`x` は 1 回で 0 になり、:math:`y` は :math:`y_{k+1} = y_k - (-2y_k + y_k^3)/(-2 + 3y_k^2)` により :math:`0.1 \to -0.0010 \to 1.0 \times 10^{-9} \to \cdots` と 0 に 2 次収束する。つまり鞍点 :math:`(0, 0)` に速く正確に収束してしまう。実際、:math:`(1, 0.1)` でのニュートン方向 :math:`\bm{p}` の :math:`y` 成分は :math:`-0.101`、勾配の :math:`y` 成分は :math:`-0.199` で、その積 :math:`g_y p_y \approx 0.020` は正である。:math:`x` 成分の寄与 :math:`g_x p_x = -2` が大きいので :math:`\bm{g}^{\mathsf T} \bm{p}` 全体は負だが、:math:`y` 方向については :math:`f` を増やす向き（上り方向）に進んでいる。:math:`x` が 0 になった後は :math:`\bm{g}^{\mathsf T} \bm{p} > 0` となり、ニュートン方向は上り方向そのものになる。

対策は、本文の実装のように (1) :math:`\bm{g}^{\mathsf T} \bm{p} \ge 0` なら勾配方向に切り替える、(2) :math:`H + \mu I` が正定値になるように :math:`\mu` を足す（修正ニュートン法、レーベンバーグ・マーカート法と同じ発想）、(3) 信頼領域法を使い、負の曲率の方向があればその方向に進む、などである。また、収束した点でヘッセ行列が正定値かどうかを確かめれば、鞍点に止まったことに気付ける。BFGS 法は :math:`B_k` を正定値に保つので、鞍点に引き寄せられることは起こりにくい。
