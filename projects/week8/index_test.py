import sqlite3, time, random, os
from pathlib import Path

DB = "bench.db"
N = 20000

def build_db(with_index=False):
    if os.path.exists(DB):
        os.remove(DB)
    conn = sqlite3.connect(DB)
    conn.execute ("""
        CREATE TABLE cases(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, location TEXT, case_type TEXT, area INTEGER
        )
    """)
    if with_index:
        conn.execute("CREATE INDEX idx_name ON cases(name)")
        conn.execute("CREATE INDEX idx_location ON cases(location)")
    cities = ["杭州", "上海", "南京", "苏州", "宁波"]
    types = ["商业", "文化", "住宅", "教育", "办公"]
    rows = [(f"案例{i}", random.choice(cities), random.choice(types), random.randint(50, 3000)) for i in range(N)]
    conn.executemany("INSERT INTO cases (name, location, case_type, area) VALUES (?, ?, ?, ?)", rows)
    conn.commit()
    return conn

def plan(conn, sql, params=()):
    """看数据库打算怎么执行这条 SQL"""
    return conn.execute("EXPLAIN QUERY PLAN " + sql, params).fetchall()[0][-1]

def bench(conn, sql, params=(), times=20):
    """跑 20 次取平均，单位毫秒"""
    start = time.perf_counter()
    for _ in range(times):
        conn.execute(sql, params).fetchall()
    return (time.perf_counter() - start) / times * 1000

SQL_NAME = "SELECT * FROM cases WHERE name = ?"
SQL_CITY = "SELECT * FROM cases WHERE location = ?"
SQL_COUNT = "SELECT COUNT(*) FROM cases WHERE location = ?"

if __name__ == "__main__":
    for with_index in (False, True):
        conn = build_db(with_index)
        print("=" * 46)
        print("【有索引】" if with_index else "【无索引】")
        print("精确找一条 计划:", plan(conn, SQL_NAME, ("案例19999",)),
              "耗时: %.3f ms" % bench(conn, SQL_NAME, ("案例19999",)))
        print("按城市找   计划:", plan(conn, SQL_CITY, ("杭州",)),
              "耗时: %.3f ms" % bench(conn, SQL_CITY, ("杭州",)))
        print("按城市计数 计划:", plan(conn, SQL_COUNT, ("杭州",)),
              "耗时: %.3f ms" % bench(conn, SQL_COUNT, ("杭州",)))
        conn.close()

    # ===== 数据迁移：加省份列，再把已有数据回填 =====
    print("=" * 46)
    conn = build_db(True)

    conn.execute("ALTER TABLE cases ADD COLUMN province TEXT")
    print("加列后表结构:", [d[1] for d in conn.execute("PRAGMA table_info(cases)")])

    conn.execute("UPDATE cases SET province = '浙江' WHERE location = '杭州'")
    print("回填后杭州前 3 条:",
      conn.execute("SELECT id, location, province FROM cases WHERE location = '杭州' LIMIT 3").fetchall())

    print("索引清单:", [(r[1]) for r in conn.execute("PRAGMA index_list(cases)")])
    conn.close()

    # ② 真实库建索引：cases.db（放循环外面，只跑一次）
    print("=" * 46)
    CASES_PATH = Path(__file__).resolve().parent / "cases.db"
    if not CASES_PATH.exists():
        print(f"跳过：{CASES_PATH.name} 不存在，先运行 init_db.py 建库")
    else:
        conn = sqlite3.connect(CASES_PATH)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_cases_name ON cases(name)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_cases_location ON cases(location)")
        conn.commit()
        print("cases.db 索引:", [r[1] for r in conn.execute("PRAGMA index_list(cases)")])
        conn.close()