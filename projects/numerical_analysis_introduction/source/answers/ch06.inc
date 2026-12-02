.. _ans-ch06:

連立一次方程式（反復法）
------------------------

.. _ans-ch06-1:

**問 6.1**\ （:ref:`問題に戻る <ex-ch06-1>`）

:math:`A = T/h^2` の対角部分は :math:`D = (2/h^2)I` なので、ヤコビ法の反復行列は :math:`G_J = I - D^{-1}A = I - T/2` である。:math:`T` の固有値 :math:`2 - 2\cos(j\pi h)` を代入すると、:math:`G_J` の固有値は

.. math::

   \mu_j = 1 - \frac{2 - 2\cos(j\pi h)}{2} = \cos(j\pi h), \quad j = 1, \dots, n

となる。絶対値が最大になるのは :math:`j = 1` と :math:`j = n`\ （:math:`\cos(n\pi h) = -\cos(\pi h)`）で、:math:`\rho(G_J) = \cos(\pi h) \approx 1 - \pi^2h^2/2` である。これは 2 次元の場合（式 :eq:`eq-ch06-rho-jacobi`）と同じ値で、次元によらず :math:`1 - \rho(G_J)` は :math:`h^2` に比例する。

:math:`n = 100` では :math:`h = 1/101`、:math:`\rho(G_J) = \cos(\pi/101) \approx 0.999516` である。式 :eq:`eq-ch06-iter-count` から

.. math::

   k \approx \frac{\ln 10^{-8}}{\ln 0.999516} \approx 3.8 \times 10^4

回となる。近似式 :math:`k \approx 2\ln(10^8)/(\pi h)^2` でもほぼ同じ値になる。未知数がわずか 100 個の三重対角行列に 4 万回近い反復が必要であり、この問題はトーマス法（:ref:`5 章 <ch05>`）なら :math:`O(n)` の手間で直接解ける。1 次元の問題に古典的な反復法を使う理由は無い。

.. _ans-ch06-2:

**問 6.2**\ （:ref:`問題に戻る <ex-ch06-2>`）

:math:`\bm{r}_k = \bm{b} - A\bm{x}_k` とし、:math:`g(\alpha) = \phi(\bm{x}_k + \alpha\bm{r}_k)` を展開すると、:math:`A` の対称性を使って

.. math::

   g(\alpha) = \phi(\bm{x}_k) + \alpha\bm{r}_k^{\mathrm{T}}(A\bm{x}_k - \bm{b}) + \frac{\alpha^2}{2}\bm{r}_k^{\mathrm{T}}A\bm{r}_k = \phi(\bm{x}_k) - \alpha\bm{r}_k^{\mathrm{T}}\bm{r}_k + \frac{\alpha^2}{2}\bm{r}_k^{\mathrm{T}}A\bm{r}_k

となる。:math:`A` が正定値なので :math:`\bm{r}_k^{\mathrm{T}}A\bm{r}_k > 0`\ （:math:`\bm{r}_k \ne \bm{0}`）であり、:math:`g` は下に凸な 2 次関数である。:math:`g'(\alpha) = -\bm{r}_k^{\mathrm{T}}\bm{r}_k + \alpha\bm{r}_k^{\mathrm{T}}A\bm{r}_k = 0` から :math:`\alpha_k = \bm{r}_k^{\mathrm{T}}\bm{r}_k / \bm{r}_k^{\mathrm{T}}A\bm{r}_k` を得る。

次の残差は :math:`\bm{r}_{k+1} = \bm{b} - A(\bm{x}_k + \alpha_k\bm{r}_k) = \bm{r}_k - \alpha_k A\bm{r}_k` なので

.. math::

   \bm{r}_{k+1}^{\mathrm{T}}\bm{r}_k = \bm{r}_k^{\mathrm{T}}\bm{r}_k - \alpha_k\bm{r}_k^{\mathrm{T}}A\bm{r}_k = 0

となる。これは :math:`g'(\alpha_k) = 0` の言い換えでもある。:math:`g'(\alpha) = \nabla\phi(\bm{x}_k + \alpha\bm{r}_k)^{\mathrm{T}}\bm{r}_k` なので、「直線探索で最小になった点では、新しい勾配が探索方向と直交する」という一般的な性質の現れである。最急降下法では探索方向が残差そのものなので、連続する 2 つの方向が直交し、:numref:`fig-ch06-sd-cg-path` のように直角に折れ曲がるジグザグの経路になる。

.. _ans-ch06-3:

**問 6.3**\ （:ref:`問題に戻る <ex-ch06-3>`）

2 次元ポアソン方程式の 5 点差分の行列は、対角成分がすべて :math:`4/h^2` である。したがってヤコビ前処理は :math:`M = D = (4/h^2)I` で、:math:`M^{-1}A = (h^2/4)A` は :math:`A` の定数倍にすぎない。定数倍しても固有値の比（条件数）も分布の形も変わらないので、前処理の効果は無い。

近似解の列まで一致することは、式 :eq:`eq-ch06-pcg` で :math:`M = cI` とおくと確かめられる。:math:`\bm{z}_k = \bm{r}_k/c` なので、:math:`\alpha_k` の分子 :math:`\bm{r}_k^{\mathrm{T}}\bm{z}_k` は前処理なしの :math:`1/c` 倍、:math:`\bm{p}_k` も前処理なしの方向の :math:`1/c` 倍になる（帰納法で示せる）。すると :math:`\bm{p}_k^{\mathrm{T}}A\bm{p}_k` は :math:`1/c^2` 倍、:math:`\alpha_k` は :math:`c` 倍で、:math:`\alpha_k\bm{p}_k` は前処理なしと同じになる。:math:`\beta_k` は比なので :math:`c` が打ち消し合う。したがって :math:`\bm{x}_k` は丸め誤差を除いて前処理なしと一致する。実行結果で、反復回数だけでなく直接法の解との差（:math:`1.485 \times 10^{-10}`）まで同じなのはこのためである。

ヤコビ前処理が効くのは、対角成分の大きさが行によって大きく異なる場合、つまり方程式ごとの「単位」や「スケール」がそろっていない場合である（問 6.4）。

.. _ans-ch06-4:

**問 6.4**\ （:ref:`問題に戻る <ex-ch06-4>`）

拡散係数 :math:`a` を格子点の間（辺の中点）で評価し、前進差分の行列 :math:`G_x, G_y` を使って :math:`A = G_x^{\mathrm{T}}\mathrm{diag}(a)G_x + G_y^{\mathrm{T}}\mathrm{diag}(a)G_y` と組み立てると、:math:`A` は自動的に対称正定値になる。:math:`a \equiv 1` のときはポアソン方程式の 5 点差分の行列に一致する。:math:`\kappa(D^{-1}A)` は、同じ固有値を持つ対称行列 :math:`D^{-1/2}AD^{-1/2}` の固有値から計算した。

.. literalinclude:: ../examples/exercises/ex06_4_jacobi_preconditioner.py
   :language: python
   :pyobject: variable_diffusion_matrix
   :linenos:
   :caption: ex06_4_jacobi_preconditioner.py（係数が変わる拡散方程式の行列）

:download:`ex06_4_jacobi_preconditioner.py をダウンロード <../examples/exercises/ex06_4_jacobi_preconditioner.py>`

.. literalinclude:: _generated/outputs/ex06_4_jacobi_preconditioner.txt
   :language: text

:math:`p = 0`\ （:math:`a \equiv 1`）では :math:`\kappa(A) = 441` で、本文のポアソン方程式（:math:`n = 32`）の値と一致し、前処理の効果は無い（問 6.3）。:math:`p` を大きくすると、:math:`a` の大きい領域の行ほど対角成分が大きくなり、:math:`\kappa(A)` は :math:`a` の変化の幅にほぼ比例して増える。前処理なしの反復回数は 59 回から 9535 回まで増え、ほぼ :math:`\sqrt{\kappa(A)}` に比例している。ヤコビ前処理を使うと、各行を対角成分で割ることで行ごとのスケールの違いが打ち消され、:math:`\kappa(D^{-1}A)` は数百にとどまる。反復回数も約 90 回で、:math:`p` によらずほぼ一定になる。

:math:`p = 6` では :math:`\kappa(D^{-1}A) = 129` と :math:`p = 0` の 441 より小さいのに、反復回数は 89 回と :math:`p = 0` の 59 回より多い。反復回数は条件数だけでなく固有値の分布や右辺にも依存し、式 :eq:`eq-ch06-cg-bound` は上界にすぎないことの例である。いずれにせよ、ほとんど手間のかからないヤコビ前処理で反復回数が 1/100 以下になる場合があるので、係数が大きく変わる問題では最初に試す価値がある。

.. _ans-ch06-5:

**問 6.5**\ （:ref:`問題に戻る <ex-ch06-5>`）

指定した固有値 :math:`\lambda_i` を持つ対称行列を、乱数から作った直交行列 :math:`Q` で :math:`A = Q\,\mathrm{diag}(\lambda_i)\,Q^{\mathrm{T}}` として作り、共役勾配法で相対残差が :math:`10^{-10}` 未満になるまでの反復回数を数えた。

.. literalinclude:: ../examples/exercises/ex06_5_cg_clustered.py
   :language: python
   :pyobject: main
   :linenos:
   :caption: ex06_5_cg_clustered.py（固有値の分布と反復回数）

:download:`ex06_5_cg_clustered.py をダウンロード <../examples/exercises/ex06_5_cg_clustered.py>`

.. literalinclude:: _generated/outputs/ex06_5_cg_clustered.txt
   :language: text

条件数はどれも約 100 なのに、反復回数は 90 回、5 回、7 回と大きく異なる。共役勾配法の誤差は :math:`P(0) = 1` の :math:`k` 次多項式 :math:`P` で :math:`\bm{e}_k = P(A)\bm{e}_0` と書け、共役勾配法は :math:`\max_i |P(\lambda_i)|`\ （正確には :math:`\bm{e}_0` の成分で重み付けした量）を小さくする :math:`P` を選ぶ。

- 固有値が 1〜100 に一様に分布している場合は、区間全体で :math:`|P|` を小さくする必要があり、式 :eq:`eq-ch06-cg-bound` の評価に近い振る舞いになる。:math:`\frac{1}{2}\sqrt{100}\ln(2 \times 10^{10}) \approx 120` 回という見積もりに対し、実際は 90 回である。
- 固有値が 5 種類しかない場合は、:math:`P(\lambda) = \prod_{j=1}^{5}(1 - \lambda/\mu_j)` とすればすべての固有値で :math:`P = 0` となるので、5 回で（丸め誤差の範囲で）厳密解に到達する。
- 1 付近に集中した固有値と 3 個の外れ値の場合は、3 つの外れ値を根に持つ 3 次式と、1 付近で小さくなる低次の多項式の積を使えばよい。外れ値ごとに 1 回ずつ余分にかかるだけで、7 回で収束する。

この結果は、前処理の目標が「条件数を小さくする」ことだけでなく「:math:`M^{-1}A` の固有値を少数の塊に集める」ことでもあることを示している。少数の大きな固有値が外れているだけなら、共役勾配法はそれを数回の反復で処理してしまう。
