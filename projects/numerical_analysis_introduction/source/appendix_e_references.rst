.. _app-e:

付録 E 参考文献
===============

本書の執筆で参考にした文献と、さらに学ぶための文献を分野ごとに挙げる。各項目の末尾の括弧内は、主に関係する章である。Web ページの内容は版によって変わるので、使っているライブラリの版の文書を確認してほしい。

数値解析全般・誤差と安定性
--------------------------

- N. J. Higham, *Accuracy and Stability of Numerical Algorithms*, 2nd ed., SIAM, 2002.（2 章・3 章・5 章）
- D. Goldberg, "What Every Computer Scientist Should Know About Floating-Point Arithmetic", *ACM Computing Surveys*, 23(1), 5–48, 1991.（2 章）
- IEEE, *IEEE Standard for Floating-Point Arithmetic* (IEEE Std 754-2019), 2019.（2 章）
- W. L. Oberkampf, C. J. Roy, *Verification and Validation in Scientific Computing*, Cambridge University Press, 2010.（16 章）

数値線形代数
------------

- G. H. Golub, C. F. Van Loan, *Matrix Computations*, 4th ed., Johns Hopkins University Press, 2013.（5 章・6 章・7 章・9 章）
- L. N. Trefethen, D. Bau III, *Numerical Linear Algebra*, SIAM, 1997.（3 章・5 章・7 章・9 章）
- Y. Saad, *Iterative Methods for Sparse Linear Systems*, 2nd ed., SIAM, 2003.（6 章）
- J. R. Shewchuk, *An Introduction to the Conjugate Gradient Method Without the Agonizing Pain*, Carnegie Mellon University, 1994. https://www.cs.cmu.edu/~quake-papers/painless-conjugate-gradient.pdf （6 章）
- W. L. Briggs, V. E. Henson, S. F. McCormick, *A Multigrid Tutorial*, 2nd ed., SIAM, 2000.（16 章）
- B. N. Parlett, *The Symmetric Eigenvalue Problem*, SIAM (Classics in Applied Mathematics), 1998.（7 章）
- J. H. Wilkinson, *Rounding Errors in Algebraic Processes*, Prentice-Hall, 1963.（4 章）
- Å. Björck, *Numerical Methods for Least Squares Problems*, SIAM, 1996.（9 章）
- P. C. Hansen, *Rank-Deficient and Discrete Ill-Posed Problems*, SIAM, 1998.（9 章）

非線形方程式・最適化
--------------------

- R. P. Brent, *Algorithms for Minimization without Derivatives*, Prentice-Hall, 1973（Dover 版 2002）.（4 章）
- J. Nocedal, S. J. Wright, *Numerical Optimization*, 2nd ed., Springer, 2006.（9 章・15 章）

補間・近似
----------

- L. N. Trefethen, *Approximation Theory and Approximation Practice*, SIAM, 2013（Extended Edition 2019）.（8 章・9 章）
- J.-P. Berrut, L. N. Trefethen, "Barycentric Lagrange Interpolation", *SIAM Review*, 46(3), 501–517, 2004.（8 章）
- N. J. Higham, "The numerical stability of barycentric Lagrange interpolation", *IMA Journal of Numerical Analysis*, 24(4), 547–556, 2004.（8 章）
- C. de Boor, *A Practical Guide to Splines*, Revised ed., Springer, 2001.（8 章）
- C. A. Hall, W. W. Meyer, "Optimal error bounds for cubic spline interpolation", *Journal of Approximation Theory*, 16(2), 105–122, 1976.（8 章）
- F. N. Fritsch, R. E. Carlson, "Monotone Piecewise Cubic Interpolation", *SIAM Journal on Numerical Analysis*, 17(2), 238–246, 1980.（8 章）
- L. N. Trefethen, *Spectral Methods in MATLAB*, SIAM, 2000.（16 章）

数値微分・数値積分
------------------

- B. Fornberg, "Generation of Finite Difference Formulas on Arbitrarily Spaced Grids", *Mathematics of Computation*, 51(184), 699–706, 1988.（10 章）
- W. Squire, G. Trapp, "Using Complex Variables to Estimate Derivatives of Real Functions", *SIAM Review*, 40(1), 110–112, 1998.（10 章）
- J. R. R. A. Martins, P. Sturdza, J. J. Alonso, "The Complex-Step Derivative Approximation", *ACM Transactions on Mathematical Software*, 29(3), 245–262, 2003.（10 章）
- A. Griewank, A. Walther, *Evaluating Derivatives: Principles and Techniques of Algorithmic Differentiation*, 2nd ed., SIAM, 2008.（10 章）
- A. Savitzky, M. J. E. Golay, "Smoothing and Differentiation of Data by Simplified Least Squares Procedures", *Analytical Chemistry*, 36(8), 1627–1639, 1964.（10 章）
- P. J. Davis, P. Rabinowitz, *Methods of Numerical Integration*, 2nd ed., Academic Press, 1984.（11 章）
- H. Takahasi, M. Mori, "Double Exponential Formulas for Numerical Integration", *Publications of the Research Institute for Mathematical Sciences*, 9(3), 721–741, 1974.（11 章）
- L. N. Trefethen, J. A. C. Weideman, "The Exponentially Convergent Trapezoidal Rule", *SIAM Review*, 56(3), 385–458, 2014.（11 章）
- G. H. Golub, J. H. Welsch, "Calculation of Gauss Quadrature Rules", *Mathematics of Computation*, 23(106), 221–230, 1969.（11 章）
- R. Piessens, E. de Doncker-Kapenga, C. W. Überhuber, D. K. Kahaner, *QUADPACK: A Subroutine Package for Automatic Integration*, Springer, 1983.（11 章）

微分方程式
----------

- E. Hairer, S. P. Nørsett, G. Wanner, *Solving Ordinary Differential Equations I: Nonstiff Problems*, 2nd ed., Springer, 1993.（1 章・12 章・16 章）
- E. Hairer, G. Wanner, *Solving Ordinary Differential Equations II: Stiff and Differential-Algebraic Problems*, 2nd ed., Springer, 1996.（12 章・16 章）
- E. Hairer, C. Lubich, G. Wanner, *Geometric Numerical Integration*, 2nd ed., Springer, 2006.（12 章・16 章）
- P. Bogacki, L. F. Shampine, "A 3(2) pair of Runge–Kutta formulas", *Applied Mathematics Letters*, 2(4), 321–325, 1989.（12 章）
- J. R. Dormand, P. J. Prince, "A family of embedded Runge–Kutta formulae", *Journal of Computational and Applied Mathematics*, 6(1), 19–26, 1980.（12 章）
- U. M. Ascher, R. M. M. Mattheij, R. D. Russell, *Numerical Solution of Boundary Value Problems for Ordinary Differential Equations*, SIAM, 1995.（13 章）
- J. Kierzenka, L. F. Shampine, "A BVP solver based on residual control and the MATLAB PSE", *ACM Transactions on Mathematical Software*, 27(3), 299–316, 2001.（13 章）
- R. J. LeVeque, *Finite Difference Methods for Ordinary and Partial Differential Equations*, SIAM, 2007.（13 章・14 章・16 章）
- R. J. LeVeque, *Finite Volume Methods for Hyperbolic Problems*, Cambridge University Press, 2002.（14 章・16 章）
- J. C. Strikwerda, *Finite Difference Schemes and Partial Differential Equations*, 2nd ed., SIAM, 2004.（14 章）
- C. Johnson, *Numerical Solution of Partial Differential Equations by the Finite Element Method*, Cambridge University Press, 1987（Dover 版 2009）.（14 章）

モンテカルロ法
--------------

- A. B. Owen, *Monte Carlo theory, methods and examples*, 2013. https://artowen.su.domains/mc/ （15 章・16 章）

ライブラリの文書
----------------

- Python: `math <https://docs.python.org/3/library/math.html>`_\ （2 章）、`venv <https://docs.python.org/3/library/venv.html>`_\ （1 章）、`The Python Profilers <https://docs.python.org/3/library/profile.html>`_・`timeit <https://docs.python.org/3/library/timeit.html>`_\ （16 章）、`What's New In Python 3.12 <https://docs.python.org/3/whatsnew/3.12.html>`_\ （2 章、``sum()`` の補償付き総和）
- NumPy: `Linear algebra (numpy.linalg) <https://numpy.org/doc/stable/reference/routines.linalg.html>`_\ （5 章・7 章・9 章）、`numpy.finfo <https://numpy.org/doc/stable/reference/generated/numpy.finfo.html>`_\ （2 章）、`numpy.sum <https://numpy.org/doc/stable/reference/generated/numpy.sum.html>`_\ （2 章）、`numpy.roots <https://numpy.org/doc/stable/reference/generated/numpy.roots.html>`_\ （4 章）、`numpy.gradient <https://numpy.org/doc/stable/reference/generated/numpy.gradient.html>`_\ （10 章）、`numpy.polynomial.legendre.leggauss <https://numpy.org/doc/stable/reference/generated/numpy.polynomial.legendre.leggauss.html>`_\ （11 章）、`Random sampling (numpy.random) <https://numpy.org/doc/stable/reference/random/index.html>`_\ （15 章）
- SciPy: `scipy.optimize <https://docs.scipy.org/doc/scipy/reference/optimize.html>`_\ （4 章・9 章・15 章）、`scipy.linalg <https://docs.scipy.org/doc/scipy/reference/linalg.html>`_\ （5 章・7 章・13 章）、`scipy.sparse <https://docs.scipy.org/doc/scipy/reference/sparse.html>`_・`scipy.sparse.linalg <https://docs.scipy.org/doc/scipy/reference/sparse.linalg.html>`_\ （6 章・7 章・14 章・16 章）、`scipy.interpolate <https://docs.scipy.org/doc/scipy/reference/interpolate.html>`_\ （8 章）、`scipy.differentiate <https://docs.scipy.org/doc/scipy/reference/differentiate.html>`_\ （10 章）、`scipy.integrate <https://docs.scipy.org/doc/scipy/reference/integrate.html>`_\ （11 章・12 章・13 章・14 章）、`scipy.stats.qmc <https://docs.scipy.org/doc/scipy/reference/stats.qmc.html>`_\ （15 章）、`scipy.special.ellipk <https://docs.scipy.org/doc/scipy/reference/generated/scipy.special.ellipk.html>`_\ （16 章）
