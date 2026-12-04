.. _appendix-a:

付録 A 線形代数と複素数の補足
=============================

本書で使う行列と複素数の事項をまとめる。平面の変換を扱うのに必要な範囲に限り、2 行 2 列の行列を中心に説明する。

.. _appendix-a-matrix:

ベクトルと行列
--------------

平面の点やベクトルを、列ベクトル :math:`\mathbf{x} = (x, y)^\top` で表す（\ :math:`\top` は転置を表し、行と列を入れ替える）。2 行 2 列の行列 :math:`A` とベクトルの積は

.. math::

   A\mathbf{x} = \begin{pmatrix} a & b \\ c & d \end{pmatrix} \begin{pmatrix} x \\ y \end{pmatrix} = \begin{pmatrix} ax + by \\ cx + dy \end{pmatrix}

である。行列 :math:`A` を掛ける写像 :math:`\mathbf{x} \mapsto A\mathbf{x}` は線形写像で、:math:`A(\mathbf{x} + \mathbf{y}) = A\mathbf{x} + A\mathbf{y}`\ 、:math:`A(k\mathbf{x}) = kA\mathbf{x}` を満たす。

2 つの行列の積 :math:`AB` は、「\ :math:`B` を掛けてから :math:`A` を掛ける」写像を表す行列で、:math:`(AB)\mathbf{x} = A(B\mathbf{x})` が成り立つ。成分で書くと

.. math::

   \begin{pmatrix} a & b \\ c & d \end{pmatrix} \begin{pmatrix} p & q \\ r & s \end{pmatrix} = \begin{pmatrix} ap + br & aq + bs \\ cp + dr & cq + ds \end{pmatrix}

である。行列の積は結合法則 :math:`(AB)C = A(BC)` を満たすが、一般に交換法則 :math:`AB = BA` は成り立たない。単位行列 :math:`I = \begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix}` は、何も動かさない写像（恒等変換）を表す。

行列 :math:`A` の第 1 列と第 2 列は、それぞれ基本ベクトル :math:`\mathbf{e}_1 = (1, 0)^\top`\ 、:math:`\mathbf{e}_2 = (0, 1)^\top` の行き先 :math:`A\mathbf{e}_1`\ 、:math:`A\mathbf{e}_2` である。線形写像の行列を求めるには、基本ベクトルの行き先を調べればよい。

.. _appendix-a-determinant:

行列式と逆行列
--------------

2 行 2 列の行列 :math:`A = \begin{pmatrix} a & b \\ c & d \end{pmatrix}` の行列式は

.. math::

   \det A = ad - bc

である。:math:`|\det A|` は、:math:`A` で写したときの面積の倍率を表し、:math:`\det A` の符号は向き（時計回り・反時計回り）を保つか反転するかを表す。:math:`\det A > 0` なら向きを保ち、:math:`\det A < 0` なら向きを反転する。行列式は積を保ち、:math:`\det(AB) = \det A \det B` が成り立つ。

:math:`\det A \neq 0` のとき、:math:`A` は逆行列

.. math::

   A^{-1} = \frac{1}{ad - bc} \begin{pmatrix} d & -b \\ -c & a \end{pmatrix}

を持ち、:math:`AA^{-1} = A^{-1}A = I` を満たす。逆行列は逆写像を表す。

.. _appendix-a-orthogonal:

直交行列
--------

ベクトルの内積 :math:`\mathbf{x} \cdot \mathbf{y} = \mathbf{x}^\top \mathbf{y}` を保つ行列、つまり任意の :math:`\mathbf{x}`\ 、:math:`\mathbf{y}` について :math:`(A\mathbf{x}) \cdot (A\mathbf{y}) = \mathbf{x} \cdot \mathbf{y}` を満たす行列を直交行列という。条件は

.. math::

   A^\top A = I

と同じである。直交行列はベクトルの長さと角度を保つので、原点を動かさない等長変換を表す。:math:`\det(A^\top A) = (\det A)^2 = 1` より、直交行列の行列式は :math:`+1` か :math:`-1` である。

2 行 2 列の直交行列を求めてみよう。第 1 列 :math:`A\mathbf{e}_1` は長さ 1 のベクトルなので、:math:`(\cos\theta, \sin\theta)^\top` と書ける。第 2 列 :math:`A\mathbf{e}_2` は長さ 1 で第 1 列に直交するので、:math:`(-\sin\theta, \cos\theta)^\top` か :math:`(\sin\theta, -\cos\theta)^\top` のどちらかである。したがって、2 行 2 列の直交行列は

.. math::

   A_{\theta} = \begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix} \quad (\det = 1), \qquad
   \begin{pmatrix} \cos\theta & \sin\theta \\ \sin\theta & -\cos\theta \end{pmatrix} \quad (\det = -1)

のどちらかの形をしている。前者は角度 :math:`\theta` の回転、後者は :math:`x` 軸と角度 :math:`\theta/2` をなす直線に関する鏡映を表す（次の 2 つの節）。

.. _appendix-a-rotation:

回転の行列
----------

原点のまわりの角度 :math:`\theta` の回転で、:math:`\mathbf{e}_1 = (1, 0)^\top` は :math:`(\cos\theta, \sin\theta)^\top` に、:math:`\mathbf{e}_2 = (0, 1)^\top` は :math:`(-\sin\theta, \cos\theta)^\top` に移る。これらを列に並べると、回転の行列

.. math::

   A_{\theta} = \begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix}

が得られる。三角関数の加法定理から :math:`A_{\alpha} A_{\beta} = A_{\alpha + \beta}` が成り立ち、回転を続けて施すと角度が足される。:math:`A_{\theta}^{-1} = A_{-\theta} = A_{\theta}^\top` である。

.. _appendix-a-reflection:

鏡映の行列
----------

原点を通り、単位ベクトル :math:`\mathbf{u} = (\cos\varphi, \sin\varphi)^\top` の向きの直線 :math:`\ell` に関する鏡映を考える。点 :math:`\mathbf{x}` の :math:`\ell` への正射影は :math:`(\mathbf{u} \cdot \mathbf{x})\mathbf{u}` なので、鏡映の像は、:math:`\mathbf{x}` を正射影の点に関して反対側へ移した点

.. math::

   M_{\ell}(\mathbf{x}) = 2(\mathbf{u} \cdot \mathbf{x})\mathbf{u} - \mathbf{x} = (2\mathbf{u}\mathbf{u}^\top - I)\mathbf{x}

である。倍角の公式 :math:`2\cos^2\varphi - 1 = \cos 2\varphi`\ 、:math:`2\sin\varphi\cos\varphi = \sin 2\varphi` を使うと、

.. math::

   B_{\varphi} = 2\mathbf{u}\mathbf{u}^\top - I = \begin{pmatrix} \cos 2\varphi & \sin 2\varphi \\ \sin 2\varphi & -\cos 2\varphi \end{pmatrix}

となる。:math:`B_{\varphi}^2 = I` （鏡映を 2 回施すと元に戻る）、:math:`\det B_{\varphi} = -1` である。また、:math:`x` 軸に関する鏡映を :math:`J = B_0 = \begin{pmatrix} 1 & 0 \\ 0 & -1 \end{pmatrix}` とすると、:math:`B_{\varphi} = A_{2\varphi} J` と書ける。

.. _appendix-a-homogeneous:

同次座標
--------

平面の等長変換は :math:`f(\mathbf{x}) = A\mathbf{x} + \mathbf{b}` （\ :math:`A` は直交行列）の形をしている（\ :ref:`第 2 章 <ch02>`\ ）。点 :math:`\mathbf{x}` を 3 成分のベクトル :math:`(\mathbf{x}, 1)^\top` で表す\ :term:`同次座標`\ を使うと、この変換は 3 行 3 列の行列

.. math::

   F = \begin{pmatrix} A & \mathbf{b} \\ \mathbf{0}^\top & 1 \end{pmatrix}

を掛ける操作になる。2 つの変換 :math:`f(\mathbf{x}) = A\mathbf{x} + \mathbf{b}`\ 、:math:`g(\mathbf{x}) = C\mathbf{x} + \mathbf{d}` の合成は

.. math::

   g(f(\mathbf{x})) = C(A\mathbf{x} + \mathbf{b}) + \mathbf{d} = CA\mathbf{x} + (C\mathbf{b} + \mathbf{d})

であり、これは行列の積

.. math::

   \begin{pmatrix} C & \mathbf{d} \\ \mathbf{0}^\top & 1 \end{pmatrix} \begin{pmatrix} A & \mathbf{b} \\ \mathbf{0}^\top & 1 \end{pmatrix} = \begin{pmatrix} CA & C\mathbf{b} + \mathbf{d} \\ \mathbf{0}^\top & 1 \end{pmatrix}

に一致する。逆変換は :math:`f^{-1}(\mathbf{y}) = A^{-1}(\mathbf{y} - \mathbf{b})` で、行列では

.. math::

   F^{-1} = \begin{pmatrix} A^{-1} & -A^{-1}\mathbf{b} \\ \mathbf{0}^\top & 1 \end{pmatrix}

となる。中心 :math:`\mathbf{c}` のまわりの回転は、「\ :math:`\mathbf{c}` を原点へ移す平行移動 → 原点のまわりの回転 → 元へ戻す平行移動」の合成 :math:`T_{\mathbf{c}} R_{\theta} T_{-\mathbf{c}}` として計算できる。

.. _appendix-a-complex:

複素数
------

複素数 :math:`z = x + iy` （\ :math:`i^2 = -1`\ ）を、平面の点 :math:`(x, y)` と同一視する。このとき、横軸を実軸、縦軸を虚軸と呼ぶ。:math:`z` の絶対値は :math:`|z| = \sqrt{x^2 + y^2}`\ 、複素共役は :math:`\bar{z} = x - iy` である。:math:`z\bar{z} = |z|^2` が成り立つ。

原点からの距離 :math:`r = |z|` と、実軸の正の向きからの角度（偏角）\ :math:`\theta = \arg z` を使うと、

.. math::

   z = r(\cos\theta + i\sin\theta) = re^{i\theta}

と書ける（極形式）。ここで、オイラーの公式 :math:`e^{i\theta} = \cos\theta + i\sin\theta` を使った。極形式で表した 2 つの複素数の積は

.. math::

   r_1 e^{i\theta_1} \cdot r_2 e^{i\theta_2} = r_1 r_2 e^{i(\theta_1 + \theta_2)}

で、絶対値は掛け算され、偏角は足される。したがって、:math:`e^{i\theta}` を掛ける操作は原点のまわりの角度 :math:`\theta` の回転であり、:math:`x + iy` に :math:`\cos\theta + i\sin\theta` を掛けて実部と虚部を比べると、回転の行列 :math:`A_{\theta}` と同じ式が得られる。複素共役をとる操作は、実軸に関する鏡映である。

方程式 :math:`z^n = 1` の解 :math:`z = e^{2\pi i k/n}` （\ :math:`k = 0, 1, \dots, n - 1`\ ）を 1 の :math:`n` 乗根という。1 の :math:`n` 乗根は単位円上に正 :math:`n` 角形の頂点として並び、掛け算について巡回群（\ :math:`C_n` と同型）をなす。:math:`\omega = e^{2\pi i/n}` を掛ける操作は、:math:`360^\circ/n` の回転である。
