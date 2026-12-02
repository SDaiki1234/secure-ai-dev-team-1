import sqlite3


SCHEMA = """
CREATE TABLE IF NOT EXISTS employees (
    employee_id INTEGER PRIMARY KEY,
    department_id INTEGER NOT NULL,
    full_name TEXT NOT NULL,
    work_email TEXT NOT NULL
);
"""


def create_database(conn: sqlite3.Connection) -> None:
    """研修用の仮スキーマだけを作成する。"""
    conn.executescript(SCHEMA)
