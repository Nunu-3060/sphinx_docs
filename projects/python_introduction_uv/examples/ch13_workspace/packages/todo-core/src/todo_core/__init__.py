"""ToDo の項目を表すデータ型と、テキスト形式の読み込み処理をまとめたライブラリである。

ワークスペースのメンバー（packages/todo-core）として、アプリケーション（todo-app）から利用される。
"""

from dataclasses import dataclass

__all__ = ["Task", "parse_tasks"]


@dataclass(frozen=True)
class Task:
    """ToDo の 1 項目である。"""

    title: str
    done: bool = False

    def __str__(self) -> str:
        mark = "x" if self.done else " "
        return f"[{mark}] {self.title}"


def parse_tasks(text: str) -> list[Task]:
    """「[x] 題名」または「[ ] 題名」の形式の行を読み込み、Task のリストを返す。

    形式に合わない行と空行は無視する。

    >>> parse_tasks("[x] uv を入れる\n[ ] 本を読む")
    [Task(title='uv を入れる', done=True), Task(title='本を読む', done=False)]
    """
    tasks: list[Task] = []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("[x] "):
            tasks.append(Task(line[4:], done=True))
        elif line.startswith("[ ] "):
            tasks.append(Task(line[4:], done=False))
    return tasks
