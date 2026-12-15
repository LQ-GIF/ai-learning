import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "cases.db"
SQL_PATH = BASE_DIR / "schema.sql"


def init_db() -> None:
    """读 schema.sql, 在 cases.db 里建表（重复执行不报错）"""
    conn = sqlite3.connect(DB_PATH, timeout=10)
    try:
        conn.executescript(SQL_PATH.read_text(encoding="utf-8"))
        conn.commit()
        print(f"建表完成: {DB_PATH}")
        for row in conn.execute("PRAGMA table_info(cases)"):
            print(row)
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()