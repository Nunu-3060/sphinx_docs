.. _ans-ch10:

数値微分
--------

.. _ans-ch10-1:

**問 10.1**\ （:ref:`問題に戻る <ex-ch10-1>`）

点の位置は :math:`s = 0, 1, 2`、求める導関数の階数は :math:`d = 1` である。式 :eq:`eq-ch10-undetermined` の条件を :math:`m = 0, 1, 2` について書くと、

.. math::

   \begin{aligned}
   m = 0: &\quad c_0 + c_1 + c_2 = 0 \\
   m = 1: &\quad c_1 + 2 c_2 = 1 \\
   m = 2: &\quad \tfrac{1}{2} (c_1 + 4 c_2) = 0
   \end{aligned}

となる。3 番目の式から :math:`c_1 = -4 c_2`、これを 2 番目に代入して :math:`-2 c_2 = 1`、よって :math:`c_2 = -1/2`、:math:`c_1 = 2`、:math:`c_0 = -3/2` である。したがって

.. math::

   f'(x) \approx \frac{1}{h} \left( -\frac{3}{2} f(x) + 2 f(x+h) - \frac{1}{2} f(x+2h) \right) = \frac{-3 f(x) + 4 f(x+h) - f(x+2h)}{2h}

を得る。打ち切り誤差の先頭の項は、条件を課していない :math:`m = 3` の項 :math:`h^{3-1} f'''(x) \sum_k c_k s_k^3 / 3!` である。:math:`\sum_k c_k s_k^3 = 2 \cdot 1 + (-\tfrac{1}{2}) \cdot 8 = -2` なので、誤差の先頭の項は :math:`(-2/6) h^2 f'''(x) = -(h^2/3) f'''(x)` となる。この係数は ``fd_weights([0, 1, 2], 1)`` の出力（:math:`-1.5, 2, -0.5`）でも確かめられる。

.. _ans-ch10-2:

**問 10.2**\ （:ref:`問題に戻る <ex-ch10-2>`）

:math:`E_0(h) = h^2 M_3/6 + \eps M_0/h` を微分して 0 とおくと

.. math::

   E_0'(h) = \frac{h M_3}{3} - \frac{\eps M_0}{h^2} = 0 \quad \Longrightarrow \quad h^{*3} = \frac{3 \eps M_0}{M_3}, \quad h^*_0 = \left( \frac{3 \eps M_0}{M_3} \right)^{1/3}

である。:math:`h^*` では :math:`\eps M_0 = h^{*3} M_3 / 3` なので、

.. math::

   E_0(h^*_0) = \frac{h^{*2} M_3}{6} + \frac{h^{*2} M_3}{3} = \frac{h^{*2} M_3}{2} = \frac{1}{2} M_3^{1/3} (3 \eps M_0)^{2/3}

となる。:math:`f(x) = e^x`、:math:`x = 0` では :math:`M_0 = M_3 = 1` なので、:math:`h^*_0 = (3 \eps)^{1/3} = (6.66 \times 10^{-16})^{1/3} \approx 8.7 \times 10^{-6}`、最小の誤差は :math:`\tfrac{1}{2} (3\eps)^{2/3} \approx 3.8 \times 10^{-11}` である。

.. _ans-ch10-3:

**問 10.3**\ （:ref:`問題に戻る <ex-ch10-3>`）

``abs`` に複素数 :math:`z` を渡すと、絶対値 :math:`|z|`\ （実数）が返る。:math:`z = 1 + ih` では :math:`|z| = \sqrt{1 + h^2}` なので、``abs(z) * z`` の虚部は :math:`h\sqrt{1 + h^2}` であり、:math:`h` で割ると約 1 になる。正しい値は :math:`f'(1) = 2|1| = 2` なので、値が半分になってしまう。原因は、複素数の絶対値 :math:`|z|` が解析的な関数ではないことにある。複素ステップ微分が前提とする「実数の :math:`|x|` を複素数に自然に拡張した解析的な関数」は、:math:`x > 0` の近くでは :math:`x` そのもの、:math:`x < 0` の近くでは :math:`-x` である。そこで、実部の符号で場合分けして書き直す。

.. code-block:: python
   :linenos:

   def f(x):
       """|x| x を、複素ステップ微分で使えるように書いたもの."""
       s = x if x.real >= 0 else -x  # 複素数の絶対値ではなく、実部の符号で |x| を表す
       return s * x

この関数では :math:`f(1 + ih) = (1 + ih)^2 = 1 - h^2 + 2ih` となり、虚部を :math:`h` で割ると正しく 2 が得られる。NumPy の ``np.abs`` も同じ問題を持つ。一般に、複素ステップ微分を使うコードでは、``abs``・``np.abs``・複素共役・``max``/``min``・大小比較を見直す必要がある。

.. _ans-ch10-4:

**問 10.4**\ （:ref:`問題に戻る <ex-ch10-4>`）

ニュートン法 :math:`x_{k+1} = x_k - f(x_k)/f'(x_k)` の :math:`f(x_k)` と :math:`f'(x_k)` を、双対数 :math:`x_k + \varepsilon` を関数に 1 回入れるだけで同時に求める。双対数のクラスは本文の ``dual_number.py`` から必要な演算だけを取り出した。

.. literalinclude:: ../examples/exercises/ex10_4_dual_newton.py
   :language: python
   :pyobject: newton_ad
   :linenos:
   :caption: ex10_4_dual_newton.py（自動微分を使うニュートン法）

:download:`ex10_4_dual_newton.py をダウンロード <../examples/exercises/ex10_4_dual_newton.py>`

.. literalinclude:: _generated/outputs/ex10_4_dual_newton.txt
   :language: text

:math:`|f(x_k)|` は :math:`1.9 \times 10^{-2} \to 4.4 \times 10^{-4} \to 2.6 \times 10^{-7} \to 8.8 \times 10^{-14}` と、1 回ごとに指数がほぼ 2 倍になっており、2 次収束している（3 章の収束次数の定義）。自動微分の導関数は丸め誤差の範囲で厳密なので、手で微分した導関数を使う場合と同じ収束が得られる。差分で導関数を近似すると、導関数の誤差（中心差分で :math:`10^{-10}` 程度）のために、収束の最終段階で 2 次収束が崩れることがある。

.. _ans-ch10-5:

**問 10.5**\ （:ref:`問題に戻る <ex-ch10-5>`）

ノイズの寄与の標準偏差は :math:`\sigma/(\sqrt{2}h)`、打ち切り誤差は :math:`h^2 f'''/6` である。区間全体の二乗平均平方根で考えると、:math:`f''' = -\cos x` の二乗平均平方根は :math:`M_3 = 1/\sqrt{2}` である。2 つの誤差は互いに独立なので、全体の誤差は 2 乗和の平方根

.. math::

   E(h) = \sqrt{ \left( \frac{h^2 M_3}{6} \right)^2 + \left( \frac{\sigma}{\sqrt{2} h} \right)^2 }

で見積もれる。:math:`E^2` を :math:`h` で微分して 0 とおくと :math:`h^6 = 9\sigma^2/M_3^2`、すなわち :math:`h^* = (3\sigma/M_3)^{1/3}` を得る。:math:`\sigma = 0.01`、:math:`M_3 = 1/\sqrt{2}` では :math:`h^* \approx 0.349` である。

.. literalinclude:: ../examples/exercises/ex10_5_noisy_step.py
   :language: python
   :pyobject: main
   :linenos:
   :caption: ex10_5_noisy_step.py（ノイズを含むデータの最適な間隔）

:download:`ex10_5_noisy_step.py をダウンロード <../examples/exercises/ex10_5_noisy_step.py>`

.. literalinclude:: _generated/outputs/ex10_5_noisy_step.txt
   :language: text

実験で誤差が最小になった :math:`h = 0.371` は理論値 0.349 に近く、最小の誤差 0.0240 も見積もり 0.0248 とよく一致する。:math:`h` が小さい側では誤差が :math:`1/h` に比例して増え（:math:`h` を 1/5 にすると誤差は約 5 倍）、丸め誤差の V 字と同じ構造になっていることも分かる。ただし誤差の曲線は最小値の近くで平らなので、:math:`h` を 0.25〜0.5 のどこに選んでも誤差はほとんど変わらない。
