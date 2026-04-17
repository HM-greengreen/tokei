#!/usr/bin/env python3
"""シンプルなスケジュール帖（たたき台）。

機能:
- 予定追加
- 予定一覧（指定日 / 全件）
- 予定完了
- 予定削除

データは同じディレクトリの `schedule_data.json` に保存されます。
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import List

DATA_FILE = Path(__file__).with_name("schedule_data.json")


@dataclass
class Task:
    id: int
    title: str
    date: str
    time: str
    note: str
    done: bool = False


class ScheduleBook:
    def __init__(self, data_file: Path = DATA_FILE) -> None:
        self.data_file = data_file
        self.tasks: List[Task] = self._load()

    def _load(self) -> List[Task]:
        if not self.data_file.exists():
            return []
        raw = json.loads(self.data_file.read_text(encoding="utf-8"))
        return [Task(**item) for item in raw]

    def _save(self) -> None:
        self.data_file.write_text(
            json.dumps([asdict(task) for task in self.tasks], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def add(self, title: str, date: str, time: str = "", note: str = "") -> Task:
        self._validate_date(date)
        if time:
            self._validate_time(time)

        next_id = max([task.id for task in self.tasks], default=0) + 1
        task = Task(id=next_id, title=title, date=date, time=time, note=note)
        self.tasks.append(task)
        self._save()
        return task

    def list(self, date: str | None = None) -> List[Task]:
        if date:
            self._validate_date(date)
            return sorted([t for t in self.tasks if t.date == date], key=lambda t: (t.time, t.id))
        return sorted(self.tasks, key=lambda t: (t.date, t.time, t.id))

    def done(self, task_id: int) -> Task:
        task = self._find(task_id)
        task.done = True
        self._save()
        return task

    def delete(self, task_id: int) -> Task:
        task = self._find(task_id)
        self.tasks = [t for t in self.tasks if t.id != task_id]
        self._save()
        return task

    def _find(self, task_id: int) -> Task:
        for task in self.tasks:
            if task.id == task_id:
                return task
        raise ValueError(f"ID {task_id} の予定は見つかりませんでした。")

    @staticmethod
    def _validate_date(date_str: str) -> None:
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError("日付は YYYY-MM-DD 形式で入力してください。") from exc

    @staticmethod
    def _validate_time(time_str: str) -> None:
        try:
            datetime.strptime(time_str, "%H:%M")
        except ValueError as exc:
            raise ValueError("時刻は HH:MM (24h) 形式で入力してください。") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="スケジュール帖（たたき台）")
    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="予定を追加")
    add_p.add_argument("title", help="予定タイトル")
    add_p.add_argument("--date", required=True, help="日付 YYYY-MM-DD")
    add_p.add_argument("--time", default="", help="時刻 HH:MM")
    add_p.add_argument("--note", default="", help="メモ")

    list_p = sub.add_parser("list", help="予定を表示")
    list_p.add_argument("--date", help="特定日 YYYY-MM-DD")

    done_p = sub.add_parser("done", help="予定を完了")
    done_p.add_argument("id", type=int, help="予定ID")

    del_p = sub.add_parser("delete", help="予定を削除")
    del_p.add_argument("id", type=int, help="予定ID")

    return parser


def print_tasks(tasks: List[Task]) -> None:
    if not tasks:
        print("予定はありません。")
        return

    for task in tasks:
        status = "✅" if task.done else "⬜"
        t = f" {task.time}" if task.time else ""
        note = f" / {task.note}" if task.note else ""
        print(f"[{status}] #{task.id} {task.date}{t} - {task.title}{note}")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    book = ScheduleBook()

    try:
        if args.command == "add":
            task = book.add(args.title, date=args.date, time=args.time, note=args.note)
            print(f"追加しました: #{task.id} {task.date} {task.title}")
        elif args.command == "list":
            print_tasks(book.list(date=args.date))
        elif args.command == "done":
            task = book.done(args.id)
            print(f"完了にしました: #{task.id} {task.title}")
        elif args.command == "delete":
            task = book.delete(args.id)
            print(f"削除しました: #{task.id} {task.title}")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
