付録 D サンプルコード一覧
=========================

本書のサンプルコードの一覧を示す。いずれも単独で実行でき、引数なしで実行するとグラフをウィンドウに表示し、``--save`` を付けると PNG ファイルとして保存する。動かし方は :doc:`01_introduction` の「サンプルコードの動かし方」を参照してほしい。

動作環境
--------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 項目
     - 内容
   * - Python
     - 3.10 以降（型ヒントの書き方のため）
   * - ライブラリ
     - NumPy、SciPy、matplotlib
   * - 静的検査
     - flake8（行の長さは 120 文字まで）、mypy（``strict = True``）で違反がないことを確認している。設定ファイルは :download:`setup.cfg <../examples/setup.cfg>`

一覧
----

.. list-table::
   :header-rows: 1
   :widths: 25 45 15 15

   * - ファイル
     - 内容
     - 関連する章
     - 実行時間の目安
   * - :download:`projectile.py <../examples/projectile.py>`
     - 空気抵抗の有無による放物運動の比較
     - :doc:`05_classical_mechanics`
     - 数秒
   * - :download:`orbit.py <../examples/orbit.py>`
     - 万有引力による惑星の軌道と、エネルギー・角運動量の保存の確認
     - :doc:`05_classical_mechanics`
     - 数秒
   * - :download:`double_pendulum.py <../examples/double_pendulum.py>`
     - 二重振り子と初期値鋭敏性（カオス）
     - :doc:`05_classical_mechanics`、:doc:`19_interdisciplinary`
     - 数秒
   * - :download:`driven_oscillator.py <../examples/driven_oscillator.py>`
     - 減衰振動・強制振動と共振曲線
     - :doc:`06_oscillation_wave`
     - 数秒
   * - :download:`wave_1d.py <../examples/wave_1d.py>`
     - 1 次元波動方程式の数値解（反射と重ね合わせ）
     - :doc:`06_oscillation_wave`
     - 数秒
   * - :download:`heat_diffusion.py <../examples/heat_diffusion.py>`
     - 1 次元熱伝導方程式
     - :doc:`08_thermodynamics`
     - 数秒
   * - :download:`field_lines.py <../examples/field_lines.py>`
     - 点電荷の電場と電気力線・等電位線
     - :doc:`09_electromagnetism`
     - 数秒
   * - :download:`double_slit.py <../examples/double_slit.py>`
     - 二重スリットの干渉縞と、粒子を 1 個ずつ送ったときの到達位置
     - :doc:`10_optics`、:doc:`13_quantum_mechanics`
     - 数秒
   * - :download:`time_dilation.py <../examples/time_dilation.py>`
     - ローレンツ因子と GPS 衛星の時計の補正量
     - :doc:`11_special_relativity`、:doc:`12_general_relativity`
     - 数秒
   * - :download:`schrodinger_1d.py <../examples/schrodinger_1d.py>`
     - 井戸型ポテンシャルの束縛状態とトンネル効果
     - :doc:`13_quantum_mechanics`
     - 数秒
   * - :download:`ideal_gas.py <../examples/ideal_gas.py>`
     - 気体分子の衝突とマクスウェル–ボルツマン分布への緩和
     - :doc:`14_statistical_mechanics`
     - 数秒
   * - :download:`ising.py <../examples/ising.py>`
     - 2 次元イジング模型のモンテカルロ法と相転移
     - :doc:`14_statistical_mechanics`、:doc:`16_condensed_matter`
     - 十数秒
   * - :download:`radioactive_decay.py <../examples/radioactive_decay.py>`
     - 放射性崩壊の確率的シミュレーションと半減期
     - :doc:`17_nuclear_particle`
     - 数秒

使われている数値計算の方法
--------------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 方法
     - 使っているファイル
   * - 常微分方程式の数値解法（``solve_ivp``、適応刻みのルンゲ–クッタ法）
     - ``projectile.py``、``double_pendulum.py``、``driven_oscillator.py``
   * - 速度ベルレ法
     - ``orbit.py``
   * - 差分法（陽解法）
     - ``wave_1d.py``、``heat_diffusion.py``
   * - 差分化による固有値問題
     - ``schrodinger_1d.py``
   * - 粒子シミュレーション（衝突の判定）
     - ``ideal_gas.py``
   * - モンテカルロ法（メトロポリス法、乱数によるサンプリング）
     - ``ising.py``、``double_slit.py``、``radioactive_decay.py``
   * - 解析解の評価とベクトル演算
     - ``field_lines.py``、``time_dilation.py``

試してみるとよい変更
--------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - ファイル
     - 変更の例
   * - ``projectile.py``
     - 初速度や抗力係数を変えて、到達距離が最大になる角度がどう変わるかを調べる
   * - ``orbit.py``
     - 時間刻み ``dt`` を大きくして、エネルギーの誤差がどう変わるかを調べる。速度ベルレ法をオイラー法に置き換えて比較する
   * - ``double_pendulum.py``
     - 初期角度の差を :math:`10^{-6}` や :math:`10^{-12}` にして、運動が食い違い始める時刻がどう変わるかを調べる
   * - ``wave_1d.py``
     - ``dt`` を CFL 条件を満たさない値にして、計算が発散することを確かめる
   * - ``field_lines.py``
     - ``CHARGES`` を書き換えて、同符号の電荷や 4 つの電荷の配置を描く
   * - ``schrodinger_1d.py``
     - 井戸の深さと幅を変えて、束縛状態の数とエネルギーの変化を調べる
   * - ``ising.py``
     - ``SIZE`` を大きくして、臨界温度付近の振る舞いが厳密解に近づくことを確かめる
