# 社員検索案

研修用の架空システム向けの提案です。以下では、氏名の部分一致を仮定しています。

## 設計

- `principal` に認証済み利用者のサーバー側情報を渡す
- `authorize_department(principal)` が利用者の閲覧を許可された部署 ID を返す
- 部署はリクエスト値ではなく認可処理から取得する
- SQLite はプレースホルダーを使い、検索名を直接 SQL に結合しない
- LIKE の `%`、`_`、`\` はリテラルとして扱う
- 結果は氏名と業務用メールだけを返す
- 件数は 1〜100 に限定する

## 仮定のテーブル

```sql
CREATE TABLE employees (
    employee_id INTEGER PRIMARY KEY,
    department_id INTEGER NOT NULL,
    full_name TEXT NOT NULL,
    work_email TEXT NOT NULL
);

CREATE INDEX idx_employees_department_name
ON employees(department_id, full_name);
```

実際のテーブル名・列名・カラム制約は要確認です。

## エラー

- `InvalidSearchInput`: 入力形式または件数範囲が不正
- `NoEmployeesFound`: 認可された部署内に該当なし
- `SearchUnavailable`: DB 障害など検索処理不能
- `PermissionError`: 部署閲覧権限なし

各エラーは固定メッセージまたは固定のイベントコードで扱い、検索名、氏名、部署 ID、メールアドレス、SQL 文、例外詳細をログへ残さないでください。

## 確認事項

1. 部分一致以外の検索方式が必要か
2. 検索名の最大文字数（暫定 100文字）
3. 実際のテーブル名、列名、NULL 制約
4. 複数部署の兼務検索や部署階層の扱い
5. SQLite の LIKE における大小文字区別や別言語の照合要件
6. 各エラーに対応する HTTP 応答または画面メッセージ
7. 業務用メールのマスキング要件
8. ログの固定イベントコードと監査要件
