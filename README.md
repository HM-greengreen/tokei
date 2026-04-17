# tokei

簡単な**スケジュール帖（たたき台）**を Python で用意しました。

## 使い方

```bash
python3 schedule_book.py add "週次ミーティング" --date 2026-04-20 --time 10:00 --note "Zoom"
python3 schedule_book.py add "資料提出" --date 2026-04-21
python3 schedule_book.py list
python3 schedule_book.py list --date 2026-04-20
python3 schedule_book.py done 1
python3 schedule_book.py delete 2
```

## 拡張しやすいポイント

- `Task` データクラスに項目を追加（カテゴリ、優先度、場所など）
- `ScheduleBook` クラスに検索機能や繰り返し予定ロジックを追加
- 保存先を JSON から SQLite / API に変更
- CLI から Web UI / GUI へ発展

まずは最小機能で動かして、必要に合わせて拡張できる構成です。
