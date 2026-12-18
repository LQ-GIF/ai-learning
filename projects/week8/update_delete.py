import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "cases.db"

def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        print("【0】动手前的全表")
        for row in conn.execute("SELECT id, name, area FROM cases"):
            print(row)

        # ① 彩排：先查一遍，确认这条 WHERE 只命中 1 行
        print("\n【1】彩排: WHERE id = 1 会命中几行？")
        hit = conn.execute("SELECT id, name, area FROM cases WHERE id = ?", (1,)).fetchall()
        print(f"命中 {len(hit)} 行, {hit}")

        # ② 正式修改
        cur = conn.execute("UPDATE cases SET area = 200 WHERE id = ?", (1,))

        # 补充拦截机制
        if cur.rowcount != 1:
            conn.rollback()
            raise RuntimeError(f"预期改 1 行，实际改了 {cur.rowcount} 行，已回滚")
        print(f"\n【2】UPDATE 影响 {cur.rowcount} 行")

        print("【3】回查改完的结果")
        for row in conn.execute("SELECT id, name, area FROM cases WHERE id = ?", (1,)):
            print(row)

        # ③ 造一条错误案例，再删掉它
        cur = conn.execute(
            "INSERT INTO cases (name, location, case_type, area) VALUES (?, ?, ?, ?)",
            ("测试错误案例", "杭州", "商业", -100),
        )
        wrong_id = cur.lastrowid
        print(f"\n【4】插入一条错误案例 (面积 -100), id = {wrong_id}")
        
        print("【5】删之前先确认命中的就是它")
        print(conn.execute("SELECT id, name, area FROM cases WHERE id = ?", [wrong_id]).fetchall())

        cur = conn.execute("DELETE FROM cases WHERE id = ?", [wrong_id])
        if cur.rowcount != 1:
            conn.rollback()
            raise RuntimeError(f"预期删 1 行，实际删了 {cur.rowcount} 行，已回滚")
        print(f"【6】DELETE 影响 {cur.rowcount} 行")

        conn.commit()
        print("\n【7】提交后的全表")
        for row in conn.execute("SELECT * FROM cases"):
            print(row)
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def danger_demo() -> None:
    """危险演示：内存库，关掉就消失，绝不碰你的 cases.db"""
    demo = sqlite3.connect(":memory:")
    demo.executescript((Path(__file__).resolve().parent / "schema.sql").read_text(encoding="utf-8"))
    for r in [("甲", "杭州", "商业", 100), ("乙", "上海", "文化", 800), ("丙", "南京", "住宅", 300)]:
        demo.execute("INSERT INTO cases (name, location, case_type, area) VALUES (?, ?, ?, ?)", r)
    demo.commit()
    print("演示前:", demo.execute("SELECT COUNT(*) FROM cases").fetchone()[0], "行")

    cur = demo.execute("DELETE FROM cases")
    print("DELETE FROM cases 之后, 剩下", demo.execute("SELECT COUNT(*) FROM cases").fetchone()[0], "行, rowcount =", cur.rowcount)

    demo.rollback()
    print("回滚之后：", demo.execute("SELECT COUNT(*) FROM cases").fetchone()[0], "行")
    demo.close()

if __name__ == "__main__":
    main()
    danger_demo()