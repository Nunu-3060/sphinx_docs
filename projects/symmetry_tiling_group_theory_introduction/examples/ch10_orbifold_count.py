"""第 10 章 オービフォールド記法の「値段」の合計が 2 になる記号を数え上げる.

コンウェイの方法では、壁紙群のオービフォールド記法の各記号に次の値段を付けると、
合計がちょうど 2 になる（[Conway2008]）。

* o（ハンドル）：2
* * または x：1
* * の前にある数字 n（鏡映の軸上にない n 回回転の中心）：(n - 1) / n
* * の後にある数字 n（n 本の鏡映の軸が交わる点）：(n - 1) / (2n)

この条件を満たす記号をすべて探すと、ちょうど 17 個見つかる。
"""

from fractions import Fraction
from itertools import combinations_with_replacement

# オービフォールド記法から国際記法への対応
INTERNATIONAL = {
    "o": "p1", "2222": "p2", "**": "pm", "xx": "pg", "*x": "cm", "*2222": "pmm", "22*": "pmg",
    "22x": "pgg", "2*22": "cmm", "442": "p4", "*442": "p4m", "4*2": "p4g", "333": "p3",
    "*333": "p3m1", "3*3": "p31m", "632": "p6", "*632": "p6m",
}

MAX_ORDER = 12  # 調べる回転の位数の上限（値段の条件から、実際には 6 までしか現れない）


def multisets(max_cost: Fraction, cost_of: dict[int, Fraction]) -> list[tuple[tuple[int, ...], Fraction]]:
    """位数の組（大きい順）と、その値段の合計の一覧を返す（合計が max_cost 以下のもの）."""
    result: list[tuple[tuple[int, ...], Fraction]] = [((), Fraction(0))]
    for k in range(1, 5):  # 1 個の値段は 1/4 以上なので、5 個以上は合計が 1 を超える
        for combo in combinations_with_replacement(range(MAX_ORDER, 1, -1), k):
            total = sum((cost_of[n] for n in combo), Fraction(0))
            if total <= max_cost:
                result.append((combo, total))
    return result


def enumerate_signatures() -> list[str]:
    """値段の合計がちょうど 2 になるオービフォールド記法をすべて返す."""
    gyration_cost = {n: Fraction(n - 1, n) for n in range(2, MAX_ORDER + 1)}
    corner_cost = {n: Fraction(n - 1, 2 * n) for n in range(2, MAX_ORDER + 1)}
    found: list[str] = []
    for handles in range(2):
        for stars in range(3):
            for crosses in range(3):
                base = 2 * handles + stars + crosses
                if base > 2:
                    continue
                for gyrations, g_total in multisets(Fraction(2 - base), gyration_cost):
                    # 鏡映の軸が交わる点（* の後の数字）は * が 1 個のときだけ考える
                    corner_choices = multisets(Fraction(2 - base) - g_total, corner_cost) if stars == 1 else \
                        [((), Fraction(0))]
                    for corners, c_total in corner_choices:
                        if base + g_total + c_total != 2:
                            continue
                        text = "o" * handles + "".join(map(str, gyrations))
                        text += "*" + "".join(map(str, corners)) if stars >= 1 else ""
                        text += "*" * (stars - 1) if stars >= 2 else ""
                        text += "x" * crosses
                        found.append(text)
    return found


def report() -> None:
    """見つかった記号と、対応する国際記法を表示する."""
    signatures = enumerate_signatures()
    for s in signatures:
        print(f"{s:6s} {INTERNATIONAL.get(s, '?')}")
    print(f"合計 {len(signatures)} 個")


def main() -> None:
    """数え上げの結果を表示する."""
    report()


if __name__ == "__main__":
    main()
