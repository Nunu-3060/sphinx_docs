"""ToDo の一覧と進み具合を表示するアプリケーションである。

ワークスペースのルートのプロジェクトであり、同じワークスペースのメンバーである todo-core を利用する。

実行方法（ワークスペースのルートで実行する）::

    uv run todo-app
"""

from todo_core import Task, parse_tasks

SAMPLE_TEXT = """\
[x] uv をインストールする
[x] uv init でプロジェクトを作る
[ ] ワークスペースを試す
[ ] Docker イメージを作る
"""


def summarize(tasks: list[Task]) -> str:
    """完了した数と全体の数を「2/4 完了」の形式で返す。"""
    done = sum(1 for task in tasks if task.done)
    return f"{done}/{len(tasks)} 完了"


def main() -> None:
    """サンプルの ToDo を読み込み、一覧と進み具合を表示する。"""
    tasks = parse_tasks(SAMPLE_TEXT)
    for task in tasks:
        print(task)
    print(summarize(tasks))
