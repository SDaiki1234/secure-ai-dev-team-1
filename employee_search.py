import sqlite3
from collections.abc import Callable
from typing import Any


MAX_SEARCH_NAME_LENGTH = 100


class InvalidSearchInput(ValueError):
    """検索条件が不正。"""


class SearchUnavailable(RuntimeError):
    """検索処理またはデータベースを利用できない。"""


def _escape_like_literal(value: str) -> str:
    """LIKE の % と _ をワイルドカードではなく文字として扱う。"""
    return (
        value.replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )


def search_employees(
    conn: sqlite3.Connection,
    *,
    principal: Any,
    search_name: str,
    limit: int,
    authorize_department: Callable[[Any], int],
) -> list[dict[str, str]]:
    """
    認証済み利用者の閲覧を許可された部署内だけを検索する。

    部署はリクエスト値ではなく、認可処理へ principal を渡して取得する。
    認可拒否は PermissionError として呼び出し元へ伝える。
    """
    if not isinstance(search_name, str):
        raise InvalidSearchInput("検索名が不正です。")

    search_name = search_name.strip()
    if not search_name:
        raise InvalidSearchInput("検索名が不正です。")
    if len(search_name) > MAX_SEARCH_NAME_LENGTH:
        raise InvalidSearchInput("検索名が不正です。")
    if "\x00" in search_name:
        raise InvalidSearchInput("検索名が不正です。")

    # bool は int のサブクラスなので、type() で厳密に確認する。
    if type(limit) is not int or not 1 <= limit <= 100:
        raise InvalidSearchInput("件数が不正です。")

    # 部署はリクエスト値ではなく、認証済み principal を基にサーバー側で決定する。
    try:
        department_id = authorize_department(principal)
    except PermissionError:
        raise
    except Exception:
        raise SearchUnavailable("検索を利用できません。") from None

    pattern = f"%{_escape_like_literal(search_name)}%"

    try:
        rows = conn.execute(
            r"""
            SELECT full_name, work_email
            FROM employees
            WHERE department_id = ?
              AND full_name LIKE ? ESCAPE '\'
            LIMIT ?
            """,
            (department_id, pattern, limit),
        ).fetchall()
    except sqlite3.Error:
        # 個人情報や SQL 詳細を例外やログへ残さない。
        raise SearchUnavailable("検索を利用できません。") from None

    # 一致しないことも正常な検索結果として扱う。
    return [
        {"name": row[0], "work_email": row[1]}
        for row in rows
    ]
