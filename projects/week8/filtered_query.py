import sqlite3
import math
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "cases.db"

SEED = [
    ("西湖边现代咖啡馆", "杭州", "商业", 150),
    ("西溪湿地图书馆", "杭州", "文化", 800),
    ("上海外滩美术馆", "上海", "文化", 1200),
    ("南京新中式别墅", "南京", "住宅", 350),
    ("杭州未来幼儿园", "杭州", "教育", 600),
    ("上海工业风书店", "上海", "商业", 200),
    ("苏州复古餐厅", "苏州", "商业", 280),
    ("杭州极简办公楼", "杭州", "办公", 2000),
    ("杭州老厂房改造", "杭州", "商业", None),
]

def build_where(city=None, case_type=None, keyword=None):
    """把条件拼成 WHERE 片段，值全部放进 params"""
    where, params = [], []
    if city:
        where.append("location = ?")
        params.append(city)
    if case_type:
        where.append("case_type = ?")
        params.append(case_type)
    if keyword:
        where.append("name LIKE ?")
        params.append(f"%{keyword}%")
    return (" WHERE " + " AND ".join(where)) if where else "", params

def query_cases(conn, city=None, case_type=None, keyword=None, page_no=1, per_page=5):
    """按条件查案例，支持分页。所有值都走 ? 占位符。"""
    where, params = build_where(city, case_type, keyword)
    sql = "SELECT id, name, location, case_type, area FROM cases" + where
    sql += " ORDER BY id LIMIT ? OFFSET ?"
    params += [per_page, (page_no - 1) * per_page]
    return conn.execute(sql, params).fetchall()

def count_cases(conn, city=None, case_type=None, keyword=None):
    """同样的条件，只数总数 —— 用来算总页数"""
    where, params = build_where(city, case_type, keyword)
    sql = "SELECT COUNT(*) FROM cases" + where
    return conn.execute(sql, params).fetchone()[0]

def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        # 铺测试数据：先清空，保证可重复跑
        conn.execute("DELETE FROM cases")
        conn.execute("DELETE FROM sqlite_sequence WHERE name = 'cases'")
        for row in SEED:
            conn.execute(
                "INSERT INTO cases (name, location, case_type, area) VALUES (?, ?, ?, ?)",
                row,
                )
        conn.commit()

        print("【1】杭州 + 文化")
        for row in query_cases(conn, city="杭州", case_type="文化"):
            print(row)

        print("\n【2】名字里带「馆」")
        for row in query_cases(conn, keyword="馆"):
            print(row)

        print("\n【3】杭州或上海, 且是文化")
        rows =  conn.execute(
            "SELECT name FROM cases WHERE (location = ? OR location = ?) AND case_type = ?",
            ("杭州", "上海", "文化"),
            )
        for row in rows:
            print(row)

        print("\n【4】分页: 全部案例, 每页 5 条")
        total = count_cases(conn)
        pages = math.ceil(total/5)
        print(f"共 {total} 条, {pages} 页")
        for p in range(1, pages + 1):
            rows = query_cases(conn, page_no=p)
            print(f"第 {p} 页 (offset={(p - 1) * 5}): {[r[1] for r in rows]}")
        # 越界页：页码超出总页数，应返回空列表且不报错
        print(f"第 {pages + 1} 页（越界）: {query_cases(conn, page_no=pages + 1)}")

        print("\n【5】分页 + 条件：只要杭州的")
        total_hz = count_cases(conn, city="杭州")
        print(f"杭州共 {total_hz} 条, {math.ceil(total_hz/5)} 页")
        for row in query_cases(conn, city="杭州", page_no=1):
            print(row[1])

        print("\n【6】只看类型: 商业")
        for row in query_cases(conn, case_type="商业"):
            print(row)

    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def injection_demo() -> None:
    """注入实验：内存库，跑完就消失"""
    demo = sqlite3.connect(":memory:")
    demo.execute("CREATE TABLE cases (id INTEGER PRIMARY KEY, name TEXT)")
    for name in ["西湖边现代咖啡馆", "上海外滩美术馆", "秘密客户档案"]:
        demo.execute("INSERT INTO cases (name) VALUES (?)", (name,))
    demo.commit()

    attack = "' OR '1' = '1"
    print("=== 写法 A: 字符串拼接 (危险) ===")
    sql_bad = f"SELECT id, name FROM cases WHERE name = '{attack}'"
    print(f"拼出来的 SQL: {sql_bad}")
    print("查到的结果：")
    for row in demo.execute(sql_bad):
        print(row)

    print("\n=== 写法 B: ? 占位符（安全）===")
    sql_good = "SELECT id, name FROM cases WHERE name = ?"
    print(f"查到的结果: {demo.execute(sql_good, (attack,)).fetchall()}")
    demo.close()



if __name__ == "__main__":
    main()
    injection_demo()