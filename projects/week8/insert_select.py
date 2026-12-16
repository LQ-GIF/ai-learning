import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent / "cases.db"

SEED = [
    ("西湖边现代咖啡馆", "杭州", "商业", 150),
    ("杭州老厂房改造", "杭州", "商业", None),
    ("上海外滩美术馆", "上海", "文化", 1200),
]

def main() -> None:
    conn = sqlite3.connect(DB)
    try:
        # 先清空并重置号，保证脚本能重复跑（昨天踩过的坑）
        conn.execute("DELETE FROM cases")
        conn.execute("DELETE FROM sqlite_sequence WHERE name = 'cases'")
        conn.commit()

        # ① INSERT：一条一条写进去
        print("【插入】")
        for row in SEED:
            cur = conn.execute(
                "INSERT INTO cases (name, location, case_type, area) VALUES (?, ?, ?, ?)",
                row,
            )
            print(f"{row[0]} → id = {cur.lastrowid}")
        conn.commit()

        # ② SELECT *：全查
        print("\n【1】全部案例 (SELECT *)")
        for r in conn.execute("SELECT * FROM cases"):
            print(f"{r}")

        # 查指定列
        print("\n【2】指定列数据")
        for q in conn.execute("SELECT name, location, area FROM cases"):
            print(f"{q}")

        # ③ WHERE + LIKE：按名称模糊查
        keyword = "馆"
        print(f"\n【3】名字里带「{keyword}」的")
        for i in conn.execute("SELECT name, area FROM cases WHERE name LIKE ?", (f"%{keyword}%",)):
            print(f"{i}")

        # ④ ORDER BY：按面积排
        print("\n【4】按面积从小到大")
        for a in conn.execute("SELECT name, area FROM cases ORDER BY area IS NULL, area"):
            print(f"{a}")

        print("\n【5】按面积从大到小")
        for b in conn.execute("SELECT name, area FROM cases ORDER BY area DESC"):
            print(f"{b}")

        # 按面积筛选
        print("\n【6】按面积筛选")
        for c in conn.execute("SELECT name, area FROM cases WHERE area > 500"):
            print(f"{c}")

        # 按城市杭州筛选
        city = "杭州"
        print("\n【7】按城市杭州筛选")
        for d in conn.execute("SELECT name, location, area FROM cases WHERE location = ?", [f"{city}"]):
            print(f"{d}")

        # 按城市上海筛选
        city2 = "上海"
        print("\n【8】按城市上海筛选")
        for e in conn.execute("SELECT name, location, area FROM cases WHERE location = :cs", {"cs": f"{city2}"}):
            print(f"{e}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()

        