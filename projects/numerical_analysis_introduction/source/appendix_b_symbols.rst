.. _app-b:

付録 B 記号表
=============

本書で使う主な記号を分野ごとにまとめる。「主な章」は、その記号を定義した章または主に使う章である。同じ文字を章によって別の意味に使っている場合は、最後の「注意が必要な記号」にまとめた。

全体の約束
----------

.. list-table::
   :header-rows: 1
   :widths: 30 50 20

   * - 記号
     - 意味
     - 主な章
   * - :math:`\bm{x}`
     - ベクトル（太字の小文字、列ベクトル）
     - 1 章
   * - :math:`A`
     - 行列（大文字）
     - 1 章
   * - :math:`A^\top`, :math:`A^{\mathrm{T}}`
     - 転置
     - 1 章
   * - :math:`x^*`
     - 方程式の真の解
     - 1 章・4 章
   * - :math:`\hat{x}`
     - 近似値・計算値
     - 2 章
   * - :math:`h`
     - 刻み幅（空間の格子幅にも使う）
     - 1 章・10 章・12 章
   * - :math:`\Delta t`
     - 時間刻み
     - 1 章・14 章
   * - :math:`\Delta x`
     - 空間の格子幅（1 次元の偏微分方程式）
     - 14 章
   * - :math:`O(h^p)`, :math:`O(n^q)`
     - オーダー記法（誤差の次数と計算量の 2 つの意味で使う）
     - 2 章
   * - :math:`\mathrm{rtol}`, :math:`\mathrm{atol}`
     - 相対許容誤差・絶対許容誤差
     - 2 章・12 章

誤差と条件数
------------

.. list-table::
   :header-rows: 1
   :widths: 30 50 20

   * - 記号
     - 意味
     - 主な章
   * - :math:`\eps`
     - 計算機イプシロン（倍精度では :math:`2^{-52}`）
     - 2 章
   * - :math:`u`
     - 単位丸め誤差（:math:`\eps/2`）
     - 2 章
   * - :math:`\mathrm{fl}(x)`
     - :math:`x` を浮動小数点数に丸めた値、または浮動小数点演算で計算した値
     - 2 章
   * - :math:`p`
     - 仮数の桁数（2 章）、誤差の次数・収束次数（3 章以降）
     - 2 章・3 章
   * - :math:`\kappa_f(x)`
     - 関数 :math:`f` の点 :math:`x` での相対条件数
     - 3 章
   * - :math:`\cond(A) = \|A\|\,\|A^{-1}\|`, :math:`\kappa(A)`
     - 行列の条件数（:math:`\kappa_2`, :math:`\kappa_\infty` は使うノルムを明示する）
     - 3 章・5 章
   * - :math:`e_k`
     - 反復法の第 :math:`k` 反復の誤差 :math:`x_k - x^*`
     - 3 章・4 章
   * - :math:`C`
     - 収束の誤差定数（:math:`e_{k+1} \approx C e_k^p`）
     - 3 章
   * - :math:`\eta`
     - 連立一次方程式の後退誤差
     - 3 章
   * - :math:`\bm{r} = \bm{b} - A\hat{\bm{x}}`
     - 残差
     - 3 章・5 章・6 章
   * - :math:`E(h)`, :math:`Q(h)`
     - 刻み幅 :math:`h` での誤差・近似値
     - 3 章
   * - :math:`p_{\mathrm{obs}}`
     - 数値実験から推定した（観測された）収束次数
     - 16 章

線形代数
--------

.. list-table::
   :header-rows: 1
   :widths: 30 50 20

   * - 記号
     - 意味
     - 主な章
   * - :math:`\|\bm{x}\|_1`, :math:`\|\bm{x}\|_2`, :math:`\|\bm{x}\|_\infty`
     - ベクトルの 1 ノルム・2 ノルム・最大値ノルム（添字なしは 2 ノルム）
     - 付録 A・5 章
   * - :math:`\|A\|_1`, :math:`\|A\|_2`, :math:`\|A\|_\infty`, :math:`\|A\|_F`
     - 行列の誘導ノルム・フロベニウスノルム
     - 付録 A・5 章
   * - :math:`P`, :math:`L`, :math:`U`
     - 置換行列・単位下三角行列・上三角行列（:math:`PA = LU`）
     - 5 章
   * - :math:`l_{ik}`
     - ガウスの消去法の乗数
     - 5 章
   * - :math:`a_i`, :math:`b_i`, :math:`c_i`, :math:`d_i`
     - 三重対角の方程式の下副対角・対角・上副対角・右辺（トーマス法）
     - 5 章
   * - :math:`\sigma_k`, :math:`\sigma_{\max}`, :math:`\sigma_{\min}`
     - 特異値（:math:`\sigma_1 \ge \sigma_2 \ge \cdots`）
     - 5 章・9 章
   * - :math:`A = D + L + U`
     - 対角部分・狭義下三角部分・狭義上三角部分への分割（5 章の LU 分解の :math:`L`, :math:`U` とは別物）
     - 6 章
   * - :math:`G`
     - 反復法の反復行列
     - 6 章
   * - :math:`\rho(G)`
     - 行列のスペクトル半径
     - 付録 A・6 章
   * - :math:`\|\bm{e}\|_A`
     - :math:`A` ノルム :math:`\sqrt{\bm{e}^\top A\bm{e}}`
     - 6 章
   * - :math:`\mathcal{K}_k(A, \bm{r}_0)`
     - クリロフ部分空間
     - 6 章
   * - :math:`M`
     - 前処理行列（6 章）、質量行列（7 章）
     - 6 章・7 章
   * - :math:`\lambda_i`, :math:`\bm{v}_i`
     - 固有値と固有ベクトル
     - 付録 A・7 章
   * - :math:`\Lambda = \diag(\lambda_i)`, :math:`V`
     - 固有値を並べた対角行列・固有ベクトルを並べた行列
     - 付録 A
   * - :math:`\sigma`, :math:`\mu_k`
     - 固有値計算のシフト
     - 7 章
   * - :math:`K`
     - 剛性行列
     - 7 章
   * - :math:`U`, :math:`\Sigma`, :math:`V`
     - 特異値分解 :math:`A = U\Sigma V^{\mathrm{T}}` の因子
     - 9 章
   * - :math:`A^{+}`
     - 擬似逆行列
     - 9 章
   * - :math:`J`
     - ヤコビ行列
     - 付録 A・4 章・9 章・12 章

補間・近似・微積分
------------------

.. list-table::
   :header-rows: 1
   :widths: 30 50 20

   * - 記号
     - 意味
     - 主な章
   * - :math:`\ell_k(x)`
     - ラグランジュの基底多項式
     - 8 章
   * - :math:`w(x)`
     - 節点多項式 :math:`\prod_k (x - x_k)`
     - 8 章
   * - :math:`w_k`
     - 重心形式の重み（8 章）、求積公式の重み（11 章では :math:`w_i`）
     - 8 章・11 章
   * - :math:`f[x_0, \ldots, x_k]`
     - 差分商
     - 8 章
   * - :math:`\Lambda_n`
     - ルベーグ定数
     - 8 章
   * - :math:`M_i`
     - 3 次スプラインの節点での 2 階導関数 :math:`S''(x_i)`
     - 8 章
   * - :math:`T_k(x)`
     - :math:`k` 次のチェビシェフ多項式
     - 8 章・9 章
   * - :math:`P_k(x)`
     - :math:`k` 次のルジャンドル多項式
     - 9 章・11 章
   * - :math:`\langle f, g \rangle`
     - 重み付きの関数の内積
     - 9 章
   * - :math:`f_k`
     - 正則化のフィルター係数
     - 9 章
   * - :math:`D_+ f`, :math:`D_- f`, :math:`D_0 f`
     - 前進差分・後退差分・中心差分
     - 10 章
   * - :math:`D^2 f`
     - 2 階微分の中心差分
     - 10 章
   * - :math:`h^*`
     - 最適な刻み幅
     - 10 章
   * - :math:`T_{i,j}`, :math:`R_{i,j}`
     - リチャードソン補外の表・ロンバーグの表
     - 10 章・11 章
   * - :math:`Q_n`
     - :math:`n` 点の求積公式による近似値
     - 11 章
   * - :math:`x_i`, :math:`w_i`
     - 求積公式の節点と重み
     - 11 章
   * - :math:`T_n`, :math:`S_n`, :math:`M_n`
     - 複合台形則・複合シンプソン則・複合中点則の近似値
     - 11 章
   * - :math:`B_{2k}`
     - ベルヌーイ数
     - 11 章

微分方程式
----------

.. list-table::
   :header-rows: 1
   :widths: 30 50 20

   * - 記号
     - 意味
     - 主な章
   * - :math:`\bm{f}(t, \bm{y})`
     - 常微分方程式の右辺
     - 12 章
   * - :math:`\bm{y}_n`
     - 時刻 :math:`t_n` での近似解
     - 12 章
   * - :math:`L`
     - リプシッツ定数（16 章では角運動量にも使う）
     - 付録 A・12 章
   * - :math:`\bm{k}_i`
     - ルンゲ・クッタ法の段の傾き
     - 12 章
   * - :math:`A`, :math:`\bm{b}`, :math:`\bm{c}`
     - ブッチャー表の係数
     - 12 章
   * - :math:`z = h\lambda`
     - 試験方程式の刻み幅と固有値の積
     - 12 章
   * - :math:`R(z)`
     - 安定性関数
     - 12 章
   * - :math:`H(q, p)`
     - ハミルトニアン（全エネルギー）
     - 12 章
   * - :math:`u_i`, :math:`u_j^n`
     - 格子点での近似値（:math:`n` は時刻の添字）
     - 13 章・14 章
   * - :math:`A_h`
     - 差分法の係数行列
     - 13 章
   * - :math:`F(s)`
     - シューティング関数
     - 13 章
   * - :math:`\delta_x^2 u_j`
     - 2 階差分 :math:`u_{j+1} - 2u_j + u_{j-1}`
     - 14 章
   * - :math:`\alpha`
     - 熱拡散率
     - 14 章
   * - :math:`r = \alpha\Delta t/\Delta x^2`
     - 拡散数（16 章では無次元化した方程式で :math:`r = \Delta t/h^2`）
     - 14 章・16 章
   * - :math:`\nu = c\Delta t/\Delta x`
     - クーラン数
     - 14 章
   * - :math:`G(\theta)`
     - フォン・ノイマンの安定性解析の増幅率（:math:`\theta = k\Delta x`）
     - 14 章
   * - :math:`D_{\mathrm{num}}`
     - 数値拡散係数
     - 14 章
   * - :math:`\varphi_i`
     - 有限要素法の帽子関数
     - 14 章

モンテカルロ法・最適化・実践
----------------------------

.. list-table::
   :header-rows: 1
   :widths: 30 50 20

   * - 記号
     - 意味
     - 主な章
   * - :math:`\hat{I}_N`
     - :math:`N` 個の標本によるモンテカルロ推定値
     - 15 章
   * - :math:`\sigma`
     - 被積分関数（標本）の標準偏差
     - 15 章
   * - :math:`D_N^*`
     - 点列の（スター）食い違い量
     - 15 章
   * - :math:`D`
     - 拡散係数
     - 15 章
   * - :math:`\nabla f`, :math:`\nabla^2 f`
     - 勾配・ヘッセ行列
     - 付録 A・15 章
   * - :math:`\bm{g}_k`, :math:`H_k`, :math:`B_k`
     - 勾配、ヘッセ行列、ヘッセ行列（またはその逆行列）の近似
     - 15 章
   * - :math:`\bm{s}_k`, :math:`\bm{y}_k`
     - 準ニュートン法での位置の変化・勾配の変化
     - 15 章
   * - :math:`\alpha_k`, :math:`\bm{p}_k`
     - 歩幅・探索方向
     - 15 章
   * - :math:`K(m)`
     - 第 1 種完全楕円積分（パラメータ :math:`m`）
     - 16 章
   * - :math:`E`, :math:`L`, :math:`\bm{A}`
     - エネルギー・角運動量・ルンゲ・レンツ・ベクトル
     - 16 章
   * - :math:`e_h`
     - 格子幅 :math:`h` での誤差
     - 16 章

注意が必要な記号
----------------

同じ文字を章によって別の意味に使っている。それぞれの章の中では意味は一定である。

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 記号
     - 意味の違い
   * - :math:`\omega`
     - SOR 法の緩和係数（6 章）、固有角振動数（7 章）
   * - :math:`\rho`
     - スペクトル半径 :math:`\rho(G)`\ （6 章）、レイリー商 :math:`\rho(\bm{x})`\ （7 章）
   * - :math:`\lambda`
     - 固有値（7 章ほか）、正則化パラメータ（9 章）、ブラトゥ問題のパラメータ（13 章）
   * - :math:`H`
     - ハウスホルダー行列と上ヘッセンベルグ行列（7 章）、ハミルトニアン（12 章）、ヘッセ行列の近似 :math:`H_k`\ （15 章）
   * - :math:`\tau`
     - 黄金分割の比 :math:`(\sqrt{5} - 1)/2`\ （15 章）、無次元時間（16 章）
   * - :math:`\theta`, :math:`\vartheta`
     - 14 章ではフォン・ノイマン解析の位相を :math:`\theta`、θ 法のパラメータを :math:`\vartheta` と書く。16 章では θ 法のパラメータを :math:`\theta` と書く
   * - :math:`\varepsilon`
     - 双対数の無限小 :math:`\varepsilon`\ （:math:`\varepsilon^2 = 0`、10 章）。計算機イプシロン :math:`\eps` とは別物
   * - :math:`\bm{r}`
     - 残差 :math:`\bm{b} - A\bm{x}`\ （3・5・6 章）。9.8 節の非線形最小二乗法では「モデル − データ」と符号が逆
